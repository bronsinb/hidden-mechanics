"""Episode 55: Why a champagne cork won't fit back in (straight 31 mm cylinder squeezed into an ~18 mm neck, only halfway;
outside half = mushroom top; wire cage; gas pressure; the squeezed half springs open). One bottle, one camera."""
import random
from hm.core import *
from hm.props import *
import hm.core as core

DARK = "#0F172A"
GLASS, GLASS_D, GLASS_L = "#15803D", "#14532D", "#4ADE80"
WINE, WINE_L = "#EAB94A", "#FEF3C7"
CORK, CORK_D, CORK_L = "#D9A566", "#8A5A2B", "#F0CB94"
GOLD, GOLD_D, GOLD_L = "#EAB308", "#A16207", "#FEF08A"
STEEL, STEEL_D, STEEL_L = "#94A3B8", "#475569", "#E2E8F0"
SKIN, SKIN_D = "#F5C79A", "#C98B57"
_r = random.Random(11)
RN = [(_r.random(), _r.random(), _r.random()) for _ in range(150)]
X, MOUTH, HB = 540, 880, 77           # neck centre, top of the bottle, half bore (18 mm at 8.5 px/mm)
CH = 408                              # cork length (48 mm)
N = 36


def win(t, a0, a1, d=0.3): return ease(pr(t, a0 - 0.15, d)) * (1 - ease(pr(t, a1 - 0.15, d)))
def sc_in(t, t0): return back(pr(t, t0 - 0.15, 0.35))


def ci(c, x, y, r, col, a=1.0):
    if r <= 0 or a <= 0: return
    c.new_sub_path(); c.arc(x, y, r, 0, 2 * math.pi); fill(c, col, a); c.fill()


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


def hgrad(x0, x1, cols):
    g = cairo.LinearGradient(x0, 0, x1, 0)
    for k, q in cols: g.add_color_stop_rgba(k, *hexc(q))
    return g


# ---------- cork shapes: half-width from top (0) to bottom (1)
def smooth(keys):
    out = []
    for i in range(N + 1):
        v = i / N
        for (a, wa), (b, wb) in zip(keys, keys[1:]):
            if v <= b: out.append(lerp(wa, wb, ease((v - a) / (b - a)))); break
    return out


CYL = [132 - (8 if i in (0, N) else 0) for i in range(N + 1)]
THIN = [HB - 2 - (4 if i in (0, N) else 0) for i in range(N + 1)]
HALF = smooth([(0, 124), (.03, 132), (.44, 132), (.5, HB), (1, HB)])
SEAT = smooth([(0, 92), (.07, 136), (.2, 152), (.36, 146), (.5, HB), (1, HB)])
FREE = smooth([(0, 92), (.07, 136), (.2, 152), (.34, 146), (.52, 92), (.72, 98), (.93, 122), (1, 118)])
def mix(p, q, x): return [lerp(a, b, x) for a, b in zip(p, q)]


def shape(t):
    p = mix(FREE, CYL, eio(pr(t, wt("start", "just") - 0.1, 0.5)))
    p = mix(p, THIN, eio(pr(t, wt("squeeze", "squeezes") - 0.1, wt("squeeze", "and") - wt("squeeze", "squeezes"))))
    p = mix(p, HALF, ease(pr(t, S("cage") - 0.15, 0.4)))
    p = mix(p, SEAT, eio(pr(t, wt("cage", "becomes"), wt("cage", "top") - wt("cage", "becomes"))))
    x = pr(t, wt("pop", "squeezed"), 0.75)
    p = mix(p, FREE, back(x) if x > 0 else 0)
    return p


