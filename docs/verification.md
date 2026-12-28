# Verification · 0.3.22

Run `python3 -B scripts/test-unit.py` and `python3 -B scripts/test-lift.py` for the [two studies](layouts.md#native-grid-or-background). The first also checks native captions and cells on B. Confirm the heading and field edits on Last Lift preserve both background references.

## Verification · 0.3.21

Run `python3 -B scripts/test-duplex.py proofs` with Chrome and PyMuPDF in a fresh output directory. Check classic and square A4 with a landscape poster, second zine and explicit one-sided output, plus classic portrait B. Compare printed label positions and directions to reading pages. Physical feed and registration require a printer.

## Verification · 0.3.20

Run `python3 -B scripts/test-unit.py` with Chrome and PyMuPDF (tested with 1.26.5). The duplex test also uses PyMuPDF. Check the six joints on pages 4–5 in each export, reversed headers, contrast and independent edits after reopening. Physical printing remains untested.

## Verification · 0.3.19

Run `python3 -B scripts/test-dense.py` for [Night visitors](layouts.md#dense-copy-and-tables). On page 6 the test decodes both PDFs at print scale, checks 21 cells and the surrounding copy against the saved text, measures glyph bounds and contrast on white, edits a cell and a note, then checks reopening and overflow rejection. Physical printing remains untested.

## Verification · 0.3.18

Run `python3 -B scripts/test-lift.py` for [Last Lift](layouts.md#last-lift). The test decodes the actual text and sizes in both PDF streams, measures glyph clearance and checks imposed panels and image offsets. Expect 28.8 pt on the cover, 13.5 pt on pages 2–8 and 22.33 pt on the route. Check the cable visually across pages 4–5. Test edits affect temporary copies only. Physical registration is untested.

## Verification · 0.3.17

Run `node scripts/test.mjs` for compact dividers. Run `python3 -B scripts/test-fixes.py` for booklet and fold conflicts, one-cell motifs, block limits and PDF fills. Run `python3 -B scripts/test-design.py` for the actual footer mask over the Tide image at 740 and 1480 px. Compare pages 8 and 1 of cover-wrap with the bottom right of print.pdf. Check the first visible letters in layout-steps and layout-columns. Physical trim tolerances still depend on the printer.

## Verification · 0.3.16

Run `python3 -B scripts/test-turn.py` in Chrome. The two [rotation studies](layouts.md#side-headings) round-trip the saved blocks and check the reopened PDFs against the classic A4 imposition. The test measures visible heading margins in page PNGs, compares text and transformations across PDF panels, and samples the printed graphic. The four measured edge gaps at 540 px were 5.22, 5.36, 5.50 and 5.09 mm. Allow for raster rounding. No physical fold test.

## Verification · 0.3.15

Run `python3 -B scripts/test-columns.py`. Check that the caption on page 2 survives saving and reopening, appears once in each PDF and stays below the photo. The test also rejects excessive caption length.

## Verification · 0.3.14

Run `python3 -B scripts/test-columns.py` with Chrome. It opens the exported project in a fresh profile, checks the saved blocks and image settings, and reads image draws, rotation matrices, text and font names from both PDFs. Negative cases cover a long attribution, unsupported orientation, narrow quote and invalid crop position. Inspect [the example](layouts.md#columns-quotes-and-side-labels) at actual size for subject placement and reading direction. Physical print quality remains untested.

## Verification · 0.3.13

Run `python3 -B scripts/test-heading-pairs.py` in Chrome. The paired fixture passed reopening, text and baseline checks in reading and imposed PDFs, plus rejection of missing, displaced and overflowing lines. The public editor and physical printing are outside this test.

## Verification · 0.3.12

Run `python3 -B scripts/test-knockout.py` to check panel alignment, explicit choices and saved projects.

## Verification · 0.3.11

Run `python3 -B scripts/test-squares.py` to check caption placement, the visible gap under each grid and the explicit above option.

## Verification · 0.3.10

The middle cover now checks horizontal and vertical centring in the inspector and exported page. The line advance must centre within 0.01 mm in the PDF. The visible ink midpoint must be within 1 mm horizontally and 0.5 mm vertically in the page image. Kerning and side bearings can shift the ink within a centred line.

## Verification · 0.3.9

Run `python3 -B scripts/test-alignment.py` to check the [four placement examples](alignment.md). It reopens saved projects, checks the inspector options and compares the title position and size in both PDF exports. Review visible ink and the photographic spread separately.

# Verification · 0.3.8

Run `python3 -B scripts/test-squares.py` for the [square photo studies](layouts.md#small-centred-titles-over-square-photographs). It reads the image masks in the reading PDF, checks fitted tile dimensions to 0.18 mm, verifies the heading and separate asset counts, and rejects invalid arrays and missing sources.

# Verification · 0.3.7

Run `node scripts/test.mjs`. The [two one-line covers](typography.md#one-line-cover-titles) check the saved case, font metrics, line count and bounds. Both PDF variants must contain the full title once in the bold face at 32 pt after the page transform. The previous knockout tests still run.

# Verification · 0.3.6

Run `node scripts/test.mjs`. The cover tests check the normalized project, title panel geometry, title colours in both PDFs, and rejection of low contrast and misplaced or malformed options. Compare the [paired examples](interface.md#compare-cover-treatments) visually.

# Verification · 0.3.5

Run `python3 -B scripts/test-layouts.py` and the earlier suites below. See [layout checks](layouts.md) for the editable frame counts, PDF and markup checks and printing limits.

# Verification · 0.3.4

Run `python3 -B scripts/test-covers.py` and the earlier suites below. All four pairs passed EN and RU editor renders. See [scope and reproduction](typography.md).

# Verification · 0.3.3

Run the suites below and `python3 -B scripts/test-design.py`. Check the palette list, name and ID selection, rejected inputs, editable backgrounds, shared field and portrait reverse. Follow the [visual proof steps](browser.md#design-a-spread) separately.

# Verification · 0.3.2

Run the compact suite and both browser suites from a fresh extraction.

```sh
node scripts/test.mjs
python3 -B scripts/test-browser.py
python3 -B scripts/test-links.py
```

The QA3 regressions cover GRID.05, BLOCK.03, BLOCK.06, BLOCK.08, BLOCK.09 and PHOTO.03, PHOTO.04, PHOTO.05, PHOTO.08. Check skipped page numbers and retained geometry, refusal of invalid direct inputs, imported data and edits, and successful export of valid values. The proof checks normal save and reopen, the marked credit, an edited credit and an unmarked document. The comparison uses the pinned original PDF module in the same offline environment. No live site or external URL is needed.

The 98-row coverage file is the historical developer matrix. For independent results use the separate QA3 evidence and rerun logs. Physical printing, folding, binding and PWA installation are outside these tests.

## Verification · 0.3.1

Run the existing suites below. Browser matrix cases now cover unknown blocks and extra pages before normalization, legacy migration, valid and invalid stock and gutter, duplicate refusal, empty frames, missing assets, removal and reopen, and white ink on filled and unfilled paper. See the separate QA1 rerun report for release results. Historical coverage below remains tied to 0.3.0.

# Verification · 0.3.0 local preview

2026-12-24 · Editor beta 12afc55 · module revision 407f23c4 · macOS 15.2 arm64 · Python 3.9.6 · headless Chrome 159.0.8154.113. Compact tests ran on Linux with Node 22.14.0 and 24.22.2.

## Scope

[Coverage by stable ID](coverage.csv) maps all 98 S-011.F rows from the reference matrix with SHA256 9379c0127d3dc83b5477efbb113738f6bdfff219079333e3cc58e2943b6aa73e. The adapter scenario column describes the specific run. EXERCISED covers 80 representative cases. PARTIAL covers 14 narrower checks. Three physical tests are BLOCKED and PWA installation is OUTSIDE the isolated adapter. HANDLER marks a specific editor handler or storage path driven in Chromium. UNVERIFIED leaves the separate user-interface acceptance open. A scenario may run through the document model without a mouse or keyboard. The last column retains the reference test for a reviewer to reproduce. These are development results, not an independent sign-off of all 98 acceptance examples.

Twenty source files matched the reference hash list. The unrelated public sharing module is excluded. The adapter supplies local vendor resources, 28 font families and both editor samples. No production files were changed.

## Reproduce

```sh
node scripts/test.mjs
node -r ./scripts/offline-check.cjs scripts/test.mjs
python3 scripts/test-browser.py
python3 scripts/browser.py examples/studio.json demo --read --project --press --png 540 --proof
```

- The compact suite covers A4, A3, Letter, option selection, overwrite protection, 19 rejection cases, glyphs, layout, PDF text decoding, credit placement and model round trips.
- Browser matrix cases cover six booklet sizes, 8 to 12 and 64 pages, a standalone poster, reverse poster, second zine, square panels, guide edition, both samples, grids, style presets, Markdown flow, inspector edits, history, bounds, duplicate credit, excess blocks, malformed page options, overflow and vertical-text migration.
- Media cases import a synthetic 4000 by 2000 RGBA fixture as a 3000 by 1500 PNG and the opaque test pattern as a JPEG. They exercise fit, replace, rotation, inversion, grayscale, dither, Multiply, zoom, pan, image and spread backgrounds, blur, fade, on-page author edits, edge extension, embedded QR modes and a 390 by 844 emulated touch viewport. This is not a physical phone test.
- Signal garden uses all nine block types. Home and press each produced two PDF pages. Reader and PNG exports produced nine pages including side B. A separate side B export measured 842 by 595 points rounded. Effective image resolutions in the main demo were 158, 114, 124 and 65 DPI. The graphic is a processing fixture, not a photographic quality proof.
- The editor proof used the actual file input, inspector, history buttons, save handler and PDF dialog in a private headless profile. A second tab recovered the autosaved title, block identifiers and used asset keys. Separate changes to body and credit persisted through save and reopen. A blank project had no automatic credit. Reopening the 0.2.0 walk demo also passed. Ordinary editor PDF export retained the text but had zero link annotations.
- The standalone demo was generated during development from the same studio fixture. The final suite regenerates it in temporary storage. IDs and timestamps vary. macOS PDFKit rendered the supplied PDFs. Its hit test found the exact URI on print page 1, reader page 8 and press page 1. The decoded text and coordinates in print and reader agree with the link area. The press export outlines the letters. A visual check of rasterized reader page 8 found one clear line without overlap. Core Image decoded the expected URL from the sample PNG and from the rendered print, reading, press and ordinary editor PDFs. No external link was opened.

## Failures and fixes

The bundled examples occupied the last back-cover row. Moving both fixture blocks up one row and setting dark ink made the credit fit. User projects with that conflict still fail. The first media test attempted to extend a bottom edge already at the grid boundary. The inspector rejected it. The revised test extends the available top edge and checks the saved flag.

## Open checks

Physical printing, folding, binding, printed QR scanning and external link navigation remain untested. The private editor uses a temporary profile, with no PWA installation, remote catalogue access or long-term browser draft storage. Test host skill discovery separately. Linux browser execution, Windows support, an independent review of all S-011 examples and distribution clearance are outstanding. The network controls cover the editor session. They do not constitute a system-wide packet trace.

---

## Historical verification · 0.2.0 local preview

2026-12-24 · Linux · Node.js 22.14.0 and 24.22.2 · engine derived from beta 12afc55.

## Results

| Check | Status | Evidence |
| --- | --- | --- |
| Baseline | Passed | All 32 files matched the 0.1.0 ZIP with SHA256 db25aed2f821f3aae47d363ee181adfa289a0bfc0ed9d7a9e0e8b8d128eb7eef |
| Fresh extraction | Passed | Both Node versions ran the suite with a clean environment and no package install. Both README examples ran on Node 24 |
| Local operation | Passed for monitored APIs | Zero attempts through the preload guards for fetch, HTTP, HTTPS, socket connect, datagram creation and DNS. System tracing was unavailable |
| Layout and PDF | Passed | A4, A3 and Letter, Cyrillic and Latin, table and both grid patterns. One imposed sheet and eight reader pages |
| Credit | Passed structurally | One text block on page 8. Decoded subset glyphs in both PDFs, checked upright baseline, nonwhite text, horizontal centering and link bounds. Exactly one URI action per file, in the third lower panel for print |
| Input and output | Passed | 19 rejection cases including page counts, body, back cover and table overflow, missing glyph, duplicate credit and low contrast. Checked existing destination protection, all output selections, malformed JSON and unknown CLI flag |
| Compatibility | Passed at model level | Normalized walk projects from both versions matched apart from IDs. Edited credit survived serialization and normalization. Restoring it and exporting again with the Skill kept one link |
| Ordinary editor GUI | Unverified | No installed browser and the public editor host did not resolve in the isolated environment. Import, editing, save, reopen and editor PDF export remain open |
| Visual proof and physical fold | Unverified | No independent PDF raster or viewer inspection, link click or paper proof. Geometry checks alone cannot establish the final appearance |
| Independent agent | Unverified | Only direct Node commands were exercised. Host discovery and agent-led completion still need a separate trial |

## Reproduce

Run in a writable extracted folder. Tests create and remove a unique scratch directory inside it.

```sh
node scripts/test.mjs
node -r ./scripts/offline-check.cjs scripts/test.mjs
node scripts/create.mjs examples/walk.json proof --read --project
```

The PDF checks use the bundled PDF library, zlib and a decoder limited to the current exporter. The network preload is a diagnostic, not a sandbox.

## Outstanding acceptance checks

1. Open both PDFs offline in an independent viewer. Zoom in on the final page and the lower third panel from the left. Check that all letters are visible once without collisions. Inspect the link target without navigating. Print and fold one sheet.
2. In an isolated local copy of the ordinary editor with network and telemetry disabled, import proof/project.zine. Confirm eight pages, table, grid and one selectable credit. Edit the credit, save a copy, reopen and verify the edit. Restore the wording, edit body text, save and reopen again. Export and inspect the result for overflow, duplicates, link presence and text visibility. Record editor revision and viewer. Link persistence on editor export is unconfirmed.
3. Give a separate agent the intact package and the START.txt prompt. Check whether it finds the Skill, runs locally and returns the requested files. Repeat with a print-only request and with excessive supplied text. Record any unrequested edits or files.
