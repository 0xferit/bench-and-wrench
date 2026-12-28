# Brand

One identity for every tool published under Ferit's Bench and Wrench.

![Ferit's Bench and Wrench](assets/bench-and-wrench/share.png)

## The idea

A workshop's shadow board is a wall with every tool's outline painted on it, so you can see at a glance what belongs where and what is missing. Each piece of software is drawn as the hand tool that does the same job, in black, with its shadow painted on yellow.

| Tool | Hand tool | Why |
| --- | --- | --- |
| Bench and Wrench | Spanner | The name of the workshop |
| Live Gantt | Tape measure | Measures how far along the work is |
| Linear Work Tree | Folding rule | A tree you fold and unfold |
| Solidity Storage Optimizer | Clamp | Squeezes records into fewer slots |

A plugin that holds one skill uses that skill's hand tool, so Solidity Workbench carries the clamp.

## Colour

| Name | Value | Use |
| --- | --- | --- |
| Board | `#ffc62b` | Icon tiles, headers, share cards |
| Shadow | `#dc9a00` | The painted shadow, and nothing else |
| Black | `#17181a` | Silhouettes, headings, solid buttons, the ground in dark mode |
| White | `#ffffff` | The page in light mode, text on black |
| Panel, panel dark | `#f4f2ec`, `#242528` | Quiet panels for commands and drawings |
| Muted, muted dark | `#56534e`, `#bdbab3` | Body text on light and on dark |

- Text on yellow is always black. Yellow is never a text colour on white: it cannot be read.
- Yellow comes in large fields, not small accents. One field a page is enough. In a drawing it may also mark the one part the drawing is about.
- There are no colours per tool. The outline tells tools apart.

## Type

- **Barlow Condensed Bold** for names and headings, tracking -0.01em, sentence case.
- **Barlow** for everything else: 400 for text, 500 on yellow, 600 for labels.
- **Geist Mono** for commands and code.

All three are free under the SIL Open Font License. The Barlow files are in `fonts/`.

## Logo

- The logo is the icon and the name. A tool's logo adds "from Ferit's Bench and Wrench" beneath.
- Keep clear space around it of a quarter of the icon's height.
- At 32 pixels and below use the ready-made small icons, which drop the shadow and the fine detail.
- Do not turn, recolour or outline a silhouette, and do not put one on a photograph.
- The full name is "Ferit's Bench and Wrench"; "Bench and Wrench" is fine once that is clear. Do not shorten it to initials in public.

## Drawing a silhouette

- One path on a 100 by 100 grid, inside the area from 11 to 91 across and 12 to 88 down. The shadow is added for you, 4 right and 5 down.
- Seen square-on from the side. No perspective, gradient or outline.
- Main parts are 11 to 15 units thick. Gaps are at least 6, or they close up when small.
- Corners are lightly rounded, 1.5 to 5 units. Holes show the board through (`fill-rule="evenodd"`).
- At most one kind of fine detail, such as the ticks on a tape. The `small` version has none.

## Voice

- Write as one person who made the thing: "Developer tools I build and maintain."
- Say what the tool does first, in plain words. Then say where it stops, just as plainly.
- No superlatives, slogans or invented numbers.
- Claude Code and Codex are named as equals, with commands for both.

## Files

- `tools.json` lists the tools and holds their silhouettes. `tokens.json` holds colours and type.
- `build.py` draws everything in `assets/` from those two. Do not edit `assets/` by hand.
- `SKILL.md` is the recipe an agent follows to use the brand or add a tool.

```sh
uv run brand/build.py                          # every tool
uv run brand/build.py live-gantt --out DIR     # one tool, into another repository
```

## Use it from Claude Code and Codex

Inside this repository both already see the skill `bench-and-wrench-brand`. To have it in your other repositories, clone this one and link the folder once. Run these from the clone.

Claude Code:

```sh
mkdir -p ~/.claude/skills
ln -s "$PWD/brand" ~/.claude/skills/bench-and-wrench-brand
```

Codex:

```sh
mkdir -p ~/.agents/skills
ln -s "$PWD/brand" ~/.agents/skills/bench-and-wrench-brand
```

Start a new session, then ask for the brand in plain words, or type `/bench-and-wrench-brand` in Claude Code or `$bench-and-wrench-brand` in Codex.
