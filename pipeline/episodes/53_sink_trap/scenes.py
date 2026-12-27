"""Episode 53: Why does the pipe under your sink have a bend? (P-trap: a plug of water blocks sewer gas; the roof vent stops it
being siphoned out; an unused trap dries out and smells.) One world, one camera: cutaway sink + drain, zooming out to the house."""
import random
from hm.core import *
from hm.props import *
import hm.core as core

DARK = "#0F172A"
INSIDE = "#0A1020"
WATER = "#38BDF8"
WATER_L = "#BAE6FD"
GAS = "#A3E635"
WALLC = "#1E293B"
_r = random.Random(5)
RN = [(_r.random(), _r.random(), _r.random()) for _ in range(80)]
FULL, EMPTY = 900, 1176        # water level (y): at the weir / below the bend
STX = 925                      # vertical stack


def win(t, a0, a1, d=0.3):
    return ease(pr(t, a0 - 0.15, d)) * (1 - ease(pr(t, a1 - 0.15, d)))


def sc_in(t, t0): return back(pr(t, t0 - 0.15, 0.35))


def ci(c, x, y, r, col, a=1.0):
    if r <= 0 or a <= 0: return
    c.new_sub_path(); c.arc(x, y, r, 0, 2 * math.pi); fill(c, col, a); c.fill()


def tag(c, t, s, x, y, col, t0, t1, a=1.0, size=40):
    w = win(t, t0 - 0.05, t1)
    if w > 0: pill(c, s, x, y, size, DARK, col, a=a * w, outline=col, pad=24, sc=sc_in(t, t0))


def arc_pts(cx, cy, r, a0, a1, n=24):
    return [(cx + r * math.cos(math.radians(lerp(a0, a1, k / n))), cy + r * math.sin(math.radians(lerp(a0, a1, k / n)))) for k in range(n + 1)]


# centre lines (world = screen coordinates at camera scale 1)
TRAP = [(380, 680), (380, 1000)] + arc_pts(490, 1000, 110, 180, 0) + [(600, 960)] + arc_pts(710, 960, 110, 180, 270)
ARM = [(710, 850), (STX, 850)]
STACK = [(STX, -640), (STX, 1420)]
DRAIN = TRAP + [(STX - 30, 850), (STX - 12, 880), (STX - 12, 1400)]          # water's way down
GASWAY = [(STX, 1400), (STX, 850)] + TRAP[::-1] + [(380, 560), (380, 380)]   # gas's way up


def cum(p):
    o = [0]
    for i in range(1, len(p)): o.append(o[-1] + math.dist(p[i - 1], p[i]))
    return o


CD, CG = cum(DRAIN), cum(GASWAY)


def at(p, cu, s):
    s = cl(s, 0, cu[-1] - 1e-6)
    for i in range(1, len(p)):
        if s <= cu[i]: return lp(p[i - 1], p[i], (s - cu[i - 1]) / max(1e-6, cu[i] - cu[i - 1]))
    return p[-1]


G_SURF = CG[1] + (STX - 710) + math.pi * 55 + 0      # distance at which gas meets a full trap
G_SINK = CG[-2]


def line(c, pts, w, col, a=1.0, cap=0):
    if a <= 0: return
    c.new_path()
    for p in pts: c.line_to(*p)
    c.set_line_width(w); c.set_line_cap(cap); c.set_line_join(1); fill(c, col, a); c.stroke(); c.set_line_cap(0)


def poly(c, pts, col, a=1.0):
    c.new_path()
    for p in pts: c.line_to(*p)
    c.close_path(); fill(c, col, a); c.fill()


# ---------- state over time ----------
def level(t):
    """height of the water in the bend"""
    y = lerp(EMPTY, FULL, eio(pr(t, wt("seal", "some") - 0.2, 1.1)))
    y = lerp(y, 1090, ease(pr(t, wt("vent", "suck") - 0.05, 0.75)))
    y = lerp(y, FULL, ease(pr(t, wt("vent", "roof") - 0.1, 0.6)))
    y = lerp(y, 1120, pr(t, wt("dry", "unused"), wt("dry", "evaporates", end=True) - wt("dry", "unused")))
    y = lerp(y, FULL, eio(pr(t, wt("loop", "tap"), 0.9)))
    return y


