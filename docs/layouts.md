# Covers, sequences and text

Run from the extracted folder with Python 3.9+ and Chrome. Use a fresh output folder for each command.

## Native grid or background

**Start with the native grid and editable blocks.** Use heading and text blocks, image for photos, imagecap with caption for useful labels, table for data, and native fields, QR codes and dividers where appropriate. Try a different grid, crop or layout first. Use `bg` on a page or `spreadBg` across a pair only when the editor cannot draw the graphic or when building a complex composition from blocks would overcrowd it. Put only the necessary artwork in the background. Keep meaningful text, labels, captions and tables in editable blocks. Leave quiet areas behind them and check contrast, seams and folds.

- [Near / Far](../examples/unit.json) uses the grid throughout. On pages 4–5 one-sided edge extensions join the heading, explanation, image and table. Side B pairs two captioned photos with an editable comparison table. Reframe either photo, change its caption and edit a cell individually. No background is needed.
- [Last Lift](../examples/last-lift.json) needs freeform shapes the editor cannot draw. Only the illustration crosses cell boundaries. Inspect the cable across pages 4–5. Change a heading without replacing the artwork. Keep the two text grids independent.
- The panorama studies use one continuous crop behind independent blocks on either side of a fold. For a simple photo beside copy, follow [Field notes](../examples/layout-columns.json) instead. A photograph alone is no reason to use a background.

~~~sh
python3 scripts/browser.py examples/layout-steps.json steps --read --project --png 540
python3 scripts/browser.py examples/layout-comic.json comic --read --project --png 540
python3 scripts/browser.py examples/layout-grid4.json four --read --project --png 540
python3 scripts/browser.py examples/layout-grid8.json eight --read --project --png 540
python3 scripts/browser.py examples/layout-grid9.json nine --read --project --png 540
python3 scripts/browser.py examples/layout-postcard.json card --read --project --png 540
python3 scripts/browser.py examples/layout-duo.json duo --read --project --png 540
python3 scripts/browser.py steps/project.zine reopened --read --project
python3 -B scripts/test-layouts.py
~~~

## Match the cover to the material

The steps example leaves white paper unprinted. The illustrated examples print a tinted ground. Use the requested stock and colours first. On coloured stock check the inks against the actual sheet before disabling paperPrint. Preview the back credit as well as the title.

The comic uses a photo window at the right grid edge. The opening line sets up the scene. The image supplies the detail. Keep a safety margin at trim. This example uses the photo option. If replacing it with a QR, keep a clear quiet zone and scan the exported proof at the intended size.

| Example | Grid | Equal frames | XL title | Blocks used / allowed |
| --- | --- | --- | --- | --- |
| grid4 | 4 × 6 | 2 across × 2 down | top | 5 / 8 |
| grid8 | 4 × 10 | 2 across × 4 down | bottom | 9 / 14 |
| grid9 | 3 × 10 | 3 across × 3 down | top | 10 / 10 |

The older layout-grid4, layout-grid8 and layout-grid9 examples use rectangular frames with XL titles. On classic A4 their frames measure about 30.32 × 29.26, 30.38 × 16.21 and 19.09 × 16.21 mm respectively. For square photographs use squares-4, squares-8 or squares-9 for separate crops, or squares-16 for one 4 × 4 collage. Regenerate the collage to change individual tiles. Those square examples use a small title.

Every frame in the three rectangular studies is an editable image block. The studies use different crops of one bundled market photograph. For distinct photos, add local filenames to images and change each block's asset alias. Reset zoom to 1 and px and py to 0.5 before reframing. The classic limit is the larger of four and one third of the cell count rounded up. Count the title too. For another format, try a supported denser grid first. If only a flattened image can fit, label it a single collage and disclose that its tiles cannot be edited separately.

The postcard pairs a landscape with a printed pink border and greeting. The two-colour collage uses two dithered crops and a reversed label. Ink and meta share navy, accent is red. This is a two-colour design on a cream ground in a composite PDF. It does not generate spot-colour plates.

## Reuse inside pages

Open the comic example in reading order. The other illustrated studies reuse this sequence so the cover treatments can be compared.

| Page | Purpose | How to adapt it |
| --- | --- | --- |
| 2 | Step-by-step instructions | Keep actions in order and separate the final checks. |
| 3 | Comic | Alternate an image and its line of dialogue across two rows. |
| 4–5 | Panorama | One spreadBg entry at index 3 continues under independent text. Keep the fold free. |
| 6 | Photo sequence | Three frames share a width. Put a short label beside each. |
| 7 | Cards | Give each prompt a heading and a distinct panel. |

