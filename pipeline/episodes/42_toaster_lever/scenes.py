"""Episode 42: Unplug a toaster and the lever won't stay down. (The lever is held by an electromagnet, not a latch:
pushing it stretches a spring and closes the switch that powers heaters, timer and magnet. The dial sets how long a
capacitor takes to charge; then the magnet is cut off and the spring lifts the toast.)"""
from hm.core import *
from hm.props import *

DARK = "#0F172A"
METAL = "#CBD5E1"
STEEL = "#94A3B8"
PIPE = "#475569"
COPPER = "#F59E0B"
HOT = "#F97316"

# ---- geometry (cutaway toaster, seen from the side) ----
BX0, BY0, BX1, BY1 = 120, 630, 840, 1235
TRAVEL = 200
CAR_UP = 850                         # carriage bar y when up
ROD = 715                            # guide rod / spring x
KNOB = 915
MAG_Y = CAR_UP + TRAVEL + 14         # top face of the electromagnet
BRX, BRW, BRH = 375, 330, 320
LENS = (375, 850, 232)


def win(t, a0, a1, d=0.3):
    return ease(pr(t, a0 - 0.15, d)) * (1 - ease(pr(t, a1 - 0.15, d)))


def bounce(t, t0, hold):
    """finger pushes the lever at t0, lets go after `hold`: it springs straight back with a wobble"""
    if t < t0: return 0.0
    if t < t0 + hold: return eout((t - t0) / 0.22)
    x = t - t0 - hold
    return math.exp(-8 * x) * math.cos(20 * x)


def presses():
    return [(0.55, 0.42), (wt("hook", "lever") - 0.05, 0.6), (wt("hook", "holding") - 0.1, 0.5),
            (wt("loop", "lever") - 0.05, 0.62), (wt("loop", "unplug") - 0.1, 0.45)]


def lever(t):
    td, tg = wt("push", "down") - 0.1, wt("pop", "go") - 0.05
    if td <= t < tg: return ease((t - td) / 0.45)
    if tg <= t < S("loop") + 1:
        x = t - tg
        if x < 5 and t < presses()[3][0]: return math.exp(-6 * x) * math.cos(16 * x)
    return sum(bounce(t, a, b) for a, b in presses() if t - a < 2.0)


def plugged(t):
    return eio(pr(t, S("push") - 0.3, 0.3)) * (1 - eio(pr(t, wt("loop", "power") - 0.1, 0.25)))


def coil_path(c, x, y0, y1, n, w, ):
    c.move_to(x, y0); c.line_to(x, y0 + 8)
    h = (y1 - y0 - 16) / n
    for i in range(n):
        y = y0 + 8 + i * h
        c.line_to(x + w, y + h * .25); c.line_to(x - w, y + h * .75); c.line_to(x, y + h)
    c.line_to(x, y1)


def bread_path(c, x, y, w, h):
    """x centre, y bottom"""
    c.new_path()
    l, r, top = x - w / 2, x + w / 2, y - h
    c.move_to(l + 22, y); c.curve_to(l + 8, y, l + 8, y, l + 8, y - 22)
    c.line_to(l + 8, top + 120)
    c.curve_to(l - 30, top + 80, l - 5, top, l + 70, top)
    c.line_to(r - 70, top)
    c.curve_to(r + 5, top, r + 30, top + 80, r - 8, top + 120)
    c.line_to(r - 8, y - 22); c.curve_to(r - 8, y, r - 8, y, r - 22, y); c.close_path()


def bread(c, x, y, toasted, a):
    bread_path(c, x, y, BRW, BRH); fill(c, lerp_col("#D39A5B", "#7C3F12", toasted), a); c.fill()
    bread_path(c, x, y - 15, BRW - 34, BRH - 32); fill(c, lerp_col("#FBE3B5", "#C9803A", toasted), a); c.fill()
    for i in range(14):
        px = x - 115 + (i * 83) % 230; py = y - 40 - (i * 59) % 220
        c.arc(px, py, 4 + i % 3 * 2, 0, 2 * math.pi); fill(c, lerp_col("#E9C88E", "#9A5722", toasted), a); c.fill()


