"""#54 Hex: why a freezer door won't reopen right after you close it (warm air chills, its pressure drops, the room pins the door)."""
import math, os, random
from hm.core import *
from hm.props import *
from hm import host
from hm.host import grad, STEEL
host.load(os.path.dirname(os.path.abspath(__file__)))

DARK = "#0F172A"
CX0, CX1, Y0, Y1 = 452, 1030, 480, 990            # cabinet, side cutaway; the door closes on its left
IX0, IX1, IY0, IY1 = 462, 992, 520, 950           # inside
DOOR = 58                                         # door thickness
ARR = [600, 735, 870]
_r = random.Random(7)
DOTS = [(_r.uniform(.2, 1), _r.uniform(.2, 1), _r.random() * 2, _r.random() * 2) for _ in range(60)]


def tri(x):
    x %= 2; return x if x < 1 else 2 - x


def cold(t): return ease(pr(t, wt("cool", "chills") - .1, 1.5))
def leak(t): return ease(pr(t, wt("wait", "leaks") - .3, 1.5))


_ph = [0.0]
def phase(t):
    """Distance travelled by the inside air: slower once it has chilled."""
    while len(_ph) <= int(t * FPS) + 1:
        _ph.append(_ph[-1] + (1 - .68 * cold(len(_ph) / FPS)) / FPS)
    i = int(t * FPS); return lerp(_ph[i], _ph[i + 1], t * FPS - i)


def dot(c, x, y, warm, a, r=11):
    k = hexc(AMBER) if warm > .99 else tuple(lerp(p, q, warm) for p, q in zip(hexc(CYAN), hexc("#FB923C")))
    col = "#%02X%02X%02X" % tuple(int(255 * v) for v in k[:3])
    glow(c, x, y, r * 2.6, col, .45 * a); c.new_sub_path(); c.arc(x, y, r, 0, 2 * math.pi); fill(c, col, a); c.fill()


def arrow(c, x0, x1, y, col, a, w=26):
    """Fat arrow whose tip is at x1."""
    n = abs(x1 - x0)
    if n < 6 or a <= 0: return
    d = 1 if x1 > x0 else -1; h = min(46, n * .55)
    c.move_to(x0, y - w / 2); c.line_to(x1 - d * h, y - w / 2); c.line_to(x1 - d * h, y - w * 1.15); c.line_to(x1, y)
    c.line_to(x1 - d * h, y + w * 1.15); c.line_to(x1 - d * h, y + w / 2); c.line_to(x0, y + w / 2); c.close_path()
    fill(c, col, a); c.fill_preserve(); fill(c, "#020617", .5 * a); c.set_line_width(3); c.stroke()


def food(c, a):
    a *= .75
    for y in (668, 812):
        rr(c, IX0 + 22, y, IX1 - IX0 - 22, 9, 4); fill(c, "#94A3B8", a * .8); c.fill()
    rr(c, 620, 584, 120, 84, 12); grad(c, 620, 0, 740, 0, [(0, "#9D174D"), (.3, "#F472B6"), (1, "#9D174D")], a); c.fill()
    rr(c, 610, 570, 140, 24, 10); fill(c, "#FCE7F3", a); c.fill()
    rr(c, 800, 596, 130, 72, 10); fill(c, "#1D4ED8", a); c.fill(); rr(c, 812, 616, 106, 26, 8); fill(c, "#BFDBFE", a); c.fill()
    rr(c, 560, 726, 150, 86, 26); fill(c, "#166534", a); c.fill()
    for i in range(6): c.new_sub_path(); c.arc(590 + 18 * i, 770 + 9 * (i % 2), 9, 0, 2 * math.pi); fill(c, "#86EFAC", a); c.fill()
    for x in (780, 850):
        rr(c, x, 728, 46, 66, 18); fill(c, "#EA580C", a); c.fill(); rr(c, x + 18, 790, 10, 22, 3); fill(c, "#FDE68A", a); c.fill()
    for i in range(4):
        rr(c, 590 + 88 * i, 884, 66, 62, 12); grad(c, 0, 884, 0, 946, [(0, "#E0F2FE"), (1, "#7DD3FC")], a * .8); c.fill()


