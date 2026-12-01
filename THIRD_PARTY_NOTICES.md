# Third-party notices

## unslop (design review method)

The site's visual review followed unslop by Damir Sokolovsky (https://heydamir.design/unslop, https://x.com/heydamir), commit 620163e, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). No unslop text or code is copied into the site; its signs list was used as a checklist, and the review is recorded in website/UNSLOP_REVIEW.md.

## LiteralSorting (formulas and reference code)

The four cohort formulas and the two development formulas come from jreeves3/LiteralSorting at commit 391b51c, MIT licence, Copyright 2025 jreeves3. The formula files are read from the local cache and are not copied into the site.

## python-sat and CaDiCaL

python-sat 1.8.dev16 (MIT, https://github.com/pysathq/pysat) is installed from PyPI by uv and is not vendored. It bundles CaDiCaL 1.9.5 (MIT, https://github.com/arminbiere/cadical).

## Site build tools

vite 7.3.8 (MIT) and typescript 5.9.3 (Apache-2.0) are installed by npm and are not vendored. The built bundle may contain small Vite runtime helpers, which are MIT.