The steps study is a separate folding guide. Use its white background for practical instructions. On pages 4–5 of layout-comic the market panorama reaches only 77 dpi at print size. Supply a larger original for print.

## Native text syntax

These rules apply to a text block's text field in editor/js/md.js, parseText and parseInline. JSON uses \n for a hard line break and \n\n for a paragraph break. Extra blank lines add space. Formatting resets on every input line. Table cells are plain text.

~~~json
{"type":"text","y":1,"h":5,"text":"1. Fold **twice** across the long edge to make four equal panels.\n2) Open it. Fold in half lengthwise.\n3. Open it again.\n\n□ Check for *eight* panels.\n□ Keep the **outer** panels intact."}
~~~

- Use `**bold**` or `__bold__`, `*italic*` or `_italic_`. The switches are independent. Use `***both***` for both styles. Put no space after the opening marker. Prefer stars inside words. Underscores have letter and number boundary checks. Use a face with the required style. Missing faces can fall back to regular.
- A backslash escapes the next inline character. Write `"\\*literal\\*"` in JSON. Backticks disappear. A Markdown link keeps its label and drops its target. The separate credit link has its own exporter rule.
- One to six leading hashes and whitespace make a bold line. A leading > makes an italic line. These prefixes must start in column one. Inside a text field they do not create new blocks. A line containing only three or more of the same dash, underscore or star with optional whitespace ends the paragraph and is omitted.
- Put one list item per line. Leading whitespace is accepted without nesting. Digits followed by a period or closing parenthesis and whitespace preserve the number and print a period. Number only ordered steps.
- ASCII -, * or + followed by whitespace produce a small square. Explicit markers □ ● ▪ – ★ ✦ • accept an optional following space or tab. The renderer treats • as a small square too. Use ● for a round dot. These markers are vector paths, so PDF text extraction alone cannot confirm their appearance.
- Use □ for a task to tick, ▪ for a compact inventory, ● for equal observations and – for quieter alternatives. Reserve ★ for a priority and ✦ for an occasional editorial aside. Keep one style per logical list.

The test compares text before and after saving and reloading the editable project. It decodes both PDF streams to check the faces used for the words twice and eight, the normalized second number and painted paths. Inspect the page images for the shape and position of the boxes.

## Small centred titles below square photographs

The squareCover preset puts the title immediately below the photographs by default. It centres each line horizontally and aligns plain text to the top of its own block. If you add a knockout, use middle vertically. The last row of visible images meets the bottom of its frame, leaving one grid gutter before the caption. Set `"squareTitlePosition":"above"` at job level to request the earlier arrangement. Omit the option or set it to `"below"` for the caption layout. Existing editable projects keep their saved placement.

Use this optional cover when the pictures carry the story and the title should read like a caption. The normal left-aligned title and the XL studies above remain available. These four classic A4 examples use a separate centred Oswald Bold heading, size S, without a knockout. They share the market photograph and use different crops. The eight-frame variant is four across by two down.

~~~sh
python3 scripts/browser.py examples/squares-4.json four-small --read --project --png 540
python3 scripts/browser.py examples/squares-8.json eight-small --read --project --png 540
python3 scripts/browser.py examples/squares-9.json nine-small --read --project --png 540
python3 scripts/browser.py examples/squares-16.json sixteen-small --read --project --png 540
python3 -B scripts/test-squares.py
~~~

| Photos | Arrangement | Editor grid | Title | Visible tile side | Editable image blocks |
| --- | --- | --- | --- | --- | --- |
| 4 | 2 × 2 | 4 × 6 | 10.24 pt | 29.26 mm | 4 |
| 8 | 4 × 2 | 4 × 10 | 9.9 pt | 13.44 mm | 8 |
| 9 | 3 × 3 | 3 × 10 | 9.9 pt | 16.21 mm | 9 |
| 16 | 4 × 4 | 3 × 6 | 11 pt | 15.06 mm | 1 collage |

Each visible photo is square inside a rectangular editor frame. The table uses the fitted image size. Raster rounding can shift an edge slightly. The four-photo example yields about 156 effective DPI. For detailed print work use larger originals.

### Create a variant

Use a new classic eight-page job with an empty first page object `{}`. Set title to a short line. Add squareCover at the top level as an array of 4, 8, 9 or 16 crop objects in reading order. Omit squareCover for the usual manual page layout. This four-item fragment assumes that images maps each alias to a local file.