def freezer(c, t, a):
    if a <= 0: return
    op = ease(pr(t, wt("warm", "opened") - .15, .6)) * (1 - ease(pr(t, S("cool") - .05, .42)))
    shut = wt("cool", "door") + .35
    ct, lk = cold(t), leak(t)
    pin = ease(pr(t, wt("push", "pins") - .15, .25)) * (1 - ease(pr(t, wt("wait", "leaks"), 1.3)))
    pull = ease(pr(t, wt("push", "pins") - .1, .2)) * (1 - ease(pr(t, wt("wait", "stop") + .1, .3)))
    jolt = 9 * math.exp(-9 * max(0, t - shut)) * math.sin(60 * (t - shut)) if t > shut else 0
    c.save(); c.translate(jolt, 0)
    # cabinet
    rr(c, CX0, Y0, CX1 - CX0, Y1 - Y0, 26); grad(c, 0, Y0, 0, Y1, [(0, "#F1F5F9"), (.5, "#CBD5E1"), (1, "#94A3B8")], a); c.fill()
    c.rectangle(CX0 - 1, IY0, IX1 - CX0 + 1, IY1 - IY0); grad(c, 0, IY0, 0, IY1, [(0, "#0C2A4A"), (1, "#071A30")], a); c.fill()
    glow(c, 730, 735, 330, "#FB923C", .30 * a * ease(pr(t, wt("warm", "warm"), 1)) * (1 - ct))
    glow(c, 730, 735, 330, CYAN, .22 * a * max(ct, 1 - ease(pr(t, wt("warm", "warm"), 1))))
    food(c, a)
    # door: seen edge-on when shut, its inner face when open (hinge on the far side)
    dx = -5 * pull * abs(math.sin(t * 16))
    w = lerp(DOOR, 330, op); x1 = CX0 - 12 + 6 * pin + dx
    grad(c, x1 - w, 0, x1, 0, [(0, "#94A3B8"), (.3, "#F8FAFC"), (1, "#CBD5E1")], a); rr(c, x1 - w, Y0, w, Y1 - Y0, 18); c.fill()
    if op > .15:
        rr(c, x1 - w + 24, Y0 + 26, max(4, w - 44), Y1 - Y0 - 52, 14); c.set_line_width(11); fill(c, "#64748B", a * op); c.stroke()
    c.set_line_width(13); c.set_line_cap(1); fill(c, "#64748B", a * (1 - op))
    hx = x1 - w - 30
    c.move_to(x1 - w, 680); c.line_to(hx, 680); c.line_to(hx, 800); c.line_to(x1 - w, 800); c.stroke(); c.set_line_cap(0)
    # rubber seal, squeezed when the door is pinned
    if op < .5:
        for y in (IY0 - 32, IY1 + 4):
            rr(c, x1 - 1, y, CX0 - x1 + 4, 28, 5); fill(c, RED if pin > .5 else "#334155", a * (1 - op)); c.fill()
    if pin > 0: glow(c, x1 - w / 2, 735, 290, RED, .33 * pin * a * (.75 + .25 * math.sin(t * 10)))
    text(c, "ROOM", 195, 466, 32, AMBER, "xbold", a=a * (1 - op)); text(c, "FREEZER", 741, 466, 32, CYAN, "xbold", a=a)
    # room air (left)
    room = 1 - .75 * op
    for i in range(16):
        vx, vy, px, py = DOTS[i]
        dot(c, 50 + 285 * tri(px + vx * t * .75), 500 + 470 * tri(py + vy * t * .6), 1, a * .8 * room, 10)
    # inside air
    p = phase(t)
    for i in range(16, 40):
        vx, vy, px, py = DOTS[i]; j = i - 16
        x = IX0 + 25 + (IX1 - IX0 - 45) * tri(px + vx * p * .8); y = IY0 + 20 + (IY1 - IY0 - 40) * tri(py + vy * p * .7)
        if j < 13:                                            # warm room air slips in while the door is open
            u = eio(pr(t, wt("warm", "warm") - .1 + .07 * j, .75))
            if u <= 0: continue
            y0 = 560 + 190 * (j / 12); dot(c, lerp(40, x, u), lerp(y0, y, u), .97 * (1 - ct), a * min(1, 4 * u))
        elif j < 19: dot(c, x, y, 0, a)
        else:                                                 # cold air spills out along the bottom
            u = pr(t, wt("warm", "second") + .12 * (j - 19), 1.2)
            if u < 1: dot(c, lerp(x, 60, ease(u)), lerp(y, 965, eout(u)), 0, a * (1 - u ** 3))
    for i in range(40, 52):                                   # air creeping back past the seal
        k = i - 40; u = pr(t, wt("wait", "leaks") - .35 + .13 * k, .8)
        if u <= 0: continue
        top = k % 2 == 0; sy = IY0 - 14 if top else IY1 + 14; vx, vy, px, py = DOTS[i]
        gx = IX0 + 60 + 300 * tri(px + vx * p); gy = IY0 + 40 + (IY1 - IY0 - 80) * tri(py + vy * p)
        if u < .5: x, y = lerp(330, CX0 - 6, u * 2), lerp(sy + (-26 if top else 26), sy, ease(u * 2))
        else: q = ease(u * 2 - 1); x, y = lerp(CX0 - 6, gx, q), lerp(sy, gy, q)
        dot(c, x, y, 1, a, 9)
    if lk > 0 and t < S("loop"):
        for y in (IY0 - 14, IY1 + 14): glow(c, CX0 - 4, y, 70, GREEN, .6 * a * math.sin(math.pi * min(1, lk * .9 + .1)))
    # the two pushes on the door
    aa = ease(pr(t, shut + .35, .35)) * a
    if aa > 0:
        out = 170 * (1 + .12 * pin * math.sin(t * 9) + .22 * ease(pr(t, wt("push", "full") - .1, .3)) * (1 - lk))
        ins = 170 * (1 - .62 * ct * (1 - lk))
        for y in ARR:
            arrow(c, x1 - w - 8 - out, x1 - w - 8, y, AMBER, aa, 28); arrow(c, IX0 + 12 + ins, IX0 + 12, y, lk > .6 and GREEN or CYAN, aa, 28)
    c.restore()


