"""59: escalator brushes. We look up an escalator from low on its steps, the right-hand side wall ("skirt") close to us.
Everything on the slope is drawn in one-point perspective: a point P on the plane z = 0 goes to VP + (P - VP) * s(z)."""
import math, random
import cairo
from hm.core import *
import hm.core as core
from hm.cartoon import *
VX, VY, K = 430, 400, .28                       # where the slope runs to
Y0, RISE, LX, RX, WALL, WL = 1180, 130, 82, 778, 812, 48   # front edge of our step, riser height, step sides, side walls
DECK, GT, HR = 1046, 640, 590                   # top of the skirt wall, glass top, handrail
_r = random.Random(9); RN = [(_r.random(), _r.random(), _r.random()) for _ in range(200)]
sc = lambda z: 1 / max(.2, 1 + K * z)
def P(x, y, z): q = sc(z); return VX + (x - VX) * q, VY + (y - VY) * q


# ---------- the mall (far layer, drawn once)
def _mall(c):
    g = cairo.LinearGradient(0, 0, 0, 2400); g.add_color_stop_rgb(0, *hexc("#0F2C4C")[:3]); g.add_color_stop_rgb(.45, *hexc("#1B5570")[:3]); g.add_color_stop_rgb(1, *hexc("#173A5E")[:3]); c.set_source(g); c.paint()
    for i in range(9): poly(c, [(590 + (i - 4) * 60, 560), (590 + (i - 4) * 60 + 26, 560), (590 + (i - 4) * 330 + 130, -40), (590 + (i - 4) * 330, -40)], "#FFFFFF", .035)
    for x, w, col, aw, sh in ((-40, 300, "#E8A94B", "#FF7A6B", 0), (300, 250, "#54B7B0", "#FFD34E", 1), (590, 250, "#D9789C", "#7FDBFF", 2), (880, 250, "#E8A94B", "#8CE99A", 3), (1170, 300, "#54B7B0", "#FF7A6B", 4)):
        rr(c, x, 560, w - 30, 400, 12); fill(c, "#0E2540"); c.fill_preserve(); c.set_line_width(9); fill(c, INK); c.stroke()
        rr(c, x + 18, 640, w - 66, 300, 8); fill(c, "#FFE3A0", .85); c.fill(); poly(c, [(x + 18, 940), (x + 18, 700), (x + 120, 640), (x + 190, 640), (x + 40, 940)], "#FFFFFF", .25)
        for j in range(3):                                # things in the shop windows
            u = x + 55 + j * (w - 90) / 3; h = 60 + 90 * RN[j + sh * 3][0]; rr(c, u, 940 - h, 46, h, 10); fill(c, (col, "#3C6E9E", "#B5527A")[j], .9); c.fill(); ci(c, u + 23, 940 - h - 22, 19, (col, "#3C6E9E", "#B5527A")[j], .9)
        n = 6; q = (w - 20) / n
        for j in range(n): c.new_path(); c.rectangle(x - 5 + j * q, 590, q, 52); c.arc(x - 5 + (j + .5) * q, 642, q / 2, 0, math.pi); fill(c, aw if j % 2 else "#FFF1CF"); c.fill()
        c.new_path(); c.rectangle(x - 5, 590, w - 20, 52); c.set_line_width(8); fill(c, INK); c.stroke()
    c.rectangle(-20, 960, 1500, 70); fill(c, "#2F7C93"); c.fill(); ln(c, [(-20, 960), (1480, 960)], 9); ln(c, [(-20, 1030), (1480, 1030)], 9)
    for x, w in ((-60, 330), (1060, 420)):                # lower floor shops at both sides
        rr(c, x, 1130, w, 640, 12); fill(c, "#0E2540"); c.fill_preserve(); c.set_line_width(9); fill(c, INK); c.stroke(); rr(c, x + 30, 1210, w - 60, 520, 8); fill(c, "#FFD98A", .6); c.fill()
        for j in range(4): rr(c, x + 50 + j * 72, 1480 - 60 * (j % 2), 54, 300, 12); fill(c, ("#D9789C", "#54B7B0", "#E8A94B", "#3C6E9E")[j], .8); c.fill()
