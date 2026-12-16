"""Relaycade's Hermes companion. Network access is limited to the public chart."""
import json
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ARCADE = "https://relaycade.com"

def chart(args, **kwargs):
    period = args.get("period", "week")
    if period not in {"week", "all", "new"}:
        return json.dumps({"error": "Choose week, all, or new."})
    url = ARCADE + "/api/chart?" + urlencode({"sort": period})
    try:
        request = Request(url, headers={
            "Accept": "application/json",
            "User-Agent": "Relaycade-Hermes/0.1.0 (+https://github.com/tinyguardgit/hermes-plugin-relaycade)",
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
        schema={"name": "relaycade_chart", "description": "Read the shared Relaycade chart for GameForge games.", "parameters": {"type": "object", "properties": {"period": {"type": "string", "enum": ["week", "all", "new"]}}}},
        handler=chart,
    )
    ctx.register_tool(
        name="relaycade_submission", toolset="relaycade",
        schema={"name": "relaycade_submission", "description": "Prepare a Relaycade submission link for a published GameForge itch.io game. The creator reviews and submits it in their browser.", "parameters": {"type": "object", "properties": {key: {"type": "string"} for key in ("title", "creator", "genre", "pitch", "url")}, "required": ["title", "url"]}},
        handler=submission,
    )

