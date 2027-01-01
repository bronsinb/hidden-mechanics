"""#58 Hex: why a washing machine walks (bunched-up load = off-centre pull, feet slip; springs + concrete block fight back)."""
import math, os
from hm.core import *
from hm.props import *
from hm import host
from hm.host import grad, STEEL
host.load(os.path.dirname(os.path.abspath(__file__)))

DARK = "#0F172A"
X0, X1, Y0, Y1 = 40, 1040, 470, 1000              # stage
FLOOR, CY, TUB, DRUM = 968, 738, 166, 146         # floor line, drum centre height, radii
PX, PY, PW, PH = 420, 1030, 620, 330              # lower right panel
TOWELS = ["#3B82F6", "#60A5FA", "#2563EB", "#93C5FD", "#3B82F6", "#1D4ED8"]


def heavy(t):                                     # 1 = bunched up, 0 = spread out
    return ease(pr(t, wt("clump", "bunched") - .1, .7)) * (1 - ease(pr(t, wt("fix", "spread") - .05, .7)))


def speed(t):                                     # turns per second
    if t < S("spin"): return .32
    if t < wt("fix", "stop"): return .32 + 1.75 * ease(pr(t, S("spin"), 1.3))
    return 2.07 * (1 - ease(pr(t, wt("fix", "stop"), .45))) + 1.7 * ease(pr(t, wt("fix", "out") - .05, .4))


_ph = [0.0]
def phase(t):
    while len(_ph) < t * 60 + 2: _ph.append(_ph[-1] + speed((len(_ph) - 1) / 60) / 60)
    return 2 * math.pi * _ph[int(max(0, t) * 60)]


def shake(t):                                     # how far the lump throws the machine about, in px
    f = heavy(t) * cl((speed(t) - .32) / 1.75)
    k = 1 - .68 * ease(pr(t, wt("block", "springs") - .1, .4)) - .2 * ease(pr(t, wt("block", "concrete") - .05, .3))
    k = lerp(k, .95, ease(pr(t, wt("fix", "big") - .1, .5)))
    return 17 * f * k


def walk(t):                                      # steps the machine has taken (px)
    def hops(a, b, d):
        u = pr(t, a, b - a) * 4; n = int(u); return d * (n + ease((u - n) * 2.2)) / 4 if u < 4 else d
    x = hops(wt("spin", "feet") - .1, S("block") + .1, 130) * (1 - ease(pr(t, S("block") + .12, .5)))
    return x + hops(wt("fix", "big") - .1, wt("fix", "stop") + .1, 120)


def towels(c, r, ph, hv, a):
    for i in range(6):
        g = ph + lerp(i * math.pi / 3, (i - 2.5) * .27, hv); d = r * (.66 - .10 * hv * (i % 2))
        c.save(); c.translate(d * math.cos(g), d * math.sin(g)); c.rotate(g + .5 * i)
        rr(c, -r * .29, -r * .21, r * .58, r * .42, r * .19); fill(c, TOWELS[i], a); c.fill_preserve()
        fill(c, "#172554", .8 * a); c.set_line_width(max(2, r * .025)); c.stroke()
        fill(c, "#DBEAFE", .55 * a); c.set_line_width(max(2, r * .03)); c.move_to(-r * .16, -r * .05); c.curve_to(-r * .05, -r * .12, r * .06, r * .06, r * .17, -r * .03); c.stroke()
        c.restore()


def drum(c, r, ph, hv, a):
    c.new_sub_path(); c.arc(0, 0, r, 0, 2 * math.pi); fill(c, "#1E293B", a); c.fill_preserve(); grad(c, -r, 0, r, 0, STEEL, a); c.set_line_width(r * .09); c.stroke()
    for i in range(14):
        for q in (.45, .8):
            g = ph + i * math.pi / 7 + q; c.new_sub_path(); c.arc(r * q * math.cos(g), r * q * math.sin(g), r * .022, 0, 2 * math.pi)
    fill(c, "#64748B", .9 * a); c.fill()
    for i in range(3):                            # lifter ribs make the turning visible
        c.save(); c.rotate(ph + i * 2 * math.pi / 3 + .5); rr(c, r * .80, -r * .09, r * .16, r * .18, r * .05); fill(c, "#94A3B8", a); c.fill(); c.restore()
    towels(c, r, ph, hv, a)


