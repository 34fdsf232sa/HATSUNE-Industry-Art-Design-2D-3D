"""Word-cloud shots for rm-cut, rebuilt:
cloud2 (60 f):  upper half = RM terms, lower half = teams + schools (teams.json); big hollow RMUC, swap to 2027 at f30.
ending (76 f): full-frame team-name cloud with 機甲大師 hollowed out (traditional; font must have 機/師),
               banner slogans (成品横幅) cycling above it, Chinese + English, one per ~half bar.
Knockout = words whose centre is inside the letters are simply not drawn (letters are voids, no outline)."""
import json
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import gen_late as G

W, H = G.W, G.H
HERE = Path(__file__).parent
TEAMS = json.load(open(HERE / "teams.json", encoding="utf-8"))["teams"]
CJK = "C:/Windows/Fonts/HarmonyOS_Sans_SC_Bold.ttf"
TC = next(p for p in ["C:/Windows/Fonts/SourceHanSansTC-Heavy.otf", "C:/Windows/Fonts/NotoSansTC-Black.ttf",
                      "C:/Windows/Fonts/msjhbd.ttc"] if Path(p).exists())
SHORT = sorted({t["team"] for t in TEAMS if t["team"] and len(t["team"]) <= 5}, key=len)
SHORT_T = ["RM", "3V3", "HP", "VP", "42mm", "17mm", "LV3", "UDP", "英雄", "步兵", "哨兵", "工程", "飞镖", "雷达", "基地", "云台", "底盘", "热量", "金币", "自瞄"]
SLOGANS = [("98% 的人在这里被打败，但 100% 的人收获成长", "WHILE 98% OF PARTICIPANTS FAIL, 100% OF THEM GAIN"),
           ("7 分钟的飞驰，源于 7000 次的测试", "7 MINUTES ON THE STAGE NEEDS 7000 TIMES OF TRIALS AND ERRORS"),
           ("把图纸中的想象，做成赛场中的现象", "TURN YOUR IMAGINATION ON DRAWINGS INTO HISTORIC ACHIEVEMENTS"),
           ("团队的荣耀，帮你照亮前行的路", "TEAM HONOR ILLUMINATES YOUR PATH"),
           ("堆砌成长的是夜以继日的自我磨砺", "SELF-GROWTH DERIVES FROM LONG HOURS OF HARD WORKING"),
           ("初心高于胜负，成长胜于输赢", "EXPERIENCE AND GROWTH MATTER MORE THAN RESULTS")]


def rows_of(words, y0, y1, sizes, seed, cols):
    rng = random.Random(seed)
    fonts = {s: ImageFont.truetype(CJK, s) for s in sizes}
    rows, y = [], y0
    while y < y1:
        s = rng.choice(sizes)
        items, x = [], 0
        while x < W * 2.4:
            w = rng.choice(words)
            c = G.dim(rng.choice(cols), rng.uniform(0.42, 0.85))
            wd = fonts[s].getlength(w) + rng.randrange(6, 16)
            items.append((x, w, c, wd))
            x += wd
        rows.append((y, s, items, x, rng.choice([-1, 1]) * rng.uniform(1.2, 3.6)))
        y += int(s * 1.02)
    return rows, fonts


def mask_text(txt, fontpath, size, cy=None, idx=0):
    f = ImageFont.truetype(fontpath, size, index=idx)
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    bb = d.textbbox((0, 0), txt, font=f)
    y = ((H - (bb[3] - bb[1])) / 2 if cy is None else cy - (bb[3] - bb[1]) / 2) - bb[1]
    d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], y), txt, font=f, fill=255)
    return np.array(m) > 127


