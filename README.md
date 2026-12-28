# 10 Minute Zine for Agents

[![Folded paper zines and their print sheet, in red and blue ink](assets/cover.jpg)](https://10minutezine.com/agents/)

**A local Skill for making printable zines from a draft.** It uses the 10 Minute Zine layout engine to turn a manuscript, mini-comic, workshop handout or tabletop adventure into a PDF arranged for printing and folding. Keep an editable `.zine` to change the layout later.

[Visit the project website](https://10minutezine.com/agents/) · [Download v0.3.22](https://github.com/Cirocular-Vlasenko-Daniil/10-minute-zine-skill/releases/download/v0.3.22/10minutezine-agents-v0322.zip) · [Release notes and checksum](https://github.com/Cirocular-Vlasenko-Daniil/10-minute-zine-skill/releases/tag/v0.3.22)

## What you can make

| Format | Best for |
| --- | --- |
| Eight-page mini-zine | Pocket guides, poems, handouts and short adventures |
| Eight-panel square zine | Comics, photo sequences and illustrated stories |
| Stapled booklet | Multi-sheet work with room for longer text and more images |
| Poster or map | An optional reverse side for a folded zine |

For a folded zine on one sheet, the agent plans both sides by default: a primary zine on the front, with a poster or a second zine on the reverse. The editable grid and native blocks are the first choice for layout.

The default result is a print-ready PDF. Ask for a PDF in reading order or an editable `.zine` project as well. The Skill lays out and exports files locally without uploading them to a rendering service.

## Use with an agent

1. [Download the release ZIP](https://github.com/Cirocular-Vlasenko-Daniil/10-minute-zine-skill/releases/download/v0.3.22/10minutezine-agents-v0322.zip) and extract the whole `ten-minute-zine` folder.
2. Install it as a folder-based Skill or ask an agent with local file and command access to follow [SKILL.md](SKILL.md) in that folder.
3. Give your agent a draft, the format you want and the outputs you need.

> Turn this field guide into an eight-page A4 mini-zine. Keep the steps and the observation table. Return a PDF for printing, a PDF for reading and the editable .zine project.

## Try it in a terminal

| Workflow | Requirements | Use it for |
| --- | --- | --- |
| Compact generator | Node.js 22+ | Text, tables and grids in a classic eight-page zine |
| Local editor | Python 3.9+ and desktop Chrome or Chromium on macOS or Linux | Photos, square formats, spread layouts, posters, booklets and project imports |

Run from the extracted folder. Choose a fresh output directory for each run.

```sh
node scripts/create.mjs examples/night.json first --read --project
python3 scripts/browser.py examples/studio.json studio --read --project
```

Open `print.pdf` for the imposed sheet, `read.pdf` for reading order and `project.zine` for further editing. The [print and folding guide](docs/usage.md) walks through the first print.

## Examples and reference

- [Near / Far](examples/unit.json) shows two unified sections with editable headings, photographs and tables.
- [Layout patterns](docs/layouts.md) show covers, spreads and square zines.
- [Local editor guide](docs/browser.md) covers setup, assets and the browser adapter.
- [Command and JSON reference](docs/interface.md) covers the inputs and output flags.
- [Verification notes](docs/verification.md), [coverage matrix](docs/coverage.csv) and [changelog](CHANGELOG.md) record what this release supports.
- [Architecture and release process](docs/architecture.md) documents packaging and engine updates.

## Licensing

Bundled fonts carry their [SIL Open Font License notices](fonts/licenses/). Third-party JavaScript notices are in [vendor/licenses](vendor/licenses/). The project code has no separate open-source license.

[10 Minute Zine website](https://10minutezine.com/agents/)