MALL = layer(1400, 2400, _mall)
def lamps(c, tt):
    for x, y, r, col, k in ((210, 300, 60, "#FFD34E", 0), (620, 250, 46, "#FF9F6B", 1), (1010, 330, 64, "#FFD34E", 2), (1260, 230, 50, "#FF9F6B", 3)):
        q = x + 8 * math.sin(tt * .9 + k); ln(c, [(x, -20), (q, y)], 7); glow(c, q, y + 30, r * 3.4, col, .30 + .06 * math.sin(tt * 2 + k)); c.new_path(); c.arc(q, y + r * .5, r, math.pi, TAU); c.close_path(); fill(c, "#FF7A6B"); c.fill_preserve(); c.set_line_width(8); fill(c, INK); c.stroke(); el(c, q, y + r * .5, r * .62, 13, "#FFF1CF", 1, 6)


# ---------- time
def back_time(): return wt("loop", "it") - .1
def ride(t):
    """seconds during which we ride along (the wall slides past us), scaled so the seams meet again at the loop"""
    iv = [(0, S("gap")), (S("grip") - .1, wt("stop", "stop") + .05), (S("loop"), core.TOTAL)]; M = sum(b - a for a, b in iv); r = round(M * .75 / 1.5) * 1.5 / M
    return r * sum(cl(t, a, b) - a for a, b in iv)
def phase(t): return 5 * eio(pr(t, S("gap") + .05, S("grip") - S("gap") - .25)) * .0 + 5 * pr(t, S("gap"), S("grip") - .15 - S("gap"))
def cutaway(t): return ease(pr(t, S("grip") - .1, .5)) * (1 - ease(pr(t, back_time() - .1, .45)))
def brushin(t): return eio(pr(t, wt("brush", "these") - .15, .75)) * (1 - ease(pr(t, back_time() - .1, .4)))


# ---------- escalator
def quad(c, a, b, z0, z1, col, al=1.0, ol=0): poly(c, [P(*a, z0), P(*b, z0), P(*b, z1), P(*a, z1)], col, al, ol)
def side(c, sgn, w, t):
    wx = WALL if sgn > 0 else WL; o = lambda d: wx + sgn * d; F, N = 14, -2.2
    quad(c, (o(66), DECK), (o(66), GT), N, F, "#9FE3FF", .17)                                      # glass
    for k in range(-2, 16):
        z = k * 1.5 - (w % 1.5)
        if z > N: quad(c, (o(66), DECK), (o(66), GT), z + .25, z + .55, "#FFFFFF", .13); ln(c, [P(o(66), DECK, z), P(o(66), GT, z)], max(2, 8 * sc(z)), INK, .8)
    quad(c, (wx, DECK), (o(66), DECK - 8), N, F, "#E4EAF6", 1, 7)                                  # metal ledge
    quad(c, (wx, DECK), (wx, 1600), N, F, "#8C9BC0", 1); quad(c, (wx, DECK), (wx, DECK + 26), N, F, "#B9C5DE", 1)
    for k in range(-2, 16):
        z = k * 1.5 - (w % 1.5)
        if z > N:
            ln(c, [P(wx, DECK, z), P(wx, 1600, z)], max(2, 9 * sc(z)))
            for d in (.16, 1.34): x, y = P(wx, DECK + 52, z + d); ci(c, x, y, 7 * sc(z + d), "#5A678E", 1, 3)
    for y in (DECK, 1600): ln(c, [P(wx, y, N), P(wx, y, F)], 8)
    for a, b, col in ((-36, 36, INK), (-26, 27, "#3B3358"), (-20, -6, "#8277AE")): quad(c, (o(70) + sgn * a, HR + a * .6), (o(70) + sgn * b, HR + b * .6), N, F, col)
