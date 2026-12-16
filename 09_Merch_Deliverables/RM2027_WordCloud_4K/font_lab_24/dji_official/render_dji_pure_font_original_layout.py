#!/usr/bin/env python3
"""
Render two pure-font, original-layout DJI RoboMaster word-cloud previews
(NO PDF vector logo extraction, NO slant/shear, NO horizontal stretch,
NO ROBOMASTER stacked above):

  1. DJI_PureFont_Mousepad_3840x1753.png  (900x400mm mousepad aspect, +28% word sizes)
  2. DJI_PureFont_4K_3840x2160.png        (exact 4K 16:9 layout matching gen_rm2027_wordcloud_4k.py)

Font pairing (pure upright typography):
  - English / digits / ASCII (top EN slogan + word cloud Latin/digits): official Dji-Bold.ttf
  - Chinese (center `機甲大師` Black + top CN slogan Bold + word cloud CJK Bold): NotoSansSC-VF.ttf
"""
from __future__ import annotations

import random
import sys
from pathlib import Path
from typing import Sequence

import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from render_dji_official_previews import (
    DEFAULT_CN_SLOGAN,
    DEFAULT_EN_SLOGAN,
    DJI_BOLD,
    GREY,
    MASK_CN_FONT,
    CLOUD_PALETTE,
    SAFE_MARGIN_PX,
    TEAMS_JSON,
    WHITE,
    DeckSampler,
    dim,
    load_team_words,
)


def load_noto_sc(size: int, variation: str) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(MASK_CN_FONT), size)
    f.set_variation_by_name(variation)
    return f


def load_dji_cmap(font_path: Path) -> set[int]:
    tt = TTFont(str(font_path))
    try:
        cmap = tt.getBestCmap() or {}
        return set(cmap.keys())
    finally:
        tt.close()


def build_upright_mask(
    text: str,
    font_path: Path,
    w: int,
    h: int,
    font_size: int,
    cy: int,
    tracking: int,
) -> tuple[np.ndarray, tuple[int, int], tuple[int, int, int, int]]:
    """Render upright centered hollow-text mask (NotoSansSC-VF Black, zero shear/stretch/dilation)."""
    f = ImageFont.truetype(str(font_path), font_size)
    f.set_variation_by_name("Black")

    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    widths = [f.getlength(ch) for ch in text]
    total_w = sum(widths) + tracking * max(0, len(text) - 1)
    bb = d.textbbox((0, 0), text, font=f)
    glyph_h = bb[3] - bb[1]

    x = (w - total_w) / 2.0
    y = cy - glyph_h / 2.0 - bb[1]
    for ch, cw in zip(text, widths):
        d.text((x, y), ch, font=f, fill=255)
        x += cw + tracking

    arr = np.array(m) > 127
    ys = np.where(arr.any(axis=1))[0]
    xs = np.where(arr.any(axis=0))[0]
    if not len(ys) or not len(xs):
        raise RuntimeError(f"Empty mask for {text!r}")
    band = (int(ys.min()), int(ys.max()))
    bbox = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
    return arr, band, bbox


def draw_tracked_dji_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    w: int,
    size: int,
    y: int,
    color: tuple[int, int, int, int],
    track_px: int = 4,
) -> float:
    f = ImageFont.truetype(str(DJI_BOLD), size)
    widths = [f.getlength(ch) for ch in text]
    total_w = sum(widths) + track_px * max(0, len(text) - 1)
    x = (w - total_w) / 2.0
    for ch, cw in zip(text, widths):
        draw.text((x, y), ch, font=f, fill=color)
        x += cw + track_px
    return float(total_w)


