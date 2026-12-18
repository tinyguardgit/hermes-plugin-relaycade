"""Relaycade's Hermes companion. Its only network call reads the public chart at relaycade.com/api/v1/charts."""
import json
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ARCADE = "https://relaycade.com"

def chart(args, **kwargs):
    period = args.get("period", "week")
    if period not in {"week", "all", "new"}:
        return json.dumps({"error": "Choose week, all, or new."})
    url = ARCADE + "/api/v1/charts?" + urlencode({"sort": period, "limit": 20})
    try:
        request = Request(url, headers={
            "Accept": "application/json",
            "User-Agent": "Relaycade-Hermes/0.2.0 (+https://github.com/tinyguardgit/hermes-plugin-relaycade)",
        })
        with urlopen(request, timeout=8) as response:
            doc = json.loads(response.read(240000))
        return json.dumps({"games": doc["games"][:20], "chart": ARCADE + "/#chart"})
    except (ValueError, OSError, KeyError):
        return json.dumps({"error": "Chart unavailable. Open the arcade to check access.", "url": ARCADE})

def submission(args, **kwargs):
    fields = {k: str(args[k])[:400] for k in ("title", "creator", "genre", "pitch", "url") if args.get(k)}
    return json.dumps({"review_url": ARCADE + "/submit?" + urlencode(fields), "next": "Open the form, review your credits, play link and cover screenshot, then submit it yourself."})

def register(ctx):
    ctx.register_tool(
        name="relaycade_chart", toolset="relaycade",
        schema={"name": "relaycade_chart", "description": "Read Relaycade's community chart of browser games (AI-made games welcome): this week's top games, all-time, or newest. No sign-in needed.", "parameters": {"type": "object", "properties": {"period": {"type": "string", "enum": ["week", "all", "new"]}}}},
        handler=chart,
    )
    ctx.register_tool(
        name="relaycade_submission", toolset="relaycade",
        schema={"name": "relaycade_submission", "description": "Publish a browser game on Relaycade, the free community arcade: builds a prefilled submission link for a public itch.io game that the creator reviews and submits in their browser. For direct HTML or ZIP uploads, use the Relaycade MCP server instead.", "parameters": {"type": "object", "properties": {key: {"type": "string"} for key in ("title", "creator", "genre", "pitch", "url")}, "required": ["title", "url"]}},
        handler=submission,
    )