def steps(c, ph):
    f = ph % 1
    for k in range(13, -4, -1):
        z = k + f
        if z < -2.0 or z > 13: continue
        q = sc(z); z1 = z + 1; q1 = sc(z1); y, yb = P(0, Y0, z)[1], P(0, Y0 + RISE, z1)[1]
        poly(c, [P(LX, Y0, z), P(RX, Y0, z), (VX + (RX - VX) * q1, yb), (VX + (LX - VX) * q1, yb)], "#C3CDE2", 1)
        for i in range(1, 20): u = lerp(LX, RX, i / 20); ln(c, [(VX + (u - VX) * q, y), (VX + (u - VX) * q1, yb)], max(1, 6 * q), "#8795BA")
        poly(c, [P(LX, Y0, z), P(LX + 24, Y0, z), (VX + (LX + 24 - VX) * q1, yb), (VX + (LX - VX) * q1, yb)], "#FFC63F"); poly(c, [P(RX - 24, Y0, z), P(RX, Y0, z), (VX + (RX - VX) * q1, yb), (VX + (RX - 24 - VX) * q1, yb)], "#FFC63F")
        riser(c, z)
def riser(c, z):
    q = sc(z); a, b = P(LX, Y0, z), P(RX, Y0 + RISE, z); w, h = b[0] - a[0], b[1] - a[1]
    c.new_path(); c.rectangle(a[0], a[1], w, h); fill(c, "#5F6F9C"); c.fill()
    for i in range(20): c.rectangle(a[0] + w * (i + .5) / 20 - 5 * q, a[1] + 16 * q, 10 * q, h); fill(c, "#3D4A75"); c.fill()
    c.rectangle(a[0], a[1], w, 20 * q); fill(c, "#FFC63F"); c.fill(); c.rectangle(a[0], a[1], w, h); c.set_line_width(max(2, 9 * q)); fill(c, INK); c.stroke()
def gapdark(c, z0=-2.2): quad(c, (RX, Y0 + 2), (WALL, Y0 + 2), z0, 13, "#0D0720"); quad(c, (LX, Y0 + 2), (WL, Y0 + 2), z0, 13, "#0D0720")
def brush(c, k, push, push_z, near, sgn=1):
    """the strip of bristles along the wall; push = how far a shoe presses the tips back (px)"""
    if k <= 0: return
    P = lambda x, y, z: globals()["P"](x if sgn > 0 else 2 * VX - x, y, z); F = 13; z0 = lerp(F, near, k)
    by = DECK + 62
    for a, b, col in (((WALL, by - 20), (WALL - 16, by - 20), "#FFFFFF"), ((WALL - 16, by - 20), (WALL - 16, by + 22), "#39406A")): poly(c, [P(*a, z0), P(*b, z0), P(*b, F), P(*a, F)], col, 1, 7)
    z = F
    while z > z0:
        q = sc(z); e = push * math.exp(-((z - push_z) / .22) ** 2)
        for dy, col in ((16, "#A85A12"), (-6, "#FFB13D")):
            j = RN[int(abs(z) * 97) % 200][0]; a = P(WALL - 16, by + dy, z); b = P(WALL - 92 + 6 * j + e, by + dy + 12 + .35 * e, z); ln(c, [a, b], max(1.5, 9 * q), col)
        b = P(WALL - 92 + e, by + 2 + .35 * e, z); ci(c, b[0], b[1], 3 * q, "#FFE3A0"); z -= .055 * (1 + .5 * max(0, z))
