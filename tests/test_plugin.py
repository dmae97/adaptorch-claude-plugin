"""Public submission boundaries; run with the Python standard library only."""

import json
import re
import struct
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / ".claude-plugin/plugin.json"


class PluginTests(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads(MANIFEST.read_text())
        self.server = self.manifest["mcpServers"]["adaptorch"]

    def test_exact_public_package_and_remote_profile(self):
        self.assertEqual(set(self.manifest["mcpServers"]), {"adaptorch"})
        self.assertEqual(self.server["command"], "uvx")
        self.assertEqual(self.server["args"], [
            "--python", "3.12", "--from", "adaptorch-mcp==0.6.0",
            "adaptorch-mcp-client", "--transport", "stdio",
        ])
        self.assertEqual(self.server["env"]["ADAPTORCH_MCP_EXPOSURE_PROFILE"], "remote")
        self.assertNotIn("hooks", self.manifest)

    def test_sensitive_credentials_only_enter_process_environment(self):
        options = self.manifest["userConfig"]
        self.assertTrue(options["api_token"]["sensitive"])
        self.assertTrue(options["provider_key"]["sensitive"])
        self.assertEqual(self.server["env"], {
            "ADAPTORCH_CONTROL_PLANE_TOKEN": "${user_config.api_token}",
            "ADAPTORCH_MCP_EXPOSURE_PROFILE": "remote",
            "ADAPTORCH_MCP_PROVIDER": "${user_config.provider}",
            "ADAPTORCH_MCP_PROVIDER_MODEL": "${user_config.provider_model}",
            "ADAPTORCH_MCP_PROVIDER_API_KEY": "${user_config.provider_key}",
        })
        refs = re.findall(r"\$\{([^}]+)\}", MANIFEST.read_text())
        self.assertEqual(set(refs), {"user_config." + key for key in options})

    def test_no_parent_registry_redirect_or_engine_dependency(self):
        self.assertFalse((ROOT / "pyproject.toml").exists())
        self.assertFalse((ROOT / "uv.toml").exists())
        self.assertFalse((ROOT / ".npmrc").exists())
        text = MANIFEST.read_text()
        self.assertNotIn("adaptorch.git", text)
        self.assertNotIn("adaptorch_mcp_legacy", text)
        self.assertNotIn("--index", text)

    def test_marketplace_points_at_this_plugin(self):
        marketplace = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
        self.assertEqual(marketplace["name"], "adaptorch")
        self.assertEqual(len(marketplace["plugins"]), 1)
        entry = marketplace["plugins"][0]
        self.assertEqual(entry["name"], self.manifest["name"])
        self.assertEqual(entry["source"], "./")

    def test_directory_metadata_and_icon(self):
        for key in ("name", "description", "author", "version", "license"):
            self.assertTrue(self.manifest[key])
        self.assertTrue((ROOT / "LICENSE").is_file())
        readme = (ROOT / "README.md").read_text()
        self.assertGreater(len(readme.split()), 40)
        self.assertIn("## Example prompts", readme)
        for url in ("/privacy", "/terms", "/data-retention"):
            self.assertIn("https://adaptorch.com" + url, readme)
        image = (ROOT / ".claude-plugin/icon.png").read_bytes()
        self.assertEqual(image[:8], b"\x89PNG\r\n\x1a\n")
        width, height = struct.unpack(">II", image[16:24])
        self.assertEqual(width, height)
        self.assertTrue(512 <= width <= 2048)
        self.assertLess(len(image), 2 * 1024 * 1024)

    def test_skill_readme_and_license_name_the_copyright_holder(self):
        notice = "Copyright (c) 2026 ClassicMate"
        skill = (ROOT / "skills/adaptorch/SKILL.md").read_text()
        self.assertIn("\nlicense: Proprietary. " + notice, skill.split("\n---\n")[0])
        self.assertIn(notice, (ROOT / "README.md").read_text())
        self.assertIn(notice, (ROOT / "LICENSE").read_text())

    def test_skill_requires_user_authorization_and_never_requests_chat_keys(self):
        skill = (ROOT / "skills/adaptorch/SKILL.md").read_text()
        self.assertTrue(skill.startswith("---\nname: adaptorch\n"))
        self.assertIn("Submit a run only when the user asked for one", skill)
        self.assertIn("Never ask the user to paste either key into chat", skill)
        for term in ("Full50", "conformal", "route_topology", "get_traces"):
            self.assertNotIn(term.lower(), skill.lower())


if __name__ == "__main__":
    unittest.main()
