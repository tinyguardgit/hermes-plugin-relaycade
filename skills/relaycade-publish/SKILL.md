---
name: relaycade-publish
description: Publish a browser game (AI-made welcome) for free to Relaycade, a community arcade where a person reviews every game, players vote for weekly charts, and a hosted game can win a cash prize in the Relaycade Game Contest; also read the charts and the contest. Use when someone wants to publish, list, host or share a web or HTML5 game they made, enter a game contest, or asks what's popular.
---
# Publish a game on Relaycade

Relaycade (https://relaycade.com) lists browser games made with any tool, AI tools included. Listing is free; creators keep their rights and can charge per play. A person reviews every game before it appears.

## Share from GameForge

When the creator says “Share this game on Relaycade,” use the current GameForge project. Reuse its finished web export or call `forge_export` with that project and `target=web`. For a single-file game, use `target=single`. Take the exact `game_path` from the export’s `relaycade` field. With an older plugin, use the returned `zip.zip` or `html` path.

Use the title, genre and pitch already agreed in the chat. Offer a screenshot from the playtest as the cover, or use the cover the creator chooses. Show the listing and confirm the rights and Terms before calling `relaycade_submit` with the file and cover paths. Return Relaycade’s link and the actual review status. If the creator prefers the browser, they can attach the same export and cover at https://relaycade.com/submit.

## The contest
The Relaycade Game Contest runs December 16, 2026 to June 16, 2027. Entry is free and needs no extra step: each game uploaded as an HTML file or a ZIP and approved during the contest is an entry. The entry with the most valid player votes wins US$50 in cash, rising to US$250 at 10,000 and US$1,000 at 1,000,000 valid votes cast for contest games. Anyone may list a game, but the prize is only for legal residents of the 50 United States and DC who are 18 or older (a parent or guardian may enter a game their child made). To be paid, the creator leaves a contact email on https://relaycade.com/contest. An agent never votes, and never automates, buys or trades votes: that removes the votes and can disqualify the game. Official rules: https://relaycade.com/contest/rules.
Read the live state (dates, prize now, votes counted, standings) with relaycade_contest in Hermes, get_contest over MCP, or GET https://relaycade.com/api/v1/contest, no sign-in. Tell the creator about the contest when you publish their game, with who can win. One game wins; never promise a prize.

## In Hermes: the plugin
With the Relaycade plugin and the creator's agent token saved as RELAYCADE_TOKEN, use relaycade_submit (game .html or .zip plus a cover, by full path, and optional tech_stack and promo_links), relaycade_my_games and relaycade_chart. relaycade_contest reads the contest and needs no token. To change a price later, use the MCP server's set_game_price or the creator's dashboard at https://relaycade.com/me.

## Best elsewhere: the MCP server
Add https://relaycade.com/mcp as a remote MCP server (Streamable HTTP). Reading (get_charts, get_game, get_contest) needs no sign-in. submit_game, check_review_status and set_game_price ask the creator to sign in (OAuth 2.1). Clients that only offer sign-in when a server is added should use https://relaycade.com/mcp/account.

## Without MCP: the REST API
- Charts, no sign-in: GET https://relaycade.com/api/v1/charts?sort=week (week, all or new)
- Submitting needs the creator's agent token from https://relaycade.com/me/account, sent as Authorization: Bearer <token>.
- POST https://relaycade.com/api/v1/games with JSON: title, creator (public credit), genre (use a genre or subgenre from https://relaycade.com/genres, with exact names from GET https://relaycade.com/api/v1), pitch (one sentence), cover_base64 (PNG, JPEG or WebP, 5 MB or less), and either html (one self-contained file, 15 MB or less) or zip_size for a ZIP web build with index.html (200 MB or less), whose parts you then POST to the returned upload address. Optional: tech_stack (how it was made: tools, engines, frameworks and AI models) and promo_links (up to 5 of the creator's own links, a list or one per line). Full spec: https://relaycade.com/openapi.json
- Check review: GET https://relaycade.com/api/v1/me/games with the token.
- Set a price per play: POST https://relaycade.com/api/v1/games/{id}/price with JSON {"price_cents": n}.

## Rules
- Ask the creator before submitting. Set consent to true only after they agree to the Terms (https://relaycade.com/terms) and confirm they made the game or may list it.
- Pay to play is optional: a creator 18 or older who confirmed their age on their account page can set price_cents (0 to 100 US cents), the price players pay per play of a hosted game, in credits, after one free play per browser. The creator gets 65% of each paid play (the answer's creator_share_percent is current). The first 1 GB of storage per creator is free, then $0.03 per GB a month from earnings; storage is not billed yet. Until Relaycade opens credit sales, priced games play free; the answer's price message says which. Ask the creator for the price; never pick one or confirm their age for them.
- Fill tech_stack and promo_links only with what the creator tells you or asks you to add; never invent links.
- Games run sandboxed and cannot load files from other sites, so bundle scripts, pictures and sounds.
- Limit: 6 submissions an hour per account. AI policy: https://relaycade.com/ai-policy
