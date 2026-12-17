"""Fail when a built page points at a local image that does not exist.

Run after build_reader.py (and fix_images.py) to catch a sync that pulled new
posts whose images were not copied in.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
IMG_RE = re.compile(r'<img\b[^>]*\bsrc=["\']([^"\']+)["\']', re.I)

broken = []
for page in sorted((ROOT / 'content').glob('*.html')):
    text = page.read_text(encoding='utf-8', errors='replace')
    for src in IMG_RE.findall(text):
        if src.startswith(('data:', 'http://', 'https://', '//')):
            continue
        target = (page.parent / src.split('#')[0].split('?')[0]).resolve()
        if not target.is_file():
            broken.append(f'{page.name} -> {src}')

print('pages', len(list((ROOT / 'content').glob('*.html'))))
print('broken_local_images', len(broken))
for row in broken[:40]:
    print('MISSING', row)
sys.exit(1 if broken else 0)
