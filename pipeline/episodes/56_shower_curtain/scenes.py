"""#56 Hex: why a shower curtain billows inward (spray drags air into a sideways vortex; low pressure; room air pushes)."""
import math, os, random
from hm.core import *
from hm.props import *
from hm import host
from hm.host import grad, STEEL
host.load(os.path.dirname(os.path.abspath(__file__)))

DARK = "#0F172A"
ORANGE = "#FB923C"
X0, X1, Y0, Y1 = 40, 1040, 480, 1000              # stage
RX, RY, HEM = 470, 528, 905                       # end view: curtain rod, bottom edge of the curtain
VX, VY = 690, 722                                 # side view: middle of the whirlwind
_r = random.Random(11)
RND = [(_r.random(), _r.random(), _r.random(), _r.random()) for _ in range(140)]


def dot(c, x, y, col, a, r=10):
    if a <= 0: return
    glow(c, x, y, r * 2.4, col, .4 * a); c.new_sub_path(); c.arc(x, y, r, 0, 2 * math.pi); fill(c, col, a); c.fill()


def head(c, x, y, ang, a, s=1.0):
    """Shower head seen from the side; ang = where the water goes (0 = straight down)."""
    c.save(); c.translate(x, y); c.rotate(-ang); c.scale(s, s)
    c.move_to(-16, -34); c.line_to(16, -34); c.line_to(62, 6); c.line_to(-62, 6); c.close_path()
    grad(c, -62, 0, 62, 0, STEEL, a); c.fill()
    rr(c, -66, 4, 132, 16, 7); fill(c, "#475569", a); c.fill(); c.restore()


def tub(c, x, w, a, y=880):
    rr(c, x, y, w, Y1 - y, 40); grad(c, 0, y, 0, Y1, [(0, "#F8FAFC"), (.5, "#CBD5E1"), (1, "#94A3B8")], a); c.fill()
    rr(c, x + 26, y + 16, w - 52, Y1 - y - 44, 28); fill(c, "#1E3A5F", a); c.fill()
    rr(c, x - 12, y - 6, w + 24, 24, 12); fill(c, "#F8FAFC", a); c.fill()


def tiles(c, x0, x1, a):
    c.rectangle(x0, Y0, x1 - x0, Y1 - Y0); grad(c, 0, Y0, 0, Y1, [(0, "#123253"), (1, "#0B1F38")], a); c.fill()
    c.set_line_width(2); fill(c, "#38BDF8", .13 * a)
    for x in range(int(x0) + 70, int(x1), 70): c.move_to(x, Y0); c.line_to(x, Y1); c.stroke()
    for y in range(Y0 + 65, Y1, 65): c.move_to(x0, y); c.line_to(x1, y); c.stroke()


def arrow(c, x0, x1, y, col, a, w=28):
    n = abs(x1 - x0)
    if n < 6 or a <= 0: return
    d = 1 if x1 > x0 else -1; h = min(46, n * .55)
    c.move_to(x0, y - w / 2); c.line_to(x1 - d * h, y - w / 2); c.line_to(x1 - d * h, y - w * 1.15); c.line_to(x1, y)
    c.line_to(x1 - d * h, y + w * 1.15); c.line_to(x1 - d * h, y + w / 2); c.line_to(x0, y + w / 2); c.close_path()
    fill(c, col, a); c.fill_preserve(); fill(c, "#020617", .5 * a); c.set_line_width(3); c.stroke()


# ---------- end view: looking along the tub. Room on the left, curtain, shower on the right ----------
def bulge(t):
    if t < S("drag"): b = .30 + .70 * ease(pr(t, S("heat"), .7))
    else:
        b = .25 + .85 * eio(pr(t, wt("push", "shoves") - .15, .6))
        b *= 1 - .86 * ease(pr(t, wt("push", "weights") + .25, .55))
    return b * (1 + .06 * math.sin(t * 5.2))


def curtain_x(y, b, t):
    u = cl((y - RY) / (HEM - RY)); return RX + 24 + 205 * b * u ** 1.15 * (1 - .28 * u ** 4) + 7 * u * math.sin(9 * u - 6 * t)


