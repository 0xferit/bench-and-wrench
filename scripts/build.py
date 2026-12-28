"""Build the website from the README and the catalog entries it links to."""

import html
import json
from pathlib import Path
import re
import shutil
import sys
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1]
BRAND_FILES = {
    "icon.svg": "icon.svg",
    "icon-32.png": "icon-32.png",
    "icon-192.png": "icon-192.png",
    "apple-touch-icon-180.png": "icon-square-180.png",
    "og-image.png": "share.png",
}
REPOSITORY_URL = "https://github.com/0xferit/bench-and-wrench"
INLINE_TOKEN = re.compile(r"\[([^\]]+)\]\(([^)]+)\)|\*\*([^*]+)\*\*|`([^`]+)`")
CATALOG_LINK = re.compile(r"^- \[[^\]]+\]\((tools/[a-z0-9-]+\.md)\):", re.MULTILINE)
SECTION_HEADING = re.compile(r"^## (.+)$", re.MULTILINE)
COMMAND = re.compile(r"^```\w*\n(.+?)\n```$", re.DOTALL)
COLOUR_TOKEN = re.compile(r"--([a-z-]+):\s*(#[0-9a-f]{6});")
APOSTROPHE = re.compile(r"(?<=\w)'(?=\w|\s|$)")
# The sections every entry has, in the order the page shows them, and what the page calls them.
ENTRY_SECTIONS = {
    "When it is useful": "Good for",
    "Limits to understand": "Limits",
    "Why it earns a place": "Why it is here",
}


def _prose(text):
    return html.escape(APOSTROPHE.sub("\u2019", text))


def _inline(text):
    parts = []
    cursor = 0
    for match in INLINE_TOKEN.finditer(text):
        parts.append(_prose(text[cursor:match.start()]))
        label, target, strong, code = match.groups()
        if target is not None:
            parsed = urlsplit(target)
            if parsed.scheme not in ("", "https", "http") or (parsed.netloc and not parsed.scheme):
                raise ValueError(f"Unsupported link: {target}")
            parts.append(f'<a href="{html.escape(target)}">{_prose(label)}</a>')
        elif strong is not None:
            parts.append(f"<strong>{_prose(strong)}</strong>")
        else:
            parts.append(f"<code>{html.escape(code)}</code>")
        cursor = match.end()
    parts.append(_prose(text[cursor:]))
    return "".join(parts)


def _blocks(text):
    blocks = []
    for chunk in re.split(r"\n\s*\n", text.strip()):
        lines = chunk.splitlines()
        command = COMMAND.match(chunk)
        if command:
            blocks.append(("command", command.group(1)))
        elif lines and all(line.startswith("- ") for line in lines):
            blocks.append(("ul", [line[2:] for line in lines]))
        elif lines:
            blocks.append(("p", " ".join(line.strip() for line in lines)))
    return blocks


def _command(label, commands):
    # Each word is a span so that a command wraps only at its spaces, and each command is a line of its own.
    lines = "\n".join(
        '<span class="line">' + re.sub(r"\S+", lambda word: f"<span>{html.escape(word.group())}</span>", line)
        for line in commands.splitlines()
    ).replace("\n", "\n</span>") + "</span>"
    heading = f'<p class="command-label">{_prose(label)}</p>' if label else ""
    return f'<div class="command">{heading}<pre><code>{lines}</code></pre></div>'


def _render(blocks):
    output = []
    label = ""
    for at, (kind, value) in enumerate(blocks):
        if kind == "command":
            output.append(_command(label, value))
            label = ""
        elif kind == "ul":
            output.append("<ul>" + "".join(f"<li>{_inline(item)}</li>" for item in value) + "</ul>")
        elif value.endswith(":") and blocks[at + 1:at + 2] and blocks[at + 1][0] == "command":
            label = value[:-1]
        else:
            output.append(f"<p>{_inline(value)}</p>")
    return "".join(output)


def _parse(text):
    """Split a document into its title, its opening blocks and its second-level sections."""
    pieces = SECTION_HEADING.split(text)
    title, _, opening = pieces[0].partition("\n")
    if not title.startswith("# "):
        raise ValueError("A document must start with its title")
    return title[2:].strip(), _blocks(opening), {pieces[at]: pieces[at + 1] for at in range(1, len(pieces), 2)}


