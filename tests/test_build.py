import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def palettes():
    blocks = re.findall(r":root \{([^}]*)\}", (ROOT / "site/style.css").read_text())
    light, dark = (dict(re.findall(r"--([a-z-]+): (#[0-9a-f]{6});", block)) for block in blocks)
    return light, {**light, **dark}


def luminance(colour):
    channels = [int(colour[at:at + 2], 16) / 255 for at in (1, 3, 5)]
    linear = [value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4 for value in channels]
    return sum(weight * value for weight, value in zip((0.2126, 0.7152, 0.0722), linear))


class WebsiteBuildTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        for name in ("site", "scripts", "tools", "brand"):
            shutil.copytree(ROOT / name, self.root / name)
        shutil.copy2(ROOT / "README.md", self.root / "README.md")

    def build(self):
        return subprocess.run(
            [sys.executable, "-B", str(self.root / "scripts/build.py")],
            cwd=self.root, text=True, capture_output=True,
        )

    def test_catalog_is_rendered_and_new_entries_need_no_layout_code(self):
        readme = self.root / "README.md"
        readme.write_text(readme.read_text().replace(
            "## What belongs here",
            "- [Boundary tool](tools/boundary-tool.md): A test tool.\n\n## What belongs here",
        ))
        (self.root / "tools/boundary-tool.md").write_text(
            "# Boundary tool\n\nA boundary example.\n\n"
            "## Why it earns a place\n\nA singular use.\n\n"
            "## When it is useful\n\n- A singular moment.\n\n"
            "## Limits to understand\n\nA real limitation.\n\n"
            "## Open it\n\n[Open tool](https://example.com/tool).\n"
        )
        result = self.build()
        self.assertEqual(result.returncode, 0, result.stderr)
        page = (self.root / "dist/index.html").read_text()
        for name in ("Live Gantt", "Linear Work Tree", "Solidity Storage Optimizer", "Boundary tool"):
            self.assertIn(name, page)
        self.assertIn('href="https://example.com/tool"', page)
        self.assertIn("A real limitation.", page)
        self.assertIn("A singular moment.", page)
        self.assertEqual(re.findall(r'<article class="tool" id="([^"]+)"', page), ["live-gantt", "linear-work-tree", "solidity-storage-optimizer", "boundary-tool"])
        self.assertNotIn("{{", page)
        self.assertTrue((self.root / "dist/assets/icon.svg").is_file())

    def test_an_entry_missing_one_of_the_four_parts_fails_before_producing_a_page(self):
        entry = self.root / "tools/live-gantt.md"
        entry.write_text(entry.read_text().replace("## When it is useful", "## When it helps"))
        result = self.build()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("tools/live-gantt.md", result.stderr)
        self.assertIn("When it is useful", result.stderr)
        self.assertFalse((self.root / "dist/index.html").exists())

    def test_raw_markup_is_rendered_as_text(self):
        path = self.root / "tools/live-gantt.md"
        path.write_text(path.read_text().replace(
            "## Why it earns a place", '<img src=x onerror=alert(1)>\n\n## Why it earns a place',
        ))
        result = self.build()
        self.assertEqual(result.returncode, 0, result.stderr)
        page = (self.root / "dist/index.html").read_text()
        self.assertIn("&lt;img src=x onerror=alert(1)&gt;", page)
        self.assertNotIn("<img src=x", page)

    def test_crawler_policy_is_published_at_the_site_root(self):
        policy = "User-agent: ExampleCrawler\nAllow: /field-notes\n"
        (self.root / "site/robots.txt").write_text(policy)
        result = self.build()
        self.assertEqual(result.returncode, 0, result.stderr)
        output = self.root / "dist/robots.txt"
        self.assertTrue(output.is_file())
        self.assertEqual(output.read_text(), policy)

    def test_stale_output_is_removed_before_building(self):
        stale = self.root / "dist/assets/fonts/retired-font.woff2"
        stale.parent.mkdir(parents=True)
        stale.write_text("retired")
        result = self.build()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(stale.exists())
        self.assertTrue((self.root / "dist/index.html").is_file())

    def test_unsafe_link_fails_before_producing_a_page(self):
        path = self.root / "tools/live-gantt.md"
        path.write_text(path.read_text().replace(
            "https://github.com/0xferit/live-gantt/pull/2", "javascript:alert",
        ))
        result = self.build()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Unsupported link", result.stderr)
        self.assertFalse((self.root / "dist/index.html").exists())

    def test_missing_catalog_entry_reports_its_path(self):
        (self.root / "tools/linear-work-tree.md").unlink()
        result = self.build()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("linear-work-tree.md", result.stderr)
        self.assertFalse((self.root / "dist/index.html").exists())

    def test_every_fragment_and_asset_the_page_links_exists(self):
        result = self.build()
        self.assertEqual(result.returncode, 0, result.stderr)
        page = (self.root / "dist/index.html").read_text()
        self.assertEqual(set(re.findall(r'href="#([^"]+)"', page)) - set(re.findall(r'\bid="([^"]+)"', page)), set())
        assets = set(re.findall(r'(?:href|src)="((?:assets/|style|app)[^"#]+)', page))
        self.assertIn("assets/icon-32.png", assets)
        self.assertEqual({path for path in assets if not (self.root / "dist" / path).is_file()}, set())

    def test_plugin_homepages_on_the_site_lead_to_an_entry(self):
        result = self.build()
        self.assertEqual(result.returncode, 0, result.stderr)
        page = (self.root / "dist/index.html").read_text()
        for manifest in (ROOT / "plugins").glob("*/.claude-plugin/plugin.json"):
            homepage = json.loads(manifest.read_text())["homepage"]
            self.assertIn(f'id="{homepage.split("#")[1]}"', page)

    def test_every_plugin_shows_install_commands_for_claude_code_and_codex(self):
        result = self.build()
        self.assertEqual(result.returncode, 0, result.stderr)
        page = (self.root / "dist/index.html").read_text()
        blocks = re.findall(r'<div class="command"><p class="command-label">(.*?)</p><pre><code>(.*?)</code>', page, re.DOTALL)
        shown = [(host, re.sub(r"<[^>]+>", "", code)) for host, code in blocks]
        expected = []
        for plugin in json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())["plugins"]:
            for host, tool, verb in (("Claude Code", "claude", "install"), ("Codex", "codex", "add")):
                expected.append((host, f"{tool} plugin marketplace add 0xferit/bench-and-wrench\n{tool} plugin {verb} {plugin['name']}@bench-and-wrench"))
        self.assertEqual(shown, expected)

    def test_public_address_comes_from_the_readme(self):
        readme = self.root / "README.md"
        text = readme.read_text().replace("https://bench-and-wrench.0xferit.workers.dev/", "https://example.test/bench/")
        readme.write_text(text)
        result = self.build()
        self.assertEqual(result.returncode, 0, result.stderr)
        page = (self.root / "dist/index.html").read_text()
        self.assertIn('<meta property="og:image" content="https://example.test/bench/assets/og-image.png">', page)

    def test_theme_colours_match_the_brand_kit(self):
        result = self.build()
        self.assertEqual(result.returncode, 0, result.stderr)
        light, _ = palettes()
        self.assertIn(f'<meta name="theme-color" content="{light["brand"]}">', (self.root / "dist/index.html").read_text())
        kit = {colour["name"]: colour["value"] for colour in json.loads((ROOT / "brand/tokens.json").read_text())["color"]}
        for ours, theirs in {"brand": "board", "brand-shadow": "shadow", "on-brand": "black", "ink": "black", "paper": "white", "panel": "panel", "muted": "muted"}.items():
            self.assertEqual(light[ours], kit[theirs], ours)

    def test_the_header_shows_every_tool_in_the_brand_kit(self):
        result = self.build()
        self.assertEqual(result.returncode, 0, result.stderr)
        page = (self.root / "dist/index.html").read_text()
        wall = re.search(r'<div class="wall">(.*?)</div>', page, re.DOTALL).group(1)
        for tool in json.loads((ROOT / "brand/tools.json").read_text()):
            self.assertIn(f'd="{tool["silhouette"]}"', wall)

    def test_text_contrast_is_at_least_four_and_a_half_to_one_in_both_palettes(self):
        for scheme in palettes():
            for text, ground in (("ink", "paper"), ("muted", "paper"), ("ink", "panel"), ("muted", "panel"), ("paper", "ink"), ("on-brand", "brand")):
                darker, lighter = sorted(luminance(scheme[name]) for name in (text, ground))
                self.assertGreaterEqual((lighter + 0.05) / (darker + 0.05), 4.5, f"--{text} on --{ground}")


if __name__ == "__main__":
    unittest.main()
