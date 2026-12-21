#!/usr/bin/env python3
"""Generate the whywalk boot animation (480x800) and static default wallpaper.

A red bird flies in, lands on a branch, folds its wings and settles, then
loops a subtle resting animation.  Frames are rendered at 2x supersampling
and downsampled for clean edges.
"""
import io
import math
import os
import random
import sys
import zipfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 480, 800
SS = 2
SW, SH = W * SS, H * SS
FPS = 20
PART0_FRAMES = 42
PART1_FRAMES = 24
CONTACT_FRAME = 27
OUT_DIR = os.path.dirname(os.path.abspath(__file__))
BIRD_FINAL = (310.0, 432.0)
FONT_PATH = "/usr/share/fonts/julietaula-montserrat-fonts/Montserrat-Bold.otf"
if not os.path.exists(FONT_PATH):
    FONT_PATH = "/usr/share/fonts/open-sans/OpenSans-Semibold.ttf"

RED = (230, 57, 70, 255)
RED_DARK = (181, 18, 27, 255)
RED_TAIL = (193, 18, 31, 255)
RED_BELLY = (242, 92, 92, 255)
BEAK = (255, 183, 3, 255)
BEAK_DARK = (224, 142, 0, 255)
LEG = (240, 140, 46, 255)
EYE_WHITE = (255, 248, 240, 255)
EYE_BLACK = (27, 27, 27, 255)
BRANCH = (99, 72, 54, 255)
BRANCH_HI = (140, 105, 80, 255)
BRANCH_LO = (62, 44, 33, 255)
LEAF = (47, 125, 107, 255)
LEAF_HI = (69, 160, 138, 255)
LEAF_DARK = (28, 88, 74, 255)


def clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, v))