REST = MOUTH - CH - 8                 # cork standing just above the mouth
def cork_y(t, tt):
    """top of the cork"""
    y = REST + (8 + 5 * math.sin(tt * 9)) * (1 - ease(pr(t, S("start"), .3))) - 44 * ease(pr(t, S("start"), 0.4))
    y = lerp(y, MOUTH - CH / 2, eout(pr(t, wt("squeeze", "punches") + 0.05, 0.28)))
    if S("push") < t < S("pop"): y += 3 * math.sin(t * 40) * win(t, wt("push", "pushes"), S("pop"))
    y = lerp(y, REST - 60, eout(pr(t, S("pop"), 0.3)))
    y += 10 * math.sin((t - S("pop")) * 3) * win(t, S("pop") + .3, S("loop"))
    y = lerp(y, REST + 8 + 5 * math.sin(tt * 9), eio(pr(t, wt("loop", "so") - 0.2, 0.45)))
    return y


def cam(t):
    K = [(0, (540, 905, 0.86)), (S("start") - 0.1, (540, 765, 1.0)), (S("cage") - 0.1, (540, 850, 1.25)), (S("push") - 0.1, (540, 960, 1.12)),
         (S("pop") - 0.03, (540, 770, 1.0)), (wt("loop", "so") - 0.25, (540, 905, 0.86))]
    v = K[0][1]
    for t0, k in K[1:]:
        x = eio(pr(t, t0, 0.55)); v = tuple(lerp(v[i], k[i], x) for i in range(3))
    return v


def scr(cm, x, y): return 540 + (x - cm[0]) * cm[2], 850 + (y - cm[1]) * cm[2]
def xray(t): return ease(pr(t, S("start"), 0.45)) * (1 - ease(pr(t, wt("loop", "so") - 0.2, 0.45)))


# ---------- drawing
def cork(c, y, p, rot=0.0, sq=0.0):
    c.save(); c.translate(X, y + CH); c.rotate(rot); c.scale(1 + sq * .5, 1 - sq); c.translate(0, -CH)
    pts = [(-p[i], CH * i / N) for i in range(N + 1)] + [(p[i], CH * i / N) for i in range(N, -1, -1)]
    c.new_path()
    for q in pts: c.line_to(*q)
    c.close_path(); c.set_source(hgrad(-150, 150, [(0, CORK_D), (.22, CORK), (.45, CORK_L), (.75, CORK), (1, CORK_D)])); c.fill_preserve()
    c.set_line_width(7); c.set_line_join(1); fill(c, "#5B3716"); c.stroke_preserve()
    c.save(); c.clip()
    for a, b, k in RN[:110]:                           # granules
        v = a * .8; w = p[int(v * N)]
        c.save(); c.translate((b * 2 - 1) * w, v * CH); c.scale(max(.3, w / 140), 1); ci(c, 0, 0, 5 + 8 * k, "#7C4A1E" if k > .45 else "#F7DDB0", .45); c.restore()
    c.rectangle(-200, CH * .84, 400, CH); fill(c, "#E7BE86", .75); c.fill()
    for v in (.84, .92): line(c, [(-200, CH * v), (200, CH * v)], 5, "#6B4320")
    c.restore(); c.new_path(); c.restore()


def outer(y):
    for (a, wa), (b, wb) in zip(G, G[1:]):
        if y <= b: return lerp(wa, wb, ease((y - a) / (b - a)))
    return G[-1][1]
G = [(MOUTH, 128), (912, 134), (930, 132), (946, 116), (1190, 126), (1560, 330), (2300, 334)]
YS = [MOUTH + 10 * k for k in range(0, 140)]


def outline(c, f):
    c.new_path()
    for y in YS: c.line_to(X - f(y), y)
    for y in YS[::-1]: c.line_to(X + f(y), y)
    c.close_path()


