"""Episode 51: Your hand warmer has no battery. What makes it hot? (Iron powder rusting in air. A nail does the same, too
slowly to feel; powder has more surface, salt and water speed it up. Twist: the jerky packet; an airtight bag pauses it.)"""
import random
from hm.core import *
from hm.props import *
import hm.core as core

DARK = "#0F172A"
IRON, IRON_L, RUST, HOT = "#64748B", "#94A3B8", "#C2410C", "#FB923C"
CLOTH, CLOTH_D = "#F1F5F9", "#CBD5E1"
PX, PY = 540, 830                 # the hero pouch
_r = random.Random(11)
RN = [(_r.random(), _r.random(), _r.random(), _r.uniform(0, 6.28)) for _ in range(400)]


def win(t, a0, a1, d=0.3):
    return ease(pr(t, a0 - 0.15, d)) * (1 - ease(pr(t, a1 - 0.15, d)))


def sc_in(t, t0): return back(pr(t, t0 - 0.15, 0.35))


def tag(c, t, s, x, y, col, t0, t1, a, size=40):
    w = win(t, t0 - 0.05, t1)
    if w > 0: pill(c, s, x, y, size, DARK, col, a=a * w, outline=col, pad=22, sc=sc_in(t, t0))


def ci(c, x, y, r, col, a=1.0):
    c.new_sub_path(); c.arc(x, y, r, 0, 2 * math.pi); fill(c, col, a); c.fill()


def o2(c, x, y, s, a, rot=0.0):
    """one oxygen molecule"""
    if a <= 0 or s <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); safe_scale(c, s, s)
    glow(c, 0, 0, 48, CYAN, 0.4 * a)
    ci(c, -12, 0, 17, "#0EA5E9", a); ci(c, 12, 0, 17, CYAN, a); ci(c, 7, -6, 5, WHITE, 0.8 * a)
    c.restore()


def heat(c, tt, x, y, w, a, n=5, h=190, col=HOT):
    """wavy heat lines rising from (x, y)"""
    if a <= 0: return
    c.set_line_cap(cairo.LINE_CAP_BUTT); c.set_line_width(13)
    rgb = hexc(col)[:3]
    for k in range(n):
        x0 = x + (k - (n - 1) / 2) * w / max(1, n - 1)
        f = (tt * 0.6 + k * 0.37) % 1
        y0 = y - f * 70
        for i in range(24):
            u0, u1 = i / 24, (i + 1) / 24
            al = math.sin(math.pi * (u0 + 0.04)) * math.sin(math.pi * f) * a
            c.set_source_rgba(*rgb, max(0, al))
            c.move_to(x0 + 15 * math.sin(u0 * 7 + tt * 3 + k), y0 - u0 * h); c.line_to(x0 + 15 * math.sin(u1 * 7 + tt * 3 + k), y0 - u1 * h); c.stroke()


def pouch(c, x, y, s, a, hot=1.0, tt=0.0, face=True):
    """the fabric warmer, 440 x 560 at s = 1"""
    if a <= 0: return
    c.save(); c.translate(x, y); safe_scale(c, s, s)
    pulse = 0.85 + 0.15 * math.sin(tt * 4)
    glow(c, 0, 0, 520, "#F97316", 0.75 * hot * a * pulse)
    c.push_group()
    rr(c, -220, -280, 440, 560, 38); fill(c, CLOTH_D); c.fill()
    rr(c, -196, -254, 392, 508, 40)
    g = cairo.RadialGradient(0, 20, 20, 0, 20, 330)
    m = lerp_col(CLOTH, "#FB923C", hot * pulse); e = lerp_col(CLOTH, "#FED7AA", hot)
    g.add_color_stop_rgba(0, *m); g.add_color_stop_rgba(1, *e); c.set_source(g); c.fill()
    for j in range(11):                    # the tiny holes
        for i in range(9):
            ci(c, -168 + i * 42, -222 + j * 44, 4, "#94A3B8", 0.8)
    c.set_line_width(5); c.set_dash([14, 10]); fill(c, "#94A3B8", 0.9); rr(c, -208, -268, 416, 536, 32); c.stroke(); c.set_dash([])
    if face:
        rr(c, -140, -62, 280, 124, 26); fill(c, RED if hot > 0.5 else "#64748B"); c.fill()
        text(c, "HAND", 0, -8, 46, WHITE, "black"); text(c, "WARMER", 0, 42, 46, WHITE, "black")
    c.pop_group_to_source(); c.paint_with_alpha(a)
    c.restore()


