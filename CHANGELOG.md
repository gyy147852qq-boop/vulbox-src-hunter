# Changelog

## 1.1.0 - 2026-12-02

- 补充 WorkBuddy / Qoder / Qoder CN 安装路径与 `/skills reload` 验证步骤。
- `SKILL.md` 增加 `version` 元数据、版本历史、MCP 适配说明，移除硬编码用户路径。
- 新增 `EXAMPLES.md`：安装验证、离线靶场演练、查重占坑、台账收尾、MCP 调用示例。
- 新增 `scripts/mcp_server.py`：stdio MCP Server，暴露台账/开工锁五个工具。
- 新增 `mcp-config.example.json`：Qoder Plugin 的 MCP 声明示例。
- 新增 `assets/demo-flow.svg`：阶段 -1~7 流程示意。
- `ledger.py` / `vb.py` 支持 `VULBOX_DATA_DIR` 覆盖数据目录，便于测试与多机同步。
- 新增 unittest 冒烟测试、Windows 一键测试脚本与 GitHub Actions CI。

## 1.0.0 - 2026-11-19

- 首次发布：漏洞盒子 SRC 阶段 -1~7 工作流、人在环验证、报告与填表模板、台账与开工锁脚本、离线演练靶场。