def bottle(c, t, tt, x):
    outline(c, outer); c.set_source(hgrad(200, 880, [(0, GLASS_D), (.3, GLASS), (.5, "#22A052"), (.7, GLASS), (1, GLASS_D)])); c.fill_preserve()
    c.set_line_width(8); fill(c, "#052E16"); c.stroke()
    if x < 1:                                          # shiny, closed outside
        c.push_group()
        c.save(); outline(c, outer); c.clip()
        poly(c, [(X - 150, 985), (X + 150, 985), (X + 330, 1420)] + [(X + 330 - 66 * k, 1420 + (26 if k % 2 else 0)) for k in range(1, 11)], GOLD)
        poly(c, [(X - 80, 985), (X - 40, 985), (X - 90, 1440), (X - 180, 1440)], GOLD_L, .8)
        poly(c, [(X + 70, 985), (X + 150, 985), (X + 330, 1440), (X + 170, 1440)], GOLD_D, .6)
        line(c, [(X - 150, 985), (X + 150, 985)], 14, GOLD_D)
        c.restore()
        line(c, [(X - 92, 896), (X - 92, 972)], 14, GLASS_L, .8, 1)
        # the neck is cut open above the foil, so the narrow hole is visible from the first frame
        c.rectangle(X - HB, MOUTH - 5, 2 * HB, 98); fill(c, "#04120C"); c.fill()
        c.pop_group_to_source(); c.paint_with_alpha(1 - x)
    if x > 0:
        c.push_group()
        f = lambda y: HB if y < 1190 else outer(y) - 49
        outline(c, f); fill(c, "#071a12"); c.fill()
        c.save(); outline(c, f); c.clip()
        lv = 1150
        c.rectangle(0, lv, 1080, 1400); fill(c, WINE); c.fill(); c.rectangle(0, lv, 1080, 9); fill(c, WINE_L); c.fill()
        for a, b, k in RN[:60]:
            q = (tt * (.25 + .3 * k) + b) % 1; y = 1620 - q * (1620 - lv); ci(c, X + (a * 2 - 1) * f(y) * .92, y, 4 + 6 * k, WINE_L, .85)
        c.restore()
        c.pop_group_to_source(); c.paint_with_alpha(x)


def hand(c, x, y, a):
    """flat hand pushing down from the right (side view)"""
    if a <= 0: return
    c.save(); c.translate(x, y); c.push_group()
    def bar(pts, w, col, ol):
        line(c, pts, w + 14, ol, 1, 1); line(c, pts, w, col, 1, 1)
    bar([(250, -60), (420, -190)], 96, "#2563EB", "#1E3A8A")
    bar([(150, -34), (225, -48)], 86, SKIN, SKIN_D)
    bar([(-110, -26), (150, -30)], 52, SKIN, SKIN_D)
    line(c, [(130, -34), (240, -62)], 80, SKIN, 1, 1)
    bar([(168, 10), (176, 84)], 40, SKIN, SKIN_D); line(c, [(165, -20), (172, 40)], 40, SKIN, 1, 1)
    line(c, [(-116, -14), (-100, -14)], 14, "#FDE3C8", 1, 1)
    line(c, [(212, -118), (292, -22)], 26, "#BFDBFE", 1, 1)
    c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()


def cage(c, y, k, rot):
    """wire cage; k 0..1 lowers it on"""
    if k <= 0: return
    c.save(); c.translate(X, y - 380 * (1 - eout(k))); c.push_group()
    lo = 262                                           # ring height, just under the lip
    for q, col in ((14, "#334155"), (8, "#E5E7EB")):
        for s in (-1, 1):
            c.move_to(s * 84, -4); c.curve_to(s * 190, 30, s * 158, 150, s * 140, lo); c.set_line_width(q); fill(c, col); c.stroke()
            c.move_to(s * 34, -4); c.curve_to(s * 70, 50, s * 56, 170, s * 48, lo); c.stroke()
        c.save(); c.translate(0, lo); c.scale(1, .16); c.new_sub_path(); c.arc(0, 0, 142, 0, 2 * math.pi); c.restore(); c.set_line_width(q); fill(c, col); c.stroke()
        c.save(); c.translate(156, lo + 6); c.scale(math.cos(rot), 1); c.new_sub_path(); c.arc(26, 0, 24, 0, 2 * math.pi); c.restore(); c.set_line_width(q); fill(c, col); c.stroke()
    rr(c, -98, -24, 196, 32, 14); fill(c, "#DC2626"); c.fill_preserve(); c.set_line_width(5); fill(c, "#7F1D1D"); c.stroke()
    rr(c, -80, -18, 90, 8, 4); fill(c, "#FCA5A5"); c.fill()
    c.pop_group_to_source(); c.paint_with_alpha(cl(k * 3)); c.restore()


