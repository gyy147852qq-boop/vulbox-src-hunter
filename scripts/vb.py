#!/usr/bin/env python3
"""漏洞盒子开工锁：抢锁/释放/状态（配套 vb.cmd）。

锁目录：~/vulbox-src-2026/.claims/<slug>.json，4 小时自动过期。
用法:
  python vb.py "厂商名" [--dir 目录名] [-f]    # 抢锁 + 建工作目录
  python vb.py -status                          # 查看在跑的锁
  python vb.py -done "厂商名"                    # 释放锁
退出码：0 成功 / 2 目录已有文件需确认 / 3 已有锁 SKIP。
"""
import json
import os
import re
import sys
import time
from pathlib import Path


def data_dir():
    """数据目录：默认 ~/vulbox-src-2026，可用 VULBOX_DATA_DIR 覆盖（便于测试/多机同步）。"""
    override = os.environ.get("VULBOX_DATA_DIR")
    return Path(override).expanduser() if override else Path.home() / "vulbox-src-2026"


DATA = data_dir()
CLAIMS = DATA / ".claims"
EXPIRY = 4 * 3600


def slugify(vendor):
    s = str(vendor).strip().lower()
    s = re.sub(r'[<>:"/\\|?*\s]+', "_", s)
    return s.strip("._")[:80] or "unnamed"


def lock_path(vendor):
    return CLAIMS / (slugify(vendor) + ".json")


def active_lock(vendor):
    path = lock_path(vendor)
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None
    if time.time() - data.get("ts", 0) < EXPIRY:
        return data
    path.unlink(missing_ok=True)  # 过期自动清理
    return None


def cmd_claim(vendor, dirname, force):
    if not vendor:
        print("[!] 缺少厂商名", file=sys.stderr)
        return 2
    lock = active_lock(vendor)
    if lock:
        remain = int(EXPIRY - (time.time() - lock.get("ts", 0)))
        print(f"SKIP：{vendor} 已有开工锁（剩余约 {remain // 60} 分钟，目录 {lock.get('dir')}）")
        return 3
    target = DATA / (dirname or slugify(vendor))
    if target.exists():
        files = [str(p) for p in target.iterdir() if p.is_file() and not p.name.startswith(".")]
        if files and not force:
            print(f"STOP：工作目录已存在且有文件 —— {target}")
            for f in files[:20]:
                print(f"  - {f}")
            print("确认真要接着做：vb.cmd \"厂商名\" -f；已挖完请补台账，别重挖。")
            return 2
    DATA.mkdir(parents=True, exist_ok=True)
    CLAIMS.mkdir(parents=True, exist_ok=True)
    target.mkdir(parents=True, exist_ok=True)
    lock_path(vendor).write_text(json.dumps({
        "vendor": vendor,
        "dir": target.name,
        "ts": time.time(),
        "time": time.strftime("%Y-%m-%d %H:%M:%S"),
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[ok] 已认领 {vendor} → {target}（锁 4 小时，收工 vb.cmd -done \"{vendor}\"）")
    return 0


def cmd_done(vendor):
    if not vendor:
        print("[!] 缺少厂商名", file=sys.stderr)
        return 2
    path = lock_path(vendor)
    if path.exists():
        path.unlink()
        print(f"[ok] 已释放 {vendor} 的开工锁")
    else:
        print(f"[i] {vendor} 没有有效锁")
    return 0


def cmd_status():
    if not CLAIMS.exists():
        print("当前没有开工锁")
        return 0
    now = time.time()
    active = 0
    for path in sorted(CLAIMS.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        remain = EXPIRY - (now - data.get("ts", 0))
        if remain <= 0:
            path.unlink(missing_ok=True)
            continue
        active += 1
        print(f"在跑：{data.get('vendor')} dir={data.get('dir')} 剩余 {int(remain // 60)} 分钟")
    if not active:
        print("当前没有开工锁")
    return 0


def main():
    argv = list(sys.argv[1:])
    if not argv:
        print("用法：vb.py \"厂商名\" [--dir 目录名] [-f] | vb.py -status | vb.py -done \"厂商名\"")
        return 2
    mode = argv.pop(0)
    if mode in ("-status", "status"):
        return cmd_status()
    if mode in ("-done", "done"):
        return cmd_done(argv[0] if argv else "")
    force = "-f" in argv or "--force" in argv
    argv = [a for a in argv if a not in ("-f", "--force")]
    dirname = None
    if "--dir" in argv:
        i = argv.index("--dir")
        if i + 1 < len(argv):
            dirname = argv[i + 1]
            del argv[i:i + 2]
    return cmd_claim(mode, dirname, force)


if __name__ == "__main__":
    sys.exit(main())
