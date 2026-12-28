import re
import unittest
from pathlib import Path

import __init__ as relaycade

ROOT = Path(__file__).parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
SKILL = (ROOT / "skills" / "relaycade-publish" / "SKILL.md").read_text(encoding="utf-8")
MANIFEST = (ROOT / "plugin.yaml").read_text(encoding="utf-8")
SKILL_DESCRIPTION = re.search(r"^description: (.+)$", SKILL, re.M).group(1)


class WhatTheCreatorIsTold(unittest.TestCase):
    def test_the_mcp_example_marks_the_server_untrusted(self):
        example = re.search(r"```yaml\nmcp_servers:\n(.+?)```", README, re.S).group(1)
        self.assertIn('url: "https://relaycade.com/mcp"', example)
        self.assertIn("trust: untrusted", example)

    def test_the_readme_and_the_skill_say_the_author_runs_the_site(self):
        for name, text in (("README.md", README), ("SKILL.md", SKILL)):
            self.assertRegex(text, r"TinyGuard LLC[^.]*\bruns Relaycade\b", name)

    def test_the_skill_is_for_requests_that_name_relaycade(self):
        self.assertIn("asks for Relaycade by name", SKILL_DESCRIPTION)
        for general in ("HTML5", "what's popular", "enter a game contest", "host or share"):
            self.assertNotIn(general, SKILL_DESCRIPTION)

    def test_the_skill_never_has_the_model_handle_the_token(self):
        for step in ("Authorization", "Bearer", "POST https://relaycade.com/api", "/api/v1/me/games"):
            self.assertNotIn(step, SKILL)
        self.assertIn("Never ask the creator to paste their agent token into the chat", SKILL)

    def test_the_readme_describes_both_hooks_as_they_behave(self):
        self.assertNotIn("replaces GameForge", README)
        self.assertIn("leaves GameForge’s own upload directions unchanged", README)
        self.assertIn("`pre_tool_call`", README)
        self.assertIn("approve each publish", README)

    def test_the_manifest_version_matches_the_code(self):
        self.assertIn('version: "%s"' % relaycade.VERSION, MANIFEST)
        self.assertEqual(relaycade.VERSION, "0.8.0")

    def test_the_token_help_keeps_the_token_out_of_the_chat(self):
        self.assertIn("not in the chat", relaycade.TOKEN_HELP)


if __name__ == "__main__":
    unittest.main()
