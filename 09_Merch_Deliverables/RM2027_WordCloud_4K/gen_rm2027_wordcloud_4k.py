#!/usr/bin/env python3
"""
RoboMaster 2027 4K (3840x2160) Ending Word Cloud Poster Generator.

Faithfully adapted from `robocon-motion-oss/projects/rm-cut/assets/gen_final.py`
(`ending()`) and scaled cleanly to native 4K (3840x2160) with:
- Pure black (#000000) background
- Top bilingual RoboMaster slogan block (HarmonyOS Sans SC Bold + JetBrains Mono Bold)
- Dense multi-row team + university word cloud with per-character negative-space
  knockout for `機甲大師` (Noto Sans SC Black / MS JhengHei Bold fallback)
- Deterministic seeded shuffled-deck sampling so every registered 2027 team and
  university appears cleanly without awkward side-by-side duplicates
- Lossless 4K RGB PNG + 4K layered Photoshop PSD (BG_Black, WordCloud_2027_Teams,
  Title_CN, Subtitle_EN) via Photoshop 2025 COM (with pure-Python PSD fallback)
"""

from __future__ import annotations

import argparse
import json
import os
import random
import struct
import tempfile
from pathlib import Path
from typing import Iterable, Sequence

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# ---------------------------------------------------------------------------
# Canvas & Visual Constants (4K = 2x of 1920x1080 reference)
# ---------------------------------------------------------------------------
DEFAULT_W, DEFAULT_H = 3840, 2160
DEFAULT_CN_SLOGAN = "初心高于胜负，成长胜于输赢"
DEFAULT_EN_SLOGAN = "EXPERIENCE AND GROWTH MATTER MORE THAN RESULTS"
DEFAULT_MASK_TEXT = "機甲大師"


