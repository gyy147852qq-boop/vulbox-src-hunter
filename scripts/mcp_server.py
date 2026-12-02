#!/usr/bin/env python3
"""vulbox-src-hunter 的 stdio MCP Server。

只暴露本地台账/开工锁工具，不发出任何打到目标的请求。
输入/输出均为 JSON-RPC 2.0，一行一条消息。仅依赖 Python 标准库。
"""
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE

TOOLS = [
    {
        "name": "ledger_check",
        "description": "只读查重：按厂商名/域名/UID 查询本地 ledger.jsonl。退出码 0=可开工，3=已挖过，4=疑似。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "term": {"type": "string", "description": "厂商名、域名或 UID"},
                "no_scan": {"type": "boolean", "description": "忽略本机目录疑似命中", "default": False},
            },
            "required": ["term"],
        },
    },
    {
        "name": "ledger_stats",
        "description": "只读统计台账中各结论的条数。",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "claim_status",
        "description": "只读查看当前有效的开工锁。",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "claim_vendor",
        "description": "认领厂商并创建工作目录（会修改本地状态，请确认后再调用）。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "vendor": {"type": "string", "description": "厂商名"},
                "dirname": {"type": "string", "description": "可选工作目录名"},
                "force": {"type": "boolean", "description": "目录已有文件时强制继续", "default": False},
            },
            "required": ["vendor"],
        },
    },
    {
        "name": "release_vendor",
        "description": "释放指定厂商的开工锁。",
        "inputSchema": {
            "type": "object",
            "properties": {"vendor": {"type": "string", "description": "厂商名"}},
            "required": ["vendor"],
        },
    },
]


def run_script(filename, args, timeout=30):
    """调用现有 CLI 脚本，避免重复实现业务逻辑。"""
    env = os.environ.copy()
    cmd = [sys.executable, str(SCRIPTS / filename)] + [str(a) for a in args]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"exit_code": 124, "stdout": "", "stderr": f"timeout after {timeout}s"}
    return {
        "exit_code": proc.returncode,
        "stdout": proc.stdout.strip(),
        "stderr": proc.stderr.strip(),
    }


def call_tool(name, arguments):
    arguments = arguments or {}
    if name == "ledger_check":
        term = arguments.get("term")
        if not term:
            return {"exit_code": 2, "stdout": "", "stderr": "term is required"}
        args = ["check", term]
        if arguments.get("no_scan"):
            args.append("--no-scan")
        return run_script("ledger.py", args)
    if name == "ledger_stats":
        return run_script("ledger.py", ["stats"])
    if name == "claim_status":
        return run_script("vb.py", ["-status"])
    if name == "claim_vendor":
        vendor = arguments.get("vendor")
        if not vendor:
            return {"exit_code": 2, "stdout": "", "stderr": "vendor is required"}
        args = [vendor]
        if arguments.get("dirname"):
            args += ["--dir", arguments["dirname"]]
        if arguments.get("force"):
            args.append("-f")
        return run_script("vb.py", args)
    if name == "release_vendor":
        vendor = arguments.get("vendor")
        if not vendor:
            return {"exit_code": 2, "stdout": "", "stderr": "vendor is required"}
        return run_script("vb.py", ["-done", vendor])
    return {"exit_code": 2, "stdout": "", "stderr": f"unknown tool: {name}"}


def handle(message):
    """处理一条 JSON-RPC 消息；通知类消息返回 None。"""
    if not isinstance(message, dict):
        return {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "invalid request"}}

    msg_id = message.get("id")
    method = message.get("method")

    if "id" not in message:
        return None

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": "vulbox-src-hunter", "version": "1.1.0"},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = message.get("params") or {}
        name = params.get("name")
        arguments = params.get("arguments") or {}
        result = call_tool(name, arguments)
        text = json.dumps(result, ensure_ascii=False, indent=2)
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {
                "content": [{"type": "text", "text": text}],
                "isError": result.get("exit_code", 0) != 0,
            },
        }
    return {
        "jsonrpc": "2.0",
        "id": msg_id,
        "error": {"code": -32601, "message": f"method not found: {method}"},
    }


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            message = json.loads(line)
            response = handle(message)
        except json.JSONDecodeError as exc:
            response = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32700, "message": f"parse error: {exc}"},
            }
        except Exception as exc:  # noqa: BLE001 - MCP 边界必须把异常转成协议错误
            response = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32603, "message": f"internal error: {exc}"},
            }
        if response is not None:
            sys.stdout.write(json.dumps(response, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
