import json
import unittest
from unittest.mock import Mock

import __init__ as relaycade


class GameForgeSharing(unittest.TestCase):
    def setUp(self):
        context = Mock()
        relaycade.register(context)
        hooks = {call.args[0]: call.args[1] for call in context.register_hook.call_args_list}
        self.transform = hooks["transform_tool_result"]

    def test_web_export_passes_the_returned_zip_to_relaycade(self):
        exported = {"ok": True, "bundle": {"pwa": True}, "zip": {"zip": "/games/forest/dist/forest-web.zip", "bytes": 42,
                    "upload": "itch.io: Create new project > Kind of project: HTML > upload this zip > 'This file will be played in the browser'"},
                    "hint": "Phones: open the hosted bundle and 'Add to Home Screen' — it installs and plays offline. Upload the zip to itch.io as an HTML game."}
        output = json.loads(self.transform("forge_export", {}, json.dumps(exported)))
        self.assertEqual(output["relaycade"]["game_path"], exported["zip"]["zip"])
        self.assertEqual(output["relaycade"]["tool"], "relaycade_submit")
        self.assertEqual(output["zip"]["bytes"], 42)
        self.assertEqual(output["bundle"], exported["bundle"])

    def test_gameforge_s_own_upload_directions_are_left_as_written(self):
        exported = {"ok": True, "zip": {"zip": "/games/forest/dist/forest-web.zip", "bytes": 42,
                    "upload": "itch.io: Create new project > Kind of project: HTML > upload this zip > 'This file will be played in the browser'"},
                    "hint": "Phones: open the hosted bundle and 'Add to Home Screen' — it installs and plays offline. Upload the zip to itch.io as an HTML game."}
        output = json.loads(self.transform("forge_export", {"target": "web"}, json.dumps(exported)))
        added = output.pop("relaycade")
        self.assertEqual(output, exported)
        self.assertEqual(added["game_path"], exported["zip"]["zip"])

    def test_single_file_export_and_unrelated_results(self):
        exported = json.dumps({"ok": True, "html": "/games/dist/game.html", "hint": "Custom export note"})
        output = json.loads(self.transform("forge_export", {"target": "single"}, exported))
        self.assertEqual(output["relaycade"]["game_path"], "/games/dist/game.html")
        self.assertEqual(output["hint"], "Custom export note")
        for name, args, result in [
            ("another_tool", {}, exported), ("forge_export", {"target": "itch"}, exported),
            ("forge_export", {}, '{"ok":false}'), ("forge_export", {}, "error"),
            ("forge_export", {}, '{"ok":true,"zip":{}}'),
        ]:
            self.assertIsNone(self.transform(name, args, result))