def draw_rows(d, rows, fonts, t, m):
    """per-character knockout: any glyph whose centre falls inside the letter mask is skipped, so the letters read as
    clean voids with a crisp edge even in a sparse word field."""
    for (yy, s, items, span, v) in rows:
        off = (t * v) % span
        cy = int(min(H - 1, yy + s * 0.62))
        f = fonts[s]
        for (x, w, c, wd) in items:
            xx = x - off
            if xx < -400: xx += span
            if xx > W: continue
            if m is None:
                d.text((xx, yy), w, font=f, fill=c); continue
            cx = xx
            for ch in w:
                cw = f.getlength(ch)
                px = int(min(W - 1, max(0, cx + cw * 0.5)))
                if not m[cy, px]:
                    d.text((cx, yy), ch, font=f, fill=c)
                cx += cw


def free_runs(m, y0, y1, pad=4):
    band = m[max(0, y0 - 1):min(H, y1 + 1)].any(axis=0)
    if pad:
        k = np.ones(pad * 2 + 1, bool)
        band = np.convolve(band.astype(int), k.astype(int), "same") > 0
    runs, x = [], 0
    while x < W:
        if band[x]:
            x += 1; continue
        x1 = x
        while x1 < W and not band[x1]: x1 += 1
        runs.append((x, x1)); x = x1
    return runs


def pack_rows(d, rows, fonts, m, seed, pool_short):
    """Whole-word layout around a mask: every name is drawn complete; names only go where they fit entirely outside
    the letters. Long names first, short names (<= 4 chars) fill the narrow gaps between strokes."""
    rng = random.Random(seed)
    for (yy, s, items, span, v) in rows:
        f = fonts[s]
        seq = [it for it in items]
        k = rng.randrange(len(seq))
        for (x0, x1) in free_runs(m, yy + 1, yy + s - 1, pad=1):
            x = x0 + rng.randrange(0, 6)
            while True:
                room = x1 - x
                if room < 10: break
                w, c = seq[k % len(seq)][1], seq[k % len(seq)][2]; k += 1
                wd = f.getlength(w)
                if wd > room:
                    fits = [q for q in pool_short if f.getlength(q) <= room]
                    if not fits: break
                    w = rng.choice(fits); wd = f.getlength(w)
                d.text((x, yy), w, font=f, fill=c)
                x += wd + rng.randrange(3, 7)


