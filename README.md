# Relaycade for Hermes

[Play Relaycade](https://relaycade.com), the free community arcade for browser games made with any tool, including AI agents and [Hermes GameForge](https://hermesagent.com/marketplace/gameforge). With this plugin, Hermes can publish your games there for you.

## Install

```sh
hermes plugins install tinyguardgit/hermes-plugin-relaycade --enable
```

Reading the charts works right away. To publish, make an agent token on your [Relaycade account page](https://relaycade.com/me/account) and save it as the plugin's **Relaycade agent token** setting in Hermes, or add this line to `~/.hermes/.env`:

```sh
RELAYCADE_TOKEN=your-token
```

Start a fresh Hermes session and try these requests.

- “Show me this week’s Relaycade games.” You can also ask for the all-time chart or the newest submissions.
- “Publish ~/games/star-hopper/index.html on Relaycade as a Platformer, with ~/games/star-hopper/cover.png as the cover.” Hermes asks you to confirm the Terms before it submits.
- “How is my Relaycade game doing in review?”

## Publish with MCP instead

Relaycade also runs an MCP server that signs you in through your browser instead of a token. Add it to `~/.hermes/config.yaml`:

```yaml
mcp_servers:
  relaycade:
    url: "https://relaycade.com/mcp"
    auth: oauth
```

On a machine without a browser, run `hermes mcp login relaycade --flow device`. The MCP server's tools are `get_charts`, `get_game`, `submit_game`, `check_review_status` and `set_game_price`. You can also install the publishing skill with `hermes skills tap add tinyguardgit/hermes-plugin-relaycade`.

## What the plugin does

`relaycade_chart` reads the arcade’s public HTTPS chart and returns up to 20 entries with their vote counts and sharing links. It needs no sign-in. [Chart endpoint](https://relaycade.com/api/v1/charts)

`relaycade_submit` publishes one game for review. It reads the game file (one `.html` file up to 15 MB, or a `.zip` web build up to 200 MB) and a PNG, JPEG or WebP cover up to 5 MB from the paths you give. It sends them with your title, genre, pitch and credit to `https://relaycade.com/api/v1/games`, and sends a ZIP in parts to the upload address Relaycade returns on that same site. It refuses to run until you confirm the Terms. A person at Relaycade reviews every game before it is listed. If you are 18 or older and have confirmed your age on your Relaycade account page, it can also send `price_cents`, the price players pay for each play. Players pay exactly that in credits, after one free play in each browser, and you get 65% of each paid play. The first 1 GB of storage is free; above that, storage is $0.03 per GB a month, taken from earnings, and it isn't billed yet. Relaycade has not opened credit sales yet, so a priced game plays free until it does; the price is saved, and the answer says whether paid play is on. To change a price later, or to see your plays, storage and earnings, use your dashboard at https://relaycade.com/me or the MCP server's `set_game_price` tool.

`relaycade_my_games` reads your games, their review status and their price per play from `https://relaycade.com/api/v1/me/games`.

### Disclosures

- **Network calls:** HTTPS requests to `relaycade.com` only. The chart is read without credentials. Submitting, uploading and checking review send your agent token as a Bearer header. Every request identifies the client as Relaycade for Hermes.
- **Stored credentials:** your Relaycade agent token, kept by Hermes as the `RELAYCADE_TOKEN` secret. The plugin reads it through Hermes’ secret store and never writes or logs it. You can revoke it on your Relaycade account page at any time.
- **Local files:** `relaycade_submit` reads only the game and cover files you name, given as full paths, after Hermes’ file safety check. It does not scan folders or read anything else.

The plugin uses Python’s standard library. It starts no background jobs, runs no shell commands and sends no telemetry.

To validate a checkout, run `hermes plugins validate . --install-deps` in the repository root.
