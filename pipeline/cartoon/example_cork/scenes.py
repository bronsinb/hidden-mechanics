"""EXAMPLE (approved by Bronsin Jan 1, 2027): the cork short in the cartoon style. Copy the structure and the quality, not the topic.
Order of drawing: room (far, slow) -> set dressing (middle) -> object with its mechanism (near) -> labels -> titles. Captions are added by the engine."""
import math, random
import cairo
from hm.core import *
import hm.core as core
from hm.cartoon import *
X, MOUTH, HB, CH, N = 540, 880, 77, 408, 48
_r = random.Random(5); RN = [(_r.random(), _r.random(), _r.random()) for _ in range(160)]


# ---------- the room, in layers (drawn once, moved at different speeds)
def _wall(c):
    g = cairo.LinearGradient(0, 0, 0, 2400); g.add_color_stop_rgb(0, *hexc("#2B1B5A")[:3]); g.add_color_stop_rgb(.55, *hexc("#4A2475")[:3]); g.add_color_stop_rgb(1, *hexc("#6B2C7E")[:3]); c.set_source(g); c.paint()
    for i in range(-1, 9): c.rectangle(i * 190, 0, 95, 2400); fill(c, "#FFFFFF", .022); c.fill()
    # window with the night city
    x, y, w, h = 690, 250, 560, 940
    rr(c, x - 34, y - 34, w + 68, h + 68, 34); fill(c, "#7C4A9E"); c.fill_preserve(); c.set_line_width(9); fill(c, INK); c.stroke()
    c.save(); rr(c, x, y, w, h, 16); c.clip()
    g = cairo.LinearGradient(0, y, 0, y + h); g.add_color_stop_rgb(0, *hexc("#10194A")[:3]); g.add_color_stop_rgb(1, *hexc("#3A3C9A")[:3]); c.set_source(g); c.paint()
    for a, b, k in RN[:46]: ci(c, x + a * w, y + b * h * .7, 1.5 + 2.6 * k, "#FFFFFF", .7)
    ci(c, x + 430, y + 150, 62, "#FDF3C8"); ci(c, x + 405, y + 138, 54, "#1B2560")
    q = x - 20
    for k in range(9):
        bw = 50 + 46 * RN[k][0]; bh = 150 + 260 * RN[k][1]; c.rectangle(q, y + h - bh, bw, bh); fill(c, "#1A1C52"); c.fill()
        for i in range(int(bw // 24)):
            for j in range(int(bh // 36)):
                if RN[(k * 31 + i * 7 + j * 13) % 160][2] > .52: c.rectangle(q + 9 + i * 23, y + h - bh + 14 + j * 35, 11, 17); fill(c, "#FFD76A", .85); c.fill()
        q += bw + 4
    c.restore()
    for a in (x + w / 2,): ln(c, [(a, y), (a, y + h)], 20, "#7C4A9E")
    ln(c, [(x, y + h * .45), (x + w, y + h * .45)], 20, "#7C4A9E")
    rr(c, x - 60, y + h + 24, w + 120, 44, 12); fill(c, "#95609F"); c.fill_preserve(); c.set_line_width(8); fill(c, INK); c.stroke()
    # framed picture and a shelf on the left
    rr(c, 90, 560, 250, 300, 14); fill(c, "#E39B4B"); c.fill_preserve(); c.set_line_width(8); fill(c, INK); c.stroke(); rr(c, 118, 588, 194, 244, 8); fill(c, "#3F7F8C"); c.fill()
    poly(c, [(118, 832), (190, 690), (236, 760), (270, 715), (312, 832)], "#2C5F70"); ci(c, 262, 640, 24, "#FFE08A")
WALL = layer(1400, 2400, _wall)
def garland(c, tt):
    for base, dip, off, n in ((120, 150, 0, 9), (330, 110, 90, 8)):
        pts = [(-60 + i * 30, base + dip * math.sin(math.pi * ((i * 30 + off) % 480) / 480)) for i in range(50)]; ln(c, pts, 6, INK)
        for k in range(0, 50, 4):
            x, y = pts[k]; col = ("#FFD34E", "#FF7A9C", "#5FD3F3", "#8CE99A")[(k // 4) % 4]; on = .55 + .45 * math.sin(tt * 2.5 + k * 1.7)
            glow(c, x, y + 26, 75, col, .28 * on); rr(c, x - 8, y - 2, 16, 14, 4); fill(c, INK); c.fill(); el(c, x, y + 28, 15, 20, col, 1, 5); el(c, x - 5, y + 21, 4, 6, "#FFFFFF", .8)
# ---------- cork
def smooth(keys):
    out = []
    for i in range(N + 1):
        v = i / N
        for (a, wa), (b, wb) in zip(keys, keys[1:]):
            if v <= b: out.append(lerp(wa, wb, ease((v - a) / (b - a)))); break
    return out
CYL = [132 - (10 if i in (0, N) else 0) for i in range(N + 1)]
THIN = [HB - 3 - (6 if i in (0, N) else 0) for i in range(N + 1)]
HALF = smooth([(0, 122), (.03, 132), (.44, 132), (.5, HB), (1, HB)])
SEAT = smooth([(0, 96), (.07, 138), (.2, 154), (.36, 148), (.5, HB), (1, HB)])
FREE = smooth([(0, 96), (.07, 138), (.2, 154), (.34, 148), (.52, 92), (.72, 98), (.93, 122), (1, 116)])
def mix(p, q, x): return [lerp(a, b, x) for a, b in zip(p, q)]
def shape(t):
    p = mix(FREE, CYL, eio(pr(t, wt("start", "straight") - .2, .6)))
    p = mix(p, THIN, back(pr(t, wt("squeeze", "squeezes") - .05, .7)))
    p = mix(p, HALF, ease(pr(t, S("cage") - .15, .4)))
    p = mix(p, SEAT, back(pr(t, wt("cage", "becomes"), .7)))
    x = pr(t, wt("pop", "squeezed"), .7)
    return mix(p, FREE, back(x) if x > 0 else 0)
REST = MOUTH - CH - 8
def cork_y(t, tt):
    y = REST + (8 + 6 * math.sin(tt * 8)) * (1 - ease(pr(t, S("start"), .3))) - 46 * ease(pr(t, S("start"), .5))
    y -= 34 * win(t, wt("squeeze", "punches") - .12, wt("squeeze", "punches") + .2, .18)             # wind-up, then the punch
    y = lerp(y, MOUTH - CH / 2, back(pr(t, wt("squeeze", "punches") + .1, .3)))
    y += 4 * math.sin(t * 42) * win(t, wt("push", "gas"), S("pop"))
    y = lerp(y, REST - 90, eout(pr(t, S("pop"), .28))); y = lerp(y, REST - 50, ease(pr(t, S("pop") + .35, .5)))
    y += 12 * math.sin((t - S("pop")) * 3) * win(t, S("pop") + .5, S("loop"))
    return lerp(y, REST + 8 + 6 * math.sin(tt * 8), eio(pr(t, back_time() + .05, .45)))
def back_time(): return wt("loop", "the") - .25
# mood: open eyes, pupil (x, y), brow tilt, mouth, sweat
def mood(t):
    ev = [(0, "strain"), (S("start") - .05, "calm"), (wt("squeeze", "machine"), "worry"), (wt("squeeze", "squeezes"), "shock"), (S("cage"), "calm"), (wt("cage", "held"), "jail"),
          (wt("push", "gas") - .1, "push"), (S("pop"), "joy"), (S("loop"), "no"), (back_time() + .2, "strain")]
    return [(a, m) for a, m in ev if t >= a][-1]
def cork(c, y, p, t, rot=0.0, sq=0.0):
    c.save(); c.translate(X, y + CH); c.rotate(rot); c.scale(1 + sq * .55, 1 - sq); c.translate(0, -CH)
    def sil(k0=-1.0, k1=1.0):
        c.new_path(); [c.line_to(p[i] * k0, CH * i / N) for i in range(N + 1)]; [c.line_to(p[i] * k1, CH * i / N) for i in range(N, -1, -1)]; c.close_path()
    sil(); fill(c, "#E8B36A"); c.fill()
    c.save(); sil(); c.clip()
    c.rectangle(-200, CH * .84, 400, CH); fill(c, "#F3CD92"); c.fill()
    for a, b, k in RN[:54]:                                   # chunky cork flecks
        v = a * .81; w = p[int(v * N)]; u = b * 2 - 1
        if abs(u) < .62 and .09 < v < .40: continue            # leave the face clean
        el(c, u * w, v * CH, (7 + 9 * k) * max(.45, w / 140), 5 + 6 * k, "#B9773A" if k > .4 else "#FBD9A0", .9)
    sil(.52, 1.1); fill(c, "#9A4F3A", .34); c.fill(); sil(-.84, -.70); fill(c, "#FFF1CF", .6); c.fill()
    for v in (.84, .92): ln(c, [(-200, CH * v), (200, CH * v)], 6, "#8A4B2A")
    c.restore(); sil(); c.set_line_width(11); c.set_line_join(1); fill(c, INK); c.stroke()
    m0, m = mood(t); face(c, p[int(.25 * N)], CH * .235, m, t); c.restore()


# ---------- bottle
G = [(MOUTH, 128), (912, 136), (930, 133), (946, 116), (1190, 126), (1560, 336), (2400, 340)]
def outer(y):
    for (a, wa), (b, wb) in zip(G, G[1:]):
        if y <= b: return lerp(wa, wb, ease((y - a) / (b - a)))
    return G[-1][1]
inner = lambda y: HB if y < 1190 else outer(y) - 49
YS = list(range(MOUTH, 2000, 10))
def sil(c, f, k0=-1.0, k1=1.0, y0=MOUTH):
    ys = [y for y in YS if y >= y0]; c.new_path(); [c.line_to(X + k0 * f(y), y) for y in ys]; [c.line_to(X + k1 * f(y), y) for y in ys[::-1]]; c.close_path()
def _ext(c):
    sil(c, outer); fill(c, "#2FA866"); c.fill(); c.save(); sil(c, outer); c.clip()
    c.rectangle(0, 992, 1080, 1200); fill(c, "#FFC63F"); c.fill()
    sil(c, outer, .42, 1.05, 992); fill(c, "#E08A1E"); c.fill(); sil(c, outer, -.78, -.56, 1012); fill(c, "#FFF0B0"); c.fill(); sil(c, outer, -.48, -.42, 1012); fill(c, "#FFF0B0", .8); c.fill()
    c.save(); c.rectangle(0, 0, 1080, 990); c.clip(); sil(c, outer, .45, 1.05); fill(c, "#187345"); c.fill(); c.restore()
    poly(c, [(X - 400, 992)] + [(X - 400 + 32 * k, 992 + (20 if k % 2 else 0)) for k in range(26)] + [(X + 400, 980), (X - 400, 980)], "#2FA866")
    ln(c, [(X - 400 + 32 * k, 992 + (20 if k % 2 else 0)) for k in range(26)], 8)
    c.new_path(); c.arc(X, 1690, 150, 0, TAU); fill(c, "#C2273D"); c.fill_preserve(); c.set_line_width(9); fill(c, INK); c.stroke()
    c.new_path(); [c.line_to(X + (86 if k % 2 == 0 else 38) * math.sin(k * math.pi / 5), 1690 - (86 if k % 2 == 0 else 38) * math.cos(k * math.pi / 5)) for k in range(10)]; c.close_path(); fill(c, "#FFE08A"); c.fill()
    c.restore(); c.rectangle(X - HB, MOUTH - 4, 2 * HB, 88); fill(c, "#0C2A22"); c.fill_preserve(); c.set_line_width(7); fill(c, INK); c.stroke()
    sil(c, outer); c.set_line_width(12); c.set_line_join(1); fill(c, INK); c.stroke(); c.rectangle(X - HB + 4, MOUTH - 8, 2 * HB - 8, 14); fill(c, "#0C2A22"); c.fill()
LV = 1150
def _cut(c):
    sil(c, outer); fill(c, "#46C47E"); c.fill(); c.save(); sil(c, outer); c.clip(); sil(c, outer, .86, 1.05); fill(c, "#238A55"); c.fill(); sil(c, outer, -.97, -.91); fill(c, "#C6F7D6"); c.fill(); c.restore()
    sil(c, inner); fill(c, "#12382F"); c.fill(); c.save(); sil(c, inner); c.clip(); c.rectangle(0, LV, 1080, 1400); fill(c, "#FFC94A"); c.fill()
    sil(c, inner, .45, 1.05, LV); fill(c, "#F2A42C"); c.fill(); sil(c, inner, -.80, -.62, LV + 30); fill(c, "#FFE9A3"); c.fill(); c.rectangle(0, LV, 1080, 16); fill(c, "#FFF6D0"); c.fill(); c.restore()
    for f in (inner, outer):
        for s in (-1, 1): ln(c, [(X + s * f(y), y) for y in YS], 10)
    for s in (-1, 1): ln(c, [(X + s * HB, MOUTH), (X + s * 128, MOUTH)], 10)
BK = 1.5
def blayer(fn):
    def go(c): c.scale(BK, BK); c.translate(-160, -(MOUTH - 30)); fn(c)
    return layer(int(760 * BK), int(1120 * BK), go)
EXT, CUT = blayer(_ext), blayer(_cut)
def put(c, s, a):
    if a > 0: c.save(); c.translate(160, MOUTH - 30); c.scale(1 / BK, 1 / BK); c.set_source_surface(s, 0, 0); c.paint_with_alpha(a); c.restore()
def xray(t): return ease(pr(t, S("start"), .45)) * (1 - ease(pr(t, back_time() + .05, .45)))


# ---------- hand, machine, cage, tire
def machine(c, y, w, jaw, pl, a, t=0):
    if a <= 0: return
    c.push_group()
    for s in (-1, 1):
        x0 = X + s * (w + 6 + 380 * (1 - jaw)); l = x0 if s > 0 else x0 - 150; cy = y + CH / 2
        rr(c, l + (140 if s > 0 else -430), cy - 44, 440, 88, 10); fill(c, "#C9D3E6"); c.fill_preserve(); c.set_line_width(11); fill(c, INK); c.stroke(); c.rectangle(l + (150 if s > 0 else -420), cy + 8, 420, 28); fill(c, "#8FA0C2"); c.fill()
        rr(c, l, y - 12, 150, CH + 16, 20); fill(c, "#FF5D5D"); c.fill_preserve(); c.save(); c.clip_preserve(); c.new_path(); c.rectangle(l + (96 if s > 0 else 96), y - 20, 80, CH + 40); fill(c, "#C9303F"); c.fill(); c.rectangle(l + 16, y - 20, 14, CH + 40); fill(c, "#FFA9A0"); c.fill()
        c.restore(); rr(c, l, y - 12, 150, CH + 16, 20); c.set_line_width(12); fill(c, INK); c.stroke()
        for q in (60, CH - 60): ci(c, l + 75, y + q, 21, "#FFD34E", 1, 8); ln(c, [(l + 65, y + q - 7), (l + 85, y + q + 7)], 6)
    c.rectangle(X - 42, pl - 900, 84, 856); fill(c, "#C9D3E6"); c.fill_preserve(); c.set_line_width(11); fill(c, INK); c.stroke(); c.rectangle(X + 6, pl - 900, 28, 850); fill(c, "#8FA0C2"); c.fill()
    rr(c, X - 80, pl - 56, 160, 54, 12); fill(c, "#FFD34E"); c.fill_preserve(); c.save(); c.clip_preserve(); c.new_path()
    for k in range(-3, 5): poly(c, [(X + k * 48, pl), (X + k * 48 + 24, pl), (X + k * 48 + 54, pl - 60), (X + k * 48 + 30, pl - 60)], INK)
    c.restore(); rr(c, X - 80, pl - 56, 160, 54, 12); c.set_line_width(11); fill(c, INK); c.stroke()
    c.pop_group_to_source(); c.paint_with_alpha(a)
def cage(c, y, k, rot):
    if k <= 0: return
    lo = 262; c.save(); c.translate(X, y - 460 * (1 - back(k))); c.push_group()
    for w, col in ((19, INK), (8, "#E7ECF7")):
        for s in (-1, 1):
            c.new_path(); c.move_to(s * 88, -4); c.curve_to(s * 200, 30, s * 166, 150, s * 146, lo); c.set_line_width(w); c.set_line_cap(1); fill(c, col); c.stroke()
            c.move_to(0, -4); c.line_to(0, lo + 24); 
            if s > 0: c.set_line_width(w); c.stroke()
            else: c.new_path()
        c.save(); c.translate(0, lo); c.scale(1, .17); c.new_path(); c.arc(0, 0, 148, 0, TAU); c.restore(); c.set_line_width(w); fill(c, col); c.stroke()
        c.save(); c.translate(166, lo + 6); c.scale(math.cos(rot) or .01, 1); c.new_path(); c.arc(26, 0, 25, 0, TAU); c.restore(); c.set_line_width(w); fill(c, col); c.stroke()
    rr(c, -104, -32, 208, 42, 18); fill(c, "#FF5D5D"); c.fill_preserve(); c.set_line_width(11); fill(c, INK); c.stroke(); rr(c, -84, -24, 90, 10, 5); fill(c, "#FFC2BA"); c.fill()
    c.pop_group_to_source(); c.paint_with_alpha(cl(k * 4)); c.restore()
def foam(c, tt, a, mid):
    if a <= 0: return
    P = [(X - 128 + 21.5 * k, MOUTH + 2 + 5 * math.sin(tt * 5 + k * 1.3), 23 + 9 * RN[k][0]) for k in range(13) if mid or not 2 < k < 10]
    for x, y, r in P: ci(c, x, y, r + 6, INK, a)
    for x, y, r in P: ci(c, x, y, r, "#FFFBEB", a)
    for x, y, r in P: ci(c, x + 5, y + 8, r * .55, "#F2DDB0", a * .7)
    for x, y, r in P: ci(c, x, y - 3, r * .72, "#FFFBEB", a)


def cam(t):
    K = [(0, (540, 640, 1.06)), (S("start") - .15, (540, 790, 1.22)), (wt("start", "way") - .1, (540, 810, 1.36)), (S("squeeze") - .1, (540, 780, 1.34)), (wt("squeeze", "squeezes") - .2, (540, 760, 1.42)),
         (wt("squeeze", "punches") - .1, (540, 820, 1.18)), (S("cage") - .1, (540, 850, 1.70)), (wt("cage", "held") - .2, (540, 850, 1.55)), (S("push") - .1, (540, 940, 1.42)), (wt("push", "up") - .2, (600, 930, 1.22)),
         (S("pop") - .1, (540, 740, 1.04)), (wt("pop", "wider") - .3, (540, 750, 1.34)), (S("loop") - .1, (540, 760, 1.16)), (back_time(), (540, 640, 1.06))]
    return camera(t, K)


def draw(c, t):
    T = core.TOTAL; st, sq, ca, pu, po, lo = [S(k) for k in ("start", "squeeze", "cage", "push", "pop", "loop")]; bt = back_time(); tt = t if t < bt else t - T
    hk = max(1 - ease(pr(t, st - .05, .4)), ease(pr(t, bt + .1, .45))); cm = cam(t); x = xray(t); p = shape(t); y = cork_y(t, tt)
    pt = wt("squeeze", "punches") + .25; sh = 18 * max(win(t, po, po + .35, .1), .6 * win(t, pt, pt + .2, .08)); sx, sy = sh * math.sin(t * 90), sh * math.cos(t * 77)
    # room
    z = .92 + (cm[2] - 1) * .25; c.save(); c.translate(540 + sx * .4 - (cm[0] - 540) * .3, 960 + sy * .4 - (cm[1] - 800) * .3); c.scale(z, z); c.translate(-700, -1130); c.set_source_surface(WALL, 0, 0); c.paint()
    c.save(); rr(c, 690, 250, 560, 940, 16); c.clip()
    for k, (fx, fy, col, r) in enumerate(((820, 420, "#FF7A9C", 130), (1120, 560, "#5FD3F3", 110), (900, 700, "#FFD34E", 120), (1130, 380, "#8CE99A", 95))): firework(c, fx, fy, ((tt + 40) * .42 + k * .27) % 1, col, r)
    c.restore(); ln(c, [(970, 250), (970, 1190)], 20, "#7C4A9E"); ln(c, [(690, 673), (1250, 673)], 20, "#7C4A9E"); c.translate(140, 190); garland(c, tt); c.restore()
    c.save(); c.translate(540 + sx * .7 - (cm[0] - 540) * .7, 960 + sy * .7 - (cm[1] - 800) * .6); q = 1 + (cm[2] - 1) * .6; c.scale(q, q); c.translate(-540, -960)
    for bx, by, r, col in ((70, 1290, 92, "#FF7A9C"), (-10, 1450, 84, "#5FD3F3"), (1010, 1360, 96, "#FFB13D"), (1090, 1510, 82, "#8CE99A")): balloon(c, bx, by, r, col, INK, tt)
    c.restore()
    # darker behind the object so it stands out
    g = cairo.RadialGradient(540, 860, 200, 540, 900, 1050); g.add_color_stop_rgba(0, .07, .04, .2, .06); g.add_color_stop_rgba(1, .07, .04, .2, .42); c.set_source(g); c.paint()

    c.save(); c.translate(540 + sx, 880 + sy); c.scale(cm[2], cm[2]); c.translate(-cm[0], -cm[1])
    mw = win(t, wt("squeeze", "so") + .05, ca - .05, .4); jaw = back(pr(t, wt("squeeze", "machine") - .2, .5)) * (1 - ease(pr(t, ca - .3, .3)))
    if po < t < po + .7:                                            # burst rays
        k = pr(t, po, .7)
        for j in range(16): a = j * TAU / 16 + .1; ln(c, [(X + (130 + 420 * eout(k)) * math.cos(a), MOUTH - 60 + (130 + 420 * eout(k)) * math.sin(a)), (X + (230 + 560 * eout(k)) * math.cos(a), MOUTH - 60 + (230 + 560 * eout(k)) * math.sin(a))], 22 * (1 - k), "#FFF0A8", 1 - k)
    put(c, EXT, 1); put(c, CUT, x)
    if x > 0:
        for a, b, k in RN[:34]: q = (tt * (.18 + .2 * k) + b) % 1; yy = 1760 - q * (1760 - LV - 22); bubble(c, X + (a * 2 - 1) * inner(yy) * .82, yy, 6 + 9 * k, x)
    rot = .05 * math.sin(tt * 8) * hk + .1 * math.sin((t - po) * 2.4) * win(t, po + .3, lo) + .07 * math.sin((t - lo) * 9) * win(t, lo + .1, bt); sqz = (.06 + .05 * math.sin(tt * 8)) * hk + .16 * win(t, pt, pt + .15, .12) - .14 * win(t, po, po + .15, .12)
    cork(c, y, p, t, rot, sqz)
    ga = win(t, wt("push", "gas") - .1, po)
    for k in range(3): u = (t * 1.5 + k / 3) % 1; arrow(c, X - 48 + 48 * k, 1148 - 5 * u, X - 48 + 48 * k, 1096 - 9 * u, "#FF6B5E", ga, 17, 5)
    fm = win(t, po, bt + 1) if hk < .5 else hk; foam(c, tt, fm, hk < .5)
    big = win(t, po, po + 1.4)
    for a0, b, k in RN[:34]:                                        # spray
        if big <= 0: break
        u = (t - po) * (.75 + .5 * k); 
        if 0 < u < 1: ci(c, X + (a0 * 2 - 1) * 520 * u, MOUTH - 20 - (900 * b + 300) * u * (1 - u) + 260 * u * u, 9 + 12 * k, "#FFF3C0", 1 - u * u, 5)
    for k in range(6 if hk > 0 else 0): u = (tt * .8 + k / 6) % 1; s = -1 if k % 2 else 1; ci(c, X + s * (118 + 150 * u), MOUTH - 10 - 150 * u * (1 - u) * 2 + 150 * u * u, 10 + 7 * RN[k][2], "#FFF8DD", hk * (1 - u), 5)
    kc = pr(t, wt("cage", "held") - .1, .5) * (1 - pr(t, po - .22, .2))
    if t < po: cage(c, y, kc, 7 * (1 - pr(t, wt("cage", "wire"), .9)))
    pl = lerp(y - 420, y, eio(pr(t, wt("squeeze", "machine"), .5))) - 460 * ease(pr(t, ca - .25, .35)); machine(c, REST - 46, p[N // 2], jaw, pl, mw)
    gm = win(t, wt("loop", "without") - .05, bt + .05)
    if gm > 0: c.push_group(); machine(c, REST - 60, 165, 1, REST - 62, 1); c.pop_group_to_source(); c.paint_with_alpha(.5 * gm)
    if hk > .01: hand(c, X, y + sqz * CH + 4 - 700 * (1 - hk))
    for y0, hw, col, a in ((REST - 92, 132, "#FFD34E", win(t, wt("start", "cylinder"), sq)), (MOUTH + 62, HB, "#FF6B5E", win(t, wt("start", "wider"), sq))):
        for s in (-1, 1): ln(c, [(X + s * hw, y0 - 26), (X + s * hw, y0 + 26)], 15, INK, a); ln(c, [(X + s * hw, y0 - 26), (X + s * hw, y0 + 26)], 7, col, a); arrow(c, X + s * 10, y0, X + s * (hw - 8), y0, col, a, 16, 5)
    a = win(t, wt("pop", "wider") - .1, lo)
    for s in (-1, 1): arrow(c, X + s * (p[N] + 22), y + CH - 40, X + s * (p[N] + 122), y + CH - 40, "#FFD34E", a, 30, 7)
    c.restore()

    if hk > 0:
        b = .5 + .5 * math.sin(tt * 8)
        for s in (-1, 1): u = 540 + s * (190 + 14 * b); arrow(c, u, 1086, u + s * 130, 1086, "#FF5D5D", hk, 40, 9)
        chip(c, 1, "TOO WIDE!", 208, 965, "#FF5D5D", 0, 9, 56, WHITE) if hk > .6 else None
    chip(c, t, "CORK 31 mm", 540, 185, "#FFD34E", wt("start", "cylinder"), sq); chip(c, t, "NECK 18 mm", 830, 1180, "#FF6B5E", wt("start", "wider"), sq, 48, WHITE)
    ac = win(t, wt("squeeze", "mostly") - .1, wt("squeeze", "punches")); k = eio(pr(t, wt("squeeze", "squeezes") - .05, .7))
    if ac > 0:
        c.save(); c.translate(205, 1110); q = back(ac); safe_scale(c, q, q); ln(c, [(60, -90), (250, -250)], 18); ln(c, [(60, -90), (250, -250)], 8, "#FFF1CF"); ci(c, 0, 0, 170, "#9A5B2C", 1, 14); c.save(); c.new_path(); c.arc(0, 0, 162, 0, TAU); c.clip(); c.scale(1 - .5 * k, 1)
        for j in range(-4, 5):
            for i in range(-8, 9): cx, cy = (i + .5 * (j % 2)) * 84, j * 73; poly(c, [(cx + 38 * math.cos(math.radians(60 * m + 30)), cy + 38 * math.sin(math.radians(60 * m + 30))) for m in range(6)], "#A9E6FF"); el(c, cx - 10, cy - 12, 11, 8, "#FFFFFF", .9)
        c.restore(); c.new_path(); c.arc(0, 0, 166, 0, TAU); c.set_line_width(9); fill(c, "#FFF1CF"); c.stroke(); c.restore()
        chip(c, t, "MOSTLY AIR", 215, 1310, "#7FDBFF", wt("squeeze", "mostly"), wt("squeeze", "punches"), 44)
    chip(c, t, "HALFWAY IN", 840, 1190, "#8CE99A", wt("squeeze", "halfway"), ca); chip(c, t, "STILL SQUEEZED", 800, 1290, "#FF6B5E", wt("cage", "half"), wt("cage", "mushroom") - .1, 44, WHITE)
    chip(c, t, "MUSHROOM TOP", 540, 330, "#FFD34E", wt("cage", "mushroom"), pu, 52)
    ap = win(t, wt("push", "up") - .1, po)
    if ap > 0:
        c.push_group()
        for j, w0 in enumerate(("three", "times", "pressure")): tire(c, 905, 1190 - j * 205, 98, pr(t, wt("push", w0) - .1, .35), t * .8)
        c.pop_group_to_source(); c.paint_with_alpha(ap); chip(c, t, "UP TO 3x", 905, 590, "#FF6B5E", wt("push", "three"), po, 54, WHITE); chip(c, t, "CAR TIRE PRESSURE", 790, 1345, "#FFD34E", wt("push", "car"), po, 40)
    pp = win(t, po + .05, wt("pop", "squeezed") + .15, .14)
    if pp > 0: c.save(); c.translate(205, 700); c.rotate(-.16); q = .6 + .4 * back(pr(t, po - .08, .3)); c.scale(q, q); c.translate(-540, 0); title(c, "POP!", 0, 140, YEL, pp); c.restore()
    chip(c, t, "WIDER THAN THE HOLE", 540, 1330, "#FFD34E", wt("pop", "wider"), lo, 50)
    if gm > 0:
        k = back(pr(t, wt("loop", "machine") - .2, .3)); r = 210 * k
        for w, col in ((74, INK), (48, "#FF5D5D")): ln(c, [(540 - r, 760 - r), (540 + r, 760 + r)], w, col, gm); ln(c, [(540 + r, 760 - r), (540 - r, 760 + r)], w, col, gm)
    a = max(1 - ease(pr(t, st - .1, .35)), ease(pr(t, bt + .2, .35)))
    title(c, "IT WON'T GO BACK IN.", 235, 84, WHITE, a); title(c, "SO HOW DID IT GET IN?", 335, 76, YEL, a)


def SFX():
    """Only what the viewer sees happening."""
    return [(.05, "creak", .6), (wt("squeeze", "machine") - .15, "slide"), (wt("squeeze", "squeezes") - .02, "creak", 1.1), (wt("squeeze", "punches") + .22, "thud"), (wt("cage", "held") + .02, "rustle"),
            (wt("push", "gas"), "creak", .5), (S("pop") - .01, "pop"), (S("pop") + .05, "fizz")]
