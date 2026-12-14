# Notes for coding agents

- Python standard library only; no new dependencies. Code must run on Python 3.10.
- `src/az_gov_mcp/server.py` is the MCP stdio loop and tool list, `eqanun.py` reads e-qanun.az, `resmi.py`
  reads president.az and mfa.gov.az and the bundled `data/country_names.json`.
- Tool output keys and tool names are in Azerbaijani and are part of the public interface: do not rename them.
- Returned legal text must be verbatim in-force text. Never paraphrase, translate or "clean up" source wording.
- Fetch only from the allow-listed hosts in `resmi.py`, keep the `az-gov-mcp` User-Agent, one page per call.
- Check: `PYTHONPATH=src python3 -m unittest -v tests.test_server` (offline). With network:
  `AZ_GOV_MCP_LIVE=1 PYTHONPATH=src python3 -m unittest tests.test_server.Live`.
