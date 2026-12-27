# 10 Minute Zine for Agents

See [Near / Far](examples/unit.json) for two unified sections on pages 4–5. Follow the Unified block instructions in SKILL.md.

The 0.3.20 local preview offers two workflows. The compact generator runs in Node.js 22+. The editor adapter uses the pinned editor, Python 3.9+ and a local Chrome or Chromium executable on macOS or Linux. Both run without installing packages, hosting a web server or sending the manuscript to a remote renderer.

## Start with the editor

Extract the whole ZIP and enter the ten-minute-zine directory. On macOS the default Chrome installation is discovered automatically. Elsewhere set CHROME to the executable path if needed.

```sh
python3 scripts/browser.py examples/studio.json studio --read --project --press --png 1080
python3 scripts/browser.py studio/project.zine reopened --read
```

Signal garden exercises nine block types and a poster on side B. Its graphic is a synthetic test pattern. Check the reported effective DPI before using any photograph in print. The signal pattern intentionally exercises low-resolution handling.

Read the [browser guide](docs/browser.md), [verification log](docs/verification.md) and [98-row coverage matrix](docs/coverage.csv). Existing projects should be trusted local files. Preserve a copy of the original.

## Start with text only


Extract the entire release archive. Keep the `ten-minute-zine` folder intact. Open a terminal there with Node.js 22 or later. No package installation or browser is needed.

```sh
node --version
node scripts/create.mjs examples/night.json first
node scripts/create.mjs examples/walk.json second --read --project
```

Print `first/print.pdf` single-sided at actual size in landscape. The upside-down panels fold upright. Open `second/read.pdf` to inspect reading order. Each run needs a new output folder.

## Use with an agent

Give an agent with local file and command access the extracted folder. If its host supports folder installation, select the folder containing [SKILL.md](SKILL.md). Otherwise ask it to read that file in place. A host that only accepts pasted text cannot execute this package.

> Make a printable field guide to six shapes of clouds. Put a small observation table on page 7. Include a reading PDF and the editable project.

The compact generator supports Latin and Cyrillic text, tables and grids. Images, posters and multi-sheet booklets are out of scope. See [usage](docs/usage.md), [JSON and CLI](docs/interface.md), [architecture and release](docs/architecture.md), [verification](docs/verification.md) and [changes](CHANGELOG.md).

## Licensing

IBM Plex Sans and Unbounded include their SIL Open Font License notices in [fonts/licenses](fonts/licenses/). The bundled fontkit fork, pdf-lib and QR generator include MIT notices in [vendor/licenses](vendor/licenses/). The supplied project has no separate distribution license for the editor-derived code or Skill. Confirm those rights with the owner before public distribution.

See the [spread and palette walkthrough](docs/browser.md#design-a-spread).

See [font pairs and four tested covers](docs/typography.md).

See [cover grids, inside pages and native text syntax](docs/layouts.md).

Compact covers use direct lettering by default. [Compare an optional knockout](docs/interface.md#compare-cover-treatments).

[Compare uppercase and ordinary case at the same point size](docs/typography.md#one-line-cover-titles).

[Optional small centred titles for 4, 8, 9 and 16 square photos](docs/layouts.md#small-centred-titles-below-square-photographs).

See [vertical placement, line alignment and four cover proofs](docs/alignment.md).
