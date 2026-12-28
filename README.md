# Pandex MCP

[![Pandex MCP connector](https://glama.ai/mcp/connectors/io.pandex/law/badges/score.svg)](https://glama.ai/mcp/connectors/io.pandex/law)

Official law for AI agents: legislation with its past versions and court decisions, collected directly from the institutions that publish them, served as passages with their source.

- **Server:** `https://api.pandex.io/mcp` (streamable HTTP, seven read-only tools)
- **Account:** Claude and ChatGPT sign you in with an email address and a code mailed to it. Everything else takes a key: a free one (50 requests a day) takes a minute at [pandex.io/key](https://www.pandex.io/key). Paid plans: [pandex.io/#pricing](https://www.pandex.io/#pricing).
- **Held today:** 53 countries, the European Union and the Council of Europe: 42.7 million documents from 291 courts and legislators.
- **Coverage is published per source**, including what is missing: [pandex.io/coverage](https://www.pandex.io/coverage)
- **Docs:** [docs.pandex.io](https://docs.pandex.io), with the API reference

## Connect

**Claude Code**

```bash
claude mcp add --transport http pandex https://api.pandex.io/mcp --header "Authorization: Bearer YOUR_KEY"
```

or as a plugin, with a skill that teaches Claude how to research with it:

```
/plugin marketplace add pandex-io/pandex-mcp
/plugin install pandex@pandex
```

**Claude (claude.ai, desktop):** Settings → Connectors → Add custom connector → `https://api.pandex.io/mcp`, then sign in with your email address. Or with a key and no sign-in: `https://api.pandex.io/mcp/YOUR_KEY`

**ChatGPT:** add `https://api.pandex.io/mcp` as a connector and sign in the same way. The package for OpenAI's plugin directory is made by `openai/build`.

**Cursor** (`.cursor/mcp.json`), **Windsurf**, **VS Code**, **Zed** and any client that takes a remote server:

```json
{ "mcpServers": { "pandex": { "url": "https://api.pandex.io/mcp" } } }
```

With a key, add a header: `"headers": { "Authorization": "Bearer px_..." }`. A client that takes an address only can use `https://api.pandex.io/mcp/px_...`.

**HTTP**

```bash
curl -s "https://api.pandex.io/v1/search?format=text" -H "content-type: application/json" \
  -d '{"query": "art. 6:162 BW", "limit": 1}'
```

## Tools

| Tool | What it does |
|---|---|
| `search` | Find passages by their words, in any of the languages; write the query as legal terms in the language of the law. A citation such as `art. 6:162 BW`, `§ 823 BGB` or an ECLI is answered with that text. |
| `get_document` | Read a law, one article or a decision in its official wording, also as it stood on a past date. |
| `get_outline` | The structure of a long law. |
| `get_citations` | What cites an article or a decision, the leading ones first, and what it cites. |
| `get_changes` | What changed in a law, or in the laws of a source or country: the articles whose wording changed, was inserted or repealed, newest first, with the day. |
| `verify_citation` | Check a citation before giving it: the text exists, a quote is its official wording, it was in force on a day. |
| `list_sources` | What is loaded, per jurisdiction and institution. |

Full reference: [docs.pandex.io](https://docs.pandex.io).

## Things to ask

- "What does article 6:162 of the Dutch Civil Code say, and which Hoge Raad decisions cite it most?"
- "Is a pre-ticked checkbox valid consent for cookies under EU law? Quote the Court of Justice."
- "Show article 1382 of the French Code civil as it stood on 1 January 2015."
- "Which articles of Book 7 of the Dutch Civil Code changed since 2020?"
- "What do you hold for Austria, and what is missing?"

## Terms

The texts come from official publications and remain the publishers'; each source's reuse terms are linked on the coverage page. They are not the authentic versions, and nothing here is legal advice. [Terms](https://www.pandex.io/terms) · [Privacy](https://www.pandex.io/privacy) · [pandex.io](https://www.pandex.io)

The files in this repository are under the MIT licence; the legal texts served are not part of it.

`server.json` is this server's entry in the [MCP Registry](https://registry.modelcontextprotocol.io) (`io.pandex/law`).
