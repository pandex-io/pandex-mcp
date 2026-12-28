# pandex-mcp

Public listing of the Pandex MCP server (`https://api.pandex.io/mcp`, streamable HTTP, seven read-only tools), its Claude Code plugin and the package for OpenAI's plugin directory. The server itself is served by the engine (`pandex-io/pandex`, `src/node`); this repo holds no server code.

## Layout
- `README.md` connect instructions and tool list (public)
- `.claude-plugin/` `marketplace.json`, `plugin.json` for `/plugin install pandex@pandex`
- `skills/legal-research/` the skill shipped with the plugin
- `.mcp.json` MCP config used by the plugin
- `openai/` the package for OpenAI's plugin directory (platform.openai.com/plugins): `plugin.json` (the listing, the reviewers' test cases), `mcp.json` (the server and its sign-in addresses), `assets/`; `openai/build` checks them against OpenAI's limits and writes `dist/pandex-{version}.zip` with `skills/` in it. A change to the listing or the skill is a new `version` there and a new upload
- `server.json` entry in the MCP Registry (`io.pandex/law`)
- `bench/` question set and scripts (`run.py`, `sample.py`, `score.py`), results in `bench/results`; see `bench/README.md`

## Secrets
None in this repo. Never commit a `px_` key; use `YOUR_KEY` placeholders in docs.

## Invariants
- Coverage figures and tool names in `README.md` and `server.json` must match what api.pandex.io serves.
- Bump `server.json` `version` when its entry changes.
- The skill is one text for every assistant: it names none.
