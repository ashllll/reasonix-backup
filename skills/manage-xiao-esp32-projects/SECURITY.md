# Security Policy

## 报告问题

请优先使用 GitHub 仓库 Security 页面提供的私密漏洞报告渠道。不要在公开 Issue 中发布 Token、OAuth 数据、Wi-Fi 凭据、证书私钥、设备密钥、真实客户端配置或包含这些内容的日志。

报告中请注明受影响的提交、脚本、Agent 客户端、操作系统和最小复现步骤。涉及配置写入时，说明是否使用 dry-run、是否产生备份，以及哪些用户文件可能受影响。

## 安全边界

- `configure_mcp_clients.py` 默认只预览，只有显式 `--apply` 才写入客户端配置。
- `verify_hardware.py` 默认不烧录；`--flash` 会覆盖开发板固件，必须得到明确授权。
- 自动化不得提交凭据、个人路径、客户端认证存储或外部资料库内容。
- 固件 SHA-256 只验证文件完整性，不替代 Secure Boot、Flash Encryption 或签名 OTA。
- Skill 和模板依赖第三方 Agent、MCP、PlatformIO 与 ESP-IDF；使用前仍需核对上游安全公告。