def arrow(c, L_, w, col, a):
    """Arrow along +x from 0 to L_."""
    if L_ < 8 or a <= 0: return
    h = min(w * 1.7, L_ * .6)
    c.move_to(0, -w / 2); c.line_to(L_ - h, -w / 2); c.line_to(L_ - h, -w * 1.15); c.line_to(L_, 0); c.line_to(L_ - h, w * 1.15); c.line_to(L_ - h, w / 2); c.line_to(0, w / 2); c.close_path()
    fill(c, col, a); c.fill_preserve(); fill(c, "#020617", .6 * a); c.set_line_width(3); c.stroke()


def spring(c, p, q, col, a, w=8):
    n = 9; dx, dy = q[0] - p[0], q[1] - p[1]; l = math.hypot(dx, dy); ux, uy = dx / l, dy / l
    c.move_to(*p); c.line_to(p[0] + ux * l * .12, p[1] + uy * l * .12)
    for i in range(n):
        s = .12 + .76 * (i + .5) / n; o = 15 * (1 if i % 2 else -1); c.line_to(p[0] + dx * s - uy * o, p[1] + dy * s + ux * o)
    c.line_to(p[0] + dx * .88, p[1] + dy * .88); c.line_to(*q)
    c.set_line_join(1); c.set_line_cap(1); c.set_line_width(w); fill(c, col, a); c.stroke(); c.set_line_cap(0)


def concrete(c, w, h, a):
    """Concrete block centred on the origin."""
    rr(c, -w / 2, -h / 2, w, h, h * .16); grad(c, 0, -h / 2, 0, h / 2, [(0, "#D6D3D1"), (.5, "#A8A29E"), (1, "#78716C")], a); c.fill_preserve()
    fill(c, "#292524", a); c.set_line_width(4); c.stroke()
    for i in range(22):
        x = (-.45 + .9 * ((i * .618) % 1)) * w; y = (-.36 + .72 * ((i * .381 + .2) % 1)) * h
        c.new_sub_path(); c.arc(x, y, h * (.025 + .02 * (i % 3)), 0, 2 * math.pi); fill(c, "#57534E" if i % 2 else "#E7E5E4", .8 * a); c.fill()


