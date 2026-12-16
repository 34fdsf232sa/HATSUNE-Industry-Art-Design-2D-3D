#!/usr/bin/env python3
"""
RoboMaster 2027 Factory Print-Ready Merch Generator (300 DPI Native).

Reads verified `teams_2027.json` from parent `RM2027_WordCloud_4K/` and renders
native 300 DPI factory-ready artwork (NEVER upscaled/stretched from 16:9 PNG):

1. Mousepad / Deskmat 900x400mm (`mousepad_900x400/`):
   - Canvas: 10866 x 4961 px @ 300 DPI (920 x 420 mm = 900x400 mm trim + 10 mm bleed)
   - Safe area: 30 mm (354 px) from outer edge (10 mm bleed + 20 mm stitched-edge margin)
   - Cloth sublimation color calibration (cloud brightness 0.58..0.96, crisp 300 DPI typography)
   - Outputs:
       * RM2027_Mousepad_900x400mm_300dpi_Print.png
       * RM2027_Mousepad_900x400mm_Proof_WithGuides.png (2400px wide visual proof)

2. Acrylic Brick / Standee 160x90mm (`acrylic_brick_160x90/`):
   - Canvas: 1961 x 1134 px @ 300 DPI (166 x 96 mm = 160x90 mm trim + 3 mm bleed)
   - Dual-mode layered Photoshop 2025 PSD (Full-Black Obsidian + Clear Floating-Text):
       * BG_Black_Full (ON by default)
       * ART_WordCloud_And_Slogans (ON by default; hollow `機甲大師`)
       * WHITE_INK_Full (OFF by default; 160x90mm R2mm trim inset by 2px)
       * WHITE_INK_TextOnly (OFF by default; inward-trapped white behind text only)
       * CUTLINE (ON by default; #FF00FF 160x90mm R2mm rounded contour)
       * _GUIDES (OFF by default; 3mm bleed, 160x90mm trim, 4mm safe area)
   - Outputs:
       * RM2027_AcrylicBrick_160x90mm_300dpi.psd
       * RM2027_AcrylicBrick_160x90mm_Preview_FullBlack.png
       * RM2027_AcrylicBrick_160x90mm_Preview_ClearFloating.png
       * RM2027_AcrylicBrick_160x90mm_Cutline.svg (mm-accurate 166x96mm)
"""

from __future__ import annotations

import argparse
import json
import math
import os
import random
import tempfile
from pathlib import Path
from typing import Sequence

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage

# ---------------------------------------------------------------------------
# Constants & Exact RoboMaster Palette
# ---------------------------------------------------------------------------
DPI = 300
PX_PER_MM = DPI / 25.4  # 11.811023622...

DEFAULT_CN_SLOGAN = "初心高于胜负，成长胜于输赢"
DEFAULT_EN_SLOGAN = "EXPERIENCE AND GROWTH MATTER MORE THAN RESULTS"
DEFAULT_MASK_TEXT = "機甲大師"