~~~json
"squareCover": [
  {"asset":"north","zoom":1.3,"px":0.2,"py":0.5},
  {"asset":"east"},
  {"asset":"south"},
  {"asset":"west"}
]
~~~

Each crop starts at the largest square that fits its source. Zoom ranges from 1 to 3. Set px and py from 0 to 1 along the available travel. Both default to 0.5. The smallest crop sets the common pixel edge, capped at 1500 px for individual frames or 720 px per collage tile. The report gives the actual tilePx, spanPx and fitted tileMM at creation. Check again after changing geometry.

For 4, 8 and 9, the project keeps each square crop as a separate image. Move, edit or replace the blocks individually. Keep the JSON and original photographs to recover material outside a crop.

### Sixteen photographs

The densest classic page allows 14 blocks. Sixteen images and a heading would need 17. The example therefore uses a single transparent PNG and a separately editable heading. The image spans three columns and five rows in a 64.25 × 78.52 mm frame. Its visible square is 64.25 × 64.25 mm. Four 180 px crops and three 16 px gaps per axis give 768 × 768 px. A gap prints at about 1.34 mm. The editor can move or replace the whole collage. To change one tile, edit its squareCover entry and regenerate from the original files.

## Columns, quotes and side labels

The editable Field notes study uses classic A4, a 3 × 6 grid and two local sample assets. Each image, quote and label remains a separate block.

~~~sh
python3 -B scripts/browser.py examples/layout-columns.json field --project --read
python3 -B scripts/browser.py field/project.zine again --project --read
python3 -B scripts/test-columns.py
~~~

### A narrow photograph

On page 2 a market photograph occupies the left column. Text and a takeaway share the other two. Page 3 mirrors the arrangement with a landscape illustration. Use a tall slice when a strong vertical subject or edge survives the crop. Replace the sample aliases in images with local file names and reframe each occurrence.

An image can be as small as 1 × 1. Here both strips are 1 × 6. Start at zoom 1 for a covering crop. Increase zoom to enlarge the subject. Move px and py from 0 to 1 to favour the left or right and the top or bottom. A centred crop uses 0.5 on both axes. Pan only moves an axis with excess image area. Check the full strip at print size. If the subject is cut, move the crop or widen the column. Keep the neighbouring lines readable and clear of the fold.

### Optional photo captions

On page 2 of `examples/layout-columns.json`, the caption identifies a detail of the market frame on page 4. The photo and caption share one editable block. The neighbouring text and quote stay independent in columns two and three.

~~~json
{"type":"imagecap","asset":"street","x":0,"y":0,"w":1,"h":6,
 "filter":"color","zoom":1.08,"px":0.94,"py":0.4,
 "caption":"Market / 01A","align":"left"}
~~~

Use a short caption to identify a detail, location or verified photographer. The editor reserves one to three lines below the image, so check the crop again. Use at least one column and two rows. If the photo needs no explanation or credit, choose `image` and omit `caption` as on page 3. An empty `imagecap` still reserves space.

### A thought with a rule

Use quote for one takeaway, warning or pull line before repeating knockout panels. Keep knock absent for a plain rule. A quote needs at least two columns and one to four rows. Leave by empty for an editorial accent. Name the source of a genuine quotation. Allow an extra line for it. The rule moves to the right with right alignment.

| Page | Block | Size on classic A4 | align / valign | Colour and source text |
| --- | --- | --- | --- | --- |
| 2 | 2 × 3 | body 12 pt | left / middle | accent · `Leave **room** for motion.` |
| 3 | 2 × 2 | small 10 pt | right / top | ink · `Keep the *ridge* in view.` |
| 6 | 3 × 3 | large 16 pt | left / bottom | ink · `The rest is silence.` with `"by":"William Shakespeare, Hamlet"` |
| 7 | 3 × 1 | small 10 pt | left / middle | accent · `**Check** the edges.` |
| 8 | 3 × 4 | large 16 pt | center / middle | accent · `Take *one* frame home.` |

Use a heading family with the needed weights and italics, such as IBM Plex Serif here. The author line uses the body family and meta colour. Check the rule, attribution and ink contrast against the paper.

### A side label

Page 4 uses `"orientation":"vertical"` on text for a bottom-to-top caption (−90°). Page 5 uses `"orientation":"clockwise"` on a heading for a top-to-bottom section number (+90°). Each uses a 1 × 6 block, align center and valign middle. Check that the first and last letters clear both margins and that the label reads in the intended direction when folded. Use horizontal for paragraphs. Quote blocks have no rotation control.

