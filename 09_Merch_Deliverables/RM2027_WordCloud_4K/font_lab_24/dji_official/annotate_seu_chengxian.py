#!/usr/bin/env python3
"""
Annotate the exact positions of `东南大学成贤学院` and its registered 2027 team
`天钺` (RMUL-1V1) on copies of `DJI_PureFont_Mousepad_3840x1753.png` and
`DJI_PureFont_4K_3840x2160.png`. Never modifies the clean original PNGs.
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from annotate_hatsune_heavy import (
    GOLD,
    RED,
    WHITE,
    draw_arrow,
    draw_outlined_rect,
    draw_pill_label,
    load_noto,
)

DARK_TEXT = (15, 15, 15)


def add_zoom_loupe_colored(
    canvas: Image.Image,
    clean_src: Image.Image,
    target_box: tuple[int, int, int, int],
    loupe_pos: tuple[int, int],
    caption: str,
    accent_color: tuple[int, int, int],
    hdr_text_color: tuple[int, int, int],
    zoom: float = 4.0,
    crop_w: int = 220,
    crop_h: int = 68,
) -> tuple[int, int, int, int]:
    tx0, ty0, tx1, ty1 = target_box
    cx = (tx0 + tx1) // 2
    cy = (ty0 + ty1) // 2

    src_x0 = max(0, min(clean_src.width - crop_w, cx - crop_w // 2))
    src_y0 = max(0, min(clean_src.height - crop_h, cy - crop_h // 2))
    crop = clean_src.crop((src_x0, src_y0, src_x0 + crop_w, src_y0 + crop_h))

    out_w = int(round(crop_w * zoom))
    out_h = int(round(crop_h * zoom))
    zoomed = crop.resize((out_w, out_h), Image.Resampling.LANCZOS)

    zd = ImageDraw.Draw(zoomed)
    zx0 = int(round((tx0 - src_x0) * zoom))
    zy0 = int(round((ty0 - src_y0) * zoom))
    zx1 = int(round((tx1 - src_x0) * zoom))
    zy1 = int(round((ty1 - src_y0) * zoom))
    zd.rectangle([zx0, zy0, zx1, zy1], outline=accent_color, width=4)

    hdr_h = 44
    lx0, ly0 = loupe_pos
    lw, lh = zoomed.width, zoomed.height + hdr_h
    canvas.paste(zoomed, (lx0, ly0 + hdr_h))

    d = ImageDraw.Draw(canvas)
    d.rectangle([lx0, ly0, lx0 + lw - 1, ly0 + hdr_h - 1], fill=accent_color)
    f_hdr = load_noto(23, "Bold")
    d.text((lx0 + 16, ly0 + 9), caption, font=f_hdr, fill=hdr_text_color)
    d.rectangle([lx0 - 2, ly0 - 2, lx0 + lw + 1, ly0 + lh + 1], outline=accent_color, width=4)
    return (lx0, ly0, lx0 + lw, ly0 + lh)


def annotate_pair(
    src_path: Path,
    out_path: Path,
    school_box: tuple[int, int, int, int],
    team_box: tuple[int, int, int, int],
    school_loupe_pos: tuple[int, int],
    school_loupe_zoom: float,
    school_crop_w: int,
    school_arrow_start: tuple[int, int],
    school_pill_pos: tuple[int, int],
    team_loupe_pos: tuple[int, int],
    team_arrow_start: tuple[int, int],
    team_pill_pos: tuple[int, int],
) -> None:
    clean_src = Image.open(src_path).convert("RGB")
    out = clean_src.copy()

    s_draw_box = (school_box[0] - 6, school_box[1] - 3, school_box[2] + 6, school_box[3] + 9)
    t_draw_box = (team_box[0] - 6, team_box[1] - 3, team_box[2] + 6, team_box[3] + 9)

    s_loupe = add_zoom_loupe_colored(
        out,
        clean_src,
        target_box=s_draw_box,
        loupe_pos=school_loupe_pos,
        caption=f"放大定位：东南大学成贤学院 ({school_box[0]}, {school_box[1]})",
        accent_color=RED,
        hdr_text_color=WHITE,
        zoom=school_loupe_zoom,
        crop_w=school_crop_w,
        crop_h=68,
    )
    t_loupe = add_zoom_loupe_colored(
        out,
        clean_src,
        target_box=t_draw_box,
        loupe_pos=team_loupe_pos,
        caption=f"4× 放大定位：天钺战队 ({team_box[0]}, {team_box[1]})",
        accent_color=GOLD,
        hdr_text_color=DARK_TEXT,
        zoom=4.0,
        crop_w=220,
        crop_h=68,
    )

    d = ImageDraw.Draw(out)
    draw_outlined_rect(d, s_draw_box, RED, width=4)
    draw_arrow(
        d,
        start=school_arrow_start,
        end=((s_draw_box[0] + s_draw_box[2]) / 2.0, s_draw_box[1] - 4),
        color=RED,
        shaft_w=9,
        head_len=36,
        head_w=28,
    )
    draw_pill_label(d, school_pill_pos, "东南大学成贤学院", bg_color=RED, text_color=WHITE, font_size=26)

    draw_outlined_rect(d, t_draw_box, GOLD, width=4)
    draw_arrow(
        d,
        start=team_arrow_start,
        end=((t_draw_box[0] + t_draw_box[2]) / 2.0, t_draw_box[1] - 4),
        color=GOLD,
        shaft_w=9,
        head_len=36,
        head_w=28,
    )
    draw_pill_label(d, team_pill_pos, "对应战队：天钺", bg_color=GOLD, text_color=DARK_TEXT, font_size=26)

    out.save(out_path, format="PNG", compress_level=6)
    print(f"[OK] Saved {out_path.name} ({out.size[0]}x{out.size[1]}), school_loupe={s_loupe}, team_loupe={t_loupe}")


def main() -> None:
    # 1. Mousepad 3840x1753
    annotate_pair(
        src_path=HERE / "DJI_PureFont_Mousepad_3840x1753.png",
        out_path=HERE / "DJI_PureFont_Mousepad_3840x1753_Locate_SEUChengxian.png",
        school_box=(1948, 742, 2124, 764),
        team_box=(2409, 814, 2453, 836),
        school_loupe_pos=(100, 42),
        school_loupe_zoom=3.5,
        school_crop_w=260,
        school_arrow_start=(900, 324),
        school_pill_pos=(1915, 780),
        team_loupe_pos=(2860, 42),
        team_arrow_start=(2920, 358),
        team_pill_pos=(2470, 804),
    )

    # 2. Original 4K 3840x2160
    annotate_pair(
        src_path=HERE / "DJI_PureFont_4K_3840x2160.png",
        out_path=HERE / "DJI_PureFont_4K_3840x2160_Locate_SEUChengxian.png",
        school_box=(2316, 825, 2508, 849),
        team_box=(544, 1728, 596, 1754),
        school_loupe_pos=(2840, 52),
        school_loupe_zoom=3.6,
        school_crop_w=250,
        school_arrow_start=(2900, 341),
        school_pill_pos=(2285, 868),
        team_loupe_pos=(100, 52),
        team_arrow_start=(570, 368),
        team_pill_pos=(616, 1720),
    )


if __name__ == "__main__":
    main()
