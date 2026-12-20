# 🔥 TikTok (Douyin) Spark Maintainer v3 - Enhanced

Automatically send random emojis to TikTok/Douyin friends to maintain chat sparks 🔥

> Uses Selenium to control Chrome browser with support for multiple accounts, intelligent retry, detailed logging, and scheduled tasks.

**English** | [中文](#抖音火花续火脚本-v3---增强版)

---

## 🎯 Overview

This tool helps you automatically maintain "sparks" (chat streaks) with your TikTok/Douyin friends by sending them random emojis. It's perfect for keeping those daily chat streaks alive without manual intervention.

## ✨ Key Features

- 🤖 **Smart Sending** - Automatically opens friend chats and sends random emojis
- 👥 **Multi-Account Support** - Run multiple accounts simultaneously with independent browser profiles
- 🔄 **Session Recovery** - Automatically detects and recovers from browser session issues
- 📊 **Detailed Logging** - Complete execution logs for easy troubleshooting
- 🛡️ **Anti-Detection** - Multiple bypass strategies for automation detection
- ⏰ **Scheduled Tasks** - Compatible with system cron/task scheduler for daily automation
- 🔒 **State Persistence** - Saves login state after first scan, no need to re-login
- 🎯 **Flexible Configuration** - Customizable sending intervals, retry attempts, and more

---

# 抖音火花续火脚本 v3 - 增强版

自动给抖音好友发送随机表情包，维持聊天火花 🔥

> 使用 Selenium 控制 Chrome 浏览器，支持多账号、智能重试、详细日志、定时任务。

## 🎯 项目概述

这个工具帮助您自动维持与抖音好友的"火花"（聊天连续），通过发送随机表情来保持每日聊天的连续性，无需手动操作。

## ✨ 核心功能

- 🤖 **智能发送** - 自动逐个打开好友聊天，发送随机表情
- 👥 **多账号支持** - 支持多个账号同时运行，每个账号独立浏览器配置
- 🔄 **会话恢复** - 自动检测浏览器会话状态，异常时自动重建
- 📊 **详细日志** - 完整的执行日志记录，便于问题排查
- 🛡️ **反检测机制** - 多种反自动化检测绕过策略
- ⏰ **定时任务** - 配合系统定时任务，每天自动执行
- 🔒 **状态保持** - 首次扫码登录，后续自动保持登录状态
- 🎯 **灵活配置** - 支持自定义发送间隔、重试次数等参数

## ✨ 核心功能

- 🤖 **智能发送** - 自动逐个打开好友聊天，发送随机表情
- 👥 **多账号支持** - 支持多个账号同时运行，每个账号独立浏览器配置
- 🔄 **会话恢复** - 自动检测浏览器会话状态，异常时自动重建
- 📊 **详细日志** - 完整的执行日志记录，便于问题排查
- 🛡️ **反检测机制** - 多种反自动化检测绕过策略
- ⏰ **定时任务** - 配合系统定时任务，每天自动执行
- 🔒 **状态保持** - 首次扫码登录，后续自动保持登录状态
- 🎯 **灵活配置** - 支持自定义发送间隔、重试次数等参数

## 📦 快速开始

### 环境要求

- Python 3.8+
- Google Chrome 浏览器（建议最新版）
- ChromeDriver（与 Chrome 版本匹配）

### 安装步骤

#### 1. 安装 Python 依赖

```bash
# 安装必要的 Python 包
pip install -r requirements.txt
```

#### 2. 下载 ChromeDriver

1. **查看 Chrome 版本**：
   - 打开 Chrome 浏览器
   - 地址栏输入 `chrome://version`
   - 记录版本号（如：120.0.6099.130）

2. **下载对应版本**：
   - 访问：https://googlechromelabs.github.io/chrome-for-testing/
   - 选择 Stable 通道，下载对应操作系统版本
   - 或使用直接下载链接（Windows）：
     ```
     https://edgedl.me.gvt1.com/edgedl/chrome/chrome-for-testing/120.0.6099.129/win64/chromedriver-win64.zip
     ```

3. **放置 ChromeDriver**：
   - 解压下载的文件
   - 将 `chromedriver.exe`（Windows）或 `chromedriver`（Mac/Linux）
   - 放到项目根目录

#### 3. 配置文件设置

```bash
# 复制配置模板
cp config.example.json config.json

# 编辑配置文件（使用文本编辑器）
notepad config.json  # Windows
# 或
code config.json     # VS Code
# 或
nano config.json     # Linux/Mac
```

## ⚙️ 详细配置

### 配置文件结构

```json
{
  "accounts": [
    {
      "name": "Account1",
      "user_data_dir": "C:\\Users\\username\\.douyin_data_main",
      "friends": ["FriendName1", "FriendName2"]
    }
  ],
  "headless": false,
  "wait_login_timeout": 600,
  "send_interval": 2,
  "retry_attempts": 2,
  "log_level": "INFO",
  "enable_detailed_log": true
}
```

### 配置参数详解

#### 账号配置 (accounts)

| 字段 | 类型 | 必填 | 说明 | 示例 |
|------|------|------|------|------|
| `name` | 字符串 | ✅ | 账号显示名称 | `"Account1"` |
| `user_data_dir` | 字符串 | ❌ | Chrome 用户数据目录路径 | `"C:\\Users\\username\\.douyin_data"` |
| `friends` | 数组 | ✅ | 要维持火花的好友昵称列表 | `["张三", "李四"]` |

> **⚠️ 重要**: 多账号使用时，`user_data_dir` 必须不同，否则登录状态会冲突

#### 全局配置

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `headless` | 布尔值 | `false` | 是否隐藏浏览器窗口（生产环境建议 `true`） |
| `wait_login_timeout` | 整数 | `600` | 等待扫码登录超时时间（秒） |
| `send_interval` | 整数 | `2` | 发送表情间隔时间（秒） |
| `retry_attempts` | 整数 | `2` | 发送失败时的重试次数 |
| `log_level` | 字符串 | `"INFO"` | 日志级别：`DEBUG`/`INFO`/`WARNING`/`ERROR` |
| `enable_detailed_log` | 布尔值 | `true` | 是否启用详细日志文件记录 |

### 配置示例

#### 单账号配置

```json
{
  "accounts": [
    {
      "name": "主账号",
      "user_data_dir": "",  // 留空则自动生成
      "friends": [
        "最好的朋友",
        "女朋友",
        "死党小王"
      ]
    }
  ],
  "headless": false,
  "send_interval": 3
}
```

#### 多账号配置

```json
{
  "accounts": [
    {
      "name": "大号",
      "user_data_dir": "C:\\Users\\username\\.douyin_data_main",
      "friends": ["FriendA", "FriendB"]
    },
    {
      "name": "小号",
      "user_data_dir": "C:\\Users\\username\\.douyin_data_alt",
      "friends": ["FriendC", "FriendD"]
    }
  ],
  "headless": true,
  "send_interval": 2,
  "retry_attempts": 3
}
```

### 好友昵称获取方法

1. 打开抖音网页版：https://www.douyin.com/chat
2. 在聊天列表中找到对应好友
3. **精确复制**好友昵称（包括特殊字符和emoji）
4. 粘贴到配置文件的 `friends` 数组中

> **注意**: 好友昵称必须与抖音显示的**完全一致**，否则无法找到对应聊天

## 🚀 使用指南

### 首次运行

```bash
# 运行脚本
python douyin_spark.py
```

**首次运行流程**：
1. 脚本自动打开 Chrome 浏览器
2. 导航到抖音聊天页面
3. **手动扫码登录抖音**
4. 登录完成后，在终端按回车键继续
5. 脚本自动开始发送表情

### 后续运行

登录状态会自动保存，直接运行即可：

```bash
python douyin_spark.py
```

### 命令行参数

脚本支持以下环境变量：

```bash
# 指定配置文件路径
CONFIG_FILE=/path/to/config.json python douyin_spark.py

# 临时覆盖配置
LOG_LEVEL=DEBUG python douyin_spark.py
```

### 定时任务设置

#### Windows (任务计划程序)

**方法1：PowerShell 命令**

```powershell
# 每天 23:00 自动运行
$scriptPath = "C:\path\to\douyin_spark"
$pythonPath = "python"  # 如果 python 不在 PATH 中，请使用完整路径

$action = New-ScheduledTaskAction `
    -Execute $pythonPath `
    -Argument "douyin_spark.py" `
    -WorkingDirectory $scriptPath

$trigger = New-ScheduledTaskTrigger -Daily -At "23:00"

Register-ScheduledTask `
    -TaskName "TikTokSpark" `
    -Action $action `
    -Trigger $trigger `
    -Description "TikTok Spark Maintenance Task" `
    -Force
```

**方法2：使用任务计划程序 GUI**

1. 打开"任务计划程序"
2. 创建基本任务
3. 触发器：每天 23:00
4. 操作：启动程序
   - 程序：`python`
   - 参数：`douyin_spark.py`
   - 起始位置：项目目录

#### Linux/Mac (crontab)

```bash
# 编辑 crontab
crontab -e

# 添加以下行（每天 23:00 运行）
0 23 * * * cd /home/username/ClawWorks/projects/douyin_spark_repo && /usr/bin/python3 douyin_spark.py >> /tmp/tiktok_spark.log 2>&1

# 每30分钟运行一次（测试用）
*/30 * * * * cd /home/username/ClawWorks/projects/douyin_spark_repo && /usr/bin/python3 douyin_spark.py >> /tmp/tiktok_spark.log 2>&1
```

#### 验证定时任务

**Windows**:
```powershell
# 查看所有任务计划
Get-ScheduledTask | Where-Object TaskName -like "*Douyin*"

# 手动运行测试
Start-ScheduledTask -TaskName "DouyinSpark"
```

**Linux/Mac**:
```bash
# 查看 crontab
tail -f /tmp/tiktok_spark.log

# 检查 cron 服务状态
systemctl status cron
```

## 📁 项目结构

```
douyin_spark_repo/
├── douyin_spark.py          # 主脚本（增强版）
├── config.json              # 用户配置文件（.gitignore）
├── config.example.json      # 配置模板
├── requirements.txt         # Python 依赖包
├── chromedriver.exe         # Chrome 驱动（.gitignore）
├── logs/                    # 日志目录（自动生成）
│   └── douyin_spark_*.log   # 运行日志文件
├── .chrome_data/            # Chrome 用户数据（自动生成）
│   └── timestamp/           # 临时用户数据目录
├── README.md                # 项目说明文档
├── LICENSE                  # MITNC-1.0 源码可用许可证
└── .gitignore               # Git 忽略配置
```

## 📊 日志说明

脚本会自动生成详细的运行日志：

- **控制台输出**：实时显示执行进度
- **日志文件**：保存在 `logs/` 目录下，按日期分割
- **日志级别**：
  - `DEBUG`：详细调试信息
  - `INFO`：执行进度和结果
  - `WARNING`：警告信息
  - `ERROR`：错误信息

**日志示例**：
```
2024-01-15 23:05:12 - INFO - 账号: Account1
2024-01-15 23:05:15 - INFO - [1/3] 正在处理: FriendA
2024-01-15 23:05:20 - INFO - [1/3] FriendA - 发送成功 ✓
2024-01-15 23:05:25 - ERROR - [2/3] FriendB - 发送失败 ✗
```

## ⚠️ 重要注意事项

### 使用前检查

- [ ] Chrome 浏览器版本与 ChromeDriver 匹配
- [ ] 好友昵称与抖音显示完全一致
- [ ] 配置文件语法正确（可使用 JSON 验证工具）
- [ ] 网络连接正常

### 风控规避建议

1. **合理设置间隔时间**：
   - 建议 `send_interval` ≥ 2秒
   - 避免过于频繁的发送

2. **避免异常操作**：
   - 不要在脚本运行时手动操作浏览器
   - 避免短时间内多次运行脚本

3. **账号安全**：
   - 不要在公共电脑上使用
   - 定期更换用户数据目录

### 故障排除

#### 常见问题

**Q: 找不到好友怎么办？**
A: 检查好友昵称是否完全匹配，包括空格和特殊字符

**Q: 登录状态丢失怎么办？**
A: 删除用户数据目录，重新扫码登录

**Q: 发送失败率高怎么办？**
A: 增加 `send_interval` 和 `retry_attempts` 参数

#### 日志分析

```bash
# 查看最新日志
tail -f logs/douyin_spark_*.log

# 搜索错误信息
grep -i error logs/douyin_spark_*.log

# 统计成功率
grep -c "发送成功" logs/douyin_spark_*.log
grep -c "发送失败" logs/douyin_spark_*.log
```

## 🔧 技术说明

### 反检测机制

- 随机用户代理切换
- WebDriver 属性隐藏
- 自然的鼠标移动轨迹
- 随机化的操作间隔

### 兼容性

- **操作系统**：Windows 10/11, macOS, Linux
- **Python**：3.8+
- **Chrome**：推荐最新版
- **浏览器**：仅支持 Chrome

## 📝 License

本项目有权授权的原创代码和文档采用 [MIT + NO CLAUDE License（MITNC-1.0）](./LICENSE)。本协议属于源码可用许可证；此前合法取得的许可证权利和第三方许可条款不受影响。

此前授予的 MIT 许可权利不受影响。

---

**免责声明**：本脚本仅供学习交流使用，使用本脚本产生的任何后果由使用者自行承担。
