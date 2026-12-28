# Design

The site is one page that answers three questions about each tool: what it does, how to get it, and where it stops. It follows the [brand guide](brand/README.md). `site/style.css` repeats the brand's colours, and the tests check that they match.

- **One picture.** The shadow board in the header is the page's one large image: every tool's silhouette on yellow, drawn from `brand/tools.json`, so a new tool appears there by itself.
- **One accent.** Yellow (`--brand`) fills the header and the icon tiles, and marks one part of each tool's drawing, the part the tool is about. It is never used for text.
- **Three typefaces.** Barlow Condensed Bold sets the title and the tools' names, Barlow everything else, and Geist Mono the commands and code. Headings are sentence case.
- **Drawings show the idea.** Each tool has a small flat drawing of what it does, not a picture of its screen. Ink is what exists, the soft grey is what is planned or empty. Each sits on the same quiet panel as the commands.
- **Limits are one step away.** Each tool's uses and limits open in place, under the same label, "Uses and limits".
- **Soft edges, quiet controls.** Panels, bars and buttons have rounded corners. Copy stays light until it is used, so the commands are read first. The one solid button on the page opens a tool.
- **No motion.** Nothing moves, loads late or depends on scrolling. Controls only fade between colours.
- **Both themes.** Dark mode redefines the same colour names. Text keeps a contrast of at least 4.5:1 in both, which the tests check.