def end_view(c, t, a):
    if a <= 0: return
    hot = t < S("drag"); cold = ease(pr(t, wt("heat", "cold") - .15, .35)) if hot else 1
    b = bulge(t)
    c.save(); rr(c, X0, Y0, X1 - X0, Y1 - Y0, 30); c.clip()
    c.rectangle(X0, Y0, RX - X0, Y1 - Y0); grad(c, 0, Y0, 0, Y1, [(0, "#2B2338"), (1, "#1B1628")], a); c.fill()
    tiles(c, RX, X1, a)
    if hot: glow(c, 770, 740, 330, ORANGE, .30 * a * (1 - cold))
    glow(c, 770, 740, 330, CYAN, .20 * a * cold)
    # water falling from the head on the far wall
    c.set_line_cap(1); c.set_line_width(6)
    for i in range(46):
        q, w, e, _ = RND[i]; u = (e + t * (1.1 + .3 * w)) % 1; x = 775 + (q - .5) * (90 + 260 * u); y = 572 + 350 * u
        if x < curtain_x(y, b, t) + 14: continue
        fill(c, "#BAE6FD" if cold > .5 else "#FED7AA", .8 * a); c.move_to(x, y); c.line_to(x + (q - .5) * 14, y + 24); c.stroke()
    c.set_line_cap(0)
    tub(c, 494, 510, a); head(c, 775, 552, 0, a, 1.05)
    if hot:                                                    # the first guess: warm air rising, room air replacing it
        ha = a * (1 - cold)
        for i in range(9):
            q, w, e, _ = RND[60 + i]; u = (e + t * .8) % 1; x = 600 + 370 * i / 8; y = 860 - 330 * u
            if x > curtain_x(y, b, t) + 30:
                c.set_line_width(9); c.set_line_cap(1); fill(c, ORANGE, ha * math.sin(math.pi * u))
                c.move_to(x, y + 34); c.curve_to(x + 18, y + 18, x - 18, y - 2, x, y - 22); c.stroke(); c.set_line_cap(0)
    else:                                                      # the whirlwind's low-pressure core runs left to right here
        la = a * (.8 + .2 * math.sin(t * 7))
        glow(c, 815, 730, 190, PURPLE, .75 * la); text(c, "LOW", 835, 725, 44, WHITE, "black", a=la, stroke=8)
        text(c, "PRESSURE", 835, 767, 32, WHITE, "xbold", a=la, stroke=7)
    # curtain
    ys = [RY + (HEM - RY) * k / 40 for k in range(41)]
    for off, wid, col, al in ((0, 26, "#94A3B8", .9), (-4, 14, "#F8FAFC", 1)):
        c.move_to(curtain_x(ys[0], b, t) + off, ys[0])
        for y in ys[1:]: c.line_to(curtain_x(y, b, t) + off, y)
        c.set_line_join(1); c.set_line_cap(1); c.set_line_width(wid); fill(c, col, al * a); c.stroke(); c.set_line_cap(0)
    c.new_sub_path(); c.arc(RX + 24, RY - 14, 21, 0, 2 * math.pi); grad(c, RX, 0, RX + 48, 0, STEEL, a); c.fill()
    # weights in the hem
    if not hot:
        wp = pr(t, wt("push", "weights") - .1, .35)
        if wp > 0:
            hx = curtain_x(HEM, b, t); s = back(wp); glow(c, hx, HEM - 8, 95, GREEN, .7 * a * ease(wp))
            c.save(); c.translate(hx, HEM - 6); safe_scale(c, s, s); rr(c, -30, -27, 60, 54, 12)
            fill(c, GREEN, a); c.fill_preserve(); fill(c, "#052E2B", a); c.set_line_width(5); c.stroke(); c.restore()
    # room air
    for i in range(20):
        q, w, e, z = RND[80 + i]; x = 60 + 370 * ((q + t * (.10 + .05 * w)) % 1); y = 560 + 400 * e + 12 * math.sin(t * 2 + 9 * z)
        dot(c, x, y, AMBER, .75 * a * math.sin(math.pi * cl((x - 60) / 370)), 9)
    aa = a * (ease(pr(t, S("heat") + .5, .3)) * (1 - cold) if hot else ease(pr(t, wt("push", "room") - .1, .3)))
    push = 0 if hot else ease(pr(t, wt("push", "shoves") - .15, .4))
    for y in (650, 750, 850):
        tip = curtain_x(y, b, t) - 24; arrow(c, tip - 175 - 45 * push - 10 * math.sin(t * 8), tip, y, AMBER, aa, 28)
    c.restore()
    text(c, "ROOM", 235, 528, 34, AMBER, "xbold", a=a); text(c, "SHOWER", 915, 528, 34, CYAN, "xbold", a=a)
    if hot and cold > 0:
        k = back(pr(t, wt("heat", "too") - .1, .35)); 
        c.save(); c.translate(760, 1165); s = back(pr(t, wt("heat", "cold") - .1, .4)); safe_scale(c, s, s)
        rr(c, -250, -72, 500, 144, 34); fill(c, "#0C2A4A", a); c.fill_preserve(); fill(c, CYAN, a); c.set_line_width(5); c.stroke()
        text(c, "COLD SHOWER", -28, 14, 44, WHITE, "black", a=a)
        if k > 0: check(c, 196, 2, 50 * k, GREEN, a, 13)
        c.restore()


