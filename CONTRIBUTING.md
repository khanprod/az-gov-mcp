# Contributing

Bug reports and pull requests are welcome. The most useful reports name the e-qanun.az `framework_id` and the
article or clause that came back wrong, with the text you expected.

- The server uses only the Python standard library. Please keep it that way.
- Run the offline tests before a pull request: `PYTHONPATH=src python3 -m unittest -v tests.test_server`.
- Run the live test when you change parsing: `AZ_GOV_MCP_LIVE=1 PYTHONPATH=src python3 -m unittest tests.test_server.Live`.
- Keep requests light: one page per tool call, no crawling, the `az-gov-mcp` User-Agent.
- New state names in `country_names.json` need the mfa.gov.az or president.az page they come from.
