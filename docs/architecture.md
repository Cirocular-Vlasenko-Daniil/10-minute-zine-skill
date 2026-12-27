# Architecture and release

## Generation

The Skill uses the engine adapted from editor beta 12afc55. The Node entry point validates a small JSON contract, creates a blank document and places ordinary editor blocks on the first side. It reserves the last grid row on page 8 before export. Body and heading sizes step down within their presets until they fit. Tables start at small. The generator rejects unresolved overflow.

The font loader reads local TTFs. Layout produces drawing commands and block bounds. The generator checks glyph coverage, serializes list-zine v1 and normalizes a parsed copy. It checks the rendered credit and text clearance again. The source contains an editable text block. Its identifier is passed separately to the PDF exporter.

The imposed sheet has rotated pages 5, 4, 3, 2 above upright pages 6, 7, 8, 1. The reading export uses one slot per page. For page 8 the exporter maps the row from top-left millimetres to bottom-left PDF points and attaches a URI annotation. An unexpected rotated credit panel stops export. Both workflows save doc.agentsCreditId. This optional field identifies a normal text block and never contains a user-supplied destination.

## Updating the engine

1. Record the upstream revision and keep the last known working package. Compare model defaults, normalization, block bounds, imposition and file format with that revision.
2. Port changes together with required resources and notices. Preserve local imports, font loading, reading slots and the optional credit annotation. Keep browser startup and analytics out of the command path.
3. Recheck both examples, the malformed-input fixtures, PDF text and coordinates, and the ordinary editor round trip described in [verification](verification.md). Log regressions before changing the compatibility claim.

## Packaging and distribution

Generation uses Node alone. Maintainers can build an archive from a reviewed tree with Python 3 and its standard library.

```sh
node scripts/test.mjs
python3 scripts/package.py 10minutezine-agents-v0320.zip
```

The packager selects release files, fixes ZIP timestamps, refuses to overwrite, reads entries back and prints SHA256. Check the file list and extract into a fresh directory. Run both commands from the README there. Update package version, page, start guide, changelog and verification notes together.

After rights and release approval, attach the versioned ZIP and checksum to a matching GitHub Release. Never replace an archive at a cached URL. Assign a new version and filename to fixes. Keep older URLs available to pinned installations. Have installers cache by version and verify the checksum before extraction.

Stage agents/index.html at /agents/ with SKILL.md at the site root and the linked guides under /docs/. Keep Pages limited to lightweight static content. Once the repository is known, add the verified version-specific Release asset link and checksum beside the instructions. Refresh the entry page on release and test its links from a clean cache. This preview has no published release URL. A local MCP service is deferred.

## Browser path in 0.3.20

The Python runner uses Chrome DevTools Protocol over inherited POSIX descriptors. The synthetic zine.invalid origin never needs a DNS response. Fetch interception maps editor modules, CSS, samples and fonts to local bytes. The three vendor files and six matching fonts are shared with Node. The browser adapter appends bridge.js to the pinned main module in memory. It substitutes a blank startup, disables analytics and extends PDF export with reading slots and a credit rectangle for the last front page. The source snapshot is private to the Skill. Directly opening editor.html outside the adapter is unsupported.

The bridge drives the editor document model, inspector, image importer, file input, save handler and print dialog. The proof captures blob downloads in memory while browser downloads are denied. Only the requested outputs are written. Temporary browser state is disposable. Keep independent backups before applying native schema patches. When updating, compare source hashes and module query strings, inspect every runtime substitution and rerun both test suites. Record the underlying editor commit and Skill version separately.

## Credit compatibility

The Skill records the ID at creation or when validating an imported job. The local adapter extends js/pdf.js in memory. A normal editor export with no explicit creditId may use doc.agentsCreditId if the exact editable text still belongs to the identified block on the last page of side A. An edit to its text or removal of the marker disables the automatic annotation on ordinary export. A matching string alone does not opt an unrelated document in. The destination is fixed to https://10minutezine.com/.

In the original site snapshot, js/main.js already saves the document object and js/model.js retains the marker during normalization. The separate site change belongs in js/pdf.js within buildPDF. Include info from pageDL, resolve the marked block, transform its box using the panel offset, rotation, sheet height and bleed, and attach a single URI annotation to that PDF page. Test home and press modes independently. Keep reverse-only output unlinked. Older unmarked projects require a Skill re-save to opt in. Do not insert a credit in ordinary projects. Refresh module revision and cached site assets when deploying any approved site change.
