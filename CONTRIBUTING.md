# 贡献指南

欢迎修复文档、补充演练场景、改进脚本与测试。贡献前请阅读 [README.md](README.md) 的安全边界：本技能只用于明确授权的安全测试。

## 本地检查

```bash
python -m unittest discover -s tests -v
python -m py_compile scripts/*.py
```

## 修改原则

- 不引入第三方运行时依赖；脚本保持 Python 标准库可用。
- 不改 `references/vulbox-rules.md` 中的平台规则原文；规则变更请在 `SKILL.md` 中提示复核链接。
- 涉及请求构造或验证流程的改动，必须保持“人在环逐项授权”与“未验证不得进报告”两条关卡。
- 新增示例使用虚构数据或 `assets/lab/app.py`，不得贴真实漏洞证据或凭证。
- 更新行为时递增 `SKILL.md` 的 `version` 并补充 `CHANGELOG.md`。

## 提交 PR

1. Fork 仓库并创建分支。
2. 说明改动动机、影响范围与验证方式。
3. 确保 CI 通过；如有新脚本，补一条 unittest。
4. 不提交 `~/vulbox-src-2026/` 下的真实台账与证据。
