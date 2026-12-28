import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BRAND = ROOT / "brand"
FILES = {
    "icon.svg", "icon-512.png", "icon-192.png", "icon-48.png", "icon-32.png", "icon-16.png",
    "icon-square.svg", "icon-square-1024.png", "icon-square-180.png",
    "silhouette-black.svg", "silhouette-yellow.svg", "logo-on-light.svg", "logo-on-dark.svg",
    "share.svg", "share.png",
}


def luminance(value):
    parts = [int(value[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    parts = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in parts]
    return 0.2126 * parts[0] + 0.7152 * parts[1] + 0.0722 * parts[2]


class BrandTest(unittest.TestCase):
    def setUp(self):
        self.tools = json.loads((BRAND / "tools.json").read_text("utf-8"))
        self.color = {c["name"]: c["value"] for c in json.loads((BRAND / "tokens.json").read_text("utf-8"))["color"]}

    def test_each_tool_has_its_own_hand_tool_and_files(self):
        for key in ("id", "hand_tool", "silhouette"):
            values = [tool[key] for tool in self.tools]
            self.assertEqual(len(values), len(set(values)), key)
        self.assertEqual({t["id"] for t in self.tools}, {p.name for p in (BRAND / "assets").iterdir()})
        for tool in self.tools:
            folder = BRAND / "assets" / tool["id"]
            self.assertEqual(FILES, {p.name for p in folder.iterdir()})
            self.assertIn(f'd="{tool["silhouette"]}"', (folder / "icon.svg").read_text("utf-8"))

    def test_text_colours_are_readable(self):
        pairs = [("black", "board"), ("black", "white"), ("white", "black"), ("muted", "white"), ("muted", "panel"),
                 ("muted-dark", "black"), ("muted-dark", "panel-dark")]
        for text, ground in pairs:
            low, high = sorted((luminance(self.color[text]), luminance(self.color[ground])))
            self.assertGreaterEqual((high + 0.05) / (low + 0.05), 4.5, f"{text} on {ground}")

    def test_guide_lists_the_real_colours(self):
        guide = (BRAND / "README.md").read_text("utf-8")
        self.assertEqual(set(self.color.values()), set(re.findall(r"#[0-9a-f]{6}", guide)))

    def test_both_hosts_find_the_skill(self):
        for host in (".agents", ".claude"):
            self.assertTrue((ROOT / host / "skills/bench-and-wrench-brand/SKILL.md").is_file(), host)


if __name__ == "__main__":
    unittest.main()
