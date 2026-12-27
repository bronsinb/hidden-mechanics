"""Hex example (the sample Bronsin approved, Dec 26 2026): why a key fits but won't turn. Copy this structure."""
import math, os
from hm.core import *
from hm.props import *
from hm import host
from hm.host import grad, STEEL, COPPER, REDS, BRASS
host.load(os.path.dirname(os.path.abspath(__file__)))

DARK, BORE = "#0F172A", "#0B1220"
X0, X1, HT, SY, PB, KW = 270, 1010, 520, 800, 1060, (870, 1050)
PX = [400, 525, 650, 775, 900]
LEN = [120, 170, 100, 150, 130]
DRV, REST, PW, SHO, TIP = 150, 1030, 58, 280, 965
BAD, OVER = 1, 48                      # "my key": the bump under pin 2 is too tall


def profile(extra):
    pts = [(SHO, 885)]
    for i, x in enumerate(PX):
        kt = SY + LEN[i] - (extra if i == BAD else 0)
        pts += [(x - 18, kt), (x + 18, kt)]
        if i + 1 < len(PX):
            pts.append(((x + PX[i + 1]) / 2, min(1000, max(SY + LEN[i], SY + LEN[i + 1]) + 28)))
    return pts + [(TIP, 1036)]


GOOD, WRONG = profile(0), profile(OVER)


def ktop(prof, xl):
    if xl < SHO or xl > TIP: return None
    for (a, ya), (b, yb) in zip(prof, prof[1:]):
        if a <= xl <= b: return lerp(ya, yb, (xl - a) / (b - a) if b > a else 0)


def draw_key(c, prof, kx, a):
    c.save(); c.translate(kx, 0)
    c.arc(150, 960, 98, 0, 2 * math.pi); c.new_sub_path(); c.arc_negative(118, 960, 30, 2 * math.pi, 0)
    grad(c, 0, 862, 0, 1058, BRASS, a); c.fill()
    rr(c, 232, 902, 56, 142, 8); grad(c, 0, 900, 0, 1046, BRASS, a); c.fill()
    c.move_to(SHO, 1048)
    for p in prof: c.line_to(*p)
    c.line_to(TIP - 12, 1048); c.close_path(); grad(c, 0, 850, 0, 1050, BRASS, a); c.fill_preserve()
    c.set_line_width(3); fill(c, "#FEF3C7", .55 * a); c.stroke()
    c.set_line_width(5); fill(c, "#92400E", .7 * a); c.move_to(SHO + 10, 1022); c.line_to(TIP - 50, 1022); c.stroke()
    c.restore()


def spring(c, x, y0, y1, a):
    n = 6; h = (y1 - y0) / n
    c.set_line_cap(1)
    for k in range(n):
        for xa, xb, col, w in ((17, -17, "#475569", 6), (-17, 17, "#E2E8F0", 7)):
            c.set_line_width(w); fill(c, col, a)
            ya = y0 + h * (k + (0 if xa > 0 else .5)); c.move_to(x + xa, ya); c.line_to(x + xb, ya + h * .5); c.stroke()
    c.set_line_cap(0)


