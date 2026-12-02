#!/usr/bin/env python3
"""漏洞盒子开工台账（跨平台查重，只读 check / 追加式 add）。

唯一真相：~/vulbox-src-2026/ledger.jsonl（JSONL，追加写，多会话并发安全）。
LEDGER.md / AGENT-PRELUDE.md 是自动生成的视图，禁止手改。

用法:
  python ledger.py check "厂商名|域名|UID"     # 退出码 0=可开工 3=已挖过 4=疑似
  python ledger.py add --vendor "官方全名" --uid 123 --domain example.com \
      --dir example.com --verdict HIT|ZERO|WITHDRAWN --severity 高 --note "一句话结论"
  python ledger.py stats | dirs | render

仅用 Python 标准库。
"""
import argparse
import json
import os
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

def data_dir():
    """数据目录：默认 ~/vulbox-src-2026，可用 VULBOX_DATA_DIR 覆盖（便于测试/多机同步）。"""
    override = os.environ.get("VULBOX_DATA_DIR")
    return Path(override).expanduser() if override else Path.home() / "vulbox-src-2026"


DATA = data_dir()
LEDGER = DATA / "ledger.jsonl"
VIEW = DATA / "LEDGER.md"
PRELUDE = DATA / "AGENT-PRELUDE.md"
SKIP_DIRS = {".git", ".claims", ".tmp", "__pycache__"}
VERDICTS = {"HIT", "ZERO", "WITHDRAWN"}


def norm(value):
    return str(value or "").strip().lower()


def load_records():
    if not LEDGER.exists():
        return []
    records = []
    for line in LEDGER.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return records


def matches(term, value):
    value = norm(value)
    if not value:
        return False
    return term == value or (len(term) >= 4 and term in value) or (len(value) >= 4 and value in term)


def suspicious_dirs(term):
    """本机有目录/过程文件但台账没记录 —— 多半是别名域名占的坑，需人眼核对。"""
    if not DATA.exists():
        return []
    found = []
    for entry in sorted(DATA.iterdir()):
        if not entry.is_dir() or entry.name in SKIP_DIRS or entry.name.startswith("."):
            continue
        if term in norm(entry.name):
            found.append(entry.name)
            continue
        try:
            for f in entry.iterdir():
                if f.is_file() and term in norm(f.name):
                    found.append(f"{entry.name}/{f.name}")
                    break
        except OSError:
            pass
    return found[:20]


def cmd_check(args):
    term = norm(args.term)
    if not term:
        print("[!] 查询词为空", file=sys.stderr)
        return 2
    records = load_records()
    hits = [r for r in records if any(matches(term, r.get(k)) for k in ("vendor", "uid", "domain", "dir"))]
    if hits:
        print(f"已挖过（ledger.jsonl 命中 {len(hits)} 条），换一家或只做增量：")
        for r in hits[-5:]:
            print(f"  - {r.get('vendor', '?')} uid={r.get('uid') or '-'} domain={r.get('domain') or '-'} "
                  f"dir={r.get('dir') or '-'} verdict={r.get('verdict', '?')} note={r.get('note', '')}")
        return 3
    dirs = suspicious_dirs(term)
    if dirs:
        print("疑似挖过（台账无记录，但本机目录/过程文件出现该名字）——先看这些目录再定：")
        for d in dirs:
            print(f"  - {DATA / d}")
        print("确认没挖过可加 --no-scan 重查；挖过请用 ledger.py add --dir ... 补台账。")
        if not args.no_scan:
            return 4
    print(f"NEW：台账无记录，可疑目录 {len(dirs)} 个。可开工（仍需按 SKILL.md 核对项目页 scope）。")
    return 0


def cmd_add(args):
    if args.verdict not in VERDICTS:
        print(f"[!] verdict 必须是 {sorted(VERDICTS)}", file=sys.stderr)
        return 2
    DATA.mkdir(parents=True, exist_ok=True)
    record = {
        "ts": datetime.now().astimezone().isoformat(timespec="seconds"),
        "vendor": args.vendor,
        "uid": args.uid or "",
        "domain": norm(args.domain) or "",
        "dir": args.dir or "",
        "verdict": args.verdict,
        "severity": args.severity or "",
        "note": args.note or "",
        "source": "vulbox-src-hunter",
    }
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    render_views(load_records())
    print(f"[ok] 已记台账：{record['vendor']} {args.verdict} → {LEDGER}")
    return 0


