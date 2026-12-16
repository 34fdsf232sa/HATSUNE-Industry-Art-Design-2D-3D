#!/usr/bin/env python3
"""
Render 3 pure Chinese (`机甲大师` / `機甲大師`, no `ROBOMASTER` stacked above)
DJI-official 900x400mm mousepad word-cloud previews (3840x1753 px) plus a
3-up comparison contact sheet.
"""
from __future__ import annotations

import sys
from pathlib import Path

import fitz
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from render_dji_official_previews import (
    CJK_FONT,
    DJI_BOLD,
    H,
    MASK_CN_FONT,
    SAFE_MARGIN_PX,
    TEAMS_JSON,
    W,
    dilate_mask_disk,
    load_team_words,
    render_poster,
    render_text_crop,
)

PDF_SPONSORSHIP = Path(
    r"C:\Users\Administrator\Downloads\RoboMaster 2027 机甲大师高校系列赛招商手册V1.0.0（20261015）.pdf"
)
PDF_RULES = Path(
    r"C:\Users\Administrator\Downloads\RoboMaster 2027 机甲大师高校联盟赛比赛规则手册 V1.0.0（20261015）.pdf"
)


def rasterize_pdf_drawing(
    pdf_path: Path,
    drawing_idx: int,
    target_w: int,
    target_h: int,
) -> Image.Image:
    """Losslessly replay a vector drawing from page 0 of `pdf_path` at high resolution."""
    if not pdf_path.exists():
        raise FileNotFoundError(f"Official PDF not found: {pdf_path}")

    with fitz.open(pdf_path) as doc:
        page = doc[0]
        drawings = page.get_drawings()
        if drawing_idx >= len(drawings):
            raise IndexError(f"Drawing index {drawing_idx} out of range ({len(drawings)}) in {pdf_path.name}")
        d = drawings[drawing_idx]

    r = d["rect"]
    pad = 2.0
    pw, ph = r.width + pad * 2.0, r.height + pad * 2.0
    ox, oy = r.x0 - pad, r.y0 - pad

    out_doc = fitz.open()
    np_page = out_doc.new_page(width=pw, height=ph)
    sh = np_page.new_shape()
    for item in d["items"]:
        op = item[0]
        if op == "l":
            sh.draw_line(
                fitz.Point(item[1].x - ox, item[1].y - oy),
                fitz.Point(item[2].x - ox, item[2].y - oy),
            )
        elif op == "c":
            pts = [fitz.Point(pt.x - ox, pt.y - oy) for pt in item[1:]]
            sh.draw_bezier(pts[0], pts[1], pts[2], pts[3])
        elif op == "re":
            rr = item[1]
            sh.draw_rect(fitz.Rect(rr.x0 - ox, rr.y0 - oy, rr.x1 - ox, rr.y1 - oy))
        elif op == "qu":
            q = item[1]
            sh.draw_quad(
                fitz.Quad(
                    fitz.Point(q.ul.x - ox, q.ul.y - oy),
                    fitz.Point(q.ur.x - ox, q.ur.y - oy),
                    fitz.Point(q.ll.x - ox, q.ll.y - oy),
                    fitz.Point(q.lr.x - ox, q.lr.y - oy),
                )
            )
    sh.finish(fill=(0, 0, 0), color=None, even_odd=d.get("even_odd", False))
    sh.commit()

    scale = max(3800.0, float(target_w) * 1.15) / max(1e-3, r.width)
    pix = np_page.get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False)
    gray = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, 0]
    out_doc.close()

    inv = 255 - gray
    img = Image.fromarray(inv, mode="L")
    bbox = img.getbbox()
    if bbox is None:
        raise RuntimeError(f"Empty drawing rasterization for {pdf_path.name} idx={drawing_idx}")
    crop = img.crop(bbox)

    ink_frac = float((np.array(crop) > 127).mean())
    print(f"  [PDF vector] {pdf_path.name} #{drawing_idx}: raw={crop.size}, ink_frac={ink_frac:.3f}")
    if not (0.20 <= ink_frac <= 0.55):
        raise RuntimeError(f"Unexpected ink_frac={ink_frac:.3f} for {pdf_path.name} #{drawing_idx}")

    s = min(target_w / crop.width, target_h / crop.height)
    new_size = (max(1, int(round(crop.width * s))), max(1, int(round(crop.height * s))))
    return crop.resize(new_size, Image.Resampling.LANCZOS)


def finalize_mask(m: Image.Image, r: int = 2) -> tuple[np.ndarray, dict]:
    arr = dilate_mask_disk(np.array(m) > 127, r=r)
    ys, xs = np.where(arr)
    return arr, {
        "bbox": (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())),
        "band": (int(ys.min()), int(ys.max())),
    }