## Side headings

Use a short section name along the outer margin in place of a horizontal title. Give it a full-height heading block. Keep a clear path from that heading into the adjacent body copy. On a left page the outer column is on the left. On a right page it is on the right.

~~~sh
python3 -B scripts/browser.py examples/side-headings.json listen --read --project --png 540
python3 -B scripts/browser.py listen/project.zine listen-again --read --project
~~~

The editor aligns the line before rotating it. Use align to place its start or end along the long edge. Use valign to shift the line across the narrow column. With vertical (−90°), top moves the line left and bottom moves it right. Clockwise (+90°) reverses those offsets. Middle centres the line across its column in either direction.

| Page | Heading | orientation | align | valign | Visible anchor |
| --- | --- | --- | --- | --- | --- |
| 2 | NEAR | vertical | right | top | End at the top |
| 3 | FAR | clockwise | left | top | Start at the top |
| 4 | RHYTHM | vertical | left | middle | Start at the bottom |
| 5 | QUIET | clockwise | right | middle | End at the bottom |

The outer columns use x 0 and 3 on a 4 × 6 grid, with y 0, w 1 and h 6. The pair on pages 2–3 follows the upper working edge and the pair on 4–5 follows the lower one. Check actual ink at both ends. Side bearings and the shape of the first and last letters can leave a small gap. Avoid forcing a long heading into a second line.

## Reading a spread sideways

~~~sh
python3 -B scripts/browser.py examples/turn-spread.json pulse --read --project
python3 -B scripts/browser.py pulse/project.zine pulse-again --read --project
python3 -B scripts/test-turn.py
~~~

In Pulse, page 3 asks the reader to turn the open zine clockwise by 90°. The left page (4) becomes the upper panel. The right page (5) becomes the lower panel. Return to upright before turning the page. Each panel now reads across 105 mm and down 74.25 mm. The open pair is taller than it is wide. Both the classic fold and the A4 sheet remain unchanged.

Use `"spreadGrid":{"3":true}` for pages 4–5. Both pages have a 4 × 6 grid. Store all eight columns on page 4 and leave the block list on page 5 empty. Give every text and heading block `"orientation":"vertical"` for −90°. Give the image `"rot":270` for the same direction. The grid stays in upright coordinates.

| Columns (zero based) | After the reader turns the zine |
| --- | --- |
| 0 | First heading |
| 1–3 | Four rows of dots, starting with a small blue dot at upper left |
| 4 | Second heading below the fold |
| 5–6 | Instructions |
| 7 | Return to upright |

Keep the fold between columns 3 and 4 free of lettering and important details. In read.pdf view pages 4 and 5 side by side before turning the view. On print.pdf the upper row is 5, 4, 3, 2 upside down. The lower row is 6, 7, 8, 1 upright. Check the print sheet without adding another rotation.

For a whole sideways issue, establish the direction on the front cover and repeat the grid through each spread. Plan the covers, folios and labels separately. For the opposite turn, pair clockwise text with rot 90 and plan the right page first. Use separate text blocks for rotated captions. Native imagecap captions, quote blocks and the automatic credit keep their own orientation. Proof the back cover separately. The example tests one turned spread.

## Dividers

Keep a plain title unless the reader needs a pause or the design calls for a repeated mark. In compact JSON use `{"heading":"Night notes","divider":"squares"}` as the first page to restore the former row. Omit divider for the default. Use the browser job below for interior boundaries and motifs.

~~~sh
python3 -B scripts/browser.py examples/dividers.json intervals --read --project
python3 -B scripts/test-fixes.py
~~~

On page 2 a line marks the shift from before the bell to after it. On the cover, five separate 1 × 1 blocks form a cross at (1,2), (0,3), (1,3), (2,3) and (1,4). Each uses `{"type":"divider","x":1,"y":2,"w":1,"h":1,"style":"three"}` with its own coordinates. Each draws three squares. The title fills the sixth and final block slot on a 3 × 6 grid. The native default for an explicitly added divider without style remains squares.

## Last Lift

A one-page adventure describes a short playable scenario. This one fits eight square panels on the front of A4. The reverse holds a four-stop route and writable grids. If a brief explicitly requires a single undivided playing surface as well, put it on the reverse when compatible or resolve the conflict with the user first.

Run the preflight in SKILL.md before laying out a new job. To reproduce the study, keep the JSON and both lift PNG files together.

~~~sh
python3 -B scripts/browser.py examples/last-lift.json lift --project --read --png 540
python3 -B scripts/browser.py lift/project.zine lift-again --project --read
python3 -B scripts/test-lift.py
~~~

