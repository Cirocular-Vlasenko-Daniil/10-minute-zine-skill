# Local editor jobs · 0.3.22

Run the bundled beta 12afc55 editor in a private desktop Chromium process. Use Python 3.9 or later on macOS or Linux. Chrome on macOS was tested. Linux needs a working sandboxed Chrome or Chromium executable and remains untested. Windows lacks the POSIX pipe setup used here. No third-party Python packages are required. The browser and Python are separate prerequisites. Simple text jobs can use the [Node CLI](interface.md) instead.

For headings on the same visual line, use [headingGroup](alignment.md#paired-headings).

## One physical sheet

**One sheet means one physical sheet. Use both sides by default** for new classic and square zines. A is the main eight-panel fold. On B, choose a Poster (map, event notice or worksheet) for an at-a-glance companion, or a Zine (eight more panels) for a second sequence. An explicit blank back or single-sided request takes priority.

Use scripts/browser.py. The agent supplies the reverse in the job. The renderer preserves omitted backs for existing jobs. For a new single-sided request omit `back` and print just A. For duplex printing use print.pdf with A then B, one PDF page per side at actual size. The --reverse flag only adds a separate file. Booklets already have their own imposition.

- Keep eight objects in pages for A. For a poster use e.g. `"back":{"type":"poster","orient":"landscape","grid":[3,6],"blocks":[{"type":"heading","x":0,"y":0,"w":3,"h":1,"text":"Route"}]}` and complete the map. Keep key details off the central slit and folds.
- For a second story use `"back":{"type":"zine","pages":[{},{},{},{},{},{},{},{}]}`. Fill all eight in reading order. Refold with B outside to read the other zine.
- Check each folded face in print.pdf. Across the top expect 5, 4, 3, 2 upside down and below 6, 7, 8, 1 upright. For two landscape faces use short-edge duplex. The square poster occupies the wide retained area regardless of orient (297 × 148.5 mm on A4). Align both bottom waste strips before trimming.
- Prefer portrait for classic posters unless the material is wide. A portrait B follows a landscape A with swapped PDF dimensions. Check the printer preview for automatic rotation, matching stock and scale. Proof one copy before a run. Use read.pdf for reading order only.

## First run

```sh
python3 scripts/browser.py examples/studio.json first --read --project --preview
python3 scripts/browser.py first/project.zine second --press --png 1080
python3 scripts/test-browser.py
```

The program checks for chromium or google-chrome on PATH and the standard Chrome application on macOS. Set CHROME to the absolute executable path for a different installation. Work with trusted local projects. Use a fresh directory under an existing parent. Local paths in jobs are relative to the job file and must stay inside its directory tree. Never put secrets in a job or embed active content in a project.

Each invocation creates a new temporary profile, uses a private pipe and serves the pinned files by intercepting browser requests. No web server or debugging port is opened. The editor analytics import is replaced with inert functions. The page has a local content policy and the adapter rejects unexpected web requests. These controls do not audit the entire operating system or other applications. The profile is deleted on normal exit. Keep the project for future edits.

## Files

| Selection | Output |
| --- | --- |
| Default | print.pdf with home imposition, front and active reverse |
| --read | read.pdf with individual pages in order, then any reverse |
| --reverse | reverse.pdf, a separate home print of side B without side A or its credit |
| --project | project.zine with editable blocks and embedded used assets |
| --press | press.pdf with bleed, crop marks by default and outlined type |
| --png 1080 | pages.zip, PNG pages at widths 1080, 1600 or 2160. 540 is a test size |
| --preview | preview.png showing the current editor viewport |
| --touch | Emulate a 390 by 844 touch viewport |
| --proof | Exercise the editor on a test copy and write editor.zine and editor.pdf containing test edits |

The summary on stdout reports page counts, block counts, types, image dimensions and effective DPI in display-list order. Failure exits nonzero. Writes follow successful rendering. A disk failure can leave partial output. The proof requires an ordinary body text block. It edits that block and the credit separately, reopens the project, checks undo, redo and autosave, exports via the editor dialog and checks a blank project. Keep those diagnostic files separate from deliverables.

## Input

Use a list-zine v1 file directly or one job object. Choose one source.

- **pages** holds eight page objects for a sheet. Pass format A4, A3 or Letter and shape classic or square. Each page can be empty. Add back with type poster and its own blocks, grid and orient portrait or landscape, or type zine with eight more pages.
- **booklet** with pages selects finished size A4, A5, A6, A7, HL or QL. Set count from 8 to 64 in multiples of four. Match the pages array. No additional back. Stock values are 80, 100, 120 and 150. Gutter accepts millimetres or null for automatic adjustment.
- **poster** replaces pages with a single poster object. A page-8 requirement applies to classic zines. The adapter uses the last page of side A for a booklet or a standalone poster.
- **project** is a relative .zine path or an embedded envelope. Use actions for changes. The ordinary editor migrates legacy fields on import. Its normalizer may change old projects. Inspect the saved copy.
- **sample** set to true loads the English or Russian bundled example according to lang. **edition** set to guide opens the bundled Russian guide with a separate editor storage key. Both fixtures use a darker ink and move the two back-cover blocks up one vacant row for the credit. Other catalogue entries are outside the package.

A sheet or booklet accepts title, fonts with heading and body IDs from [the manifest](../editor/fonts/fonts.json), colors with ink, accent and meta, paper as a hex color, paperPrint, hf, joinCovers, spreadGrid and spreadBg. In hf use header and footer with on, left, center, right plus skipCovers, mirror and rule. Use guides and marks for cut and crop controls. Set sides to [true,false] for front only. The main files include side A with the credit. Use --reverse for an additional isolated side B sheet.

## Page geometry and assets

Each page has blocks and an optional grid [columns,rows]. Coordinates x and y start at zero. Width w and height h are positive cell counts. Default grids are 3 by 6 for classic, 3 by 3 for square, 4 by 8 for booklets and 3 by 8 for posters. See GRIDS and BLOCKS in [model.js](../editor/js/model.js) for all presets and defaults. Leave the full last row of the last front page empty for one editable credit. No automatic relocation of user content. Inspect contrast visually over a background image.

[Signal garden](../examples/studio.json) contains all nine block types. Heading, text and quote accept text. Text columns use cols, text2 and text3. Quotes use by. Tables use cells, weights, header, rowheader, headerstyle, rules and outline. Field uses pattern square or hex, fieldcols and fieldrows. Divider uses style. Both image and imagecap use asset. Only imagecap renders a caption below the photo. A QR block accepts url, caption, qrx, qry, qrimg, qrmode pixel, center or full, qrsize, qrzoom and qrver. Always scan a printed proof.

**Start with the native grid and editable blocks.** Use heading and text blocks, image for photos, imagecap with caption for useful labels, table for data, and native fields, QR codes and dividers where appropriate. Try a different grid, crop or layout first. Use `bg` on a page or `spreadBg` across a pair only when the editor cannot draw the graphic or when building a complex composition from blocks would overcrowd it. Put only the necessary artwork in the background. Keep meaningful text, labels, captions and tables in editable blocks. Leave quiet areas behind them and check contrast, seams and folds. See [the two studies](layouts.md#native-grid-or-background).

Set images to an alias map such as `{"card":"signal.png"}`. Use the alias in asset or qrimg. Import supports local PNG, JPEG and WebP. The editor limits the long edge to 3000 pixels and stores transparent material as PNG and opaque material as JPEG. Use filter color, gray or dither, grain in mm, invert, blend multiply, rot in quarter turns expressed as degrees, zoom and normalized px and py. Page bg uses the same framing with blur and fade. A shared spread background is indexed by the zero-based left page. The editor controls which settings combine. Advanced block properties use the native schema and do not all have independent validation.

## Editing

```json
{
  "project": "project.zine",
  "actions": [
    {"op":"set","page":2,"index":1,"props":{"text":"A fresh observation."}},
    {"op":"inline","page":3,"index":0,"key":"by","value":"Field notes"},
    {"op":"view","side":1,"page":1,"view":"sheet"}
  ]
}
```

Use this example beside a saved studio project. Pages are one-based. Side 0 is the front and side 1 is the reverse. Block index starts at zero. Supply index for inspector operations. Actions run in order.

| Operation | Arguments and effect |
| --- | --- |
| set, add, remove | Patch props, insert type with props, or remove a block |
| move | Supply to with page, side, x and y |
| inline | Edit a visible copy field using key and value. Table keys look like 0:1 |
| page, document | Assign native props. Nested objects are replaced as units |
| grid, join, split | Remap to grid, share a spread or separate it |
| shape, length | Set shape or booklet count. Save before reducing page count |
| flow | Place markdown beginning at page. Leftover blocks fail the job |
| palette | Randomize the paper and ink colors. Low credit contrast can reject a result |
| replace | Replace image asset and reset crop |
| native | Use name dup, del, fitImg, rotImg, fitQr, fitBg, rotBg, rmImg, rmQr, rmBg, clearPage, gridAll or randPalette |
| control | Invoke an inspector selector and optional value. For example button[data-ex="t"] extends the top edge when available |
| view | Set view pages or sheet, optional zoom, tx and ty. Use --preview to inspect |
| undo, redo | Navigate the current editor session history |

The Skill and its bundled print dialog link the unchanged marked credit. The original site PDF exporter ignores the marker. Keep the Skill PDF when you need the link. See [verified scenarios](verification.md) and [coverage](coverage.csv).

## 0.3.2 safeguards

The import check runs before editor normalization. Extra sheet pages, unsupported block types and missing assets stop the job. Legacy vertical text and row spacers remain supported. Empty image frames may be saved and reloaded. Removing the last use of an asset also omits its bytes from the saved project. A named but missing image is an error. A failed duplicate operation stops the job.

Stock must be a number from 80, 100, 120 or 150. Use a numeric gutter from 0 to 20 mm in steps of 0.5, null for automatic layout, or omit it. When paperPrint is false the PDF omits the paper fill. The credit must meet 4.5 to 1 contrast against both the chosen paper and white. If white ink needs a dark background in the PDF, enable paperPrint. Still proof images and other text visually.

## Grid and image bounds

Applying a grid to all pages leaves a page or joined pair unchanged if the target grid has too few cells or a lower block budget than required. Inspect skippedGrids in the JSON result. Each entry names a zero-based side, one-based page and retained grid. A failed single-page grid request stops the job.

A quote spans at least two columns and one to four rows. A divider uses exactly one row. An image with a caption needs at least two rows. A QR code needs one to three rows. These limits apply to inputs, imports and the final layout after edits.

Use 0, 90, 180 or 270 degrees for image rotation, normalized positions from 0 to 1, and grain from 0.15 to 1.20 mm in 0.05 mm steps. Maximum zoom is 3. The minimum follows the editor slider and depends on the fitted image. Prefer fitImg or fitBg for exact containment. Errors stop export without clipping or rewriting the supplied job.

## Design a spread

Run these commands from the extracted folder with a fresh destination.

```sh
python3 scripts/browser.py --palettes --seed 13
python3 scripts/browser.py examples/tide.json tide --read --project --press --png 540
python3 -B scripts/test-design.py
```

[Tide marks](../examples/tide.json) is a drawing walk. Blue marks suggest water against sand-coloured paper. The listed scheme uses brown for reading text. Expect two imposed pages in print.pdf and press.pdf, eight reading pages followed by a poster in read.pdf, nine images inside pages.zip and one editable project.zine. The included 720 × 360 pattern demonstrates framing and halftones. Replace it with a high-resolution local original before judging photo quality.

### Choose a repeatable palette

The random button synthesizes colours. There is no finite swatch library. The listing samples each native harmony and the Riso option using the same editor module. Choose one top-level field in the job, either `"palette":{"id":5,"seed":13}` or `"palette":{"name":"Тёплое и холодное","seed":13}`. Copy the exact name or numeric ID from the list. Seeds range from 0 to 4294967295 and default to 1. Keep the same release and seed for repeatability. Keep the saved project to preserve colours across upgrades. For an unseeded draw, omit palette and use `"actions":[{"op":"palette"}]`.

The output reports basePalette before any explicit paper or colors overrides. Its ratios compare rounded inks to simulated paper. Aim for at least 4.5 to 1 for body and captions, preferably 7 to 1 for small type, and 3 to 1 for large display type. The base palette gives 8.58 for ink, 4.56 for meta and 3.03 for accent. Tide overrides meta with #49362f across the document to keep the page 6 footer legible over the image. Reserve the accent for graphics. Inspect the darkest part of each image under text and the lightest part under reversed type. Fade the image, reposition text or add a solid panel if needed. The ratios cannot measure a photograph or physical stock. Set paperPrint to true to print the simulated sheet colour.

### Map the sheet

Reject conflicting choices before preparing artwork. For an A5 booklet use `"booklet":"A5"` and omit format or specify A4. For a square Letter fold use `"shape":"square","format":"Letter"` and omit booklet. A Letter booklet uses HL or QL. A count other than eight requires a booklet. Jobs with incompatible settings stop before export.

- Set `"shape":"classic","format":"A4"` for a folded A4 sheet. Change shape to square for a square fold. For saddle stitching use `"booklet":"A5","count":8,"stock":100` with eight pages and omit shape, format and back. A4 finished pages require A3 sheets. A5, A6 and A7 use A4. HL and QL use Letter.
- In the example, pages 2–3 pair an observation with its detail. Pages 4–5 share a drawing field. The key in `"spreadGrid":{"3":true}` is the zero-based left page. Place all six columns on the left and keep the right page empty. To merge existing blocks instead, start with separate grids and use `"actions":[{"op":"join","page":4}]`. Action pages start at one.
- For a continuous cover image under separate live blocks across the fold use `"joinCovers":true` and `"spreadBg":{"7":{"asset":"water","filter":"gray","zoom":1.1,"px":0.4,"py":0.5,"fade":0.84,"blur":1}}`. Page 8 is left of page 1. For a booklet use the final page index. For pages 2–3 use key 1. The background can span the fold without joining text grids.
- Page 6 demonstrates a faded full-page texture behind live text that a separate grid frame cannot overlap. For this effect put `"bg":{"asset":"water","filter":"color","zoom":1.4,"px":0.8,"py":0.5,"fade":0.86,"blur":1}` inside its page object. Replace the image mapping with `"images":{"water":"shore.jpg"}` to use a nearby local photo. Use the native crop through zoom and px/py (0 to 1). Page 3 rotates 90 degrees and uses dither with a 0.5 mm grain. Inspect framing after rotation. Use gray or color for continuous tones.
- Omit back when a blank reverse is explicitly requested. The example uses a portrait poster. Choose landscape for a wide subject. A second zine takes `"back":{"type":"zine","pages":[{},{},{},{},{},{},{},{}]}` with your content in those eight objects.

Inspect A-08 beside A-01 and A-04 beside A-05. Confirm the pattern continues across the seam and the fold misses the lettering. Inspect print.pdf at 100 percent for the rotated row, centre slit, back-cover credit and poster orientation. Check duplex feed on a sample sheet before a print run.

See [font pairs and four tested covers](typography.md).

See [cover grids, inside pages and native text syntax](layouts.md).

[Optional small centred titles for 4, 8, 9 and 16 square photos](layouts.md#small-centred-titles-below-square-photographs).

See [vertical placement, line alignment and four cover proofs](alignment.md).
