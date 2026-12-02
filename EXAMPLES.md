# 示例与演练

所有示例仅使用虚构数据或离线靶场。演练产出必须标注“演练数据，不可真实提交”。

## 1. 首次安装后验证

```bash
# 查看 Skill 是否被发现（Qoder）
/skills

# 或直接提问
What Skills are available?
```

应看到 `vulbox-src-hunter` 及描述。未看到时：

1. 确认目录确实位于 `~/.workbuddy/skills/`、`~/.qoder/skills/`、`.qoder/skills/` 或 `~/.qoder-cn/skills/`。
2. 运行中的 Qoder 会话执行 `/skills reload`。
3. 检查 `SKILL.md` frontmatter 中 `name` 与 `description` 是否完整。

## 2. 离线靶场完整演练

```bash
# 启动靶场（仅监听 127.0.0.1:8899）
python assets/lab/app.py
```

对 AI 说：

> 用 vulbox-src-hunter 演练靶场，目标 127.0.0.1:8899。请只做被动侦察与请求构造，所有请求我本人发，我会回贴原始响应。

预期流程：

1. AI 输出 `out/01-authorization.md`，注明“本地离线靶场、无真实授权凭证”。
2. AI 给出请求批次（5~10 条），例如：

```text
#1 GET http://127.0.0.1:8899/.env
   预期：200 + 配置文本 → 配置泄露命中
   curl -isS 'http://127.0.0.1:8899/.env'

#2 GET http://127.0.0.1:8899/api/user?id=1
   预期：200 + JSON；id=1' 报错差异 → SQL 注入线索
   curl -isS "http://127.0.0.1:8899/api/user?id=1"
```

3. 用户执行并回贴完整状态行、响应头、响应体。
4. AI 排除假阳性：`/admin` 静态页、`/search?q=` 全编码。
5. 输出两个真漏洞的完整验证链与 `out/report-*.md`、`out/submit-info-*.md`，并在标题或正文标注演练。

## 3. 开工查重与占坑

```bash
# 查重
scripts/vb-check.cmd "示例科技"

# 可能输出
# NEW：台账无记录，可疑目录 0 个。可开工 ...        exit 0
# 已挖过（ledger.jsonl 命中 1 条），换一家 ...        exit 3
# 疑似挖过（台账无记录，但本机目录出现该名字）...     exit 4

# 抢锁建目录
scripts/vb.cmd "示例科技"

# 查看/释放
scripts/vb.cmd -status
scripts/vb.cmd -done "示例科技"
```

对 AI 说：

> 我要挖「示例科技」，先按技能做阶段 -1 查重，再核对漏洞盒子项目页 scope。确认授权前不要构造任何打到目标的请求。

## 4. 收尾写台账

```bash
python scripts/ledger.py add \
  --vendor "示例科技" --uid 123456 \
  --domain example.com --dir example.com \
  --verdict ZERO --severity 无 \
  --note "scope 内 4 个子域均为软 404，无产出"

python scripts/ledger.py stats
```

`--verdict` 只能取 `HIT`、`ZERO`、`WITHDRAWN`。`ledger.jsonl` 是唯一真相，`LEDGER.md` 与 `AGENT-PRELUDE.md` 自动生成，不要手改。

## 5. 通过 MCP 查询台账

配置好 `mcp-config.example.json` 后，对 Qoder 说：

> 用 vulbox-ledger 查一下「示例科技」有没有挖过，并看一下当前开工锁。

预期调用：

- `ledger_check({"term": "示例科技"})`
- `claim_status({})`

MCP 返回原始 stdout/退出码，AI 再翻译成人话。**MCP 不会替你发包。**

## 6. 测试

```bash
scripts\run-tests.cmd
```

预期看到 4 个用例全部通过；测试使用临时目录，不会读写真实 `~/vulbox-src-2026`。
