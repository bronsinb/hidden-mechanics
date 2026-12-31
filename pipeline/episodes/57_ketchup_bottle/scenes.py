"""Episode 57: Why ketchup stays in an open, upside-down bottle (yield stress: touching tomato solids form a network;
a hard push breaks it and the ketchup turns runny). Generic bottles, own drawing, simplified."""
import random
from hm.core import *
from hm.props import *
import hm.core as core

DARK = "#0F172A"
KET, KET_D, KET_L = "#DC2626", "#991B1B", "#F87171"
FRY, FRY_D, FRY_L = "#FBBF24", "#B45309", "#FDE68A"
SKIN, SKIN_D = "#F5C79A", "#C98B57"
WAT, WAT_L = "#38BDF8", "#E0F2FE"
_r = random.Random(5)
RN = [(_r.random(), _r.random(), _r.random()) for _ in range(150)]
KX, WX, BASE, MOUTH, TABLE = 540, 130, 350, 930, 1290


def win(t, a0, a1, d=0.3): return ease(pr(t, a0 - 0.15, d)) * (1 - ease(pr(t, a1 - 0.15, d)))
def sc_in(t, t0): return back(pr(t, t0 - 0.15, 0.35))


def ci(c, x, y, r, col, a=1.0):
    if r <= 0 or a <= 0: return
    c.new_sub_path(); c.arc(x, y, r, 0, 2 * math.pi); fill(c, col, a); c.fill()


def el(c, x, y, rx, ry, col, a=1.0, rot=0):
    if a <= 0 or rx <= .5 or ry <= .5: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(rx, ry); c.new_sub_path(); c.arc(0, 0, 1, 0, 7); c.restore(); fill(c, col, a); c.fill()


def tag(c, t, s, x, y, col, t0, t1, a=1.0, size=40):
    w = win(t, t0 - 0.05, t1)
    if w > 0: pill(c, s, x, y, size, DARK, col, a=a * w, outline=col, pad=24, sc=sc_in(t, t0))


def line(c, pts, w, col, a=1.0, cap=0):
    if a <= 0: return
    c.new_path()
    for p in pts: c.line_to(*p)
    c.set_line_width(w); c.set_line_cap(cap); c.set_line_join(1); fill(c, col, a); c.stroke(); c.set_line_cap(0)


def poly(c, pts, col, a=1.0):
    c.new_path()
    for p in pts: c.line_to(*p)
    c.close_path(); fill(c, col, a); c.fill()


def arrow(c, x0, y0, x1, y1, col, a, p=1.0, w=26):
    if a <= 0 or p <= 0.05: return
    d = math.dist((x0, y0), (x1, y1)) * p; h = min(50, d * 0.6)
    c.save(); c.translate(x0, y0); c.rotate(math.atan2(y1 - y0, x1 - x0))
    poly(c, [(0, -w / 2), (d - h, -w / 2), (d - h, -w * 1.2), (d, 0), (d - h, w * 1.2), (d - h, w / 2), (0, w / 2)], col, a); c.restore()


# ---------- bottle (upside down): half width at height y
G = [(BASE, 112), (BASE + 34, 146), (690, 146), (838, 66), (MOUTH, 62)]
def outer(y):
    if y < BASE + 40: return 106 + 40 * math.sqrt(max(0, 1 - (1 - (max(y, BASE) - BASE) / 40) ** 2))
    for (a, wa), (b, wb) in zip(G, G[1:]):
        if y <= b: return lerp(wa, wb, ease((y - a) / (b - a)))
    return G[-1][1]
def inner(y): return outer(y) - 15


def shape(c, x, f, y0, y1):
    ys = [y0 + (y1 - y0) * k / 140 for k in range(141)]
    c.new_path()
    for y in ys: c.line_to(x - f(y), y)
    for y in ys[::-1]: c.line_to(x + f(y), y)
    c.close_path()


