"""
抖音火花续火脚本 v3 - 增强版
自动给指定好友发送随机表情包，维持聊天火花
支持多账号、多窗口、智能重试、详细日志
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import TimeoutException, NoSuchElementException, WebDriverException
import json
import time
import random
import os
import sys
import logging
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Tuple, Optional

# ─── 路径常量 ───────────────────────────────────────────
SCRIPT_DIR = Path(__file__).resolve().parent
CONFIG_FILE = SCRIPT_DIR / "config.json"
CHROMEDRIVER = SCRIPT_DIR / "chromedriver.exe"
LOG_DIR = SCRIPT_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

# ─── 默认配置 ───────────────────────────────────────────
DEFAULT_CONFIG = {
    "accounts": [],
    "headless": False,
    "wait_login_timeout": 600,
    "send_interval": 2,
    "retry_attempts": 2,
    "log_level": "INFO",
    "enable_detailed_log": True,
}


def setup_logging(log_level: str = "INFO", enable_detailed_log: bool = True):
    """设置日志系统"""
    level = getattr(logging, log_level.upper(), logging.INFO)

    # 创建日志格式
    formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # 控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    # 文件处理器
    log_file = LOG_DIR / f"douyin_spark_{datetime.now().strftime('%Y%m%d')}.log"
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setFormatter(formatter)

    # 配置根日志器
    logger = logging.getLogger()
    logger.setLevel(level)

    # 清除现有处理器
    logger.handlers.clear()

    # 添加处理器
    logger.addHandler(console_handler)
    if enable_detailed_log:
        logger.addHandler(file_handler)

    return logging.getLogger(__name__)


def load_config() -> dict:
    """加载配置文件"""
    if not CONFIG_FILE.exists():
        print(f"[ERROR] 配置文件不存在: {CONFIG_FILE}")
        print(f"请复制 config.example.json 为 config.json 并填入你的好友列表")
        sys.exit(1)

    # 兼容 Windows 上常见的非 UTF-8 编码（例如 GBK/GB18030）
    raw = CONFIG_FILE.read_bytes()
    config = None
    last_decode_error = None
    for enc in ("utf-8-sig", "utf-8", "gb18030", "gbk"):
        try:
            config = json.loads(raw.decode(enc))
            break
        except UnicodeDecodeError as e:
            last_decode_error = e

    if config is None:
        print(f"[ERROR] 配置文件编码无法解码: {CONFIG_FILE}")
        if last_decode_error:
            print(f"最后一次解码错误: {last_decode_error}")
        sys.exit(1)

    # 合并默认值
    for key, val in DEFAULT_CONFIG.items():
        config.setdefault(key, val)

    return config


def create_driver(user_data_dir: str = None, headless: bool = False) -> webdriver.Chrome:
    """创建 Chrome 浏览器实例（带反检测）"""
    options = Options()

    # 基础参数
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-extensions")
    options.add_argument("--disable-plugins")
    options.add_argument("--disable-images")  # 减少加载时间
    options.add_argument("--disable-javascript")  # 谨慎使用，可能影响功能

    # 窗口设置
    options.add_argument("--start-maximized")
    options.add_argument("--window-size=1920,1080")

    # 反检测参数
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--disable-blink-features")
    options.add_argument("--disable-features=AutomationControlled")

    # 用户代理设置
    user_agents = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ]
    options.add_argument(f"--user-agent={random.choice(user_agents)}")

    if headless:
        options.add_argument("--headless=new")

    # 用户数据目录（多账号必须不同）
    if not user_data_dir:
        user_data_dir = str(SCRIPT_DIR / ".chrome_data" / str(int(time.time())))
    os.makedirs(user_data_dir, exist_ok=True)
    options.add_argument(f"--user-data-dir={user_data_dir}")

    # ChromeDriver
    if CHROMEDRIVER.exists():
        service = Service(executable_path=str(CHROMEDRIVER))
    else:
        service = Service()  # 使用系统 PATH 中的 chromedriver

    try:
        driver = webdriver.Chrome(service=service, options=options)

        # 注入脚本隐藏 webdriver 标记
        driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
            "source": """
                Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
                Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3, 4, 5]});
                Object.defineProperty(navigator, 'languages', {get: () => ['zh-CN', 'zh']});
            """
        })

        return driver
    except Exception as e:
        logging.getLogger(__name__).error(f"创建浏览器实例失败: {e}")
        raise


def check_login(driver) -> bool:
    """检查是否已登录"""
    try:
        time.sleep(3)
        current_url = driver.current_url.lower()

        # 检查URL中是否包含登录相关关键词
        login_indicators = ["login", "passport", "auth", "signin"]
        if any(indicator in current_url for indicator in login_indicators):
            return False

        # 检查页面中是否有登录相关元素
        login_selectors = [
            '//div[contains(text(), "登录")]',
            '//button[contains(text(), "登录")]',
            '//div[contains(@class, "login")]',
            '//div[contains(@class, "Login")]',
            '//*[contains(text(), "扫码登录")]',
            '//*[contains(text(), "密码登录")]'
        ]

        for selector in login_selectors:
            elements = driver.find_elements(By.XPATH, selector)
            if elements and any(el.is_displayed() for el in elements):
                return False

        # 检查是否已经进入了聊天界面
        chat_indicators = [
            '//div[@data-e2e="conversation-item"]',
            '//div[contains(@class, "conversation")]',
            '//div[contains(@class, "chat")]'
        ]

        for selector in chat_indicators:
            elements = driver.find_elements(By.XPATH, selector)
            if elements:
                return True

        return False
    except Exception as e:
        logging.getLogger(__name__).warning(f"检查登录状态时出错: {e}")
        return False


def wait_for_login(driver, timeout: int = 600) -> bool:
    """等待用户扫码登录"""
    logger = logging.getLogger(__name__)
    login_flag = SCRIPT_DIR / ".login_done"

    if login_flag.exists():
        login_flag.unlink()

    logger.info(f"请在浏览器中扫码登录（最多等待 {timeout} 秒）")
    logger.info(f"登录完成后，运行: echo.> .login_done")

    for i in range(timeout):
        if login_flag.exists():
            login_flag.unlink()
            break
        if i % 30 == 0:  # 每30秒输出一次等待信息
            logger.info(f"等待登录中... 已过 {i} 秒")
        time.sleep(1)
    else:
        logger.error("登录超时")
        return False

    try:
        driver.refresh()
        time.sleep(5)
        is_logged_in = check_login(driver)
        if is_logged_in:
            logger.info("登录成功")
        else:
            logger.warning("登录后状态检查失败")
        return is_logged_in
    except Exception as e:
        logger.error(f"登录后刷新页面失败: {e}")
        return False


def close_popups(driver):
    """关闭可能的弹窗"""
    logger = logging.getLogger(__name__)
    selectors = [
        'button[aria-label="Close"]',
        '[class*="close"]',
        '[class*="Close"]',
        'div[class*="modal"] button',
        'div[class*="Modal"] button',
        'div[class*="popup"] button',
        'div[class*="Popup"] button',
        '[class*="dialog"] [class*="close"]',
        '[class*="Dialog"] [class*="Close"]'
    ]

    closed_any = False
    for sel in selectors:
        try:
            buttons = driver.find_elements(By.CSS_SELECTOR, sel)
            for btn in buttons:
                if btn.is_displayed() and btn.is_enabled():
                    driver.execute_script("arguments[0].click()", btn)
                    time.sleep(0.3)
                    closed_any = True
                    logger.debug(f"关闭弹窗: {sel}")
        except Exception as e:
            logger.debug(f"关闭弹窗 {sel} 失败: {e}")

    if closed_any:
        time.sleep(1)  # 等待弹窗完全关闭

    return closed_any


def send_emoji(driver, friend_name: str, retry_attempts: int = 2, send_interval: int = 2) -> bool:
    """
    给指定好友发送随机表情

    流程：
    1. 在左侧对话列表点击好友
    2. 打开表情面板
    3. 随机选择一个表情
    4. 发送
    """
    logger = logging.getLogger(__name__)

    for attempt in range(retry_attempts + 1):
        try:
            wait = WebDriverWait(driver, 20)

            # 1. 点击好友 - 使用多种选择器策略
            friend_selectors = [
                # 优先使用data-e2e属性
                f'//div[@data-e2e="conversation-item"][.//*[contains(text(), "{friend_name}")]]',
                # 使用class名称
                f'//div[contains(@class, "conversation-item")][.//*[contains(text(), "{friend_name}")]]',
                f'//div[contains(@class, "ConversationItem")][.//*[contains(text(), "{friend_name}")]]',
                # 通用选择器
                f'//div[.//*[contains(text(), "{friend_name}")]]'
            ]

            friend_item = None
            for selector in friend_selectors:
                try:
                    friend_item = wait.until(EC.presence_of_element_located((By.XPATH, selector)))
                    if friend_item:
                        break
                except TimeoutException:
                    continue

            if not friend_item:
                raise TimeoutException(f"无法找到好友: {friend_name}")

            # 滚动到可视区域并点击
            driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", friend_item)
            time.sleep(0.5)

            # 尝试多种点击方式
            try:
                ActionChains(driver).move_to_element(friend_item).click().perform()
            except:
                driver.execute_script("arguments[0].click();", friend_item)

            time.sleep(3)  # 等待聊天界面加载

            # 2. 打开表情面板 - 多种选择器
            emoji_selectors = [
                'svg.messageMsgInputiconAction',
                'svg[class*="emoji"]',
                'div[class*="emoji"]',
                'button[class*="emoji"]',
                '[data-e2e="emoji-btn"]',
                '//*[contains(@class, "emoji") and contains(@class, "icon")]'
            ]

            emoji_btn = None
            for selector in emoji_selectors:
                try:
                    if selector.startswith('//'):
                        emoji_btn = wait.until(EC.element_to_be_clickable((By.XPATH, selector)))
                    else:
                        emoji_btn = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
                    if emoji_btn:
                        break
                except TimeoutException:
                    continue

            if not emoji_btn:
                raise TimeoutException("无法找到表情按钮")

            # 点击表情按钮
            try:
                ActionChains(driver).move_to_element(emoji_btn).click().perform()
            except:
                driver.execute_script("arguments[0].click();", emoji_btn)

            time.sleep(2.5)  # 等待表情面板加载

            # 3. 随机选择表情 - 多种选择器
            emoji_item_selectors = [
                'div.emojiEmojiItememojiItem',
                'div[class*="emoji-item"]',
                'div[class*="EmojiItem"]',
                '[data-e2e="emoji-item"]',
                'div[role="button"][class*="emoji"]'
            ]

            stickers = []
            for selector in emoji_item_selectors:
                try:
                    if selector.startswith('//'):
                        items = driver.find_elements(By.XPATH, selector)
                    else:
                        items = driver.find_elements(By.CSS_SELECTOR, selector)
                    stickers.extend([s for s in items if s.is_displayed()])
                    if stickers:
                        break
                except:
                    continue

            if not stickers:
                if attempt < retry_attempts:
                    logger.warning(f"表情面板为空，重试中... ({attempt + 1}/{retry_attempts + 1})")
                    time.sleep(1)
                    continue
                logger.warning(f"表情面板为空，跳过好友: {friend_name}")
                return False

            # 选择随机表情
            chosen_emoji = random.choice(stickers)
            try:
                ActionChains(driver).move_to_element(chosen_emoji).click().perform()
            except:
                driver.execute_script("arguments[0].click();", chosen_emoji)

            time.sleep(0.8)

            # 4. 点击发送按钮 - 多种选择器
            send_selectors = [
                'svg.e2e-send-msg-btn',
                'svg.messageMsgInputpublishBtn',
                'button[class*="send"]',
                'button[class*="Send"]',
                '[data-e2e="send-btn"]',
                '//*[contains(@class, "send") and contains(@class, "btn")]'
            ]

            send_btn = None
            for selector in send_selectors:
                try:
                    if selector.startswith('//'):
                        send_btn = wait.until(EC.element_to_be_clickable((By.XPATH, selector)))
                    else:
                        send_btn = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
                    if send_btn:
                        break
                except TimeoutException:
                    continue

            if not send_btn:
                raise TimeoutException("无法找到发送按钮")

            # 点击发送
            try:
                ActionChains(driver).move_to_element(send_btn).click().perform()
            except:
                driver.execute_script("arguments[0].click();", send_btn)

            time.sleep(send_interval)

            # 关闭可能的弹窗
            close_popups(driver)
            time.sleep(0.5)

            logger.info(f"成功发送表情给: {friend_name}")
            return True

        except Exception as e:
            err_name = type(e).__name__
            err_msg = str(e)[:200] if str(e) else ""

            if attempt < retry_attempts and "InvalidSession" not in err_name:
                logger.warning(f"发送失败给 {friend_name}, 重试 {attempt + 1}/{retry_attempts + 1}: {err_name}: {err_msg}")
                time.sleep(2)
                continue

            logger.error(f"发送失败给 {friend_name}: {err_name}: {err_msg}")
            return False

    return False


def is_driver_alive(driver) -> bool:
    """检查 Chrome 会话是否还活着"""
    try:
        # 尝试获取页面标题
        _ = driver.title
        # 尝试执行简单脚本
        driver.execute_script("return 1;")
        return True
    except Exception:
        return False


def get_page_state(driver) -> Dict:
    """获取页面状态信息"""
    try:
        return {
            "url": driver.current_url,
            "title": driver.title,
            "ready_state": driver.execute_script("return document.readyState"),
            "window_handles": len(driver.window_handles)
        }
    except Exception as e:
        return {"error": str(e)}


def run_account(account: dict, headless: bool = False, login_timeout: int = 600,
                retry_attempts: int = 2, send_interval: int = 2) -> Tuple[int, int]:
    """
    运行单个账号

    Args:
        account: 账号配置 {"name": "...", "user_data_dir": "...", "friends": [...]}
        headless: 是否无头模式
        login_timeout: 登录超时秒数
        retry_attempts: 重试次数
        send_interval: 发送间隔（秒）

    Returns:
        (success_count, fail_count)
    """
    logger = logging.getLogger(__name__)
    name = account.get("name", "未命名")
    friends = account.get("friends", [])
    user_data_dir = account.get("user_data_dir") or None

    logger.info(f"\n{'='*50}")
    logger.info(f"账号: {name}")
    logger.info(f"好友数量: {len(friends)} 人")
    logger.info(f"用户数据目录: {user_data_dir or '自动生成'}")
    logger.info(f"{'='*50}")

    if not friends:
        logger.warning("没有配置好友，跳过此账号")
        return 0, 0

    driver = None
    success = 0
    total_processed = 0

    try:
        driver = create_driver(user_data_dir, headless)
        driver.get("https://www.douyin.com/chat")
        time.sleep(5)

        # 登录检测
        if not check_login(driver):
            logger.info("需要扫码登录")
            if not wait_for_login(driver, login_timeout):
                logger.error("登录失败或超时")
                return 0, len(friends)
            logger.info("登录成功")
        else:
            logger.info("已检测到登录状态")

        close_popups(driver)
        time.sleep(1)

        # 逐个发送（带会话恢复）
        for i, friend in enumerate(friends, 1):
            # 检查会话是否存活，如果挂了则重建
            if not is_driver_alive(driver):
                logger.warning("Chrome 会话丢失，重建中...")
                try:
                    driver.quit()
                except Exception as e:
                    logger.debug(f"关闭旧驱动异常: {e}")

                time.sleep(2)
                driver = create_driver(user_data_dir, headless)
                driver.get("https://www.douyin.com/chat")
                time.sleep(5)

                if not check_login(driver):
                    logger.info("重建会话后需要重新登录")
                    if not wait_for_login(driver, login_timeout):
                        logger.error(f"重建登录失败，跳过好友: {friend}")
                        continue

                close_popups(driver)
                time.sleep(1)

            # 显示进度
            progress = f"[{i}/{len(friends)}]"
            logger.info(f"{progress} 正在处理: {friend}")

            # 发送表情
            if send_emoji(driver, friend, retry_attempts, send_interval):
                success += 1
                logger.info(f"{progress} {friend} - 发送成功 ✓")
            else:
                logger.error(f"{progress} {friend} - 发送失败 ✗")

            total_processed += 1

            # 动态调整间隔，避免过于规律的访问
            actual_interval = send_interval + random.uniform(0, 1)
            if i < len(friends):  # 最后一个好友后不需要等待
                time.sleep(actual_interval)

    except Exception as e:
        logger.error(f"账号 {name} 运行异常: {e}")
        import traceback
        logger.debug(f"详细错误信息: {traceback.format_exc()}")
    finally:
        if driver:
            try:
                driver.quit()
                logger.debug("浏览器实例已关闭")
            except Exception as e:
                logger.warning(f"关闭浏览器异常: {e}")

    fail = len(friends) - success
    logger.info(f"\n账号 {name} 执行完成:")
    logger.info(f"  成功: {success}")
    logger.info(f"  失败: {fail}")
    logger.info(f"  成功率: {success/len(friends)*100:.1f}%" if friends else "  成功率: 0%")

    return success, fail


def print_summary_report(total_success: int, total_fail: int, total_accounts: int):
    """打印汇总报告"""
    logger = logging.getLogger(__name__)
    total_attempts = total_success + total_fail

    logger.info("\n" + "=" * 60)
    logger.info("抖音火花续火脚本 - 执行报告")
    logger.info("=" * 60)
    logger.info(f"执行时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info(f"处理账号数: {total_accounts}")
    logger.info(f"总发送次数: {total_attempts}")
    logger.info(f"成功次数: {total_success}")
    logger.info(f"失败次数: {total_fail}")

    if total_attempts > 0:
        success_rate = (total_success / total_attempts) * 100
        logger.info(f"成功率: {success_rate:.1f}%")
    else:
        logger.info("成功率: 0%")

    logger.info("=" * 60)

    # 控制台也输出简要信息
    print(f"\n执行完成！成功 {total_success} / 失败 {total_fail}")
    if total_attempts > 0:
        print(f"成功率: {(total_success / total_attempts) * 100:.1f}%")


def validate_config(config: dict) -> bool:
    """验证配置文件"""
    logger = logging.getLogger(__name__)

    if not config.get("accounts"):
        logger.error("配置文件中没有账号信息")
        return False

    for i, account in enumerate(config["accounts"]):
        if not account.get("name"):
            logger.warning(f"账号 {i+1} 缺少名称")

        if not account.get("friends"):
            logger.warning(f"账号 '{account.get('name', f'账号{i+1}')}' 没有配置好友列表")

        # 检查用户数据目录
        user_data_dir = account.get("user_data_dir")
        if user_data_dir and not os.path.exists(os.path.dirname(user_data_dir)):
            logger.warning(f"账号 '{account.get('name')}' 的用户数据目录路径不存在: {user_data_dir}")

    return True


def main():
    # 初始化日志
    config = load_config()
    logger = setup_logging(
        config.get("log_level", "INFO"),
        config.get("enable_detailed_log", True)
    )

    logger.info("=" * 60)
    logger.info(f"抖音火花续火脚本 v3 - 增强版")
    logger.info(f"启动时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("=" * 60)

    # 验证配置
    if not validate_config(config):
        logger.error("配置验证失败，请检查 config.json")
        sys.exit(1)

    accounts = config.get("accounts", [])
    headless = config.get("headless", False)
    login_timeout = config.get("wait_login_timeout", 600)
    retry_attempts = config.get("retry_attempts", 2)
    send_interval = config.get("send_interval", 2)

    logger.info(f"配置信息:")
    logger.info(f"  账号数量: {len(accounts)}")
    logger.info(f"  无头模式: {headless}")
    logger.info(f"  登录超时: {login_timeout}秒")
    logger.info(f"  重试次数: {retry_attempts}")
    logger.info(f"  发送间隔: {send_interval}秒")

    if not accounts:
        logger.error("config.json 中没有配置账号")
        logger.error("请添加 accounts 数组，参考 config.example.json")
        sys.exit(1)

    total_success = 0
    total_fail = 0

    # 执行每个账号
    for i, account in enumerate(accounts, 1):
        logger.info(f"\n开始处理第 {i}/{len(accounts)} 个账号")
        try:
            s, f = run_account(
                account,
                headless,
                login_timeout,
                retry_attempts,
                send_interval
            )
            total_success += s
            total_fail += f
        except Exception as e:
            logger.error(f"账号 {account.get('name', f'账号{i}')} 执行失败: {e}")
            total_fail += len(account.get("friends", []))

    # 打印汇总报告
    print_summary_report(total_success, total_fail, len(accounts))

    # 根据成功率返回不同的退出码
    total_attempts = total_success + total_fail
    if total_attempts > 0 and (total_success / total_attempts) < 0.5:
        logger.warning("成功率低于50%，建议检查配置或网络环境")
        sys.exit(1)


if __name__ == "__main__":
    main()
