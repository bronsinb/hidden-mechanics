"""Cartoon toolkit for the regular shorts (style approved by Bronsin Jan 1, 2027). See pipeline/cartoon/CARTOON.md.
Bold dark outlines, flat colours with one shadow and one highlight, full screen, a camera that keeps moving. All drawn in code."""
import math, random
import cairo
from .core import *
from . import core
INK = "#1B0F33"                       # every outline
TAU = 2 * math.pi
CORAL, SUN, SKY, MINT, ORANGE, CREAM = "#FF5D5D", "#FFD34E", "#7FDBFF", "#8CE99A", "#FFB13D", "#FFF1CF"
STEEL, STEEL_D = "#C9D3E6", "#8FA0C2"


def win(t, a, b, d=.3): return ease(pr(t, a - .15, d)) * (1 - ease(pr(t, b - .15, d)))
def poly(c, pts, col=None, a=1.0, ol=0, olc=INK):
    c.new_path()
    for p in pts: c.line_to(*p)
    c.close_path(); c.set_line_join(1)
    if col: fill(c, col, a); c.fill_preserve()
    if ol: c.set_line_width(ol); fill(c, olc, a); c.stroke()
    c.new_path()
def spline(c, pts):
    """smooth closed curve through the points"""
    n = len(pts); c.new_path(); c.move_to(*pts[0])
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c.curve_to(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6, p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, *p2)
    c.close_path()
def ln(c, pts, w, col=INK, a=1.0):
    c.new_path(); [c.line_to(*p) for p in pts]; c.set_line_width(w); c.set_line_cap(1); c.set_line_join(1); fill(c, col, a); c.stroke()
def ci(c, x, y, r, col, a=1.0, ol=0):
    if r <= 0 or a <= 0: return
    c.new_path(); c.arc(x, y, r, 0, TAU); fill(c, col, a); c.fill_preserve()
    if ol: c.set_line_width(ol); fill(c, INK, a); c.stroke()
    c.new_path()
def el(c, x, y, rx, ry, col, a=1.0, ol=0):
    if rx <= .1 or ry <= .1: return
    c.save(); c.translate(x, y); c.scale(rx, ry); c.new_path(); c.arc(0, 0, 1, 0, TAU); c.restore(); fill(c, col, a); c.fill_preserve()
    if ol: c.set_line_width(ol); fill(c, INK, a); c.stroke()
    c.new_path()
def arrow(c, x0, y0, x1, y1, col, a=1.0, w=30, ol=7):
    d = math.dist((x0, y0), (x1, y1)); h = min(56, d * .6)
    if a <= 0 or d < 8: return
    c.save(); c.translate(x0, y0); c.rotate(math.atan2(y1 - y0, x1 - x0))
    poly(c, [(0, -w / 2), (d - h, -w / 2), (d - h, -w * 1.15), (d, 0), (d - h, w * 1.15), (d - h, w / 2), (0, w / 2)], col, a, ol); c.restore()
def chip(c, t, s, x, y, col, t0, t1, size=48, fg=INK):
    w = win(t, t0, t1)
    if w <= 0: return
    k = back(pr(t, t0 - .15, .35)); font(c, size, "black"); tw_ = tw(c, s); hh = size * 1.7
    c.save(); c.translate(x, y); safe_scale(c, k, k); c.rotate(-.025)
    rr(c, -tw_ / 2 - 28, -hh / 2 + 8, tw_ + 56, hh, 20); fill(c, INK, w); c.fill()
    rr(c, -tw_ / 2 - 28, -hh / 2, tw_ + 56, hh, 20); fill(c, col, w); c.fill_preserve(); c.set_line_width(7); fill(c, INK, w); c.stroke()
    text(c, s, 0, size * .36, size, fg, "black", a=w); c.restore()


# ---------- layers and set dressing
def layer(w, h, fn):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); fn(cairo.Context(s)); s.flush(); return s
def firework(c, x, y, p, col, r):
    if not 0 < p < 1: return
    for k in range(14):
        a = k * TAU / 14; r0, r1 = r * eout(p) * .55, r * eout(p); ln(c, [(x + r0 * math.cos(a), y + r0 * math.sin(a) + 30 * p * p), (x + r1 * math.cos(a), y + r1 * math.sin(a) + 40 * p * p)], 6 * (1 - p) + 1.5, col, 1 - p)
def balloon(c, x, y, r, col, sh, tt):
    s = math.sin(tt * 1.1 + x) * 9; ln(c, [(x + s * .2, y + r * 1.2), (x - 14, y + r * 2.1), (x + 10, y + r * 3.2)], 5, INK)
    el(c, x + s, y, r, r * 1.18, col, 1, 9); c.save(); c.new_path(); c.translate(x + s, y); c.scale(r, r * 1.18); c.arc(0, 0, .95, 0, TAU); c.clip(); ci(c, .42, .3, 1.02, sh, .0); c.restore()
    el(c, x + s - r * .36, y - r * .46, r * .17, r * .28, "#FFFFFF", .75); poly(c, [(x + s * .9 - 13, y + r * 1.3), (x + s * .9 + 13, y + r * 1.3), (x + s * .9, y + r * 1.14)], col, 1, 6)


