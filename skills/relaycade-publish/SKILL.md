---
name: relaycade-publish
description: Publish a browser game (AI-made welcome) to Relaycade, a free community arcade where a person reviews every game and players vote for weekly charts; also read the charts. Use when someone wants to publish, list, host or share a web or HTML5 game they made, or asks what's popular.
---
# Publish a game on Relaycade

Relaycade (https://relaycade.com) lists browser games made with any tool, AI tools included. Listing is free; creators keep their rights and can charge per play. A person reviews every game before it appears.

## In Hermes: the plugin
With the Relaycade plugin and the creator's agent token saved as RELAYCADE_TOKEN, use relaycade_submit (game .html or .zip plus a cover, by full path, and optional price_cents), relaycade_my_games and relaycade_chart. To change a price later, use the MCP server's set_game_price or the creator's dashboard at https://relaycade.com/me.

## Best elsewhere: the MCP server
Add https://relaycade.com/mcp as a remote MCP server (Streamable HTTP). Reading needs no sign-in. submit_game, check_review_status and set_game_price ask the creator to sign in (OAuth 2.1). Clients that only offer sign-in when a server is added should use https://relaycade.com/mcp/account.

## Without MCP: the REST API
- Charts, no sign-in: GET https://relaycade.com/api/v1/charts?sort=week (week, all or new)
- Submitting needs the creator's agent token from https://relaycade.com/me/account, sent as Authorization: Bearer <token>.
- POST https://relaycade.com/api/v1/games with JSON: title, creator (public credit), genre (Platformer, Arena, Top-down, Roguelike, Puzzle, Other), pitch (one sentence), cover_base64 (PNG, JPEG or WebP, 5 MB or less), and either html (one self-contained file, 15 MB or less) or zip_size for a ZIP web build with index.html (200 MB or less), whose parts you then POST to the returned upload address. Full spec: https://relaycade.com/openapi.json
- Check review: GET https://relaycade.com/api/v1/me/games with the token.
- Set a price per play: POST https://relaycade.com/api/v1/games/{id}/price with JSON {"price_cents": n}.

## Rules
- Ask the creator before submitting. Set consent to true only after they agree to the Terms (https://relaycade.com/terms) and confirm they made the game or may list it.
- Pay to play is optional: a creator 18 or older who confirmed their age on their account page can set price_cents, the price players pay per play (0 to 100 cents). Players pay exactly that in credits, after one free play, and the creator gets 65% of each paid play. The first 1 GB of storage per creator is free, then $0.03 per GB a month from earnings; storage is not billed yet. Ask the creator for the price; never pick one or confirm their age for them. Until Relaycade opens credit sales, priced games play free; the answer's price message says which.
- Games run sandboxed and cannot load files from other sites, so bundle scripts, pictures and sounds.
- Limit: 6 submissions an hour per account. AI policy: https://relaycade.com/ai-policy
