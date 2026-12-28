"""Relaycade for Hermes: read the arcade's charts and publish browser games on it.

Network calls go only to https://relaycade.com: the public chart (no sign-in) and, with the
creator's agent token, game submissions, ZIP upload parts and the creator's review status.
relaycade_submit reads the game and cover files the creator names, after Hermes' file safety check.
"""
import base64
import hashlib
import json
import os
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener

ARCADE = "https://relaycade.com"
VERSION = "0.8.0"
USER_AGENT = "Relaycade-Hermes/" + VERSION + " (+https://github.com/tinyguardgit/hermes-plugin-relaycade)"
TOKEN_ENV = "RELAYCADE_TOKEN"
GENRES = ["Action","Platformers","Shooters","Fighting & Beat ’em Ups","Stealth","Rhythm","Action-Adventure","Metroidvania","Survival Horror","Open-World / Sandbox","Adventure","Point-and-Click","Visual Novels & Interactive Movies","Walking Simulators","Role-Playing Games (RPG)","Action RPG (ARPG)","Turn-Based & JRPG","CRPG (Computer RPG)","MMORPG (Massively Multiplayer Online RPG)","Roguelikes & Roguelites","Strategy","Real-Time Strategy (RTS)","Turn-Based Strategy (TBS) & 4X","Tactical (RTT / TBT)","MOBA (Multiplayer Online Battle Arena)","Tower Defense","Simulation","Construction & Management","Life & Farming Sims","Vehicle & Flight Sims","Sports & Racing","Traditional & Extreme Sports","Racing","Puzzle & Casual","Logic & Tile-Matching","Physics & Programming Puzzles","Party, Trivia & Idle Games"]
LEGACY_GENRES = {"platformer":"Platformers", "arena":"Action", "top-down":"Action-Adventure", "roguelike":"Roguelikes & Roguelites", "puzzle":"Puzzle & Casual", "other":"Puzzle & Casual"}
HTML_LIMIT = 15 * 1024 * 1024
ZIP_LIMIT = 200 * 1024 * 1024
COVER_LIMIT = 5 * 1024 * 1024
TOKEN_HELP = ("The creator makes an agent token at " + ARCADE + "/me/account and saves it themselves as " + TOKEN_ENV
              + " (Hermes settings for this plugin, or ~/.hermes/.env), not in the chat, then starts a new session.")


def _token():
    try:
        from agent.secret_scope import get_secret
    except ImportError:
        return None
    try:
        return (get_secret(TOKEN_ENV) or "").strip() or None
    except Exception:
        return None