def bottle(c, x, level, col, top, bulge, tt, bubbles=0):
    """open glass bottle, mouth down; `level` = height of the liquid surface (air above it)"""
    shape(c, x, outer, BASE, MOUTH); fill(c, "#BFDBFE", .16); c.fill()
    shape(c, x, inner, max(level, BASE + 14), MOUTH); fill(c, col); c.fill()
    lw = inner(level); el(c, x, level, lw, 13, top)
    if bulge > 0:                                    # skin of ketchup sagging out of the open mouth
        c.new_path(); c.move_to(x - 47, MOUTH - 2); c.curve_to(x - 50, MOUTH + bulge * 1.25, x + 50, MOUTH + bulge * 1.25, x + 47, MOUTH - 2); c.close_path(); fill(c, col); c.fill()
        el(c, x - 16, MOUTH + bulge * .45, 9, 5, "#FECACA", .8)
    for k in range(int(9 * bubbles)):
        a, b, q = RN[k]; v = (tt * (.9 + .4 * q) + b) % 1; y = MOUTH - v * (MOUTH - level)
        ci(c, x + (a * 2 - 1) * inner(y) * .6, y, 9 + 11 * q, WAT_L, .75)
    shape(c, x, outer, BASE, MOUTH); c.set_line_width(9); c.set_line_join(1); fill(c, "#E2E8F0"); c.stroke()
    rr(c, x - 78, MOUTH - 42, 156, 34, 12); c.set_line_width(8); fill(c, "#E2E8F0", .35); c.fill_preserve(); fill(c, "#E2E8F0"); c.stroke()
    line(c, [(x - 112, BASE + 70), (x - 112, 660)], 13, WHITE, .55, 1)


def grip(c, x, s, a, sleeve):
    """hand holding the bottle; s = side the arm comes from"""
    if a <= 0: return
    c.save(); c.translate(x, 520); c.scale(s, 1); c.push_group()
    line(c, [(210, 60), (760, 190)], 150, "#0B1220", 1, 1); line(c, [(210, 60), (760, 190)], 134, sleeve, 1, 1)
    rr(c, 110, -58, 130, 210, 56); fill(c, SKIN); c.fill_preserve(); c.set_line_width(7); fill(c, SKIN_D); c.stroke()
    for k in range(4):
        rr(c, -34 + 10 * abs(k - 1.2), -62 + 54 * k, 200, 50, 25); fill(c, SKIN); c.fill_preserve(); c.set_line_width(7); fill(c, SKIN_D); c.stroke()
    c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()


def fries(c, x, pile, tt):
    """plate of fries; pile 0..1 = how drowned in ketchup"""
    el(c, x, TABLE - 8, 235, 30, "#020617", .5)
    el(c, x, TABLE - 28, 225, 34, "#CBD5E1"); el(c, x, TABLE - 36, 205, 26, WHITE)
    for k in range(15):
        a, b, q = RN[k + 20]; ang = (a - .5) * 1.7; bx = x + (k - 7) * 20; by = TABLE - 52 - 26 * (k % 3)
        c.save(); c.translate(bx, by); c.rotate(ang + (1.2 if k % 2 else -1.2) * .7)
        rr(c, -14, -62, 28, 120, 6); fill(c, FRY if k % 3 else FRY_L); c.fill_preserve(); c.set_line_width(4); fill(c, FRY_D); c.stroke(); c.restore()
    if pile > 0:
        w, h = 90 + 160 * pile, 40 + 150 * pile
        c.new_path(); c.move_to(x - w, TABLE - 40)
        c.curve_to(x - w * .95, TABLE - 40 - h * .7, x - w * .45, TABLE - 40 - h, x, TABLE - 40 - h)
        c.curve_to(x + w * .45, TABLE - 40 - h, x + w * .95, TABLE - 40 - h * .7, x + w, TABLE - 40)
        for k in range(6):                                  # rounded drips over the plate
            xa, xb = x + w - k * w / 3, x + w - (k + 1) * w / 3; d = 30 + 44 * RN[k + 60][0] * pile
            c.curve_to(xa - 4, TABLE - 40 + d, xb + 4, TABLE - 40 + d, xb, TABLE - 40)
        c.close_path(); fill(c, KET); c.fill_preserve(); c.set_line_width(7); fill(c, KET_D); c.set_line_join(1); c.stroke()
        el(c, x - w * .4, TABLE - 40 - h * .6, w * .16, h * .08, "#FECACA", .75, -.5)


