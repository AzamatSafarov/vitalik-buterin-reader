# Vitalik Buterin Reader

An independent reading and navigation layer over Vitalik Buterin's public blog, generated from the
official `vbuterin/blog` GitHub repository: https://github.com/vbuterin/blog

This is **not** Vitalik Buterin's site, not `vitalik.ca`, and not an Ethereum Foundation product.
It is a static reading interface built by Azamat Safarov: every page keeps a link to the original
post and to its GitHub source file, and the texts are unmodified copies.

## Corpus

- 180 articles, last upstream sync `2ecdc174` (7 December 2026).
- Source: `posts/` of `vbuterin/blog`. The exact upstream commit of the last sync is recorded in
  `data/upstream-commit.txt`; post metadata (titles, dates, categories, word counts) is in
  `data/posts.json`.
- Scope: every Markdown article in upstream `posts/`. This is not all material in upstream
  `site/`, and not everything Buterin published elsewhere.
- Generated pages: `content/`, plus `index.html`, `catalog.html`, `about.html`, `rights.html`,
  `privacy.html`.
- Images: copied from upstream `images/`; images embedded as base64 in upstream Markdown are
  extracted to `images/_embedded/`; external images that cannot be localized are downloaded to
  `images/_remote/`.
- Entry point: `index.html`.

## How updates work

`.github/workflows/sync-upstream.yml` runs daily (and on manual dispatch):

1. compares the upstream head (`git ls-remote`) with `data/upstream-commit.txt` and stops there
   when they match, so an unchanged upstream costs one API-free request instead of a rebuild;
2. shallow sparse-clones `vbuterin/blog` (`posts/` and `images/` only) and records its head commit;
3. replaces `source_posts/` with upstream `posts/*.md` and copies upstream `images/`;
4. rebuilds the reader (`build_reader.py`, then `fix_images.py`);
5. fails if the page count does not match the post count, or if any page references a local image
   that does not exist (`check_images.py`);
6. commits and pushes, which triggers the Vercel production deploy.

A new post on GitHub therefore reaches the live site without manual work, within a day. To sync
immediately after a post you care about: `gh workflow run sync-upstream.yml` (or the Actions tab).
Add `-f force=true` to rebuild even when the recorded snapshot already matches upstream — useful
after changing the build code.

Dependencies are pinned in `requirements.txt`: generated HTML is committed, so a floating
`beautifulsoup4` upgrade must not change the output. BeautifulSoup 4.15 ships soupsieve 4, which
stops matching CSS selectors inside `<template>` elements; the build now tolerates both.

## Local build

```bash
pip install -r requirements.txt
python build_reader.py        # rebuilds pages from source_posts/
python fix_images.py          # resolves remaining external images
python check_images.py        # verifies no local image reference is broken
```

Optional environment variables:

- `VB_SRC` — directory with upstream `posts/*.md` (default: `source_posts/`);
- `VB_UPSTREAM` — checkout of `vbuterin/blog` whose `images/` tree is copied in (default: local
  mirror `.upstream/`, else the original `C:/Users/akuta/vbuterin-blog-source` clone);
- `VB_UPSTREAM_IMAGES` — the images directory, if not `$VB_UPSTREAM/images`.

A local rebuild reuses the `.upstream/` mirror, which goes stale on its own. Refresh it first:

```bash
git -C .upstream fetch --depth 1 && git -C .upstream reset --hard FETCH_HEAD
```

The social card, favicons and page screenshots are only regenerated where the Windows fonts used
by `product_finish.py` exist; elsewhere the committed assets are kept as they are.

## Verification

- `check_images.py` — every local `<img src>` resolves to a real file.
- `verify_reader.py` — optional browser audit of a built or live site (needs `playwright` and
  `html5lib`); compares pages against upstream bytes and writes `audit-local.json` or
  `audit-production.json`.

## Citation discipline

Use the original URL (`vitalik.ca` / `vitalik.eth.limo`) or the GitHub source link shown on each
page for citation verification. This reader is a navigation and reading aid, not a canonical
publication source.

## Licence

Upstream states that blog posts, including text and images made by Vitalik Buterin, are released
under WTFPL. Interface, selection and build pipeline of this reader are by Azamat Safarov.
Attribution and canonical source links are preserved on every page.
