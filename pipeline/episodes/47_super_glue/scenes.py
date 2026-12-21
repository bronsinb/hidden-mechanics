"""Episode 47: Why super glue doesn't stick to its own tube. (Cyanoacrylate is a liquid monomer. Traces of water on a
surface, specifically hydroxide ions, start it linking into long polymer chains: solid plastic in seconds. Skin is
warm and moist, so it bonds fast. A sealed tube keeps water out, so the glue stays liquid.)"""
from hm.core import *
from hm.props import *
import hm.core as core
import random

DARK = "#0F172A"
BODY, BODY_D = "#E2E8F0", "#94A3B8"
GLUE = "#A5F3FC"
WATER = "#3B82F6"
SOLID = "#FDE68A"
SKIN, SKIN_D, NAIL = "#F2B48A", "#D98E62", "#FFDCC5"
TX, TY = 540, 860          # tube centre in scene A


def win(t, a0, a1, d=0.3):
    return ease(pr(t, a0 - 0.15, d)) * (1 - ease(pr(t, a1 - 0.15, d)))


def sc_in(t, t0):
    return back(pr(t, t0 - 0.15, 0.35))


def tag(c, t, s, x, y, col, t0, t1, a, size=32):
    w = win(t, t0 - 0.05, t1)
    if w > 0: pill(c, s, x, y, size, DARK, col, a=a * w, outline=col, pad=20, sc=sc_in(t, t0))


# ---------------- props ----------------
def molecule(c, x, y, r, ang, col, a):
    """one glue molecule: a bead with two open 'hands'"""
    if a <= 0: return
    dx, dy = math.cos(ang), math.sin(ang)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(r * 0.38); fill(c, col, a * 0.8)
    c.move_to(x - dx * r * 1.6, y - dy * r * 1.6); c.line_to(x + dx * r * 1.6, y + dy * r * 1.6); c.stroke()
    c.arc(x, y, r, 0, 2 * math.pi); fill(c, col, a); c.fill()
    c.arc(x - r * 0.3, y - r * 0.3, r * 0.28, 0, 2 * math.pi); fill(c, WHITE, a * 0.8); c.fill()


def droplet(c, x, y, s, col, a):
    if a <= 0 or s <= 0: return
    c.save(); c.translate(x, y); safe_scale(c, s, s)
    c.move_to(0, -62); c.curve_to(14, -30, 42, -8, 42, 20); c.arc(0, 20, 42, 0, math.pi); c.curve_to(-42, -8, -14, -30, 0, -62)
    c.close_path(); fill(c, col, a); c.fill()
    c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND); fill(c, WHITE, a * 0.7)
    c.arc(0, 18, 27, math.pi * 0.6, math.pi * 0.95); c.stroke()
    c.restore()


def body_path(c):
    c.new_path()
    c.move_to(-165, -330); c.line_to(165, -330); c.line_to(140, 180)
    c.curve_to(136, 225, 90, 235, 52, 262); c.line_to(-52, 262)
    c.curve_to(-90, 235, -136, 225, -140, 180); c.close_path()