def finger(c, x, y, a):
    """pointing finger, tip at (x, y)"""
    if a <= 0: return
    rr(c, x - 31, y - 190, 62, 190, 31); fill(c, "#F2B48A", a); c.fill()
    rr(c, x - 62, y - 265, 150, 120, 44); fill(c, "#F2B48A", a); c.fill()
    rr(c, x - 72, y - 330, 170, 92, 18); fill(c, CYAN, a); c.fill()
    rr(c, x - 17, y - 50, 34, 38, 15); fill(c, "#FFDCC5", a); c.fill()


def cord(c, t, a, pl):
    px = lerp(560, 688, pl); y = 1312
    c.set_line_width(13); fill(c, PIPE, a); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(190, BY1 + 8); c.curve_to(190, y + 18, 260, y, 360, y); c.line_to(px - 60, y); c.stroke()
    # prongs then plug body
    for dy in (-15, 15):
        rr(c, px + 20, y + dy - 5, 44, 10, 3); fill(c, METAL, a); c.fill()
    rr(c, px - 66, y - 33, 92, 66, 18); fill(c, "#64748B", a); c.fill()
    # outlet (side view)
    rr(c, 722, y - 46, 46, 92, 12); fill(c, "#E2E8F0", a); c.fill()
    if pl > 0.9:
        for k in range(8):
            f = (t * 0.9 + k / 8) % 1
            x = lerp(px - 66, 240, f); c.arc(x, y, 6, 0, 2 * math.pi); fill(c, YEL, a); c.fill()
        glow(c, 722, y, 80, YEL, 0.5 * a)
    c.set_line_cap(cairo.LINE_CAP_BUTT)


def magnet(c, x, y, s, on, t, a, hi=0.0):
    """E-core electromagnet, top face centred on (x, y)"""
    c.save(); c.translate(x, y); safe_scale(c, s, s)
    if on > 0: glow(c, 0, 30, 130, CYAN, 0.65 * on * a)
    rr(c, -56, 0, 24, 100, 4); fill(c, STEEL, a); c.fill()
    rr(c, 32, 0, 24, 100, 4); c.fill()
    rr(c, -56, 78, 112, 26, 4); c.fill()
    rr(c, -14, 0, 28, 90, 4); c.fill()
    for i in range(6):
        rr(c, -27, 12 + i * 10.5, 54, 8.5, 4); fill(c, lerp_col(COPPER, "#FDE68A", max(on, hi)), a); c.fill()
    if on > 0:
        for k in range(3):
            f = (t * 1.3 + k / 3) % 1
            c.set_line_width(4); fill(c, CYAN, a * on * (1 - f))
            c.arc(0, 0, 25 + 55 * f, math.pi * 1.12, math.pi * 1.88); c.stroke()
    c.restore()


