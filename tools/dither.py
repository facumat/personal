#!/usr/bin/env python3
"""Generate small dithered previews for the images in one or more folders.

    python3 tools/dither.py images/letras-cuir [more folders or image files ...]

Pass a folder to do every image in it, or single files to do just those.
Each image gets a preview at <its folder>/dithered/<full filename>.png
(lc9.jpg -> dithered/lc9.jpg.png, so lc9.jpg and lc9.png don't collide).
Previews that are newer than their source are skipped. Needs Pillow.
"""
import argparse
from pathlib import Path

from PIL import Image, ImageOps

EXTS = {".jpg", ".jpeg", ".png", ".webp", ".avif"}


def dither(src: Path, out: Path, width: int, colors: int) -> None:
    im = ImageOps.exif_transpose(Image.open(src)).convert("RGBA")
    im.thumbnail((width, 10000))
    alpha, rgb = im.getchannel("A"), im.convert("RGB")
    see_through = alpha.getextrema()[0] < 128

    # Pick the palette from visible pixels only, so a transparent background
    # doesn't use up colours the artwork needs.
    visible = rgb
    if see_through:
        pixels = [p for p, a in zip(rgb.getdata(), alpha.getdata()) if a >= 128]
        visible = Image.new("RGB", (len(pixels), 1))
        visible.putdata(pixels)
    palette = visible.quantize(colors, kmeans=3)

    flat = Image.new("RGB", im.size, tuple(palette.getpalette()[:3]))
    flat.paste(rgb, mask=alpha)
    preview = flat.quantize(palette=palette, dither=Image.Dither.FLOYDSTEINBERG)

    if see_through:  # keep the transparency as one extra palette entry
        preview = preview.convert("RGBA")
        preview.putalpha(alpha.point(lambda a: 255 if a >= 128 else 0))
        preview = preview.quantize(colors + 1)
    preview.save(out, optimize=True)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("paths", nargs="+", type=Path, help="folders or image files")
    ap.add_argument("--width", type=int, default=360)
    ap.add_argument("--colors", type=int, default=4)
    ap.add_argument("--force", action="store_true", help="regenerate existing previews")
    args = ap.parse_args()

    for path in args.paths:
        sources = sorted(path.iterdir()) if path.is_dir() else [path]
        for src in sources:
            if src.suffix.lower() not in EXTS:
                continue
            out_dir = src.parent / "dithered"
            out_dir.mkdir(exist_ok=True)
            out = out_dir / f"{src.name}.png"
            if not args.force and out.exists() and out.stat().st_mtime >= src.stat().st_mtime:
                continue
            dither(src, out, args.width, args.colors)
            w, h = Image.open(src).size
            print(f"{out}  {out.stat().st_size / 1024:.0f} KB  (original {w}x{h}, "
                  f"{src.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