def flow(t):
    return max(win(t, wt("seal", "use"), S("plug") + 1.6), win(t, S("vent"), wt("vent", "roof")), win(t, wt("loop", "run"), wt("loop", "weird") + 0.2))


def xray(t):
    return ease(pr(t, wt("gas", "drain") - 0.1, 0.45)) * (1 - ease(pr(t, wt("loop", "weird") + 0.05, 0.45)))


def gas_front(t):
    """how far the gas gets"""
    g = lerp(0, CG[-1], pr(t, S("gas") + 0.5, wt("gas", "up", end=True) - S("gas") - 0.4))
    g = lerp(g, G_SURF, ease(pr(t, wt("seal", "some") - 0.3, 0.7)))
    g = lerp(g, CG[-1], ease(pr(t, wt("dry", "evaporates", end=True) - 0.1, 0.75)))
    g = lerp(g, G_SURF, ease(pr(t, wt("loop", "tap") + 0.1, 0.7)))
    return g


KEYS = None
def cam(t):
    """(world x, world y, scale): world point shown at the stage centre (540, 865)"""
    K = [(0, (540, 865, 1.0)), (wt("seal", "some") - 0.3, (500, 940, 1.42)), (S("vent") - 0.1, (540, 880, 1.12)),
         (wt("vent", "so") - 0.05, (430, 330, 0.425)), (S("dry") - 0.1, (540, 865, 1.0)), (S("loop") - 0.1, (540, 865, 1.0))]
    v = K[0][1]
    for t0, k in K[1:]:
        x = eio(pr(t, t0, 0.6)); v = tuple(lerp(v[i], k[i], x) for i in range(3))
    return v


def scr(cm, x, y): return 540 + (x - cm[0]) * cm[2], 865 + (y - cm[1]) * cm[2]


# ---------- drawing ----------
def puff(c, x, y, r, a, k=0):
    if a <= 0: return
    glow(c, x, y, r * 2.1, GAS, 0.35 * a)
    for dx, dy, q in ((-0.5, 0.15, 0.62), (0.5, 0.2, 0.58), (0, -0.25, 0.75)): ci(c, x + dx * r, y + dy * r, r * q, "#84CC16" if k % 2 else GAS, 0.72 * a)


def house(c, t, a):
    if a <= 0: return
    c.push_group()
    poly(c, [(-760, -180), (210, -560), (1180, -180)], "#7F1D1D")
    poly(c, [(-620, -190), (210, -510), (1040, -190)], "#0F2038")
    c.rectangle(-620, -190, 1660, 1470); fill(c, "#16263F"); c.fill()
    c.rectangle(-620, -190, 1660, 26); fill(c, "#475569"); c.fill()
    line(c, [(-620, -180), (-620, 1290)], 44, "#64748B"); line(c, [(1040, -180), (1040, 1290)], 44, "#64748B")
    line(c, [(-800, -165), (210, -560), (1220, -165)], 50, "#DC2626", cap=1)
    # window + bath, so it reads as a bathroom
    rr(c, -470, 60, 330, 380, 20); fill(c, "#FDE68A", 0.9); c.fill(); line(c, [(-305, 60), (-305, 440)], 16, "#64748B"); line(c, [(-470, 250), (-140, 250)], 16, "#64748B")
    rr(c, -540, 930, 520, 270, 110); fill(c, "#E2E8F0"); c.fill(); rr(c, -570, 900, 580, 60, 30); fill(c, "#F8FAFC"); c.fill()
    rr(c, 200, 20, 360, 330, 40); fill(c, "#7DD3FC", 0.55); c.fill_preserve(); c.set_line_width(16); fill(c, "#CBD5E1"); c.stroke()
    c.rectangle(-1400, 1262, 3900, 700); fill(c, "#3F2A1D"); c.fill(); c.rectangle(-1400, 1262, 3900, 26); fill(c, "#15803D"); c.fill()
    c.pop_group_to_source(); c.paint_with_alpha(a)


