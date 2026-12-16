#!/usr/bin/env python3
"""
RoboMaster 2027 900x400mm Mousepad 300 DPI Factory Print Exporter (24-Font Selector).

Reads `fonts_24_manifest.json` and `teams_2027.json`, then natively renders ANY
selected font (`--font-id 01..24`) at full factory 300 DPI resolution:
  - Canvas : 10866 x 4961 px @ 300 DPI (920 x 420 mm = 900x400 mm trim + 10 mm bleed)
  - Safe   : 30 mm (354 px) stitched-edge margin from outer bleed edge
  - Words  : Bumped-up (+28%) cloth-calibrated team/school word cloud:
               sizes_outer = (68, 76, 84, 94, 106, 118)
               sizes_band  = (62, 68, 74, 80, 88)
  - Palette: Exact 5-color RM 2027 palette [#3672DE, #F4F4F4, #1D9CFD, #D2D2D2, #12C672]
             with cloth-sublimation lifted brightness (0.58..0.96)
  - Outputs:
      1. RM2027_Mousepad_900x400mm_300dpi_<slug>_Print.png  (10866x4961 @ 300 DPI)
      2. RM2027_Mousepad_900x400mm_<slug>_Proof_WithGuides.png (2400x1096 proof w/ guides)

Examples:
  python render_mousepad_by_font.py --list
  python render_mousepad_by_font.py --font-id 04
  python render_mousepad_by_font.py --font-id 04,18 --out-dir ./my_picks
"""

from __future__ import annotations

import argparse
import json
import math
import os
import random
import sys
import time
from pathlib import Path
from typing import Sequence

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

# ---------------------------------------------------------------------------
# Constants & Exact RoboMaster 2027 Palette
# ---------------------------------------------------------------------------
DPI = 300
PX_PER_MM = DPI / 25.4  # 11.811023622...

PRINT_W = 10866  # 920 mm @ 300 DPI (900 mm trim + 10 mm bleed per side)
PRINT_H = 4961   # 420 mm @ 300 DPI (400 mm trim + 10 mm bleed per side)

PREVIEW_W = 3840
PREVIEW_H = 1753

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

# Visual-QA calibrated dilation radii at 3840w reference (automatically scaled by canvas_w / 3840).
# Preserves crisp hollow legibility against the +28% larger team/school word cloud on cloth.
QA_DILATE_3840: dict[str, tuple[int, str]] = {
    "01": (0, "disk"),
    "02": (6, "disk"),
    "03": (6, "disk"),
    "04": (2, "disk"),
    "05": (0, "disk"),
    "06": (0, "disk"),
    "07": (6, "disk"),
    "08": (0, "disk"),
    "09": (6, "disk"),
    "10": (8, "disk"),
    "11": (10, "disk"),
    "12": (11, "disk"),
    "13": (10, "square"),  # square kernel preserves chunky 16-bit pixel corners
    "14": (9, "disk"),
    "15": (10, "disk"),
    "16": (12, "disk"),
    "17": (0, "disk"),
    "18": (0, "disk"),
    "19": (9, "disk"),
    "20": (11, "disk"),
    "21": (9, "disk"),
    "22": (8, "disk"),
    "23": (4, "disk"),
    "24": (6, "disk"),
}

# Optional per-font tracking ratio (relative to font_size) tuned during 24-font visual QA.
QA_TRACK_RATIO: dict[str, float] = {
    "01": 0.03,
    "14": 0.19,
}


# ---------------------------------------------------------------------------
# Font & Data Loading
# ---------------------------------------------------------------------------
def _first_existing(candidates: Sequence[str | Path]) -> Path:
    for p in candidates:
        path = Path(os.path.expandvars(str(p)))
        if path.exists():
            return path
    raise FileNotFoundError(f"None of the candidate fonts exist: {candidates}")


def resolve_base_fonts() -> dict[str, Path]:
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
    return {"cjk": cjk, "mono_b": mono_b}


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