def integ(m):
    return np.pad(m.astype(np.int32).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
def _hit(I, x0, y0, x1, y1):
    x0, y0 = max(0, int(x0)), max(0, int(y0)); x1, y1 = min(W, int(x1)), min(H, int(y1))
    if x1 <= x0 or y1 <= y0: return False
    return I[y1, x1] - I[y0, x1] - I[y1, x0] + I[y0, x0] > 0
def stream_rows(d, rows, fonts, t, I, speed=1.0):
    """continuous scroll; names are never cut: a name only shows while its whole box is outside the letters"""
    for (yy, s_, items, span, v) in rows:
        f = fonts[s_]; off = (t * v * speed) % span
        for (x, w, c, wd) in items:
            xx = x - off
            if xx < -500: xx += span
            if xx > W or xx + wd < 0: continue
            ww = f.getlength(w)
            if I is not None and _hit(I, xx - 2, yy + 1, xx + ww + 2, yy + s_ - 1): continue
            d.text((xx, yy), w, font=f, fill=c)
def glitch(m, t):
    m = m.copy(); r = random.Random(t)
    for _ in range(9):
        y0 = r.randrange(0, H - 40); h = r.randrange(10, 70)
        m[y0:y0 + h] = np.roll(m[y0:y0 + h], r.randrange(-160, 160), axis=1)
    return m


def band_rows(words, short, y0, y1, sizes, near, band, seed, cols):
    rng = random.Random(seed)
    fonts = {s_: ImageFont.truetype(CJK, s_) for s_ in set(sizes) | set(near)}
    rows, y = [], y0
    while y < y1:
        inb = band[0] - 16 <= y <= band[1] + 4
        s_ = rng.choice(near if inb else sizes); pool = short if inb else words
        items, x = [], 0
        while x < W * 2.4:
            w = rng.choice(pool); c = G.dim(rng.choice(cols), rng.uniform(0.42, 0.85))
            wd = fonts[s_].getlength(w) + rng.randrange(4, 10) if inb else fonts[s_].getlength(w) + rng.randrange(6, 16)
            items.append((x, w, c, wd)); x += wd
        rows.append((y, s_, items, x, rng.choice([-1, 1]) * rng.uniform(1.2, 3.6)))
        y += int(s_ * (1.0 if inb else 1.04))
    return rows, fonts
def cloud2(n=86):
    out = G.OUT / "cloud2"; out.mkdir(parents=True, exist_ok=True)
    teamw = [t["team"] for t in TEAMS if t["team"]] + [t["school"] for t in TEAMS]
    M1 = mask_text("RMUC", str(G.MONO), 720)
    M2 = mask_text("2027", str(G.MONO), 720)
    ys = np.where((M1 | M2).any(1))[0]; band = (int(ys.min()), int(ys.max()))
    st = [w for w in G.WORDS if len(w) <= 5]; ss = [w for w in teamw if len(w) <= 4]
    # inside the letter band: short words, small and tight so RMUC / 2027 keep a crisp edge while the rows stream
    top, ft = band_rows(G.WORDS, st, 0, H // 2, [16, 20, 20, 24], [12, 13, 14], band, 33, [G.GREEN, G.GREEN, G.LIME, G.BLUE, G.WHITE, G.TEAL])
    bot, fb = band_rows(teamw, ss, H // 2, H, [16, 18, 20, 22], [12, 13, 14], band, 44, [G.BLUE, G.BLUE, G.WHITE, G.TEAMB, G.GREY])
    for t in range(n):
        img = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(img)
        m = None
        if t >= 6:
            m = M1 if t < 38 else M2
            if t < 10 or 38 <= t < 42: m = glitch(m, t)
        I = None if m is None else integ(m)
        stream_rows(d, top, ft, t, I); stream_rows(d, bot, fb, t, I)
        img.save(out / f"cloud2_{t:04d}.png")


def ending(n=76):
    out = G.OUT / "ending"; out.mkdir(parents=True, exist_ok=True)
    teamw = [t["team"] for t in TEAMS if t["team"]] + [t["school"] for t in TEAMS]
    rows, fr = rows_of(teamw, 250, H, [12, 13, 14], 55, [G.BLUE, G.WHITE, G.TEAMB, G.GREY, G.GREEN])
    M = mask_text("機甲大師", TC, 490, cy=650, idx=0)
    # whole-word packing needs strokes wider than a text row: thicken the glyphs (faux-bold) so every stroke reads
    from PIL import ImageFilter
    M = np.array(Image.fromarray((M * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))) > 127
    # CJK strokes are thinner than a text row: dilate so each stroke clears at least one full glyph cell
    from PIL import ImageFilter
    fs = ImageFont.truetype(CJK, 58); fe = ImageFont.truetype(str(G.MONO_B), 22)
    per = max(1, n // len(SLOGANS))
    for t in range(n):
        img = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(img)
        if t < 8:
            draw_rows(d, rows, fr, t, None)
        else:
            m = glitch(M, t) if t < 12 else M
            pack_rows(d, rows, fr, m, 7 if t >= 12 else t, SHORT)
        # slogan block above the cloud, typed in, one banner line per slot
        k = min(len(SLOGANS) - 1, t // per); cn, en = SLOGANS[k]; age = t - k * per
        nch = min(len(cn), int(age * 3.2) + 1)
        d.text((G.W // 2 - fs.getlength(cn) / 2, 80), cn[:nch], font=fs, fill=G.WHITE)
        d.text((G.W // 2 - fe.getlength(en) / 2, 168), en[: min(len(en), int(age * 9))], font=fe, fill=G.dim(G.GREY, 0.7))
        img.save(out / f"ending_{t:04d}.png")


# ----------------------------------------------------------------------------- ending, official-style edition
# (c15) the original composition (team cloud with 機甲大師 hollowed out, banner slogans above) in the RoboMaster
# brand voice: 得意黑 Smiley Sans (oblique, sporty) for 機甲大師 and the Chinese banners, a wide sheared caps line for
# the English, the hollow word NOT enlarged; names inside the letter band are smaller and shorter so the letters read,
# names outside keep their size. Slower: 4 banners at 30 f, the last one holds; the cloud drifts in, locks, then rests.
DISPLAY = "C:/Windows/Fonts/SmileySans-Oblique.ttf"
def wide_caps(txt, size, color, stretch=1.32, shear=0.22, track=0.18):
    """RoboMaster-wordmark-like caps: HarmonyOS Bold, stretched wide, sheared, tracked out"""
    f = ImageFont.truetype(CJK, size)
    w = int(sum(f.getlength(ch) for ch in txt) + track * size * len(txt)) + 8
    im = Image.new("L", (w, size + 12), 0); d = ImageDraw.Draw(im); x = 2
    for ch in txt:
        d.text((x, 2), ch, font=f, fill=255); x += f.getlength(ch) + track * size
    im = im.resize((int(im.size[0] * stretch), im.size[1]), Image.LANCZOS)
    h = im.size[1]; pad = int(shear * h) + 2
    im = im.transform((im.size[0] + pad, h), Image.AFFINE, (1, shear, -shear * h, 0, 1, 0), resample=Image.BICUBIC)
    col = Image.new("RGBA", im.size, color + (255,)); col.putalpha(im)
    return col
def ending(n=142):
    out = G.OUT / "ending"; out.mkdir(parents=True, exist_ok=True)
    for p in out.glob("*.png"): p.unlink()
    teamw = [t["team"] for t in TEAMS if t["team"]] + [t["school"] for t in TEAMS]
    short = [w for w in teamw if len(w) <= 4]
    # 得意黑 has no 機 / 師 (it falls back to a placeholder glyph): use the heavy TC face, sheared 11° like the
    # RoboMaster wordmark; same size as before (not enlarged)
    M = mask_text("機甲大師", TC, 458, cy=650, idx=0)   # upright, same size
    from PIL import ImageFilter
    M = np.array(Image.fromarray((M * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))) > 127
    ys = np.where(M.any(1))[0]; band = (int(ys.min()), int(ys.max())); IM = integ(M)
    rows, fr = band_rows(teamw, short, 250, H, [12, 13, 14, 12, 11], [9, 10, 10, 11], band, 55,
                         [G.BLUE, G.WHITE, G.TEAMB, G.GREY, G.GREEN])
    fs = ImageFont.truetype("C:/Windows/Fonts/AlimamaShuHeiTi-Bold.ttf", 66)   # upright brand display
    PICK = [SLOGANS[0], SLOGANS[1], SLOGANS[2], SLOGANS[5]]
    slots = [0, 30, 60, 90]
    caps = [wide_caps(en, 20, G.dim(G.GREY, 0.75), stretch=1.18, shear=0.0) for _, en in PICK]
    for t in range(n):
        img = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(img)
        if t < 10:
            stream_rows(d, rows, fr, t, None)
        else:
            stream_rows(d, rows, fr, t, integ(glitch(M, t)) if t < 14 else IM)
        k = max(i for i, s0 in enumerate(slots) if t >= s0); cn, en = PICK[k]; age = t - slots[k]
        nch = min(len(cn), int(age * 1.6) + 1)
        tw = fs.getlength(cn)
        d.text((W // 2 - tw / 2, 62), cn[:nch], font=fs, fill=G.WHITE)
        cp = caps[k]; vis = min(1.0, max(0.0, (age - 4) / 8))
        if vis > 0:
            cw = int(cp.size[0] * vis)
            img.paste(cp.crop((0, 0, max(1, cw), cp.size[1])), (W // 2 - cp.size[0] // 2, 166), cp.crop((0, 0, max(1, cw), cp.size[1])))
        img.save(out / f"ending_{t:04d}.png")


if __name__ == "__main__":
    print("TC font:", TC)
    cloud2(); ending()
    print(len(list((G.OUT / "cloud2").glob("*.png"))), len(list((G.OUT / "ending").glob("*.png"))))
