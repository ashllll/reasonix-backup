# Reasonix 全局配置备份

这是 Reasonix 用户级配置的脱敏备份，包含：

- `memory/global/`：全局记忆
- `skills/`：全局规则与技能
- `agent-prompts/`：自定义子智能体提示词
- `config/config.toml`：脱敏后的全局配置及 MCP 服务定义
- `config/mcp-list.txt`：导出时启用的 MCP 服务清单

## 安全说明

仓库不会保存 `.env`、API Key、Token、会话记录、用户/设备标识、本机绝对路径或桌面运行状态。配置中检测到的敏感值会替换成 `__REDACTED__`，本机路径会替换成 `__HOME__`；恢复后需通过环境变量、本机密钥存储或人工检查重新提供。

技能目录中的软链接会导出为实际文件；依赖缓存和构建产物（如 `node_modules`、`.pio`、`dist`）会被排除。

## 更新备份

```sh
./scripts/export.sh
git add memory skills agent-prompts config MANIFEST.sha256
git commit -m "Update Reasonix backup"
git push
```

## 恢复

```sh
./scripts/restore.sh
```

恢复脚本会复制记忆、技能和子智能体提示词，并把脱敏配置放到 `~/.reasonix/config.toml.restored` 供人工检查，不会直接覆盖正在使用的配置。

## 验证

```sh
python3 scripts/validate_backup.py
```

验证会检查配置格式、文件校验和、常见密钥模式、当前 `.env` 中的值是否意外进入仓库，以及隔离环境中的恢复流程。
