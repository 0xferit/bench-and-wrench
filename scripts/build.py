"""Build the website from the README and the catalog entries it links to."""

import html
from pathlib import Path
import re
import shutil
import sys
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1]
REPOSITORY_URL = "https://github.com/0xferit/bench-and-wrench"
INLINE_TOKEN = re.compile(r"\[([^\]]+)\]\(([^)]+)\)|\*\*([^*]+)\*\*|`([^`]+)`")
CATALOG_LINK = re.compile(r"^- \[[^\]]+\]\((tools/[a-z0-9-]+\.md)\):", re.MULTILINE)
SECTION_HEADING = re.compile(r"^## (.+)$", re.MULTILINE)
COMMAND = re.compile(r"^```\w*\n(.+?)\n```$", re.DOTALL)
RELATIONSHIP = re.compile(r"\*\*Relationship: ([^.]+)\.\*\*")
LABEL = re.compile(r"\*\*([^*]+):\*\* (.+)")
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


def _render(blocks):
    output = []
    for kind, value in blocks:
        if kind == "p":
            output.append(f"<p>{_inline(value)}</p>")
        elif kind == "ul":
            output.append("<ul>" + "".join(f"<li>{_inline(item)}</li>" for item in value) + "</ul>")
        else:
            # Each word is a span so that a command wraps only at its spaces.
            words = re.sub(r"\S+", lambda word: f"<span>{html.escape(word.group())}</span>", value)
            output.append(f'<div class="command"><pre><code>{words}</code></pre></div>')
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


def _tool(root, path, labels):
    title, opening, sections = _parse((root / path).read_text())
    paragraphs = [value for kind, value in opening if kind == "p"]
    relationship = RELATIONSHIP.match(paragraphs[0]) if paragraphs else None
    if relationship is None:
        raise ValueError(f"Missing relationship in {path}")
    missing = [heading for heading in ENTRY_SECTIONS if heading not in sections]
    if len(paragraphs) < 2:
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
        <h2>{_prose(title)}</h2>
        <p class="tool-label">{_prose(labels[relationship.group(1)].partition(". ")[0].rstrip("."))}</p>
        <div class="tool-intro">{_render([("p", value) for value in paragraphs[1:]])}</div>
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
    labels = dict(LABEL.match(item).groups() for kind, items in _blocks(sections["What the labels mean"]) if kind == "ul" for item in items)
    palette = dict(reversed(COLOUR_TOKEN.findall((root / "site/style.css").read_text())))
    values = {
        "title": _prose(title),
        "tagline": _prose(tagline),
        "intro": _prose(intro),
        "repository_url": REPOSITORY_URL,
        "site_address": html.escape(address.rstrip("/") + "/"),
        "tools": "\n".join(_tool(root, path, labels) for path in catalog),
        "credit": _inline(" ".join(sections["Credits"].split())),
        "theme_brand": palette["brand"],
        "theme_ink": palette["ink"],
        "theme_paper": palette["paper"],
        "theme_accent": palette["brand"],
    }
    page = _fill((root / "site/template.html").read_text(), values)
    mark = _fill((root / "site/assets/mark.svg").read_text(), values)
    output = root / "dist"
    shutil.rmtree(output, ignore_errors=True)
    shutil.copytree(root / "site/assets", output / "assets")
    (output / "index.html").write_text(page)
    (output / "assets/mark.svg").write_text(mark)
    for name in ("style.css", "app.js", "robots.txt"):
        shutil.copy2(root / "site" / name, output / name)
    print(f"Built {len(catalog)} catalog entries into dist/")


if __name__ == "__main__":
    try:
        _build(ROOT)
    except (OSError, ValueError, KeyError, AttributeError) as error:
        sys.exit(f"Website build failed: {error}")
