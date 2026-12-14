# az-gov-mcp

[![tests](https://github.com/khanprod/az-gov-mcp/actions/workflows/tests.yml/badge.svg)](https://github.com/khanprod/az-gov-mcp/actions/workflows/tests.yml)

An MCP server that gives AI assistants the in-force text of Azerbaijani law and official state wording, read
live from the primary sources: [e-qanun.az](https://e-qanun.az), [president.az](https://president.az) and
[mfa.gov.az](https://mfa.gov.az). No API keys, no dependencies beyond the Python standard library.

Language models misquote legal articles and invent official titles. This server lets them cite the source.

## Tools

| Tool | Returns |
|---|---|
| `eqanun_akt` | Title, number, adoption date and legal status of an act |
| `eqanun_madde` | Verbatim in-force text of an article (Maddə) |
| `eqanun_bend` | Verbatim text of a numbered clause (bənd) in Cabinet or Presidential acts |
| `eqanun_axtar` | Articles of an act that contain a word |
| `president_axtar` | president.az search: official titles and document links |
| `president_metn` | Clean text of a president.az page |
| `mfa_metn` | Clean text of a mfa.gov.az page |
| `olke_adi` | Official Azerbaijani name of a state, full and short form (195 states) |

e-qanun.az pages mix cp1254 bytes into UTF-8, keep repealed clauses as struck-through text and repeat earlier
wordings in footnotes. The server handles all three, so `eqanun_madde` returns only the current text.

`framework_id` is the number in an e-qanun.az link: the Constitution is `https://e-qanun.az/framework/897`.

`olke_adi` reads a bundled list of official state names compiled from the country pages of mfa.gov.az, with
president.az for states mfa.gov.az does not list (compiled 10 September 2026). Every other tool fetches live.

## Disclaimer

This is an unofficial, independent project and is not affiliated with or endorsed by the Government of the
Republic of Azerbaijan or the operators of e-qanun.az, president.az or mfa.gov.az. The authoritative text is
the one published on those sites, so check it there before relying on it. The server identifies itself with the
User-Agent `az-gov-mcp/0.1` and fetches one page per tool call. Requests for act text carry `e-qanun.az` as
the Referer, because e-qanun.az serves its document files only to links from its own pages.

## Install

```bash
pip install git+https://github.com/khanprod/az-gov-mcp
```

Claude Code:

```bash
claude mcp add az-gov -- az-gov-mcp
```

Claude Desktop or any MCP client (`claude_desktop_config.json`):

```json
{ "mcpServers": { "az-gov": { "command": "az-gov-mcp" } } }
```

## Tests

```bash
PYTHONPATH=src python3 -m unittest -v tests.test_server
AZ_GOV_MCP_LIVE=1 PYTHONPATH=src python3 -m unittest tests.test_server.Live
```

## Azərbaycanca

AI köməkçilərinə qüvvədə olan qanun mətnini və rəsmi adlandırmanı birbaşa e-qanun.az, president.az və
mfa.gov.az mənbələrindən verən MCP serveri. Maddə və bənd mətni hərfi hərfinə, ləğv edilmiş bəndlər çıxarılmış
şəkildə qaytarılır.

Layihə qeyri-rəsmidir və Azərbaycan Respublikasının dövlət orqanları ilə bağlı deyil. Rəsmi mətn e-qanun.az,
president.az və mfa.gov.az saytlarında dərc olunan mətndir.

## License

MIT
