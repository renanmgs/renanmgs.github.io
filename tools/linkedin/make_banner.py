"""Render tools/linkedin/banner.html to linkedin-banner.png (1584 x 396).

Run from the repository root:  python tools/linkedin/make_banner.py
Uses headless Chrome or Edge, like tools/cv/build_cv.py. Needs Pillow and,
for the Inter font, an internet connection.
"""

import sys
import tempfile
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "cv"))
from build_cv import find_browser, run  # noqa: E402

SIZE = (1584, 396)
OUT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE / "linkedin-banner.png"


def main():
    with tempfile.TemporaryDirectory() as tmp:
        shot = Path(tmp) / "shot.png"
        # Rendered at 2x and scaled down, for cleaner edges and text.
        result = run(find_browser(), Path(tmp) / "profile", "--hide-scrollbars",
                     "--force-device-scale-factor=2", "--window-size=1584,396",
                     "--virtual-time-budget=5000", f"--screenshot={shot}",
                     (HERE / "banner.html").as_uri())
        if not shot.is_file():
            sys.exit(f"Chrome made no image.\n{result.stderr}")
        with Image.open(shot) as im:
            im.convert("RGB").resize(SIZE, Image.LANCZOS).save(OUT, optimize=True)
    print(OUT, SIZE, f"{OUT.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