def render_views(records):
    DATA.mkdir(parents=True, exist_ok=True)
    lines = ["# 漏洞盒子开工台账（自动生成，勿手改）", "",
             f"共 {len(records)} 条。唯一真相：`ledger.jsonl`。", "",
             "| 时间 | 厂商 | UID | 域名 | 目录 | 结论 | 等级 | 备注 |", "|---|---|---|---|---|---|---|---|"]
    for r in reversed(records):
        cells = [r.get(k, "") or "-" for k in ("ts", "vendor", "uid", "domain", "dir", "verdict", "severity", "note")]
        lines.append("| " + " | ".join(str(c).replace("|", "/") for c in cells) + " |")
    VIEW.write_text("\n".join(lines) + "\n", encoding="utf-8")

    counts = Counter(r.get("verdict", "?") for r in records)
    pre = ["# 开工横幅（自动生成，勿手改）", "",
           "开工前必跑：`vb-check.cmd \"厂商名|域名|UID\"`（退出码 0 可开工 / 3 已挖过 / 4 疑似）。", "",
           f"台账统计：HIT={counts['HIT']} ZERO={counts['ZERO']} WITHDRAWN={counts['WITHDRAWN']}", "",
           "## 最近记录", ""]
    for r in records[-20:]:
        pre.append(f"- {r.get('ts', '')[:10]} {r.get('vendor', '?')} [{r.get('verdict', '?')}] {r.get('note', '')}")
    PRELUDE.write_text("\n".join(pre) + "\n", encoding="utf-8")


def cmd_render(args):
    records = load_records()
    render_views(records)
    print(f"[ok] 已重建 {VIEW} / {PRELUDE}（{len(records)} 条）")
    return 0


def cmd_stats(args):
    records = load_records()
    counts = Counter(r.get("verdict", "?") for r in records)
    print(f"台账共 {len(records)} 条：")
    for verdict, count in sorted(counts.items()):
        print(f"  {verdict}: {count}")
    return 0


def cmd_dirs(args):
    records = load_records()
    known = {norm(r.get("dir")) for r in records if r.get("dir")}
    if not DATA.exists():
        print("台账目录尚不存在")
        return 0
    missing = []
    for entry in sorted(DATA.iterdir()):
        if entry.is_dir() and entry.name not in SKIP_DIRS and not entry.name.startswith(".") and norm(entry.name) not in known:
            missing.append(entry.name)
    print(f"未记台账的目录 {len(missing)} 个：" if missing else "所有目录均已记录")
    for name in missing:
        print(f"  - {DATA / name}")
    return 0


def main():
    ap = argparse.ArgumentParser(description="漏洞盒子开工台账")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("check", help="查重（只读）")
    p.add_argument("term", help="厂商名|域名|UID")
    p.add_argument("--no-scan", action="store_true", help="忽略本机目录疑似命中（确认未挖过时用）")
    p.set_defaults(func=cmd_check)

    p = sub.add_parser("add", help="追加一条结论并刷新视图")
    p.add_argument("--vendor", required=True)
    p.add_argument("--uid", default="")
    p.add_argument("--domain", default="")
    p.add_argument("--dir", default="")
    p.add_argument("--verdict", required=True, choices=sorted(VERDICTS))
    p.add_argument("--severity", default="")
    p.add_argument("--note", default="")
    p.set_defaults(func=cmd_add)

    for name, func, help_text in (("render", cmd_render, "重建两个视图"),
                                  ("stats", cmd_stats, "按结论统计"),
                                  ("dirs", cmd_dirs, "列出未记录的目录")):
        p = sub.add_parser(name, help=help_text)
        p.set_defaults(func=func)

    args = ap.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
