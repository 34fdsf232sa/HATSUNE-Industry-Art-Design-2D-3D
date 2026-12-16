#!/usr/bin/env python3
"""
Annotate the exact positions of `初音重工` (and its school `江苏联合职业技术学院`)
on copies of `DJI_PureFont_Mousepad_3840x1753.png` and `DJI_PureFont_4K_3840x2160.png`
with highlight boxes, pointing arrows, pill labels, and a 4x zoom loupe inset.
Never modifies the clean original PNGs.
"""
from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
NOTO_SC_VF = Path("C:/Windows/Fonts/NotoSansSC-VF.ttf")

RED = (255, 59, 48)
GOLD = (255, 214, 10)
DARK_HALO = (0, 0, 0)
WHITE = (255, 255, 255)


def load_noto(size: int, variation: str = "Bold") -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(NOTO_SC_VF), size)
    f.set_variation_by_name(variation)
    return f


def draw_outlined_rect(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    color: tuple[int, int, int],
    width: int = 4,
) -> None:
    x0, y0, x1, y1 = box
    draw.rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], outline=DARK_HALO, width=width + 4)
    draw.rectangle([x0, y0, x1, y1], outline=color, width=width)


def draw_arrow(
    draw: ImageDraw.ImageDraw,
    start: tuple[float, float],
    end: tuple[float, float],
    color: tuple[int, int, int],
    shaft_w: int = 8,
    head_len: float = 34.0,
    head_w: float = 26.0,
) -> None:
    sx, sy = start
    ex, ey = end
    dx, dy = ex - sx, ey - sy
    dist = math.hypot(dx, dy)
    if dist < 1e-3:
        return
    ux, uy = dx / dist, dy / dist
    px, py = -uy, ux

    bx, by = ex - ux * head_len, ey - uy * head_len
    shaft_end = (ex - ux * (head_len * 0.72), ey - uy * (head_len * 0.72))
    tri = [
        (ex, ey),
        (bx + px * (head_w * 0.5), by + py * (head_w * 0.5)),
        (bx - px * (head_w * 0.5), by - py * (head_w * 0.5)),
    ]
    # Dark outer halo for readability over dense colored text
    halo_bx, halo_by = ex - ux * (head_len + 4), ey - uy * (head_len + 4)
    halo_tri = [
        (ex + ux * 3, ey + uy * 3),
        (halo_bx + px * (head_w * 0.5 + 4), halo_by + py * (head_w * 0.5 + 4)),
        (halo_bx - px * (head_w * 0.5 + 4), halo_by - py * (head_w * 0.5 + 4)),
    ]
    draw.line([(sx, sy), shaft_end], fill=DARK_HALO, width=shaft_w + 6)
    draw.polygon(halo_tri, fill=DARK_HALO)
    draw.line([(sx, sy), shaft_end], fill=color, width=shaft_w)
    draw.polygon(tri, fill=color)


def draw_pill_label(
    draw: ImageDraw.ImageDraw,
    pos: tuple[int, int],
    text: str,
    bg_color: tuple[int, int, int],
    text_color: tuple[int, int, int],
    font_size: int = 28,
) -> tuple[int, int, int, int]:
    f = load_noto(font_size, "Bold")
    bb = draw.textbbox((0, 0), text, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pad_x, pad_y = 16, 10
    x0, y0 = pos
    x1, y1 = x0 + tw + pad_x * 2, y0 + th + pad_y * 2
    draw.rounded_rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], radius=10, fill=DARK_HALO)
    draw.rounded_rectangle([x0, y0, x1, y1], radius=8, fill=bg_color)
    draw.text((x0 + pad_x - bb[0], y0 + pad_y - bb[1]), text, font=f, fill=text_color)
    return (x0, y0, x1, y1)