def hexc(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def dim(c: tuple[int, int, int], k: float) -> tuple[int, int, int]:
    return (
        max(0, min(255, int(round(c[0] * k)))),
        max(0, min(255, int(round(c[1] * k)))),
        max(0, min(255, int(round(c[2] * k)))),
    )


def mm_to_px(mm: float) -> int:
    return int(round(mm * PX_PER_MM))


BLUE = hexc("3672DE")
WHITE = hexc("F4F4F4")
TEAMB = hexc("1D9CFD")
GREY = hexc("D2D2D2")
GREEN = hexc("12C672")
CLOUD_PALETTE = [BLUE, WHITE, TEAMB, GREY, GREEN]

INVALID_TOKENS = {"", "-", "--", "—", "无", "無", "暂无", "none", "null", "n/a", "tbd"}


# ---------------------------------------------------------------------------
# Font & Data Loading (Mirrors gen_rm2027_wordcloud_4k.py exactly)
# ---------------------------------------------------------------------------
def _first_existing(candidates: Sequence[str | Path]) -> Path:
    for p in candidates:
        path = Path(os.path.expandvars(str(p)))
        if path.exists():
            return path
    raise FileNotFoundError(f"None of the candidate fonts exist: {candidates}")


def resolve_fonts() -> dict[str, Path]:
    ufont = Path(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Windows\Fonts"))
    cjk = _first_existing([
        "C:/Windows/Fonts/HarmonyOS_Sans_SC_Bold.ttf",
        ufont / "HarmonyOS_Sans_SC_Bold.ttf",
        "C:/Windows/Fonts/msyhbd.ttc",
    ])
    mono_b = _first_existing([
        "C:/Windows/Fonts/JetBrainsMono-Bold.ttf",
        ufont / "JetBrainsMono-Bold.ttf",
        "C:/Windows/Fonts/JetBrainsMono-ExtraBold.ttf",
        ufont / "JetBrainsMono-ExtraBold.ttf",
        "C:/Windows/Fonts/consolab.ttf",
    ])
    mask_font = _first_existing([
        "C:/Windows/Fonts/NotoSansSC-VF.ttf",
        "C:/Windows/Fonts/SourceHanSansTC-Heavy.otf",
        "C:/Windows/Fonts/NotoSansTC-Black.ttf",
        "C:/Windows/Fonts/msjhbd.ttc",
        str(cjk),
    ])
    return {"cjk": cjk, "mono_b": mono_b, "mask": mask_font}


def _clean_token(val: object) -> str:
    if not isinstance(val, str):
        return ""
    s = " ".join(val.replace("\u3000", " ").split()).strip()
    if s.lower() in INVALID_TOKENS:
        return ""
    return s


def load_team_words(teams_json: Path) -> tuple[list[str], dict[str, int]]:
    raw = json.loads(teams_json.read_text(encoding="utf-8"))
    if isinstance(raw, list):
        records = raw
    elif isinstance(raw, dict):
        records = (
            raw.get("teams")
            or raw.get("data")
            or raw.get("entries")
            or raw.get("items")
            or []
        )
    else:
        raise ValueError(f"Unsupported JSON root type in {teams_json}: {type(raw)}")

    team_names: list[str] = []
    school_names: list[str] = []
    seen_pairs: set[tuple[str, str]] = set()

    for rec in records:
        if isinstance(rec, str):
            tok = _clean_token(rec)
            if tok:
                team_names.append(tok)
            continue
        if not isinstance(rec, dict):
            continue
        team = _clean_token(
            rec.get("team")
            or rec.get("team_name")
            or rec.get("teamName")
            or rec.get("name")
            or ""
        )
        school = _clean_token(
            rec.get("school")
            or rec.get("school_name")
            or rec.get("schoolName")
            or rec.get("university")
            or rec.get("college")
            or ""
        )
        pair = (school, team)
        if pair == ("", "") or pair in seen_pairs:
            continue
        seen_pairs.add(pair)
        if team:
            team_names.append(team)
        if school:
            school_names.append(school)

    uniq_teams = list(dict.fromkeys(team_names))
    uniq_schools = list(dict.fromkeys(school_names))
    words = uniq_teams + uniq_schools
    if not words:
        raise ValueError(f"No valid team or school names found in {teams_json}")

    stats = {
        "records": len(seen_pairs) if seen_pairs else len(uniq_teams),
        "unique_teams": len(uniq_teams),
        "unique_schools": len(uniq_schools),
        "total_tokens": len(words),
    }
    return words, stats


class DeckSampler:
    """Shuffled-deck sampler guaranteeing even coverage without adjacent repeats."""

    def __init__(self, items: Sequence[str], rng: random.Random):
        self._items = list(items)
        self._rng = rng
        self._deck: list[str] = []
        self._last: str | None = None

    def next(self) -> str:
        if not self._deck:
            self._deck = self._items.copy()
            self._rng.shuffle(self._deck)
            if len(self._deck) > 1 and self._deck[-1] == self._last:
                self._deck[0], self._deck[-1] = self._deck[-1], self._deck[0]
        choice = self._deck.pop()
        self._last = choice
        return choice


# ---------------------------------------------------------------------------
# Shared Typography & Hollow-Mask Engine
# ---------------------------------------------------------------------------
def build_mask(
    text: str,
    font_path: Path,
    w: int,
    h: int,
    font_size: int,
    cy: int,
    tracking: int,
    dilate: int = 0,
) -> tuple[np.ndarray, tuple[int, int], tuple[int, int, int, int]]:
    """Render centered hollow-text boolean mask and return (mask, (y_min, y_max), bbox)."""
    f = ImageFont.truetype(str(font_path), font_size)
    if "VF" in font_path.name.upper():
        for var_name in ("Black", "Heavy", "ExtraBold", "Bold"):
            try:
                f.set_variation_by_name(var_name)
                break
            except Exception:
                continue
    elif font_path.name.lower() == "msjhbd.ttc" and dilate == 0:
        dilate = max(3, int(round(9 * (font_size / 820.0))) | 1)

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

    if dilate >= 3:
        m = m.filter(ImageFilter.MaxFilter(dilate if dilate % 2 == 1 else dilate + 1))

    arr = np.array(m) > 127
    ys = np.where(arr.any(axis=1))[0]
    xs = np.where(arr.any(axis=0))[0]
    if len(ys) and len(xs):
        band = (int(ys.min()), int(ys.max()))
        bbox = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
    else:
        band = (0, h - 1)
        bbox = (0, 0, w - 1, h - 1)
    return arr, band, bbox


def draw_dashed_rect(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    color: tuple[int, int, int, int],
    width: int = 2,
    dash: int = 16,
    gap: int = 10,
) -> None:
    """Draw a crisp dashed rectangle on an RGBA ImageDraw canvas."""
    x0, y0, x1, y1 = box
    # Top & bottom
    x = x0
    while x < x1:
        nx = min(x + dash, x1)
        draw.line([(x, y0), (nx, y0)], fill=color, width=width)
        draw.line([(x, y1), (nx, y1)], fill=color, width=width)
        x += dash + gap
    # Left & right
    y = y0
    while y < y1:
        ny = min(y + dash, y1)
        draw.line([(x0, y), (x0, ny)], fill=color, width=width)
        draw.line([(x1, y), (x1, ny)], fill=color, width=width)
        y += dash + gap


def render_word_cloud_layer(
    words: Sequence[str],
    fonts: dict[str, Path],
    w: int,
    h: int,
    mask: np.ndarray,
    band: tuple[int, int],
    cloud_y_start: int,
    sizes_outer: Sequence[int],
    sizes_band: Sequence[int],
    brightness_range: tuple[float, float],
    gap_range: tuple[int, int],
    x_bleed: int,
    band_pad: int,
    seed: int,
) -> tuple[Image.Image, int]:
    """Render dense multi-row word cloud with per-character negative-space knockout."""
    rng = random.Random(seed)
    sampler = DeckSampler(words, rng)

    cloud_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dc = ImageDraw.Draw(cloud_layer)

    font_cache = {
        s: ImageFont.truetype(str(fonts["cjk"]), s)
        for s in set(sizes_outer) | set(sizes_band)
    }

    y = cloud_y_start
    gap_lo, gap_hi = gap_range
    b_lo, b_hi = brightness_range
    placed_words = 0

    while y < h:
        in_band = (band[0] - band_pad) <= y <= (band[1] + band_pad)
        s = rng.choice(sizes_band if in_band else sizes_outer)
        f = font_cache[s]
        cy = int(min(h - 1, y + s * 0.58))
        x = -rng.uniform(0, x_bleed)

        while x < w + x_bleed * 0.35:
            word = sampler.next()
            placed_words += 1
            rgb = dim(rng.choice(CLOUD_PALETTE), rng.uniform(b_lo, b_hi))
            rgba = rgb + (255,)
            cx = x
            for ch in word:
                cw = f.getlength(ch)
                if -cw <= cx < w:
                    px = int(min(w - 1, max(0, cx + cw * 0.5)))
                    if not mask[cy, px]:
                        dc.text((cx, y), ch, font=f, fill=rgba)
                cx += cw
            x = cx + rng.randrange(gap_lo, gap_hi)

        y += int(round(s * (1.01 if in_band else 1.03)))

    return cloud_layer, placed_words


# ---------------------------------------------------------------------------
# Product 1: Mousepad / Deskmat 900x400mm (10866 x 4961 px @ 300 DPI)
# ---------------------------------------------------------------------------
def generate_mousepad(
    words: Sequence[str],
    fonts: dict[str, Path],
    out_dir: Path,
    seed: int = 2027,
) -> dict[str, object]:
    out_dir.mkdir(parents=True, exist_ok=True)

    # Exact canvas dimensions: 920 x 420 mm @ 300 DPI
    w, h = 10866, 4961
    bleed_px = mm_to_px(10.0)   # 118 px (10 mm bleed)
    safe_px = mm_to_px(30.0)    # 354 px (10 mm bleed + 20 mm stitched-edge margin)

    # Ultra-wide 2.25:1 layout tuned natively for 900x400mm deskmat:
    # - Top CN + EN slogan sits well inside the 30mm safe zone (y >= 354 px)
    # - Word cloud starts at y=1160 and flows cleanly to left/right/bottom bleed edges
    # - Hollow `機甲大師` sits centered horizontally & balanced inside safe cloud band
    cn_size = 264  # ~22.4 mm tall on fabric
    en_size = 100  # ~8.5 mm tall on fabric
    cn_y = 490     # 41.5 mm from outer edge (11.5 mm inside safe zone!)
    en_y = 852     # 72.1 mm from outer edge

    cloud_y_start = 1150

    mask_size = 1860  # ~157.5 mm tall iconic hollow glyphs
    mask_cy = 2905    # centered cleanly between cloud_y_start(1150) and safe bottom(4607)
    mask_track = 135  # generous letter-spacing for 900mm ultra-wide proportion

    mask, band, mask_bbox = build_mask(
        DEFAULT_MASK_TEXT,
        fonts["mask"],
        w,
        h,
        font_size=mask_size,
        cy=mask_cy,
        tracking=mask_track,
    )

    # Verify mask stays well inside 30mm safe area
    assert mask_bbox[0] >= safe_px + 200, f"Mask left {mask_bbox[0]} too close to safe {safe_px}"
    assert mask_bbox[2] <= w - safe_px - 200, f"Mask right {mask_bbox[2]} too close to safe"
    assert mask_bbox[1] >= cloud_y_start + 300, f"Mask top {mask_bbox[1]} too close to cloud top"
    assert mask_bbox[3] <= h - safe_px - 300, f"Mask bottom {mask_bbox[3]} too close to safe bottom"

    # Cloth sublimation calibrated sizes (~4.2mm to 7.6mm physical height) & lifted brightness (0.58..0.96)
    sizes_outer = (52, 58, 64, 72, 80, 90)
    sizes_band = (48, 52, 56, 60, 66)

    print("[mousepad] Rendering 10866x4961 word cloud natively at 300 DPI...")
    cloud_layer, placed = render_word_cloud_layer(
        words=words,
        fonts=fonts,
        w=w,
        h=h,
        mask=mask,
        band=band,
        cloud_y_start=cloud_y_start,
        sizes_outer=sizes_outer,
        sizes_band=sizes_band,
        brightness_range=(0.58, 0.96),
        gap_range=(28, 66),
        x_bleed=340,
        band_pad=48,
        seed=seed,
    )

    # Composite onto pure #000000 black background + crisp top slogans
    comp = Image.new("RGBA", (w, h), (0, 0, 0, 255))
    comp = Image.alpha_composite(comp, cloud_layer)
    d = ImageDraw.Draw(comp)

    f_cn = ImageFont.truetype(str(fonts["cjk"]), cn_size)
    cn_w = f_cn.getlength(DEFAULT_CN_SLOGAN)
    cn_x = (w - cn_w) / 2.0
    d.text((cn_x, cn_y), DEFAULT_CN_SLOGAN, font=f_cn, fill=WHITE + (255,))

    f_en = ImageFont.truetype(str(fonts["mono_b"]), en_size)
    en_w = f_en.getlength(DEFAULT_EN_SLOGAN)
    en_x = (w - en_w) / 2.0
    # Slightly lifted grey (0.85) so English subtitle prints crisply on black sublimation cloth
    d.text((en_x, en_y), DEFAULT_EN_SLOGAN, font=f_en, fill=dim(GREY, 0.85) + (255,))

    # Verify slogans stay safely inside 30mm safe area
    assert cn_x >= safe_px and (cn_x + cn_w) <= (w - safe_px)
    assert en_x >= safe_px and (en_x + en_w) <= (w - safe_px)
    assert cn_y >= safe_px

    print_rgb = comp.convert("RGB")
    print_path = out_dir / "RM2027_Mousepad_900x400mm_300dpi_Print.png"
    print("[mousepad] Saving factory print PNG (300 DPI metadata)...")
    print_rgb.save(print_path, format="PNG", dpi=(DPI, DPI), compress_level=6)

    # Build 2400px-wide visual proof with Bleed / Trim / Stitched-Edge Safe Guides
    proof_w = 2400
    proof_h = int(round(proof_w * h / w))  # 1096 px
    proof_scale = proof_w / w

    proof = print_rgb.resize((proof_w, proof_h), Image.Resampling.LANCZOS).convert("RGBA")
    overlay = Image.new("RGBA", (proof_w, proof_h), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)

    b_s = int(round(bleed_px * proof_scale))  # ~26 px
    s_s = int(round(safe_px * proof_scale))   # ~78 px

    # Semi-transparent red tint over 10mm bleed strip
    bleed_tint = (255, 45, 85, 58)
    od.rectangle([0, 0, proof_w - 1, b_s - 1], fill=bleed_tint)
    od.rectangle([0, proof_h - b_s, proof_w - 1, proof_h - 1], fill=bleed_tint)
    od.rectangle([0, b_s, b_s - 1, proof_h - b_s - 1], fill=bleed_tint)
    od.rectangle([proof_w - b_s, b_s, proof_w - 1, proof_h - b_s - 1], fill=bleed_tint)

    # Subtle amber tint over 20mm stitched-edge margin (between trim & safe)
    stitch_tint = (255, 195, 0, 26)
    od.rectangle([b_s, b_s, proof_w - b_s - 1, s_s - 1], fill=stitch_tint)
    od.rectangle([b_s, proof_h - s_s, proof_w - b_s - 1, proof_h - b_s - 1], fill=stitch_tint)
    od.rectangle([b_s, s_s, s_s - 1, proof_h - s_s - 1], fill=stitch_tint)
    od.rectangle([proof_w - s_s, s_s, proof_w - b_s - 1, proof_h - s_s - 1], fill=stitch_tint)

    # Outer Bleed Border (920x420mm)
    od.rectangle([0, 0, proof_w - 1, proof_h - 1], outline=(255, 80, 100, 220), width=2)
    # Trim Cut Line (900x400mm) - Solid Magenta/Red
    od.rectangle([b_s, b_s, proof_w - 1 - b_s, proof_h - 1 - b_s], outline=(255, 0, 255, 255), width=3)
    # Safe Stitched-Edge Line (860x360mm) - Dashed Cyan
    draw_dashed_rect(
        od,
        (s_s, s_s, proof_w - 1 - s_s, proof_h - 1 - s_s),
        color=(0, 235, 255, 240),
        width=2,
        dash=14,
        gap=8,
    )

    # Clean top-left legend badge (placed in black margin, clear of slogans)
    f_leg = ImageFont.truetype(str(fonts["mono_b"]), 15)
    legend_lines = [
        "RM2027 MOUSEPAD PROOF | 920x420mm (10866x4961px @ 300 DPI)",
        "RED TINT / OUTER : 10mm Bleed (920x420mm)",
        "MAGENTA SOLID    : 900x400mm Trim Edge",
        "CYAN DASHED      : 860x360mm Safe Area (20mm Stitch Margin)",
    ]
    badge_x, badge_y = s_s + 14, s_s + 10
    badge_w, badge_h = 568, 92
    od.rounded_rectangle(
        [badge_x, badge_y, badge_x + badge_w, badge_y + badge_h],
        radius=8,
        fill=(12, 16, 22, 220),
        outline=(90, 120, 160, 200),
        width=1,
    )
    leg_colors = [
        (244, 244, 244, 255),
        (255, 110, 130, 255),
        (255, 80, 255, 255),
        (0, 235, 255, 255),
    ]
    for idx, (line, col) in enumerate(zip(legend_lines, leg_colors)):
        od.text((badge_x + 12, badge_y + 8 + idx * 20), line, font=f_leg, fill=col)

    proof_out = Image.alpha_composite(proof, overlay).convert("RGB")
    proof_path = out_dir / "RM2027_Mousepad_900x400mm_Proof_WithGuides.png"
    proof_out.save(proof_path, format="PNG", dpi=(DPI, DPI), optimize=True)

    print(
        f"[mousepad] Done! Print={print_path.name} ({w}x{h} @ {DPI}DPI, "
        f"{print_path.stat().st_size / (1024*1024):.2f} MB), placed_words={placed}, "
        f"mask_bbox={mask_bbox}"
    )
    return {
        "print_path": str(print_path),
        "proof_path": str(proof_path),
        "size": (w, h),
        "placed_words": placed,
        "mask_bbox": mask_bbox,
    }


# ---------------------------------------------------------------------------
# Product 2: Acrylic Brick / Standee 160x90mm (1961 x 1134 px @ 300 DPI)
# ---------------------------------------------------------------------------
def build_rounded_rect_mask(
    w: int, h: int, box: tuple[float, float, float, float], radius: float
) -> np.ndarray:
    """Return boolean mask of a rounded rectangle using 4x supersampling for crisp edges."""
    ss = 4
    m = Image.new("L", (w * ss, h * ss), 0)
    d = ImageDraw.Draw(m)
    sbox = [c * ss for c in box]
    d.rounded_rectangle(sbox, radius=radius * ss, fill=255)
    m = m.resize((w, h), Image.Resampling.BILINEAR)
    return np.array(m) >= 128


def build_white_ink_text_only(
    art_rgba: Image.Image, trim_inset_mask: np.ndarray
) -> Image.Image:
    """
    Build selective WHITE_INK_TextOnly strictly behind colored text/word-cloud pixels:
    - Choked / inward-trapped so ZERO white fringe leaks outside colored glyphs on clear acrylic
    - Preserves fine CJK strokes (uses alpha core + distance-aware erosion on thicker slogan strokes)
    - Clipped strictly inside the 160x90mm R2mm trim inset by 2px so white ink never peels at laser edge
    - Guarantees hollow `機甲大師` and all empty background pixels remain 100% transparent (alpha=0)
    """
    arr = np.array(art_rgba, dtype=np.uint8)
    alpha = arr[:, :, 3]

    # Core opaque ink mask (excludes semi-transparent anti-aliased outer halo completely)
    opaque_core = alpha >= 195

    # Measure stroke half-width via Euclidean distance transform on solid glyph pixels
    dist = ndimage.distance_transform_edt(alpha >= 128)

    # For thick strokes (e.g., CN/EN slogans where dist > 1.8px), apply full 1px inward choke;
    # for thin word-cloud CJK strokes (~2px wide), keep only the strict high-alpha core (alpha >= 210)
    # eroded slightly where neighbors are background so white NEVER protrudes past colored ink.
    thick_choked = ndimage.binary_erosion(alpha >= 160, structure=np.ones((3, 3), dtype=bool))
    fine_core = (alpha >= 215) & (dist >= 0.95)

    white_bool = (thick_choked | fine_core) & opaque_core & trim_inset_mask

    h, w = alpha.shape
    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[white_bool, 0] = 255
    out[white_bool, 1] = 255
    out[white_bool, 2] = 255
    out[white_bool, 3] = 255
    return Image.fromarray(out, mode="RGBA")


def build_clear_floating_preview(
    art_rgba: Image.Image,
    white_text_rgba: Image.Image,
    w: int,
    h: int,
    trim_box: tuple[int, int, int, int],
    radius_px: int,
) -> Image.Image:
    """
    Compose a studio visual preview of Clear Transparent Floating-Text Acrylic Brick:
    - Refined studio-slate architectural checkerboard + soft acrylic glass sheen gradient
    - Shows the 160x90mm R2mm crystal-clear glass brick edge highlight & floating UV white+color text
    - Makes the crystal-clear see-through `機甲大師` hollow knockout unmistakable
    """
    yy, xx = np.mgrid[0:h, 0:w]
    tile = 28
    checker = ((xx // tile) + (yy // tile)) % 2

    # Soft cool studio-slate checkerboard so bright white + colored floating ink & hollow areas both read clearly
    base = np.zeros((h, w, 3), dtype=np.float32)
    base[checker == 0] = (54.0, 62.0, 74.0)
    base[checker == 1] = (40.0, 47.0, 58.0)

    # Subtle diagonal ambient studio light sweep across the clear glass block
    diag = (xx / float(w)) * 0.65 + (yy / float(h)) * 0.35
    sheen = 18.0 * np.exp(-((diag - 0.38) ** 2) / 0.045) + 10.0 * np.exp(-((diag - 0.72) ** 2) / 0.02)
    trim_mask = build_rounded_rect_mask(w, h, trim_box, radius_px)

    # Inside the acrylic block: slightly brighter optical glass tint + subtle diagonal reflection
    glass = base.copy()
    glass[:, :, 0] += np.where(trim_mask, sheen + 6.0, -10.0)
    glass[:, :, 1] += np.where(trim_mask, sheen + 10.0, -10.0)
    glass[:, :, 2] += np.where(trim_mask, sheen + 16.0, -8.0)
    glass_img = Image.fromarray(np.clip(glass, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")

    # Subtle floating drop-shadow cast through thick acrylic onto the back plane (offset +5, +6 px)
    art_alpha = art_rgba.split()[3]
    shadow_alpha = art_alpha.filter(ImageFilter.GaussianBlur(radius=2.5))
    shadow_alpha = shadow_alpha.point(lambda p: int(p * 0.42))
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    shadow_fill = Image.new("RGBA", (w, h), (4, 8, 14, 255))
    shadow.paste(shadow_fill, (4, 5), shadow_alpha)

    # Mask artwork & white ink strictly to the trimmed 160x90mm R2mm acrylic brick for realistic product preview
    trim_l = Image.fromarray((trim_mask.astype(np.uint8) * 255), mode="L")
    clipped_shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    clipped_shadow.paste(shadow, (0, 0), trim_l)

    clipped_white = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    clipped_white.paste(white_text_rgba, (0, 0), trim_l)

    clipped_art = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    clipped_art.paste(art_rgba, (0, 0), trim_l)

    # Stack: studio glass -> floating depth shadow -> white ink backing -> colored UV art
    comp = Image.alpha_composite(glass_img, clipped_shadow)
    comp = Image.alpha_composite(comp, clipped_white)
    comp = Image.alpha_composite(comp, clipped_art)

    # Crisp glass bevel rim highlight around the 160x90mm R2mm brick edge
    edge = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ed = ImageDraw.Draw(edge)
    x0, y0, x1, y1 = trim_box
    ed.rounded_rectangle([x0, y0, x1, y1], radius=radius_px, outline=(210, 232, 255, 195), width=3)
    ed.rounded_rectangle(
        [x0 + 3, y0 + 3, x1 - 3, y1 - 3],
        radius=max(1, radius_px - 3),
        outline=(255, 255, 255, 70),
        width=2,
    )
    comp = Image.alpha_composite(comp, edge)
    return comp.convert("RGB")


def write_acrylic_cutline_svg(svg_path: Path) -> None:
    """Write mm-accurate 166x96mm SVG with Trim, Safe, and closed #FF00FF R2mm CutContour path."""
    # Exact millimeter coordinates:
    # Canvas / Bleed: 166 x 96 mm (3 mm bleed all around)
    # Trim: 160 x 90 mm -> x=3..163, y=3..93, corner radius R=2mm
    # Safe: 152 x 82 mm -> x=7..159, y=7..89 (4 mm inside trim)
    svg = """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg"
     width="166mm" height="96mm" viewBox="0 0 166 96"
     version="1.1">
  <title>RM2027 Acrylic Brick 160x90mm Cutline (166x96mm with 3mm Bleed, R2mm)</title>
  <desc>Factory die-cut &amp; UV print registration dieline. CutContour is #FF00FF 160x90mm R2mm closed path.</desc>

  <!-- Outer Bleed Reference: 166 x 96 mm (3 mm bleed on all 4 sides) -->
  <g id="Bleed_166x96mm" fill="none" stroke="#888888" stroke-width="0.2" stroke-dasharray="1.5 1.0">
    <rect x="0" y="0" width="166" height="96" />
  </g>

  <!-- Finished Trim Reference: 160 x 90 mm -->
  <g id="Trim_160x90mm" fill="none" stroke="#00AEEF" stroke-width="0.2" stroke-dasharray="2.0 1.0">
    <rect x="3" y="3" width="160" height="90" />
  </g>

  <!-- Safe Area Reference: 152 x 82 mm (4 mm inside finished trim) -->
  <g id="Safe_152x82mm" fill="none" stroke="#00C853" stroke-width="0.2" stroke-dasharray="1.5 1.5">
    <rect x="7" y="7" width="152" height="82" />
  </g>

  <!-- Laser / CNC CutContour: 160 x 90 mm Rounded Rectangle (R=2mm), 100% Magenta #FF00FF -->
  <g id="CutContour" fill="none" stroke="#FF00FF" stroke-width="0.25" stroke-linejoin="round">
    <path id="CutContour_R2mm"
          d="M 5 3 H 161 A 2 2 0 0 1 163 5 V 91 A 2 2 0 0 1 161 93 H 5 A 2 2 0 0 1 3 91 V 5 A 2 2 0 0 1 5 3 Z" />
  </g>
</svg>
"""
    svg_path.write_text(svg, encoding="utf-8")


def build_acrylic_psd_via_photoshop(
    layer_specs: list[tuple[str, Image.Image, bool]],
    psd_path: Path,
    w: int,
    h: int,
) -> None:
    """
    Assemble multi-layer 300 DPI RGB PSD in Adobe Photoshop 2025 via COM.
    layer_specs is ordered bottom-to-top: [(name, PIL.Image RGBA, visible), ...].
    Guarantees pixel-exact (0, 0) registration via bounds-delta translation.
    """
    import win32com.client  # type: ignore

    psd_path = psd_path.resolve()
    psd_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="rm2027_acrylic_psd_") as tmpdir:
        tmp = Path(tmpdir)
        js_entries: list[str] = []
        for idx, (name, img, visible) in enumerate(layer_specs):
            png_file = tmp / f"{idx:02d}_{name}.png"
            img.convert("RGBA").save(png_file, format="PNG", dpi=(DPI, DPI))
            p_js = str(png_file).replace("\\", "/")
            vis_js = "true" if visible else "false"
            js_entries.append(f'    {{name: "{name}", path: "{p_js}", visible: {vis_js}}}')

        psd_js = str(psd_path).replace("\\", "/")
        items_js = ",\n".join(js_entries)

        jsx = f"""
var origDialogs = app.displayDialogs;
var origRuler = app.preferences.rulerUnits;
app.displayDialogs = DialogModes.NO;
app.preferences.rulerUnits = Units.PIXELS;
try {{
    var doc = app.documents.add({w}, {h}, {DPI}, "RM2027_AcrylicBrick_160x90mm_300dpi", NewDocumentMode.RGB, DocumentFill.TRANSPARENT);
    var placeholder = doc.artLayers[0];
    placeholder.name = "__placeholder__";

    var specs = [
{items_js}
    ];

    for (var i = 0; i < specs.length; i++) {{
        var f = new File(specs[i].path);
        var src = app.open(f);
        var sb = src.activeLayer.bounds;
        var srcL = sb[0].as("px");
        var srcT = sb[1].as("px");
        var dup = src.activeLayer.duplicate(doc, ElementPlacement.PLACEATBEGINNING);
        src.close(SaveOptions.DONOTSAVECHANGES);
        app.activeDocument = doc;
        dup.name = specs[i].name;
        var db = dup.bounds;
        var dx = srcL - db[0].as("px");
        var dy = srcT - db[1].as("px");
        if (Math.abs(dx) > 0.001 || Math.abs(dy) > 0.001) {{
            dup.translate(dx, dy);
        }}
    }}

    placeholder.remove();

    // Select a visible layer first so hiding top/other layers won't be overridden by activeLayer auto-show
    doc.activeLayer = doc.artLayers.getByName("ART_WordCloud_And_Slogans");
    for (var j = 0; j < specs.length; j++) {{
        doc.artLayers.getByName(specs[j].name).visible = specs[j].visible;
    }}

    var opts = new PhotoshopSaveOptions();
    opts.layers = true;
    opts.embedColorProfile = true;
    opts.alphaChannels = true;
    opts.annotations = false;
    opts.spotColors = false;
    doc.saveAs(new File("{psd_js}"), opts, true, Extension.LOWERCASE);
    doc.close(SaveOptions.DONOTSAVECHANGES);
}} finally {{
    app.preferences.rulerUnits = origRuler;
    app.displayDialogs = origDialogs;
}}
"""
        launched_by_us = False
        try:
            ps = win32com.client.GetActiveObject("Photoshop.Application")
        except Exception:
            ps = win32com.client.Dispatch("Photoshop.Application")
            launched_by_us = True
        try:
            ps.DoJavaScript(jsx)
        finally:
            if launched_by_us:
                try:
                    ps.Quit()
                except Exception:
                    pass

    if not psd_path.exists() or psd_path.stat().st_size == 0:
        raise RuntimeError(f"Photoshop failed to write PSD: {psd_path}")


def generate_acrylic_brick(
    words: Sequence[str],
    fonts: dict[str, Path],
    out_dir: Path,
    seed: int = 2027,
) -> dict[str, object]:
    out_dir.mkdir(parents=True, exist_ok=True)

    # Exact canvas: 166 x 96 mm @ 300 DPI = 1961 x 1134 px
    w, h = 1961, 1134
    bleed_px = mm_to_px(3.0)   # 35 px (3 mm bleed)
    safe_px = mm_to_px(7.0)    # 83 px (3 mm bleed + 4 mm safe inside trim)
    radius_px = mm_to_px(2.0)  # 24 px (R2mm rounded corner)

    # Exact 160x90mm trim box centered on canvas (1890 x 1063 px)
    trim_w = mm_to_px(160.0)   # 1890 px
    trim_h = mm_to_px(90.0)    # 1063 px
    tx0 = (w - trim_w) // 2    # 35
    ty0 = (h - trim_h) // 2    # 35
    tx1 = tx0 + trim_w         # 1925
    ty1 = ty0 + trim_h         # 1098
    trim_box = (tx0, ty0, tx1, ty1)

    # 16:9 native scaling inside trim box (with word cloud extending into all 3mm bleed edges)
    scale = trim_w / 3840.0  # 0.4921875

    cn_size = int(round(118 * scale))   # 58 px (~4.9 mm)
    en_size = int(round(46 * scale))    # 23 px (~1.95 mm)
    cn_y = ty0 + int(round(162 * scale))  # 115 px (safely below safe line y=83!)
    en_y = ty0 + int(round(338 * scale))  # 201 px

    cloud_y_start = ty0 + int(round(500 * scale))  # 281 px

    mask_size = int(round(820 * scale))   # 404 px (~34.2 mm tall)
    mask_cy = ty0 + int(round(1305 * scale))  # 677 px
    mask_track = int(round(26 * scale))   # 13 px

    mask, band, mask_bbox = build_mask(
        DEFAULT_MASK_TEXT,
        fonts["mask"],
        w,
        h,
        font_size=mask_size,
        cy=mask_cy,
        tracking=mask_track,
    )

    # Verify hollow `機甲大師` sits comfortably inside the 4mm safe area
    assert mask_bbox[0] >= safe_px + 30
    assert mask_bbox[2] <= w - safe_px - 30
    assert mask_bbox[1] >= cloud_y_start + 60
    assert mask_bbox[3] <= h - safe_px - 60

    # UV acrylic tuned sizes (crisp at 160x90mm close viewing + reliable white ink registration)
    sizes_outer = (15, 17, 19, 21, 24)
    sizes_band = (13, 14, 15, 16, 17)

    print("[acrylic] Rendering 1961x1134 word cloud + slogans natively at 300 DPI...")
    cloud_layer, placed = render_word_cloud_layer(
        words=words,
        fonts=fonts,
        w=w,
        h=h,
        mask=mask,
        band=band,
        cloud_y_start=cloud_y_start,
        sizes_outer=sizes_outer,
        sizes_band=sizes_band,
        brightness_range=(0.56, 0.96),
        gap_range=(7, 17),
        x_bleed=75,
        band_pad=12,
        seed=seed,
    )

    # ART_WordCloud_And_Slogans: transparent RGBA with colored word cloud + slogans & hollow 機甲大師
    art_layer = cloud_layer.copy()
    da = ImageDraw.Draw(art_layer)

    f_cn = ImageFont.truetype(str(fonts["cjk"]), cn_size)
    cn_w = f_cn.getlength(DEFAULT_CN_SLOGAN)
    cn_x = (w - cn_w) / 2.0
    da.text((cn_x, cn_y), DEFAULT_CN_SLOGAN, font=f_cn, fill=WHITE + (255,))

    f_en = ImageFont.truetype(str(fonts["mono_b"]), en_size)
    en_w = f_en.getlength(DEFAULT_EN_SLOGAN)
    en_x = (w - en_w) / 2.0
    da.text((en_x, en_y), DEFAULT_EN_SLOGAN, font=f_en, fill=dim(GREY, 0.82) + (255,))

    assert cn_x >= safe_px and (cn_x + cn_w) <= (w - safe_px)
    assert en_x >= safe_px and (en_x + en_w) <= (w - safe_px)
    assert cn_y >= safe_px

    # BG_Black_Full: solid #000000 full-bleed backing
    bg_black = Image.new("RGBA", (w, h), (0, 0, 0, 255))

    # WHITE_INK_Full: solid #FFFFFF backing covering 160x90mm R2mm trim inset by 2px (~0.17mm)
    inset = 2
    trim_inset_box = (tx0 + inset, ty0 + inset, tx1 - inset, ty1 - inset)
    trim_inset_mask = build_rounded_rect_mask(w, h, trim_inset_box, max(1, radius_px - inset))
    white_full_arr = np.zeros((h, w, 4), dtype=np.uint8)
    white_full_arr[trim_inset_mask] = (255, 255, 255, 255)
    white_full_layer = Image.fromarray(white_full_arr, mode="RGBA")

    # WHITE_INK_TextOnly: selective inward-trapped #FFFFFF strictly behind text/word-cloud pixels
    white_text_layer = build_white_ink_text_only(art_layer, trim_inset_mask)

    # Sanity check: ZERO white ink on transparent background or deep inside hollow `機甲大師` strokes!
    art_alpha_arr = np.array(art_layer)[:, :, 3]
    wt_alpha_arr = np.array(white_text_layer)[:, :, 3]
    leak_pixels = int(np.sum((wt_alpha_arr > 0) & (art_alpha_arr < 180)))
    # Deep interior of `機甲大師` (away from intact border characters whose centers lie outside mask)
    mask_interior = ndimage.binary_erosion(mask, iterations=max(sizes_band))
    mask_interior_white = int(np.sum((wt_alpha_arr > 0) & mask_interior))
    assert leak_pixels == 0, f"White ink fringe leak detected: {leak_pixels} px"
    assert mask_interior_white == 0, f"White ink inside hollow 機甲大師 interior: {mask_interior_white} px"

    # CUTLINE: 100% Magenta #FF00FF 160x90mm rounded-corner R2mm contour stroke
    cutline_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dc_cut = ImageDraw.Draw(cutline_layer)
    dc_cut.rounded_rectangle(
        [tx0, ty0, tx1, ty1],
        radius=radius_px,
        outline=(255, 0, 255, 255),
        width=3,
    )

    # _GUIDES (hidden by default): 3mm bleed, 160x90mm trim, 4mm safe area
    guides_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dg = ImageDraw.Draw(guides_layer)
    # 3mm Bleed outer frame (Red)
    dg.rectangle([0, 0, w - 1, h - 1], outline=(255, 60, 80, 220), width=2)
    # 160x90mm Trim box (Cyan dashed)
    draw_dashed_rect(dg, (tx0, ty0, tx1, ty1), color=(0, 195, 255, 230), width=2, dash=14, gap=8)
    # 4mm Safe Area inside trim = 152x82mm (Green dashed)
    draw_dashed_rect(
        dg,
        (safe_px, safe_px, w - 1 - safe_px, h - 1 - safe_px),
        color=(0, 230, 118, 230),
        width=2,
        dash=12,
        gap=8,
    )
    f_g = ImageFont.truetype(str(fonts["mono_b"]), 16)
    dg.text(
        (safe_px + 10, safe_px + 6),
        "BLEED: 166x96mm (3mm) | TRIM: 160x90mm (R2mm) | SAFE: 152x82mm (4mm)",
        font=f_g,
        fill=(0, 230, 118, 240),
    )

    # 1. Save Full-Black Preview / Print-Ready PNG (1961x1134 @ 300 DPI, NO guides)
    full_black_rgb = Image.alpha_composite(bg_black, art_layer).convert("RGB")
    full_black_path = out_dir / "RM2027_AcrylicBrick_160x90mm_Preview_FullBlack.png"
    full_black_rgb.save(full_black_path, format="PNG", dpi=(DPI, DPI), optimize=True)

    # 2. Save Clear-Floating Visual Preview PNG (1961x1134 @ 300 DPI)
    clear_preview_rgb = build_clear_floating_preview(
        art_layer, white_text_layer, w, h, trim_box, radius_px
    )
    clear_preview_path = out_dir / "RM2027_AcrylicBrick_160x90mm_Preview_ClearFloating.png"
    clear_preview_rgb.save(clear_preview_path, format="PNG", dpi=(DPI, DPI), optimize=True)

    # 3. Save mm-accurate Cutline SVG (166x96mm)
    svg_path = out_dir / "RM2027_AcrylicBrick_160x90mm_Cutline.svg"
    write_acrylic_cutline_svg(svg_path)

    # 4. Assemble Layered PSD in Adobe Photoshop 2025 via COM
    # Bottom-to-top layer order:
    #   WHITE_INK_Full (OFF) -> WHITE_INK_TextOnly (OFF) -> BG_Black_Full (ON)
    #   -> ART_WordCloud_And_Slogans (ON) -> CUTLINE (ON) -> _GUIDES (OFF)
    psd_path = out_dir / "RM2027_AcrylicBrick_160x90mm_300dpi.psd"
    layer_specs = [
        ("WHITE_INK_Full", white_full_layer, False),
        ("WHITE_INK_TextOnly", white_text_layer, False),
        ("BG_Black_Full", bg_black, True),
        ("ART_WordCloud_And_Slogans", art_layer, True),
        ("CUTLINE", cutline_layer, True),
        ("_GUIDES", guides_layer, False),
    ]
    print("[acrylic] Assembling 6-layer 300 DPI PSD in Photoshop 2025 via COM...")
    build_acrylic_psd_via_photoshop(layer_specs, psd_path, w, h)

    print(
        f"[acrylic] Done! PSD={psd_path.name} ({psd_path.stat().st_size / (1024*1024):.2f} MB), "
        f"placed_words={placed}, white_text_px={int(np.sum(wt_alpha_arr > 0))}, "
        f"leak_px={leak_pixels}, mask_bbox={mask_bbox}"
    )
    return {
        "psd_path": str(psd_path),
        "full_black_path": str(full_black_path),
        "clear_preview_path": str(clear_preview_path),
        "svg_path": str(svg_path),
        "size": (w, h),
        "placed_words": placed,
        "white_text_px": int(np.sum(wt_alpha_arr > 0)),
        "mask_bbox": mask_bbox,
    }


# ---------------------------------------------------------------------------
# CLI Entry Point
# ---------------------------------------------------------------------------
def parse_args() -> argparse.Namespace:
    here = Path(__file__).resolve().parent
    default_teams = here.parent / "teams_2027.json"
    p = argparse.ArgumentParser(
        description="Generate 300 DPI factory print-ready Mousepad (900x400mm) & Acrylic Brick (160x90mm)."
    )
    p.add_argument("--teams", type=Path, default=default_teams, help="Path to teams_2027.json")
    p.add_argument("--out-root", type=Path, default=here, help="Output root directory (default: print_ready/)")
    p.add_argument(
        "--product",
        choices=("all", "mousepad", "acrylic"),
        default="all",
        help="Which merch product(s) to generate (default: all)",
    )
    p.add_argument("--seed", type=int, default=2027, help="Deterministic RNG seed (default: 2027)")
    return p.parse_args()


def main() -> None:
    args = parse_args()
    fonts = resolve_fonts()
    words, stats = load_team_words(args.teams)
    print(
        f"[info] Loaded {stats['records']} team entries "
        f"({stats['unique_teams']} teams, {stats['unique_schools']} schools, "
        f"{stats['total_tokens']} tokens) from {args.teams}"
    )
    print(f"[info] Fonts: CJK={fonts['cjk'].name}, MONO={fonts['mono_b'].name}, MASK={fonts['mask'].name}")

    out_root = args.out_root.resolve()
    if args.product in ("all", "mousepad"):
        generate_mousepad(words, fonts, out_root / "mousepad_900x400", seed=args.seed)
    if args.product in ("all", "acrylic"):
        generate_acrylic_brick(words, fonts, out_root / "acrylic_brick_160x90", seed=args.seed)


if __name__ == "__main__":
    main()
