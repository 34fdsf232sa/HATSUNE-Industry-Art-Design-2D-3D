#!/usr/bin/env python3
"""
Render 3 official DJI RoboMaster (`Dji-Bold.ttf`) 900x400mm mousepad word-cloud previews
(3840x1753 px, exact 920:420 aspect ratio, +28% bumped-up 2027 team/school word sizes)
plus a vertical 3-up comparison contact sheet.
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path
from typing import Sequence

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

W, H = 3840, 1753
SEED = 2027
SAFE_MARGIN_PX = 125  # ~30mm stitched-edge safe zone scaled to 3840w

HERE = Path(__file__).resolve().parent
LAB_DIR = HERE.parent
ROOT_4K = LAB_DIR.parent
TEAMS_JSON = ROOT_4K / "teams_2027.json"
DJI_BOLD = LAB_DIR / "fonts" / "Dji-Bold.ttf"
CJK_FONT = Path("C:/Windows/Fonts/HarmonyOS_Sans_SC_Bold.ttf")
MASK_CN_FONT = Path("C:/Windows/Fonts/NotoSansSC-VF.ttf")

DEFAULT_CN_SLOGAN = "初心高于胜负，成长胜于输赢"
DEFAULT_EN_SLOGAN = "EXPERIENCE AND GROWTH MATTER MORE THAN RESULTS"


def hexc(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def dim(c: tuple[int, int, int], k: float) -> tuple[int, int, int]:
    return (
        max(0, min(255, int(round(c[0] * k)))),
        max(0, min(255, int(round(c[1] * k)))),
        max(0, min(255, int(round(c[2] * k)))),
    )


BLUE = hexc("3672DE")
WHITE = hexc("F4F4F4")
TEAMB = hexc("1D9CFD")
GREY = hexc("D2D2D2")
GREEN = hexc("12C672")
CLOUD_PALETTE = [BLUE, WHITE, TEAMB, GREY, GREEN]
INVALID_TOKENS = {"", "-", "--", "—", "无", "無", "暂无", "none", "null", "n/a", "tbd"}


def load_team_words(teams_json: Path) -> list[str]:
    raw = json.loads(teams_json.read_text(encoding="utf-8"))
    records = raw.get("teams", []) if isinstance(raw, dict) else raw
    teams, schools, seen = [], [], set()
    for rec in records:
        if not isinstance(rec, dict):
            continue
        t = " ".join(str(rec.get("team", "")).replace("\u3000", " ").split()).strip()
        s = " ".join(str(rec.get("school", "")).replace("\u3000", " ").split()).strip()
        if t.lower() in INVALID_TOKENS:
            t = ""
        if s.lower() in INVALID_TOKENS:
            s = ""
        if (s, t) == ("", "") or (s, t) in seen:
            continue
        seen.add((s, t))
        if t:
            teams.append(t)
        if s:
            schools.append(s)
    return list(dict.fromkeys(teams)) + list(dict.fromkeys(schools))


class DeckSampler:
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


def render_text_crop(
    text: str,
    font_path: Path,
    font_size: int,
    track_ratio: float = 0.05,
    variation: str | None = None,
    shear_deg: float = 0.0,
) -> Image.Image:
    f = ImageFont.truetype(str(font_path), font_size)
    if variation:
        try:
            f.set_variation_by_name(variation)
        except Exception:
            pass
    tracking = int(round(font_size * track_ratio))
    widths = [f.getlength(ch) for ch in text]
    total_w = int(math.ceil(sum(widths) + tracking * max(0, len(text) - 1)))
    pad = max(48, int(round(font_size * 0.4)))
    canvas = Image.new("L", (total_w + pad * 2, int(round(font_size * 2.2)) + pad * 2), 0)
    d = ImageDraw.Draw(canvas)
    x = float(pad)
    y = float(pad + font_size * 0.35)
    for ch, cw in zip(text, widths):
        d.text((x, y), ch, font=f, fill=255)
        x += cw + tracking
    bbox = canvas.getbbox()
    if bbox is None:
        raise RuntimeError(f"Empty glyph render for {text!r} in {font_path}")
    crop = canvas.crop(bbox)
    if abs(shear_deg) > 1e-4:
        k = math.tan(math.radians(shear_deg))
        shift = int(math.ceil(abs(k) * crop.height))
        out_w = crop.width + shift
        out_h = crop.height
        coeffs = (1.0, k, -k * out_h, 0.0, 1.0, 0.0) if k > 0 else (1.0, k, 0.0, 0.0, 1.0, 0.0)
        crop = crop.transform((out_w, out_h), Image.Transform.AFFINE, coeffs, resample=Image.Resampling.BICUBIC, fillcolor=0)
        sb = crop.getbbox()
        if sb:
            crop = crop.crop(sb)
    return crop


def fit_text_crop(
    text: str,
    font_path: Path,
    max_w: int,
    max_h: int,
    track_ratio: float = 0.05,
    variation: str | None = None,
    shear_deg: float = 0.0,
) -> Image.Image:
    probe_fs = 360
    probe = render_text_crop(text, font_path, probe_fs, track_ratio, variation, shear_deg)
    ratio = min(max_w / probe.width, max_h / probe.height)
    final_fs = max(40, int(round(probe_fs * ratio)))
    crop = render_text_crop(text, font_path, final_fs, track_ratio, variation, shear_deg)
    if crop.width > max_w or crop.height > max_h:
        s = min(max_w / crop.width, max_h / crop.height)
        crop = crop.resize((max(1, int(round(crop.width * s))), max(1, int(round(crop.height * s)))), Image.Resampling.LANCZOS)
    return crop


def dilate_mask_disk(arr: np.ndarray, r: int) -> np.ndarray:
    if r <= 0:
        return arr
    yy, xx = np.ogrid[-r : r + 1, -r : r + 1]
    struct = (xx * xx + yy * yy) <= (r * r)
    ys = np.where(arr.any(axis=1))[0]
    xs = np.where(arr.any(axis=0))[0]
    ry0 = max(0, int(ys.min()) - r - 2)
    ry1 = min(arr.shape[0], int(ys.max()) + r + 3)
    rx0 = max(0, int(xs.min()) - r - 2)
    rx1 = min(arr.shape[1], int(xs.max()) + r + 3)
    out = arr.copy()
    out[ry0:ry1, rx0:rx1] = ndimage.binary_dilation(arr[ry0:ry1, rx0:rx1], structure=struct)
    return out


def make_mask_variant_1() -> tuple[np.ndarray, dict]:
    """DJI_01: Single-line iconic ROBOMASTER in Dji-Bold.ttf."""
    crop = fit_text_crop("ROBOMASTER", DJI_BOLD, max_w=3180, max_h=450, track_ratio=0.055)
    m = Image.new("L", (W, H), 0)
    m.paste(crop, ((W - crop.width) // 2, 1055 - crop.height // 2))
    arr = dilate_mask_disk(np.array(m) > 127, r=4)
    ys, xs = np.where(arr)
    return arr, {"bbox": (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())), "band": (int(ys.min()), int(ys.max()))}


def make_mask_variant_2() -> tuple[np.ndarray, dict]:
    """DJI_02: Two-line ROBOMASTER + 2027 in Dji-Bold.ttf."""
    c_top = fit_text_crop("ROBOMASTER", DJI_BOLD, max_w=3000, max_h=340, track_ratio=0.055)
    c_bot = fit_text_crop("2027", DJI_BOLD, max_w=1750, max_h=320, track_ratio=0.18)
    m = Image.new("L", (W, H), 0)
    m.paste(c_top, ((W - c_top.width) // 2, 875 - c_top.height // 2))
    m.paste(c_bot, ((W - c_bot.width) // 2, 1265 - c_bot.height // 2))
    arr = dilate_mask_disk(np.array(m) > 127, r=4)
    ys, xs = np.where(arr)
    return arr, {"bbox": (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())), "band": (int(ys.min()), int(ys.max()))}


def make_mask_variant_3() -> tuple[np.ndarray, dict]:
    """DJI_03: Official bilingual lockup ROBOMASTER (Dji-Bold) + 機甲大師 (NotoSansSC Black 8°)."""
    c_top = fit_text_crop("ROBOMASTER", DJI_BOLD, max_w=2460, max_h=245, track_ratio=0.065)
    c_bot = fit_text_crop("機甲大師", MASK_CN_FONT, max_w=2650, max_h=440, track_ratio=0.08, variation="Black", shear_deg=8.0)
    m = Image.new("L", (W, H), 0)
    m.paste(c_top, ((W - c_top.width) // 2, 765 - c_top.height // 2))
    m.paste(c_bot, ((W - c_bot.width) // 2, 1185 - c_bot.height // 2))
    arr = dilate_mask_disk(np.array(m) > 127, r=2)
    ys, xs = np.where(arr)
    return arr, {"bbox": (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())), "band": (int(ys.min()), int(ys.max()))}


def draw_tracked_text(draw: ImageDraw.ImageDraw, text: str, font_path: Path, size: int, cy: int, color: tuple[int, int, int, int], track_px: int = 4) -> None:
    f = ImageFont.truetype(str(font_path), size)
    widths = [f.getlength(ch) for ch in text]
    total_w = sum(widths) + track_px * max(0, len(text) - 1)
    x = (W - total_w) / 2.0
    for ch, cw in zip(text, widths):
        draw.text((x, cy), ch, font=f, fill=color)
        x += cw + track_px


def render_poster(words: Sequence[str], mask: np.ndarray, band: tuple[int, int], out_path: Path) -> None:
    rng = random.Random(SEED)
    sampler = DeckSampler(words, rng)

    img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    d = ImageDraw.Draw(img)

    sizes_outer = (24, 27, 30, 34, 38, 42)
    sizes_band = (22, 24, 26, 29, 32)
    font_cache = {s: ImageFont.truetype(str(CJK_FONT), s) for s in set(sizes_outer) | set(sizes_band)}

    y = 406
    while y < H:
        in_band = (band[0] - 20) <= y <= (band[1] + 20)
        s = rng.choice(sizes_band if in_band else sizes_outer)
        f = font_cache[s]
        cy = int(min(H - 1, y + s * 0.58))
        x = -rng.uniform(0, 120)
        while x < W + 42:
            word = sampler.next()
            rgb = dim(rng.choice(CLOUD_PALETTE), rng.uniform(0.58, 0.96))
            rgba = rgb + (255,)
            cx = x
            for ch in word:
                cw = f.getlength(ch)
                if -cw <= cx < W:
                    px = int(min(W - 1, max(0, cx + cw * 0.5)))
                    if not mask[cy, px]:
                        d.text((cx, y), ch, font=f, fill=rgba)
                cx += cw
            x = cx + rng.randrange(10, 24)
        y += int(round(s * (1.01 if in_band else 1.03)))

    # Top slogans
    f_cn = ImageFont.truetype(str(CJK_FONT), 94)
    cn_w = f_cn.getlength(DEFAULT_CN_SLOGAN)
    d.text(((W - cn_w) / 2.0, 170), DEFAULT_CN_SLOGAN, font=f_cn, fill=WHITE + (255,))

    # Official Dji-Bold.ttf English subtitle!
    draw_tracked_text(d, DEFAULT_EN_SLOGAN, DJI_BOLD, size=34, cy=298, color=dim(GREY, 0.85) + (255,), track_px=4)

    img.convert("RGB").save(out_path, format="PNG", compress_level=6)


def build_comparison_sheet(items: list[tuple[str, str, str, Path]], out_path: Path) -> None:
    sw = 2400
    pad = 40
    hdr_h = 120
    tile_w = sw - pad * 2
    tile_h = int(round(tile_w * H / W))
    row_hdr = 74
    sh = hdr_h + len(items) * (row_hdr + tile_h + 32) + pad

    sheet = Image.new("RGB", (sw, sh), (14, 18, 25))
    d = ImageDraw.Draw(sheet)
    f_title = ImageFont.truetype(str(CJK_FONT), 44)
    f_sub = ImageFont.truetype(str(CJK_FONT), 24)
    f_badge = ImageFont.truetype(str(DJI_BOLD), 26)

    d.text((pad, 24), "DJI RoboMaster 官方字體 (Dji-Bold.ttf) · 900×400mm 滑鼠墊詞雲 3 款實測對比", font=f_title, fill=(244, 244, 244))
    d.text((pad, 80), "字體來源: rm-static.djicdn.com 官方 Dji-Bold.ttf (純西文/數字) ｜ +28% 放大校名隊名 ｜ 30mm 鎖邊安全區內", font=f_sub, fill=(140, 180, 225))

    y = hdr_h + 10
    for tag, title_zh, note_zh, p in items:
        d.rectangle([pad, y, pad + 138, y + 48], fill=(29, 156, 253))
        d.text((pad + 14, y + 10), tag, font=f_badge, fill=(255, 255, 255))
        d.text((pad + 156, y + 6), title_zh, font=ImageFont.truetype(str(CJK_FONT), 32), fill=(244, 244, 244))
        d.text((pad + 156, y + 44), note_zh, font=ImageFont.truetype(str(CJK_FONT), 20), fill=(170, 185, 200))
        tile = Image.open(p).convert("RGB").resize((tile_w, tile_h), Image.Resampling.LANCZOS)
        sheet.paste(tile, (pad, y + row_hdr))
        d.rectangle([pad, y + row_hdr, pad + tile_w - 1, y + row_hdr + tile_h - 1], outline=(54, 114, 222), width=2)
        y += row_hdr + tile_h + 32

    sheet.save(out_path, format="PNG", compress_level=6)


def main():
    words = load_team_words(TEAMS_JSON)
    specs = [
        ("DJI-01", "純官方 Dji-Bold 單行主標：ROBOMASTER", "100% 官方 Dji-Bold.ttf 幾何機甲字形（含英文副標），單行橫跨最具賽事官方原味", make_mask_variant_1, HERE / "DJI_01_ROBOMASTER_DjiBold.png"),
        ("DJI-02", "純官方 Dji-Bold 雙行賽季主標：ROBOMASTER / 2027", "ROBOMASTER + 2027 全採用官方 Dji-Bold.ttf，視覺張力極強且賽季年份一眼辨識", make_mask_variant_2, HERE / "DJI_02_ROBOMASTER_2027_DjiBold.png"),
        ("DJI-03", "雙語官方轉播組合：ROBOMASTER + 機甲大師", "上行官方 Dji-Bold.ttf 英文主標 + 下行匹配 8° 戰術斜體中文「機甲大師」，雙語兼備", make_mask_variant_3, HERE / "DJI_03_Lockup_DjiBold_MechaMaster.png"),
    ]
    sheet_items = []
    for tag, title_zh, note_zh, mask_fn, out_p in specs:
        arr, info = mask_fn()
        bx = info["bbox"]
        assert bx[0] >= SAFE_MARGIN_PX and bx[2] <= W - SAFE_MARGIN_PX, f"{tag} X exceeds safe: {bx}"
        assert bx[1] >= 406 and bx[3] <= H - SAFE_MARGIN_PX, f"{tag} Y exceeds safe: {bx}"
        render_poster(words, arr, info["band"], out_p)
        print(f"[OK] {tag}: {out_p.name} | bbox={bx}")
        sheet_items.append((tag, title_zh, note_zh, out_p))

    sheet_path = HERE / "DJI_Official_3Variants_Sheet.png"
    build_comparison_sheet(sheet_items, sheet_path)
    print(f"[OK] Sheet: {sheet_path}")


if __name__ == "__main__":
    main()