def toaster(c, t, a, d, heat, on, toasted, hi):
    car = CAR_UP + TRAVEL * d
    # shell
    for x in (190, 720):
        rr(c, x, BY1 - 8, 60, 28, 8); fill(c, "#1E293B", a); c.fill()
    rr(c, BX0, BY0, BX1 - BX0, BY1 - BY0, 70); fill(c, "#16233B", a); c.fill()
    if heat > 0: glow(c, BRX, 900, 300, HOT, 0.5 * heat * a)
    # rear heating wires
    c.set_line_width(7); c.set_line_join(cairo.LINE_JOIN_ROUND)
    for row in range(6):
        y = 712 + row * 62
        fill(c, lerp_col("#475569", "#FF7A2E", heat), a)
        c.move_to(172, y)
        for k in range(1, 23): c.line_to(172 + k * 18.5, y + (14 if k % 2 else -14))
        c.stroke()
    # partition between bread bay and mechanism
    rr(c, 596, 680, 8, 500, 4); fill(c, "#334155", a); c.fill()
    # bread
    bread(c, BRX, car - 6, toasted, a)
    # front heater guard wires
    for x in (225, 325, 425, 525):
        c.set_line_width(4); fill(c, STEEL, 0.5 * a); c.move_to(x, 690); c.line_to(x, 1075); c.stroke()
    # guide rod + spring (stretches as the carriage goes down)
    c.set_line_width(8); fill(c, PIPE, a); c.move_to(ROD, 672); c.line_to(ROD, 1200); c.stroke()
    if hi["spring"] > 0: glow(c, ROD, (690 + car) / 2, 150, GREEN, 0.6 * hi["spring"] * a)
    rr(c, ROD - 40, 668, 80, 14, 5); fill(c, STEEL, a); c.fill()
    coil_path(c, ROD, 682, car - 16, 8, 25)
    c.set_line_width(8); fill(c, GREEN, a); c.stroke(); c.set_line_join(cairo.LINE_JOIN_MITER)
    # electromagnet
    magnet(c, ROD, MAG_Y, 1.05, on, t, a, hi["mag"])
    # switch contacts, pressed by the carriage arm
    sw = 1 if d > 0.93 else 0
    live = sw * plugged(t)
    if live > 0: glow(c, 803, MAG_Y, 55, YEL, 0.8 * a)
    for j in (0, 1):
        rr(c, 786 + j * 20, MAG_Y + 2, 12, 46, 4); fill(c, YEL if live > 0.5 else COPPER, a); c.fill()
    # carriage bar, plate, lever arm through the side wall
    rr(c, 195, car - 8, 640, 16, 6); fill(c, METAL, a); c.fill()
    rr(c, ROD - 62, car - 2, 124, 16, 4); fill(c, WHITE, a); c.fill()
    # shell outline with slot on the right
    rr(c, BX0, BY0, BX1 - BX0, BY1 - BY0, 70); c.set_line_width(12); fill(c, "#CBD5E1", a); c.stroke()
    rr(c, BX1 - 9, CAR_UP - 40, 18, TRAVEL + 80, 8); fill(c, "#020617", a); c.fill()
    rr(c, BX1 - 14, car - 9, KNOB - BX1, 18, 5); fill(c, METAL, a); c.fill()
    rr(c, KNOB - 50, car - 24, 112, 48, 18); fill(c, hi["knob"], a); c.fill()
    rr(c, KNOB - 38, car - 15, 88, 9, 4); fill(c, WHITE, 0.45 * a); c.fill()
    return car


def lens(c, a, col):
    x, y, r = LENS
    c.arc(x, y, r, 0, 2 * math.pi); fill(c, "#0B1426", 0.97 * a); c.fill_preserve()
    c.set_line_width(8); fill(c, col, a); c.stroke()


