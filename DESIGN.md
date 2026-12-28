# Design

The site is one page that answers three questions about each tool: what it does, how to get it, and where it stops. `site/style.css` is the only definition of the values below.

- **One picture.** The spanner on vermilion is the page's one large image. It names the place, and nothing else competes with it.
- **One accent.** Vermilion (`--brand`) fills the header and marks one part of each tool's drawing, the part the tool is about. It is never used for text.
- **Two typefaces.** Archivo sets everything except commands and code, which are Geist Mono. Headings are sentence case.
- **Drawings show the idea.** Each tool has a small flat drawing of what it does, not a picture of its screen. Solid ink is what exists, a dashed outline is what is planned or empty.
- **Limits are one step away.** Each tool's uses and limits open in place, under the same label, "Uses and limits".
- **No motion.** Nothing moves, loads late or depends on scrolling.
- **Both themes.** Dark mode redefines the same colour names. Text keeps a contrast of at least 4.5:1 in both, which the tests check.