def table(c):
    c.rectangle(-900, TABLE - 26, 3000, 700); fill(c, "#7C4A1E"); c.fill(); c.rectangle(-900, TABLE - 26, 3000, 12); fill(c, "#B7793F"); c.fill()


def water_side(c, tt, a):
    if a <= 0: return
    c.push_group()
    bx = WX + 4 * math.sin(tt * 9)
    lv = lerp(BASE + 70, 640, cl(max(tt, 0) / 6.5))
    el(c, WX, TABLE + 8, 205 + 8 * math.sin(tt * 7), 32, WAT, .8)
    # stream
    c.new_path()
    ys = [MOUTH - 4 + (TABLE - MOUTH) * k / 24 for k in range(25)]
    f = lambda y, s: bx + s * (40 + 5 * math.sin(y * .05 - tt * 26 + s))
    for y in ys: c.line_to(f(y, -1), y)
    for y in ys[::-1]: c.line_to(f(y, 1), y)
    c.close_path(); fill(c, WAT); c.fill()
    for k in range(4):
        q = (tt * 2.4 + k / 4) % 1; y = MOUTH + q * 250; line(c, [(bx - 18 + 12 * k, y), (bx - 18 + 12 * k, y + 60)], 7, WAT_L, .8, 1)
    for a0, b, k in RN[:24]:
        q = (tt * (1.5 + k) + b) % 1; vx = (a0 * 2 - 1) * 260
        ci(c, WX + vx * q, TABLE - 5 - (110 + 180 * k) * 4 * q * (1 - q), 6 + 9 * k, WAT_L if k > .5 else WAT, 1 - q * .6)
    bottle(c, bx, lv, WAT, WAT_L, 0, tt, 1)
    grip(c, bx, -1, 1, "#0F766E")
    c.pop_group_to_source(); c.paint_with_alpha(a)


def hook_world(c, tt, wa=1.0, ga=1.0):
    """the strange moment: both bottles open and upside down, only one pours"""
    kx = KX + 7 * math.sin(tt * 11) * ga
    table(c); water_side(c, tt, wa)
    fries(c, KX, 0, tt)
    bottle(c, kx, BASE + 52, KET, KET_L, 32 + 6 * math.sin(tt * 11 + 1), tt)
    grip(c, kx, 1, ga, "#1D4ED8")


HOOKCAM = (335, 835, .82)
def cam(t):
    K = [(0, HOOKCAM), (S("solid") - .1, (540, 715, 1.22)), (S("push") - .1, (345, 700, .92)), (S("thin") - .1, (540, 850, .88))]
    v = K[0][1]
    for t0, k in K[1:]:
        x = eio(pr(t, t0, .55)); v = tuple(lerp(v[i], k[i], x) for i in range(3))
    return v
def setcam(c, k): c.translate(540, 850); c.scale(k[2], k[2]); c.translate(-k[0], -k[1])
def scr(k, x, y): return 540 + (x - k[0]) * k[2], 850 + (y - k[1]) * k[2]


# ---------- the net: crushed tomato bits that touch
def _pack():
    P = []; rnd = random.Random(3)
    for j in range(-6, 7):
        for i in range(-6, 7):
            P.append(((i + .5 * (j % 2)) * 96 + rnd.uniform(-13, 13), j * 84 + rnd.uniform(-11, 11), rnd.uniform(44, 54), rnd.uniform(0, 3)))
    K = [(a, b) for a in range(len(P)) for b in range(a + 1, len(P)) if math.dist(P[a][:2], P[b][:2]) < 122]
    return P, K
PTS, LINKS = _pack()