def clock(c, t, a):
    a *= ease(pr(t, wt("wait", "give") - .1, .3))
    if a <= 0: return
    x, y, r = 760, 1150, 118; s = back(pr(t, wt("wait", "give") - .1, .4)); u = pr(t, wt("wait", "about"), wt("wait", "seal") - wt("wait", "about"))
    c.save(); c.translate(x, y); safe_scale(c, s, s)
    c.arc(0, 0, r, 0, 2 * math.pi); fill(c, "#F8FAFC", a); c.fill()
    c.move_to(0, 0); c.arc(0, 0, r - 14, -math.pi / 2, -math.pi / 2 + 2 * math.pi * u); c.close_path(); fill(c, GREEN, .55 * a); c.fill()
    c.set_line_width(12); fill(c, "#334155", a); c.arc(0, 0, r, 0, 2 * math.pi); c.stroke()
    for k in range(12):
        c.save(); c.rotate(k * math.pi / 6); c.rectangle(-3, -r + 14, 6, 16); fill(c, "#334155", a); c.fill(); c.restore()
    c.save(); c.rotate(2 * math.pi * u); rr(c, -5, -r + 26, 10, r - 14, 5); fill(c, RED, a); c.fill(); c.restore()
    c.arc(0, 0, 11, 0, 2 * math.pi); fill(c, "#334155", a); c.fill(); c.restore()


def draw(c, t):
    p0, lp0 = S("warm"), S("loop")
    cut = host.frame_story(c, t, p0, lp0, (697, 1000), "IT'S NOT LOCKED.", "IT WON'T OPEN.")
    c.save(); c.translate(540, 735); k = .9 + .1 * cut; c.scale(k, k); c.translate(-540, -735)
    freezer(c, t, cut); clock(c, t, cut); c.restore()
    host.reactions(c, t, [(p0, S("cool"), "curious"), (S("cool"), S("push"), "curious"), (S("push"), wt("wait", "stop"), "stuck"),
                          (wt("wait", "stop"), wt("wait", "leaks") - .2, "oops"), (wt("wait", "leaks") - .2, lp0 + .2, "happy")], cut)

    def P(lab, lid, w, until, col, bg=DARK, nth=0, size=40):
        p = pr(t, wt(lid, w, nth) - .2, .35); a_ = ease(p) * (1 - ease(pr(t, until - .2, .2)))
        pill(c, lab, 540, 385, size, bg, col, a=a_, sc=back(p), pad=28, outline=col)
    P("DOOR OPEN", "warm", "opened", wt("warm", "warm") - .1, WHITE)
    P("WARM AIR SLIPS IN", "warm", "warm", S("cool"), "#FB923C")
    P("DOOR SHUT", "cool", "door", wt("cool", "that"), WHITE)
    P("AIR CHILLS", "cool", "chills", wt("cool", "and"), CYAN)
    P("COLDER = WEAKER PUSH", "cool", "colder", S("push"), CYAN)
    P("ROOM AIR: FULL PUSH", "push", "room", wt("push", "so"), AMBER)
    P("PINNED SHUT", "push", "pins", wt("wait", "stop"), RED, "#450A0A", size=46)
    P("STOP PULLING", "wait", "stop", wt("wait", "give"), YEL)
    P("WAIT ABOUT 1 MINUTE", "wait", "give", wt("wait", "leaks"), GREEN, "#052E2B")
    P("AIR LEAKS BACK IN", "wait", "leaks", lp0, GREEN, "#052E2B")


def SFX():
    return [(.25, "low"), (.9, "low"), (1.6, "low"), (S("warm") - .4, "rise"), (wt("warm", "opened"), "pop"), (wt("warm", "warm"), "blip"),
            (wt("cool", "door") + .33, "low"), (wt("cool", "chills"), "ping"), (wt("cool", "pushes"), "blip"), (wt("push", "room"), "blip"),
            (wt("push", "full"), "rise"), (wt("push", "pins"), "warn"), (wt("wait", "stop"), "pop"), (wt("wait", "about"), "tick"),
            (wt("wait", "minute"), "tick"), (wt("wait", "air"), "tick"), (wt("wait", "leaks") + .2, "ok"), (wt("wait", "seal"), "success"),
            (wt("loop", "lock"), "tick"), (wt("loop", "shut"), "low")]