def mitten(c, x, y, s, side, a):
    """mitten gripping from the side. side = -1 left, 1 right"""
    if a <= 0: return
    c.save(); c.translate(x, y); safe_scale(c, s * side, s); c.push_group()
    c.save(); c.rotate(-0.15)
    rr(c, 90, 60, 170, 330, 40); fill(c, "#B91C1C"); c.fill()                       # sleeve side
    rr(c, 70, 200, 210, 100, 30); fill(c, WHITE); c.fill()                           # cuff
    rr(c, 60, -190, 210, 400, 100); fill(c, "#DC2626"); c.fill()
    c.save(); c.translate(80, 40); c.rotate(-0.75); rr(c, -45, -150, 90, 200, 45); fill(c, "#EF4444"); c.fill(); c.restore()   # thumb over the edge
    c.set_line_width(8); fill(c, "#FCA5A5", 0.8)
    for k in range(3): c.move_to(110, -90 + 60 * k); c.line_to(165, -60 + 60 * k); c.line_to(220, -90 + 60 * k); c.stroke()
    c.restore()
    c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()


def battery(c, x, y, s, a):
    if a <= 0 or s <= 0: return
    c.save(); c.translate(x, y); safe_scale(c, s, s)
    rr(c, -22, -118, 44, 30, 8); fill(c, "#CBD5E1", a); c.fill()
    rr(c, -55, -95, 110, 200, 16); fill(c, "#334155", a); c.fill()
    rr(c, -55, -95, 110, 66, 16); fill(c, AMBER, a); c.fill()
    text(c, "+", 0, -38, 70, DARK, "black", a=a)
    c.restore()


def thermo(c, x, y, h, v, a):
    """thermometer, y = bottom bulb"""
    if a <= 0: return
    rr(c, x - 24, y - h, 48, h, 24); fill(c, "#1E293B", a); c.fill_preserve(); c.set_line_width(5); fill(c, WHITE, a); c.stroke()
    col = lerp_col(CYAN, RED, v)
    ci(c, x, y + 10, 42, WHITE, a); ci(c, x, y + 10, 34, col, a)
    hh = (h - 24) * lerp(0.12, 1, v); rr(c, x - 12, y - hh, 24, hh + 10, 12); fill(c, col, a); c.fill()
    for k in range(5):
        yy = y - h * (0.2 + 0.16 * k); c.move_to(x + 32, yy); c.line_to(x + 54, yy); c.set_line_width(5); fill(c, MUTED, a); c.stroke()


def hero(c, t, tt, a, hot=1.0, grip=1.0):
    pouch(c, PX, PY, 1.0, a, hot, tt)
    heat(c, tt, PX, PY - 260, 340, a * hot, 5, 170)
    g = (1 - grip) * 420
    mitten(c, PX - 175 - g, PY + 110, 1.0, -1, a * cl(grip * 2)); mitten(c, PX + 175 + g, PY + 110, 1.0, 1, a * cl(grip * 2))


def grain(c, x, y, r, k, rust, a):
    """one irregular iron grain"""
    ph = RN[k % 400][3]
    c.new_path()
    for i in range(7):
        q = ph + i * math.pi * 2 / 7; rad = r * (0.82 + 0.3 * RN[(k * 7 + i) % 400][0])
        c.line_to(x + rad * math.cos(q), y + rad * math.sin(q))
    c.close_path(); fill(c, lerp_col(IRON if k % 2 else "#7C8BA1", RUST if k % 2 else "#EA580C", rust), a); c.fill()
    ci(c, x - r * 0.25, y - r * 0.3, r * 0.2, lerp_col(WHITE, "#FED7AA", rust), 0.7 * a)