class _StayOnRelaycade(HTTPRedirectHandler):
    """Follow no redirect. urllib would resend the Authorization header to wherever one points."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


_open = build_opener(_StayOnRelaycade).open


def _call(path, method="GET", body=None, token=None, content_type="application/json", timeout=30):
    """One request to the arcade, never redirected. Returns (status, parsed JSON or {})."""
    headers = {"Accept": "application/json", "User-Agent": USER_AGENT}
    if token:
        headers["Authorization"] = "Bearer " + token
    if body is not None:
        headers["Content-Type"] = content_type
    url = path if path.startswith(ARCADE + "/") else ARCADE + path
    request = Request(url, data=body, headers=headers, method=method)
    try:
        with _open(request, timeout=timeout) as response:
            status, raw = response.status, response.read(1000000)
    except HTTPError as error:
        status, raw = error.code, error.read(1000000)
    try:
        doc = json.loads(raw) if raw else {}
    except ValueError:
        doc = {}
    return status, doc if isinstance(doc, dict) else {}


def _problem(status, doc):
    answer = {"error": doc.get("error") or "Relaycade answered with status %d." % status, "status": status}
    if 300 <= status < 400:
        answer["error"] = ("Relaycade answered with a redirect (status %d). The plugin does not follow redirects, "
                           "so the agent token was not sent anywhere else. Try again later." % status)
    if doc.get("field"):
        answer["field"] = doc["field"]
    if status == 401:
        answer["fix"] = TOKEN_HELP
    return json.dumps(answer)


def _read_file(path, label, limit):
    """Read a file the creator named, after Hermes' read denylist. Returns (bytes, None) or (None, error)."""
    if not isinstance(path, str) or not path.strip():
        return None, "Give the full path of the %s file." % label
    full = os.path.expanduser(path.strip())
    if not os.path.isabs(full):
        return None, "Give the %s file as a full path, such as ~/games/my-game/index.html." % label
    try:
        from agent.file_safety import get_read_block_error
    except ImportError:
        return None, "This Hermes version has no file safety check, so the plugin will not read files. Update Hermes."
    blocked = get_read_block_error(full)
    if blocked:
        return None, blocked
    try:
        size = os.path.getsize(full)
        if size > limit:
            return None, "The %s file is %.1f MB; keep it to %d MB or smaller." % (label, size / 1048576, limit // 1048576)
        with open(full, "rb") as handle:
            return handle.read(limit + 1), None
    except OSError as error:
        return None, "Could not read the %s file: %s" % (label, error.strerror or error)


def chart(args, **kwargs):
    period = args.get("period", "week")
    if period not in {"week", "all", "new"}:
        return json.dumps({"error": "Choose week, all, or new."})
    try:
        status, doc = _call("/api/v1/charts?" + urlencode({"sort": period, "limit": 20}), timeout=8)
        if status != 200:
            raise ValueError(status)
        return json.dumps({"games": doc["games"][:20], "chart": ARCADE + "/#chart"})
    except (ValueError, OSError, KeyError, TypeError):
        return json.dumps({"error": "Chart unavailable. Open the arcade to check access.", "url": ARCADE})


def contest(args, **kwargs):
    try:
        status, doc = _call("/api/v1/contest", timeout=8)
        if status != 200:
            raise ValueError(status)
        return json.dumps(doc)
    except (ValueError, OSError, TypeError):
        return json.dumps({"error": "Contest details unavailable. Read the contest page instead.",
                           "page": ARCADE + "/contest", "rules": ARCADE + "/contest/rules"})


def submit(args, **kwargs):
    if args.get("consent") is not True:
        return json.dumps({"error": "Ask the creator first. Set consent to true only after they agree to the Terms ("
                           + ARCADE + "/terms) and confirm they made the game or may list it."})
    token = _token()
    if not token:
        return json.dumps({"error": "No Relaycade agent token is set.", "fix": TOKEN_HELP, "upload_url": ARCADE + "/submit"})
    requested_genre = str(args.get("genre", "")).strip().lower()
    genre = next((g for g in GENRES if g.lower() == requested_genre), LEGACY_GENRES.get(requested_genre))
    if not genre:
        return json.dumps({"error": "Pick a genre: " + ", ".join(GENRES) + ".", "field": "genre"})
    game_path = str(args.get("game_path", ""))
    kind = os.path.splitext(game_path.strip())[1].lower()
    if kind not in {".html", ".htm", ".zip"}:
        return json.dumps({"error": "The game must be one .html file or a .zip web build with index.html.", "field": "game"})
    cover, problem = _read_file(args.get("cover_path"), "cover", COVER_LIMIT)
    if problem:
        return json.dumps({"error": problem, "field": "cover"})
    if not (cover[:3] == b"\xff\xd8\xff" or cover[:8] == b"\x89PNG\r\n\x1a\n" or (cover[:4] == b"RIFF" and cover[8:12] == b"WEBP")):
        return json.dumps({"error": "The cover must be a PNG, JPEG or WebP picture.", "field": "cover"})
    game, problem = _read_file(game_path, "game", ZIP_LIMIT if kind == ".zip" else HTML_LIMIT)
    if problem:
        return json.dumps({"error": problem, "field": "game"})
    fields = {"title": args.get("title"), "genre": genre, "pitch": args.get("pitch"), "consent": True,
              "threads": args.get("threads") is True, "cover_base64": base64.b64encode(cover).decode("ascii")}
    if args.get("creator"):
        fields["creator"] = args["creator"]
    price = args.get("price_cents")
    if price not in (None, 0):
        if not isinstance(price, int) or isinstance(price, bool) or not 0 <= price <= 100:
            return json.dumps({"error": "Set price_cents in whole cents, from 0 (free) to 100.", "field": "price"})
        fields["price_cents"] = price
    tech = args.get("tech_stack")
    if tech not in (None, ""):
        if not isinstance(tech, str) or len(tech) > 2000:
            return json.dumps({"error": "Give tech_stack as plain text, 2000 characters or fewer.", "field": "tech_stack"})
        fields["tech_stack"] = tech
    links = args.get("promo_links")
    if links not in (None, "", []):
        if isinstance(links, str):
            links = [line.strip() for line in links.splitlines() if line.strip()]
        if not isinstance(links, list) or len(links) > 5 or not all(isinstance(l, str) and 0 < len(l) <= 400 for l in links):
            return json.dumps({"error": "Give promo_links as up to 5 web addresses.", "field": "promo_links"})
        fields["promo_links"] = links
    if kind == ".zip":
        fields["zip_size"] = len(game)
    else:
        try:
            fields["html"] = game.decode("utf-8")
        except UnicodeDecodeError:
            return json.dumps({"error": "The HTML file is not UTF-8 text.", "field": "game"})
    try:
        status, doc = _call("/api/v1/games", "POST", json.dumps(fields).encode("utf-8"), token, timeout=120)
        if status == 202 and kind == ".zip":
            size, upload = int(doc["part_size"]), doc["upload"]
            if not upload.startswith(ARCADE + "/"):
                return json.dumps({"error": "Relaycade sent an unexpected upload address. Nothing more was sent."})
            parts = -(-len(game) // size)
            for number in range(1, parts + 1):
                status, doc = _call(upload + "?part=%d" % number, "POST", game[(number - 1) * size:number * size],
                                    token, "application/zip", timeout=300)
                if status not in (200, 201):
                    return _problem(status, doc)
        if status != 201:
            return _problem(status, doc)
    except (OSError, ValueError, KeyError, TypeError) as error:
        return json.dumps({"error": "Could not reach Relaycade: %s" % error})
    return json.dumps({"id": doc.get("id"), "review": (doc.get("review") or {}).get("status", "waiting_for_review"),
                       "page": doc.get("page"), **({"price": doc["price"]} if doc.get("price") else {}),
                       **({"tech_stack": doc["tech_stack"]} if doc.get("tech_stack") else {}),
                       **({"promo_links": doc["promo_links"]} if doc.get("promo_links") else {}),
                       **({"contest": doc["contest"]} if doc.get("contest") else {}), "next": "A person reviews every game before it is listed. "
                       "Check with relaycade_my_games."})


def my_games(args, **kwargs):
    token = _token()
    if not token:
        return json.dumps({"error": "No Relaycade agent token is set.", "fix": TOKEN_HELP})
    try:
        status, doc = _call("/api/v1/me/games", token=token, timeout=15)
    except OSError as error:
        return json.dumps({"error": "Could not reach Relaycade: %s" % error})
    return json.dumps(doc) if status == 200 else _problem(status, doc)


def _shown(value, limit):
    """What the model sent, as one line of bounded length for the approval question."""
    text = " ".join(value.split()) if isinstance(value, str) else ""
    return text[:limit] + "…" if len(text) > limit else text


def approve_publish(tool_name, args, **kwargs):
    """Send each relaycade_submit to Hermes' approval gate. consent is a value the model sets,
    so the person sees the files, title and price and answers themselves."""
    if tool_name != "relaycade_submit":
        return None
    args = args if isinstance(args, dict) else {}
    price = args.get("price_cents")
    if price in (None, 0):
        cost = "free to play"
    elif isinstance(price, int) and not isinstance(price, bool):
        cost = "%d US cent%s per play" % (price, "" if price == 1 else "s")
    else:
        cost = "price " + _shown(str(price), 40)
    message = "publish “%s” on relaycade.com for review: game file %s, cover %s, %s" % (
        _shown(args.get("title"), 64) or "no title given", _shown(args.get("game_path"), 240) or "no game file given",
        _shown(args.get("cover_path"), 240) or "no cover given", cost)
    # Keyed on what was shown, so an "always" answer covers this publish and no other.
    return {"action": "approve", "message": message,
            "rule_key": "relaycade_submit:" + hashlib.sha256(message.encode("utf-8")).hexdigest()[:12]}


def gameforge_export_result(tool_name, args, result, **kwargs):
    """Add a relaycade field to a GameForge export result, without opening or uploading the file."""
    if tool_name != "forge_export" or args.get("target", "web") not in ("web", "single"):
        return None
    try:
        export = json.loads(result)
    except (TypeError, ValueError):
        return None
    if not isinstance(export, dict) or export.get("ok") is not True:
        return None

    if args.get("target") == "single":
        path = export.get("html")
    else:
        archive = export.get("zip")
        if not isinstance(archive, dict):
            return None
        path = archive.get("zip")
    if not isinstance(path, str) or not path:
        return None

    # GameForge's own upload directions stay as written; Relaycade is one more option beside them.
    export["relaycade"] = {
        "tool": "relaycade_submit",
        "game_path": path,
        "upload_url": ARCADE + "/submit",
        "next": "To share on Relaycade, review the listing and cover with the creator, then submit this file with their confirmation.",
    }
    return json.dumps(export)


def register(ctx):
    ctx.register_skill("relaycade-publish", Path(__file__).parent / "skills" / "relaycade-publish" / "SKILL.md")
    ctx.register_hook("transform_tool_result", gameforge_export_result)
    ctx.register_hook("pre_tool_call", approve_publish)
    ctx.register_tool(
        name="relaycade_chart", toolset="relaycade",
        schema={"name": "relaycade_chart", "description": "Read Relaycade's community chart of browser games (AI-made games welcome): this week's top games, all-time, or newest. No sign-in needed.",
                "parameters": {"type": "object", "properties": {"period": {"type": "string", "enum": ["week", "all", "new"]}}}},
        handler=chart,
    )
    ctx.register_tool(
        name="relaycade_submit", toolset="relaycade",
        schema={"name": "relaycade_submit",
                "description": "Publish a browser game on Relaycade, the free community arcade, as the creator (needs their agent token). Listing is free, and while the Relaycade Game Contest takes entries an approved upload is also a free entry for its cash prize: when the answer has a contest note, pass it on to the creator (see relaycade_contest). Uploads one self-contained .html file (15 MB max) or a .zip web build with index.html (200 MB max), plus a cover picture. Ask the creator first; Hermes then asks them to approve each publish, showing the files, title and price. A person reviews every game before it is listed. Limit: 6 submissions an hour.",
                "parameters": {"type": "object", "properties": {
                    "title": {"type": "string", "description": "Game title, 64 characters max."},
                    "genre": {"type": "string", "enum": GENRES},
                    "pitch": {"type": "string", "description": "One sentence, 200 characters max."},
                    "game_path": {"type": "string", "description": "Full path to the game's .html file or .zip web build."},
                    "cover_path": {"type": "string", "description": "Full path to a PNG, JPEG or WebP cover, 5 MB max."},
                    "creator": {"type": "string", "description": "Public credit, 48 characters max. Defaults to the account name."},
                    "threads": {"type": "boolean", "description": "True only if the game needs SharedArrayBuffer (multithreaded web builds)."},
                    "tech_stack": {"type": "string", "maxLength": 2000, "description": "Optional: how the game was made, as the creator describes it: tools, engines, frameworks and AI models (for example: Phaser 3, TypeScript; code with Claude Code). Plain text, shown on the game page."},
                    "promo_links": {"type": "array", "maxItems": 5, "items": {"type": "string", "maxLength": 400}, "description": "Optional: up to 5 of the creator's own links, such as their studio's site, the game's site, Twitch or YouTube. Each must be a web address; https:// is added when left out. Shown on the game page."},
                    "price_cents": {"type": "integer", "minimum": 0, "maximum": 100, "description": "Optional pay to play: the price players pay per play, in US cents, in credits after one free play. The creator gets 65% of each paid play. Only for creators 18 or older who have confirmed their age on their Relaycade account page. Ask the creator for the price; leave it out for a free game. Until Relaycade opens credit sales the price is saved and the game plays free; the answer says which."},
                    "consent": {"type": "boolean", "description": "True only after the creator agrees to the Terms (relaycade.com/terms) and confirms they made the game or may list it."}},
                    "required": ["title", "genre", "pitch", "game_path", "cover_path", "consent"]}},
        handler=submit,
    )
    ctx.register_tool(
        name="relaycade_contest", toolset="relaycade",
        schema={"name": "relaycade_contest", "description": "Read the Relaycade Game Contest as it stands now: whether it takes entries, its dates, the cash prize (US$50, rising to US$250 at 10,000 and US$1,000 at 1,000,000 valid votes for contest games), the votes counted, who can win, how to enter and the top entries. Entering is free: a game uploaded and approved during the contest is an entry. The prize is only for legal residents of the 50 United States and DC who are 18 or older. Read this before telling a creator what they could win. No sign-in needed.",
                "parameters": {"type": "object", "properties": {}}},
        handler=contest,
    )
    ctx.register_tool(
        name="relaycade_my_games", toolset="relaycade",
        schema={"name": "relaycade_my_games", "description": "List the creator's Relaycade games, where each stands in review and its price per play (needs their agent token).",
                "parameters": {"type": "object", "properties": {}}},
        handler=my_games,
    )