def load_manifest(manifest_path: Path) -> list[dict]:
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not isinstance(data, list) or not data:
        raise ValueError(f"Invalid manifest in {manifest_path}")
    return data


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
# Styled Hollow-Mask Engine (Auto-Fit + VF + Shear + Stretch + QA Dilation)
# ---------------------------------------------------------------------------
def _load_mask_font(font_path: Path, font_size: int, ttc_index: int, variation: str | None) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(font_path), font_size, index=ttc_index)
    if variation:
        try:
            f.set_variation_by_name(variation)
        except Exception:
            for fallback in ("Black", "Heavy", "ExtraBold", "Bold"):
                try:
                    f.set_variation_by_name(fallback)
                    break
                except Exception:
                    continue
    return f


def _render_styled_glyph_crop(
    text: str,
    font_path: Path,
    font_size: int,
    ttc_index: int,
    variation: str | None,
    track_ratio: float,
    shear_deg: float,
    stretch_x: float,
) -> Image.Image:
    """Render `text` tightly cropped with optional horizontal stretch and affine slant."""
    f = _load_mask_font(font_path, font_size, ttc_index, variation)
    tracking = int(round(font_size * track_ratio))

    widths = [f.getlength(ch) for ch in text]
    total_w = int(math.ceil(sum(widths) + tracking * max(0, len(text) - 1)))
    pad = max(64, int(round(font_size * 0.45)))

    tmp_w = total_w + pad * 2
    tmp_h = int(round(font_size * 2.2)) + pad * 2
    canvas = Image.new("L", (tmp_w, tmp_h), 0)
    d = ImageDraw.Draw(canvas)

    x = float(pad)
    y = float(pad + font_size * 0.35)
    for ch, cw in zip(text, widths):
        d.text((x, y), ch, font=f, fill=255)
        x += cw + tracking

    bbox = canvas.getbbox()
    if bbox is None:
        raise RuntimeError(f"Font produced empty glyphs for '{text}': {font_path}")
    crop = canvas.crop(bbox)

    if abs(stretch_x - 1.0) > 1e-4:
        new_w = max(1, int(round(crop.width * stretch_x)))
        crop = crop.resize((new_w, crop.height), Image.Resampling.LANCZOS)

    if abs(shear_deg) > 1e-4:
        k = math.tan(math.radians(shear_deg))
        shift = int(math.ceil(abs(k) * crop.height))
        out_w = crop.width + shift
        out_h = crop.height
        # Slant top to the right (classic esports italic forward lean)
        if k > 0:
            coeffs = (1.0, k, -k * out_h, 0.0, 1.0, 0.0)
        else:
            coeffs = (1.0, k, 0.0, 0.0, 1.0, 0.0)
        crop = crop.transform(
            (out_w, out_h),
            Image.Transform.AFFINE,
            coeffs,
            resample=Image.Resampling.BICUBIC,
            fillcolor=0,
        )
        sb = crop.getbbox()
        if sb is not None:
            crop = crop.crop(sb)

    return crop


