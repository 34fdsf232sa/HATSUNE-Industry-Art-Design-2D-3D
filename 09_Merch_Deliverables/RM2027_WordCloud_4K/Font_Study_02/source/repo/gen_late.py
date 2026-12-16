"""Textured sequences for rm-cut 11-33.5 s, modelled on the hackathon opener's middle section.
rune   : dandelion dot-matrix energy rune (ref 10-12 s)      -> 48 f
swarm  : projectile arrows converging on an outpost (ref 12-13.5 s) -> 36 f
symbols: giant code glyphs surging upward (ref 13.5-14.5 s)  -> 24 f
cloud  : RM word field knocked out by RMUC / 2027 (ref 16-19.5 s) -> 84 f
Deterministic per frame."""
import math
import os
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

W, H = 1920, 1080
OUT = Path(__file__).parent / "out"
UFONT = Path(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Windows\Fonts"))
MONO = next(p for p in [UFONT / "JetBrainsMono-ExtraBold.ttf", Path("C:/Windows/Fonts/JetBrainsMono-ExtraBold.ttf")] if p.exists())
MONO_B = next(p for p in [UFONT / "JetBrainsMono-Bold.ttf", Path("C:/Windows/Fonts/JetBrainsMono-Bold.ttf")] if p.exists())
CJK = Path("C:/Windows/Fonts/HarmonyOS_Sans_SC_Bold.ttf")


def hexc(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


GREEN, LIME, BLUE, TEAL, GREY, RED, NAVY, WHITE = map(hexc, ["12C672", "06DE4E", "3672DE", "067E72", "D2D2D2", "FF2442", "0E2A66", "F4F4F4"])
TEAMR, TEAMB, ORANGE = hexc("E0303A"), hexc("1D9CFD"), hexc("FF8A1E")


def font(p, s):
    return ImageFont.truetype(str(p), s)


def dim(c, k):
    return tuple(int(v * k) for v in c)


def dash_rows(img, t, seed, alpha=0.55, row_h=26, size=20, speed=1.0, pats=("- ", "~ ", "^ ", ". ")):
    """Blue dashed rows that drift left/right - the reference's recurring background."""
    d = ImageDraw.Draw(img)
    f = font(MONO_B, size)
    cw = f.getlength("M")
    r = random.Random(seed)
    for row in range(-1, H // row_h + 2):
        pat = pats[r.randrange(len(pats))]
        v = (r.random() * 2 - 1) * 6 * speed
        off = (t * v) % (cw * len(pat))
        k = alpha * (0.45 + 0.55 * r.random())
        col = dim(BLUE if r.random() < 0.8 else TEAL, k)
        line = pat * int(W / cw / len(pat) + 4)
        holes = random.Random(seed * 97 + row)
        x = -cw * len(pat) + off
        gap0, gap1 = (holes.randrange(0, 120), 0)
        gap1 = gap0 + holes.randrange(0, 40)
        for i, ch in enumerate(line):
            if ch == " " or gap0 <= i < gap1:
                continue
            d.text((x + i * cw, row * row_h), ch, font=f, fill=col)


def dot(d, x, y, r, c):
    d.ellipse([x - r, y - r, x + r, y + r], fill=c)


# ----------------------------------------------------------------------------- rune
BG_RUNES = [(190, 210, 0.50, GREEN, 20), (560, 150, 0.30, GREEN, 140), (520, 880, 0.36, GREEN, 60), (150, 690, 0.34, TEAMR, 100),
            (1730, 220, 0.46, TEAMB, 50), (1380, 130, 0.28, GREEN, 170), (1420, 910, 0.40, GREEN, 80), (1800, 650, 0.32, GREEN, 120),
            (960, 1010, 0.22, GREEN, 30), (960, 70, 0.20, GREEN, 90)]


def rune(n=48):
    out = OUT / "rune"; out.mkdir(parents=True, exist_ok=True)
    CX, CY = 960, 560

    def one(d, cx, cy, scale, t, lit_count, grow, base_col, bright, rot0):
        rot = rot0 + t * 2.5  # 60 deg/s = 1/3 pi rad/s
        for a in range(5):
            ang = math.radians(rot + a * 72 - 90)
            on = a < lit_count
            c = LIME if on else base_col
            k = bright if on else bright * 0.55
            # stem of dots
            L = 330 * scale * grow
            steps = int(L / (11 * scale)) + 1
            for s in range(steps):
                rr = 55 * scale + s * 11 * scale
                if rr > 55 * scale + L: break
                dot(d, cx + math.cos(ang) * rr, cy + math.sin(ang) * rr, 3.4 * scale, dim(c, k))
            if grow < 0.98:
                continue
            # dandelion head: spokes from the lamp-head centre with fat tips
            hx, hy = cx + math.cos(ang) * 440 * scale, cy + math.sin(ang) * 440 * scale
            for sp in range(30):
                sa = sp / 30 * math.tau + rot * 0.02
                for q in range(1, 12):
                    rr = q * 13 * scale
                    dot(d, hx + math.cos(sa) * rr, hy + math.sin(sa) * rr, (2.0 if q < 11 else 6.0) * scale, dim(c, k * (0.55 + q * 0.04)))
            if on:
                dot(d, hx, hy, 9 * scale, dim(WHITE, 0.9))
        # hub
        for q in range(12):
            sa = q / 12 * math.tau
            dot(d, cx + math.cos(sa) * 34 * scale, cy + math.sin(sa) * 34 * scale, 3.2 * scale, dim(GREY, bright))

    for t in range(n):
        img = Image.new("RGB", (W, H), (0, 0, 0))
        dash_rows(img, t, 41, alpha=0.5)
        d = ImageDraw.Draw(img)
        # two opponent runes as dim texture far left/right (the rune has a red and a blue side)
        # a field of dandelions like the reference: many sizes, mostly green, one red and one blue side rune
        for (bx, by, bs, bc, br) in BG_RUNES:
            one(d, bx, by, bs, t, 0, 1.0, dim(bc, 0.9), 0.26, br)  # texture only: under a third of the hero
        grow = min(1.0, t / 9)
        lit = 0 if t < 12 else min(5, 1 + (t - 12) // 6)
        one(d, CX, CY, 0.8, t, lit, grow, GREEN, 1.0, 0)
        # white sparkles on lit heads
        r = random.Random(t)
        for _ in range(16):
            x, y = r.randrange(W), r.randrange(H)
            s = r.choice(["*", "+", "·"])
            d.text((x, y), s, font=font(MONO, 22), fill=dim(WHITE, r.uniform(0.15, 0.35)))
        img.save(out / f"rune_{t:04d}.png")


# ----------------------------------------------------------------------------- swarm
def swarm(n=36):
    out = OUT / "swarm"; out.mkdir(parents=True, exist_ok=True)
    TX, TY = 1180, 540
    f_arrow = font(MONO, 64)
    rng = random.Random(9)
    arrows = [(rng.uniform(-600, -40), rng.gauss(540, 110), rng.uniform(0.85, 1.15), rng.randrange(0, 20)) for _ in range(110)]
    pops = []
    for t in range(n):
        img = Image.new("RGB", (W, H), (0, 0, 0))
        dash_rows(img, t, 57, alpha=0.45, pats=(": ", "^ ", ". "))
        d = ImageDraw.Draw(img)
        # outpost: red dot hex with a rotating 3-plate middle armor (0.8 pi rad/s = 6 deg/frame)
        for k in range(6):
            a0, a1 = math.radians(k * 60 + 30), math.radians(k * 60 + 90)
            for s in range(14):
                u = s / 14
                x = TX + (math.cos(a0) * (1 - u) + math.cos(a1) * u) * 225
                y = TY + (math.sin(a0) * (1 - u) + math.sin(a1) * u) * 225
                dot(d, x, y, 4.4, dim(TEAMR, 0.9))
        rot = math.radians(t * 6)
        for k in range(3):
            a = rot + k * math.tau / 3
            px, py = TX + math.cos(a) * 140, TY + math.sin(a) * 140
            nx, ny = -math.sin(a), math.cos(a)
            for s in range(-4, 5):
                dot(d, px + nx * s * 10, py + ny * s * 10, 5.2, TEAMR)
        for q in range(10):
            a = q / 10 * math.tau
            dot(d, TX + math.cos(a) * 38, TY + math.sin(a) * 38, 4.2, WHITE)
        # arrows: each launches at its frame, homes on the outpost with drag
        for (x0, y0, sp, start) in arrows:
            u = (t - start) / 12.0 * sp
            if u <= 0 or u >= 1.0:
                if 1.0 <= u < 1.0 + 1 / 12 * sp * 1.01:
                    pops.append((t, TX + rng.uniform(-160, 160), TY + rng.uniform(-160, 160)))
                continue
            e = 1 - (1 - u) ** 2
            x = x0 + (TX - 240 - x0) * e
            y = y0 + (TY - y0) * e
            ang = math.degrees(math.atan2(TY - y, TX - x))
            glyph = Image.new("L", (84, 84), 0)
            ImageDraw.Draw(glyph).text((20, 0), ">", font=f_arrow, fill=255)
            glyph = glyph.rotate(-ang, resample=Image.BICUBIC)
            img.paste(WHITE, (int(x) - 42, int(y) - 42), glyph)
        # hit pops: coloured letters flicker around the target
        for (tp, x, y) in pops:
            age = t - tp
            if 0 <= age < 5:
                c = [RED, BLUE, WHITE, LIME][(tp + int(x)) % 4]
                d.text((x, y), random.Random(int(x) + tp).choice("HS?%&20"), font=font(MONO, 34 - age * 4), fill=c)
        img.save(out / f"swarm_{t:04d}.png")


# ----------------------------------------------------------------------------- symbols
def symbols(n=36):
    out = OUT / "symbols"; out.mkdir(parents=True, exist_ok=True)
    rng = random.Random(21)
    glyphs = []
    for _ in range(26):
        glyphs.append((rng.choice("&+@*%{<=;}>/"), rng.uniform(-80, W), rng.uniform(H * 0.15, H * 1.6),
                       rng.choice([180, 240, 320, 420]), rng.choice([BLUE, BLUE, GREEN, WHITE, RED, LIME]), rng.uniform(28, 55)))
    fonts = {s: font(MONO, s) for s in (180, 240, 320, 420)}
    for t in range(n):
        img = Image.new("RGB", (W, H), (0, 0, 0))
        dash_rows(img, t, 77, alpha=0.6, speed=2.5, pats=("//// ", "\\\\\\\\ ", "- "))
        d = ImageDraw.Draw(img)
        for (g, x, y, s, c, v) in glyphs:
            yy = y - t * v * 0.62   # 36 f now: same travel, calmer
            d.text((x, yy), g, font=fonts[s], fill=c)
        img.save(out / f"symbols_{t:04d}.png")


# ----------------------------------------------------------------------------- word cloud knockout
WORDS = ["英雄", "步兵", "哨兵", "工程", "空中", "飞镖", "雷达", "前哨站", "基地", "能量机关", "42mm", "17mm", "裁判系统", "装甲板",
         "超级电容", "自瞄", "云台", "底盘", "麦轮", "热量", "射速", "金币", "补给区", "高地", "隧道", "制高点", "机库", "虚拟护盾",
         "飞镖检测", "大能量机关", "重装", "AUTO AIM", "SENTRY", "HERO", "INFANTRY", "VP 200", "HP 5000", "UDP", "MQTT", "ProtoBuf",
         "0.8π rad/s", "spd=a·sin(ωt)+b", "OPERATORS:0", "-1000", "ARMOR OPEN", "RMUL", "RMUC", "3V3", "7:00", "28×15",
         "AI CHALLENGE", "RADAR", "DART", "HEAVY", "TUNNEL", "HIGH POINT", "HANGAR", "LV3", "750 rounds", "Q1>Q0"]


def cloud(n=84):
    out = OUT / "cloud"; out.mkdir(parents=True, exist_ok=True)
    fcjk = {s: font(CJK, s) for s in (16, 18, 20)}
    rng = random.Random(33)
    rows = []
    y = 0
    while y < H:
        s = rng.choice([16, 18, 18, 20])
        items, x = [], 0
        while x < W * 2.2:
            w = rng.choice(WORDS)
            c = rng.choice([GREEN, GREEN, LIME, BLUE, BLUE, WHITE, TEAL])
            k = rng.uniform(0.3, 0.72)
            wd = fcjk[s].getlength(w) + rng.randrange(6, 12)
            items.append((x, w, dim(c, k), wd))
            x += wd
        rows.append((y, s, items, x, rng.choice([-1, 1]) * rng.uniform(1.5, 4.5)))
        y += int(s * 1.02)
    f_big = font(MONO, 540)

    def mask_for(txt):
        m = Image.new("L", (W, H), 0)
        md = ImageDraw.Draw(m)
        bb = md.textbbox((0, 0), txt, font=f_big)
        md.text(((W - (bb[2] - bb[0])) / 2 - bb[0], (H - (bb[3] - bb[1])) / 2 - bb[1]), txt, font=f_big, fill=255)
        # grow the letter a little so the void has a margin like the reference
        return np.array(m) > 127
    M1, M2 = mask_for("RMUC"), mask_for("2027")
    for t in range(n):
        img = Image.new("RGB", (W, H), (0, 0, 0))
        d = ImageDraw.Draw(img)
        for (yy, s, items, span, v) in rows:
            off = (t * v) % span
            for (x, w, c, wd) in items:
                xx = x - off
                if xx < -300: xx += span
                if xx > W: continue
                d.text((xx, yy), w, font=fcjk[s], fill=c)
        # the cloud shot is 48 f: RMUC lands at 6, glitches to 2027 at 26
        if t >= 6:
            m = (M1 if t < 15 else M2).copy()
            if t < 9 or 15 <= t < 18:
                r = random.Random(t)
                for _ in range(9):
                    y0 = r.randrange(0, H - 40); h = r.randrange(10, 70)
                    m[y0:y0 + h] = np.roll(m[y0:y0 + h], r.randrange(-160, 160), axis=1)
            # the letter is a void: cut straight out of the dense word field (reference 16-19.5 s)
            a = np.array(img); a[m] = 0; img = Image.fromarray(a)
        img.save(out / f"cloud_{t:04d}.png")


if __name__ == "__main__":
    rune(); swarm(); symbols(); cloud()
    print({k: len(list((OUT / k).glob("*.png"))) for k in ("rune", "swarm", "symbols", "cloud")})