def lens(c, x, y, r, a, t, links, brk, load, seen=1.0):
    """links 0..1 lights the net; brk 0..1 breaks it (bits stretch and stream down); load = sag under gravity"""
    if a <= 0: return
    c.save(); c.translate(x, y); s = .75 + .25 * back(a); c.scale(s, s); c.push_group()
    c.new_sub_path(); c.arc(0, 0, r, 0, 7); fill(c, "#7F1D1D"); c.fill_preserve(); c.save(); c.clip()
    z = r / 380 if r > 300 else r / 300
    c.scale(z, z)
    pos = []
    for (px, py, pr_, ro) in PTS:
        yy = py + load * 16 * (1 - (px / 420) ** 2) + 2.5 * math.sin(t * 3 + px)
        if brk > 0:
            yy = (yy + brk * (t - wt("push", "whack")) * (430 + 160 * math.sin(px * .02 + 1)) + 546) % 1092 - 546
        pos.append((px, yy))
    for k, ((px, py, q, ro), (u, v)) in enumerate(zip(PTS, pos)):
        g = cl(seen * 1.8 - .8 * (k * 29 % 100) / 100)
        if g <= 0: continue
        q *= back(g)
        e = 1 - .42 * brk
        c.save(); c.translate(u, v); c.rotate(ro * (1 - brk)); c.scale(e, 1 / e if brk else .88)
        ci(c, 0, 0, q + 4, "#450A0A"); ci(c, 0, 0, q, "#EF4444" if k % 3 else "#FB7185"); ci(c, -q * .3, -q * .3, q * .25, "#FECACA", .8)
        c.restore()
    n = len(LINKS)
    for k, (i, j) in enumerate(LINKS):
        al = cl(links * 1.6 - .6 * (k * 37 % n) / n) * (1 - brk)
        if al > 0:
            line(c, [pos[i], pos[j]], 22, "#7C2D12", al, 1); line(c, [pos[i], pos[j]], 11, YEL, al, 1)
    for (u, v) in pos: ci(c, u, v, 13, YEL, links * (1 - brk))
    c.restore(); c.new_sub_path(); c.arc(0, 0, r, 0, 7); c.set_line_width(13); fill(c, WHITE); c.stroke()
    c.pop_group_to_source(); c.paint_with_alpha(cl(a)); c.restore()


def slap(c, x, y, a):
    """open palm coming down on the bottle's base"""
    if a <= 0: return
    c.save(); c.translate(x, y); c.push_group()
    line(c, [(150, -60), (420, -230)], 132, "#0B1220", 1, 1); line(c, [(150, -60), (420, -230)], 116, "#1D4ED8", 1, 1)
    for w, col in ((78, SKIN_D), (64, SKIN)):
        line(c, [(-128, -36), (130, -44)], w, col, 1, 1)
    line(c, [(-60, -34), (-150, -24)], 40, SKIN, 1, 1)
    c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()