def build_font_mask(
    entry: dict,
    text: str,
    w: int,
    h: int,
    cy: int,
    dilate_override: int | None = None,
) -> tuple[np.ndarray, tuple[int, int], tuple[int, int, int, int], dict[str, object]]:
    """
    Auto-fit `text` to the mousepad hollow-mask box, apply font transforms & QA dilation,
    and return (bool_mask, (y_min, y_max), (x_min, y_min, x_max, y_max), meta).
    """
    scale = w / float(PREVIEW_W)
    font_path = Path(entry["font_path"])
    if not font_path.exists():
        raise FileNotFoundError(f"Font file not found for #{entry['id']} ({entry['slug']}): {font_path}")

    ttc_index = int(entry.get("ttc_index", 0) or 0)
    variation = entry.get("variation")
    shear_deg = float(entry.get("shear_deg", 0.0) or 0.0)
    stretch_x = float(entry.get("stretch_x", 1.0) or 1.0)
    track_ratio = QA_TRACK_RATIO.get(entry["id"], 0.075)

    # Target hollow span at 3840w: width <= 2925 px, height <= 685 px -> scaled proportionally
    target_max_w = int(round(2925 * scale))
    target_max_h = int(round(685 * scale))

    # Determine QA-calibrated dilation radius scaled to target canvas width
    if dilate_override is not None:
        dilate_r = max(0, int(dilate_override))
        dilate_kernel = QA_DILATE_3840.get(entry["id"], (0, "disk"))[1]
    else:
        base_r, dilate_kernel = QA_DILATE_3840.get(
            entry["id"], (int(entry.get("dilate_px", 0) or 0), "disk")
        )
        dilate_r = int(round(base_r * scale)) if base_r > 0 else 0

    # Reserve dilation padding inside target bounds so dilated strokes stay inside box
    inner_max_w = max(100, target_max_w - 2 * dilate_r)
    inner_max_h = max(100, target_max_h - 2 * dilate_r)

    # Pass 1: probe at reference font size to measure exact styled aspect ratio
    probe_fs = max(120, int(round(660 * scale)))
    probe_crop = _render_styled_glyph_crop(
        text, font_path, probe_fs, ttc_index, variation, track_ratio, shear_deg, stretch_x
    )
    ratio = min(inner_max_w / probe_crop.width, inner_max_h / probe_crop.height)
    final_fs = max(80, int(round(probe_fs * ratio)))

    # Pass 2: render natively at exact final_fs (crisp vector rasterization, zero upscaling)
    crop = _render_styled_glyph_crop(
        text, font_path, final_fs, ttc_index, variation, track_ratio, shear_deg, stretch_x
    )
    # Tiny safeguard resize only if hinting nudged it a few pixels past target bounds
    if crop.width > inner_max_w or crop.height > inner_max_h:
        s_fix = min(inner_max_w / crop.width, inner_max_h / crop.height)
        crop = crop.resize(
            (max(1, int(round(crop.width * s_fix))), max(1, int(round(crop.height * s_fix)))),
            Image.Resampling.LANCZOS,
        )

    # Paste centered onto full canvas
    mask_img = Image.new("L", (w, h), 0)
    px0 = (w - crop.width) // 2
    py0 = cy - crop.height // 2
    mask_img.paste(crop, (px0, py0))

    arr = np.array(mask_img) > 127

    # Fast ROI-scoped morphological dilation (avoids running filter on empty background)
    if dilate_r > 0:
        pad = dilate_r + 2
        ry0 = max(0, py0 - pad)
        ry1 = min(h, py0 + crop.height + pad)
        rx0 = max(0, px0 - pad)
        rx1 = min(w, px0 + crop.width + pad)
        if dilate_kernel == "square":
            struct = np.ones((2 * dilate_r + 1, 2 * dilate_r + 1), dtype=bool)
        else:
            yy, xx = np.ogrid[-dilate_r : dilate_r + 1, -dilate_r : dilate_r + 1]
            struct = (xx * xx + yy * yy) <= (dilate_r * dilate_r)
        arr[ry0:ry1, rx0:rx1] = ndimage.binary_dilation(arr[ry0:ry1, rx0:rx1], structure=struct)

    ys = np.where(arr.any(axis=1))[0]
    xs = np.where(arr.any(axis=0))[0]
    if not len(ys) or not len(xs):
        raise RuntimeError(f"Mask became empty for #{entry['id']}")

    band = (int(ys.min()), int(ys.max()))
    bbox = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
    meta = {
        "font_size": final_fs,
        "dilate_r": dilate_r,
        "dilate_kernel": dilate_kernel,
        "span_w": bbox[2] - bbox[0] + 1,
        "span_h": bbox[3] - bbox[1] + 1,
    }
    return arr, band, bbox, meta


