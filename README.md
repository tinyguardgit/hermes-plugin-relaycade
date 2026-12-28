# Relaycade for Hermes

[Play Relaycade](https://relaycade.com), the free community arcade for browser games made with any tool, including AI agents and [Hermes GameForge](https://hermesagent.com/marketplace/gameforge). With this plugin, Hermes can publish your games there for you. Listing is free, and a game you upload during the [Relaycade Game Contest](https://relaycade.com/contest) (December 16, 2026 to June 16, 2027) is also a free entry: the game with the most player votes wins US$50 in cash, rising to US$250 at 10,000 and US$1,000 at 1,000,000 votes for contest games. Anyone may list a game; the prize is for legal residents of the 50 United States and DC who are 18 or older. See the [official rules](https://relaycade.com/contest/rules).

TinyGuard LLC, the company that runs Relaycade, makes this plugin.

## Share a GameForge game

In the Hermes chat where you made the game, say **“Share this game on Relaycade.”** With GameForge and Relaycade enabled, a web or single-file export offers the finished ZIP or HTML file to `relaycade_submit`. Review the title, creator credit, description and cover. Hermes then asks you to approve the publish, showing the files, title and price. Relaycade hosts the game and reviews it for the arcade. You can also upload the same export and cover using the [submission form](https://relaycade.com/submit).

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
- “Publish ~/games/star-hopper/index.html on Relaycade under Platformers, with ~/games/star-hopper/cover.png as the cover.” Hermes asks you to confirm the Terms, then asks you to approve the publish.
- “How is my Relaycade game doing in review?”
- “What is the Relaycade contest prize right now, and who is leading?”

## Publish with MCP instead

Relaycade also runs an MCP server that signs you in through your browser instead of a token. Add it to `~/.hermes/config.yaml`:

```yaml
mcp_servers:
  relaycade:
    url: "https://relaycade.com/mcp"
    auth: oauth
    trust: untrusted
```

`trust: untrusted` makes Hermes ask you before each call that can change something, such as submitting a game or setting a price. Keep it: those tools act on your Relaycade account.

On a machine without a browser, run `hermes mcp login relaycade --flow device`. You can also install the publishing skill with `hermes skills tap add tinyguardgit/hermes-plugin-relaycade`.

## What the plugin does

`relaycade_chart` reads the arcade’s public HTTPS chart and returns up to 20 entries with their vote counts and sharing links. It needs no sign-in. [Chart endpoint](https://relaycade.com/api/v1/charts)

`relaycade_submit` publishes one game for review. It reads the game file (one `.html` file up to 15 MB, or a `.zip` web build up to 200 MB) and a PNG, JPEG or WebP cover up to 5 MB from the paths you give. It sends them with your title, genre, pitch and credit, and optionally how the game was made (`tech_stack`) and up to 5 of your own links (`promo_links`), to `https://relaycade.com/api/v1/games`, and sends a ZIP in parts to the upload address Relaycade returns on that same site. It refuses to run until you confirm the Terms, and Hermes asks you to approve each publish before it runs. A person at Relaycade reviews every game before it is listed. If you are 18 or older and have confirmed your age on your Relaycade account page, it can also send `price_cents`, the price players pay for each play in credits, after one free play; you get 65% of each paid play. Relaycade has not opened credit sales yet, so a priced game plays free until it does; the price is saved, and the answer says whether paid play is on. The first 1 GB of storage is free; above that, storage is $0.03 per GB a month, taken from earnings, and it isn't billed yet. To change a price later, or to see your plays, storage and earnings, use your dashboard at https://relaycade.com/me or the MCP server's `set_game_price` tool.

`relaycade_contest` reads the contest from `https://relaycade.com/api/v1/contest`: its dates, the prize so far, who can win and the top entries. It needs no sign-in.

`relaycade_my_games` reads your games, their review status and their price per play from `https://relaycade.com/api/v1/me/games`.

### Disclosures

The `pre_tool_call` hook sends every `relaycade_submit` call to Hermes’ approval gate, so you approve each publish yourself. The question names the game file, the cover, the title and the price. If you answer “always”, that covers the same publish only; a different file, title or price asks again. The hook performs no file reads or network requests.

The `transform_tool_result` hook adds a `relaycade` field with the exported file’s path after a successful GameForge web or single-file export. It leaves GameForge’s own upload directions unchanged. The hook performs no file reads or network requests.

- **Network calls:** HTTPS requests to `relaycade.com` only. The chart is read without credentials. Submitting, uploading and checking review send your agent token as a Bearer header. The plugin follows no redirects, so the token is never sent to another host. Every request identifies the client as Relaycade for Hermes.
- **Stored credentials:** your Relaycade agent token, kept by Hermes as the `RELAYCADE_TOKEN` secret. The plugin reads it through Hermes’ secret store and never writes or logs it. You can revoke it on your Relaycade account page at any time.
- **Local files:** `relaycade_submit` reads only the game and cover files you name, given as full paths, after Hermes’ file safety check. It does not scan folders or read anything else.

The plugin uses Python’s standard library. It starts no background jobs, runs no shell commands and sends no telemetry.

To validate a checkout, run `hermes plugins validate . --install-deps` in the repository root.
