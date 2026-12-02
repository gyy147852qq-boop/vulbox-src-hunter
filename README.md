# vulbox-src-hunter

漏洞盒子（VulBox）SRC 漏洞挖掘 Agent Skill：开工查重、授权范围确认、被动侦察、人在环验证、同源合并、报告与填表、台账入库。AI 负责情报与文档，所有打到目标的请求由用户本人发出并回贴原始响应。

可作为 **WorkBuddy Skill**、**Qoder Skill** 使用，并附带一个可选的 **stdio MCP Server**，用于查询/维护本地台账与开工锁。

![流程示意](assets/demo-flow.svg)

## 安装

### WorkBuddy

```bash
git clone https://github.com/gyy147852qq-boop/vulbox-src-hunter.git ~/.workbuddy/skills/vulbox-src-hunter
```

### Qoder CLI / IDE（国际版）

```bash
# 用户级（所有项目可用）
git clone https://github.com/gyy147852qq-boop/vulbox-src-hunter.git ~/.qoder/skills/vulbox-src-hunter

# 或项目级（仅当前项目）
git clone https://github.com/gyy147852qq-boop/vulbox-src-hunter.git .qoder/skills/vulbox-src-hunter
```

运行中的会话执行 `/skills reload`，然后输入 `/skills` 或问 “What Skills are available?” 验证是否加载。

### Qoder CN CLI

```bash
git clone https://github.com/gyy147852qq-boop/vulbox-src-hunter.git ~/.qoder-cn/skills/vulbox-src-hunter
```

## 快速开始

从技能目录运行：

```bash
# 1. 开工查重：0 可开工 / 3 已挖过 / 4 疑似
scripts/vb-check.cmd "厂商名"

# 2. 抢锁建目录
scripts/vb.cmd "厂商名"

# 3. 核对项目页 scope、被动侦察、生成候选清单
#    AI 写请求批次，用户本人发包并回贴完整响应

# 4. 收尾写台账并释放锁
python scripts/ledger.py add --vendor "官方全名" --uid 123 --domain example.com \
  --dir example.com --verdict HIT --severity 高 --note "一句话结论"
scripts/vb.cmd -done "厂商名"
```

完整可复制 Prompt 与演练流程见 [EXAMPLES.md](EXAMPLES.md)。

## 目录结构

```text
vulbox-src-hunter/
├── SKILL.md                     # 主流程：铁律 + 阶段 -1~7 + 人在环验证
├── EXAMPLES.md                  # 安装/演练/验证示例
├── README.md
├── CHANGELOG.md
├── CONTRIBUTING.md
├── mcp-config.example.json      # Qoder Plugin 的 MCP 声明示例
├── assets/
│   ├── demo-flow.svg            # 流程示意图
│   ├── report-template.md
│   ├── submit-table-template.md
│   └── lab/app.py               # 离线演练靶场（仅 127.0.0.1）
├── references/
│   ├── vulbox-rules.md
│   ├── vuln-playbook.md
│   └── cross-platform.md
├── scripts/
│   ├── ledger.py                # 查重台账
│   ├── vb.py / vb.cmd           # 开工锁
│   ├── vb-check.cmd
│   ├── recon.py                 # 被动/授权侦察
│   ├── mcp_server.py            # stdio MCP Server
│   └── run-tests.cmd
└── tests/
    └── test_scripts.py          # 标准库 unittest 冒烟测试
```

## Qoder Skill 与 MCP 适配

本仓库直接符合 Qoder Skill 规范：`SKILL.md` 含 `name`、`description`、`version` 元数据，辅助材料放在 `references/`、`assets/`、`scripts/`。

可选 MCP Server 只暴露本地台账/锁能力，不发出任何网络请求：

| 工具 | 作用 |
|---|---|
| `ledger_check` | 按厂商名/域名/UID 查重（只读） |
| `ledger_stats` | 台账统计（只读） |
| `claim_status` | 查看在跑的开工锁（只读） |
| `claim_vendor` | 认领厂商并建工作目录 |
| `release_vendor` | 释放开工锁 |

手工配置示例：

```json
{
  "mcpServers": {
    "vulbox-ledger": {
      "type": "stdio",
      "command": "python",
      "args": ["<技能目录>/scripts/mcp_server.py"]
    }
  }
}
```

打包为 Qoder Plugin 时可参考 [mcp-config.example.json](mcp-config.example.json)，把 `args[0]` 改为插件内相对路径。

## 安全边界

- 只测漏洞盒子项目页 scope 内的授权资产；范围外立即停止。
- 未验证的候选不得进报告；扫描器输出、指纹命中、AI 推测都只是线索。
- 人在环逐项授权；“一次性批准全部”无效。
- 最小影响：不拖库、不写业务数据、不 DoS、不绕 WAF、不碰真实用户隐私。
- 演练请用 `assets/lab/app.py`，不要把线上随便找的站点当靶场。

## 开发与测试

仅依赖 Python 标准库。测试用 `VULBOX_DATA_DIR` 指向临时目录，不会碰真实台账。

```bash
# Windows
scripts\run-tests.cmd

# 跨平台
python -m unittest discover -s tests -v
python -m py_compile scripts/*.py
```

## 来源与许可

- 本项目采用 MIT License，见 [LICENSE](LICENSE)。
- `scripts/recon.py` 与 `assets/lab/app.py` 改编自 `butian-src-hunter`（MIT），仅替换平台名称与授权说明；原许可条款随本仓库一并保留。
- 仅用于获得授权的安全测试。