# ---------- side view: facing the tub from the room, curtain left out ----------
def spray(u, q):
    return 262 + (75 + 150 * q) * u + 18 * (q - .5), 610 + 290 * u ** 1.25


def side_view(c, t, a):
    if a <= 0: return
    sp = ease(pr(t, wt("spin", "curled") - .55, .9)); dr = ease(pr(t, wt("drag", "drag") - .15, .4))
    c.save(); rr(c, X0, Y0, X1 - X0, Y1 - Y0, 30); c.clip(); tiles(c, X0, X1, a)
    low = ease(pr(t, wt("spin", "low") - .15, .4))
    glow(c, VX, VY, 260, PURPLE, (.18 * sp + .55 * low * (.85 + .15 * math.sin(t * 7))) * a)
    # pipe + head on the left wall
    c.set_line_width(24); grad(c, 0, 505, 0, 560, STEEL, a); c.move_to(X0, 522); c.line_to(150, 522); c.curve_to(205, 522, 226, 540, 240, 568); c.stroke()
    big = 1 + .16 * math.sin(math.pi * pr(t, wt("drag", "spray") - .1, .6))
    # drops
    c.set_line_cap(1)
    for i in range(64):
        q, w, e, _ = RND[i]; u = (e + t * (1.0 + .25 * w)) % 1; (x, y), (x2, y2) = spray(u, q), spray(min(1, u + .055), q)
        c.set_line_width(7 * big); fill(c, "#BAE6FD", .9 * a); c.move_to(x, y); c.line_to(x2, y2); c.stroke()
    c.set_line_cap(0)
    if t < wt("drag", "drag"): glow(c, 370, 740, 230, CYAN, .5 * a * math.sin(math.pi * pr(t, wt("drag", "spray") - .1, 1.1)))
    tub(c, 70, 940, a); head(c, 254, 590, .42, a, 1.0)
    # air: still, then dragged down with the drops, then curling round
    for i in range(58):
        q, w, e, z = RND[70 + i]
        th0 = 2 * math.pi * q; ring = .42 + .58 * w
        th = th0 - 2.9 * max(0, t - wt("spin", "curled") + .4) * (1.25 - .45 * ring)      # anticlockwise: down beside the spray
        wx, wy = VX + 262 * ring * math.cos(th), VY + 160 * ring * math.sin(th)
        ix, iy = 300 + 700 * w + 10 * math.sin(3 * t + 9 * z), 560 + 300 * e + 10 * math.cos(3 * t + 7 * q)
        if i % 2 == 0:                                                                     # this half rides down with the water
            u = (e + t * .75) % 1; dx, dy = spray(u, .35 + 1.0 * w); dx += 34
            al = math.sin(math.pi * u); ix, iy = lerp(ix, dx, dr), lerp(iy, dy, dr); al = lerp(1, al, dr)
        else: al = 1
        x, y = lerp(ix, wx, sp), lerp(iy, wy, sp); al = lerp(al, 1, sp)
        if sp > .3:
            c.set_line_width(6); c.set_line_cap(1); fill(c, AMBER, .5 * a * sp)
            for k in range(8):
                g = th + .05 * k; p = (VX + 262 * ring * math.cos(g), VY + 160 * ring * math.sin(g))
                c.move_to(*p) if k == 0 else c.line_to(*p)
            c.stroke(); c.set_line_cap(0)
        dot(c, x, y, AMBER, .9 * a * al, 9)
    # downward arrows beside the spray
    da = a * dr * (1 - sp)
    for k, (x, y) in enumerate(((455, 640), (540, 720), (610, 800))):
        c.save(); c.translate(x, y + 9 * math.sin(t * 8 + k)); c.rotate(math.pi / 2 - .35); arrow(c, -55, 55, 0, AMBER, da, 24); c.restore()
    if low > 0:
        k = back(pr(t, wt("spin", "low") - .15, .4))
        c.save(); c.translate(VX, VY); safe_scale(c, k, k); text(c, "LOW", 0, -2, 58, WHITE, "black", a=a, stroke=10)
        text(c, "PRESSURE", 0, 42, 38, WHITE, "xbold", a=a, stroke=8); c.restore()
    c.restore()