def world(c, t, tt, hs):
    """hs = how much of the house shows (0 close-up, 1 zoomed out)"""
    x = xray(t); fl = flow(t); lv = level(t)
    # room: tiled wall + cabinet
    if hs < 1:
        a = 1 - hs
        c.rectangle(-600, -200, 2400, 1700); fill(c, WALLC, a); c.fill()
        c.set_line_width(4); fill(c, "#273449", a)
        for k in range(-6, 14): c.move_to(k * 120, 300); c.line_to(k * 120, 720)
        for k in range(3, 7): c.move_to(-600, k * 105); c.line_to(1700, k * 105)
        c.stroke()
        c.rectangle(-600, 720, 2400, 800); fill(c, "#172033", a); c.fill()
        c.rectangle(850, 200, 900, 1300); fill(c, "#33251F", a); c.fill()          # inside of the wall
        c.set_line_width(10); fill(c, "#475569", a); c.move_to(850, 200); c.line_to(850, 1500); c.stroke()
        c.rectangle(-600, 1232, 1450, 300); fill(c, "#0F172A", a); c.fill()
    house(c, t, hs)
    # sewer
    if hs < 0.999: glow(c, STX, 1300, 170, GAS, 0.35 * x * (1 - hs))
    # pipes: wall, then hollow inside
    for w, col in ((134, "#475569"), (124, "#CBD5E1")):
        line(c, STACK, w, col); line(c, ARM, w, col)
    c.save(); c.rectangle(640, 700, 400, 400); c.clip(); line(c, STACK, 102, "#CBD5E1"); c.restore()
    for w, col in ((134, "#475569"), (124, "#CBD5E1")): line(c, TRAP, w, col)
    line(c, [(700, 850), (STX, 850)], 124, "#CBD5E1")
    if x < 1:                                      # shiny outside
        c.push_group()
        line(c, [(354, 700), (354, 1000)], 20, "#F8FAFC")
        line(c, arc_pts(490, 1000, 136, 180, 0) + [(626, 960)][:0], 18, "#F8FAFC")
        line(c, [(720, 822), (850, 822)], 16, "#F8FAFC"); line(c, [(STX - 28, -600), (STX - 28, 1420)], 18, "#F8FAFC")
        c.pop_group_to_source(); c.paint_with_alpha((1 - x) * 0.85)
    if x > 0:
        c.push_group()
        for p in (STACK, ARM, TRAP): line(c, p, 100, INSIDE)
        # everything inside the pipe
        c.save(); c.rectangle(-600, lv + 4 * math.sin(tt * 7) * (0.4 + fl), 1250, 2000); c.clip(); line(c, TRAP, 100, WATER)
        c.restore()
        if lv < EMPTY - 12:
            c.save(); c.rectangle(-600, lv, 1250, 9); c.clip(); line(c, TRAP, 100, WATER_L); c.restore()
        if fl > 0:
            line(c, [(380, 690), (380, max(lv, 720) + 20)], 46 * fl, WATER)
            if lv < FULL + 25:                     # spills over the weir, runs down the stack
                q = fl * cl((FULL + 25 - lv) / 20)
                line(c, [(640, 888), (STX - 40, 890)], 26 * q, WATER); line(c, [(STX - 30, 880), (STX - 30, 1420)], 34 * q, WATER)
            n = 26
            for k in range(n):                     # bright streaks show the current
                s = ((k / n + tt * 0.42) % 1) * CD[-1]; p = at(DRAIN, CD, s); q = at(DRAIN, CD, s + 34)
                off = 26 if p[0] > 640 and p[1] < 870 else 0
                if p[0] > 460 and lv > FULL + 25: continue
                line(c, [(p[0], p[1] + off), (q[0], q[1] + off)], 9, WATER_L, 0.9 * fl, 1)
        gf = gas_front(t)
        ga = x * (1 - 0.0 * fl)
        n = 30
        for k in range(n):
            s = ((k / n + tt * 0.16) % 1) * CG[-1]
            if s < gf:
                p = at(GASWAY, CG, s); r = 20 + 9 * RN[k][0]
                if s < G_SINK - 10: puff(c, p[0] + 18 * math.sin(tt * 2 + k * 2), p[1] + 14 * math.sin(tt * 2.6 + k), r, ga * cl((gf - s) / 70), k)
        if gf < G_SURF + 5 and gf > G_SURF - 60 and lv < FULL + 60:      # gas crowding against the water
            for k in range(5):
                b = abs(math.sin(tt * 3 + k * 1.3)); puff(c, 628 + 28 * k + 8 * math.sin(tt * 4 + k), 846 - 18 * (k % 2) + 20 * b, 21, ga, k)
        # keep the inside inside
        c.pop_group_to_source(); c.paint_with_alpha(x)
        for q in (TRAP, ARM): pass
    # nuts
    for (nx, ny, nw, nh) in ((302, 905, 156, 50), (735, 772, 48, 156)):
        rr(c, nx, ny, nw, nh, 12); fill(c, "#94A3B8", 1 - 0.72 * x); c.fill_preserve(); c.set_line_width(5); fill(c, "#475569", 1 - 0.4 * x); c.stroke()
    # ---- sink on top: counter, basin (cut open), faucet
    rr(c, 60, 505, 700, 42, 16); fill(c, "#F1F5F9"); c.fill()
    c.move_to(165, 520); c.curve_to(170, 660, 250, 700, 330, 700); c.line_to(430, 700); c.curve_to(510, 700, 590, 660, 595, 520); c.close_path(); fill(c, "#E2E8F0"); c.fill()
    c.move_to(195, 512); c.curve_to(200, 640, 270, 672, 345, 672); c.line_to(415, 672); c.curve_to(490, 672, 560, 640, 565, 512); c.close_path(); fill(c, "#64748B"); c.fill()
    c.rectangle(336, 668, 88, 34); fill(c, INSIDE if x > 0.5 else "#334155"); c.fill()
    if fl > 0:
        line(c, [(380, 480), (380, 700)], 32 * fl, WATER); line(c, [(376, 480), (376, 690)], 9 * fl, WATER_L)
        c.save(); c.translate(380, 664); c.scale(1, 0.2); ci(c, 0, 0, 105 * fl, WATER); c.restore()
        for k in range(6):
            q = (tt * 2.4 + RN[k][0]) % 1; ci(c, 380 + (RN[k][1] - 0.5) * 230 * q, 655 - 110 * q * (1 - q) * 2, 7, WATER_L, fl * (1 - q))
    else:                                          # a slow drip keeps the first frame alive
        q = ((tt + 0.35) * 0.9) % 1
        if hs == 0 and x < 0.2: ci(c, 380, 478 + 190 * q * q, 10, WATER)
    line(c, [(640, 510), (640, 470)], 44, "#94A3B8"); line(c, [(640, 480), (640, 440), (400, 440), (380, 458), (380, 474)], 34, "#CBD5E1")
    rr(c, 616, 396 + 6 * fl, 78, 22, 10); fill(c, "#CBD5E1"); c.fill()


