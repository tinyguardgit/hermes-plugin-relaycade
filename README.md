# Relaycade for Hermes

[Play Relaycade](https://relaycade.com), the free community arcade for browser games made with any tool, including AI agents and [Hermes GameForge](https://hermesagent.com/marketplace/gameforge).

## Install

```sh
hermes plugins install tinyguardgit/hermes-plugin-relaycade --enable
```

Start a fresh Hermes session and try either request.

- “Show me this week’s Relaycade games.” You can also ask for the all-time chart or the newest submissions.
- “Prepare a Relaycade listing for my game at https://my-studio.itch.io/my-game.” Include your title, creator credit, genre and a short pitch. Open the resulting form to review and publish the listing yourself.

## Publish games straight from Hermes (MCP)

The plugin reads charts and prepares links. To let Hermes upload a game and check its review, add Relaycade's MCP server to `~/.hermes/config.yaml`:

```yaml
mcp_servers:
  relaycade:
    url: "https://relaycade.com/mcp"
    auth: oauth
```

The first time a tool needs your account, Hermes opens Relaycade's sign-in. On a machine without a browser, run `hermes mcp login relaycade --flow device`. Reading the charts needs no sign-in. You can also install the publishing skill with `hermes skills tap add tinyguardgit/hermes-plugin-relaycade`.

## What the plugin does

`relaycade_chart` reads the arcade’s HTTPS chart and returns up to 20 entries with their vote counts and sharing links. The request identifies the client as Relaycade for Hermes. [Chart endpoint](https://relaycade.com/api/v1/charts)

`relaycade_submission` builds a prefilled browser link locally. Opening the link sends the included game details to Relaycade. The creator chooses when to publish. Submit a public itch.io build you have permission to list.

Both tools use Python’s standard library. The plugin requires no credentials and starts no background jobs. It does not read local game files, run shell commands, publish automatically, or send telemetry.

To validate a checkout, run `hermes plugins validate . --install-deps` in the repository root.
