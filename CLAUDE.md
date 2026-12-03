# pandex-mcp

Public listing of the Pandex MCP server (`https://api.pandex.io/mcp`, streamable HTTP, six read-only tools) and its Claude Code plugin. The server itself is served by the engine (`pandex-io/pandex`, `src/node`); this repo holds no server code.

## Layout
- `README.md` connect instructions and tool list (public)
- `.claude-plugin/` `marketplace.json`, `plugin.json` for `/plugin install pandex@pandex`
- `skills/legal-research/` the skill shipped with the plugin
- `.mcp.json` MCP config used by the plugin
- `server.json` entry in the MCP Registry (`io.pandex/law`)
- `bench/` question set and scripts (`run.py`, `sample.py`, `score.py`), results in `bench/results`; see `bench/README.md`

## Secrets
None in this repo. Never commit a `px_` key; use `YOUR_KEY` placeholders in docs.

## Invariants
- Coverage figures and tool names in `README.md` and `server.json` must match what api.pandex.io serves.
- Bump `server.json` `version` when its entry changes.
