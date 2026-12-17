#!/usr/bin/env python3
"""Copies the app screens the website shows from the store screenshots, made small.

    STORE_SCREENSHOTS=1 STORE_SCREENSHOTS_DIR=/tmp/shots flutter test test/store
    python3 website/site/screens.py /tmp/shots     # needs Pillow

The screens are the app's real screens drawn by the repository's screenshot
test (appTheme() and demo data). Only the Play phone size is used. The PNGs
it writes are committed; the site builder only links to them.
"""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image

import content  # stdlib only; the screens the site's copy describes

OUT = Path(__file__).resolve().parent.parent / "assets" / "screens"
# The screens the site uses: scene file name -> published name.
SCREENS = {
    "1-day": "staff-day",
    "2-new-ticket": "new-ticket",
    "3-owner-tickets": "owner-tickets",
    "4-report": "payday-report",
    "5-team": "team",
    "6-setup": "setup",
}
WIDTH = 600  # shown at up to 300 CSS px wide, so sharp on 2x screens


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    missing = set(content.SCREENS) - set(SCREENS.values())
    if missing:
        raise SystemExit(f"screens.py: no scene for {sorted(missing)}")
    src = Path(argv[0]) / "play-phone"
    OUT.mkdir(parents=True, exist_ok=True)
    for scene, name in SCREENS.items():
        image = Image.open(src / f"{scene}.png").convert("RGB")
        height = round(image.height * WIDTH / image.width)
        small = image.resize((WIDTH, height), Image.LANCZOS)
        # Flat app colours survive a 256-colour palette; the file is a third the size.
        small = small.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        small.save(OUT / f"{name}.png", optimize=True)
        print(f"  {name}.png {WIDTH}x{height}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