# ---------------------------------------------------------------------------
# Word Cloud & Guide Overlay Rendering
# ---------------------------------------------------------------------------
def draw_dashed_rect(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    color: tuple[int, int, int, int],
    width: int = 2,
    dash: int = 16,
    gap: int = 10,
) -> None:
    x0, y0, x1, y1 = box
    x = x0
    while x < x1:
        nx = min(x + dash, x1)
        draw.line([(x, y0), (nx, y0)], fill=color, width=width)
        draw.line([(x, y1), (nx, y1)], fill=color, width=width)
        x += dash + gap
    y = y0
    while y < y1:
        ny = min(y + dash, y1)
        draw.line([(x0, y), (x0, ny)], fill=color, width=width)
        draw.line([(x1, y), (x1, ny)], fill=color, width=width)
        y += dash + gap


def render_word_cloud_layer(
    words: Sequence[str],
    cjk_font: Path,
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
        s: ImageFont.truetype(str(cjk_font), s)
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


def build_proof_with_guides(
    print_rgb: Image.Image,
    entry: dict,
    mono_font: Path,
    w: int,
    h: int,
    bleed_px: int,
    safe_px: int,
    proof_path: Path,
) -> None:
    """Save 2400px-wide visual proof with Bleed / Trim / Stitched-Edge Safe Guides."""
    proof_w = 2400
    proof_h = int(round(proof_w * h / w))  # 1096 px
    proof_scale = proof_w / float(w)

    proof = print_rgb.resize((proof_w, proof_h), Image.Resampling.LANCZOS).convert("RGBA")
    overlay = Image.new("RGBA", (proof_w, proof_h), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)

    b_s = int(round(bleed_px * proof_scale))
    s_s = int(round(safe_px * proof_scale))

    # Semi-transparent red tint over 10mm bleed strip
    bleed_tint = (255, 45, 85, 58)
    od.rectangle([0, 0, proof_w - 1, b_s - 1], fill=bleed_tint)
    od.rectangle([0, proof_h - b_s, proof_w - 1, proof_h - 1], fill=bleed_tint)
    od.rectangle([0, b_s, b_s - 1, proof_h - b_s - 1], fill=bleed_tint)
    od.rectangle([proof_w - b_s, b_s, proof_w - 1, proof_h - b_s - 1], fill=bleed_tint)

    # Subtle amber tint over 20mm stitched-edge margin
    stitch_tint = (255, 195, 0, 26)
    od.rectangle([b_s, b_s, proof_w - b_s - 1, s_s - 1], fill=stitch_tint)
    od.rectangle([b_s, proof_h - s_s, proof_w - b_s - 1, proof_h - b_s - 1], fill=stitch_tint)
    od.rectangle([b_s, s_s, s_s - 1, proof_h - s_s - 1], fill=stitch_tint)
    od.rectangle([proof_w - s_s, s_s, proof_w - b_s - 1, proof_h - s_s - 1], fill=stitch_tint)

    # Outer Bleed Border (920x420mm)
    od.rectangle([0, 0, proof_w - 1, proof_h - 1], outline=(255, 80, 100, 220), width=2)
    # Trim Cut Line (900x400mm) - Solid Magenta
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

    f_leg = ImageFont.truetype(str(mono_font), 15)
    legend_lines = [
        f"RM2027 MOUSEPAD #{entry['id']} {entry['name_en']} | {w}x{h}px @ {DPI} DPI",
        "RED TINT / OUTER : 10mm Bleed (920x420mm)",
        "MAGENTA SOLID    : 900x400mm Trim Edge",
        "CYAN DASHED      : 860x360mm Safe Area (20mm Stitch Margin)",
    ]
    badge_x, badge_y = s_s + 14, s_s + 10
    max_line_w = max(int(f_leg.getlength(ln)) for ln in legend_lines)
    badge_w, badge_h = max(568, max_line_w + 26), 92
    od.rounded_rectangle(
        [badge_x, badge_y, badge_x + badge_w, badge_y + badge_h],
        radius=8,
        fill=(12, 16, 22, 225),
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
    proof_out.save(proof_path, format="PNG", dpi=(DPI, DPI), optimize=True)


# ---------------------------------------------------------------------------
# Main Export Pipeline
# ---------------------------------------------------------------------------
def export_mousepad_for_font(
    entry: dict,
    words: Sequence[str],
    base_fonts: dict[str, Path],
    out_dir: Path,
    seed: int = 2027,
    preview_4k: bool = False,
    dilate_override: int | None = None,
    skip_proof: bool = False,
) -> dict[str, object]:
    t0 = time.perf_counter()
    target_dir = out_dir / entry["slug"]
    target_dir.mkdir(parents=True, exist_ok=True)

    if preview_4k:
        w, h = PREVIEW_W, PREVIEW_H
        scale = 1.0
        bleed_px = int(round(mm_to_px(10.0) * (PREVIEW_W / PRINT_W)))
        safe_px = int(round(mm_to_px(30.0) * (PREVIEW_W / PRINT_W)))
        cn_size, en_size = 94, 36
        cn_y, en_y = 172, 300
        cloud_y_start = 406
        mask_cy = 1040
        sizes_outer = (24, 27, 30, 34, 38, 42)
        sizes_band = (22, 24, 26, 29, 32)
        gap_range = (13, 30)
        x_bleed = 155
        band_pad = 22
        dpi_tag = "4KPreview"
    else:
        w, h = PRINT_W, PRINT_H
        scale = PRINT_W / float(PREVIEW_W)
        bleed_px = mm_to_px(10.0)  # 118 px (10 mm bleed)
        safe_px = mm_to_px(30.0)   # 354 px (10 mm bleed + 20 mm stitch margin)
        cn_size, en_size = 264, 100
        cn_y, en_y = 490, 852
        cloud_y_start = 1150
        mask_cy = int(round(1040 * scale))  # 2943 px
        # NEW bumped-up (+28%) school/team word sizes for 900x400mm cloth deskmat
        sizes_outer = (68, 76, 84, 94, 106, 118)
        sizes_band = (62, 68, 74, 80, 88)
        gap_range = (36, 84)
        x_bleed = 440
        band_pad = 60
        dpi_tag = "300dpi"

    print(f"[#{entry['id']} {entry['slug']}] Building hollow mask for '{DEFAULT_MASK_TEXT}' ({w}x{h})...")
    mask, band, mask_bbox, mask_meta = build_font_mask(
        entry=entry,
        text=DEFAULT_MASK_TEXT,
        w=w,
        h=h,
        cy=mask_cy,
        dilate_override=dilate_override,
    )

    # Verify hollow mask stays well inside 30mm stitched-edge safe zone
    assert mask_bbox[0] >= safe_px, f"Mask left {mask_bbox[0]} encroaches safe zone {safe_px}"
    assert mask_bbox[2] <= w - safe_px, f"Mask right {mask_bbox[2]} encroaches safe zone"
    assert mask_bbox[1] >= cloud_y_start + int(round(100 * scale)), f"Mask top {mask_bbox[1]} too close to cloud top"
    assert mask_bbox[3] <= h - safe_px, f"Mask bottom {mask_bbox[3]} encroaches safe zone"

    print(
        f"[#{entry['id']} {entry['slug']}] Mask ready: fs={mask_meta['font_size']}, "
        f"span={mask_meta['span_w']}x{mask_meta['span_h']}, "
        f"dilate={mask_meta['dilate_r']}px ({mask_meta['dilate_kernel']}), bbox={mask_bbox}"
    )

    print(f"[#{entry['id']} {entry['slug']}] Rendering word cloud (outer={sizes_outer}, band={sizes_band}, seed={seed})...")
    cloud_layer, placed = render_word_cloud_layer(
        words=words,
        cjk_font=base_fonts["cjk"],
        w=w,
        h=h,
        mask=mask,
        band=band,
        cloud_y_start=cloud_y_start,
        sizes_outer=sizes_outer,
        sizes_band=sizes_band,
        brightness_range=(0.58, 0.96),
        gap_range=gap_range,
        x_bleed=x_bleed,
        band_pad=band_pad,
        seed=seed,
    )

    # Composite onto pure #000000 black background + crisp top slogans
    comp = Image.new("RGBA", (w, h), (0, 0, 0, 255))
    comp = Image.alpha_composite(comp, cloud_layer)
    d = ImageDraw.Draw(comp)

    f_cn = ImageFont.truetype(str(base_fonts["cjk"]), cn_size)
    cn_w = f_cn.getlength(DEFAULT_CN_SLOGAN)
    cn_x = (w - cn_w) / 2.0
    d.text((cn_x, cn_y), DEFAULT_CN_SLOGAN, font=f_cn, fill=WHITE + (255,))

    f_en = ImageFont.truetype(str(base_fonts["mono_b"]), en_size)
    en_w = f_en.getlength(DEFAULT_EN_SLOGAN)
    en_x = (w - en_w) / 2.0
    d.text((en_x, en_y), DEFAULT_EN_SLOGAN, font=f_en, fill=dim(GREY, 0.85) + (255,))

    assert cn_x >= safe_px and (cn_x + cn_w) <= (w - safe_px), "CN slogan exceeds safe zone"
    assert en_x >= safe_px and (en_x + en_w) <= (w - safe_px), "EN slogan exceeds safe zone"
    assert cn_y >= safe_px, "CN slogan top exceeds safe zone"

    print_rgb = comp.convert("RGB")
    print_path = target_dir / f"RM2027_Mousepad_900x400mm_{dpi_tag}_{entry['slug']}_Print.png"
    print(f"[#{entry['id']} {entry['slug']}] Saving {print_path.name}...")
    print_rgb.save(print_path, format="PNG", dpi=(DPI, DPI), compress_level=6)

    proof_path: Path | None = None
    if not skip_proof:
        proof_path = target_dir / f"RM2027_Mousepad_900x400mm_{entry['slug']}_Proof_WithGuides.png"
        build_proof_with_guides(
            print_rgb=print_rgb,
            entry=entry,
            mono_font=base_fonts["mono_b"],
            w=w,
            h=h,
            bleed_px=bleed_px,
            safe_px=safe_px,
            proof_path=proof_path,
        )

    elapsed = time.perf_counter() - t0
    size_mb = print_path.stat().st_size / (1024 * 1024)
    print(
        f"[#{entry['id']} {entry['slug']}] DONE in {elapsed:.1f}s | "
        f"{w}x{h} ({size_mb:.2f} MB) | placed_words={placed}"
    )
    if proof_path:
        print(f"    Print : {print_path}")
        print(f"    Proof : {proof_path}")

    return {
        "id": entry["id"],
        "slug": entry["slug"],
        "print_path": str(print_path),
        "proof_path": str(proof_path) if proof_path else None,
        "size": (w, h),
        "placed_words": placed,
        "mask_bbox": mask_bbox,
    }


def parse_font_ids(raw: str, manifest_by_id: dict[str, dict]) -> list[dict]:
    ids = [tok.strip() for tok in raw.split(",") if tok.strip()]
    selected: list[dict] = []
    for tok in ids:
        norm = f"{int(tok):02d}" if tok.isdigit() else tok
        if norm not in manifest_by_id:
            valid = ", ".join(sorted(manifest_by_id.keys()))
            raise SystemExit(f"Error: Unknown --font-id '{tok}'. Valid IDs: {valid}")
        selected.append(manifest_by_id[norm])
    return selected


def build_arg_parser() -> argparse.ArgumentParser:
    script_dir = Path(__file__).resolve().parent
    default_manifest = script_dir / "fonts_24_manifest.json"
    default_teams = script_dir.parent / "teams_2027.json"
    default_out = script_dir / "exports_300dpi"

    p = argparse.ArgumentParser(
        description=(
            "Export any RM 2027 Mousepad font variant (#01..#24) at full factory "
            "300 DPI (10866x4961 px = 920x420mm w/ 10mm bleed) with bumped-up (+28%) "
            "team/school word sizes and Proof_WithGuides.png."
        ),
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    p.add_argument(
        "--font-id",
        type=str,
        default=None,
        help="Font ID(s) from 01..24 to export (single like '04' or comma-separated like '04,18').",
    )
    p.add_argument(
        "--all",
        action="store_true",
        help="Export all 24 fonts at full 300 DPI (warning: large disk & CPU time).",
    )
    p.add_argument(
        "--list",
        action="store_true",
        help="List all 24 available fonts from fonts_24_manifest.json and exit.",
    )
    p.add_argument(
        "--manifest",
        type=Path,
        default=default_manifest,
        help="Path to fonts_24_manifest.json.",
    )
    p.add_argument(
        "--teams",
        type=Path,
        default=default_teams,
        help="Path to teams_2027.json.",
    )
    p.add_argument(
        "--out-dir",
        type=Path,
        default=default_out,
        help="Output directory for exported Print PNG and Proof_WithGuides PNG.",
    )
    p.add_argument(
        "--seed",
        type=int,
        default=2027,
        help="Deterministic word-cloud RNG seed.",
    )
    p.add_argument(
        "--dilate-px",
        type=int,
        default=None,
        help="Optional manual dilation radius override in pixels (at target resolution).",
    )
    p.add_argument(
        "--preview-4k",
        action="store_true",
        help="Render fast 3840x1753 preview instead of full 10866x4961 @ 300 DPI.",
    )
    p.add_argument(
        "--skip-proof",
        action="store_true",
        help="Skip generating the 2400px Proof_WithGuides.png.",
    )
    return p


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    manifest = load_manifest(args.manifest)
    manifest_by_id = {entry["id"]: entry for entry in manifest}

    if args.list:
        print(f"RoboMaster 2027 24-Font Mousepad Lab ({len(manifest)} fonts):")
        cur_group = None
        for e in manifest:
            if e["group"] != cur_group:
                cur_group = e["group"]
                print(f"\n[{cur_group}]")
            qa_r, qa_k = QA_DILATE_3840.get(e["id"], (0, "disk"))
            qa_300 = int(round(qa_r * PRINT_W / PREVIEW_W)) if qa_r else 0
            print(
                f"  #{e['id']}  {e['slug']:<28}  {e['name_zh']:<14}  "
                f"({e['name_en']})  [300dpi dilate={qa_300}px {qa_k}]"
            )
        return 0

    if not args.font_id and not args.all:
        parser.print_help()
        print("\nTip: Run with --list to see all 24 font IDs, or --font-id 04 to export #04 at 300 DPI.")
        return 0

    selected = manifest if args.all else parse_font_ids(args.font_id, manifest_by_id)
    words, stats = load_team_words(args.teams)
    base_fonts = resolve_base_fonts()

    print(
        f"Loaded {stats['unique_teams']} teams + {stats['unique_schools']} schools "
        f"({stats['total_tokens']} tokens) from {args.teams.name}."
    )

    for entry in selected:
        export_mousepad_for_font(
            entry=entry,
            words=words,
            base_fonts=base_fonts,
            out_dir=args.out_dir,
            seed=args.seed,
            preview_4k=args.preview_4k,
            dilate_override=args.dilate_px,
            skip_proof=args.skip_proof,
        )

    return 0


if __name__ == "__main__":
    sys.exit(main())