def render_mixed_wordcloud(
    words: Sequence[str],
    dji_cmap: set[int],
    w: int,
    h: int,
    seed: int,
    mask_font_size: int,
    mask_cy: int,
    mask_track: int,
    cloud_y_start: int,
    sizes_outer: Sequence[int],
    sizes_band: Sequence[int],
    brightness_range: tuple[float, float],
    gap_range: tuple[int, int],
    x_bleed: int,
    band_pad: int,
    cn_size: int,
    cn_y: int,
    en_size: int,
    en_y: int,
    en_track_px: int,
    en_brightness: float,
    out_path: Path,
) -> dict[str, object]:
    rng = random.Random(seed)
    sampler = DeckSampler(words, rng)

    mask, band, bbox = build_upright_mask(
        "機甲大師", MASK_CN_FONT, w, h, mask_font_size, mask_cy, mask_track
    )

    img = Image.new("RGBA", (w, h), (0, 0, 0, 255))
    d = ImageDraw.Draw(img)

    font_pairs: dict[int, tuple[ImageFont.FreeTypeFont, ImageFont.FreeTypeFont, int]] = {}
    for s in set(sizes_outer) | set(sizes_band):
        f_cjk = load_noto_sc(s, "Bold")
        f_dji = ImageFont.truetype(str(DJI_BOLD), int(round(s * 1.04)))
        dy_dji = f_cjk.getmetrics()[0] - f_dji.getmetrics()[0]
        font_pairs[s] = (f_cjk, f_dji, dy_dji)

    placed_words = 0
    ascii_chars = 0
    cjk_chars = 0

    y = cloud_y_start
    b_lo, b_hi = brightness_range
    g_lo, g_hi = gap_range

    while y < h:
        in_band = (band[0] - band_pad) <= y <= (band[1] + band_pad)
        s = rng.choice(sizes_band if in_band else sizes_outer)
        f_cjk, f_dji, dy_dji = font_pairs[s]
        cy = int(min(h - 1, y + s * 0.58))
        x = -rng.uniform(0, x_bleed)

        while x < w + 42:
            word = sampler.next()
            placed_words += 1
            rgb = dim(rng.choice(CLOUD_PALETTE), rng.uniform(b_lo, b_hi))
            rgba = rgb + (255,)
            cx = x
            for ch in word:
                cp = ord(ch)
                use_dji = cp < 128 and cp in dji_cmap
                f_ch = f_dji if use_dji else f_cjk
                y_ch = (y + dy_dji) if use_dji else y
                cw = f_ch.getlength(ch)
                if -cw <= cx < w:
                    px = int(min(w - 1, max(0, cx + cw * 0.5)))
                    if not mask[cy, px]:
                        d.text((cx, y_ch), ch, font=f_ch, fill=rgba)
                        if use_dji:
                            ascii_chars += 1
                        else:
                            cjk_chars += 1
                cx += cw
            x = cx + rng.randrange(g_lo, g_hi)

        y += int(round(s * (1.01 if in_band else 1.03)))

    # Top Chinese slogan (NotoSansSC-VF Bold upright)
    f_cn = load_noto_sc(cn_size, "Bold")
    cn_w = f_cn.getlength(DEFAULT_CN_SLOGAN)
    d.text(((w - cn_w) / 2.0, cn_y), DEFAULT_CN_SLOGAN, font=f_cn, fill=WHITE + (255,))

    # Top English slogan (official Dji-Bold.ttf)
    en_w = draw_tracked_dji_text(
        d,
        DEFAULT_EN_SLOGAN,
        w=w,
        size=en_size,
        y=en_y,
        color=dim(GREY, en_brightness) + (255,),
        track_px=en_track_px,
    )

    assert en_w <= w - 2 * SAFE_MARGIN_PX, f"EN slogan too wide: {en_w}"
    img.convert("RGB").save(out_path, format="PNG", compress_level=6)
    return {
        "bbox": bbox,
        "placed_words": placed_words,
        "ascii_chars": ascii_chars,
        "cjk_chars": cjk_chars,
        "en_w": round(en_w, 1),
    }


def main() -> None:
    words = load_team_words(TEAMS_JSON)
    dji_cmap = load_dji_cmap(DJI_BOLD)

    # 1. Mousepad 900x400mm layout (3840x1753, +28% bumped-up team/school word sizes)
    mp_out = HERE / "DJI_PureFont_Mousepad_3840x1753.png"
    mp_info = render_mixed_wordcloud(
        words=words,
        dji_cmap=dji_cmap,
        w=3840,
        h=1753,
        seed=2027,
        mask_font_size=657,
        mask_cy=1026,
        mask_track=48,
        cloud_y_start=406,
        sizes_outer=(24, 27, 30, 34, 38, 42),
        sizes_band=(22, 24, 26, 29, 32),
        brightness_range=(0.58, 0.96),
        gap_range=(10, 24),
        x_bleed=120,
        band_pad=20,
        cn_size=93,
        cn_y=173,
        en_size=35,
        en_y=301,
        en_track_px=4,
        en_brightness=0.85,
        out_path=mp_out,
    )
    bx = mp_info["bbox"]
    assert bx[0] >= SAFE_MARGIN_PX and bx[2] <= 3840 - SAFE_MARGIN_PX, f"Mousepad X unsafe: {bx}"
    assert bx[1] >= 406 and bx[3] <= 1753 - SAFE_MARGIN_PX, f"Mousepad Y unsafe: {bx}"
    print(f"[OK] Mousepad 3840x1753: {mp_out.name} | {mp_info}")

    # 2. Original 4K 16:9 layout (3840x2160, matching gen_rm2027_wordcloud_4k.py verbatim)
    fk_out = HERE / "DJI_PureFont_4K_3840x2160.png"
    fk_info = render_mixed_wordcloud(
        words=words,
        dji_cmap=dji_cmap,
        w=3840,
        h=2160,
        seed=2027,
        mask_font_size=820,
        mask_cy=1305,
        mask_track=26,
        cloud_y_start=500,
        sizes_outer=(24, 26, 28, 30, 34, 40),
        sizes_band=(22, 24, 26, 28, 30),
        brightness_range=(0.42, 0.85),
        gap_range=(12, 30),
        x_bleed=140,
        band_pad=20,
        cn_size=116,
        cn_y=160,
        en_size=44,
        en_y=336,
        en_track_px=4,
        en_brightness=0.72,
        out_path=fk_out,
    )
    print(f"[OK] Original 4K 3840x2160: {fk_out.name} | {fk_info}")


if __name__ == "__main__":
    main()
