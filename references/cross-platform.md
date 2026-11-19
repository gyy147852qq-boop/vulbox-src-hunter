# 漏洞盒子开工台账 / 开工锁契约

目的：多个平台、多个会话、多台机器同时挖漏洞盒子时，**开工前查重、收工后留痕**，避免重复投入。唯一真相是追加式 JSONL 台账；Markdown 只是自动生成的视图。

## 路径

| 用途 | 路径 |
|---|---|
| 台账（唯一真相） | `~/vulbox-src-2026/ledger.jsonl` |
| 自动生成视图（勿手改） | `~/vulbox-src-2026/LEDGER.md`、`~/vulbox-src-2026/AGENT-PRELUDE.md` |
| 厂商过程目录 | `~/vulbox-src-2026/<厂商简称或域名>/` |
| 开工锁 | `~/vulbox-src-2026/.claims/<slug>.json`（4 小时自动过期） |
| 脚本 | `<技能目录>/scripts/ledger.py`、`vb.py`、`vb-check.cmd`、`vb.cmd` |

该目录建议建为**私有 git 仓库**：别的机器 `git clone`/`git pull` 即得同一份台账与全部厂商目录。`push` 前问用户一声。

## 命令与退出码

```bash
# 查重（只读，入口是 Windows 薄包装；也可直接跑 Python）
vb-check.cmd "厂商名|域名|UID"
python <技能目录>/scripts/ledger.py check "厂商名|域名|UID"

# 全貌
python <技能目录>/scripts/ledger.py stats
python <技能目录>/scripts/ledger.py dirs
python <技能目录>/scripts/ledger.py render      # 幂等，重建两个视图

# 收工留痕（命中/零产出/放弃都要记）
python <技能目录>/scripts/ledger.py add --vendor "官方全名" --uid 123 \
    --domain example.com --dir example.com --verdict HIT \
    --severity 高 --note "搜索接口 SQL 注入，已提交"

# 开工锁
vb.cmd -status
vb.cmd "厂商名"            # 抢锁 + 建目录；已锁 SKIP(3)，目录有文件 STOP(2)
vb.cmd "厂商名" -f         # 确要认真续做时强制进入既有目录
vb.cmd -done "厂商名"      # 释放锁
```

`check` 退出码：`0` = 未挖过可开工；`3` = 台账已有结论（换一家或只做增量）；`4` = 疑似（本机目录/过程文件出现过该名字，先人工核对）。
`verdict` 取值：`HIT`（有命中）/ `ZERO`（挖过 0 条）/ `WITHDRAWN`（复核后撤回）。

## 纪律

1. 选厂商前**必跑** `vb-check.cmd`（或 `ledger.py check`），即使厂商已由用户指定。
2. 判定只认退出码与 `ledger.jsonl`；视图 `LEDGER.md` / `AGENT-PRELUDE.md` 仅供参考，禁止手改或另抄清单。
3. `ledger.py add` 自动刷新两个视图，不需手动 render；手动 render 幂等可重跑。
4. 0 条产出也建目录、也记台账（结论 + 候选淘汰理由），不是不留痕。
5. 敏感项（cookies、密钥、`*.sql`、二进制包）不入库；证据只留脱敏归档。
6. **一洞一投**：同一漏洞不要在补天、漏洞盒子等平台重复提交。`~/butian-src-2026/ledger.jsonl` 是补天的台账，可交叉参考，但不代替本台账。

## 验收（确认脚本可用）

```bash
python <技能目录>/scripts/ledger.py check "__smoke_test_vulbox__"   # 期望 0
python <技能目录>/scripts/ledger.py add --vendor "__smoke_test_vulbox__" --verdict ZERO --note "smoke"
python <技能目录>/scripts/ledger.py check "__smoke_test_vulbox__"   # 期望 3
# 测试后从 ledger.jsonl 删除该条（仅测试记录），再 render
```