def add_zoom_loupe(
    canvas: Image.Image,
    clean_src: Image.Image,
    target_box: tuple[int, int, int, int],
    loupe_pos: tuple[int, int],
    caption: str,
    zoom: int = 4,
    crop_w: int = 220,
    crop_h: int = 68,
) -> tuple[int, int, int, int]:
    tx0, ty0, tx1, ty1 = target_box
    cx = (tx0 + tx1) // 2
    cy = (ty0 + ty1) // 2

    src_x0 = max(0, min(clean_src.width - crop_w, cx - crop_w // 2))
    src_y0 = max(0, min(clean_src.height - crop_h, cy - crop_h // 2))
    crop = clean_src.crop((src_x0, src_y0, src_x0 + crop_w, src_y0 + crop_h))
    zoomed = crop.resize((crop_w * zoom, crop_h * zoom), Image.Resampling.LANCZOS)

    # Draw inner highlight box on zoomed view at exact pixel coordinates
    zd = ImageDraw.Draw(zoomed)
    zx0 = (tx0 - src_x0) * zoom
    zy0 = (ty0 - src_y0) * zoom
    zx1 = (tx1 - src_x0) * zoom
    zy1 = (ty1 - src_y0) * zoom
    zd.rectangle([zx0, zy0, zx1, zy1], outline=RED, width=4)

    hdr_h = 44
    lx0, ly0 = loupe_pos
    lw, lh = zoomed.width, zoomed.height + hdr_h
    canvas.paste(zoomed, (lx0, ly0 + hdr_h))

    d = ImageDraw.Draw(canvas)
    d.rectangle([lx0, ly0, lx0 + lw - 1, ly0 + hdr_h - 1], fill=RED)
    f_hdr = load_noto(24, "Bold")
    d.text((lx0 + 16, ly0 + 8), caption, font=f_hdr, fill=WHITE)
    d.rectangle([lx0 - 2, ly0 - 2, lx0 + lw + 1, ly0 + lh + 1], outline=RED, width=4)
    return (lx0, ly0, lx0 + lw, ly0 + lh)


def annotate_image(
    src_path: Path,
    out_path: Path,
    team_box: tuple[int, int, int, int],
    school_box: tuple[int, int, int, int],
    loupe_pos: tuple[int, int],
    loupe_arrow_start: tuple[int, int],
    team_pill_pos: tuple[int, int],
    school_arrow_start: tuple[int, int],
    school_arrow_end: tuple[int, int],
    school_pill_pos: tuple[int, int],
) -> None:
    clean_src = Image.open(src_path).convert("RGB")
    out = clean_src.copy()

    # Visual glyph box includes +3px top ascender offset for NotoSansSC-VF
    t_draw_box = (team_box[0] - 6, team_box[1] - 3, team_box[2] + 6, team_box[3] + 9)
    s_draw_box = (school_box[0] - 6, school_box[1] - 3, school_box[2] + 6, school_box[3] + 9)

    loupe_rect = add_zoom_loupe(
        out,
        clean_src,
        target_box=t_draw_box,
        loupe_pos=loupe_pos,
        caption=f"4× 放大定位：初音重工 ({team_box[0]}, {team_box[1]})",
        zoom=4,
        crop_w=220,
        crop_h=68,
    )

    d = ImageDraw.Draw(out)
    draw_outlined_rect(d, t_draw_box, RED, width=4)
    draw_arrow(
        d,
        start=loupe_arrow_start,
        end=((t_draw_box[0] + t_draw_box[2]) / 2.0, t_draw_box[1] - 4),
        color=RED,
        shaft_w=9,
        head_len=36,
        head_w=28,
    )
    draw_pill_label(d, team_pill_pos, "初音重工", bg_color=RED, text_color=WHITE, font_size=28)

    draw_outlined_rect(d, s_draw_box, GOLD, width=3)
    draw_arrow(
        d,
        start=school_arrow_start,
        end=school_arrow_end,
        color=GOLD,
        shaft_w=7,
        head_len=28,
        head_w=22,
    )
    draw_pill_label(
        d,
        school_pill_pos,
        "所屬院校：江苏联合职业技术学院",
        bg_color=GOLD,
        text_color=(15, 15, 15),
        font_size=24,
    )

    out.save(out_path, format="PNG", compress_level=6)
    print(f"[OK] Saved {out_path.name} ({out.size[0]}x{out.size[1]}), loupe={loupe_rect}")


def main() -> None:
    # 1. Mousepad 3840x1753
    annotate_image(
        src_path=HERE / "DJI_PureFont_Mousepad_3840x1753.png",
        out_path=HERE / "DJI_PureFont_Mousepad_3840x1753_Locate_HatsuneHeavy.png",
        team_box=(3355, 790, 3451, 814),
        school_box=(2432, 1319, 2692, 1345),
        loupe_pos=(2860, 42),
        loupe_arrow_start=(3403, 358),
        team_pill_pos=(3476, 780),
        school_arrow_start=(2562, 1465),
        school_arrow_end=(2562, 1358),
        school_pill_pos=(2355, 1468),
    )

    # 2. Original 4K 3840x2160
    annotate_image(
        src_path=HERE / "DJI_PureFont_4K_3840x2160.png",
        out_path=HERE / "DJI_PureFont_4K_3840x2160_Locate_HatsuneHeavy.png",
        team_box=(1080, 908, 1192, 936),
        school_box=(1357, 2094, 1597, 2118),
        loupe_pos=(100, 52),
        loupe_arrow_start=(780, 368),
        team_pill_pos=(895, 898),
        school_arrow_start=(1477, 1980),
        school_arrow_end=(1477, 2086),
        school_pill_pos=(1270, 1932),
    )


if __name__ == "__main__":
    main()