def washer(c, t, a):
    ph, sh, hv = phase(t), shake(t), heavy(t)
    dx, dy = sh * math.cos(ph), sh * math.sin(ph)
    cx = 480 + walk(t); tilt = .0045 * dx
    c.save(); rr(c, X0, Y0, X1 - X0, Y1 - Y0, 30); c.clip()
    c.rectangle(X0, Y0, X1 - X0, FLOOR - Y0); grad(c, 0, Y0, 0, FLOOR, [(0, "#14284B"), (1, "#0D1B36")], a); c.fill()
    c.set_line_width(2); fill(c, "#38BDF8", .10 * a)
    for x in range(X0 + 80, X1, 80): c.move_to(x, Y0); c.line_to(x, FLOOR); c.stroke()
    for y in range(Y0 + 70, FLOOR, 80): c.move_to(X0, y); c.line_to(X1, y); c.stroke()
    c.rectangle(X0, FLOOR, X1 - X0, Y1 - FLOOR); fill(c, "#334155", a); c.fill()
    w = walk(t)
    if w > 3:                                     # where it used to stand, and the scrape marks
        c.set_dash([16, 12]); c.set_line_width(4); fill(c, WHITE, .35 * a * cl(w / 60)); rr(c, 265, 492, 430, 454, 26); c.stroke(); c.set_dash([])
        fill(c, RED, .9 * a); c.set_line_width(7)
        for fx in (-170, 170): c.move_to(480 + fx, FLOOR + 8); c.line_to(cx + fx, FLOOR + 8); c.stroke()
    c.translate(cx + dx * .55, FLOOR); c.rotate(tilt); c.translate(0, -FLOOR - max(0, -dy) * .5)
    for fx in (-170, 170):
        rr(c, fx - 26, 944, 52, 24, 6); fill(c, "#020617", a); c.fill_preserve(); fill(c, "#94A3B8", a); c.set_line_width(2); c.stroke()
    rr(c, -215, 490, 430, 458, 26); fill(c, "#0B1220", a); c.fill_preserve(); grad(c, -215, 0, 215, 0, [(0, "#CBD5E1"), (.3, "#F8FAFC"), (1, "#94A3B8")], a); c.set_line_width(18); c.stroke()
    tx, ty = dx * .6, CY + dy * .6                # the tub hangs on springs, so it moves more than the cabinet
    hs = ease(pr(t, wt("block", "springs") - .1, .3)) * (1 - ease(pr(t, S("fix"), .3)))
    for s in (-1, 1):
        if hs > 0: glow(c, s * 150, 575, 85, GREEN, .6 * hs * a)
        spring(c, (s * 184, 510), (tx + s * 112, ty - 122), GREEN if hs > .5 else "#94A3B8", a, 8 + 3 * hs)
        c.set_line_width(20); fill(c, "#475569", a); c.move_to(s * 165, 938); c.line_to(tx + s * 105, ty + 130); c.stroke()
        c.set_line_width(10); fill(c, "#94A3B8", a); c.move_to(s * 138, 905); c.line_to(tx + s * 105, ty + 130); c.stroke()
    c.save(); c.translate(tx, ty)
    c.new_sub_path(); c.arc(0, 0, TUB, 0, 2 * math.pi); fill(c, "#334155", a); c.fill_preserve(); fill(c, "#64748B", a); c.set_line_width(5); c.stroke()
    drum(c, DRUM, ph, hv, a)
    on = ease(pr(t, wt("block", "block") - .1, .3))   # the block sits there all along; it lights up when named
    hc = on * (1 - ease(pr(t, S("fix"), .3)))
    if hc > 0: glow(c, 0, -190, 150, AMBER, .75 * hc * a)
    c.save(); c.translate(0, -TUB - 18); k = 1 + .22 * math.sin(math.pi * pr(t, wt("block", "block") - .1, .5)); c.scale(k, k); concrete(c, 168, 58, a * (.55 + .45 * max(on, ease(pr(t, S("fix"), .2))))); c.restore()
    fa = a * hv * ease(pr(t, wt("clump", "one") - .1, .3))
    if fa > 0:
        g = ph; glow(c, .6 * DRUM * math.cos(g), .6 * DRUM * math.sin(g), 120, RED, .55 * fa)
        pull = cl(shake(t) / 15); c.save(); c.rotate(g); c.translate(DRUM * .25, 0); arrow(c, 190 * pull, 36 * min(1, 1.5 * pull), RED, fa); c.restore()
    c.restore(); c.restore()


def panel(c, a, col):
    rr(c, PX, PY, PW, PH, 30); fill(c, DARK, .92 * a); c.fill_preserve(); fill(c, col, a); c.set_line_width(4); c.stroke()


def compare(c, t, a, hot):
    """Two little drums: spread out (good) and bunched up (bad). hot = which one the story is on (0..1 = bad)."""
    for k, (x, hv, lab, col) in enumerate(((580, 0, "SPREAD OUT", GREEN), (880, 1, "BUNCHED UP", RED))):
        on = hot if k else 1 - hot; al = a * (.35 + .65 * on); s = 1 + .06 * on
        c.save(); c.translate(x, 1165); c.scale(s, s)
        if on > .5: glow(c, 0, 0, 150, col, .45 * a)
        drum(c, 95, phase(t) if not hv else phase(t) + .6, hv, al); c.restore()
        text(c, lab, x - 16, 1322, 31, col, "black", a=al)
        (cross if k else check)(c, x + 118, 1311, 26, col, al, 8)