def hexc(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def dim(c: tuple[int, int, int], k: float) -> tuple[int, int, int]:
    return (int(c[0] * k), int(c[1] * k), int(c[2] * k))


# Exact RoboMaster palette from gen_late.py / gen_final.py
BLUE = hexc("3672DE")
WHITE = hexc("F4F4F4")
TEAMB = hexc("1D9CFD")
GREY = hexc("D2D2D2")
GREEN = hexc("12C672")
CLOUD_PALETTE = [BLUE, WHITE, TEAMB, GREY, GREEN]

INVALID_TOKENS = {"", "-", "--", "—", "无", "無", "暂无", "none", "null", "n/a", "tbd"}


# ---------------------------------------------------------------------------
# Font Resolution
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


# ---------------------------------------------------------------------------
# Team Data Loading
# ---------------------------------------------------------------------------
def _clean_token(val: object) -> str:
    if not isinstance(val, str):
        return ""
    s = " ".join(val.replace("\u3000", " ").split()).strip()
    if s.lower() in INVALID_TOKENS:
        return ""
    return s


def load_team_words(teams_json: Path) -> tuple[list[str], dict[str, int]]:
    """Load team names and university names from teams_2027.json."""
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

    # Deduplicate each bucket preserving order, then combine so both team names
    # and school names appear with balanced density (faithful to gen_final.py)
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
    """Shuffled-deck sampler guaranteeing every word appears evenly without adjacent repeats."""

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
# Mask & Layer Rendering
# ---------------------------------------------------------------------------
def build_mask(
    text: str,
    font_path: Path,
    w: int,
    h: int,
    font_size: int,
    cy: int,
    tracking: int = 26,
    dilate: int = 0,
) -> tuple[np.ndarray, tuple[int, int]]:
    """Render centered hollow-text boolean mask and return (mask, (y_min, y_max))."""
    f = ImageFont.truetype(str(font_path), font_size)
    if "VF" in font_path.name.upper():
        for var_name in ("Black", "Heavy", "ExtraBold", "Bold"):
            try:
                f.set_variation_by_name(var_name)
                break
            except Exception:
                continue
    elif font_path.name.lower() == "msjhbd.ttc" and dilate == 0:
        dilate = max(3, int(round(9 * (w / 3840.0))) | 1)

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
    band = (int(ys.min()), int(ys.max())) if len(ys) else (0, h - 1)
    return arr, band


def render_layers(
    words: Sequence[str],
    fonts: dict[str, Path],
    w: int = DEFAULT_W,
    h: int = DEFAULT_H,
    seed: int = 2027,
    cn_slogan: str = DEFAULT_CN_SLOGAN,
    en_slogan: str = DEFAULT_EN_SLOGAN,
    mask_text: str = DEFAULT_MASK_TEXT,
) -> dict[str, Image.Image]:
    """Render all four RGBA layers and the final RGB composite."""
    scale = w / 3840.0
    rng = random.Random(seed)
    sampler = DeckSampler(words, rng)

    # 1. Center hollow negative-space mask: 機甲大師
    mask_size = int(round(820 * scale))
    mask_cy = int(round(1305 * scale))
    mask_track = int(round(26 * scale))
    mask, band = build_mask(
        mask_text, fonts["mask"], w, h, mask_size, mask_cy, tracking=mask_track
    )

    # 2. Layer: WordCloud_2027_Teams (RGBA transparent background)
    cloud_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dc = ImageDraw.Draw(cloud_layer)

    # Slightly tighter sizes inside the hollow-letter band for razor-crisp edges,
    # varied organic row sizes above & below matching the reference screenshot.
    sizes_outer = [max(10, int(round(s * scale))) for s in (24, 26, 28, 30, 34, 40)]
    sizes_band = [max(10, int(round(s * scale))) for s in (22, 24, 26, 28, 30)]
    font_cache = {
        s: ImageFont.truetype(str(fonts["cjk"]), s)
        for s in set(sizes_outer) | set(sizes_band)
    }

    y = int(round(500 * scale))
    band_pad = int(round(20 * scale))
    gap_lo = max(4, int(round(12 * scale)))
    gap_hi = max(8, int(round(30 * scale)))
    x_bleed = int(round(140 * scale))

    while y < h:
        in_band = (band[0] - band_pad) <= y <= (band[1] + band_pad)
        s = rng.choice(sizes_band if in_band else sizes_outer)
        f = font_cache[s]
        cy = int(min(h - 1, y + s * 0.58))
        x = -rng.uniform(0, x_bleed)

        while x < w + 40 * scale:
            word = sampler.next()
            rgb = dim(rng.choice(CLOUD_PALETTE), rng.uniform(0.42, 0.85))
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

    # 3. Layer: Title_CN (RGBA transparent background)
    title_cn_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d_cn = ImageDraw.Draw(title_cn_layer)
    fs = ImageFont.truetype(str(fonts["cjk"]), int(round(116 * scale)))
    cn_x = w / 2.0 - fs.getlength(cn_slogan) / 2.0
    cn_y = int(round(160 * scale))
    d_cn.text((cn_x, cn_y), cn_slogan, font=fs, fill=WHITE + (255,))

    # 4. Layer: Subtitle_EN (RGBA transparent background)
    subtitle_en_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d_en = ImageDraw.Draw(subtitle_en_layer)
    fe = ImageFont.truetype(str(fonts["mono_b"]), int(round(44 * scale)))
    en_x = w / 2.0 - fe.getlength(en_slogan) / 2.0
    en_y = int(round(336 * scale))
    d_en.text((en_x, en_y), en_slogan, font=fe, fill=dim(GREY, 0.72) + (255,))

    # 5. Layer: BG_Black (opaque pure black)
    bg_layer = Image.new("RGBA", (w, h), (0, 0, 0, 255))

    # Composite final RGB image
    comp = bg_layer.copy()
    comp = Image.alpha_composite(comp, cloud_layer)
    comp = Image.alpha_composite(comp, title_cn_layer)
    comp = Image.alpha_composite(comp, subtitle_en_layer)

    return {
        "BG_Black": bg_layer,
        "WordCloud_2027_Teams": cloud_layer,
        "Title_CN": title_cn_layer,
        "Subtitle_EN": subtitle_en_layer,
        "composite_rgb": comp.convert("RGB"),
    }


# ---------------------------------------------------------------------------
# Layered PSD Builders (Photoshop 2025 COM primary + Pure-Python fallback)
# ---------------------------------------------------------------------------
def build_psd_via_photoshop(
    layers: dict[str, Image.Image], psd_path: Path, w: int, h: int
) -> None:
    """Create a 4K layered PSD using Adobe Photoshop COM automation."""
    import win32com.client  # type: ignore

    layer_order = ["BG_Black", "WordCloud_2027_Teams", "Title_CN", "Subtitle_EN"]
    psd_path = psd_path.resolve()
    psd_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="rm2027_psd_") as tmpdir:
        tmp = Path(tmpdir)
        layer_files: list[tuple[str, str]] = []
        for name in layer_order:
            if name == "BG_Black":
                continue
            p = tmp / f"{name}.png"
            layers[name].save(p, format="PNG")
            layer_files.append((name, str(p).replace("\\", "/")))

        psd_js = str(psd_path).replace("\\", "/")
        items_js = ",\n".join(
            f'    {{name: "{name}", path: "{path}"}}' for name, path in layer_files
        )

        jsx = f"""
var origDialogs = app.displayDialogs;
var origRuler = app.preferences.rulerUnits;
app.displayDialogs = DialogModes.NO;
app.preferences.rulerUnits = Units.PIXELS;
try {{
    var doc = app.documents.add({w}, {h}, 300, "RM2027_WordCloud_4K", NewDocumentMode.RGB, DocumentFill.TRANSPARENT);
    // Base BG_Black layer
    var bgLayer = doc.artLayers[0];
    bgLayer.name = "BG_Black";
    var blackColor = new SolidColor();
    blackColor.rgb.red = 0;
    blackColor.rgb.green = 0;
    blackColor.rgb.blue = 0;
    doc.selection.selectAll();
    doc.selection.fill(blackColor);
    doc.selection.deselect();

    var specs = [
{items_js}
    ];
    for (var i = 0; i < specs.length; i++) {{
        var f = new File(specs[i].path);
        var src = app.open(f);
        src.activeLayer.duplicate(doc, ElementPlacement.PLACEATBEGINNING);
        src.close(SaveOptions.DONOTSAVECHANGES);
        app.activeDocument = doc;
        doc.artLayers[0].name = specs[i].name;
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


def _packbits_row(data: bytes) -> bytes:
    """Adobe PackBits RLE encoder for a single scanline."""
    out = bytearray()
    n = len(data)
    i = 0
    while i < n:
        # Check for run of >= 3 identical bytes
        run_len = 1
        while i + run_len < n and run_len < 128 and data[i + run_len] == data[i]:
            run_len += 1
        if run_len >= 3:
            out.append((257 - run_len) & 0xFF)
            out.append(data[i])
            i += run_len
        else:
            lit_start = i
            lit_len = 0
            while i < n and lit_len < 128:
                if (
                    i + 2 < n
                    and data[i] == data[i + 1] == data[i + 2]
                    and lit_len > 0
                ):
                    break
                i += 1
                lit_len += 1
            out.append(lit_len - 1)
            out.extend(data[lit_start : lit_start + lit_len])
    return bytes(out)


def _encode_channel_rle(channel_2d: np.ndarray) -> tuple[bytes, bytes]:
    """Return (row_byte_counts_be16, packed_data) for a uint8 HxW channel."""
    counts = bytearray()
    chunks = bytearray()
    for row in channel_2d:
        packed = _packbits_row(row.tobytes())
        counts.extend(struct.pack(">H", len(packed)))
        chunks.extend(packed)
    return bytes(counts), bytes(chunks)


def build_psd_pure_python(
    layers: dict[str, Image.Image], psd_path: Path, w: int, h: int
) -> None:
    """Pure-Python Adobe PSD v1 writer (8-bit RGB, 4 named RGBA layers + composite)."""
    layer_order = ["BG_Black", "WordCloud_2027_Teams", "Title_CN", "Subtitle_EN"]
    psd_path = psd_path.resolve()
    psd_path.parent.mkdir(parents=True, exist_ok=True)

    # Encode all layer channels (channel IDs: -1=Alpha, 0=R, 1=G, 2=B)
    layer_records = bytearray()
    channel_blobs = bytearray()

    for name in layer_order:
        rgba = np.array(layers[name].convert("RGBA"), dtype=np.uint8)
        ch_specs = [(-1, rgba[:, :, 3]), (0, rgba[:, :, 0]), (1, rgba[:, :, 1]), (2, rgba[:, :, 2])]
        encoded_channels: list[tuple[int, bytes]] = []
        for cid, plane in ch_specs:
            counts, data = _encode_channel_rle(plane)
            blob = struct.pack(">H", 1) + counts + data  # compression=1 (RLE)
            encoded_channels.append((cid, blob))

        # Layer record header: top, left, bottom, right, num_channels
        layer_records.extend(struct.pack(">llllH", 0, 0, h, w, len(encoded_channels)))
        for cid, blob in encoded_channels:
            layer_records.extend(struct.pack(">hI", cid, len(blob)))
            channel_blobs.extend(blob)

        # Blend mode signature '8BIM', key 'norm', opacity=255, clipping=0, flags=0, filler=0
        layer_records.extend(b"8BIMnorm" + struct.pack(">BBBB", 255, 0, 0, 0))

        # Extra data: mask(0) + blending ranges(0) + Pascal name padded to 4 bytes
        name_bytes = name.encode("ascii", errors="replace")[:255]
        pascal = bytes([len(name_bytes)]) + name_bytes
        pad_len = (4 - (len(pascal) % 4)) % 4
        pascal_padded = pascal + (b"\x00" * pad_len)
        extra = struct.pack(">II", 0, 0) + pascal_padded
        layer_records.extend(struct.pack(">I", len(extra)) + extra)

    layer_info = struct.pack(">h", len(layer_order)) + bytes(layer_records) + bytes(channel_blobs)
    if len(layer_info) % 2 == 1:
        layer_info += b"\x00"
    layer_and_mask = struct.pack(">I", len(layer_info)) + layer_info + struct.pack(">I", 0)
    layer_and_mask_section = struct.pack(">I", len(layer_and_mask)) + layer_and_mask

    # Merged RGB composite image data (RLE compressed, 3 channels)
    comp = np.array(layers["composite_rgb"].convert("RGB"), dtype=np.uint8)
    comp_counts = bytearray()
    comp_data = bytearray()
    for ch_idx in range(3):
        c_cnt, c_dat = _encode_channel_rle(comp[:, :, ch_idx])
        comp_counts.extend(c_cnt)
        comp_data.extend(c_dat)
    image_data_section = struct.pack(">H", 1) + bytes(comp_counts) + bytes(comp_data)

    # Header: 8BPS, version=1, reserved=6*0, channels=3 (RGB), height, width, depth=8, mode=3 (RGB)
    header = struct.pack(">4sH6sHIIHH", b"8BPS", 1, b"\x00" * 6, 3, h, w, 8, 3)
    color_mode_section = struct.pack(">I", 0)
    image_resources_section = struct.pack(">I", 0)

    with open(psd_path, "wb") as fp:
        fp.write(header)
        fp.write(color_mode_section)
        fp.write(image_resources_section)
        fp.write(layer_and_mask_section)
        fp.write(image_data_section)


def save_layered_psd(
    layers: dict[str, Image.Image],
    psd_path: Path,
    w: int,
    h: int,
    engine: str = "auto",
) -> str:
    """Save 4K layered PSD using Photoshop COM when available, else pure-Python PSD."""
    if engine in ("auto", "photoshop"):
        try:
            build_psd_via_photoshop(layers, psd_path, w, h)
            return "photoshop-com"
        except Exception as exc:
            if engine == "photoshop":
                raise
            print(f"[warn] Photoshop COM unavailable ({exc}); falling back to pure-Python PSD writer.")
    build_psd_pure_python(layers, psd_path, w, h)
    return "pure-python"


# ---------------------------------------------------------------------------
# CLI Entry Point
# ---------------------------------------------------------------------------
def parse_args() -> argparse.Namespace:
    here = Path(__file__).resolve().parent
    p = argparse.ArgumentParser(
        description="Generate 4K (3840x2160) RoboMaster 2027 Word Cloud PNG & Layered PSD."
    )
    p.add_argument(
        "--teams",
        type=Path,
        default=here / "teams_2027.json",
        help="Path to teams_2027.json (default: ./teams_2027.json)",
    )
    p.add_argument(
        "--out-dir",
        type=Path,
        default=here,
        help="Output directory (default: script directory)",
    )
    p.add_argument(
        "--png",
        type=Path,
        default=None,
        help="Override output PNG path",
    )
    p.add_argument(
        "--psd",
        type=Path,
        default=None,
        help="Override output PSD path",
    )
    p.add_argument("--width", type=int, default=DEFAULT_W, help="Output width (default: 3840)")
    p.add_argument("--height", type=int, default=DEFAULT_H, help="Output height (default: 2160)")
    p.add_argument("--seed", type=int, default=2027, help="Deterministic RNG seed (default: 2027)")
    p.add_argument("--cn-slogan", type=str, default=DEFAULT_CN_SLOGAN)
    p.add_argument("--en-slogan", type=str, default=DEFAULT_EN_SLOGAN)
    p.add_argument("--mask-text", type=str, default=DEFAULT_MASK_TEXT)
    p.add_argument(
        "--psd-engine",
        choices=("auto", "photoshop", "python", "none"),
        default="auto",
        help="PSD generation engine (default: auto = Photoshop COM with pure-Python fallback)",
    )
    return p.parse_args()


def main() -> None:
    args = parse_args()
    out_dir = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    png_path = args.png or (out_dir / f"RM2027_WordCloud_4K_{args.width}x{args.height}.png")
    psd_path = args.psd or (out_dir / f"RM2027_WordCloud_4K_{args.width}x{args.height}.psd")

    fonts = resolve_fonts()
    words, stats = load_team_words(args.teams)
    print(
        f"[info] Loaded {stats['records']} team entries "
        f"({stats['unique_teams']} unique teams, {stats['unique_schools']} unique schools, "
        f"{stats['total_tokens']} total tokens) from {args.teams}"
    )
    print(f"[info] Fonts: CJK={fonts['cjk'].name}, MONO={fonts['mono_b'].name}, MASK={fonts['mask'].name}")

    layers = render_layers(
        words=words,
        fonts=fonts,
        w=args.width,
        h=args.height,
        seed=args.seed,
        cn_slogan=args.cn_slogan,
        en_slogan=args.en_slogan,
        mask_text=args.mask_text,
    )

    png_path.parent.mkdir(parents=True, exist_ok=True)
    layers["composite_rgb"].save(png_path, format="PNG", optimize=True)
    print(
        f"[ok] Saved PNG: {png_path} "
        f"({args.width}x{args.height} RGB, {png_path.stat().st_size / (1024 * 1024):.2f} MB)"
    )

    if args.psd_engine != "none":
        used = save_layered_psd(layers, psd_path, args.width, args.height, engine=args.psd_engine)
        print(
            f"[ok] Saved PSD ({used}): {psd_path} "
            f"({psd_path.stat().st_size / (1024 * 1024):.2f} MB)"
        )


if __name__ == "__main__":
    main()
