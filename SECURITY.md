# Security Policy

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| v3.x    | ✅                 |
| v2.x    | ❌                 |

## Reporting a Vulnerability

If you discover a security vulnerability, please email the maintainer instead of posting a public issue.

**Do not** create public issues for security vulnerabilities.

## Security Considerations

### ⚠️ Important Security Notes

1. **Account Safety**: This tool automates browser interactions which may be against TikTok's Terms of Service
2. **Login Data**: User data is stored locally in Chrome profiles
3. **Rate Limiting**: Excessive automation may trigger account restrictions

### Best Practices

- Use dedicated test accounts, not your main account
- Implement reasonable delays between actions
- Monitor account activity regularly
- Keep your Chrome and ChromeDriver updated

### Data Storage

- Login sessions are stored in local Chrome user data directories
- No data is sent to external servers
- All operations are performed locally on your machine

## Disclaimer

This tool is for educational purposes only. Use at your own risk. The developers are not responsible for any account restrictions or bans resulting from the use of this software.