# ---------- faces: only where they help the story
MOOD = {"strain": (0, 0, 0, 1, "teeth", 1), "calm": (1, .25, .1, -.2, "smile", 0), "shock": (1.3, 0, .15, -1, "o", 1), "worry": (1.05, 0, .35, -1, "wavy", 1),
        "jail": (.8, .1, .1, -.9, "sad", 0), "push": (0, 0, 0, 1, "teeth", 1), "joy": (1.2, 0, -.2, -.3, "open", 0), "no": (.75, -.3, .2, .5, "flat", 0)}
def face(c, w, y, m, t):
    """Cartoon face centred on x = 0. w = half the width of the object there (138 = full size; smaller squeezes it sideways), m = a MOOD name."""
    op, px, py, br, mo, sw = MOOD[m]; k = min(1.0, w / 138); d = 54 * k; rx, ry = 31 * k, 38
    if op > 0 and (t * .37) % 1 > .965: op = .08
    for s in (-1, 1):
        ex = s * d
        if op == 0: ln(c, [(ex + s * 24 * k, y - 20), (ex - s * 16 * k, y), (ex + s * 24 * k, y + 20)], 11)
        else:
            el(c, ex, y, rx * (.9 + .1 * op), ry * op, "#FFFFFF", 1, 7); q = 12 if op > 1.1 else 15
            if op > .3: el(c, ex + px * 26 * k, y + py * 26, q * k, q * 1.15, INK); ci(c, ex + px * 26 * k - 5 * k, y + py * 26 - 6, 4.5 * k, "#FFFFFF")
        by = y - ry * max(op, .6) - 20; ln(c, [(ex - 25 * k * s, by + br * 11), (ex + 25 * k * s, by - br * 11)], 10)
        if m in ("calm", "joy"): el(c, ex + s * 30 * k, y + 46, 17 * k, 9, "#F2849A", .7)
    my = y + 66
    if mo == "teeth":
        rr(c, -34 * k, my - 15, 68 * k, 32, 11); fill(c, "#FFFFFF"); c.fill_preserve(); c.set_line_width(7); fill(c, INK); c.stroke(); ln(c, [(-30 * k, my + 1), (30 * k, my + 1)], 5)
        for j in (-12, 12): ln(c, [(j * k, my - 12), (j * k, my + 14)], 4)
    elif mo in ("smile", "sad"):
        s = 1 if mo == "smile" else -1; c.new_path(); c.move_to(-26 * k, my - 6 * s); c.curve_to(-14 * k, my + 17 * s, 14 * k, my + 17 * s, 26 * k, my - 6 * s); c.set_line_width(9); c.set_line_cap(1); fill(c, INK); c.stroke()
    elif mo == "o": el(c, 0, my + 6, 17 * k, 24, "#5B1233", 1, 7)
    elif mo == "wavy": ln(c, [(x * k, my + 5 * math.sin(x * .2)) for x in range(-28, 29, 4)], 8)
    elif mo == "flat": ln(c, [(-22 * k, my + 2), (22 * k, my - 4)], 9)
    elif mo == "open":
        c.new_path(); c.move_to(-36 * k, my - 14); c.line_to(36 * k, my - 14); c.curve_to(34 * k, my + 40, -34 * k, my + 40, -36 * k, my - 14); c.close_path(); fill(c, "#5B1233"); c.fill_preserve(); c.save(); c.clip_preserve(); c.new_path(); el(c, 0, my + 30, 24 * k, 17, "#F2647E"); c.restore()
        c.new_path(); c.move_to(-36 * k, my - 14); c.line_to(36 * k, my - 14); c.curve_to(34 * k, my + 40, -34 * k, my + 40, -36 * k, my - 14); c.close_path(); c.set_line_width(7); fill(c, INK); c.stroke()
    if sw:
        for j, s in enumerate((-1, 1)):
            q = (t * 1.1 + j * .5) % 1; x, yy = s * (w + 6 + 26 * q), y - 50 + 70 * q * q; c.new_path(); c.move_to(x, yy - 17); c.curve_to(x + 14, yy + 4, x + 8, yy + 14, x, yy + 14); c.curve_to(x - 8, yy + 14, x - 14, yy + 4, x, yy - 17); fill(c, "#7FDBFF", 1 - q); c.fill_preserve(); c.set_line_width(5); fill(c, INK, 1 - q); c.stroke()


