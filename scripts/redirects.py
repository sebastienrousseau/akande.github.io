#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Keep the site's renamed addresses working.

Cloudflare Workers static assets read a _redirects file at the root of
the output, so each old address answers with a permanent (301) redirect
to its new one. A 301 tells search engines the page moved; the meta
refresh pages GitHub Pages needed answered 200 and were indexed as
duplicates. The file is written after ssg has generated the sitemap and
feeds, so nothing lists the old addresses.

    python3 scripts/redirects.py public docs
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

# Old path -> path it moved to. "made-with-shokunin" was renamed to
# "made-with-ssg" in #3, and Search Console still reports the old one.
REDIRECTS = {
    "made-with-shokunin": "made-with-ssg",
}


def base_url(config: Path) -> str:
    """Return base_url from ssg.toml, the site's single source for it."""
    match = re.search(r'^base_url\s*=\s*"([^"]+)"', config.read_text(), re.MULTILINE)
    if not match:
        raise SystemExit(f"redirects: no base_url in {config}")
    return match.group(1).rstrip("/")


def rules() -> str:
    """Return the _redirects lines: each old path, with and without its
    trailing slash, to the new one."""
    lines = []
    for old, target in REDIRECTS.items():
        for source in (f"/{old}", f"/{old}/"):
            lines.append(f"{source} /{target}/ 301")
    return "\n".join(lines) + "\n"


def write_redirects(out: Path) -> None:
    """Write _redirects under out, after checking every target exists."""
    for old, target in REDIRECTS.items():
        if not (out / target / "index.html").is_file():
            raise SystemExit(f"redirects: target /{target}/ missing in {out}")
    (out / "_redirects").write_text(rules(), encoding="utf-8")


def main(argv: list[str]) -> int:
    for folder in argv or ["public"]:
        out = Path(folder)
        if out.is_dir():
            write_redirects(out)
            print(f"redirects: {len(REDIRECTS)} old address(es) in {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