def nail(c, x, y, s, rust, a):
    c.save(); c.translate(x, y); safe_scale(c, s, s); c.rotate(-0.32); c.push_group()
    c.move_to(-330, -30); c.line_to(300, -30); c.line_to(390, 0); c.line_to(300, 30); c.line_to(-330, 30); c.close_path()
    g = cairo.LinearGradient(0, -30, 0, 30); g.add_color_stop_rgb(0, *hexc("#CBD5E1")[:3]); g.add_color_stop_rgb(1, *hexc("#64748B")[:3])
    c.set_source(g); c.fill_preserve()
    c.save(); c.clip()
    for k in range(60):
        u, v, w, ph = RN[k + 50]
        r = (14 + 30 * w) * cl(rust * 1.8 - v * 0.8)
        if r > 0: ci(c, -330 + 700 * u, -34 + 68 * v, r, RUST if k % 2 else "#9A3412", 0.9)
    c.restore(); c.new_path()
    rr(c, -372, -88, 48, 176, 16); fill(c, lerp_col("#94A3B8", "#9A3412", rust * 0.7)); c.fill()
    c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()


def jerky_piece(c, x, y, s, rot, a, k):
    c.save(); c.translate(x, y); c.rotate(rot); safe_scale(c, s, s)
    c.move_to(-120, -30); c.curve_to(-70, -62, 40, -20, 125, -42); c.curve_to(140, 0, 118, 30, 100, 42)
    c.curve_to(30, 22, -50, 64, -118, 36); c.close_path(); fill(c, "#7C2D12" if k % 2 else "#8B3A1A", a); c.fill()
    c.set_line_width(6); fill(c, "#B45309", 0.7 * a); c.move_to(-88, -4); c.curve_to(-30, -22, 30, 14, 96, -8); c.stroke()
    c.restore()


def drop(c, x, y, s, a):
    c.save(); c.translate(x, y); safe_scale(c, s, s)
    c.move_to(0, -52); c.curve_to(10, -20, 34, 0, 34, 22); c.arc(0, 22, 34, 0, math.pi); c.curve_to(-34, 0, -10, -20, 0, -52); c.close_path()
    fill(c, "#38BDF8", a); c.fill(); ci(c, -10, 24, 8, WHITE, 0.7 * a); c.restore()


def zipbag(c, x, y, a, closed):
    """clear bag 620 x 800; closed 0..1 slides the zipper"""
    if a <= 0: return
    x0, y0 = x - 310, y - 420
    rr(c, x0, y0, 620, 830, 26); fill(c, "#7DD3FC", 0.16 * a); c.fill_preserve(); c.set_line_width(7); fill(c, "#BAE6FD", 0.9 * a); c.stroke()
    c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND); fill(c, WHITE, 0.30 * a)
    c.move_to(x0 + 46, y0 + 180); c.line_to(x0 + 46, y0 + 560); c.stroke()
    zy = y0 + 70
    c.set_line_width(16); fill(c, "#475569", a); c.move_to(x0 + 14, zy); c.line_to(x0 + 606, zy); c.stroke()
    zx = lerp(x0 + 20, x0 + 600, closed)
    if closed > 0.01: fill(c, GREEN, a); c.move_to(x0 + 14, zy); c.line_to(zx, zy); c.stroke()
    rr(c, zx - 28, zy - 34, 56, 68, 14); fill(c, GREEN, a); c.fill()