def face(c, t, x, y, r, a, bad):
    if a <= 0: return
    c.save(); c.translate(x + 6 * bad * math.sin(t * 22), y); c.push_group()
    ci(c, 0, 0, r, lerp_col("#FDE047", "#A3E635", bad * 0.8))
    if bad > 0.5:
        for q in (-1, 1): line(c, [(q * .55 * r, -.38 * r), (q * .2 * r, -.2 * r), (q * .55 * r, -.02 * r)], 11, "#1E293B", cap=1)
        line(c, [(-.45 * r, .5 * r), (-.22 * r, .36 * r), (0, .5 * r), (.22 * r, .36 * r), (.45 * r, .5 * r)], 11, "#1E293B", cap=1)
    else:
        for q in (-1, 1): ci(c, q * .35 * r, -.18 * r, .12 * r, "#1E293B")
        c.new_sub_path(); c.arc(0, .1 * r, .45 * r, 0.4, math.pi - 0.4); c.set_line_width(11); c.set_line_cap(1); fill(c, "#1E293B"); c.stroke(); c.set_line_cap(0)
    c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()


def arrow(c, x0, y0, x1, y1, col, a, p=1.0, w=26):
    if a <= 0 or p <= 0.05: return
    d = math.dist((x0, y0), (x1, y1)) * p; h = min(50, d * 0.6)
    c.save(); c.translate(x0, y0); c.rotate(math.atan2(y1 - y0, x1 - x0))
    poly(c, [(0, -w / 2), (d - h, -w / 2), (d - h, -w * 1.2), (d, 0), (d - h, w * 1.2), (d - h, w / 2), (0, w / 2)], col, a); c.restore()