def _links(blocks):
    texts = [text for kind, value in blocks if kind != "command" for text in (value if kind == "ul" else [value])]
    return [(label, target) for text in texts for label, target, _, _ in INLINE_TOKEN.findall(text) if target]


def _silhouettes(root):
    """Each tool's outline over its painted shadow, as the brand kit draws it."""
    return {
        tool["id"]: '<svg class="outline" viewBox="0 0 100 100" aria-hidden="true">'
        f'<path class="shadow" transform="translate(4 5)" d="{html.escape(tool["silhouette"])}"/>'
        f'<path d="{html.escape(tool["silhouette"])}"/></svg>'
        for tool in json.loads((root / "brand/tools.json").read_text("utf-8"))
    }


def _tool(root, path, silhouettes):
    title, opening, sections = _parse((root / path).read_text())
    missing = [heading for heading in ENTRY_SECTIONS if heading not in sections]
    if not opening:
        missing.insert(0, "an opening paragraph")
    if missing:
        raise ValueError(f"{path} is missing {', '.join(missing)}")
    access = _blocks(sections[next(reversed(sections))])
    if not _links(access):
        raise ValueError(f"Missing primary link in {path}")
    lists = [at for at, (kind, _) in enumerate(access) if kind == "ul"]
    steps = access[:lists[0]] if lists else access
    links = _links(access[lists[0]:]) if lists else []
    # A tool with no install command is one to open, so its link is the main action.
    style = "tool-link" if any(kind == "command" for kind, _ in steps) else "tool-open"
    link = f'<p class="{style}">{_inline("[{}]({})".format(*links[0]))}</p>' if links else ""
    for text in sections.values():
        _render(_blocks(text))
    slug = Path(path).stem
    picture = root / "site/pictures" / f"{slug}.svg"
    notes = "".join(
        f'<section><h3>{name}</h3>{_render(_blocks(sections[heading]))}</section>'
        for heading, name in ENTRY_SECTIONS.items()
    )
    return f'''    <article class="tool" id="{slug}">
      {picture.read_text().strip() if picture.exists() else "<div></div>"}
      <div>
        <h2>{silhouettes.get(slug, "")}{_prose(title)}</h2>
        <div class="tool-intro">{_render(opening)}</div>
        <div class="tool-access">{_render(steps)}{link}</div>
        <details><summary>Uses and limits</summary><div class="notes">{notes}</div></details>
      </div>
    </article>'''


def _fill(template, values):
    missing = set(re.findall(r"{{(\w+)}}", template)) - values.keys()
    if missing:
        raise ValueError(f"Unknown template fields: {', '.join(sorted(missing))}")
    return re.sub(r"{{(\w+)}}", lambda match: values[match.group(1)], template)


def _build(root):
    title, opening, sections = _parse((root / "README.md").read_text())
    tagline, intro = [value for kind, value in opening if kind == "p"][:2]
    catalog = CATALOG_LINK.findall(sections["On the bench"])
    if not catalog:
        raise ValueError("The catalog contains no tools")
    address = next((target for _, target in _links(_blocks(sections["Deployment"])) if target.startswith("https://")), None)
    if address is None:
        raise ValueError("The README's Deployment section must link to the public website")
    palette = dict(reversed(COLOUR_TOKEN.findall((root / "site/style.css").read_text())))
    silhouettes = _silhouettes(root)
    values = {
        "title": _prose(title),
        "tagline": _prose(tagline),
        "intro": _prose(intro),
        "repository_url": REPOSITORY_URL,
        "site_address": html.escape(address.rstrip("/") + "/"),
        "tools": "\n".join(_tool(root, path, silhouettes) for path in catalog),
        "theme_brand": palette["brand"],
        "wall": "".join(silhouettes.values()),
    }
    page = _fill((root / "site/template.html").read_text(), values)
    output = root / "dist"
    shutil.rmtree(output, ignore_errors=True)
    shutil.copytree(root / "site/assets", output / "assets")
    (output / "index.html").write_text(page)
    for name, source in BRAND_FILES.items():
        shutil.copy2(root / "brand/assets/bench-and-wrench" / source, output / "assets" / name)
    for name in ("style.css", "app.js", "robots.txt"):
        shutil.copy2(root / "site" / name, output / name)
    print(f"Built {len(catalog)} catalog entries into dist/")


if __name__ == "__main__":
    try:
        _build(ROOT)
    except (OSError, ValueError, KeyError, AttributeError) as error:
        sys.exit(f"Website build failed: {error}")
