#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["fonttools==4.69.1", "uharfbuzz>=0.50,<1", "resvg-py==0.6.0"]
# ///
"""Draw every brand file from tools.json and tokens.json.

  uv run brand/build.py                         all tools, into brand/assets/
  uv run brand/build.py live-gantt              one tool
  uv run brand/build.py live-gantt --out DIR    one tool, into DIR (another repository)

Files for each tool:
  icon.svg, icon-512/192/48/32/16.png   rounded tile, transparent corners
  icon-square.svg, icon-square-1024.png, icon-square-180.png   full tile, for hosts that round it
  silhouette-black.svg, silhouette-yellow.svg   the hand tool alone
  logo-on-light.svg, logo-on-dark.svg   icon and name, text as outlines
  share.svg, share.png   1200 by 630 link preview
"""
import argparse
import json
import re
from pathlib import Path

import resvg_py
import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
COLOR = {t["name"]: t["value"] for t in json.loads((HERE / "tokens.json").read_text("utf-8"))["color"]}
YELLOW, SHADOW, BLACK, WHITE = (COLOR[n] for n in ("board", "shadow", "black", "white"))
FAMILY = "Ferit’s Bench and Wrench"
PARENT = "bench-and-wrench"
SMALL = 32  # at this size and below: simplified silhouette, no painted shadow


class Face:
    def __init__(self, file):
        data = (HERE / "fonts" / file).read_bytes()
        self.hb = hb.Font(hb.Face(data))
        self.tt = TTFont(HERE / "fonts" / file)
        self.glyphs, self.order = self.tt.getGlyphSet(), self.tt.getGlyphOrder()
        self.upm = self.tt["head"].unitsPerEm

    def shape(self, text):
        buffer = hb.Buffer()
        buffer.add_str(text)
        buffer.guess_segment_properties()
        hb.shape(self.hb, buffer, {"kern": True, "liga": True})
        return list(zip(buffer.glyph_infos, buffer.glyph_positions))

    def width(self, text, size, track=0):
        run = self.shape(text)
        return (sum(p.x_advance for _, p in run) / self.upm + track * (len(run) - 1)) * size

    def path(self, text, size, x, y, fill, track=0):
        """The text as an outline, so a file never depends on an installed font."""
        k, pen = size / self.upm, SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
        for info, pos in self.shape(text):
            to = TransformPen(pen, (k, 0, 0, -k, x + pos.x_offset * k, y - pos.y_offset * k))
            self.glyphs[self.order[info.codepoint]].draw(to)
            x += pos.x_advance * k + track * size
        return f'<path fill="{fill}" d="{pen.getCommands()}"/>'

    def balance(self, text, size, width, track=0):
        """Wrap to as few lines as fit, then even them out so no word is left alone."""
        count = len(self.wrap(text, size, width, track))
        while len(self.wrap(text, size, width - 10, track)) == count and width > 200:
            width -= 10
        return self.wrap(text, size, width, track)

    def wrap(self, text, size, width, track=0):
        lines = [""]
        for word in text.split():
            trial = f"{lines[-1]} {word}".strip()
            if lines[-1] and self.width(trial, size, track) > width:
                lines.append(word)
            else:
                lines[-1] = trial
        return lines


BOLD, MEDIUM = Face("BarlowCondensed-Bold.ttf"), Face("Barlow-Medium.ttf")
TIGHT = -0.01


def shape(d, fill, x=0.0, y=0.0):
    move = f' transform="translate({x} {y})"' if x or y else ""
    return f'<path{move} fill="{fill}" fill-rule="evenodd" d="{d}"/>'


def hung(tool):
    """The silhouette over its painted shadow, always down and to the right."""
    return shape(tool["silhouette"], SHADOW, 4, 5) + shape(tool["silhouette"], BLACK)


def place(body, x, y, scale):
    return f'<g transform="translate({x:g} {y:g}) scale({scale:g})">{body}</g>'


def tile(tool, small=False, square=False):
    body = shape(tool.get("small") or tool["silhouette"], BLACK) if small else hung(tool)
    return f'<rect width="100" height="100"{"" if square else " rx=\"22\""} fill="{YELLOW}"/>{body}'


def svg(body, width, height, title):
    title = title.replace("&", "&amp;").replace("<", "&lt;")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:g} {height:g}" width="{width:g}" '
            f'height="{height:g}" role="img"><title>{title}</title>{body}</svg>\n')


