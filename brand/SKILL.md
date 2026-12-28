---
name: bench-and-wrench-brand
description: Apply the Ferit's Bench and Wrench brand to a tool, page, README, icon or share card, and add a new tool to the family with its own icon, logo and share card.
---

# Bench and Wrench brand

The idea is a workshop's shadow board: a yellow wall where every tool has its own black outline and its own place. The rules are in `README.md` beside this file. Read it first; the exact values are in `tokens.json`.

This folder is `brand/` in https://github.com/0xferit/bench-and-wrench. If you only have this file, clone that repository and work from its `brand/` folder.

## Use the brand on something that exists

1. Take the finished files from `assets/<tool id>/`. Never redraw, recolour or approximate a silhouette.
2. Take colours, type and wording rules from `README.md`.
3. Check text contrast (4.5:1) in light and dark mode.

## Add a new tool

1. **Choose the hand tool.** Ask what the software does to its material, then name the workshop tool that does the same: a tape measures progress, a clamp squeezes storage. It must be recognisable from its outline and different from every `hand_tool` in `tools.json`. Offer the person two or three candidates with one line on each, and let them pick, unless they already named one.
2. **Draw the silhouette** as one SVG path on a 100 by 100 grid, following "Drawing a silhouette" in `README.md`. Draw a second path, `small`, with fine detail removed.
3. **Add the entry** to the end of `tools.json`: `id`, `name`, `hand_tool`, `line` (one plain sentence, under 70 characters, naming Claude Code and Codex if it runs in both), `silhouette`, `small`.
4. **Build** with `uv run brand/build.py <id>`. Add `--out <folder>` to write the files straight into the tool's own repository. Adding a tool also changes the family's share card, so run `uv run brand/build.py bench-and-wrench` too.
5. **Look at the result.** Open `icon-512.png`, `icon-32.png`, `icon-16.png` and `share.png`. If you cannot tell the tool apart from the others at 16 pixels, simplify `small` and build again.
6. **Show the person** the icon and share card before you put them in a published plugin or page.

## Put the files to work

| Where | File |
| --- | --- |
| Plugin icon, `.claude-plugin/icon.png` | `icon-square-1024.png` |
| Top of a README | `logo-on-light.svg` and `logo-on-dark.svg` in a `<picture>` |
| Browser tab | `icon-32.png`, `icon-16.png` |
| Phone home screen | `icon-square-180.png` |
| Link preview, GitHub social preview | `share.png` |
| Inside an interface | `silhouette-black.svg` on light or yellow, `silhouette-yellow.svg` on black |

## Before a plugin goes to Anthropic's plugin directory

- **Make the icon final before the first submission.** The directory refuses an update that adds, changes or removes some of a plugin's images or fonts, the icon included. The only other way through is an appeal that says why the change is needed.
- For a new plugin, ship no image or font except the icon, and do not name an image file or point to the icon in a skill or other text. A README logo or browser icon belongs outside the folder that is submitted.
- Every push to the tracked branch counts as a new version, and a new version closes an open appeal. Merge nothing to that branch until the appeal is decided.

Installation instructions always cover Claude Code and Codex as equals, each with its own commands.
