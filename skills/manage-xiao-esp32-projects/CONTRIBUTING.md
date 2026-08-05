# Contributing

本仓库同时维护跨 Agent Skill 与可生成的 XIAO ESP32 工程模板。修改必须保持两者的职责边界和模板可复现性。

## 约定

- `assets/project-template/` 是生成工程的规范来源；与工作工程同步时只复制受版本控制的源文件。
- 保留 PlatformIO、ESP-IDF 和文档依赖的固定版本；升级必须引用官方发布信息并构建 C3、S3、C6。
- Skill 指令只保留 Agent 执行所需内容，详细资料放入 `references/`，工程交付内容放入模板。
- 不提交凭据、OAuth 数据、个人串口路径、客户端私密配置、本地资料库或生成产物。
- 不把构建成功描述为真机成功；硬件结论必须说明板卡变体、固件来源状态和验证层级。

## 验证

```bash
python3 scripts/validate_skill.py
python3 scripts/validate_project.py assets/project-template
python3 scripts/validate_cross_agent_skill.py
(cd assets/project-template && python3 -m unittest discover -s tests -v)
```

环境可用时再运行：

```bash
python3 scripts/validate_project.py assets/project-template --build --docs
```

修改模板后，使用 `scripts/bootstrap_project.py` 创建临时工程并比较文件清单，确认脚手架没有遗漏。

## 发布边界

当前规范安装入口是 `npx skills`。GitHub CLI 的 Skill 发布预览尚不能发现本仓库的根目录布局；不要在该兼容性修复完成前声称 `gh skill preview/install/publish` 已受支持。
