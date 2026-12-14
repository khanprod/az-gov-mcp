#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MCP stdio server: in-force Azerbaijani law (e-qanun.az) and official state texts (president.az, mfa.gov.az)."""
import json, sys

from . import eqanun, resmi

EN = {
    "eqanun_akt": "Act details and legal status from e-qanun.az.",
    "eqanun_madde": "Verbatim in-force text of an article (Maddə) of an act.",
    "eqanun_bend": "Verbatim text of a numbered clause (bənd) in Cabinet or Presidential acts.",
    "eqanun_axtar": "Find the articles of an act that contain a word.",
    "president_axtar": "Search president.az for official titles and document links.",
    "president_metn": "Clean text of a president.az page.",
    "mfa_metn": "Clean text of a mfa.gov.az page.",
    "olke_adi": "Official Azerbaijani name of a state, full and short form.",
}
TOOLS = [dict(t, description=f"{EN[t['name']]} / {t['description']}") for t in eqanun.TOOLS + resmi.TOOLS]
EQ = {t["name"] for t in eqanun.TOOLS}


def call(name, args):
    if name in EQ:
        return eqanun.cagir(name, args)
    if name in resmi.CAGIR:
        return resmi.CAGIR[name](args)
    return {"xeta": f"unknown tool: {name}"}


def handle(req):
    mid, method = req.get("id"), req.get("method")
    if method == "initialize":
        result = {"protocolVersion": "2024-11-05", "capabilities": {"tools": {}},
                  "serverInfo": {"name": "az-gov-mcp", "version": "0.1.0"}}
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call":
        p = req.get("params", {})
        try:
            out = call(p.get("name"), p.get("arguments", {}))
        except Exception as e:
            out = {"xeta": str(e)}
        result = {"content": [{"type": "text", "text": json.dumps(out, ensure_ascii=False, indent=1)}]}
    elif method and method.startswith("notifications/"):
        return None
    else:
        result = {}
    return None if mid is None else {"jsonrpc": "2.0", "id": mid, "result": result}


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            continue
        resp = handle(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
