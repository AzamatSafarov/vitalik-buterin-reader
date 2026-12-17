"""Facts about the mirrored corpus, read from the repository itself.

Keeping the snapshot id and the count of unresolved illustrations in one place
stops the generated pages from advertising a stale commit or a stale count after
each upstream sync.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def snapshot(short=True):
    """Upstream commit recorded by the last sync, or 'unknown'."""
    path = ROOT / 'data' / 'upstream-commit.txt'
    try:
        sha = path.read_text(encoding='utf-8').strip()
    except OSError:
        return 'unknown'
    if not sha:
        return 'unknown'
    return sha[:7] if short else sha


def missing_illustrations():
    """Number of images the build had to mark as unavailable at their source."""
    total = 0
    for page in (ROOT / 'content').glob('*.html'):
        total += page.read_text(encoding='utf-8', errors='replace').count('class="missing-image"')
    return total
