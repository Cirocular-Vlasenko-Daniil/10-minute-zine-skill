# Compact command and input contract · 0.3.22

This compact generator is for explicitly one-sided classic jobs. For the default two-sided sheet follow the [browser guide](browser.md#one-physical-sheet).

```sh
node scripts/create.mjs INPUT.json NEW_DIRECTORY [--read] [--project]
```

Paths resolve from the working directory. Quote paths with spaces. The parent directory must exist. The CLI prints each written path on stdout. Exit 0 means success. Exit 1 reports a reason on stderr. Set `DEBUG_ZINE=1` for a stack trace. Rendering precedes directory creation. An I/O failure during writing can leave partial output.

| Output | Selection | Contents |
| --- | --- | --- |
| print.pdf | Always | One landscape sheet with guides |
| read.pdf | --read | Eight individual panels in order |
| project.zine | --project | UTF-8 JSON with format list-zine, v 1, doc and empty assets |

## UTF-8 JSON

```json
{
  "pages": [
    {"heading":"Seven days"},
    {"heading":"Monday","text":"Notice a shadow."},
    {"heading":"Tuesday","field":"square"},
    {"heading":"Wednesday","table":[["No","Task"],["1","Look up"]]},
    {"heading":"Thursday","text":"Follow a colour."},
    {"heading":"Friday","field":"hex"},
    {"heading":"Saturday","text":"Find a new path."},
    {"heading":"Sunday","text":"Name the week."}
  ]
}
```

Only the following fields are accepted. Omit unused options. Null is invalid.

| Field | Rule |
| --- | --- |
| format | A4 by default, A3 or Letter, case sensitive |
| accent | Six hex digits after #, default #006067, contrast at least 4.5 to 1 on white |
| pages | Exactly eight objects, including covers |
| divider | Optional on pages[0] only. Omit for a plain cover. Choose `squares` for the former row, `three` for three squares, `line` or `dash`. The title and subtitle keep their positions. |
| knock | Optional on pages[0] only. Omit for direct lettering. The only accepted value is the string `fill` for reversed lettering on an accent panel. |
| heading | String up to 199 UTF-16 units, required and nonblank on pages 1–7 |
| text | Optional string up to 4999 UTF-16 units |
| table | Pages 2–7 only, 2–8 rows including header, two strings per row up to 100 units each, column ratio 1 to 3 |
| field | Pages 2–7 only, square or hex, six rows and eight columns |

Use either table or field on a page. Actual fit depends on glyph widths and available rows. The length limits do not guarantee fit. In body text use `\n` for a line break, `\n\n` for paragraphs, `**bold**` and `*italic*` for emphasis. Avoid rule lines, repeated underscores and markup for literal URLs. Markdown link syntax can discard its destination. Table cells use plain text. The back-cover line `made in 10minutezine.com` is reserved.

See [cover grids, inside pages and native text syntax](layouts.md).

## Compare cover treatments

~~~sh
node scripts/create.mjs examples/night.json plain --read --project
node scripts/create.mjs examples/night-knockout.json reversed --read --project
~~~

The two inputs differ only in the first page's knock field. By default the title prints in accent ink on white with no panel. Choose `"knock":"fill"` explicitly for a deliberate dark title band, for example to evoke the night sky. The title then uses the paper colour. In both cases the native heading face remains bold. The compact command requires a contrast ratio of at least 4.5 to 1 between accent and white in either direction. The panel adds padding, so recheck wrapping. In editor jobs apply knock directly to the chosen heading block and inspect contrast against the real background.
