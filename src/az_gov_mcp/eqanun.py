#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""e-qanun.az mühərriki: MCP stdio serveri.

Qüvvədə olan mətni birbaşa e-qanun.az-dan verir. Səhifələr UTF-8 içində
cp1254 baytları daşıyır, ləğv edilmiş bəndlər üstüxətli saxlanılır və
maddənin əvvəlki redaksiyası qeydlərdə təkrarlanır: üçü də burada həll olunur.
"""
import ast, html, json, re, sys, time, urllib.request

API = "https://api.e-qanun.az/framework/{}"
HDR = {"User-Agent": "az-gov-mcp/0.1 (+https://github.com/khanprod/az-gov-mcp)", "Referer": "https://e-qanun.az/"}
KES = re.compile(r"EDİLMİŞ DƏYİŞİKLİK VƏ ƏLAVƏLƏRİN SİYAHISI|İSTİFADƏ OLUNMUŞ MƏNBƏ SƏNƏDLƏRİNİN SİYAHISI")
MADDE = re.compile(r"Maddə\s+(\d+(?:[-.]\d+)*)\s*\.?\s*")
BEND = re.compile(r"(?<![\d.])(\d{1,2}(?:\.\d{1,2}){1,3})\.\s")
_kes = {}


def _decode(b):
    parcalar, i = [], 0
    while i < len(b):
        try:
            parcalar.append(b[i:].decode("utf-8"))
            break
        except UnicodeDecodeError as e:
            parcalar.append(b[i:i + e.start].decode("utf-8"))
            parcalar.append(b[i + e.start:i + e.end].decode("cp1254", "replace"))
            i += e.end
    return "".join(parcalar)


def _al(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=HDR), timeout=90) as r:
        return _decode(r.read())


def _metn(raw):
    x = re.sub(r"<script.*?</script>|<style.*?</style>", "", raw, flags=re.S)
    x = re.sub(r"<s\b[^>]*>.*?</s>", " ", x, flags=re.S | re.I)
    x = re.sub(r"</?(p|br|div|tr|td|th|li|ul|ol|table|h[1-6])\b[^>]*>", " ", x, flags=re.I)
    x = html.unescape(re.sub(r"<[^>]+>", "", x))
    x = x.replace("\xa0", " ").replace("‑", "-")
    x = re.sub(r"\[\d+\]", " ", x)
    x = re.sub(r"\s?KM\d\b", "", x).replace("¹", "№")
    return re.sub(r"\s+", " ", x).strip()


def akt(fid):
    if fid in _kes:
        return _kes[fid]
    d = json.loads(_al(API.format(fid)))["data"]
    o = ast.literal_eval(d) if isinstance(d, str) else d
    r = o["requisite"]
    t = _metn(_al(o["htmlUrl"]))
    k = [m for m in KES.finditer(t) if m.start() > len(t) * 0.55]
    if k:
        t = t[:k[0].start()]
    hits = list(MADDE.finditer(t))
    mad = {}
    for i, m in enumerate(hits):
        son = hits[i + 1].start() if i + 1 < len(hits) else len(t)
        mad.setdefault(m.group(1), t[m.end():son].strip())
    bhits = list(BEND.finditer(t))
    ben = {}
    for i, m in enumerate(bhits):
        nom = m.group(1)
        derinlik = nom.count(".")
        son = len(t)
        for j in range(i + 1, len(bhits)):
            if bhits[j].group(1).count(".") <= derinlik:
                son = bhits[j].start()
                break
        ben.setdefault(nom, t[m.end():son].strip())
    out = {"id": fid, "ad": r["title"], "nomre": r["citation"], "qebul_tarixi": r["acceptDate"],
           "status": r["statusName"], "url": f"https://e-qanun.az/framework/{fid}",
           "cekilme": time.strftime("%d.%m.%Y"), "maddeler": mad, "bendler": ben}
    _kes[fid] = out
    return out


TOOLS = [
    {"name": "eqanun_akt", "description": "Aktın rekvizitləri və statusu (e-qanun.az).",
     "inputSchema": {"type": "object", "properties": {"framework_id": {"type": "integer"}},
                     "required": ["framework_id"]}},
    {"name": "eqanun_madde", "description": "Maddənin qüvvədə olan rəsmi mətni, hərfi hərfinə.",
     "inputSchema": {"type": "object", "properties": {"framework_id": {"type": "integer"},
                                                     "madde": {"type": "string"}},
                     "required": ["framework_id", "madde"]}},
    {"name": "eqanun_bend", "description": "Nazirlər Kabineti və Prezident aktlarının bəndi.",
     "inputSchema": {"type": "object", "properties": {"framework_id": {"type": "integer"},
                                                     "bend": {"type": "string"}},
                     "required": ["framework_id", "bend"]}},
    {"name": "eqanun_axtar", "description": "Mətn daxilində axtarış: verilmiş sözü daşıyan maddələr.",
     "inputSchema": {"type": "object", "properties": {"framework_id": {"type": "integer"},
                                                     "soz": {"type": "string"}},
                     "required": ["framework_id", "soz"]}},
]


def cagir(ad, args):
    a = akt(int(args["framework_id"]))
    if ad == "eqanun_akt":
        return {k: a[k] for k in ("id", "ad", "nomre", "qebul_tarixi", "status", "url", "cekilme")}
    if ad == "eqanun_madde":
        n = str(args["madde"])
        if n not in a["maddeler"]:
            return {"xeta": f"maddə {n} tapılmadı", "movcud": sorted(a['maddeler'])[:40]}
        return {"akt": a["ad"], "status": a["status"], "maddə": n,
                "metn": a["maddeler"][n], "url": a["url"], "cekilme": a["cekilme"]}
    if ad == "eqanun_bend":
        n = str(args["bend"])
        if n not in a["bendler"]:
            return {"xeta": f"bənd {n} tapılmadı", "movcud": sorted(a['bendler'])[:40]}
        return {"akt": a["ad"], "status": a["status"], "bənd": n,
                "metn": a["bendler"][n], "url": a["url"], "cekilme": a["cekilme"]}
    if ad == "eqanun_axtar":
        soz = args["soz"].lower()
        tap = [{"maddə": n, "parca": t[:300]} for n, t in a["maddeler"].items() if soz in t.lower()]
        return {"akt": a["ad"], "tapilan": len(tap), "neticeler": tap[:20]}
    return {"xeta": f"naməlum alət: {ad}"}


def main():
    for setir in sys.stdin:
        setir = setir.strip()
        if not setir:
            continue
        try:
            req = json.loads(setir)
        except json.JSONDecodeError:
            continue
        mid, metod = req.get("id"), req.get("method")
        if metod == "initialize":
            cavab = {"protocolVersion": "2024-11-05", "capabilities": {"tools": {}},
                     "serverInfo": {"name": "eqanun", "version": "1.0.0"}}
        elif metod == "tools/list":
            cavab = {"tools": TOOLS}
        elif metod == "tools/call":
            p = req.get("params", {})
            try:
                netice = cagir(p.get("name"), p.get("arguments", {}))
            except Exception as e:
                netice = {"xeta": str(e)}
            cavab = {"content": [{"type": "text",
                                  "text": json.dumps(netice, ensure_ascii=False, indent=1)}]}
        elif metod and metod.startswith("notifications/"):
            continue
        else:
            cavab = {}
        if mid is not None:
            sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": mid, "result": cavab},
                                        ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
