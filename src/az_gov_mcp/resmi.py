#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Rəsmi mənbələr mühərriki: president.az, mfa.gov.az, dövlət adları.

Adlandırma mənbəyi: vəzifə titulu, qurum və hadisə adı president.az-dan,
dövlət adı mfa.gov.az-dan gələn yerli siyahıdan. Yaddaşdan yazılmır.
"""
import html, json, re, sys, urllib.parse, urllib.request, pathlib

HDR = {"User-Agent": "az-gov-mcp/0.1 (+https://github.com/khanprod/az-gov-mcp)"}
OLKE = pathlib.Path(__file__).parent / "data" / "country_names.json"


def _al(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=HDR), timeout=60) as r:
        return r.read().decode("utf-8", "replace")


def _metn(raw):
    x = re.sub(r"<script.*?</script>|<style.*?</style>", "", raw, flags=re.S)
    x = re.sub(r"</?(p|br|div|tr|td|li|h[1-6])\b[^>]*>", " ", x, flags=re.I)
    x = html.unescape(re.sub(r"<[^>]+>", "", x))
    return re.sub(r"\s+", " ", x).strip()


def president_axtar(soz):
    raw = _al("https://president.az/az/search?q=" + urllib.parse.quote(soz))
    linkler = re.findall(r'href="(/az/articles/view/(\d+))"', raw)
    basliqlar = re.findall(r'href="/az/articles/view/\d+"[^>]*>([^<]{10,200})<', raw)
    out = []
    for (yol, nom), bas in zip(linkler, basliqlar + [""] * len(linkler)):
        out.append({"url": "https://president.az" + yol, "id": nom, "basliq": bas.strip()})
    return {"soz": soz, "tapilan": len(out), "neticeler": out[:15]}


def president_metn(url):
    if not url.startswith("https://president.az/"):
        return {"xeta": "yalnız president.az ünvanı"}
    return {"url": url, "metn": _metn(_al(url))[:12000]}


def mfa_metn(url):
    if not url.startswith("https://mfa.gov.az/"):
        return {"xeta": "yalnız mfa.gov.az ünvanı"}
    return {"url": url, "metn": _metn(_al(url))[:12000]}


def olke_adi(ad):
    if not OLKE.exists():
        return {"xeta": "az_country_names.json tapılmadı"}
    d = json.loads(OLKE.read_text(encoding="utf-8"))
    ad_k = ad.lower()
    qisa = d.get("short_form_for_citizenship", {})
    tap = [{"tam_ad": tam, "qisa_ad": qisa.get(tam, tam), "region": info.get("region")}
           for tam, info in d.get("official_full", {}).items()
           if ad_k in tam.lower() or ad_k in qisa.get(tam, "").lower()]
    return {"sorgu": ad, "tapilan": len(tap), "neticeler": tap[:10]}


TOOLS = [
    {"name": "president_axtar", "description": "president.az-da axtarış: rəsmi başlıq və sənəd linki.",
     "inputSchema": {"type": "object", "properties": {"soz": {"type": "string"}}, "required": ["soz"]}},
    {"name": "president_metn", "description": "president.az səhifəsinin təmiz mətni.",
     "inputSchema": {"type": "object", "properties": {"url": {"type": "string"}}, "required": ["url"]}},
    {"name": "mfa_metn", "description": "mfa.gov.az səhifəsinin təmiz mətni.",
     "inputSchema": {"type": "object", "properties": {"url": {"type": "string"}}, "required": ["url"]}},
    {"name": "olke_adi", "description": "Dövlətin rəsmi Azərbaycanca adı (mfa.gov.az əsaslı yerli siyahı).",
     "inputSchema": {"type": "object", "properties": {"ad": {"type": "string"}}, "required": ["ad"]}},
]
CAGIR = {"president_axtar": lambda a: president_axtar(a["soz"]),
         "president_metn": lambda a: president_metn(a["url"]),
         "mfa_metn": lambda a: mfa_metn(a["url"]),
         "olke_adi": lambda a: olke_adi(a["ad"])}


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
                     "serverInfo": {"name": "resmi", "version": "1.0.0"}}
        elif metod == "tools/list":
            cavab = {"tools": TOOLS}
        elif metod == "tools/call":
            p = req.get("params", {})
            try:
                netice = CAGIR[p["name"]](p.get("arguments", {}))
            except Exception as e:
                netice = {"xeta": str(e)}
            cavab = {"content": [{"type": "text", "text": json.dumps(netice, ensure_ascii=False, indent=1)}]}
        elif metod and metod.startswith("notifications/"):
            continue
        else:
            cavab = {}
        if mid is not None:
            sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": mid, "result": cavab}, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