def lock(c, t, a):
    """The cutaway lock, side view."""
    if a <= 0: return
    ws, rs = S("wrong"), S("right")
    mine = t >= ws - 0.05
    prof = WRONG if mine else GOOD
    kx = -1000 + 1000 * (eio(pr(t, ws + 0.05, 0.95)) if mine else eio(pr(t, rs + 0.05, 1.5)))
    has_key = t >= rs
    jam = max(ease(pr(t, wt("split", "core") - .05, .15)) * (1 - ease(pr(t, E("split") - .25, .25))),
              ease(pr(t, wt("wrong", "sticks") - .05, .15)) * (1 - ease(pr(t, wt("wrong", "line") + .35, .25))))
    dx = 7 * math.sin(t * 55) * jam
    grad(c, 0, HT, 0, SY, [(0, "#64748B"), (.12, "#475569"), (1, "#273449")], a); rr(c, X0, HT, X1 - X0, SY - HT, 28); c.fill()
    c.rectangle(X0, SY - 30, X1 - X0, 30); fill(c, "#273449", a); c.fill()
    c.save(); c.translate(dx, 0)
    grad(c, 0, SY, 0, PB, [(0, "#8A7443"), (.15, "#6B5A36"), (1, "#3F351F")], a); rr(c, X0, SY, X1 - X0, PB - SY, 28); c.fill()
    c.rectangle(X0, SY, X1 - X0, 30); grad(c, 0, SY, 0, SY + 40, [(0, "#A88F55"), (1, "#7A6740")], a); c.fill()
    fill(c, BORE, a); c.rectangle(X0 - 2, KW[0], X1 - X0 + 4, KW[1] - KW[0]); c.fill()
    for x in PX: c.rectangle(x - PW / 2 - 5, SY, PW + 10, KW[0] - SY + 2); c.fill()
    c.restore()
    fill(c, BORE, a)
    for x in PX: rr(c, x - PW / 2 - 5, HT + 14, PW + 10, SY - HT + 6, 8); c.fill()
    if has_key: draw_key(c, prof, kx + dx, a)
    red = ease(pr(t, wt("split", "crosses") - .1, .3)) * (1 - ease(pr(t, rs, .4)))
    good = 0 if mine else ease(pr(t, wt("right", "exactly") - .15, .3))
    for i, x in enumerate(PX):
        k = ktop(prof, x - kx) if has_key else None
        bot = REST if k is None else min(REST, k)
        q = t - wt("pins", "springs") + .1 - .07 * i
        if 0 < q < 1.6: bot -= 70 * abs(math.sin(q * 9)) * math.exp(-3.2 * q)
        kp = bot - LEN[i]; dr = kp - DRV
        spring(c, x, HT + 18, dr, a)
        hl = ease(pr(t, wt("pins", "stacks") - .1 + .12 * i, .2)) * (1 - ease(pr(t, E("pins") - .1, .3)))
        if hl > 0: glow(c, x, (dr + bot) / 2, 170, AMBER, .4 * hl * a)
        bad = mine and i == BAD
        br = ease(pr(t, wt("wrong", "one", 1) - .1, .3)) if bad else 0
        rr(c, x - PW / 2, dr, PW, DRV - 3, 10); grad(c, x - PW / 2, 0, x + PW / 2, 0, REDS if red > .5 else STEEL, a); c.fill()
        c.save(); c.translate(dx, 0)
        c.move_to(x - PW / 2, kp + 3); c.line_to(x + PW / 2, kp + 3); c.line_to(x + PW / 2, bot - 18)
        c.line_to(x + 8, bot); c.line_to(x - 8, bot); c.line_to(x - PW / 2, bot - 18); c.close_path()
        grad(c, x - PW / 2, 0, x + PW / 2, 0, REDS if br > .5 else COPPER, a); c.fill(); c.restore()
        if br > 0: glow(c, x, kp + 25, 110, RED, .65 * br * a * (.7 + .3 * math.sin(t * 9)))
        sp = ease(pr(t, wt("split", "cut") - .15 + .08 * i, .2)) * (1 - ease(pr(t, wt("split", "crosses"), .4)))
        if sp > 0:
            glow(c, x, kp, 60, WHITE, .8 * sp * a); c.rectangle(x - PW / 2 - 8, kp - 3, PW + 16, 6); fill(c, WHITE, sp * a); c.fill()
        if good > 0: glow(c, x, kp, 60, GREEN, .8 * good * a)
        if bad:                                         # light up the bump that is too tall
            bu = ease(pr(t, wt("wrong", "bump") - .15, .25)) * (1 - ease(pr(t, wt("wrong", "sticks"), .3)))
            if bu > 0: glow(c, x, SY + LEN[i] - OVER + 10, 90, YEL, .9 * bu * a)
    sl = ease(pr(t, wt("split", "crosses") - .15, .3))
    if sl > 0:
        col = GREEN if good > .5 else (RED if (red > .5 or (mine and t > wt("wrong", "one", 1))) else CYAN)
        c.set_line_width(7); c.set_dash([20, 13], -t * 40); fill(c, col, a * sl)
        c.move_to(X0 - 45, SY); c.line_to(X1 + 45, SY); c.stroke(); c.set_dash([])


