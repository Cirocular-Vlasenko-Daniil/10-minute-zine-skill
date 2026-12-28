# Changelog

## 0.3.22 · Native grid first

Prefer editable blocks. Limit backgrounds to essential artwork. Add a captioned comparison sheet to Near / Far.

## 0.3.21 · One physical sheet

Plan both faces by default. Keep explicit one-sided requests and existing job semantics. Add A4 imposition tests.

## 0.3.20 · Unified block

Plan a section across four independently editable blocks. Near / Far demonstrates one edge per joint, matched dither and reversed headers in two inks.

## 0.3.19 · Small print and tables

Keep useful detail at native print sizes. Add an editable encounter reference with wrapped cells, a small-print note and checks for both PDF exports.

## 0.3.18 · Square quick start

Check the editor before layout. Add Last Lift with two text-free backgrounds, eight square panels and an editable route on the reverse. Test a saved edit, heading sizes, text margins, image offsets and sheet order.

## 0.3.17 · Print checks

Make compact cover dividers opt-in. Add a one-cell motif and a section boundary. Reject conflicting booklet, fold, paper and page choices. Darken Tide footer ink and increase top clearance on three covers. Clarify photo geometry and effective resolution.

## 0.3.16 · Reading direction

Add four edge placements for side headings and a shared-grid spread with coordinated text and artwork. Verify page margins, project import and the imposed sheet.

## 0.3.15 · Optional photo captions

Show an editable caption under a narrow market photograph beside text and a quote. Check caption persistence, both PDF exports and overflow.

## 0.3.14 · Editorial layouts

Add an editable eight-page study of narrow images, plain quotes and side labels. Reject overflowing attributions and unsupported text orientations in browser jobs. Check both PDFs after reopening.

## 0.3.13 · Paired headings

Align linked single-line headings across a spread. Check visible text, baseline agreement and vertical ink clearance. Keep numeric panel adjustments local to the group.

## 0.3.12 · Knockout placement

Centre new knockout lettering vertically at any page position. Keep explicit alignment and existing projects intact.

## 0.3.11 · Photo captions

Square photo studies place the title below the last row, centred horizontally and aligned to the top of its block. Use squareTitlePosition to request the previous above placement.

## 0.3.10 · Centred titles

Prefer centring on both axes when the title holds the centre of the page. Check the visible side margins in the DAWN study.

## 0.3.9 · Vertical placement

Documented the two alignment axes and added four covers, interior examples and inspector and PDF tests.

## 0.3.8 · Square photographs

Added optional small centred cover titles and fitted square crops. The 16-frame version groups the photographs into one collage.

## 0.3.7 · One-line titles

Added guidance on uppercase, bold and ordinary case, two measured examples and PDF checks. The direct lettering default and optional knockout are unchanged.

## 0.3.6 · Compact cover treatment

Compact covers print the standard heading directly on white. Set `pages[0].knock` to `"fill"` to opt into the previous accent panel. Existing editor projects retain their styling.

## 0.3.5 · Layout studies

Added seven jobs covering a photo comic, three editable grids, a postcard, a two-colour collage and a white folding guide. Added text markup, list styling and round-trip tests.

## 0.3.4 · Cover studies

Added a font-pair catalog, bilingual proof tests and four complete examples. Compact titles now start flush left at XL. Browser reports include rendered font keys.

## 0.3.3 · S-013

Added repeatable editor palettes by ID or name, a spread and poster example, design tests, format questions and proof guidance. Compact cover subtitles now start flush left.

## 0.3.2 · 2026-12-24 · QA3 fixes

- Preserve grids on pages that would exceed the new block budget and report those pages.
- Enforce editor bounds for quotes, dividers, captioned images, QR codes and image adjustments.
- Persist the Skill credit block ID in both workflows. Restore one fixed link in the bundled print dialog when the credited text is unchanged.
- Add browser regression tests and a comparison with the original site PDF exporter. No site deployment.

## 0.3.1 · 2026-12-24 · QA1 fixes

Reject lossy imports before normalization, retain empty image frames, validate stock and gutter, report failed duplicates and check the unfilled PDF background. Added Chromium regressions for all seven QA1 rows.

## 0.3.0 · 2026-12-24 · Local preview

- Added a Python and Chromium adapter for editor beta 12afc55, retaining the compact Node workflow.
- Added editable imports, all nine block types, booklet and poster layouts, local image processing, reverse-only proof, press PDF, PNG pages and viewport capture.
- Added editor-handler round trips, disposable draft recovery, media tests and S-011 coverage tracking.
- Adjusted only the two embedded sample layouts for the credit. Kept collision rejection for user projects.
- Ordinary editor re-export retained credit text but dropped its link. Physical checks and independent acceptance remain open.

## 0.2.0 · 2026-12-24 · Local preview

- Print by default. Pass `--read --project` to restore the three-file workflow.
- Reject invalid grid and table values, light accents and duplicate credits even across inline formatting.
- Check the back cover after normalization and test the encoded PDF text and its link.
- Add English instructions, an English sample and a static Agents entry page.

## 0.1.0 · 2026-12-24 · Prototype

Adapted editor beta 12afc55 for local Node generation with bundled fonts, a reader layout and linked PDF credits. The prototype always wrote all three files.
