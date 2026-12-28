# Making a zine

**One sheet means one physical sheet. Use both sides by default** for new classic and square zines. A is the main eight-panel fold. On B, choose a Poster (map, event notice or worksheet) for an at-a-glance companion, or a Zine (eight more panels) for a second sequence. An explicit blank back or single-sided request takes priority. Use the [browser workflow](browser.md#one-physical-sheet) for both sides.

For covers, facing pages, a portrait reverse and palette selection follow the [Tide marks tutorial](browser.md#design-a-spread). The one-sided print directions below apply to the compact examples.

Start with [an English night walk](../examples/night.json) or [a Cyrillic walking exercise](../examples/walk.json). Copy the JSON, edit the copy and run from the Skill folder.

```sh
node scripts/create.mjs draft.json proof --read
node scripts/create.mjs draft.json final-copy --read --project
```

Use the cover for a title and a promise. Split the idea into six short steps. Use the back cover for notes or a closing line. Draft tables with short labels in the narrow first column. Leave the grid free for readers to draw on.

## Proof and print

Read the eight pages in read.pdf. Check names, accents and line breaks. Inspect the bottom of page 8 for one editable credit. Both generated PDFs contain a link to https://10minutezine.com/ over that row. Opening the link is optional and leaves the local workflow.

Print print.pdf on matching paper, landscape, one side, at 100%. Fold into four columns and two rows, then unfold. Cut the middle horizontal crease across only the two central columns. Fold lengthwise with print outside. Push the short ends together so the slit opens into a diamond, then flatten the four arms and wrap the cover around the front.

## Edit later

Request project.zine with `--project`. Keep a copy. Use Open in the ordinary editor, edit a block and save under a new name. The credit is an ordinary text block you can change or remove. The bundled editor preserves the link on export while the marked text is unchanged on the final front page. The original site exporter drops the link. See [verification status](verification.md) before relying on editor compatibility.

## Recovery

If text overflows, split a paragraph across pages, shorten a heading or reduce table rows. A missing glyph needs a supported spelling or character. The generator rejects very light accents so headings and credits remain legible. For permission or existing-path errors, choose a fresh path in a writable parent. Keep originals until you have checked the new files.