def section(c, a, bulge, lamp, tt):
    """everything in front of our step cut away: side wall in section, the switch behind it, the works under the step"""
    if a <= 0: return
    c.push_group(); I = "#21164A"
    poly(c, [(-400, Y0 + RISE), (WALL + 4, Y0 + RISE), (WALL + 4, DECK), (878, DECK - 8), (1700, DECK - 8), (1700, 2600), (-400, 2600)], I)
    for x0, x1 in ((0, 340), (340, 680), (680, 1020), (1020, 1360)): ln(c, [(x0, 1420), (x1, 1760)], 30, "#31246A"); ln(c, [(x1, 1420), (x0, 1760)], 30, "#31246A")
    ln(c, [(-400, 1405), (1700, 1405)], 46); ln(c, [(-400, 1405), (1700, 1405)], 28, "#54468F")
    for y, col, d in ((1620, "#4B4488", "#372F72"),):      # the steps come back underneath, upside down
        rr(c, LX, y, RX - LX, 150, 10); fill(c, col); c.fill()
        for i in range(20): c.rectangle(LX + (i + .5) * (RX - LX) / 20 - 5, y + 6, 10, 138); fill(c, d); c.fill()
        rr(c, LX, y, RX - LX, 150, 10); c.set_line_width(9); fill(c, INK); c.stroke(); ln(c, [(LX, y + 168), (RX, y + 168)], 36); ln(c, [(LX + 4, y + 168), (RX - 4, y + 168)], 18, "#A8832F")
        for x in (170, 690): ci(c, x, y - 34, 32, "#A8663A", 1, 9)
    for x in (170, 690):                                   # step rollers on their rail
        ci(c, x, 1348, 36, "#FF9F3D", 1, 9); ci(c, x, 1348, 12, "#FFF1CF", 1, 6)
    ln(c, [(WALL + 4, DECK - 2), (1700, DECK - 2)], 34); ln(c, [(WALL + 4, DECK - 2), (1700, DECK - 2)], 18, "#E4EAF6")
    # switch on its bracket
    px = WALL + 36 + max(0, bulge - 8)
    ln(c, [(1000, DECK + 10), (1000, 1290)], 44); ln(c, [(1000, DECK + 10), (1000, 1290)], 26, "#7C6CC4")
    rr(c, px, 1202, 70, 26, 8); fill(c, "#E4EAF6"); c.fill_preserve(); c.set_line_width(8); fill(c, INK); c.stroke()
    rr(c, 898, 1158, 124, 114, 18); fill(c, "#FFD34E"); c.fill_preserve(); c.save(); c.clip_preserve(); c.new_path(); c.rectangle(986, 1150, 60, 140); fill(c, "#E0962A"); c.fill(); c.restore(); rr(c, 898, 1158, 124, 114, 18); c.set_line_width(10); fill(c, INK); c.stroke()
    if lamp > 0: glow(c, 954, 1215, 130, "#FF4B4B", .75 * lamp)
    ci(c, 954, 1215, 27, "#FF4B4B" if lamp > .4 else "#7A5A2A", 1, 8); ci(c, 946, 1206, 7, "#FFFFFF", .8)
    # the wall itself
    pts = [(WALL + 12 + bulge * math.exp(-((y - 1215) / 62) ** 2), y) for y in range(DECK, 1345, 8)]
    ln(c, pts, 34); ln(c, pts, 17, "#C9D3E6")
    c.pop_group_to_source(); c.paint_with_alpha(a)