def mystery(c, tt, a):
    """glowing ring and question mark on the bend"""
    if a <= 0: return
    p = 0.5 + 0.5 * math.sin(tt * 5)
    glow(c, 490, 1040, 290, YEL, (0.22 + 0.16 * p) * a)
    c.save(); c.translate(490, 1030); c.rotate(tt * 0.7); c.set_dash([46, 26]); c.new_sub_path(); c.arc(0, 0, 212 + 6 * p, 0, 2 * math.pi); c.set_line_width(13); fill(c, YEL, a); c.stroke(); c.set_dash([]); c.restore()
    text(c, "?", 490, 1040 + 8 * p, 150, YEL, "black", a=a, stroke=20)


def draw(c, t):
    A = 1 - cta_amount(t); T = core.TOTAL
    ga, se, pl, ve, dr, lo = [S(k) for k in ("gas", "seal", "plug", "vent", "dry", "loop")]
    tt = t if t < lo else t - T
    cm = cam(t); hs = ease(cl((0.95 - cm[2]) / 0.45))
    # ---- stage
    c.save(); rr(c, 40, 388, 1000, 922, 46); c.clip(); fill(c, "#0B2A45"); c.paint()
    c.save(); c.translate(540, 865); c.scale(cm[2], cm[2]); c.translate(-cm[0], -cm[1])
    world(c, t, tt, hs)
    # gas that got out of the drain fills the room
    out = max(win(t, wt("gas", "back"), wt("seal", "some")), win(t, wt("dry", "stinks") - 0.4, wt("loop", "tap") + 0.3))
    if out > 0:
        for k in range(12):
            q = (tt * 0.5 + RN[k][0]) % 1; puff(c, 380 + (RN[k][1] - 0.5) * 420 * q, 660 - 230 * q, 24 + 24 * q, out * (1 - q) * cl(q * 5), k)
    # evaporation wisps
    ev = win(t, wt("dry", "water") - 0.2, wt("dry", "now"))
    for k in range(6):
        q = (t * 0.7 + k / 6) % 1; y0 = level(t) - q * 400; xx = 350 + 12 * k
        if ev > 0: line(c, [(xx + 9 * math.sin(i * 1.1 + t * 5), y0 - 9 * i) for i in range(8)], 8, WATER_L, ev * (1 - q), 1)
    # cobweb while the sink sits unused
    cw = win(t, wt("dry", "unused"), wt("loop", "tap"))
    if cw > 0:
        for k in range(5):
            q = math.radians(8 + k * 19); line(c, [(195, 516), (195 + 130 * math.cos(q), 516 + 130 * math.sin(q))], 4, WHITE, 0.85 * cw)
        for r in (45, 80, 115): line(c, arc_pts(195, 516, r, 8, 84, 4), 4, WHITE, 0.85 * cw)
    # air down the vent
    av = win(t, wt("vent", "air") - 0.55, dr)
    for k in range(9):
        q = ((k / 9 + t * 0.8) % 1); y = -640 + q * 1440
        if av > 0: arrow(c, STX, y, STX, y + 105, CYAN, av * cl(q * 6) * cl((1 - q) * 6), 1, 34)
    c.restore()

    # ---- hook
    m = A * (1 - ease(pr(t, ga - 0.1, 0.3))) + A * ease(pr(t, wt("loop", "weird") + 0.1, 0.4))
    mystery(c, tt, m)
    # ---- gas
    a = win(t, ga, wt("seal", "each"))
    k0 = wt("gas", "back")
    face(c, t, 745, 640, 72, a * A, ease(pr(t, k0 + 0.1, 0.15)))
    # ---- plug
    a = win(t, wt("plug", "gas") - 0.05, ve)
    x, y = scr(cm, 745, 850)
    if a > 0: cross(c, x + 25, y + 200, 80 * sc_in(t, wt("plug", "gas")), RED, a, 22)
    a = win(t, wt("plug", "water") - 0.05, wt("plug", "gas"))
    if a > 0: check(c, x + 25, y + 200, 80, GREEN, a, 22, pr(t, wt("plug", "through") - 0.15, 0.3))
    # suction
    a = win(t, wt("vent", "suck") - 0.1, wt("vent", "so"))
    s = 12 * math.sin(t * 12)
    for q in (0, 1): arrow(c, *scr(cm, 655 + s + 95 * q, 850), *scr(cm, 735 + s + 95 * q, 850), RED, a, 1, 32)
    face(c, t, 745, 640, 72, A * win(t, wt("dry", "leave"), wt("loop", "run") + 0.2), ease(pr(t, wt("dry", "stinks") - 0.1, 0.15)))
    c.restore()
    rr(c, 40, 388, 1000, 922, 46); c.set_line_width(5); fill(c, "#475569", A); c.stroke()

    # ---- tags
    tag(c, t, "YOUR SINK", 185, 780, WHITE, wt("gas", "drain"), se, A, 32)
    tag(c, t, "SEWER", 745, 1245, GAS, wt("gas", "sewer"), se, A, 46)
    tag(c, t, "SEWER GAS", 765, 1010, GAS, wt("gas", "gas"), se, A, 32)
    x, y = scr(cm, 490, 1000)
    tag(c, t, "TRAPPED WATER", x, y - 30, CYAN, wt("seal", "stuck"), pl, A, 42)
    tag(c, t, "WATER: YES", 800, 530, GREEN, wt("plug", "water"), wt("plug", "gas"), A, 44)
    tag(c, t, "GAS: NO", 800, 530, RED, wt("plug", "gas"), wt("plug", "stopper"), A, 48)
    tag(c, t, "A STOPPER MADE OF WATER", 540, 1240, CYAN, wt("plug", "stopper"), ve, A, 46)
    tag(c, t, "SUCKED OUT", 300, 1240, RED, wt("vent", "suck"), wt("vent", "so") + 0.1, A, 46)
    tag(c, t, "VENT PIPE", 905, 470, CYAN, wt("vent", "roof") - 0.35, dr, A, 38)
    tag(c, t, "AIR IN = WATER STAYS", 420, 1268, GREEN, wt("vent", "air"), dr, A, 42)
    tag(c, t, "WEEKS LATER...", 185, 780, AMBER, wt("dry", "unused"), wt("dry", "now"), A, 28)
    tag(c, t, "PLUG GONE", 230, 1240, RED, wt("dry", "now"), lo, A, 46)
    tag(c, t, "REFILLED", 230, 1240, GREEN, wt("loop", "refills"), wt("loop", "weird") + 0.2, A, 46)

    # ---- titles
    L1, L2 = "THE BEND IN THE PIPE", "WHAT'S IT BLOCKING?"
    hook_title(c, t, L1, L2, ga)
    t2 = wt("loop", "weird") - 0.05; b = ease(pr(t, t2, 0.35))
    if b > 0:
        text(c, L1, 540, 250, 74, WHITE, "black", a=A * b); text(c, L2, 540, 345, 66, YEL, "black", a=A * b)
    for lid, lab, col in (("gas", "WHAT'S DOWN THERE", GAS), ("seal", "WHAT THE BEND HOLDS", CYAN), ("plug", "THE WATER PLUG", GREEN), ("vent", "WHY THERE'S A PIPE ON YOUR ROOF", CYAN), ("dry", "THE UNUSED SINK", AMBER)):
        scene_label(c, t, lid, lab, col)
    lb = win(t, lo + 0.15, t2)
    if lb > 0: pill(c, "THE EASY FIX", 540, 200, 38, DARK, GREEN, a=A * lb, outline=GREEN, pad=30)


def SFX():
    return [(0.2, "resolve"), (wt("hook", "bend") - 0.1, "pop"), (wt("hook", "blocking") - 0.1, "low"),
            (wt("gas", "drain") - 0.1, "wake"), (wt("gas", "sewer") - 0.1, "rumble"), (wt("gas", "gas") - 0.1, "pop"), (wt("gas", "back"), "warn"),
            (wt("seal", "use"), "blip"), (wt("seal", "some") - 0.1, "rise"), (wt("seal", "stuck") - 0.1, "ok"),
            (wt("plug", "through") - 0.1, "ok"), (wt("plug", "gas") - 0.1, "warn"), (wt("plug", "stopper") - 0.1, "success"),
            (wt("vent", "suck") - 0.1, "low"), (wt("vent", "roof") - 0.3, "pop"), (wt("vent", "air") - 0.1, "ok"),
            (wt("dry", "unused"), "tick"), (wt("dry", "long"), "tick"), (wt("dry", "evaporates") - 0.1, "rise"), (wt("dry", "stinks") - 0.1, "warn"),
            (wt("loop", "run") - 0.1, "wake"), (wt("loop", "refills") - 0.1, "rise"), (wt("loop", "bend") - 0.1, "success")]
