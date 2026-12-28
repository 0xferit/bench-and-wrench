# Collection architecture

## Catalog

Each tool has one authored entry in `tools/`. That entry owns the collection's assessment: purpose, reasons for inclusion, limits, and links to supporting work. The README is the entry point and index, not a second copy of those assessments. Every entry has the same four parts, an opening paragraph on the problem it solves, why it earns a place, when it is useful and its limits, so two entries can be read side by side; the build refuses an entry that lacks any of them. Its last section says how to get the tool.

The catalog uses Markdown so it remains readable directly in the repository. The website is generated from these entries rather than maintaining a competing catalog.

## Upstream boundary

Tool implementations, releases, installation instructions, licenses, and support remain in their upstream repositories. This collection links to those authorities. It does not vendor tools or create separate release streams merely by featuring them. A skill package written for this collection is the exception: its source lives in `plugins/` and its manifest's version releases it.

Every tool in the collection is built and maintained by its owner, Ferit, so entries do not repeat it.

## Plugin marketplace

The repository is an installable marketplace for Claude Code and Codex. `.claude-plugin/marketplace.json` owns the marketplace identifier and plugin sources. External plugins are fetched directly from their upstream repositories at full commit hashes, keeping reviewed code stable until an explicit catalog update. Original packages live in `plugins/` with relative sources. `plugins/solidity-workbench` is the package for Solidity skills; Solidity Storage Optimizer is its skill `storage-optimizer`: its instruction file holds the stops, approval gates and flow; two references hold the detail; a planning tool does the arithmetic; and a Foundry project of examples is what the references point at instead of copying code. One manifest serves both hosts. The two Solidity libraries it applies stay upstream, pinned by the examples' dependency list. `evals/` holds, by package and skill, the scenarios its text is checked against by hand: invented projects, tasks and a rubric. `tests/` runs the planning tool at its command line and checks that the skill's documents name only files that exist, stay host-neutral and state the versions the examples pin. The examples run on demand, since the site workflow has no Solidity toolchain. Every tool is meant to work with both Claude Code and Codex, and every installable entry gives the commands for both; where a feature works in only one of them, the entry's limits say so.

`scripts/build_marketplace.py` derives `.agents/plugins/marketplace.json` from that catalog and the README title. The generated file adds Codex's display name and opt-in installation policy. It is tracked so a fresh clone works without a build step. Its check mode detects drift without rewriting files. The two host formats exist because Claude's catalog has no marketplace display-name field and Codex has its own presentation and installation-policy fields; their plugin identities and source pins have one authored definition.

## Brand

`brand/` holds the identity shared by every tool: the guide, colours and type, one silhouette per tool, and the script that draws icons, logos and share cards from them. The drawn files are committed so other repositories can copy them without running anything. The folder is also an agent skill; `.claude/skills` and `.agents/skills` link to it so Claude Code and Codex read the same text. It is for people working on these tools and is not in the marketplace. The website reads its silhouettes, icons and share card from here.

## Website

The site is one page. `scripts/build.py` reads the title, tagline, tool order and public address from the README and the assessments from the linked entries, fills `site/template.html`, and writes the static site to `dist/`. Each build empties `dist/` first, so retired files are never deployed. It needs only Python's standard library.

For each tool the page shows the opening paragraph and how to get the tool: everything in the entry's last section up to its first list, then that list's first link, which becomes a button when there is no command to copy. A line such as `Codex:` right before a command becomes its label. The reasons, uses and limits sit in one native `details` element, so they work without the script. Other sections, and the rest of the links, are read in the repository. A tool may have a drawing at `site/pictures/<entry name>.svg`; without one, the space stays empty. Each tool's `id` is its entry's file name, and published plugin manifests link to those ids, so renaming an entry breaks links.

The renderer supports paragraphs, flat lists, fenced commands, and inline links, emphasis and code. It escapes authored text and rejects executable link schemes. It is deliberately not a general Markdown engine.

`site/style.css` defines the colours, with a dark palette that redefines the same names; the build takes the browser theme colour from it. [DESIGN.md](DESIGN.md) explains how they are used. `site/app.js` only adds a Copy button to each command. Barlow and Geist Mono are self-hosted, cut down to Latin characters, with their Open Font License texts, so the page makes no third-party requests.

The header's silhouettes and each tool's icon are drawn from `brand/tools.json`; a tool's catalog entry and brand entry share one name. The browser icons and the link preview image are copied from `brand/assets/bench-and-wrench/`, so `uv run brand/build.py` is the only step after changing them.

## Hosting

Cloudflare Workers Static Assets serves the public deployment identified in the README. A GitHub Actions workflow deploys on every push to `main`, after the same checks that run on pull requests; only the generated `dist/` files are uploaded, with Wrangler, and the only credential is a Worker-scoped Cloudflare API token held as a repository secret that pull request runs never receive. There is no Worker module, server process, secret, or runtime binding. Cloudflare owns hostname and routing configuration; HTML paths use automatic trailing-slash handling, and missing assets return a not-found response. This is a static page with fragment navigation, so an application-router fallback would hide broken links.

`site/robots.txt` owns the public crawl policy and is copied to the deployment root. It allows crawlers and explicitly permits search and use as input to artificial intelligence models, including agent browsing. All meaningful page content is server-rendered HTML, so a crawler does not need to execute JavaScript. Cloudflare's zone-level AI bot policies do not apply to this account's `workers.dev` hostname; no unrelated zone protections are changed.

A pull request preview is a version of the same Worker that receives no production traffic, reached through the alias `pr-<number>`, so it needs no second Worker or wider token. `.github/workflows/preview.yml` runs from `main` alone, after the `site` checks pass: one job builds the pull request merged into its base without the Cloudflare token, and another uploads the result as data. Previews are public, like the repository, and carry a `noindex` header. A preview stays reachable after its pull request closes, until Cloudflare retires its version or alias.

The private ChatGPT Site identity and output directory remain in `.openai/hosting.json`. It is an independent preview snapshot, updated only when explicitly published to that service. Its source repository is a deployment copy, not a second authored collection. The GitHub catalog remains the working source for both hosts.