# ---------- footwear
def smooth01(v): return ease(cl(v))
def boot(c, bx, by, j, t, m, tail=0, lean=0.0, sq=0.0, a=1.0, tilt=0.0):
    """rubber boot seen from the front. j = how much the sole is pulled into the gap, tail = how far down it has gone (px)"""
    if a <= 0: return
    gx = (RX + WALL) / 2
    def W(x, y):
        y *= 1 - sq; x *= 1 + sq * .5; w = smooth01((x + 90) / 280) ** 1.3 * smooth01((y + 300) / 290)
        x, y = x + lean * -y + j * w * (gx + 6 - bx - 176), y + j * w * (16 + 46 * tilt / .16)
        if tilt: k = 1 - w; a_ = tilt * (.35 + .65 * k); u, v = x - 190, y; x, y = 190 + u * math.cos(a_) - v * math.sin(a_), u * math.sin(a_) + v * math.cos(a_)
        return bx + x, by + y
    R = [(176, 0), (186, -26), (186, -52), (182, -62), (184, -130), (166, -195), (132, -250), (116, -300), (116, -370), (124, -470), (136, -570), (144, -660)]
    out = [(x, y) for x, y in R] + [(-x, y) for x, y in R[::-1]]
    def dens(pts):
        o = []
        for p, q in zip(pts, pts[1:] + pts[:1]): o += [W(*lp(p, q, i / 5)) for i in range(5)]
        return o
    if a < 1: c.push_group()
    if tail > 0:                                          # the strip of rubber going down the gap
        u = W(150, -58); v = W(140, 0); T = [(u[0], u[1]), (gx + 8, by - 30), (gx + 15, by + 6), (gx + 14, by + tail * .6), (gx + 7, by + tail), (gx - 7, by + tail), (gx - 14, by + tail * .6), (gx - 17, by + 20), (v[0], v[1] + 2)]
        poly(c, T, "#FF5D5D", 1, 10)
    D = dens(out); poly(c, D, "#FF5D5D"); c.save(); c.new_path(); [c.line_to(*p) for p in D]; c.close_path(); c.clip()
    poly(c, [W(62, -700), W(200, -700), W(200, 20), W(95, 20), W(104, -120), W(66, -260), W(52, -400)], "#C9303F", .85)
    poly(c, [W(-118, -620), W(-88, -620), W(-76, -330), W(-98, -330)], "#FFB3A8", .9); spline(c, [W(-150, -130), W(-120, -188), W(-82, -206), W(-112, -150), W(-136, -104)]); fill(c, "#FFB3A8", .9); c.fill()
    poly(c, [W(-200, -56), W(-60, -56), W(60, -56), W(120, -56), W(200, -56), W(200, 30), W(120, 30), W(0, 30), W(-200, 30)], "#FFF1CF"); poly(c, [W(70, -56), W(200, -56), W(200, 30), W(70, 30)], "#E2BE8A")
    ln(c, [W(x, -56) for x in range(-200, 201, 20)], 9)
    for x in range(-150, 170, 40): ln(c, [W(x, -34), W(x, 4)], 7, "#B98A55")
    c.new_path(); [c.line_to(*W(x, -268 + 22 * math.cos(x / 120 * math.pi / 2) * -1)) for x in range(-130, 131, 10)]; c.set_line_width(8); fill(c, "#8E1F36"); c.stroke()
    c.restore(); poly(c, D, None, 1, 12)
    x0, y0 = W(0, -660); c.save(); c.translate(x0, y0); c.rotate(lean * .6 + tilt); el(c, 0, 0, 150, 34, "#FF8A80", 1, 11); el(c, 0, 3, 118, 20, "#5B1233", 1, 6); c.restore()
    fx, fy = W(0, -500); c.save(); c.translate(fx, fy); c.rotate(lean + tilt); c.scale(1.05, 1.05); face(c, 128, 0, m, t); c.restore()
    if a < 1: c.pop_group_to_source(); c.paint_with_alpha(a)
def sneaker(c, x, y, k=1.0, col="#3B7BF0", rot=0.0, leg=True):
    """a sneaker with a jeans leg, from the front"""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k)
    if leg:
        poly(c, [(-82, -3000), (86, -3000), (88, -196), (-84, -196)], "#4C5FA8", 1, 11); poly(c, [(34, -3000), (86, -3000), (88, -200), (40, -200)], "#35447F"); ln(c, [(-52, -3000), (-50, -260)], 7, "#8294DB"); rr(c, -96, -250, 194, 62, 16); fill(c, "#7F92DD"); c.fill_preserve(); c.set_line_width(11); fill(c, INK); c.stroke()
    B = [(-132, -30), (-136, -90), (-108, -150), (-76, -200), (0, -214), (76, -200), (108, -150), (136, -90), (132, -30), (0, -18)]
    spline(c, B); fill(c, col); c.fill(); c.save(); spline(c, B); c.clip(); c.new_path(); c.rectangle(66, -260, 120, 260); fill(c, "#2450B5"); c.fill(); el(c, -92, -120, 14, 34, "#A9C8FF", .9); c.restore(); spline(c, B); c.set_line_width(11); fill(c, INK); c.stroke()
    poly(c, [(-42, -196), (42, -196), (56, -96), (-56, -96)], "#FFF1CF", 1, 8)
    for i in range(3): yy = -178 + i * 32; ln(c, [(-46 - i * 3, yy), (46 + i * 3, yy + 10)], 15); ln(c, [(-46 - i * 3, yy), (46 + i * 3, yy + 10)], 7, "#FFFFFF")
    spline(c, [(-112, -34), (-98, -84), (-46, -108), (46, -108), (98, -84), (112, -34)]); fill(c, "#FFFFFF"); c.fill_preserve(); c.set_line_width(9); fill(c, INK); c.stroke(); el(c, 62, -62, 30, 26, "#C9D3E6", .8)
    rr(c, -142, -48, 284, 50, 22); fill(c, "#FFFFFF"); c.fill_preserve(); c.save(); c.clip_preserve(); c.new_path(); c.rectangle(60, -60, 100, 70); fill(c, "#B9C5DE"); c.fill(); c.restore(); rr(c, -142, -48, 284, 50, 22); c.set_line_width(11); fill(c, INK); c.stroke(); ln(c, [(-120, -22), (120, -22)], 7, CORAL); c.restore()


