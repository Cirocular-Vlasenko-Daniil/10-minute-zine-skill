# Text placement and cover proofs

## Two independent controls

Use the local editor workflow for per-block control. The compact Node input uses preset positions. In a browser job set the properties on the individual heading, text or quote block. The block's x, y, w and h select a grid rectangle. Alignment then works inside that rectangle.

| Intent | JSON | What moves |
| --- | --- | --- |
| Start reading at the top | `"valign":"top"` | The text starts at the upper working edge of the block. This is the default. |
| Hold the visual centre | `"valign":"middle"` | The text group occupies the middle of the available height. |
| Rest on the lower margin | `"valign":"bottom"` | The last line sits near the bottom of the block. |
| Align each line | `"align":"left"`, `"center"` or `"right"` | The lines move horizontally. Left is the default. |

In the Russian inspector, Текст прижат offers Верх, Центр and Низ. The vertical value for Центр is **middle**. Use **center** for horizontal centring. Text blocks also offer justify and force horizontally. The heading and quote controls offer only left, center and right. Rotation changes which physical edge is labelled. A fitted knockout moves its panel with the text. An image caption follows its image. Use a separate text block for a caption that must sit on the lower working margin.

Use top for body copy and any block continuing a reading sequence from above. Use bottom for a short caption, imprint or final sentence only when the block actually reaches the intended lower margin. Use middle for a phrase that holds the composition together. The centre of a small block can be far from the centre of a page. Keep the back-cover credit row clear.

In the examples, page 2 starts the prose at the top of its block. Page 7 places the closing sentence at the bottom of the last two grid rows. On page 8 the imprint sits above the reserved credit row.

~~~json
{"type":"text","x":0,"y":4,"w":3,"h":2,"text":"The street goes quiet.","align":"left","valign":"bottom"}
~~~

## Knockout placement

When creating a heading, text block or quote with `"knock":"fill"` or `"knock":"fit"`, the Skill defaults to `"valign":"middle"` wherever the block sits. With fill, the lettering is centred vertically in the panel. With fit, the panel follows the text and sits in the middle of the block. Choose horizontal alignment independently. This also applies when adding a block or enabling a knockout with set. An explicit valign wins. Opening a saved project preserves its existing choices.

~~~json
{"type":"heading","text":"DAWN","y":4,"h":2,"size":"XL","align":"left","knock":"fill"}
~~~

This title stays in the bottom two rows. Its lettering sits halfway up the panel. Leave knock out for direct lettering.

## Covers

From the extracted Skill folder, use Chrome and Python 3.9 or later. Choose a fresh destination for every run.

~~~sh
python3 scripts/browser.py examples/align-top.json upper --preview --read --project --png 540
python3 scripts/browser.py examples/align-bottom.json lower --preview --read --project --png 540
python3 scripts/browser.py examples/align-middle.json centre --preview --read --project --png 540
python3 scripts/browser.py examples/align-photo.json photo --preview --read --project --png 540
python3 -B scripts/test-alignment.py
~~~

The first three jobs keep DAWN in one full-height block on a classic A4 fold. All three use the same typeface at 32 pt. The upper and lower titles share a left edge. When the focal point is at the centre of the cover, prefer horizontal centring as well as vertical centring. Start with a block spanning the working area and check the visible margins on all four sides. Keep a deliberate offset when the image or the brief calls for one.

~~~json
{"type":"heading","text":"DAWN","size":"XL","x":0,"y":0,"w":3,"h":6,"align":"center","valign":"middle"}
~~~
On the 74.25 × 105 mm page the working margins are 5 mm. The measurements below are baselines from the top of the trimmed page.

| Study | Placement | Baseline | Reason |
| --- | --- | --- | --- |
| [Upper edge](../examples/align-top.json) | left, top | 13.47 mm | Open with the title. Leave the lower field quiet. |
| [Lower edge](../examples/align-bottom.json) | left, bottom | 100.00 mm | Anchor the title to the bottom of the working area. |
| [Compositional centre](../examples/align-middle.json) | center, middle | 56.73 mm | Balance the visible lettering around the centre of the cover. |
| [Photograph](../examples/align-photo.json) | right, top | 14.14 mm | Place TAPES in the quieter upper right area of the front cover. |

### Proof the visible lettering

Open preview.png to see the editor. Compare 01.png from pages.zip with page 1 in read.pdf. Inspect the visible cap tops, accents, descenders, side bearings and rounded letters. A baseline is not the bottom of every glyph. Mixed case can rise above the x-height used for top alignment. Check again after changing weight, case or face. Move the block inward or reduce the size if visible ink crosses a safe margin. Keep the fold and trim clear. Use direct lettering by default. A deliberate knockout adds padding and needs a fresh proof.

### Photograph across the fold

This study needs one crop across the fold beneath separate headings. For a framed photo use image or imagecap. The photograph uses joinCovers and a single spreadBg entry with key 7. The back is on the left and the front on the right. In the bottom row of print.pdf inspect the last two panels together. Check image continuity, the position of the subject at the fold and clearance for both the title and credit. Then inspect page 1 alone as a reader would see the folded cover. The title must still balance on that single page.

Choose a quiet patch in the actual crop. Check dark type against the darkest area under the lettering, or light type against the lightest. Reframe, fade or move the image before adding a panel. The sample is a placement proof at about 62 effective DPI. Replace it with a larger local photograph before production and proof it at actual size.

## Paired headings

When two headlines read as a single row, match their grid, row height, face and size. In a browser job give both heading blocks the same nonempty string, for example `"headingGroup":"spread-2-3"`. Use a different name for each row. Both lines default to vertical middle even if only one has a knockout. Keep `"align":"left"` for a left edge on each page. The order of the two styles is immaterial.

```sh
python3 -B scripts/browser.py examples/heading-pairs.json pair-proof --read --project --preview
python3 -B scripts/test-heading-pairs.py
```

In the square A4 study, pages 2–3, 4–5 and 6–7 use Oswald L on the first row of a 4 × 5 grid. Their baselines sit 12.857 mm below each page top. Page 2 keeps its body at the top and centres a separate quotation. The front cover uses two ungrouped XL headings at the top, with IX centred in its own cell. Both baselines sit at 13.230 mm. The back cover pairs 07 with GO LIVE at 12.857 mm. The landscape poster pairs DEAD AIR with 00 / 07 at 18.694 mm.

For an existing project use a set action on each partner, for example
`{"op":"set","page":2,"index":0,"props":{"headingGroup":"spread-2-3"}}`
and the corresponding action on page 3. To return to independent placement set the group to null on both blocks and specify the desired valign.

Use plain horizontal single-line headings on independent page grids. A group requires at least two members with middle alignment. The report lists visible text, baseline and minimum vertical ink clearance in millimetres. Check the printed words, contrast, fold and margins. A missing or wrapped line, overflow, clearance at or below 0.1 mm or baseline difference from the first member of 0.05 mm or more stops export. If a line fails, give it more room or resize the pair together.

The adapter uses cap height for grouped ASCII numbers with spaces and common separators. Only a tight grouped numeric knockout can reduce its vertical inset from 0.45 of the gutter toward 0.25. Horizontal padding stays fixed. The adapter checks font outlines for vertical clearance. Other numbers retain the editor's usual metrics. The standalone editor can shift numeric baselines on re-export. Recheck those PDFs or export through the adapter.