def draw(c, t):
    A = 1 - cta_amount(t)
    d = lever(t); pl = plugged(t)
    tg = wt("pop", "go") - 0.05
    td = wt("push", "down") - 0.1
    back_ = ease(pr(t, wt("loop", "when") - 0.1, 0.4))

    hook_title(c, t, "UNPLUG YOUR TOASTER.", "LEVER POPS UP. WHY?", S("magnet"))
    if back_ > 0:
        text(c, "UNPLUG YOUR TOASTER.", 540, 250, 74, WHITE, "black", a=A * back_)
        text(c, "LEVER POPS UP. WHY?", 540, 345, 66, YEL, "black", a=A * back_)

    holding = td + 0.4 <= t < tg
    heat = pr(t, td + 0.45, 1.6) * (1 - pr(t, tg, 0.5))
    heat *= 0.93 + 0.07 * math.sin(t * 9)
    on = 1.0 if holding else 0.0
    toasted = ease(pr(t, S("dial"), tg - S("dial"))) * (1 - ease(pr(t, S("loop") + 0.5, 1.4)))
    hi = {"spring": max(win(t, wt("push", "stretch"), wt("push", "then")), win(t, wt("pop", "spring"), S("loop"))),
          "mag": 0, "knob": RED}

    cord(c, t, A, pl)
    car = toaster(c, t, A, d, heat, on, toasted, hi)

    # ---- finger presses the lever ----
    fa, fy = 0.0, 0.0
    for (p0, hold) in presses():
        if p0 - 0.6 < t < p0 + hold + 0.75:
            fa = 1.0
            if t < p0 + hold: fy = car - 26 - 70 * (1 - ease(pr(t, p0 - 0.3, 0.3)))
            else: fy = min(CAR_UP + TRAVEL * d, CAR_UP) - 26 - 70 * eout(pr(t, p0 + hold - 0.02, 0.15))
            break
    if t < 0.55: fa, fy = 1.0, CAR_UP - 26 - 70 * (1 - ease(pr(t, 0.25, 0.3)))
    if S("push") - 0.1 < t < td + 1.1:
        fa = ease(pr(t, S("push") - 0.1, 0.25)) * (1 - ease(pr(t, td + 0.75, 0.3)))
        fy = car - 26 - 70 * (1 - ease(pr(t, td - 0.25, 0.25))) - 70 * ease(pr(t, td + 0.65, 0.3))
    if t > S("magnet") and t < S("push") - 0.1: fa *= 1 - ease(pr(t, S("magnet") - 0.1, 0.25))
    if t > TOTAL - 1.2 and t > presses()[4][0] + presses()[4][1]: fa, fy = 1.0, CAR_UP - 96
    finger(c, KNOB + 4, fy, A * fa)

    # spring-back arrow each time it is released in the hook / loop
    for (p0, hold) in presses():
        r = pr(t, p0 + hold, 0.55)
        if 0 < r < 1:
            y = 1140 - 110 * eout(r); al = A * (1 - r)
            c.set_line_width(16); c.set_line_cap(cairo.LINE_CAP_ROUND); fill(c, RED, al)
            c.move_to(KNOB, y + 80); c.line_to(KNOB, y); c.move_to(KNOB - 32, y + 34); c.line_to(KNOB, y); c.line_to(KNOB + 32, y + 34); c.stroke()
            c.set_line_cap(cairo.LINE_CAP_BUTT)

    # ---- hook: unplugged tag, question mark on the magnet spot ----
    hk = max(1 - ease(pr(t, S("push") - 0.5, 0.3)), ease(pr(t, wt("loop", "power"), 0.25)))
    if hk > 0:
        p = 1 + 0.05 * math.sin(t * 6)
        pill(c, "UNPLUGGED", 900, 1312, 30, DARK, RED, a=A * hk, outline=RED, pad=18, sc=p)
    q = win(t, wt("hook", "so"), S("magnet") + 0.1)
    if q > 0:
        p = 1 + 0.06 * math.sin(t * 8)
        c.arc(ROD, 1110, 78 * p, 0, 2 * math.pi); fill(c, DARK, 0.92 * A * q); c.fill_preserve()
        c.set_line_width(7); fill(c, YEL, A * q); c.stroke()
        text(c, "?", ROD, 1150, 110, YEL, "black", a=A * q)

    # ---- magnet: blown-up view ----
    LX, LY, LR = LENS
    tl = win(t, S("magnet") + 0.05, S("push") + 0.05)
    if tl > 0:
        nl = 1 - ease(pr(t, wt("magnet", "just") - 0.1, 0.25))
        for yy in (-1, 1):
            c.set_line_width(5); fill(c, CYAN, 0.7 * A * tl)
            c.move_to(LX + LR * 0.82, LY + yy * LR * 0.57); c.line_to(ROD - 62, 1112 + yy * 55); c.stroke()
        c.arc(ROD, 1112, 82, 0, 2 * math.pi); c.set_line_width(6); fill(c, CYAN, A * tl); c.stroke()
        lens(c, A * tl, CYAN)
        if nl > 0:      # a mechanical hook, crossed out
            c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(30); fill(c, STEEL, A * tl * nl)
            c.move_to(LX - 10, LY + 130); c.line_to(LX - 10, LY - 70); c.arc(LX + 40, LY - 70, 50, math.pi, 2.15 * math.pi); c.stroke()
            c.set_line_cap(cairo.LINE_CAP_BUTT)
            x_ = pr(t, wt("magnet", "latch"), 0.25)
            if x_ > 0: cross(c, LX, LY, 250 * back(x_), RED, a=A * tl * nl, lw=26)
        mg = A * tl * (1 - nl)
        if mg > 0:
            t_on, t_off = wt("magnet", "grabs") - 0.1, wt("magnet", "flows") + 0.35
            o = pr(t, t_on, 0.1) * (1 - pr(t, t_off, 0.1))
            hc = win(t, wt("magnet", "coil"), wt("magnet", "only"))
            if hc > 0: glow(c, LX, LY + 70, 150, COPPER, 0.8 * hc * mg)
            magnet(c, LX, LY + 5, 1.75, o, t, mg, hc)
            # leads with current
            c.set_line_width(8); fill(c, COPPER, mg)
            for sg in (-1, 1):
                c.move_to(LX + sg * 45, LY + 115); c.line_to(LX + sg * 135, LY + 115); c.stroke()
                if o > 0:
                    for k in range(3):
                        f = (t * 2 + k / 3) % 1
                        if sg == 1: f = 1 - f
                        c.arc(LX + sg * lerp(135, 48, f if sg == -1 else f), LY + 115, 8, 0, 2 * math.pi); fill(c, YEL, mg); c.fill()
                    fill(c, COPPER, mg)
            gap = 105 * (1 - eout(pr(t, t_on, 0.15))) + 105 * back(pr(t, t_off, 0.35)) * (1 if t > t_off else 0)
            bob = 5 * math.sin(t * 5) * (1 - o)
            rr(c, LX - 115, LY - 24 - gap + bob, 230, 26, 6); fill(c, WHITE, mg); c.fill()
            if gap > 60: text(c, "METAL PLATE", LX, LY - 42 - gap + bob, 25, MUTED, "xbold", a=mg * min(1, (gap - 60) / 40))
            r = pr(t, t_on + 0.1, 0.4)
            if 0 < r < 1:
                c.arc(LX, LY, 60 + 130 * eout(r), 0, 2 * math.pi); c.set_line_width(8); fill(c, CYAN, mg * (1 - r)); c.stroke()

    # ---- push: name parts ----
    sp = win(t, wt("push", "stretch"), wt("push", "then") + 0.2)
    if sp > 0: pill(c, "SPRING STRETCHED", 470, 800, 34, DARK, GREEN, a=A * sp, outline=GREEN, sc=back(pr(t, wt("push", "stretch") - .15, .35)))
    sw = win(t, wt("push", "switch"), S("dial"))
    if sw > 0:
        r = (t * 1.6) % 1
        c.arc(803, MAG_Y + 20, 25 + 45 * r, 0, 2 * math.pi); c.set_line_width(6); fill(c, YEL, A * sw * (1 - r)); c.stroke()
    ht = win(t, wt("push", "heat"), S("dial") + 0.1)
    if ht > 0: pill(c, "HEAT ON", BRX, 760, 36, DARK, HOT, a=A * ht, outline=HOT, sc=back(pr(t, wt("push", "heat") - .15, .35)))
    mo = win(t, wt("push", "magnet"), S("dial") + 0.1)
    if mo > 0: pill(c, "MAGNET ON", 510, 1150, 36, DARK, CYAN, a=A * mo, outline=CYAN, sc=back(pr(t, wt("push", "magnet") - .15, .35)))

    # ---- dial: temperature? no, a timer filling a capacitor ----
    dl = win(t, S("dial") + 0.05, wt("pop", "magnet"))
    if dl > 0:
        lens(c, A * dl, AMBER); a = A * dl
        tt, tc = wt("dial", "timer"), wt("dial", "filling")
        ph2 = ease(pr(t, tc - 0.15, 0.35))
        # dial face, shrinks to the left when the capacitor appears
        x, y, s = lerp(LX, LX - 110, ph2), lerp(LY - 10, LY - 5, ph2), lerp(1.0, 0.58, ph2)
        c.save(); c.translate(x, y); safe_scale(c, s, s)
        c.arc(0, 0, 100, 0, 2 * math.pi); fill(c, "#334155", a); c.fill_preserve(); c.set_line_width(6); fill(c, METAL, a); c.stroke()
        ang = math.radians(-130 + 170 * eio(pr(t, wt("dial", "dial") - 0.15, 0.7)))
        c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND); fill(c, AMBER, a)
        c.move_to(math.sin(ang) * 30, -math.cos(ang) * 30); c.line_to(math.sin(ang) * 78, -math.cos(ang) * 78); c.stroke(); c.set_line_cap(cairo.LINE_CAP_BUTT)
        for k in range(6):
            an = math.radians(-130 + k * 52)
            text(c, str(k + 1), math.sin(an) * 140, -math.cos(an) * 140 + 13, 38, WHITE, "xbold", a=a)
        c.restore()
        tr = pr(t, tt - 0.1, 0.2)
        if tr > 0:      # timer ring sweeping round the lens until the capacitor is full
            f = pr(t, tt, wt("pop", "charged") + 0.15 - tt)
            c.set_line_width(18); c.set_line_cap(cairo.LINE_CAP_ROUND); fill(c, GREEN, a * tr)
            c.arc(LX, LY, LR, -math.pi / 2, -math.pi / 2 + 2 * math.pi * max(f, 0.01)); c.stroke(); c.set_line_cap(cairo.LINE_CAP_BUTT)
        # capacitor
        if ph2 > 0:
            cx, top, h = LX + 95, LY - 95, 190
            lv = ease(pr(t, tc, wt("pop", "charged") + 0.15 - tc))
            full = pr(t, wt("pop", "charged") + 0.1, 0.15)
            if full > 0: glow(c, cx, LY, 190, YEL, 0.7 * full * a)
            for dx in (-22, 22):
                c.set_line_width(7); fill(c, METAL, a * ph2); c.move_to(cx + dx, top + h); c.line_to(cx + dx, top + h + 45); c.stroke()
            rr(c, cx - 52, top, 104, h, 18); fill(c, "#1E293B", a * ph2); c.fill()
            c.save(); rr(c, cx - 52, top, 104, h, 18); c.clip()
            c.rectangle(cx - 52, top + h * (1 - lv), 104, h * lv); fill(c, YEL, a * ph2); c.fill(); c.restore()
            rr(c, cx - 52, top, 104, h, 18); c.set_line_width(6); fill(c, METAL, a * ph2); c.stroke()
            for k in range(4):
                f = (t * 1.5 + k / 4) % 1
                if lv < 1:
                    c.arc(lerp(LX - 50, cx - 58, f), LY, 6, 0, 2 * math.pi); fill(c, YEL, a * ph2); c.fill()

    # ---- pop ----
    r = pr(t, tg, 0.6)
    if 0 < r < 1:
        for k in range(16):
            an = -math.pi * (0.1 + 0.8 * ((k * 0.618) % 1)); dd = 60 + 260 * eout(r)
            c.arc(BRX + math.cos(an) * dd, 640 + math.sin(an) * dd * 0.6 + 120 * r * r, 7 * (1 - r) + 1, 0, 2 * math.pi); fill(c, "#C9803A", A); c.fill()
    mo = win(t, wt("pop", "magnet"), wt("pop", "spring") + 0.3)
    if mo > 0:
        off = t >= tg
        pill(c, "MAGNET OFF" if off else "MAGNET ON", 500, 1150, 36, DARK, RED if off else CYAN, a=A * mo, outline=RED if off else CYAN)
    nm = win(t, wt("loop", "magnet"), wt("loop", "when") + 0.2)
    if nm > 0: cross(c, ROD, 1120, 130 * back(pr(t, wt("loop", "magnet") - .1, .3)), RED, a=A * nm, lw=18)

    # ---- pills above the toaster ----
    def PL(lab, lid, w, until, col, nth=0, y=440):
        p = pr(t, wt(lid, w, nth) - 0.2, 0.4)
        pill(c, lab, 540, y, 38, DARK, col, a=A * ease(p) * (1 - ease(pr(t, until - 0.3, 0.3))), sc=back(p), pad=24, outline=col)

    PL("NO LATCH", "magnet", "latch", wt("magnet", "electromagnet") - 0.05, RED)
    PL("ELECTROMAGNET", "magnet", "electromagnet", wt("magnet", "grabs") - 0.1, CYAN)
    if t < wt("magnet", "flows") + 0.35: PL("POWER ON = GRABS", "magnet", "grabs", S("push") + 0.2, GREEN)
    else: pill(c, "POWER OFF = LETS GO", 540, 440, 38, DARK, RED, a=A * (1 - ease(pr(t, S("push") - 0.1, 0.3))), pad=24, outline=RED)
    PL("TEMPERATURE?", "dial", "not", wt("dial", "timer") - 0.2, RED)
    st = win(t, wt("dial", "temperature") + 0.1, wt("dial", "timer") - 0.2, 0.2)
    if st > 0:
        c.set_line_width(9); fill(c, RED, A * st); c.move_to(360, 440); c.line_to(360 + 360 * eout(pr(t, wt("dial", "temperature") + 0.1, 0.25)), 440); c.stroke()
    PL("TIMER", "dial", "timer", wt("dial", "filling"), GREEN)
    PL("CAPACITOR CHARGING", "dial", "filling", wt("pop", "charged"), YEL)
    PL("CHARGED!", "pop", "charged", wt("pop", "magnet") + 0.1, YEL)
    PL("NO POWER = NO MAGNET", "loop", "power", wt("loop", "when") + 0.1, RED)

    for lid, lab, col in (("magnet", "THE HIDDEN HOLD", CYAN), ("push", "ONE PUSH, THREE JOBS", GREEN), ("dial", "THE DIAL", AMBER),
                          ("pop", "THE POP", HOT)):
        scene_label(c, t, lid, lab, col)
    a_ = ease(pr(t, S("loop"), 0.35)) * (1 - ease(pr(t, wt("loop", "when") - 0.3, 0.3)))
    if a_ > 0: pill(c, "THAT'S WHY", 540, 200, 38, DARK, RED, a=A * a_, pad=30, outline=RED)


def SFX():
    out = [(a + b, "pop") for a, b in presses()]
    return out + [(wt("hook", "so") - 0.1, "blip"), (wt("magnet", "latch"), "warn"), (wt("magnet", "electromagnet") - 0.1, "ping"),
            (wt("magnet", "coil") - 0.1, "blip"), (wt("magnet", "grabs") - 0.1, "ok"), (wt("magnet", "flows") + 0.35, "low"),
            (wt("push", "down"), "pop"), (wt("push", "stretch"), "rise"), (wt("push", "heat") - 0.1, "rumble"), (wt("push", "magnet") - 0.1, "wake"),
            (wt("dial", "dial") - 0.1, "tick"), (wt("dial", "temperature"), "warn"), (wt("dial", "timer") - 0.1, "blip"), (wt("dial", "filling"), "rise"),
            (wt("pop", "charged"), "ping"), (wt("pop", "go"), "success"), (wt("loop", "power") - 0.1, "low"), (wt("loop", "magnet") - 0.1, "warn")]