def smooth(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def ease_out(t):
    t = clamp(t)
    return 1 - (1 - t) * (1 - t)


def lerp(a, b, t):
    return a + (b - a) * t


def rot(x, y, deg):
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return x * c - y * s, x * s + y * c


def ell_pts(cx, cy, rx, ry, deg=0.0, n=40):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        x, y = rx * math.cos(a), ry * math.sin(a)
        if deg:
            x, y = rot(x, y, deg)
        pts.append((cx + x, cy + y))
    return pts


def col(c, a=255):
    return (c[0], c[1], c[2], a if len(c) > 3 else a)


class Scene:
    def __init__(self, width=W):
        self.width = width
        self.swidth = width * SS
        self.off = (width - W) / 2.0
        self.bg = self.make_background()
        self.font = ImageFont.truetype(FONT_PATH, int(32 * SS))

    def make_background(self):
        top = (10, 16, 30)
        mid = (21, 34, 60)
        bot = (8, 12, 22)
        grad = Image.new("RGB", (1, SH))
        px = grad.load()
        for y in range(SH):
            t = y / (SH - 1)
            if t < 0.55:
                u = t / 0.55
                c = tuple(int(lerp(top[i], mid[i], u)) for i in range(3))
            else:
                u = (t - 0.55) / 0.45
                c = tuple(int(lerp(mid[i], bot[i], u)) for i in range(3))
            px[0, y] = c
        base = grad.resize((self.swidth, SH), Image.BILINEAR).convert("RGBA")

        gcx = 300 + self.off
        glow = Image.new("RGBA", (self.swidth, SH), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gd.ellipse([int((gcx - 230) * SS), int((150 - 230) * SS),
                    int((gcx + 230) * SS), int((150 + 230) * SS)],
                   fill=(70, 110, 170, 70))
        gd.ellipse([int((gcx - 120) * SS), int((150 - 120) * SS),
                    int((gcx + 120) * SS), int((150 + 120) * SS)],
                   fill=(120, 160, 220, 45))
        glow = glow.filter(ImageFilter.GaussianBlur(70 * SS))
        base = Image.alpha_composite(base, glow)

        rnd = random.Random(7270)
        stars = Image.new("RGBA", (self.swidth, SH), (0, 0, 0, 0))
        sd = ImageDraw.Draw(stars)
        for _ in range(int(90 * self.width / W)):
            x = rnd.uniform(0, self.width)
            y = rnd.uniform(0, 520)
            # fewer stars near the glow
            r = rnd.choice([0.6, 0.7, 0.8, 0.9, 1.1, 1.3])
            a = rnd.randint(40, 150)
            sd.ellipse([int((x - r) * SS), int((y - r) * SS),
                        int((x + r) * SS), int((y + r) * SS)],
                       fill=(220, 232, 255, a))
        base = Image.alpha_composite(base, stars)

        # subtle dark vignette
        vig = Image.new("L", (self.swidth, SH), 0)
        vd = ImageDraw.Draw(vig)
        vd.ellipse([-int(self.swidth * 0.25), -int(SH * 0.1),
                    int(self.swidth * 1.25), int(SH * 1.1)], fill=255)
        vig = vig.filter(ImageFilter.GaussianBlur(120 * SS))
        black = Image.new("RGBA", (self.swidth, SH), (0, 0, 0, 120))
        black.putalpha(vig.point(lambda v: int((255 - v) * 0.55)))
        base = Image.alpha_composite(base, black)
        return base

    # ---- branch geometry (coordinates in 480-space) ----
    @staticmethod
    def branch_y(x):
        s = clamp((x + 30) / 485.0)
        return 566 - 0.20 * (x + 30) - 16 * math.sin(math.pi * s)

    @staticmethod
    def branch_h(x):
        s = clamp((x + 30) / 485.0)
        return 10.0 * (1 - 0.58 * s) + 1.2

    @staticmethod
    def dip_weight(x):
        s = clamp((x - 30) / 250.0)
        return s * s * (3 - 2 * s)

    def draw_branch(self, layer, dip=0.0, sway=0.0):
        d = ImageDraw.Draw(layer)
        off = self.off
        # main branch
        xs = list(range(int(-30 - off), int(480 + off), 6))
        upper, lower = [], []
        for x in xs:
            y = self.branch_y(x) + dip * self.dip_weight(x)
            h = self.branch_h(x)
            upper.append((((x + off) * SS), (y - h) * SS))
            lower.append((((x + off) * SS), (y + h) * SS))
        d.polygon(upper + lower[::-1], fill=BRANCH)
        # highlight and shadow lines
        hi = []
        lo = []
        for x in xs:
            y = self.branch_y(x) + dip * self.dip_weight(x)
            h = self.branch_h(x)
            hi.append((((x + off) * SS), (y - h * 0.62) * SS))
            lo.append((((x + off) * SS), (y + h * 0.72) * SS))
        d.line(hi, fill=BRANCH_HI, width=int(2.2 * SS), joint="curve")
        d.line(lo, fill=BRANCH_LO, width=int(2.6 * SS), joint="curve")

        # twig going up-left
        twig_base = (212.0 + off, self.branch_y(212) + dip * self.dip_weight(212) - 5)
        twig_tip = (166.0 + off, 404.0 + dip * self.dip_weight(166) + sway * 2.0)
        twig_mid = ((twig_base[0] + twig_tip[0]) / 2 - 12,
                    (twig_base[1] + twig_tip[1]) / 2 + 4)
        for i in range(10):
            t0, t1 = i / 10.0, (i + 1) / 10.0
            def q(t):
                x = (1 - t) ** 2 * twig_base[0] + 2 * (1 - t) * t * twig_mid[0] + t * t * twig_tip[0]
                y = (1 - t) ** 2 * twig_base[1] + 2 * (1 - t) * t * twig_mid[1] + t * t * twig_tip[1]
                return x, y
            p0, p1 = q(t0), q(t1)
            w = lerp(5.0, 1.8, (t0 + t1) / 2)
            d.line([(p0[0] * SS, p0[1] * SS), (p1[0] * SS, p1[1] * SS)],
                   fill=BRANCH, width=max(1, int(w * SS)))
        # small twig at the right end
        b2 = (392.0 + off, self.branch_y(392) + dip * self.dip_weight(392) - 5)
        t2 = (430.0 + off, 414.0 + dip * self.dip_weight(430) + sway)
        d.line([(b2[0] * SS, b2[1] * SS), (t2[0] * SS, t2[1] * SS)],
               fill=BRANCH, width=int(3.2 * SS))

        # leaves
        leaves = [
            (166.0, 405.0, -128, 42, sway * 3.0 + 0.0),
            (192.0, 436.0, -170, 34, -sway * 2.2),
            (126.0, 462.0, -150, 30, sway * 2.0),
            (430.0, 415.0, -70, 36, -sway * 2.6),
            (438.0, 447.0, -20, 30, sway * 2.2),
            (330.0, self.branch_y(330) - 10, -155, 26, sway * 1.5),
            (246.0, self.branch_y(246) - 10, -200, 24, -sway * 1.5),
        ]
        for lx, ly, ang, size, extra in leaves:
            ly += dip * self.dip_weight(lx)
            self.draw_leaf(d, lx + off, ly, ang + extra, size)

    @staticmethod
    def draw_leaf(d, x, y, deg, size):
        L, Wd = size, size * 0.46
        pts = [(0, 0), (0.22 * L, -0.50 * Wd), (0.52 * L, -0.56 * Wd),
               (0.82 * L, -0.28 * Wd), (L, 0), (0.82 * L, 0.28 * Wd),
               (0.52 * L, 0.56 * Wd), (0.22 * L, 0.50 * Wd)]
        rpts = []
        for px_, py_ in pts:
            rx_, ry_ = rot(px_, py_, deg)
            rpts.append(((x + rx_) * SS, (y + ry_) * SS))
        d.polygon(rpts, fill=LEAF, outline=LEAF_DARK)
        # vein
        v0x, v0y = rot(0.08 * L, 0, deg)
        v1x, v1y = rot(0.86 * L, 0, deg)
        d.line([((x + v0x) * SS, (y + v0y) * SS),
                ((x + v1x) * SS, (y + v1y) * SS)],
               fill=LEAF_DARK, width=max(1, int(1.4 * SS)))
        # highlight
        h0x, h0y = rot(0.25 * L, -0.22 * Wd, deg)
        h1x, h1y = rot(0.70 * L, -0.30 * Wd, deg)
        d.line([((x + h0x) * SS, (y + h0y) * SS),
                ((x + h1x) * SS, (y + h1y) * SS)],
               fill=LEAF_HI, width=max(1, int(1.2 * SS)))

    def draw_bird(self, layer, cx, cy, body_rot=0.0, wing=None,
                  fold=0.0, leg_len=0.0, tucked=True, blink=0.0,
                  tail_wag=0.0, scale=1.0):
        """wing: flap angle in degrees (None -> folded). fold in 0..1 blends
        flying wing into folded wing. Coordinates are local 480-space."""
        d = ImageDraw.Draw(layer)

        def T(x, y):
            xr, yr = rot(x * scale, y * scale, body_rot)
            return ((cx + xr) * SS, (cy + yr) * SS)

        def TP(pts):
            return [T(x, y) for x, y in pts]

        def ell(cx_, cy_, rx, ry, deg=0.0, **kw):
            d.polygon(TP(ell_pts(cx_, cy_, rx, ry, deg)), **kw)

        # legs (drawn behind the body)
        leg_color = LEG
        for sx, sy, off in ((4, 25, 0.0), (19, 23, 1.0)):
            if tucked and fold < 0.01:
                p0 = T(sx, sy)
                p1 = T(sx + 13, sy + 8)
                d.line([p0, p1], fill=leg_color, width=max(1, int(3.2 * SS * scale)))
            else:
                fl = leg_len
                if fold > 0.01 and fold < 1.0:
                    fl = leg_len
                p0 = T(sx, sy)
                p1 = T(sx, sy + fl)
                d.line([p0, p1], fill=leg_color, width=max(1, int(3.8 * SS * scale)))
                # toes
                for tx, ty in ((-8, 3), (7, 3), (1, 7)):
                    p2 = T(sx + tx * 0.8, sy + fl + ty)
                    d.line([p1, p2], fill=leg_color, width=max(1, int(2.6 * SS * scale)))

        # tail feathers (rotate around tail base)
        def tail_pts(pts):
            out = []
            for x, y in pts:
                xr, yr = rot(x - 40, y + 4, tail_wag)
                out.append((xr + 40, yr - 4))
            return out
        tails = [
            [(36, -14), (96, -28), (104, -18), (46, 2)],
            [(38, -4), (110, -6), (112, 4), (44, 8)],
            [(36, 6), (100, 14), (98, 25), (42, 16)],
        ]
        for t in tails:
            d.polygon(TP(tail_pts(t)), fill=RED_TAIL, outline=(150, 12, 22, 255))

        # body + belly
        ell(0, 0, 54, 36, -4, fill=RED)
        ell(-14, 10, 34, 21, -4, fill=RED_BELLY)
        # small shading under wing area
        ell(20, 15, 28, 14, -8, fill=(214, 40, 54, 255))

        # head
        ell(-44, -33, 27, 27, 0, fill=RED)
        ell(-52, -40, 16, 14, 0, fill=RED_BELLY)
        # beak
        d.polygon(TP([(-67, -42), (-97, -31), (-67, -25)]), fill=BEAK)
        d.polygon(TP([(-67, -30), (-89, -28), (-67, -21)]), fill=BEAK_DARK)
        # eye
        eye_ry = max(0.8, 8.6 * (1 - blink))
        d.polygon(TP(ell_pts(-53, -41, 7.6, eye_ry)), fill=EYE_WHITE)
        pup_ry = max(0.5, 4.2 * (1 - clamp(blink * 1.15)))
        d.polygon(TP(ell_pts(-55, -41, 3.7, pup_ry)), fill=EYE_BLACK)
        if blink < 0.5:
            d.polygon(TP(ell_pts(-56.2, -42.6, 1.2, 1.2)), fill=(255, 255, 255, 255))

        # wing
        shoulder = (-6.0, -16.0)
        fly_pts = [(0, 0), (14, -17), (42, -20), (72, -11),
                   (92, 0), (78, 8), (46, 13), (16, 10)]
        fold_pts = [(0, 0), (16, -12), (42, -8), (64, 2),
                    (70, 13), (48, 17), (22, 11), (4, 6)]
        ang = -50.0 if wing is None else wing
        wpts = []
        for (fx, fy), (gx, gy) in zip(fly_pts, fold_pts):
            rx_, ry_ = rot(fx, fy, ang)
            bx = lerp(rx_, gx, fold)
            by = lerp(ry_, gy, fold)
            wpts.append((shoulder[0] + bx, shoulder[1] + by))
        d.polygon(TP(wpts), fill=RED_DARK, outline=(140, 10, 20, 255))
        # feather lines
        for a, b in ((1, 6), (2, 5)):
            p0 = (shoulder[0] + lerp(0, wpts[a][0] - shoulder[0], 1), shoulder[1] + wpts[a][1] - shoulder[1])
            p1 = (shoulder[0] + wpts[b][0] - shoulder[0], shoulder[1] + wpts[b][1] - shoulder[1])
            d.line([T(*p0), T(*p1)], fill=(138, 10, 20, 255),
                   width=max(1, int(1.6 * SS * scale)))
        # wing highlight near shoulder
        if fold < 0.5:
            p0 = (shoulder[0] + 10, shoulder[1] - 8)
            p1 = (shoulder[0] + 38, shoulder[1] - 10)
            d.line([T(*p0), T(*p1)], fill=(220, 50, 60, 255),
                   width=max(1, int(2.0 * SS * scale)))

    def draw_text(self, layer, opacity=1.0):
        if opacity <= 0.0:
            return
        d = ImageDraw.Draw(layer)
        a = int(255 * clamp(opacity))
        text = "whywalk"
        spacing = int(5.5 * SS)
        widths = []
        for ch in text:
            bb = d.textbbox((0, 0), ch, font=self.font)
            widths.append(bb[2] - bb[0])
        total = sum(widths) + spacing * (len(text) - 1)
        x = (self.swidth - total) / 2
        y = int(636 * SS)
        red = (230, 57, 70, a)
        light = (238, 242, 248, a)
        for i, ch in enumerate(text):
            c = red if ch == "y" else light
            # trick: draw text on a temp layer to apply alpha cleanly
            tmp = Image.new("RGBA", (self.swidth, SH), (0, 0, 0, 0))
            td = ImageDraw.Draw(tmp)
            td.text((x, y), ch, font=self.font, fill=c)
            layer.alpha_composite(tmp)
            x += widths[i] + spacing
        # red underline accent
        line_w = int(44 * SS)
        d.rounded_rectangle([(self.swidth - line_w) / 2, int(700 * SS),
                             (self.swidth + line_w) / 2, int(704 * SS)],
                            radius=int(2 * SS), fill=(230, 57, 70, int(a * 0.9)))

    def render_part0_frame(self, f):
        layer = self.bg.copy()
        # branch motion
        dip = 0.0
        if f >= CONTACT_FRAME:
            t = f - CONTACT_FRAME
            dip = 14.0 * math.exp(-0.26 * t) * math.sin(2 * math.pi * t / 10.0)
        self.draw_branch(layer, dip=dip, sway=0.0)

        # flight path
        if f <= 22:
            t = f / 22.0
            u = ease_out(t)
            sx, sy = 600.0 + self.off, 640.0
            qx, qy = 490.0 + self.off, 250.0
            ex, ey = 335.0 + self.off, 400.0
            x = (1 - u) ** 2 * sx + 2 * (1 - u) * u * qx + u * u * ex
            y = (1 - u) ** 2 * sy + 2 * (1 - u) * u * qy + u * u * ey
            # heading: derivative of quadratic bezier
            dx = 2 * (1 - u) * (qx - sx) + 2 * u * (ex - qx)
            dy = 2 * (1 - u) * (qy - sy) + 2 * u * (ey - qy)
            body_rot = clamp(math.degrees(math.atan2(dy, -dx)) * 0.35, -18, 14)
            phase = 2 * math.pi * f / 6.0
            wing = -10 + 52 * math.sin(phase)
            fold = 0.0
            tucked = True
            leg_len = 0.0
            blink = 0.0
            tail_wag = 4.0 * math.sin(phase + 0.8)
        elif f <= 26:
            # flare and reach for the branch
            t = (f - 22) / 4.0
            te = smooth(t)
            x = lerp(335.0 + self.off, BIRD_FINAL[0] + self.off, te)
            y = lerp(400.0, BIRD_FINAL[1], te)
            body_rot = lerp(6.0, -4.0, te)
            phase = 2 * math.pi * (22 / 6.0) + 2 * math.pi * (f - 22) / 8.0
            wing = lerp(40.0, -48.0, te)
            fold = 0.0
            tucked = t < 0.35
            leg_len = lerp(8.0, 22.6, te)
            blink = 0.0
            tail_wag = 4.0 * math.sin(phase)
        else:
            # landed
            t = f - CONTACT_FRAME
            x, y = BIRD_FINAL[0] + self.off, BIRD_FINAL[1] + dip
            body_rot = lerp(-4.0, 0.0, smooth(clamp(t / 6.0))) - 1.5 * clamp(t / 10.0)
            # wings fold over frames 27..34
            ft = smooth(clamp((f - 26) / 7.0))
            fold = ft
            wing = lerp(-48.0, 18.0, ft)
            tucked = False
            leg_len = 22.6
            blink = 0.0
            tail_wag = 5.0 * math.sin(t * 1.6) * math.exp(-0.22 * t)
            # little landing squash
            y += 2.0 * math.exp(-0.5 * t) * math.cos(t * 1.8)

        self.draw_bird(layer, x, y, body_rot=body_rot, wing=wing, fold=fold,
                       leg_len=leg_len, tucked=tucked, blink=blink,
                       tail_wag=tail_wag)
        text_op = smooth(clamp((f - 29) / 8.0))
        self.draw_text(layer, text_op)
        return layer.convert("RGB").resize((W, H), Image.LANCZOS)

    def render_part1_frame(self, i):
        layer = self.bg.copy()
        ph = 2 * math.pi * i / PART1_FRAMES
        sway = math.sin(ph)
        self.draw_branch(layer, dip=0.6 * math.sin(ph + 0.6), sway=sway)
        bob = 1.2 * math.sin(ph)
        x = BIRD_FINAL[0] + self.off + 0.6 * math.sin(ph + 0.4)
        y = BIRD_FINAL[1] + bob
        blink = 0.0
        if i in (8, 9):
            blink = 0.55
        elif i == 10:
            blink = 0.15
        self.draw_bird(layer, x, y, body_rot=-1.5 + 0.8 * math.sin(ph),
                       wing=18.0 + 2.5 * math.sin(ph + 0.5), fold=1.0,
                       leg_len=22.6, tucked=False, blink=blink,
                       tail_wag=3.5 * math.sin(ph + 0.7))
        self.draw_text(layer, 1.0)
        return layer.convert("RGB").resize((W, H), Image.LANCZOS)


def frame_png_bytes(img):
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def write_zip(path, desc, frames_by_part):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_STORED) as zf:
        zi = zipfile.ZipInfo("desc.txt", date_time=(2026, 12, 21, 0, 0, 0))
        zf.writestr(zi, desc.encode("ascii"))
        for part, frames in frames_by_part.items():
            zi = zipfile.ZipInfo(part + "/", date_time=(2026, 12, 21, 0, 0, 0))
            zi.external_attr = 0o40755 << 16
            zf.writestr(zi, b"")
            for idx, img in enumerate(frames):
                data = frame_png_bytes(img)
                zi = zipfile.ZipInfo("%s/%s_%04d.png" % (part, part, idx),
                                     date_time=(2026, 12, 21, 0, 0, 0))
                zi.compress_type = zipfile.ZIP_STORED
                zf.writestr(zi, data)


def main():
    preview_only = "--preview" in sys.argv
    scene = Scene()
    p0 = []
    for f in range(PART0_FRAMES):
        img = scene.render_part0_frame(f)
        p0.append(img)
        if f % 6 == 0:
            print("part0", f, flush=True)
    p1 = []
    for i in range(PART1_FRAMES):
        p1.append(scene.render_part1_frame(i))
    print("part1 done", flush=True)

    desc = "%d %d %d\np 1 0 part0\np 0 0 part1\n" % (W, H, FPS)
    zip_path = os.path.join(OUT_DIR, "whywalk-bootanimation-480.zip")
    write_zip(zip_path, desc, {"part0": p0, "part1": p1})
    print("wrote", zip_path, os.path.getsize(zip_path), "bytes")

    # static wallpaper (960x800, like framework-res default_wallpaper.jpg)
    wscene = Scene(width=960)
    wlayer = wscene.bg.copy()
    wscene.draw_branch(wlayer, dip=0.0, sway=0.0)
    wscene.draw_bird(wlayer, BIRD_FINAL[0] + wscene.off, BIRD_FINAL[1],
                     body_rot=-1.5, wing=18.0, fold=1.0, leg_len=22.6,
                     tucked=False, blink=0.0, tail_wag=0.0)
    wscene.draw_text(wlayer, 1.0)
    wall = wlayer.convert("RGB").resize((960, 800), Image.LANCZOS)
    wall_path = os.path.join(OUT_DIR, "whywalk-wallpaper-960x800.jpg")
    wall.save(wall_path, "JPEG", quality=93, optimize=True)
    print("wrote", wall_path, os.path.getsize(wall_path), "bytes")
    wall480_path = os.path.join(OUT_DIR, "whywalk-wallpaper-480x800.jpg")
    wall.crop((240, 0, 720, 800)).save(wall480_path, "JPEG", quality=93, optimize=True)

    # previews for inspection
    sheet_frames = [0, 4, 8, 12, 16, 20, 24, 27, 30, 34, 38, 41]
    tw, th = 160, 267
    sheet = Image.new("RGB", (tw * 6, th * 2), (0, 0, 0))
    for k, idx in enumerate(sheet_frames):
        thumb = p0[idx].resize((tw, th), Image.LANCZOS)
        sheet.paste(thumb, ((k % 6) * tw, (k // 6) * th))
    sheet.save(os.path.join(OUT_DIR, "preview-sheet.png"))
    gif_frames = []
    for i in range(PART0_FRAMES):
        gif_frames.append(p0[i].resize((240, 400), Image.LANCZOS))
    for i in range(0, PART1_FRAMES, 2):
        gif_frames.append(p1[i].resize((240, 400), Image.LANCZOS))
    gif_frames[0].save(os.path.join(OUT_DIR, "preview.gif"), save_all=True,
                       append_images=gif_frames[1:], duration=int(1000 / FPS),
                       loop=0, optimize=True)
    print("done")


if __name__ == "__main__":
    main()
