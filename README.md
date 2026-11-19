# vulbox-src-hunter（漏洞盒子 SRC 挖掘技能）

WorkBuddy 用户级技能，专门面向 **漏洞盒子（VulBox）** 授权 SRC / 公益 SRC / 通用漏洞。结构上对齐本机补天技能（阶段 -1~7 + 铁律 + 查重台账 + 验证关卡 + 报告模板），但**不修改补天技能**。

## 与补天技能的关键区别

| 维度 | 补天 | 本技能（漏洞盒子） |
|---|---|---|
| 授权 | 平台收录核实后 AI 可逐条确认执行 | 授权凭证在平台侧：**AI 构造请求，用户本人发包并回贴原始响应**（人在环） |
| 查重 | `bt-check.cmd` / `~/butian-src-2026/ledger.jsonl` | `vb-check.cmd` / `~/vulbox-src-2026/ledger.jsonl`（独立台账，一洞一投） |
| 等级 | DREAD 双轨 | CVSS + 平台严重/高危/中危/低危；赏金以项目页为准 |
| 合并 | 按补天口径 | FAQ id=79：同一漏洞源多问题算 1 个；前后关联漏洞合并 |
| SQLi 证明 | 取库名即达标 | **须注出 1 条数据证明危害，严禁拖库** |

## 目录

- `SKILL.md`：主流程（铁律 + 阶段 -1~7 + 批次/回贴格式）
- `references/vulbox-rules.md`：平台规则、评级、重复合并、报告标准、官方链接
- `references/vuln-playbook.md`：各漏洞类型验证手法、误报特征、最小影响红线
- `references/cross-platform.md`：台账/开工锁契约与验收命令
- `assets/report-template.md`、`assets/submit-table-template.md`：报告与填表模板
- `assets/lab/app.py`：离线演练靶场（仅 127.0.0.1）
- `scripts/ledger.py`、`vb.py`、`vb-check.cmd`、`vb.cmd`、`recon.py`：查重、开工锁、侦察

## 快速开始

1. 用户提供厂商名/UID 或由 AI 从项目大厅选一家；跑 `vb-check.cmd "厂商名"`（0 可开工 / 3 换一家 / 4 疑似）。
2. `vb.cmd "厂商名"` 抢锁建目录；核对项目页 scope/时间窗，写 `out/01-authorization.md`。
3. 被动侦察 → 候选清单 → **人在环验证**（请求批次 5~10 条，用户贴回完整报文）→ 报告/填表。
4. `ledger.py add` 留痕，`vb.cmd -done` 释放锁，git commit（push 前问用户）。

规则会变；开工前按 `references/vulbox-rules.md` 末尾链接重新核对项目页与 FAQ。

## 来源与许可

- 本项目采用 **MIT License**（见 `LICENSE`）。
- `scripts/recon.py` 与 `assets/lab/app.py` 改编自 **butian-src-hunter**（MIT，Copyright (c) 2026 butian-src-hunter contributors），仅替换平台名称与授权说明；原许可条款随本仓库一并保留。
- 仅用于获得授权的安全测试：漏洞盒子收录项目、自有资产或明确授权的靶场。授权门禁、最小影响、人在环确认是本软件的组成部分。
