# Cover typography

Run `python3 scripts/browser.py --font-pairs` to list the four tested combinations without opening Chrome. The [catalog](font-pairs.csv) stores IDs and fallback IDs. The command resolves family names from the [editor manifest](../editor/fonts/fonts.json). The compact Node workflow has a smaller font set. Use the editor workflow to select a pair.

| ID | Heading / body | Best use | EN | RU | Fallback |
| --- | --- | --- | --- | --- | --- |
| type | IBM Plex Serif / IBM Plex Sans | A field guide or a cover carried by words. Let the serif title set the rhythm and keep observations plain. | Pass | Pass | feature |
| photo | Oswald / IBM Plex Sans | Documentary photography. A narrow title can leave more of the frame visible. | Pass | Pass | type |
| feature | Cormorant Garamond / Lora | Essays, gardens and literary features. Keep the fine display face large and use Lora for the deck and prose. | Pass | Pass | type |
| wrap | Zine Scriptorium / PT Serif | Short expressive titles on a landscape. Use the decorative face sparingly. | Pass | Pass | feature |

Copy both IDs into the top level of a browser job. For example, use `"fonts":{"heading":"oswald","body":"ibm-plex-sans"}`. Select the fallback row when the title feels cramped, the style competes with the subject or the requested characters fail. Replace both IDs and render again. The adapter does not silently switch families. Keep user-specified typography unless a change is agreed.

Use an image block for an ordinary photograph. The photo and wrap studies need a continuous photograph reaching the trim behind editable titles.

Start a short title at XL. When the visual focus is the page centre, prefer [centring on both axes](alignment.md#covers). Otherwise follow the left margin or a strong edge in the image. Keep letters inside the trim. Check the actual line breaks, surrounding space and photo contrast. Try ordinary case if capitals crowd the line. Then consider a deliberate break between words before stepping down to L or M. Render again after every font change. The compact command starts the cover at XL and reduces it on overflow. Browser jobs use the size you specify.

## Four local studies

From a fresh extraction with Chrome and Python 3.9 or newer, run the following commands. Each destination must be new.

```sh
python3 scripts/browser.py examples/cover-type.json type --read --project --png 540
python3 scripts/browser.py examples/cover-photo.json photo --read --project --png 540
python3 scripts/browser.py examples/cover-feature.json feature --read --project --png 540
python3 scripts/browser.py examples/cover-wrap.json wrap --read --project --png 540
python3 -B scripts/test-covers.py
```

1. **Small hours** uses a deliberate two-line title and a single rule. Look for the shared left edge of the issue line and title.
2. **B-SIDE** uses a dark panel to keep the title readable against a busy market stall. The framing gives about 94 effective DPI. Replace the image before high-resolution printing.
3. **После дождя** separates the section and issue, the title and the subtitle into three editable blocks.
4. **Холмы** uses one landscape across the fold at about 205 effective DPI. Compare 08.png on the left with 01.png on the right, then inspect the imposed sheet. Keep the credit clear on the back.

The image aliases `sample:market` and `sample:hills` read existing assets from the bundled English editor sample. To change the picture, replace the alias value in images with a local filename beside the JSON. Recheck the crop, rights, resolution and contrast before distribution.

## Coverage limits

The Chrome test renders eight alphabet jobs through the editor to print and reading PDFs. Each combination uses both roles for upper and lower case English and Russian letters including Ё and ё, digits and «»—.,!?. The adapter checks glyphs in the selected faces and reports fontKeys. Headings use bold except Zine Scriptorium, which ships regular only. The body uses regular. These checks do not establish coverage of arbitrary Unicode, other styles or other scripts.

The same test exports four examples and checks their project settings, PDF page counts, credit links and page archives. Review the artwork separately. Physical print quality requires a paper proof.

## One-line cover titles

Use uppercase or bold for a short title when the subject and tone warrant it. Try one line at XL first. The native heading block already uses the bold face when available. Enter the intended case literally. The generator preserves your text and can wrap it. It does not change case automatically.

~~~sh
node scripts/create.mjs examples/city.json city --read --project
node scripts/create.mjs examples/road.json road --read --project
node scripts/test.mjs
~~~

| Input | Sheet | Unbounded Bold | Line width | Available |
| --- | --- | --- | --- | --- |
| ГОРОД | A4 | XL, 32 pt | 50.45 mm | 64.25 mm |
| Дорога | Letter | XL, 32 pt | 54.84 mm | 59.85 mm |

On Letter, ДОРОГА needs 61.25 mm. Ordinary case keeps the word together at 32 pt. Measure again whenever the sheet, grid, face, weight or title changes. Never force a line by squeezing glyphs. Preserve fixed casing. Check the reading PDF and the imposed sheet at actual size for crowding and legibility. A paper proof is useful for unfamiliar stock.

Both examples print directly on white. Uppercase and bold have no effect on the knockout setting. An explicit panel adds padding and reduces the available line width. [Compare the two treatments](interface.md#compare-cover-treatments).