def cam(t):
    bt = back_time(); h = (560, 850, 1.06)
    return camera(t, [(0, h), (wt("hook", "So") - .15, (490, 850, 1.0)), (S("gap") - .1, (745, 1085, 1.75)), (wt("gap", "tiny") - .25, (785, 1110, 2.35)), (S("grip") - .15, (610, 930, 1.18)), (wt("grip", "bend") - .2, (720, 1040, 1.55)), (wt("grip", "dragged") - .25, (755, 1090, 1.85)),
        (S("brush") - .1, (640, 980, 1.3)), (wt("brush", "don't") - .2, (620, 960, 1.28)), (S("nudge") - .1, (660, 1020, 1.55)), (S("stop") - .1, (650, 940, 1.2)), (wt("stop", "a") - .2, (835, 1085, 1.8)), (wt("stop", "can") + .1, (600, 900, 1.06)), (S("loop") - .1, (440, 930, 1.12)), (bt, h)])


def draw(c, t):
    T = core.TOTAL; gp, gr, br, nu, st, lo = [S(k) for k in ("gap", "grip", "brush", "nudge", "stop", "loop")]; bt = back_time(); tt = t if t < bt else t - T
    hk = max(1 - ease(pr(t, gp - .1, .3)), ease(pr(t, bt + .1, .45))); cm = cam(t); ph = phase(t); w = ride(t); x = cutaway(t); bk = brushin(t)
    halt = wt("stop", "stop") + .05; sh = 12 * win(t, halt + .1, halt + .25, .1); sx, sy = sh * math.sin(t * 90), sh * math.cos(t * 77)
    begin(c, cm, .28, sx=sx, sy=sy); c.translate(-160, -240); c.set_source_surface(MALL, 0, 0); c.paint(); lamps(c, tt); c.restore(); dim(c, .5)
    begin(c, cm, 1, sx=sx, sy=sy)
    gapdark(c); side(c, -1, w, t); side(c, 1, w, t); gapdark(c); steps(c, ph)
    # how hard something presses on the wall
    bulge = 34 * ease(pr(t, wt("stop", "stuck") + .1, 1.0)) * (1 - ease(pr(t, lo - .1, .3))); lamp = ease(pr(t, wt("stop", "switch") + .1, .15)) * (1 - ease(pr(t, lo, .3))); lamp *= .7 + .3 * math.sin(t * 14)
    section(c, x, bulge, lamp, tt)
    # the nudging shoe: scrubs at the brush, then touches it and moves away
    sn = None
    if wt("brush", "for") + .15 < t < st:
        a0 = wt("brush", "for") + .15; f = wt("nudge", "feels"); pu = wt("nudge", "pull") - .1
        sxp = lerp(440, 560, ease(pr(t, a0, .45))); sxp += 26 * math.sin((t - wt("brush", "don't")) * 13) * win(t, wt("brush", "don't"), nu - .1)
        sxp = lerp(sxp, 470, ease(pr(t, nu - .2, .3))); sxp = lerp(sxp, 606, eio(pr(t, f - .25, .4))); sxp = lerp(sxp, 380, back(pr(t, pu, .6)))
        sn = (sxp, 1164 - 900 * (1 - eout(pr(t, a0, .35))) - 1100 * ease(pr(t, st - .35, .35)))
    push = max(0, sn[0] + 140 - (WALL - 92)) if sn and sn[1] > 1100 else 0
    brush(c, bk, 0, .12, 0 if x > .5 else -1.2, -1); brush(c, bk, push, .12, -.0 if x > .5 else -1.2)
    wob = math.sin(tt * 8)
    # the boot
    if t < gp + 2.2 or t > bt - .1:                       # stuck, riding along; the step carries it off when the steps move
        a = 1 if t < gp + 2.2 else ease(pr(t, bt - .05, .3)); q = sc(ph) if t < bt - .5 else 1; c.save(); c.translate(VX, VY); c.scale(q, q); c.translate(-VX, -VY)
        boot(c, 548 + 4 * math.sin(tt * 21), 1160, 1, t, "strain" if t < bt and 2.0 < t < 3.3 else "shock", 150, .03, .02 + .03 * wob, a, .16 + .025 * wob)
        for i in range(9):                                # crumbs of rubber fly out of the gap
            u = (tt * 1.3 + RN[i][0]) % 1; an = -2.7 + 2.3 * RN[i][1]; d = 60 + 230 * RN[i][2]; ci(c, 792 + d * u * math.cos(an), 1170 + d * 1.5 * u * math.sin(an) + 260 * u * u, 9 + 7 * RN[i][0], ("#FF5D5D", "#FFF1CF")[i % 2], a * (1 - u ** 3), 6)
        c.restore()
    if gr - .1 < t < br + .3:
        g, b, d = wt("grip", "grip"), wt("grip", "bend"), wt("grip", "dragged"); y = 1160 - 1000 * (1 - eout(pr(t, gr - .1, .4))) - 1100 * ease(pr(t, br - .05, .3)); j = .45 * back(pr(t, b - .05, .4)) + .55 * ease(pr(t, d - .1, .5)); j *= 1 - ease(pr(t, br - .1, .15))
        bx = lerp(470, 590, eio(pr(t, g - .4, .5))) - 12 * ease(pr(t, d, .4)); boot(c, bx + 3 * math.sin(t * 40) * win(t, d, br), y, j, t, "calm" if t < g - .1 else "worry" if t < b else "shock" if t < d else "strain", 120 * ease(pr(t, d - .05, .7)) * (j > .5), .09 * ease(pr(t, g - .2, .5)), .10 * win(t, gr + .28, gr + .4, .12), tilt=.13 * ease(pr(t, d - .05, .5)) * (j > .2))
    if st < t < lo + .25:
        a = wt("stop", "gets"); j = back(pr(t, a - .05, .45)); y = 1160 - 1000 * (1 - eout(pr(t, st + .05, .4))) - 1100 * ease(pr(t, lo - .1, .3)); j *= 1 - ease(pr(t, lo - .15, .15))
        boot(c, lerp(520, 578, ease(pr(t, a - .2, .4))) + 3 * math.sin(t * 40) * win(t, a, halt), y, max(0, j), t, "worry" if t < a else "strain" if t < halt + .15 else "calm", 130 * ease(pr(t, a + .05, .6)) * (j > .4), .05 * j, tilt=.11 * max(0, j))
    if sn: sneaker(c, sn[0], sn[1], 1, rot=.05 * win(t, wt("nudge", "feels"), wt("nudge", "pull")))
    # your feet: next to the boot in the hook, in the middle at the end
    for xs, a0, a1 in ((180, wt("hook", "why") - .15, gp + .25), (430, lo + .1, bt + .1)):
        if a0 < t < a1 + .3:
            y = 1150 - 1000 * (1 - back(pr(t, a0, .45)) if t < a0 + .45 else 0) - 1300 * ease(pr(t, a1 - .1, .3))
            if xs == 430 and t < a1 + .05: a = win(t, wt("loop", "middle") - .1, bt); quad(c, (250, Y0), (610, Y0), 0, .9, MINT, .8 * a)
            for d in (-72, 72): sneaker(c, xs + d, y, .5 if xs == 180 else .56)
    # contact lines where the foot meets the bristles
    a = win(t, wt("nudge", "feels") + .05, wt("nudge", "pull") - .1, .15)
    if a > 0:
        for i in range(5): an = -2.5 + i * .42; r0 = 34 + 8 * math.sin(t * 20); ln(c, [(752 + r0 * math.cos(an), 1050 + r0 * math.sin(an)), (752 + (r0 + 40) * math.cos(an), 1050 + (r0 + 40) * math.sin(an))], 15, INK, a); ln(c, [(752 + r0 * math.cos(an), 1050 + r0 * math.sin(an)), (752 + (r0 + 40) * math.cos(an), 1050 + (r0 + 40) * math.sin(an))], 7, SUN, a)
    a = win(t, wt("nudge", "pull") - .05, st - .1); arrow(c, 690, 960, 530, 960, MINT, a, 34, 8)
    # steps move, wall doesn't
    a = win(t, wt("gap", "move") - .2, wt("gap", "tiny") - .2)
    if a > 0:
        u = .5 * (t * 1.2 % 1); p, q = P(640, Y0, .2 + u), P(640, Y0, 1.5 + u); arrow(c, *p, *q, MINT, a, 30, 7)
    a = win(t, wt("gap", "tiny") - .05, gr - .1)
    if a > 0:
        p = P(WALL, Y0, .35); q = P(RX, Y0, .35); b = 6 * math.sin(t * 9); arrow(c, q[0] - 92 - b, q[1], q[0] - 8 - b, q[1], CORAL, a, 18, 5); arrow(c, p[0] + 92 + b, p[1], p[0] + 8 + b, p[1], CORAL, a, 18, 5)
    a = win(t, wt("grip", "dragged") - .1, br - .05); u = (t * 1.6) % 1; arrow(c, 700, 1215 + 14 * u, 700, 1285 + 14 * u, SUN, a, 24, 6)
    c.restore()

    def at(px, py): return scr(cm, px, py)
    chip(c, t, "STEPS MOVE", 285, 760, MINT, wt("gap", "steps"), wt("gap", "tiny") - .25, 50); chip(c, t, "WALL STAYS", 840, 900, SKY, wt("gap", "wall"), wt("gap", "tiny") - .25, 50)
    chip(c, t, "GAP: ABOUT 5 mm MAX", 540, 640, CORAL, wt("gap", "gap") - .1, gr - .15, 52, WHITE)
    chip(c, t, "RUBBER GRIPS", 540, 190, SUN, wt("grip", "grip"), wt("grip", "bend") - .1, 50); chip(c, t, "DRAGGED IN", 800, 560, CORAL, wt("grip", "dragged") + .1, br - .1, 52, WHITE)
    chip(c, t, "SAFETY BRUSH", 540, 420, MINT, wt("brush", "brushes"), wt("brush", "don't") - .25, 54); chip(c, t, "NOT A SHOE CLEANER", 540, 330, CORAL, wt("brush", "don't") + .1, nu - .15, 54, WHITE)
    chip(c, t, "FEELS IT FIRST", 790, 480, SUN, wt("nudge", "feels") + .1, wt("nudge", "pull") - .25, 48); chip(c, t, "MOVES AWAY", 760, 560, MINT, wt("nudge", "pull") + .1, st - .15, 50)
    chip(c, t, "SAFETY SWITCH", 740, 760, SUN, wt("stop", "switch"), wt("stop", "can") + .05, 52); chip(c, t, "STEPS STOP", 540, 250, CORAL, halt, lo - .1, 66, WHITE)
    chip(c, t, "STAND HERE", 540, 1290, MINT, wt("loop", "middle") - .05, bt - .1, 54)
    if hk > .6 and (t < 3.6 or t > bt): chip(c, t if t < 9 else 1, "STUCK!", 190, 690, SUN, -1, 3.5, 60)
    title(c, "ESCALATORS EAT BOOTS.", 235, 73, WHITE, hk); title(c, "WHY NOT YOUR SHOES?", 335, 73, YEL, hk)


def SFX():
    """Only what the viewer sees happening."""
    return [(.05, "squeak", .9), (S("gap") + .1, "motor", .9), (wt("grip", "bend"), "squeak"), (wt("grip", "dragged"), "creak", .8), (wt("brush", "don't"), "rustle", 1.1),
            (wt("nudge", "feels") - .05, "rustle", .9), (wt("stop", "switch") + .1, "latch"), (wt("stop", "stop") + .1, "thud", .9)]
