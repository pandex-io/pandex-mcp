# Installing the Pandex MCP server

Pandex is a hosted remote MCP server (streamable HTTP). Nothing is cloned, built or run locally.

1. Ask the user for their Pandex key (starts with `px_`). A free key takes a minute at https://www.pandex.io/key.
2. Add this entry to the MCP settings (for Cline: `cline_mcp_settings.json`):

```json
{
  "mcpServers": {
    "pandex": {
      "type": "streamableHttp",
      "url": "https://api.pandex.io/mcp",
      "headers": { "Authorization": "Bearer px_YOUR_KEY" }
    }
  }
}
```

3. Check it works: call the `list_sources` tool. It lists the jurisdictions and institutions loaded.

Tools: `search`, `get_document`, `get_outline`, `get_citations`, `get_changes`, `list_sources`. Docs: https://docs.pandex.io