def logo(tool, ink):
    size, x = 60, 122
    if tool["id"] == PARENT:
        text = BOLD.path(tool["name"], size, x, 71, ink, TIGHT)
        end = BOLD.width(tool["name"], size, TIGHT)
    else:
        by = f"from {FAMILY}"
        text = BOLD.path(tool["name"], size, x, 55, ink, TIGHT) + MEDIUM.path(by, 23, x, 88, ink)
        end = max(BOLD.width(tool["name"], size, TIGHT), MEDIUM.width(by, 23))
    return svg(tile(tool) + text, round(x + end + 4), 100, tool["name"])


def share(tool, tools):
    body, left = f'<rect width="1200" height="630" fill="{YELLOW}"/>', 72
    if tool["id"] == PARENT:
        spots = [(655, 50, 2.5), (915, 60, 2.4), (665, 320, 2.4), (915, 320, 2.4)]
        wall = [tool] + [t for t in tools if t["id"] != PARENT][-3:]
        body += "".join(place(hung(t), *spot) for t, spot in zip(wall, spots))
        room = 540
    else:
        body += place(hung(tool), 700, 95, 4.4)
        parent = next(t for t in tools if t["id"] == PARENT)
        body += place(shape(parent["small"], BLACK), left - 8, 56, 0.6) + MEDIUM.path(FAMILY, 28, left + 60, 96, BLACK)
        room = 600
    size = next((s for s in (104, 92, 80, 68)
                 if max(BOLD.width(w, s, TIGHT) for w in BOLD.wrap(tool["name"], s, room, TIGHT)) <= room
                 and len(BOLD.wrap(tool["name"], s, room, TIGHT)) <= 2), 60)
    names, lines = BOLD.balance(tool["name"], size, room, TIGHT), MEDIUM.balance(tool["line"], 34, 540)
    y = 560 - (len(lines) - 1) * 46
    for i, line in enumerate(lines):
        body += MEDIUM.path(line, 34, left, y + i * 46, BLACK)
    for i, line in enumerate(reversed(names)):
        body += BOLD.path(line, size, left - 2, y - 66 - i * size, BLACK, TIGHT)
    return svg(body, 1200, 630, tool["name"])


def png(source, width):
    return bytes(resvg_py.svg_to_bytes(svg_string=source, width=width))


def check(tool):
    for key in ("id", "name", "hand_tool", "line", "silhouette"):
        if not tool.get(key):
            raise SystemExit(f"{tool.get('id', '?')}: {key} is missing in tools.json")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", tool["id"]):
        raise SystemExit(f"{tool['id']}: use lower-case letters, digits and hyphens")
    for key in ("silhouette", "small"):
        if not re.fullmatch(r"[MLHVCSQTAZmlhvcsqtaz0-9eE\s,.+-]*", tool.get(key, "")):
            raise SystemExit(f"{tool['id']}: {key} must be SVG path data only")


def build(tool, tools, out):
    out.mkdir(parents=True, exist_ok=True)
    name = tool["name"]
    text = {
        "icon.svg": svg(tile(tool), 100, 100, name),
        "icon-square.svg": svg(tile(tool, square=True), 100, 100, name),
        "silhouette-black.svg": svg(shape(tool["silhouette"], BLACK), 100, 100, name),
        "silhouette-yellow.svg": svg(shape(tool["silhouette"], YELLOW), 100, 100, name),
        "logo-on-light.svg": logo(tool, BLACK),
        "logo-on-dark.svg": logo(tool, WHITE),
        "share.svg": share(tool, tools),
    }
    for file, source in text.items():
        (out / file).write_text(source, "utf-8")
    for size in (512, 192, 48, 32, 16):
        (out / f"icon-{size}.png").write_bytes(png(svg(tile(tool, small=size <= SMALL), 100, 100, name), size))
    for size in (1024, 180):
        (out / f"icon-square-{size}.png").write_bytes(png(text["icon-square.svg"], size))
    (out / "share.png").write_bytes(png(text["share.svg"], 1200))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("tool", nargs="?", help="a tool's id in tools.json; leave out for all")
    parser.add_argument("--out", type=Path, help="write one tool's files here instead of brand/assets/<id>")
    args = parser.parse_args()
    if args.out and not args.tool:
        parser.error("--out needs a tool")
    tools = json.loads((HERE / "tools.json").read_text("utf-8"))
    for tool in tools:
        check(tool)
    chosen = [t for t in tools if args.tool in (None, t["id"])]
    if not chosen:
        parser.error(f"no tool {args.tool!r} in tools.json")
    for tool in chosen:
        out = args.out or HERE / "assets" / tool["id"]
        build(tool, tools, out)
        print(f"{tool['name']}: {out}")


if __name__ == "__main__":
    main()