def draw(c, t):
    A = 1 - cta_amount(t); T = core.TOTAL
    so, ne, pu, th, lo = [S(k) for k in ("solid", "net", "push", "thin", "loop")]
    wh, thin, stop, ev = wt("push", "whack") + .08, wt("thin", "thinner"), wt("loop", "pushing"), wt("loop", "even") - .1
    cm = cam(t); bk = ease(pr(t, ev, .35))
    c.save(); rr(c, 40, 388, 1000, 922, 46); c.clip()
    g = cairo.LinearGradient(0, 388, 0, 1310); g.add_color_stop_rgb(0, *hexc("#123B52")[:3]); g.add_color_stop_rgb(1, *hexc("#0F1B3A")[:3]); c.set_source(g); c.paint()
    c.save(); setcam(c, cm)
    if t < so + .6:
        hook_world(c, t, 1 - ease(pr(t, so - .1, .4)), 1 - ease(pr(t, so - .1, .4)))
    elif bk < 1:
        table(c)
        hit = pr(t, wh, .5); jolt = 26 * math.sin(hit * 16) * (1 - hit) if 0 < hit < 1 else 0
        flow = ease(pr(t, th - .1, .35)) * (1 - ease(pr(t, stop - .1, .3)))
        gone = ease(pr(t, th, wt("thin", "once") + .3 - th))
        fries(c, KX, ease(pr(t, th + .2, wt("thin", "once") - th)), t)
        if t > th - .1:                                       # gush
            front = lerp(MOUTH, TABLE - 60, pr(t, th - .1, .3) ** 2); tail = lerp(MOUTH - 4, TABLE - 215, pr(t, stop, .3) ** 2)
            if tail < TABLE - 216:
                c.new_path(); ys = [tail + (front - tail) * k / 30 for k in range(31)]
                f = lambda y: (47 + 14 * math.sin(y * .03 - t * 24)) * (1 - .3 * pr(t, stop - .1, .3))
                for y in ys: c.line_to(KX - f(y), y)
                for y in ys[::-1]: c.line_to(KX + f(y + 40), y)
                c.close_path(); fill(c, KET); c.fill()
                line(c, [(KX - 20, tail + 20), (KX - 20, max(tail + 20, front - 60))], 10, KET_L, .8 * flow, 1)
            for a0, b, k in RN[:30]:
                q = (t * (1.2 + k) + b) % 1; vx = (a0 * 2 - 1) * 480
                ci(c, KX + vx * q, 1140 - (110 + 260 * k) * 4 * q * (1 - q) + 120 * q, 8 + 13 * k, KET if k < .6 else KET_L, flow * (1 - q))
        lv = lerp(BASE + 52, 700, gone)
        still = 1 if t < th or t > stop + .2 else 0
        bottle(c, KX, lv + 0, KET, KET_L, (30 + 4 * math.sin(t * 5) + 26 * win(t, wt("push", "gravity"), wt("push", "but"))) * still + .01, t)
        # solid: the ketchup is one locked block
        w = win(t, wt("solid", "acts"), ne) + win(t, wt("loop", "holds"), ev + .3)
        if w > 0:
            c.save(); c.set_dash([26, 16], t * 40); shape(c, KX, lambda y: inner(y) - 12, lv + 22, MOUTH - 14); c.set_line_width(9); fill(c, YEL, w); c.stroke(); c.restore()
            lock_icon(c, KX, 640 if t < ne else 775, (2.1 if t < ne else 1.1) * sc_in(t, wt("solid", "acts") if t < ne else wt("loop", "holds")), 0, YEL, w)
        ga = win(t, wt("push", "gravity"), wt("push", "but"))
        for q in (-1, 1): arrow(c, KX + q * 225, 560, KX + q * 225, 860 + 14 * math.sin(t * 8), CYAN, ga, eout(pr(t, wt("push", "gravity") - .1, .4)), 40)
        if t > pu:
            y0 = lerp(-120, BASE, pr(t, wh - .22, .22) ** 2) if t < wh else BASE + jolt * .3 - 330 * ease(pr(t, wh + .5, .4))
            slap(c, KX, y0, win(t, wh - .3, th + .15, .2))
        fl = win(t, wh + .06, wh + .4, .12)
        if fl > 0:
            for k in range(9):
                an = math.pi + k * math.pi / 8; line(c, [(KX + 190 * math.cos(an), BASE + 20 + 120 * math.sin(an)), (KX + 290 * math.cos(an), BASE + 20 + 200 * math.sin(an))], 16, YEL, fl, 1)
    c.restore()
    # hook accents
    hk = 1 - ease(pr(t, so - .1, .3))
    def accents(a, tt):
        if a <= 0: return
        pill(c, "NOTHING", 868, 1000, 42, "#7F1D1D", WHITE, a=a * A, outline=RED, pad=20)
        pill(c, "WATER", 160, 985, 36, DARK, CYAN, a=a * A, outline=CYAN, pad=20)
    accents(hk, t)
    # solid beat
    a = win(t, wt("solid", "isn't"), wt("solid", "it")+.1) * A
    if a > 0:
        c.save(); c.translate(205, 800); s = sc_in(t, wt("solid", "isn't")); safe_scale(c, s, s)
        c.new_path(); c.move_to(0, -120); c.curve_to(30, -50, 85, -10, 85, 45); c.arc(0, 45, 85, 0, math.pi); c.curve_to(-85, -10, -30, -50, 0, -120); c.close_path(); fill(c, WAT, a); c.fill()
        el(c, -34, 55, 13, 26, WAT_L, a, .3); c.restore()
        cross(c, 205, 815, 190 * sc_in(t, wt("solid", "liquid")), RED, a * (t > wt("solid", "liquid") - .15), 30)
    tag(c, t, "NOT A TRUE LIQUID", 540, 1235, RED, wt("solid", "liquid"), wt("solid", "acts"), A, 42)
    tag(c, t, "ACTS LIKE A SOLID", 540, 1235, YEL, wt("solid", "acts"), ne, A, 46)
    # net beat, then the small lens beside the bottle
    big = 1 - eio(pr(t, pu - .1, .5))
    al = win(t, ne + .05, th + .05) * A
    if al > 0:
        br = ease(pr(t, wh, .18))
        lens(c, lerp(268, 540, big), lerp(840, 815, big), lerp(200, 385, big), al, t,
             ease(pr(t, wt("net", "touching") - .1, wt("net", "big") - wt("net", "touching"))), br, win(t, wt("push", "gravity"), wt("push", "but")) , pr(t, ne, 1.0))
    tag(c, t, "TOMATO BITS", 540, 1245, KET_L, wt("net", "tomato"), wt("net", "locked"), A, 44)
    tag(c, t, "ONE BIG NET", 540, 1245, YEL, wt("net", "one"), pu, A, 48)
    tag(c, t, "GRAVITY", 885, 1100, CYAN, wt("push", "gravity"), wt("push", "but"), A, 38)
    tag(c, t, "NET HOLDS", 255, 1105, GREEN, wt("push", "can't"), wh, A, 42)
    tag(c, t, "NET BREAKS", 255, 1105, RED, wh, th, A, 42)
    # thin beat
    a = win(t, wt("thin", "up"), lo) * A
    if a > 0:
        n = int(1000 * eout(pr(t, wt("thin", "up"), thin - wt("thin", "up"))))
        s = sc_in(t, wt("thin", "up")); c.save(); c.translate(222, 640); safe_scale(c, s, s)
        text(c, "UP TO", 0, -78, 38, WHITE, "black", a=a, stroke=10)
        text(c, f"{max(n, 1):,}x", 0, 10, 78, YEL, "black", a=a, stroke=16); text(c, "THINNER", 0, 74, 52, WHITE, "black", a=a, stroke=12); c.restore()
    tag(c, t, "ALL AT ONCE", 838, 720, RED, wt("thin", "everything"), lo, A, 40)
    tag(c, t, "STOPS", 235, 760, CYAN, stop, ev + .1, A, 48)
    tag(c, t, "HOLDS AGAIN", 838, 760, YEL, wt("loop", "holds"), ev + .1, A, 40)
    if bk > 0:                                                # back to the first frame
        c.push_group()
        c.set_source(g); c.paint(); c.save(); setcam(c, HOOKCAM); hook_world(c, t - T); c.restore(); accents(1, t - T)
        c.pop_group_to_source(); c.paint_with_alpha(bk)
    c.restore()
    rr(c, 40, 388, 1000, 922, 46); c.set_line_width(5); fill(c, "#475569", A); c.stroke()

    L1, L2 = "OPEN. UPSIDE DOWN.", "WHY WON'T IT FALL OUT?"
    hook_title(c, t, L1, L2, so)
    b = ease(pr(t, ev + .1, .3))
    if b > 0: text(c, L1, 540, 250, 74, WHITE, "black", a=A * b); text(c, L2, 540, 345, 66, YEL, "black", a=A * b)
    for lid, lab, col in (("solid", "AT REST", CYAN), ("net", "UP CLOSE", AMBER), ("push", "WHAT IT TAKES", GREEN), ("thin", "THE NET IS GONE", RED)):
        scene_label(c, t, lid, lab, col)
    lb = win(t, lo + .15, ev)
    if lb > 0: pill(c, "NO MORE PUSH", 540, 200, 38, DARK, CYAN, a=A * lb, outline=CYAN, pad=30)


def SFX():
    return [(.15, "low"), (wt("hook", "upside"), "pop"), (wt("hook", "nothing"), "warn"),
            (wt("solid", "isn't"), "pop"), (wt("solid", "liquid"), "warn"), (wt("solid", "acts"), "ok"),
            (wt("net", "tomato"), "wake"), (wt("net", "touching"), "rise"), (wt("net", "one"), "ok"),
            (wt("push", "gravity"), "low"), (wt("push", "can't"), "blip"), (wt("push", "whack") + .08, "rumble"), (wt("push", "whack") + .1, "warn"),
            (wt("thin", "up"), "rise"), (wt("thin", "thinner"), "success"), (wt("thin", "everything"), "rumble"), (wt("thin", "once"), "pop"),
            (wt("loop", "pushing"), "low"), (wt("loop", "holds"), "ok"), (wt("loop", "open"), "pop")]