# ---------- props
def hand(c, x, y):
    c.save(); c.translate(x, y); c.scale(1.05, 1.05)
    poly(c, [(150, -140), (330, -560), (640, -560), (640, -250), (262, 10)], "#3B6FE0", 1, 12); poly(c, [(330, -40), (262, 10), (150, -140), (168, -182)], "#6C97F5"); poly(c, [(420, -98), (640, -250), (640, -150), (262, 10)], "#2850B8")
    poly(c, [(128, -150), (196, -196), (308, -30), (240, 24)], "#FFFFFF", 1, 12)
    spline(c, [(-318, -62), (-300, -96), (-190, -126), (-70, -168), (60, -186), (160, -160), (232, -66), (236, 4), (150, 20), (40, 4), (-90, 2), (-230, -10), (-304, -26)]); fill(c, "#FFC79A"); c.fill_preserve(); c.save(); c.clip_preserve(); c.new_path()
    spline(c, [(-330, -30), (-150, -38), (40, -46), (200, -70), (270, -40), (240, 60), (-100, 60), (-330, 30)]); fill(c, "#EE9C74"); c.fill(); c.restore()
    spline(c, [(-318, -62), (-300, -96), (-190, -126), (-70, -168), (60, -186), (160, -160), (232, -66), (236, 4), (150, 20), (40, 4), (-90, 2), (-230, -10), (-304, -26)]); c.set_line_width(12); c.set_line_join(1); fill(c, INK); c.stroke()
    ln(c, [(-300, -58), (-190, -74), (-96, -84)], 8); spline(c, [(-112, 6), (-96, -28), (-10, -52), (70, -70), (120, -30), (70, 14), (-20, 34), (-88, 36)]); fill(c, "#FFC79A"); c.fill()
    ln(c, [(70, -70), (-10, -52), (-90, -30), (-114, 4), (-90, 34), (-20, 34), (76, 12)], 11); c.restore()
def tire(c, x, y, r, k, rot):
    if k <= 0: return
    c.save(); c.translate(x, y); s = back(k); safe_scale(c, s, s); ci(c, 0, 0, r, "#3A3550", 1, 10)
    for j in range(14): a = j * TAU / 14 + rot; ln(c, [(r * .86 * math.cos(a), r * .86 * math.sin(a)), (r * .97 * math.cos(a), r * .97 * math.sin(a))], 8, "#6A6488")
    ci(c, 0, 0, r * .58, "#D9E1F2", 1, 8)
    for j in range(5): a = j * TAU / 5 + rot; ln(c, [(0, 0), (r * .5 * math.cos(a), r * .5 * math.sin(a))], 13, "#8FA0C2")
    ci(c, 0, 0, r * .17, "#FFD34E", 1, 6); c.restore()
def bubble(c, x, y, r, a=1.0):
    ci(c, x, y, r, "#FFF8DD", a * .55); c.new_path(); c.arc(x, y, r, 0, TAU); c.set_line_width(3.5); fill(c, "#FFFFFF", a); c.stroke(); ci(c, x - r * .3, y - r * .3, r * .22, "#FFFFFF", a)


# ---------- camera and titles
def camera(t, keys, d=.8):
    """keys = [(time, (x, y, zoom)), ...]: one continuous shot that eases from key to key, with a slow drift. First and last key must be equal (loop)."""
    v = keys[0][1]
    for t0, k in keys[1:]: x = eio(pr(t, t0, d)); v = tuple(lerp(v[i], k[i], x) for i in range(3))
    b = math.sin(math.pi * pr(t, 0, core.TOTAL)); return v[0] + 9 * math.sin(t * .7) * b, v[1] + 6 * math.sin(t * .5 + 1) * b, v[2]
def begin(c, cm, depth=1.0, cy=880, sx=0, sy=0):
    """c.save() + move into the world seen by the camera. depth 1 = the object, .3 = far background, .65 = things in between. End with c.restore()."""
    z = 1 + (cm[2] - 1) * depth; c.save(); c.translate(540 + sx * depth, cy + sy * depth); c.scale(z, z); c.translate(-540 - (cm[0] - 540) * depth, -cy - (cm[1] - cy) * depth)
def scr(cm, x, y, cy=880): return 540 + (x - cm[0]) * cm[2], cy + (y - cm[1]) * cm[2]
def dim(c, a=.42, x=540, y=880):
    """darken the room a little so the object stands out"""
    g = cairo.RadialGradient(x, y, 200, x, y + 40, 1050); g.add_color_stop_rgba(0, .07, .04, .2, a * .15); g.add_color_stop_rgba(1, .07, .04, .2, a); c.set_source(g); c.paint()
def title(c, s, y, size, col, a):
    if a > 0: text(c, s, 540, y + 7, size, INK, "black", a=a, stroke=26, scol=INK); text(c, s, 540, y, size, col, "black", a=a, stroke=22, scol=INK)