The front cover uses bg. Pages 4–5 share one 1920 × 960 illustration with a diagonal cable, displaced bands and a cabin silhouette. The key in `"spreadBg":{"3":{"asset":"passage","filter":"color"}}` is the zero-based left page. The picture runs under two independent 4 × 4 grids. Keep the upper half quiet for editable text. Both images are original, text-free artwork for this example. Edit or replace an illustration as one asset. The shapes within it are raster pixels. Titles, prose, stop labels and writing grids are native blocks.

View page 4 on the left and 5 on the right at the same scale. Follow the cable across the fold. Check the cabin stays clear of the slit and that the text finishes above the artwork. On the print sheet the pair is upside down in the top row in order 5, 4, 3, 2. The lower row reads 6, 7, 8, 1. The reader PDF ends with the reverse. Allow for the 61.5 mm strip removed from the A4 sheet. The retained rectangle measures 297 × 148.5 mm and each panel is 74.25 mm square. Check duplex registration on paper.

To verify editability, the test reopens the project, changes THE CROSSING to THE PASS and the first writing grid from twelve columns to eight, saves a copy in memory and reopens it. The original example stays intact.

## Dense copy and tables

Give readers the detail they need to make a decision. In [The lost hour](../examples/night-visitors.json), page 6 keeps the trigger for a die roll, six encounters and a rule for repeat visits together. Cutting the last paragraph would remove the rule for settling a debt.

~~~sh
python3 -B scripts/browser.py examples/night-visitors.json visitors --read --project
python3 -B scripts/browser.py visitors/project.zine reopened --read --project
python3 -B scripts/test-dense.py
~~~

On classic A4 the standard 3 × 6 grid gives a 74.25 × 105 mm panel. One row holds the heading and one holds the instructions. The table uses three grid rows. The last row holds the note. Both prose blocks and the table use `"size":"small"`, which prints at 6.5 pt here with 8.5 pt leading. Grid density and paper can change these values. Use the smallest native sizes where useful. Check the actual PDF rather than inferring legibility from a screen thumbnail.

Use a native table for comparisons, parameter values, timetables and random encounters. In the editor workflow supply `"type":"table"`, a rectangular array of plain strings in `cells` and one weight per column. Here `"weights":[1,2,5]` leaves most room for consequences. Set `"header":1` for a heading row. Each row grows to fit its longest wrapped cell. Check every cell, especially the final row, and leave clear space between letters and rules. If necessary, widen a column, give the table another grid row or continue it on the next page with repeated headings. Keep values and units together.

Inspect read.pdf and print.pdf at 100% with scaling disabled. On the sheet, page 6 is the lower left panel. Check the smallest letters against the paper or image directly behind them. Aim for at least 4.5 to 1 for normal text and preferably 7 to 1 for small print. Proof the intended paper before a production run.

## Unified block (Цельный блок)

1. During outlining, look for a heading, explanation, picture and data that answer one question. Plan them as one composition with shared left and right grid edges. Leave a visible pause before a separate subject.
2. Keep four native blocks. In *Near / Far* (pages 4–5), use grid [3,8], x=0 and w=3 throughout. Use “Края до соседних рядов” manually. Assign each internal gutter to exactly one edge. Never extend the upper block down and the lower block up at the same joint.
3. Place the blocks as follows. Two knockouts form a continuous introduction to the photograph. Choose styling to fit the content in other compositions.

| Block | y | h | Settings |
|---|---:|---:|---|
| heading | 0 | 1 | `"knock":"fill","valign":"middle","ex":{"b":true}` |
| text | 1 | 2 | `"knock":"fill","valign":"middle"` |
| image | 3 | 3 | `"filter":"dither","grain":0.35,"ex":{"t":true,"b":true}` |
| table | 6 | 2 | `"header":1,"headerstyle":"reverse","size":"small"` |

4. Set `"color":"ink"` on all four blocks of the first section and `"color":"accent"` on all four of the second. Match fills, dither and reversed header. Check paper against each ink at print size, aiming for at least 4.5:1 for body and table text.
5. Recheck each joint after moving or resizing a block. Reopen the project and inspect all three joins per panel in both PDFs, including rotated panels. Check editable text, image crop and cells, matching widths, gaps and overlaps. Each element moves independently.

```sh
python3 scripts/browser.py examples/unit.json near-far --read --project
python3 scripts/browser.py near-far/project.zine near-far-again --read --project
```

