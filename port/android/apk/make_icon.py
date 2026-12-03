#!/usr/bin/env python3
"""Generate adaptive foreground and multi-DPI launcher PNG icons from icon_source.png."""
from pathlib import Path
from PIL import Image, ImageDraw


def make_adaptive_foreground(src: Image.Image, size: int = 432) -> Image.Image:
    # Keep artwork centered within ~86% so adaptive icon masks (circle/squircle)
    # do not clip Tony Montana's head or weapon.
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 255))
    inner = int(round(size * 0.86))
    resized = src.resize((inner, inner), Image.Resampling.LANCZOS)
    off = (size - inner) // 2
    canvas.paste(resized, (off, off))
    return canvas


def make_round_icon(src: Image.Image, size: int) -> Image.Image:
    sq = src.resize((size, size), Image.Resampling.LANCZOS).convert("RGBA")
    mask = Image.new("L", (size, size), 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse((0, 0, size - 1, size - 1), fill=255)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(sq, (0, 0), mask)
    return out


def main() -> None:
    apk_dir = Path(__file__).resolve().parent
    res_dir = apk_dir / "res"
    src_path = apk_dir / "icon_source.png"
    src = Image.open(src_path).convert("RGBA")

    fg_dir = res_dir / "drawable-nodpi"
    fg_dir.mkdir(parents=True, exist_ok=True)
    make_adaptive_foreground(src, 432).save(fg_dir / "ic_launcher_foreground.png", format="PNG", optimize=True)

    densities = {
        "mipmap-mdpi": 48,
        "mipmap-hdpi": 72,
        "mipmap-xhdpi": 96,
        "mipmap-xxhdpi": 144,
        "mipmap-xxxhdpi": 192,
    }
    for folder, px in densities.items():
        out_dir = res_dir / folder
        out_dir.mkdir(parents=True, exist_ok=True)
        src.resize((px, px), Image.Resampling.LANCZOS).save(out_dir / "ic_launcher.png", format="PNG", optimize=True)
        make_round_icon(src, px).save(out_dir / "ic_launcher_round.png", format="PNG", optimize=True)


if __name__ == "__main__":
    main()