def machine(c, y, w, jaw, plunge, a):
    """two steel jaws + plunger"""
    if a <= 0: return
    c.push_group()
    for s in (-1, 1):
        x0 = X + s * (w + 10 + 330 * (1 - jaw)); x1 = x0 + s * 150
        c.rectangle(min(x0, x1), y - 6, 150, CH + 8); c.set_source(hgrad(min(x0, x1), max(x0, x1), [(0, STEEL_D), (.4, STEEL_L), (1, STEEL)])); c.fill_preserve(); c.set_line_width(6); fill(c, "#1E293B"); c.stroke()
        rr(c, min(x1, x1 + s * 300), y + CH / 2 - 45, 300, 90, 8); fill(c, STEEL_D); c.fill()
        for q in (60, CH - 60): ci(c, (x0 + x1) / 2, y + q, 15, "#334155")
    py = plunge
    rr(c, X - 48, py - 560, 96, 540, 6); c.set_source(hgrad(X - 48, X + 48, [(0, STEEL_D), (.4, STEEL_L), (1, STEEL_D)])); c.fill()
    rr(c, X - 68, py - 50, 136, 46, 8); fill(c, AMBER); c.fill_preserve(); c.set_line_width(5); fill(c, "#78350F"); c.stroke()
    c.pop_group_to_source(); c.paint_with_alpha(a)


def cells(c, x, y, r, sq, a):
    """magnified cork: closed cells full of air, squashed sideways by sq"""
    if a <= 0: return
    c.save(); c.translate(x, y); s = .8 + .2 * back(a); c.scale(s, s); c.push_group()
    c.new_sub_path(); c.arc(0, 0, r, 0, 2 * math.pi); fill(c, "#3B2410"); c.fill_preserve(); c.save(); c.clip()
    c.scale(1 - .45 * sq, 1)
    d = 62
    for j in range(-5, 6):
        for i in range(-8, 9):
            cx = (i + .5 * (j % 2)) * d; cy = j * d * .87
            c.new_path()
            for k in range(6): c.line_to(cx + 31 * math.cos(math.radians(60 * k + 30)), cy + 31 * math.sin(math.radians(60 * k + 30)))
            c.close_path(); fill(c, "#BAE6FD", .92); c.fill()
    c.restore(); c.new_sub_path(); c.arc(0, 0, r, 0, 2 * math.pi); c.set_line_width(10); fill(c, CORK_L); c.stroke()
    c.pop_group_to_source(); c.paint_with_alpha(cl(a)); c.restore()


def dim(c, x, y, hw, col, a, s, size=40, dy=0):
    """width bracket with label"""
    if a <= 0: return
    line(c, [(x - hw, y), (x + hw, y)], 9, col, a)
    for q in (-1, 1): line(c, [(x + q * hw, y - 24), (x + q * hw, y + 24)], 9, col, a)
    pill(c, s, x, y + dy, size, DARK, col, a=a, outline=col, pad=20)


def spray(c, t, tt, a, big):
    for a0, b, k in RN[:46]:
        if a <= 0: return
        q = (tt * (1.0 + .6 * k) + b) % 1; vx = (a0 * 2 - 1) * (190 + 260 * big); up = 170 + 380 * big * k
        ci(c, X + (a0 * 2 - 1) * 60 + vx * q, MOUTH - 4 - up * 4 * q * (1 - q) * .8 + 260 * q * q, 7 + 9 * k, WINE_L if k > .4 else "#FCD34D", a * (1 - q) * cl(q * 9))


