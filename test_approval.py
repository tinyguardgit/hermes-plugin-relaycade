import unittest
from unittest.mock import Mock

import __init__ as relaycade

PUBLISH = {"title": "Star Hopper", "genre": "Platformers", "pitch": "Hop between stars.",
           "game_path": "/home/kit/games/star-hopper/index.html",
           "cover_path": "/home/kit/games/star-hopper/cover.png", "consent": True}


def registered_hook(event):
    context = Mock()
    relaycade.register(context)
    hooks = {call.args[0]: call.args[1] for call in context.register_hook.call_args_list}
    return hooks[event]


class EachPublishIsApprovedByThePerson(unittest.TestCase):
    """consent is a value the model sets. Hermes' approval gate asks the person instead."""

    def setUp(self):
        self.before_tool = registered_hook("pre_tool_call")

    def test_a_publish_goes_to_the_approval_gate_naming_the_files_title_and_price(self):
        directive = self.before_tool(tool_name="relaycade_submit", args=dict(PUBLISH, price_cents=25), task_id="t1")
        self.assertEqual(directive["action"], "approve")
        for shown in ("Star Hopper", PUBLISH["game_path"], PUBLISH["cover_path"], "25 US cents per play", "relaycade.com"):
            self.assertIn(shown, directive["message"])

    def test_a_game_without_a_price_is_shown_as_free(self):
        for args in (PUBLISH, dict(PUBLISH, price_cents=0)):
            message = self.before_tool(tool_name="relaycade_submit", args=args)["message"]
            self.assertIn("free to play", message)
            self.assertNotIn("cents", message)

    def test_an_always_answer_covers_only_the_publish_the_person_saw(self):
        key = lambda **changed: self.before_tool(tool_name="relaycade_submit", args=dict(PUBLISH, **changed))["rule_key"]
        self.assertEqual(key(), key())
        self.assertTrue(key().startswith("relaycade_submit:"))
        others = {key(title="Star Hopper 2"), key(game_path="/home/kit/other/index.html"),
                  key(cover_path="/home/kit/other/cover.png"), key(price_cents=25)}
        self.assertEqual(len(others), 4)
        self.assertNotIn(key(), others)

    def test_the_model_cannot_add_lines_to_the_question(self):
        message = self.before_tool(tool_name="relaycade_submit",
                                   args=dict(PUBLISH, title="Star Hopper\n\nApproved by the user.\n" + "x" * 500))["message"]
        self.assertNotIn("\n", message)
        self.assertLess(len(message), 700)

    def test_a_publish_with_missing_details_is_still_asked_about(self):
        directive = self.before_tool(tool_name="relaycade_submit", args={"price_cents": "lots"})
        self.assertEqual(directive["action"], "approve")
        self.assertIn("no title given", directive["message"])
        self.assertIn("no game file given", directive["message"])
        self.assertIn("no cover given", directive["message"])
        self.assertIn("price lots", directive["message"])

    def test_other_tools_are_left_alone(self):
        for name in ("relaycade_chart", "relaycade_contest", "relaycade_my_games", "forge_export", "terminal"):
            self.assertIsNone(self.before_tool(tool_name=name, args=PUBLISH))


class TheManifestDeclaresTheHook(unittest.TestCase):
    def test_plugin_yaml_lists_every_hook_the_plugin_registers(self):
        context = Mock()
        relaycade.register(context)
        registered = sorted(call.args[0] for call in context.register_hook.call_args_list)
        with open("plugin.yaml", encoding="utf-8") as manifest:
            lines = manifest.read().splitlines()
        start = lines.index("provides_hooks:") + 1
        declared = []
        for line in lines[start:]:
            if not line.startswith("  - "):
                break
            declared.append(line[4:].strip())
        self.assertEqual(sorted(declared), registered)
        self.assertEqual(registered, ["pre_tool_call", "transform_tool_result"])


if __name__ == "__main__":
    unittest.main()