def tube(c, a, t, window=0.0, hi=0.0, cap=0.0):
    """tube with nozzle pointing down, centred on (TX, TY)"""
    if a <= 0: return
    c.save(); c.translate(TX, TY); c.rotate(0.02 * math.sin(t * 2))
    glow(c, 0, -30, 470, lerp_col_hex(CYAN, YEL, hi), (0.22 + 0.25 * hi) * a)
    # nozzle
    c.move_to(-46, 262); c.line_to(46, 262); c.line_to(16, 372); c.line_to(-16, 372); c.close_path()
    fill(c, "#64748B", a); c.fill()
    # body
    g = cairo.LinearGradient(-165, 0, 165, 0)
    for o, col in ((0, "#94A3B8"), (0.25, "#F8FAFC"), (0.7, "#CBD5E1"), (1, "#64748B")):
        g.add_color_stop_rgba(o, *hexc(col, a))
    body_path(c); c.set_source(g); c.fill()
    # label
    c.save(); body_path(c); c.clip()
    c.rectangle(-200, -170, 400, 250); fill(c, "#0369A1", a); c.fill()
    c.rectangle(-200, -186, 400, 10); fill(c, YEL, a); c.fill(); c.rectangle(-200, 86, 400, 10); c.fill()
    c.restore()
    text(c, "SUPER", 0, -58, 76, WHITE, "black", a=a * (1 - window))
    text(c, "GLUE", 0, 28, 92, YEL, "black", a=a * (1 - window))
    # crimp
    rr(c, -180, -385, 360, 66, 8); fill(c, "#94A3B8", a); c.fill()
    c.set_line_width(4); fill(c, "#64748B", a)
    for k in range(17):
        c.move_to(-160 + k * 20, -376); c.line_to(-160 + k * 20, -328); c.stroke()
    # see-through window
    if window > 0:
        c.save(); body_path(c); c.clip()
        c.rectangle(-200, -300, 400, 560); fill(c, "#0B2A3F", a * window); c.fill()
        rnd = random.Random(5)
        for k in range(24):
            bx, by = -100 + (k % 4) * 67, -262 + (k // 4) * 82
            ph = rnd.random() * 6.3
            molecule(c, bx + 13 * math.sin(t * 2.1 + ph), by + 13 * math.cos(t * 1.7 + ph), 17, ph + t * 0.9, GLUE, a * window)
        c.restore()
        body_path(c); c.set_line_width(9); fill(c, "#CBD5E1", a * window); c.stroke()
    if hi > 0:
        body_path(c); c.set_line_width(12); fill(c, YEL, a * hi); c.stroke()
    # cap slides on
    if cap > 0:
        yy = lerp(90, 0, cap)
        c.move_to(-56, 262 + yy); c.line_to(56, 262 + yy); c.line_to(40, 400 + yy); c.line_to(-40, 400 + yy); c.close_path()
        fill(c, "#EF4444", a * min(1, cap * 2)); c.fill()
    c.restore()


def lerp_col_hex(p, q, f):
    r = lerp_col(p, q, f)
    return "#%02X%02X%02X" % tuple(int(round(v * 255)) for v in r[:3])


# little broken-and-mended things around the tube
def mug(c, a):
    c.set_line_width(20); fill(c, RED, a); c.arc(62, 5, 36, -math.pi / 2, math.pi / 2); c.stroke()
    rr(c, -70, -65, 130, 140, 22); fill(c, RED, a); c.fill()
    for y in (-31, 41):
        c.arc(61, y, 13, 0, 2 * math.pi); fill(c, GLUE, a); c.fill()


def wood(c, a):
    for s in (-1, 1):
        c.save(); c.rotate(0.35 * s)
        rr(c, -88, -20, 176, 40, 6); fill(c, "#B45309" if s < 0 else "#D97706", a); c.fill()
        c.restore()
    c.arc(0, 0, 16, 0, 2 * math.pi); fill(c, GLUE, a); c.fill()


def plate(c, a):
    c.arc(0, 0, 78, 0, 2 * math.pi); fill(c, "#F8FAFC", a); c.fill()
    c.arc(0, 0, 50, 0, 2 * math.pi); fill(c, "#CBD5E1", a); c.fill()
    c.set_line_width(9); fill(c, "#0EA5E9", a); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(-12, -78); c.line_to(12, -35); c.line_to(-14, 0); c.line_to(16, 38); c.line_to(0, 78); c.stroke()


def nut(c, a):
    for r, col in ((76, "#64748B"), (64, "#94A3B8")):
        for k in range(6):
            an = k * math.pi / 3 + 0.2
            (c.move_to if k == 0 else c.line_to)(r * math.cos(an), r * math.sin(an))
        c.close_path(); fill(c, col, a); c.fill()
    c.arc(0, 0, 32, 0, 2 * math.pi); fill(c, DARK, a); c.fill()


THINGS = ((mug, 190, 640), (wood, 890, 640), (plate, 190, 1050), (nut, 890, 1050))


# microscopic surface scene
GX0, GX1, GTOP, GBOT = 130, 950, 640, 1090     # glue region
ROWS, COLS = 6, 11


def slot(r, k):
    x = GX0 + 45 + k * (GX1 - GX0 - 90) / (COLS - 1)
    y = GTOP + 62 + r * (GBOT - GTOP - 124) / (ROWS - 1) + 13 * math.sin(k * 1.25 + r)
    return x, y


def surface(c, y, h, a, up=True):
    rr(c, 70, y, 940, h, 18); fill(c, "#92602F", a); c.fill()
    c.save(); rr(c, 70, y, 940, h, 18); c.clip()
    c.set_line_width(5); fill(c, "#6B4420", a)
    for k in range(3):
        yy = y + 35 + k * 45
        c.move_to(60, yy); c.curve_to(350, yy - 26, 650, yy + 30, 1020, yy - 5); c.stroke()
    c.restore()


def finger_(c, side, dx, a):
    """fingertip coming from the left (side=-1) or right (side=1); its pad ends at x=540"""
    c.save(); c.translate(540 + side * dx, 830); c.scale(-side, 1)      # local: tip at x=0, finger extends to -x
    rr(c, -640, -125, 640, 250, 120); fill(c, SKIN_D, a); c.fill()
    rr(c, -640, -125, 632, 228, 114); fill(c, SKIN, a); c.fill()
    rr(c, -165, -128, 135, 46, 22); fill(c, NAIL, a); c.fill()
    c.set_line_width(6); fill(c, SKIN_D, a)
    for x in (-330, -355):
        c.move_to(x, -60); c.curve_to(x - 12, -20, x - 12, 20, x, 60); c.stroke()
    c.restore()


# ---------------- frame ----------------
def draw(c, t):
    A = 1 - cta_amount(t)
    T = core.TOTAL
    t_loop = S("loop")

    # ===== A: the tube =====
    aA = max(1 - ease(pr(t, S("water") - 0.15, 0.35)), ease(pr(t, t_loop - 0.1, 0.35)))
    if aA > 0:
        a = A * aA
        in_wait = S("wait") <= t < t_loop - 0.3
        end_ = ease(pr(t, T - 0.75, 0.4))
        if t < S("water") + 0.4:
            window = ease(pr(t, wt("wait", "inside") - 0.15, 0.35))
            hi = win(t, wt("hook", "its"), S("wait"))
            cap = 0.0
            others = 1 - ease(pr(t, S("wait") - 0.1, 0.3))
        else:
            window = 1 - end_
            hi = win(t, wt("loop", "its") - 0.1, T - 0.3)
            cap = ease(pr(t, wt("loop", "sealed") - 0.1, 0.25)) * (1 - end_)
            others = end_
        # things it sticks to
        for k, (fn, x, y) in enumerate(THINGS):
            t0 = 0.95 + k * 0.33
            p = pr(t, t0, 0.4) if t < 5 else 0
            s_ = 1 + 0.22 * math.sin(math.pi * p)
            if others > 0:
                c.save(); c.translate(x, y); c.rotate(0.06 * math.sin(t * 2 + k)); safe_scale(c, s_, s_)
                fn(c, a * others); c.restore()
                if t < 5 and p > 0:
                    check(c, x + 75, y - 95, 52 * back(p), GREEN, a=a * others, lw=13)
        # drip from the nozzle
        dr = (t * 0.55) % 1 if t < 5 else 0.0
        dv = a * (1 - window) * (1 - cap)
        droplet(c, TX, TY + 415 + 12 * math.sin(math.pi * min(1, dr * 1.5)), 0.55 + 0.1 * math.sin(math.pi * dr), GLUE, dv)
        tube(c, a, t, window, hi, cap)
        q = win(t, wt("hook", "stick"), S("wait"))
        if q > 0:
            text(c, "?", TX, TY - 200 , 150, "#DC2626", "black", a=a * q * (1 - window))
        # wait line
        if in_wait:
            tag(c, t, "NOT GLUE YET", 540, 420, YEL, wt("wait", "glue"), wt("wait", "loose"), a, 38)
            tag(c, t, "LOOSE MOLECULES", 540, 420, GLUE, wt("wait", "loose"), wt("wait", "waiting"), a, 38)
            wq = win(t, wt("wait", "waiting"), S("water") + 0.1)
            if wq > 0:
                tag(c, t, "WAITING FOR...", 540, 420, YEL, wt("wait", "waiting"), S("water"), a, 38)
                for sx in (-1, 1):
                    y = 850 + 18 * math.sin(t * 5)
                    text(c, "?", 540 + sx * 330, y + 60, 190 * sc_in(t, wt("wait", "waiting") + 0.1) + 1, YEL, "black", a=a * wq)
        # loop line
        if t >= t_loop - 0.2:
            tag(c, t, "SEALED = DRY", 540, 420, GREEN, wt("loop", "stays"), wt("loop", "no"), a, 38)
            w1 = win(t, wt("loop", "no") - 0.05, T - 0.75)
            if w1 > 0:
                s_ = sc_in(t, wt("loop", "no"))
                droplet(c, 180, 840, 1.6 * s_, WATER, a * w1)
                cross(c, 180, 840, 190 * ease(pr(t, wt("loop", "water"), 0.2)), RED, a=a * w1, lw=18)
                text(c, "NO WATER", 180, 1010, 36, WHITE, "black", a=a * w1)
            w2 = win(t, wt("loop", "no", 1) - 0.05, T - 0.75)
            if w2 > 0:
                s_ = sc_in(t, wt("loop", "no", 1))
                c.save(); c.translate(900, 850); safe_scale(c, s_, s_)
                c.set_line_width(12); fill(c, SOLID, a * w2)
                pts = [(-90, 40), (-45, -25), (0, 40), (45, -25), (90, 40)]
                for k, p in enumerate(pts): (c.move_to if k == 0 else c.line_to)(*p)
                c.stroke()
                for p in pts: c.arc(p[0], p[1], 21, 0, 2 * math.pi); fill(c, SOLID, a * w2); c.fill()
                c.restore()
                cross(c, 900, 850, 190 * ease(pr(t, wt("loop", "chains"), 0.2)), RED, a=a * w2, lw=18)
                text(c, "NO CHAINS", 900, 1010, 36, WHITE, "black", a=a * w2)

    # ===== B: the water film, then the chains =====
    aB = win(t, S("water"), S("skin"))
    if aB > 0:
        a = A * aB
        t_touch = wt("chain", "touch")
        # intro: big drop that splashes into a film
        big = win(t, S("water"), wt("water", "surface") - 0.1, 0.3)
        fall = eio(pr(t, wt("water", "almost") + 0.1, wt("water", "surface") - wt("water", "almost")))
        surface(c, 1130, 160, a)
        if big > 0:
            droplet(c, 540, lerp(740, 1080, fall), 2.7 * sc_in(t, S("water") + 0.1) * (1 - 0.6 * fall), WATER, a * big)
        # film spreads
        fs = ease(pr(t, wt("water", "surface") - 0.1, 0.6))
        if fs > 0:
            w = 940 * fs
            glow(c, 540, 1115, 300, WATER, 0.35 * a * fs * (1 - pr(t, t_touch, 0.5)))
            rr(c, 540 - w / 2, 1096, w, 38, 14); fill(c, WATER, 0.9 * a); c.fill()
            c.save(); rr(c, 540 - w / 2, 1096, w, 38, 14); c.clip()
            for k in range(16):
                x = 80 + ((k * 61 + t * 45) % 920)
                c.arc(x, 1110 + 9 * math.sin(k * 2 + t * 3), 6, 0, 2 * math.pi); fill(c, "#BFDBFE", 0.8 * a); c.fill()
            c.restore()
        # magnifier-style callout while the film is being named
        mg = win(t, wt("water", "wears"), S("chain"))
        if mg > 0:
            s_ = sc_in(t, wt("water", "wears"))
            c.save(); c.translate(540, 790); safe_scale(c, s_, s_)
            c.set_line_width(26); c.set_line_cap(cairo.LINE_CAP_ROUND); fill(c, "#64748B", a * mg)
            c.move_to(150, 150); c.line_to(250, 250); c.stroke()
            c.arc(0, 0, 205, 0, 2 * math.pi); fill(c, "#0B2A4F", a * mg); c.fill()
            c.save(); c.arc(0, 0, 200, 0, 2 * math.pi); c.clip()
            c.rectangle(-210, 95, 420, 130); fill(c, "#92602F", a * mg); c.fill()
            for k in range(14):
                x = -170 + (k % 7) * 57 + 9 * math.sin(t * 3 + k); y = 5 + (k // 7) * 55 + 8 * math.cos(t * 2.6 + k * 2)
                droplet(c, x, y, 0.42, WATER, a * mg)
            c.restore()
            c.arc(0, 0, 205, 0, 2 * math.pi); c.set_line_width(16); fill(c, "#CBD5E1", a * mg); c.stroke()
            c.restore()
        tag(c, t, "WATER!", 540, 500, CYAN, wt("water", "water"), wt("water", "surface"), a, 52)
        tag(c, t, "INVISIBLE WATER FILM", 540, 500, CYAN, wt("water", "invisible"), S("chain"), a, 38)

        # glue slab comes down, pressed by the second surface
        gin = ease(pr(t, S("chain") - 0.1, 0.55))
        if gin > 0:
            dy = -160 * (1 - eout(pr(t, S("chain") - 0.1, t_touch - S("chain") + 0.1)))
            solid = ease(pr(t, wt("chain", "turns"), wt("chain", "plastic") - wt("chain", "turns") + 0.1))
            a_ = a * gin
            surface(c, GTOP - 150 + dy, 145, a_)
            rr(c, GX0 - 40, GTOP + dy, GX1 - GX0 + 80, GBOT - GTOP + 8, 34)
            fill(c, lerp_col("#0B3A4F", "#A16207", solid), 0.9 * a_); c.fill_preserve()
            c.set_line_width(5); fill(c, lerp_col(GLUE, SOLID, solid), a_ * 0.8); c.stroke()
            t0, t1 = wt("chain", "snap") - 0.35, wt("chain", "in") + 0.35
            rnd = random.Random(11)
            pos, lk = {}, {}
            for r in range(ROWS):
                for k in range(COLS):
                    ph, jx, jy = rnd.random() * 6.3, rnd.uniform(-30, 30), rnd.uniform(-26, 26)
                    # reaction starts at the wet surface (bottom) and runs along each chain
                    kk = k if r % 2 else COLS - 1 - k
                    st = t0 + (t1 - t0) * (0.45 * (ROWS - 1 - r) / ROWS + 0.5 * kk / COLS)
                    l_ = back(pr(t, st, 0.22))
                    sx, sy = slot(r, k)
                    wob = 14 * (1 - solid)
                    lx, ly = sx + jx + 12 * math.sin(t * 2.3 + ph), sy + jy + 12 * math.cos(t * 1.9 + ph) + dy
                    pos[r, k] = (lerp(lx, sx, l_), lerp(ly, sy + dy, l_)); lk[r, k] = (pr(t, st, 0.22), ph)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            for r in range(ROWS):
                for k in range(COLS - 1):
                    m = min(lk[r, k][0], lk[r, k + 1][0])
                    if m > 0:
                        c.set_line_width(13); fill(c, SOLID, a_ * m)
                        c.move_to(*pos[r, k]); c.line_to(*pos[r, k + 1]); c.stroke()
            for key, (x, y) in pos.items():
                m, ph = lk[key]
                if 0 < m < 1: glow(c, x, y, 60, YEL, 0.8 * a_ * (1 - m))
                if m <= 0: molecule(c, x, y, 17, ph + t, GLUE, a_)
                else:
                    c.arc(x, y, 19, 0, 2 * math.pi); fill(c, lerp_col(GLUE, SOLID, m), a_); c.fill()
            tag(c, t, "TOUCHES WATER", 540, 420, CYAN, wt("chain", "touch"), wt("chain", "snap"), a, 38)
            tag(c, t, "LONG CHAINS", 540, 420, SOLID, wt("chain", "long"), wt("chain", "liquid"), a, 42)
            tag(c, t, "LIQUID", 350, 420, GLUE, wt("chain", "liquid"), S("skin"), a, 42)
            if t > wt("chain", "turns"):
                w3 = win(t, wt("chain", "turns"), S("skin"))
                text(c, ">", 520, 438, 56, WHITE, "black", a=a * w3)
            tag(c, t, "SOLID", 690, 420, SOLID, wt("chain", "solid"), S("skin"), a, 42)

    # ===== C: fingers =====
    aC = win(t, S("skin"), t_loop + 0.05)
    if aC > 0:
        a = A * aC
        grab = wt("skin", "grabs")
        close = eio(pr(t, S("skin"), grab - S("skin")))
        pull = 0.0
        if t > grab + 0.25: pull = 10 + 14 * abs(math.sin((t - grab) * 7)) * (1 - pr(t, wt("skin", "warm"), 0.4))
        gap = lerp(150, 6, close) + pull
        glow(c, 540, 830, 420, HOTC, 0.35 * a * ease(pr(t, wt("skin", "warm") - 0.1, 0.3)))
        # glue between the pads stretches as they pull
        if close > 0.9:
            h = 78 - pull * 0.8
            c.move_to(540 - gap - 26, 830 - 88); c.curve_to(540, 830 - h * 0.6, 540, 830 - h * 0.6, 540 + gap + 26, 830 - 88)
            c.line_to(540 + gap + 26, 830 + 88); c.curve_to(540, 830 + h * 0.6, 540, 830 + h * 0.6, 540 - gap - 26, 830 + 88)
            c.close_path(); fill(c, SOLID, 0.95 * a); c.fill()
        else:
            droplet(c, 540, 830, 0.9, GLUE, a)
        finger_(c, -1, gap, a); finger_(c, 1, gap, a)
        # tug arrows
        ta = win(t, grab + 0.3, wt("skin", "skin"))
        if ta > 0:
            for s in (-1, 1):
                x = 540 + s * (290 + 24 * math.sin(t * 9)); y = 1050
                c.set_line_width(16); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); fill(c, RED, a * ta)
                c.move_to(x - s * 70, y); c.line_to(x + s * 60, y); c.move_to(x + s * 25, y - 34); c.line_to(x + s * 60, y); c.line_to(x + s * 25, y + 34); c.stroke()
        tag(c, t, "STUCK!", 540, 560, RED, wt("skin", "fast"), wt("skin", "warm"), a, 52)
        # moisture on the skin
        mo = win(t, wt("skin", "skin") - 0.05, t_loop + 0.1)
        if mo > 0:
            for k in range(10):
                x = (95, 175, 255, 330, 405)[k % 5]; x = x if k < 5 else 1080 - x
                y = 810 + 55 * math.sin(k * 2.4) + 8 * math.sin(t * 3 + k)
                droplet(c, x, y, (0.4 + 0.12 * (k % 3)) * back(pr(t, wt("skin", "skin") + k * 0.05, 0.3)), WATER, a * mo)
        tag(c, t, "WARM", 330, 560, AMBER, wt("skin", "warm"), t_loop, a, 46)
        tag(c, t, "MOIST", 750, 560, CYAN, wt("skin", "moist"), t_loop, a, 46)

    # ===== titles =====
    hook_title(c, t, "STICKS TO EVERYTHING", "EXCEPT ITS OWN TUBE?", S("wait"))
    b_ = ease(pr(t, T - 0.75, 0.4))
    if b_ > 0:
        text(c, "STICKS TO EVERYTHING", 540, 250, 74, WHITE, "black", a=A * b_)
        text(c, "EXCEPT ITS OWN TUBE?", 540, 345, 66, YEL, "black", a=A * b_)
    for lid, lab, col in (("wait", "INSIDE THE TUBE", GLUE), ("water", "THE HIDDEN TRIGGER", CYAN),
                          ("chain", "WATER STARTS IT", SOLID), ("skin", "WHY FINGERS STICK", AMBER)):
        scene_label(c, t, lid, lab, col)
    la = win(t, t_loop, T - 0.75)
    if la > 0: pill(c, "BACK IN THE TUBE", 540, 200, 38, DARK, GLUE, a=A * la, pad=30, outline=GLUE)


HOTC = "#F97316"


def SFX():
    return [(0.95, "pop"), (1.28, "pop"), (1.61, "pop"), (1.94, "pop"), (wt("hook", "its") - 0.05, "warn"),
            (wt("wait", "inside") - 0.1, "wake"), (wt("wait", "loose") - 0.05, "blip"), (wt("wait", "waiting") - 0.1, "rise"),
            (wt("water", "water") - 0.05, "ok"), (wt("water", "surface") - 0.05, "ping"), (wt("water", "invisible") - 0.05, "blip"),
            (wt("chain", "touch") - 0.05, "pop"), (wt("chain", "snap") - 0.05, "wake"), (wt("chain", "long") - 0.05, "tick"),
            (wt("chain", "solid") - 0.05, "success"),
            (wt("skin", "grabs") - 0.05, "low"), (wt("skin", "fast") - 0.05, "warn"), (wt("skin", "warm") - 0.05, "blip"), (wt("skin", "moist") - 0.05, "ping"),
            (wt("loop", "sealed") - 0.05, "pop"), (wt("loop", "no") - 0.05, "blip"), (wt("loop", "no", 1) - 0.05, "blip"),
            (wt("loop", "never") - 0.05, "resolve")]
