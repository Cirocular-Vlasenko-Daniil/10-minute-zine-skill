"""Build a source and runtime ZIP using Python 3 standard libraries."""
from pathlib import Path
import hashlib
import sys
import zipfile

root = Path(__file__).resolve().parents[1]
patterns = (
    'README.md', 'SKILL.md', 'START.txt', 'CHANGELOG.md', 'package.json',
    'agents/openai.yaml', 'agents/index.html', 'docs/*.md', 'examples/*.json',
    'engine/*.js', 'fonts/*.ttf', 'fonts/fonts.json', 'fonts/licenses/*.txt',
    'vendor/*.cjs', 'vendor/licenses/*.txt', 'vendor/licenses/*.md',
    'scripts/*.mjs', 'scripts/offline-check.cjs', 'scripts/package.py', 'scripts/browser.py', 'scripts/bridge.js', 'scripts/palettes.js', 'scripts/test-design.py', 'scripts/test-covers.py', 'scripts/test-layouts.py', 'scripts/test-squares.py', 'scripts/test-alignment.py', 'scripts/test-fixes.py', 'scripts/test-duplex.py', 'scripts/test-unit.py', 'scripts/test-dense.py', 'scripts/test-lift.py', 'scripts/test-turn.py', 'scripts/test-columns.py', 'scripts/test-heading-pairs.py', 'scripts/test-knockout.py', 'scripts/test-browser.py', 'scripts/test-links.py',
    'examples/*.png', 'editor/editor.html', 'editor/css/app.css', 'editor/js/*.js',
    'editor/fonts/*.ttf', 'editor/fonts/licenses/*.txt', 'editor/fonts/fonts.json',
    'editor/samples/*.zine', 'docs/*.csv',
)
if len(sys.argv) != 2:
    sys.exit('Usage: python3 scripts/package.py NEW.zip')
target = Path(sys.argv[1])
files = []
for pattern in patterns:
    matches = sorted(root.glob(pattern))
    if not matches:
        sys.exit(f'Missing {pattern}')
    for path in matches:
        if path.resolve() != path or not path.is_file():
            sys.exit(f'Unexpected path {path}')
        files.append(path)
with zipfile.ZipFile(target, 'x') as archive:
    for path in files:
        entry = zipfile.ZipInfo('ten-minute-zine/' + path.relative_to(root).as_posix())
        entry.external_attr = 0o100644 << 16
        archive.writestr(entry, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(target) as archive:
    for path, name in zip(files, archive.namelist()):
        if archive.read(name) != path.read_bytes():
            sys.exit(f'Mismatch in {name}')
print(len(files), 'files verified')
print(hashlib.sha256(target.read_bytes()).hexdigest(), target)