def tire(c, x, y, r, a, rot):
    if a <= 0: return
    ci(c, x, y, r, "#1F2937", a); c.new_sub_path(); c.arc(x, y, r, 0, 7); c.set_line_width(5); fill(c, "#64748B", a); c.stroke()
    ci(c, x, y, r * .6, "#CBD5E1", a); ci(c, x, y, r * .5, "#475569", a)
    for k in range(5): line(c, [(x, y), (x + r * .55 * math.cos(rot + k * 1.2566), y + r * .55 * math.sin(rot + k * 1.2566))], 12, "#CBD5E1", a)


def draw(c, t):
    A = 1 - cta_amount(t); T = core.TOTAL
    st, sq, ca, pu, po, lo = [S(k) for k in ("start", "squeeze", "cage", "push", "pop", "loop")]
    back_t = wt("loop", "so") - 0.2
    tt = t if t < back_t else t - T
    hk = max(1 - ease(pr(t, st - 0.05, 0.35)), ease(pr(t, back_t + .1, 0.4)))     # hook pose
    cm = cam(t); x = xray(t); p = shape(t); y = cork_y(t, tt)
    c.save(); rr(c, 40, 388, 1000, 922, 46); c.clip()
    g = cairo.LinearGradient(0, 388, 0, 1310); g.add_color_stop_rgb(0, *hexc("#2A1B4E")[:3]); g.add_color_stop_rgb(1, *hexc("#0F1B3A")[:3]); c.set_source(g); c.paint()
    for k, (a, b, q) in enumerate(RN[:22]):            # soft party lights
        glow(c, 60 + a * 960, 400 + b * 880, 50 + 60 * q, (AMBER, PURPLE, CYAN)[k % 3], .13 + .05 * math.sin(tt * 2 + k))
    c.save(); c.translate(540, 850); c.scale(cm[2], cm[2]); c.translate(-cm[0], -cm[1])

    # ---- machine timing
    mw = win(t, sq + .15, ca - .02, .4)
    jaw = eio(pr(t, wt("squeeze", "machine") - .1, .45)) * (1 - ease(pr(t, ca - .25, .3)))
    # behind: foam running over the lip
    bottle(c, t, tt, x)
    rot = .05 * math.sin(tt * 9) * hk + .1 * math.sin((t - po) * 2.2) * win(t, po + .2, wt("loop", "you"))
    sqz = (.05 + .04 * math.sin(tt * 9)) * hk
    foam = max(hk, win(t, po, back_t + 1))
    c.save()
    cork(c, y, p, rot, sqz)
    # gas push on the cork
    ga = win(t, wt("push", "gas") - .1, po)
    for k in range(3):
        q = (t * 1.6 + k / 3) % 1
        arrow(c, X - 46 + 46 * k, 1146 - 6 * q, X - 46 + 46 * k, 1098 - 8 * q, RED, ga, 1, 15)
    c.restore()
    if foam > 0:
        for k in range(9):
            if hk > 0 and 1 < k < 7: continue
            ci(c, X - 118 + 29.5 * k, MOUTH + 4 + 5 * math.sin(tt * 6 + k), 19 + 7 * RN[k][0], "#FFFBEB", foam * (.95 if hk > .5 else .85))
        for k in range(7):
            q = (tt * .5 + k / 7) % 1; s = -1 if k % 2 else 1; ci(c, X + s * (outer(MOUTH + 260 * q) + 2), MOUTH + 10 + 260 * q, 15 * (1 - .5 * q), "#FFFBEB", foam * (1 - q))
        spray(c, t, tt, foam, win(t, po, po + 1.1))
    # cage
    kc = pr(t, wt("cage", "held") - .1, .45) * (1 - pr(t, po - .22, .2))
    if t < po: cage(c, y, kc, 8 * (1 - pr(t, wt("cage", "wire"), .9)))
    # plunger rests on the cork
    pl = lerp(y - 330, y, eio(pr(t, wt("squeeze", "machine"), .5))) - 330 * ease(pr(t, ca - .2, .35))
    machine(c, REST - 44, p[N // 2], jaw, pl, mw)
    # the machine you don't have
    gm = win(t, wt("loop", "you") - .1, back_t + .05)
    if gm > 0: c.push_group(); machine(c, REST - 60, 160, 1, REST - 70, 1); c.pop_group_to_source(); c.paint_with_alpha(.8 * gm)
    hand(c, X + 10, y + sqz * CH, hk)
    # width brackets
    dim(c, X, REST - 80, 132, AMBER, win(t, wt("start", "cylinder"), sq), "CORK ~31 mm", 34, -52)
    dim(c, X, MOUTH + 46, HB, RED, win(t, wt("start", "wider"), sq), "NECK ~18 mm", 34, 62)
    a = win(t, wt("pop", "wider") - .1, lo)
    if a > 0:
        yy = REST + CH - 26
        for q in (-1, 1):
            c.set_dash([14, 10]); line(c, [(X + q * HB, MOUTH + 70), (X + q * HB, yy - 60)], 7, RED, a); c.set_dash([])
            arrow(c, X + q * (p[N] + 14), yy - 20, X + q * (p[N] + 100), yy - 20, AMBER, a, 1, 22)
    c.restore()

    # ---- hook accents: too wide
    if hk > 0:
        b = .5 + .5 * math.sin(tt * 9)
        for q in (-1, 1): arrow(c, *scr(cm, X + q * 150, MOUTH - 45), *scr(cm, X + q * (270 + 22 * b), MOUTH - 45), RED, hk, 1, 32)
        pill(c, "TOO WIDE", 225, 660, 54, "#7F1D1D", WHITE, a=hk * A, outline=RED, pad=24)
    # ---- magnified cells
    ac = win(t, wt("squeeze", "mostly") - .1, wt("squeeze", "punches"))
    sx = eio(pr(t, wt("squeeze", "squeezes") - .1, .7))
    if ac > 0: line(c, [(450, 800), (290, 1010)], 6, CORK_L, ac)
    cells(c, 215, 1090, 145, sx, ac)
    tag(c, t, "AIR POCKETS", 215, 1262, CYAN, wt("squeeze", "mostly"), wt("squeeze", "punches"), A, 34)
    tag(c, t, "SQUEEZED THIN", 820, 1110, AMBER, wt("squeeze", "squeezes"), wt("squeeze", "punches"), A, 40)
    tag(c, t, "HALFWAY IN", 830, 1110, GREEN, wt("squeeze", "halfway"), ca, A, 46)
    tag(c, t, "BEFORE BOTTLING", 540, 1262, CYAN, wt("start", "just"), wt("start", "wider"), A, 40)
    # ---- cage beat
    tag(c, t, "MUSHROOM TOP", 222, 520, AMBER, wt("cage", "mushroom"), pu, A, 34)
    tag(c, t, "STILL SQUEEZED", 830, 1150, RED, wt("cage", "half"), wt("cage", "wire"), A, 38)
    tag(c, t, "WIRE CAGE", 865, 560, CYAN, wt("cage", "wire"), pu, A, 40)
    # ---- pressure bars
    ap = win(t, wt("push", "two") - .1, po) * A
    if ap > 0:
        base = 1180
        for bx, h, col, t0 in ((180, 150, CYAN, wt("push", "two")), (900, 375, RED, wt("push", "times"))):
            hh = h * eout(pr(t, t0 - .1, .5)); rr(c, bx - 62, base - 375, 124, 375, 16); fill(c, DARK, .7 * ap); c.fill()
            if hh > 4: rr(c, bx - 62, base - hh, 124, hh, 16); fill(c, col, ap); c.fill()
        text(c, "2-3x", 900, base - 180, 54, WHITE, "black", a=ap * pr(t, wt("push", "times"), .25), stroke=10)
        text(c, "1x", 180, base - 55, 54, WHITE, "black", a=ap, stroke=10)
        tire(c, 180, base - 250, 70, ap, t * 2)
        text(c, "CAR TIRE", 180, 1240, 38, CYAN, "black", a=ap); text(c, "CHAMPAGNE", 900, 1240, 34, RED, "black", a=ap)
    tag(c, t, "GAS PUSHING UP", 540, 1262, RED, wt("push", "gas"), wt("push", "two"), A, 42)
    # ---- pop
    fl = win(t, po + .02, po + .3, .12)
    if fl > 0:
        u, v = scr(cm, X, MOUTH); glow(c, u, v, 620, "#FFFBEB", .8 * fl)
        text(c, "POP!", 200, 660, 120, YEL, "black", a=A * fl, stroke=24)
    tag(c, t, "SPRINGS OPEN", 232, 700, AMBER, wt("pop", "springs"), lo, A, 38)
    tag(c, t, "WIDER THAN THE HOLE", 540, 1262, RED, wt("pop", "wider"), lo, A, 44)
    if gm > 0:
        cross(c, 540, 850, 420 * sc_in(t, wt("loop", "don't")), RED, win(t, wt("loop", "don't"), back_t + .05), 46)
        tag(c, t, "THE CORKING MACHINE", 540, 1262, MUTED, wt("loop", "you"), back_t, A, 42)
    c.restore()
    rr(c, 40, 388, 1000, 922, 46); c.set_line_width(5); fill(c, "#475569", A); c.stroke()

    # ---- titles
    L1, L2 = "IT WON'T GO BACK IN", "SO HOW DID IT GET IN?"
    hook_title(c, t, L1, L2, st)
    b = ease(pr(t, back_t + .15, 0.35))
    if b > 0:
        text(c, L1, 540, 250, 74, WHITE, "black", a=A * b); text(c, L2, 540, 345, 66, YEL, "black", a=A * b)
    for lid, lab, col in (("start", "HOW IT STARTED", CYAN), ("squeeze", "THE TRICK", AMBER), ("cage", "THE OTHER HALF", GREEN), ("push", "WHY IT NEEDS A CAGE", RED), ("pop", "WHAT HAPPENS NEXT", AMBER)):
        scene_label(c, t, lid, lab, col)
    lb = win(t, lo + .15, back_t)
    if lb > 0: pill(c, "WHAT YOU'RE MISSING", 540, 200, 38, DARK, RED, a=A * lb, outline=RED, pad=30)


def SFX():
    return [(0.15, "warn"), (wt("hook", "won't"), "low"), (wt("hook", "how"), "pop"),
            (wt("start", "just") - .1, "rise"), (wt("start", "cylinder"), "pop"), (wt("start", "wider"), "blip"),
            (wt("squeeze", "mostly") - .1, "wake"), (wt("squeeze", "machine"), "rumble"), (wt("squeeze", "squeezes"), "low"), (wt("squeeze", "punches") + .05, "ok"),
            (wt("cage", "becomes"), "rise"), (wt("cage", "mushroom"), "pop"), (wt("cage", "wire"), "tick"), (wt("cage", "cage"), "ok"),
            (wt("push", "gas"), "rumble"), (wt("push", "two"), "blip"), (wt("push", "times"), "warn"),
            (S("pop"), "success"), (S("pop"), "pop"), (wt("pop", "springs"), "wake"), (wt("pop", "wider"), "low"),
            (wt("loop", "don't"), "warn"), (wt("loop", "won't"), "low")]