def foot(c, t, a):
    """Close-up of one foot on the floor: it grips, then slips."""
    c.save(); rr(c, PX, PY, PW, PH, 30); c.clip()
    c.rectangle(PX, 1275, PW, 100); fill(c, "#334155", a); c.fill()
    sl = pr(t, wt("spin", "feet") - .1, S("block") - wt("spin", "feet")); u = sl * 3; n = int(u)
    x = 610 + 240 * (n + ease((u - n) * 2)) / 3 if sl < 1 else 850
    j = shake(t) * .5 * math.cos(phase(t)); pull = cl(shake(t) / 15)
    if sl > 0:
        fill(c, RED, a); c.set_line_width(12); c.move_to(600, 1283); c.line_to(x, 1283); c.stroke()
        for i in range(7):
            v = (t * 3 + i * .37) % 1; c.new_sub_path(); c.arc(x - 70 - 90 * v, 1270 - 70 * v * (.3 + .1 * i), 7 * (1 - v) + 2, 0, 2 * math.pi); fill(c, AMBER, a * (1 - v)); c.fill()
    c.save(); c.translate(x + j * .5, 1275); c.rotate(j * .012)
    rr(c, -150, -270, 300, 150, 18); grad(c, -150, 0, 150, 0, [(0, "#CBD5E1"), (.3, "#F8FAFC"), (1, "#94A3B8")], a); c.fill()
    c.rectangle(-16, -122, 32, 72); grad(c, -16, 0, 16, 0, STEEL, a); c.fill()
    rr(c, -72, -56, 144, 56, 14); fill(c, "#020617", a); c.fill_preserve(); fill(c, "#94A3B8", a); c.set_line_width(4); c.stroke()
    c.restore()
    c.save(); c.translate(x + 30, 1110)
    d = math.cos(phase(t)); 
    if sl > 0 or d >= 0: arrow(c, 130 * pull * (1 if sl > 0 else d), 30, RED, a)
    else: c.rotate(math.pi); c.translate(60, 0); arrow(c, 130 * pull * -d, 30, RED, a)
    c.restore(); c.restore()
    text(c, "SLIPPING!" if sl > 0 else "FOOT GRIPS FLOOR", PX + PW / 2, 1338, 34, RED if sl > 0 else CYAN, "black", a=a, stroke=8)


def big_block(c, t, a):
    k = back(pr(t, wt("block", "block") - .15, .4))
    if k <= 0:                                    # springs first
        b = 10 * math.sin(t * 9)
        for x in (600, 860): spring(c, (x, 1060), (x, 1215 + b), GREEN, a, 14)
        rr(c, 540, 1215 + b, 380, 40, 12); grad(c, 0, 1215, 0, 1255, STEEL, a); c.fill()
        text(c, "SPRINGS SOAK UP SHAKES", PX + PW / 2, 1328, 34, GREEN, "black", a=a); return
    th = math.sin(math.pi * pr(t, wt("block", "real") - .05, .35))
    glow(c, 730, 1165, 240, AMBER, .5 * a)
    c.save(); c.translate(730, 1165); safe_scale(c, k * (1 + .12 * th), k * (1 + .12 * th)); concrete(c, 400, 160, a); text(c, "CONCRETE", 0, 20, 58, "#1C1917", "black", a=a); c.restore()
    text(c, "HEAVY = HARDER TO SHAKE", PX + PW / 2, 1328, 34, AMBER, "black", a=a)