def turning(c, t, a):
    """Front view: the core spins once nothing crosses the line."""
    if a <= 0: return
    cx, cy = 540, 800; rot = math.pi / 2 * eio(pr(t, wt("right", "turns") - .3, .75))
    c.arc(cx, cy, 310, 0, 2 * math.pi); grad(c, 0, cy - 310, 0, cy + 310, [(0, "#64748B"), (1, "#273449")], a); c.fill()
    glow(c, cx, cy, 300, GREEN, .25 * a)
    rr(c, cx - 34, cy - 300, 68, 125, 8); fill(c, BORE, a); c.fill()
    rr(c, cx - 29, cy - 292, 58, 98, 10); grad(c, cx - 29, 0, cx + 29, 0, STEEL, a); c.fill()
    c.save(); c.translate(cx, cy); c.rotate(rot)
    c.arc(0, 0, 192, 0, 2 * math.pi); grad(c, -190, -190, 190, 190, [(0, "#D6B66A"), (.5, "#A88F55"), (1, "#6B5A36")], a); c.fill()
    c.set_line_width(9); fill(c, GREEN, a); c.arc(0, 0, 192, 0, 2 * math.pi); c.stroke()
    rr(c, -29, -186, 58, 82, 10); grad(c, -29, 0, 29, 0, COPPER, a); c.fill()
    rr(c, -24, -104, 48, 220, 8); fill(c, BORE, a); c.fill()
    rr(c, -13, -100, 26, 206, 6); grad(c, -13, 0, 13, 0, [(0, "#92400E"), (.4, "#FDE68A"), (1, "#D97706")], a); c.fill()
    c.restore()


def draw(c, t):
    p0, lp0 = S("pins"), S("loop")
    # opener -> zoom into the lock (focus = where it sits in opener.mp4 at 1080x1920) -> back out for the loop
    cut = host.frame_story(c, t, p0, lp0, (776, 940), "THE KEY FITS.", "IT WON'T TURN.")
    fv = ease(pr(t, wt("right", "now") - .2, .3)) * (1 - ease(pr(t, S("wrong") - .3, .25)))
    c.save(); c.translate(540, 760); k = .9 + .1 * cut; c.scale(k, k); c.translate(-540, -760 - 40)
    lock(c, t, cut * (1 - fv)); turning(c, t, cut * fv); c.restore()
    host.reactions(c, t, [(p0, wt("split", "core") - .1, "curious"), (wt("split", "core") - .1, S("right"), "stuck"),
                          (S("right"), wt("right", "now") - .1, "curious"), (wt("right", "now") - .1, S("wrong") - .05, "happy"),
                          (S("wrong") - .05, lp0 + .2, "oops")], cut)

    def P(lab, lid, w, until, col, bg=DARK, nth=0, size=36):
        p = pr(t, wt(lid, w, nth) - .2, .35); a_ = ease(p) * (1 - ease(pr(t, until - .25, .25)))
        pill(c, lab, 540, 385, size, bg, col, a=a_, sc=back(p), pad=26, outline=col)
    P("5 PIN STACKS", "pins", "five", E("pins"), AMBER)
    P("EACH ONE CUT IN TWO", "split", "cut", wt("split", "if"), WHITE)
    P("CROSSES THE LINE = STUCK", "split", "crosses", E("split"), RED, "#450A0A")
    P("RIGHT KEY", "right", "right", wt("right", "every"), YEL)
    P("EVERY CUT ON THE LINE", "right", "every", wt("right", "now"), GREEN, "#052E2B")
    P("IT TURNS!", "right", "now", S("wrong"), GREEN, "#052E2B", size=44)
    P("MY KEY: ONE BUMP TOO TALL", "wrong", "bump", wt("wrong", "one", 1), YEL)
    P("ONE PIN PAST THE LINE", "wrong", "pin", E("wrong"), RED, "#450A0A")


def SFX():
    return [(.25, "tick"), (.7, "tick"), (1.1, "tick"), (S("pins") - .4, "rise"), (wt("pins", "springs") - .1, "pop"),
            (wt("pins", "five") - .1, "blip"), (wt("split", "cut") - .15, "blip"), (wt("split", "crosses") - .1, "low"),
            (wt("split", "stuck") - .1, "warn"), (S("right") + .1, "rise"), (wt("right", "exactly") - .15, "ok"),
            (wt("right", "turns") - .25, "success"), (wt("wrong", "bump") - .15, "blip"), (wt("wrong", "sticks") - .1, "warn"),
            (wt("loop", "won't") - .1, "tick"), (wt("loop", "turn") - .05, "tick")]