def draw(c, t):
    A = 1 - cta_amount(t); T = core.TOTAL
    op, ru, na, po, je, lo = [S(k) for k in ("open", "rust", "nail", "powder", "jerky", "loop")]

    # ===== hook =====
    a = A * (1 - ease(pr(t, op - 0.15, 0.3)))
    if a > 0:
        hero(c, t, t, a)
        t0 = wt("hook", "battery") - 0.15
        w = win(t, t0, wt("hook", "hot"))
        if w > 0:
            battery(c, 540, 1130, 1.15 * sc_in(t, t0), a * w)
            cross(c, 540, 1130, 220 * pr(t, t0 + 0.35, 0.2) + 0.1, RED, a=a * w * (1 if t > t0 + 0.35 else 0), lw=28)
        q = win(t, wt("hook", "what's"), op)
        for x, d in ((110, 0), (970, 0.25)):
            text(c, "?", x, 640 + 14 * math.sin(t * 5 + d * 9), 190 * sc_in(t, wt("hook", "what's") + d) + 1, YEL, "black", a=a * q)

    # ===== tear the wrapper, air gets in =====
    a = A * win(t, op, ru)
    if a > 0:
        tear = eio(pr(t, wt("open", "tear"), 0.45)); slide = eio(pr(t, wt("open", "wrapper") + 0.05, 0.6))
        hot = 0.75 * ease(pr(t, wt("open", "slips"), 1.4))
        zoom = ease(pr(t, wt("open", "tiny") - 0.25, 0.45))
        pouch(c, PX, PY + 20, 1.0, a, hot, t)
        if slide < 1:                      # plastic wrapper, slides down and away
            c.save(); c.translate(0, slide * 700); wa = a * (1 - slide)
            rr(c, PX - 262, PY - 250, 524, 600, 18); fill(c, "#1D4ED8", wa); c.fill()
            c.set_line_width(10); fill(c, "#93C5FD", 0.5 * wa); c.move_to(PX - 215, PY - 170); c.line_to(PX - 215, PY + 270); c.stroke()
            text(c, "SEALED", PX, PY + 20, 78, WHITE, "black", a=wa); text(c, "AIRTIGHT WRAPPER", PX, PY + 82, 38, "#BFDBFE", "xbold", a=wa)
            c.restore()
        c.save(); c.translate(PX + 520 * tear, PY - 290 - 170 * math.sin(tear * 2.2)); c.rotate(0.9 * tear)
        ta = a * (1 - ease(pr(t, wt("open", "wrapper") + 0.2, 0.4)))
        c.move_to(-262, -50); c.line_to(262, -50); c.line_to(262, 42)
        for k in range(12): c.line_to(262 - 43.6 * (k + 1), 42 if k % 2 else 62)
        c.close_path(); fill(c, "#2563EB", ta); c.fill(); c.restore()
        air = ease(pr(t, wt("open", "air") - 0.2, 0.3))
        for k in range(22):
            u, v, w, ph = RN[k]
            f = (v + (t - op) * 0.62) % 1
            q = ph; R = lerp(560, 120, f)
            x, y = PX + R * math.cos(q) * 0.95, PY + 20 + R * math.sin(q)
            o2(c, x, y, 0.95 * (1 - 0.5 * pr(f, .75, .25)), a * air * min(1, f * 6, (1 - f) * 5) * (1 - 0.7 * zoom), ph + t)
        if zoom > 0:                       # close-up of the holes
            c.save(); c.translate(540, 850); safe_scale(c, zoom, zoom)
            ci(c, 0, 0, 352, YEL, a); c.new_sub_path(); c.arc(0, 0, 338, 0, 2 * math.pi); c.clip()
            fill(c, "#FED7AA", a); c.paint()
            for i in range(-4, 5):         # weave
                c.set_line_width(5); fill(c, "#FDBA74", 0.8 * a); c.move_to(i * 85, -340); c.line_to(i * 85, 340); c.move_to(-340, i * 85); c.line_to(340, i * 85); c.stroke()
            hs = [(-170, -130), (0, -170), (170, -120), (-190, 60), (0, 30), (185, 70), (-95, 215), (100, 220)]
            for x, y in hs: ci(c, x, y, 46, "#7C2D12", a); ci(c, x, y + 4, 38, "#1C0A04", a)
            for k, (x, y) in enumerate(hs):
                f = (t * 1.3 + k * 0.29) % 1
                o2(c, x + 90 * (1 - f) * math.cos(k * 2.1), y - 120 * (1 - f), lerp(1.5, 0.55, f), a * min(1, f * 5, (1 - f) * 4), t * 2 + k)
            c.restore()
        tag(c, t, "AIR (OXYGEN)", 540, 385, CYAN, wt("open", "air"), wt("open", "tiny") - 0.2, A, 44)
        tag(c, t, "TINY HOLES", 540, 1255, YEL, wt("open", "tiny"), ru, A, 46)

    # ===== inside: iron powder rusts =====
    a = A * win(t, ru, na)
    if a > 0:
        x0, y0, w0, h0 = 110, 430, 700, 850
        rr(c, x0, y0, w0, h0, 50); fill(c, "#1E293B", a); c.fill_preserve(); c.set_line_width(16); fill(c, CLOTH_D, a); c.stroke()
        th = wt("rust", "hits"); tr = wt("rust", "rust")
        hot = ease(pr(t, th, 1.6))
        glow(c, 460, 960, 480, "#F97316", 0.6 * hot * a)
        c.save(); rr(c, x0 + 8, y0 + 8, w0 - 16, h0 - 16, 44); c.clip()
        k = 0
        for j in range(9):
            for i in range(11):
                u, v, w, ph = RN[k]
                gx = 150 + i * 64 + (32 if j % 2 else 0) + 10 * (u - .5); gy = 1240 - j * 58 + 10 * (v - .5)
                fall = eout(pr(t, ru - 0.05 + 0.35 * v, 0.5)); gy = lerp(gy - 260, gy, fall)
                depth = (8 - j) / 8                          # the top rusts first
                rs = ease(pr(t, th + depth * 1.0 + 0.25 * w, 0.45))
                if rs * (1 - rs) > 0.01: glow(c, gx, gy, 90, YEL, 0.6 * a * rs * (1 - rs) * 4)
                grain(c, gx, gy, 37, k, rs, a); k += 1
        c.restore()
        ox = ease(pr(t, wt("rust", "oxygen") - 0.15, 0.3))
        for k in range(16):
            u, v, w, ph = RN[k + 30]
            f = (v + (t - ru) * 0.9) % 1
            o2(c, 170 + 580 * u, lerp(380, 740, f), 1.15, a * ox * min(1, f * 6, (1 - f) * 7), ph + t * 2)
        heat(c, t, 460, 640, 460, a * hot * 0.9, 5, 170)
        thermo(c, 920, 1170, 600, 0.95 * hot, a * ease(pr(t, th - 0.3, 0.3)))
        tag(c, t, "IRON POWDER", 460, 560, WHITE, wt("rust", "iron"), wt("rust", "oxygen") - 0.1, A, 48)
        tag(c, t, "RUST = HEAT", 460, 340, HOT, tr - 0.1, na, A, 52)
        tag(c, t, "OXYGEN", 460, 340, CYAN, wt("rust", "oxygen"), tr - 0.15, A, 46)

    # ===== a nail does it too, slowly =====
    a = A * win(t, na, po)
    if a > 0:
        rs = 0.15 + 0.85 * ease(pr(t, na + 0.1, 2.2))
        nail(c, 480, 820, 1.0, rs, a * 1)
        for k in range(9):
            u, v, w, ph = RN[k + 90]
            f = (v + t * 0.45) % 1; px = 200 + 560 * u; ty = 820 - (px - 480) * 0.33
            o2(c, px, lerp(ty - 330, ty - 40, f), 1.0, a * min(1, f * 5, (1 - f) * 5), ph + t)
        hw = ease(pr(t, wt("nail", "heat") - 0.1, 0.3))
        heat(c, t * 0.5, 600, 1120, 260, a * hw * 0.7, 3, 110)
        thermo(c, 920, 1170, 600, 0.05 + 0.03 * math.sin(t * 3), a * ease(pr(t, na + 0.2, 0.3)))
        # calendar flipping: days and days
        cal = win(t, wt("nail", "just") - 0.1, po)
        if cal > 0:
            s = sc_in(t, wt("nail", "just")); c.save(); c.translate(250, 1140); safe_scale(c, s, s)
            rr(c, -110, -110, 220, 220, 22); fill(c, WHITE, a * cal); c.fill(); rr(c, -110, -110, 220, 62, 22); fill(c, RED, a * cal); c.fill()
            text(c, "DAY", 0, -66, 40, WHITE, "black", a=a * cal); text(c, str(1 + int(max(0, t - wt("nail", "just")) * 14)), 0, 68, 104, DARK, "black", a=a * cal)
            c.restore()
        tag(c, t, "ALSO MAKES HEAT", 480, 440, HOT, wt("nail", "makes"), wt("nail", "just"), A, 46)
        tag(c, t, "TOO SLOW TO FEEL", 480, 440, CYAN, wt("nail", "too", 1), po, A, 46)

    # ===== same iron, far more surface =====
    a = A * win(t, po, je)
    if a > 0:
        sp = eio(pr(t, wt("powder", "powder") - 0.05, 0.75)); ts = wt("powder", "salt"); tu = wt("powder", "speeds")
        n = 7; gap = lerp(58, 100, sp); cx, cy = 540, 850
        hot = ease(pr(t, tu - 0.1, 0.7)); slow = 0.30 * ease(pr(t, wt("powder", "more"), 0.8))
        glow(c, cx, cy, 560, "#F97316", 0.7 * hot * a)
        edge = ease(pr(t, wt("powder", "surface") - 0.45, 0.4)) * (1 - hot)
        for j in range(n):
            for i in range(n):
                k = j * n + i
                x = cx + (i - 3) * gap + 8 * sp * math.sin(t * 3 + k); y = cy + (j - 3) * gap + 8 * sp * math.cos(t * 2.6 + k)
                r = 30; rs = max(slow, hot)
                c.save(); c.translate(x, y); c.rotate(sp * (RN[k][3] - 3.1) * 0.25)
                rr(c, -r, -r, 2 * r, 2 * r, 3 + 11 * sp); fill(c, lerp_col(IRON_L if (i + j) % 2 and sp > 0.02 else "#8492A6", RUST if k % 2 else "#EA580C", rs), a); c.fill_preserve()
                fill(c, YEL, a * edge * sp); c.set_line_width(6); c.stroke(); c.restore()
        if sp > 0.3:
            for k in range(26):            # oxygen threads through every gap
                u, v, w, ph = RN[k + 130]
                f = (v + t * 0.6) % 1; lane = int(u * 6) - 3 + 0.5
                p, q = cx + lane * gap, lerp(cy - 420, cy + 400, f)
                if k % 2: p, q = lerp(cx - 440, cx + 440, f), cy + lane * gap
                o2(c, p, q, 0.72, a * sp * min(1, f * 6, (1 - f) * 6), ph + t)
        sa = win(t, ts - 0.1, tu + 0.55)
        for k in range(20):
            u, v, w, ph = RN[k + 200]
            f = pr(t, ts - 0.1 + 0.55 * v, 0.6)
            if 0 < f < 1:
                x, y = 200 + 680 * u, lerp(400, 900 + 200 * w, f * f)
                if k % 2: drop(c, x, y, 0.9, a * sa * min(1, (1 - f) * 5))
                else:
                    c.save(); c.translate(x, y); c.rotate(ph + f * 4); rr(c, -17, -17, 34, 34, 5); fill(c, WHITE, a * sa * min(1, (1 - f) * 5)); c.fill(); c.restore()
        heat(c, t, cx, 560, 620, a * hot, 6, 190)
        tag(c, t, "ONE SOLID CHUNK", 540, 1260, MUTED, po, wt("powder", "powder") + 0.25, A, 44)
        tag(c, t, "WAY MORE SURFACE", 540, 1260, YEL, wt("powder", "way"), ts - 0.05, A, 48)
        tag(c, t, "+ SALT + WATER", 540, 1260, CYAN, ts, tu, A, 48)
        tag(c, t, "FAST ENOUGH TO FEEL", 540, 1260, HOT, tu + 0.05, je, A, 46)

    # ===== the jerky packet =====
    a = A * win(t, je, lo)
    if a > 0:
        x0, y0 = 150, 430
        te = wt("jerky", "eating"); ts = wt("jerky", "often")
        rr(c, x0, y0, 780, 860, 34); fill(c, "#92400E", a); c.fill()
        c.rectangle(x0, y0 + 26, 780, 16); fill(c, "#78350F", a); c.fill()
        text(c, "BEEF JERKY", 540, y0 + 128, 84, YEL, "black", a=a)
        rr(c, x0 + 50, y0 + 170, 680, 640, 40); fill(c, "#1C1917", a); c.fill_preserve(); c.set_line_width(8); fill(c, YEL, a * 0.7); c.stroke()
        c.save(); rr(c, x0 + 54, y0 + 174, 672, 632, 36); c.clip()
        for k, (x, y, r) in enumerate(((340, 700, .4), (740, 690, -.3), (300, 1010, -.5), (790, 1010, .5), (400, 1170, .12), (690, 1175, -.15))):
            jerky_piece(c, x, y, 1.05, r, a, k)
        c.restore()
        px, py = 540, 910; pk = sc_in(t, wt("jerky", "packet"))
        eat = ease(pr(t, te - 0.1, 1.0))
        for k in range(20):                # leftover oxygen in the bag gets swallowed
            u, v, w, ph = RN[k + 230]
            q = pr(t, te - 0.15 + 0.7 * v, 0.45)
            x, y = 250 + 580 * u + 14 * math.sin(t * 2 + ph), 640 + 560 * w + 14 * math.cos(t * 2.3 + ph)
            x, y = lerp(x, px, q * q), lerp(y, py, q * q)
            o2(c, x, y, lerp(1.0, 0.3, q), a * (1 - pr(q, 0.8, 0.2)) * ease(pr(t, je + 0.1, 0.3)), ph + t)
        same = ease(pr(t, ts, 0.6))
        glow(c, px, py, 330, "#F97316", 0.6 * same * a)
        c.save(); c.translate(px, py); c.rotate(-0.08 + 0.03 * math.sin(t * 9) * eat); safe_scale(c, pk, pk)
        rr(c, -150, -120, 300, 240, 16); fill(c, WHITE, a); c.fill_preserve(); fill(c, CLOTH_D, a); c.set_line_width(6); c.stroke()
        ta = 1 - same
        text(c, "DO NOT", 0, -10, 58, RED, "black", a=a * ta); text(c, "EAT", 0, 56, 64, RED, "black", a=a * ta)
        if same > 0:                       # see-through: iron grains
            c.save(); rr(c, -132, -102, 264, 204, 12); c.clip()
            for k in range(35):
                grain(c, -120 + (k % 7) * 40, -84 + (k // 7) * 42, 24, k, eat, a * same)
            c.restore()
        c.restore()
        tag(c, t, "IRON POWDER, AGAIN", 540, 1130, HOT, wt("jerky", "same"), te - 0.05, A, 46)
        tag(c, t, "OXYGEN GONE = STAYS FRESH", 540, 1130, GREEN, wt("jerky", "oxygen"), lo, A, 42)

    # ===== loop: seal it, it pauses; air back, it heats =====
    a = A * ease(pr(t, lo - 0.15, 0.35))
    if a > 0:
        tz, tp, tl = wt("loop", "zip"), wt("loop", "pauses"), wt("loop", "let")
        zipd = eio(pr(t, wt("loop", "airtight") - 0.1, 0.75)); off = eio(pr(t, tl - 0.1, 0.6))
        hot = max(1 - 0.95 * ease(pr(t, wt("loop", "bag"), 0.9)), ease(pr(t, wt("loop", "in", 1), 1.0)) if t > tl else 0)
        inb = eio(pr(t, tz - 0.1, 0.6)); s = lerp(1.0, 0.92, inb * (1 - off))
        bx = 60 * inb * (1 - off)
        grip = ease(pr(t, wt("loop", "heats") - 0.1, 0.6))
        if s < 0.999 or grip == 0:
            pouch(c, PX, PY + bx, s, a, hot, t - T); heat(c, t - T, PX, PY - 260, 340, a * hot * (1 - 0.9 * inb * (1 - off)), 5, 170)
        else: hero(c, t, t - T, a, hot, grip)
        zipbag(c, 540, 880 + 700 * off + (1 - inb) * 500, a * inb * (1 - off), zipd)
        for k in range(18):
            u, v, w, ph = RN[k + 260]
            if t < tl:                     # locked out: bounces around outside the bag
                sd = -1 if k % 2 else 1
                o2(c, 540 + sd * (400 + 70 * abs(math.sin(t * 2.2 + ph))), 480 + 780 * w, 1.0, a * inb, ph + t)
            else:
                f = (v + (t - tl) * 0.7) % 1; R = lerp(560, 130, f)
                o2(c, PX + R * math.cos(ph) * 0.95, PY + R * math.sin(ph), 1.0, a * min(1, f * 6, (1 - f) * 5) * (1 - ease(pr(t, T - 1.0, 0.5))), ph + t)
        w = win(t, tp - 0.1, tl)
        if w > 0:
            c.save(); c.translate(540, 1140); q = sc_in(t, tp); safe_scale(c, q, q); ci(c, 0, 0, 86, DARK, a * w)
            c.new_sub_path(); c.arc(0, 0, 86, 0, 2 * math.pi); c.set_line_width(9); fill(c, CYAN, a * w); c.stroke()
            for q in (-1, 1): rr(c, q * 24 - 12, -38, 24, 76, 6); fill(c, CYAN, a * w); c.fill()
            c.restore()

    # ===== titles =====
    L1, L2 = "NO BATTERY", "SO WHY IS IT HOT?"
    hook_title(c, t, L1, L2, op)
    b = ease(pr(t, T - 0.75, 0.4))
    if b > 0:
        text(c, L1, 540, 250, 74, WHITE, "black", a=A * b); text(c, L2, 540, 345, 66, YEL, "black", a=A * b)
    for lid, lab, col in (("open", "JUST ADD AIR", CYAN), ("rust", "INSIDE THE POUCH", HOT), ("nail", "AN ORDINARY NAIL", MUTED),
                          ("powder", "SAME IRON, IN PIECES", YEL), ("jerky", "YOU'VE SEEN IT BEFORE", GREEN)):
        scene_label(c, t, lid, lab, col)
    lb = win(t, lo + 0.15, tl_ := wt("loop", "let"))
    if lb > 0: pill(c, "NO AIR, NO HEAT", 540, 200, 38, DARK, CYAN, a=A * lb, outline=CYAN, pad=30)
    lb = win(t, tl_ + 0.1, T - 0.75)
    if lb > 0: pill(c, "AIR BACK IN", 540, 200, 38, DARK, HOT, a=A * lb, outline=HOT, pad=30)


def SFX():
    return [(0.2, "resolve"), (wt("hook", "battery") + 0.15, "warn"), (wt("hook", "what's") - 0.1, "blip"),
            (wt("open", "tear"), "pop"), (wt("open", "air") - 0.1, "rise"), (wt("open", "tiny") - 0.15, "ping"),
            (wt("rust", "iron") - 0.1, "pop"), (wt("rust", "oxygen") - 0.1, "blip"), (wt("rust", "hits"), "rise"), (wt("rust", "rust") - 0.1, "success"),
            (wt("nail", "makes") - 0.1, "blip"), (wt("nail", "just"), "tick"), (wt("nail", "too", 1) - 0.1, "low"), (wt("nail", "slowly"), "tick"), (wt("nail", "feel"), "tick"),
            (wt("powder", "powder"), "pop"), (wt("powder", "salt") - 0.1, "ping"), (wt("powder", "speeds") - 0.1, "rise"),
            (wt("jerky", "packet") - 0.1, "pop"), (wt("jerky", "same") - 0.1, "wake"), (wt("jerky", "oxygen"), "ok"),
            (wt("loop", "airtight"), "blip"), (wt("loop", "pauses") - 0.1, "low"), (wt("loop", "let"), "ping"), (wt("loop", "heats") - 0.1, "success")]