def draw(c, t):
    p0, lp0 = S("clump"), S("loop")
    cut = host.frame_story(c, t, p0, lp0, FOCUS, "I'M NOT PUSHING!", "WHY IS IT WALKING?")
    c.save(); c.translate(540, 740); k = .9 + .1 * cut; c.scale(k, k); c.translate(-540, -740)
    washer(c, t, cut); c.restore()

    def V(a_, b_): return cut * ease(pr(t, a_ - .1, .2)) * (1 - ease(pr(t, b_ - .1, .2)))
    v = V(p0, S("spin"))
    if v > 0: panel(c, v, CYAN); compare(c, t, v, ease(pr(t, wt("clump", "bunched") - .05, .3)))
    v = V(S("spin"), S("block"))
    if v > 0: panel(c, v, RED); foot(c, t, v)
    v = V(S("block"), S("fix"))
    if v > 0: panel(c, v, AMBER if t > wt("block", "block") else GREEN); big_block(c, t, v)
    v = V(S("fix"), lp0 + .1)
    if v > 0: g = ease(pr(t, wt("fix", "spread") - .1, .3)); panel(c, v, GREEN if g > .5 else RED); compare(c, t, v, 1 - g)

    host.reactions(c, t, [(p0, wt("clump", "bunched"), "curious"), (wt("clump", "bunched"), S("spin"), "oops"), (S("spin"), wt("spin", "yank"), "curious"),
                          (wt("spin", "yank"), S("block"), "stuck"), (S("block"), wt("block", "yes"), "curious"), (wt("block", "yes"), S("fix"), "happy"),
                          (S("fix"), wt("fix", "stop"), "stuck"), (wt("fix", "stop"), lp0 + .2, "happy")], cut)

    def P(lab, lid, w, until, col, bg=DARK, size=42):
        p = pr(t, wt(lid, w) - .2, .35); a_ = ease(p) * (1 - ease(pr(t, until - .2, .2)))
        pill(c, lab, 540, 385, size, bg, col, a=a_, sc=back(p), pad=28, outline=col)
    P("INSIDE THE WASHER", "clump", "inside", wt("clump", "bunched"), CYAN)
    P("ALL THE WEIGHT ON ONE SIDE", "clump", "bunched", S("spin"), RED)
    P("EVERY SPIN, THE LUMP PULLS", "spin", "every", wt("spin", "yank"), RED)
    P("THE FEET SLIP", "spin", "feet", S("block"), RED, size=46)
    P("SPRINGS", "block", "springs", wt("block", "hidden"), GREEN, size=46)
    P("HIDDEN CONCRETE BLOCK", "block", "hidden", S("fix"), AMBER, size=44)
    P("A BIG LUMP CAN STILL WIN", "fix", "big", wt("fix", "stop"), RED, size=44)
    P("STOP IT", "fix", "stop", wt("fix", "spread"), AMBER, size=46)
    P("SPREAD THE TOWELS OUT", "fix", "spread", lp0, GREEN, "#052E2B", size=44)


FOCUS = (800, 900)


def SFX():
    return [(.15, "low"), (.9, "low"), (1.7, "low"), (2.6, "low"), (3.4, "low"), (S("clump") - .4, "rise"), (wt("clump", "inside"), "pop"), (wt("clump", "bunched"), "low"), (wt("clump", "side"), "warn"),
            (wt("spin", "lump"), "low"), (wt("spin", "yanks"), "low"), (wt("spin", "yank"), "rise"), (wt("spin", "feet"), "rumble"), (wt("spin", "slip"), "warn"),
            (wt("block", "springs"), "blip"), (wt("block", "block"), "low"), (wt("block", "real"), "low"), (wt("block", "concrete", 1), "ok"),
            (wt("fix", "big"), "low"), (wt("fix", "win"), "warn"), (wt("fix", "stop"), "tick"), (wt("fix", "spread"), "pop"), (wt("fix", "out"), "success"),
            (wt("loop", "ghost"), "blip"), (wt("loop", "lump"), "low"), (wt("loop", "walk"), "low")]