def make_mask_variant_4() -> tuple[np.ndarray, dict]:
    """DJI_04: Genuine official DJI RoboMaster custom vector wordmark `机甲大师` (SC)."""
    crop = rasterize_pdf_drawing(PDF_SPONSORSHIP, drawing_idx=26459, target_w=3120, target_h=720)
    m = Image.new("L", (W, H), 0)
    y0 = 1065 - int(round(crop.height * 0.39))
    y0 = max(440, min(H - SAFE_MARGIN_PX - crop.height, y0))
    m.paste(crop, ((W - crop.width) // 2, y0))
    return finalize_mask(m, r=2)


def make_mask_variant_5() -> tuple[np.ndarray, dict]:
    """DJI_05: Genuine official 2027 cover title `机甲大师` (SC, slanted SourceHanSansSC-Heavy)."""
    crop = rasterize_pdf_drawing(PDF_RULES, drawing_idx=26555, target_w=3040, target_h=720)
    m = Image.new("L", (W, H), 0)
    y0 = 1075 - crop.height // 2
    y0 = max(440, min(H - SAFE_MARGIN_PX - crop.height, y0))
    m.paste(crop, ((W - crop.width) // 2, y0))
    return finalize_mask(m, r=2)


def make_mask_variant_6() -> tuple[np.ndarray, dict]:
    """DJI_06: Traditional `機甲大師` matching DJI official cover style (NotoSansSC Black, 12° slant, 1.12x width)."""
    max_w, max_h = 3060, 680
    stretch_x = 1.12
    probe_fs = 360
    probe = render_text_crop("機甲大師", MASK_CN_FONT, probe_fs, track_ratio=0.065, variation="Black", shear_deg=12.0)
    ratio = min(max_w / (probe.width * stretch_x), max_h / probe.height)
    final_fs = max(40, int(round(probe_fs * ratio)))
    crop = render_text_crop("機甲大師", MASK_CN_FONT, final_fs, track_ratio=0.065, variation="Black", shear_deg=12.0)
    crop = crop.resize((max(1, int(round(crop.width * stretch_x))), crop.height), Image.Resampling.LANCZOS)
    if crop.width > max_w or crop.height > max_h:
        s = min(max_w / crop.width, max_h / crop.height)
        crop = crop.resize((max(1, int(round(crop.width * s))), max(1, int(round(crop.height * s)))), Image.Resampling.LANCZOS)

    m = Image.new("L", (W, H), 0)
    y0 = 1075 - crop.height // 2
    y0 = max(440, min(H - SAFE_MARGIN_PX - crop.height, y0))
    m.paste(crop, ((W - crop.width) // 2, y0))
    return finalize_mask(m, r=2)


def build_pure_comparison_sheet(items: list[tuple[str, str, str, Path]], out_path: Path) -> None:
    sw = 2400
    pad = 40
    hdr_h = 120
    tile_w = sw - pad * 2
    tile_h = int(round(tile_w * H / W))
    row_hdr = 74
    sh = hdr_h + len(items) * (row_hdr + tile_h + 32) + pad

    sheet = Image.new("RGB", (sw, sh), (14, 18, 25))
    d = ImageDraw.Draw(sheet)
    f_title = ImageFont.truetype(str(CJK_FONT), 42)
    f_sub = ImageFont.truetype(str(CJK_FONT), 23)
    f_badge = ImageFont.truetype(str(DJI_BOLD), 26)

    d.text((pad, 24), "DJI RoboMaster 純中文主標「机甲大师 / 機甲大師」· 900×400mm 滑鼠墊實測對比", font=f_title, fill=(244, 244, 244))
    d.text((pad, 80), "不疊加 ROBOMASTER 英文主標｜矢量直取 2027 官方手冊封面字形 + 繁體「機甲大師」12° 寬幅幾何斜體｜英文副標採官方 Dji-Bold.ttf", font=f_sub, fill=(140, 180, 225))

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


def main() -> None:
    words = load_team_words(TEAMS_JSON)
    specs = [
        (
            "DJI-04",
            "官方手冊矢量標誌直取：机甲大师（簡體）",
            "直接提取 2027 官方招商手冊右上角標準機甲 Logo 矢量輪廓，帶官方斜切筆觸與底部斜向尾翼",
            make_mask_variant_4,
            HERE / "DJI_04_OfficialLogo_JiJiaDaShi_SC.png",
        ),
        (
            "DJI-05",
            "官方 2027 封面主標題直取：机甲大师（簡體）",
            "直接提取 2027 官方規則手冊封面主標題矢量路徑（SourceHanSansSC-Heavy 幾何斜體，無底尾對稱基線）",
            make_mask_variant_5,
            HERE / "DJI_05_OfficialCoverTitle_JiJiaDaShi_SC.png",
        ),
        (
            "DJI-06",
            "官方封面風格繁體重製：機甲大師（繁體）",
            "以同源 NotoSansSC Black 匹配官方封面 12° 前傾 + 1.12x 寬幅比例重製繁體「機甲大師」",
            make_mask_variant_6,
            HERE / "DJI_06_MechaMaster_TC_DJIStyle.png",
        ),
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

    sheet_path = HERE / "DJI_Pure_MechaMaster_Sheet.png"
    build_pure_comparison_sheet(sheet_items, sheet_path)
    print(f"[OK] Sheet: {sheet_path}")


if __name__ == "__main__":
    main()