def draw(c, t):
    p0, lp0 = S("heat"), S("loop")
    cut = host.frame_story(c, t, p0, lp0, (400, 1080), "THERE'S NO WIND.", "WHY IS IT MOVING?")
    v = ease(pr(t, S("drag") - .12, .24)) * (1 - ease(pr(t, S("push") - .12, .24)))
    c.save(); c.translate(540, 740); k = .9 + .1 * cut; c.scale(k, k); c.translate(-540, -740)
    end_view(c, t, cut * (1 - v)); side_view(c, t, cut * v); c.restore()
    host.reactions(c, t, [(p0, wt("heat", "but") - .1, "curious"), (wt("heat", "but") - .1, S("drag"), "oops"), (S("drag"), wt("spin", "curled"), "curious"),
                          (wt("spin", "curled"), wt("push", "shoves") - .2, "curious"), (wt("push", "shoves") - .2, wt("push", "weights") - .1, "stuck"),
                          (wt("push", "weights") - .1, lp0 + .2, "happy")], cut)

    def P(lab, lid, w, until, col, bg=DARK, nth=0, size=40):
        p = pr(t, wt(lid, w, nth) - .2, .35); a_ = ease(p) * (1 - ease(pr(t, until - .2, .2)))
        pill(c, lab, 540, 385, size, bg, col, a=a_, sc=back(p), pad=28, outline=col)
    P("FIRST GUESS: HOT AIR RISES", "heat", "blamed", wt("heat", "but"), ORANGE)
    P("COLD SHOWERS DO IT TOO", "heat", "cold", S("drag"), CYAN)
    P("MAIN SUSPECT: THE SPRAY", "drag", "suspect", wt("drag", "falling"), CYAN)
    P("DROPS DRAG AIR DOWN", "drag", "drops", S("spin"), AMBER)
    P("COMPUTER MODEL", "spin", "computer", wt("spin", "curled"), WHITE)
    P("SIDEWAYS WHIRLWIND", "spin", "curled", wt("spin", "low"), AMBER, size=44)
    P("LOW PRESSURE CORE", "spin", "low", S("push"), PURPLE, size=44)
    P("ROOM AIR PUSHES IN", "push", "room", wt("push", "weights"), AMBER, size=44)
    P("FIX: WEIGHTED HEM", "push", "weights", lp0, GREEN, "#052E2B", size=44)


def SFX():
    return [(.25, "low"), (1.1, "low"), (3.58, "low"), (S("heat") - .4, "rise"), (wt("heat", "blamed"), "pop"), (wt("heat", "cold"), "ping"), (wt("heat", "too"), "warn"),
            (wt("drag", "spray"), "blip"), (wt("drag", "drops"), "pop"), (wt("drag", "drag"), "low"), (wt("spin", "computer"), "tick"),
            (wt("spin", "curled"), "rise"), (wt("spin", "low"), "low"), (wt("push", "room"), "blip"), (wt("push", "shoves"), "low"),
            (wt("push", "weights"), "ok"), (wt("push", "hem"), "success"), (wt("loop", "tiny"), "tick"), (wt("loop", "storm"), "low")]
