"""Episode 38: A click lighter has no battery, so where does the spark come from? (piezo ignition: the click is a
spring-loaded hammer striking a piezoelectric crystal; the sudden squeeze separates charge -> thousands of volts ->
a spark jumps a small gap and lights the gas)."""
from hm.core import *
from hm.props import *

DARK = "#0F172A"
BODY = "#EA580C"
BODY_D = "#9A3412"
METAL = "#CBD5E1"
METAL_D = "#64748B"
CRYST = "#A78BFA"
GAS = "#60A5FA"

PANEL = (60, 770, 960, 560)     # x, y, w, h
CR = (380, 975, 140, 110)       # crystal x, y, w, h
ANVIL_X = 520                   # anvil plate on crystal's right face (20 wide)
H_REST, H_COCK = 545, 660       # hammer left x: hit / cocked
B_REST, B_PRESS = 880, 800      # button left x
GAP_X = 175
GAP_T, GAP_B = 1005, 1055       # spark gap between electrode tips
TIP = (190, 548)                 # lighter nozzle


def hits():
    return [wt("click", "click"), wt("hit", "smacks"), wt("volts", "hit"), wt("spark", "spark"), wt("loop", "click")]


def mech(t):
    """hammer x, button x, impact amount (0..1 flash just after a hit), last hit time"""
    hx, bx, imp, last = H_COCK, B_REST, 0.0, -99
    for h in hits():
        if t < h - 0.6 or t > h + 0.7: continue
        press = eio(pr(t, h - 0.6, 0.55)) * (1 - eio(pr(t, h + 0.25, 0.4)))
        bx = lerp(B_REST, B_PRESS, press)
        snap = pr(t, h, 0.06) * (1 - eio(pr(t, h + 0.25, 0.4)))
        hx = lerp(H_COCK, H_REST, snap)
    for h in hits():
        if t >= h: last = h
    if last > 0:
        imp = 1 - ease(pr(t, last, 0.35))
    return hx, bx, imp, last


def bolt(c, x1, y1, x2, y2, t, a, col=WHITE, lw=6, seed=0, amp=12):
    if a <= 0: return
    glow(c, (x1 + x2) / 2, (y1 + y2) / 2, 70 + amp * 3, "#93C5FD", 0.6 * a)
    n = 7
    pts = []
    for i in range(n + 1):
        f = i / n
        j = 0 if i in (0, n) else amp * math.sin(i * 12.9898 + seed * 78.233 + math.floor(t * 30) * 3.7)
        pts.append((lerp(x1, x2, f) + j, lerp(y1, y2, f)))
    for w, col_, aa in ((lw * 2.4, "#60A5FA", 0.5), (lw, col, 1.0)):
        c.set_line_width(w); c.set_line_cap(1); c.set_line_join(1); fill(c, col_, a * aa)
        c.move_to(*pts[0])
        for p in pts[1:]: c.line_to(*p)
        c.stroke()
    c.set_line_cap(0); c.set_line_join(0)


def flame(c, t, x, y, s, a):
    if a <= 0: return
    glow(c, x - 30 * s, y, 120 * s, AMBER, 0.45 * a)
    for col, k in ((RED, 1.0), (AMBER, 0.72), (YEL, 0.45)):
        L_ = 120 * s * k * (1 + 0.08 * math.sin(t * 17 + k * 5))
        H_ = 34 * s * k
        fl = 6 * s * math.sin(t * 23 + k * 3)
        c.move_to(x, y - H_ * 0.6)
        c.curve_to(x - L_ * 0.35, y - H_ * 1.1, x - L_ * 0.8, y - H_ * 0.5 + fl, x - L_, y + fl)
        c.curve_to(x - L_ * 0.8, y + H_ * 0.5 + fl, x - L_ * 0.35, y + H_ * 1.1, x, y + H_ * 0.6)
        c.close_path(); fill(c, col, 0.95 * a); c.fill()
    c.arc(x - 8 * s, y, 10 * s, 0, 2 * math.pi); fill(c, GAS, 0.8 * a); c.fill()


def lighter(c, t, A, trig, hi):
    # long wand + nozzle
    rr(c, 206, 537, 410, 24, 10); fill(c, METAL_D, A); c.fill()
    rr(c, 206, 537, 410, 9, 5); fill(c, METAL, 0.6 * A); c.fill()
    rr(c, 182, 530, 40, 38, 9); fill(c, METAL, A); c.fill()
    # handle body
    if hi > 0: glow(c, 820, 580, 230, CYAN, 0.3 * hi * A)
    c.move_to(600, 512); c.line_to(980, 512); c.curve_to(1010, 512, 1012, 540, 1005, 560)
    c.line_to(985, 700); c.curve_to(980, 722, 960, 730, 940, 728); c.line_to(900, 728)
    c.curve_to(880, 728, 872, 712, 874, 694); c.line_to(882, 602); c.line_to(640, 602)
    c.curve_to(610, 602, 600, 590, 600, 570); c.close_path()
    fill(c, BODY, A); c.fill()
    rr(c, 640, 522, 320, 14, 7); fill(c, "#FDBA74", 0.55 * A); c.fill()
    # trigger (pressed = slides back)
    tx = 820 + 34 * trig
    rr(c, tx, 602, 44, 70, 14); fill(c, BODY_D, A); c.fill()
    rr(c, tx, 602, 44, 70, 14); c.set_line_width(4); fill(c, "#FDBA74", 0.6 * A); c.stroke()
    if hi > 0:
        c.move_to(600, 512); c.line_to(980, 512); c.curve_to(1010, 512, 1012, 540, 1005, 560)
        c.line_to(985, 700); c.curve_to(980, 722, 960, 730, 940, 728); c.line_to(900, 728)
        c.curve_to(880, 728, 872, 712, 874, 694); c.line_to(882, 602); c.line_to(640, 602)
        c.curve_to(610, 602, 600, 590, 600, 570); c.close_path()
        c.set_line_width(6); fill(c, CYAN, hi * A); c.stroke()


def battery_x(c, x, y, s, a):
    if a <= 0: return
    rr(c, x - 150 * s, y - 80 * s, 280 * s, 160 * s, 24 * s); c.set_line_width(12 * s); fill(c, MUTED, a); c.stroke()
    rr(c, x + 136 * s, y - 34 * s, 26 * s, 68 * s, 8 * s); fill(c, MUTED, a); c.fill()
    rr(c, x - 128 * s, y - 58 * s, 70 * s, 116 * s, 10 * s); fill(c, MUTED, 0.5 * a); c.fill()
    text(c, "+", x + 95 * s, y + 24 * s, 70 * s, MUTED, "black", a=a)
    cross(c, x, y, 120 * s, RED, a=a, lw=18 * s)


def spring(c, x1, x2, y, a, col=METAL):
    n = 9
    c.set_line_width(8); c.set_line_join(1); fill(c, col, a)
    c.move_to(x1, y)
    for i in range(1, n * 2):
        c.line_to(lerp(x1, x2, i / (n * 2)), y + (-38 if i % 2 else 38))
    c.line_to(x2, y); c.stroke(); c.set_line_join(0)


def wire(c, pts, a, col="#94A3B8"):
    c.set_line_width(8); c.set_line_join(1); fill(c, col, a)
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.stroke(); c.set_line_join(0)


def pulse_along(c, pts, f, a, col=AMBER):
    """bright dots travelling along a polyline, f 0..1"""
    if a <= 0: return
    segs = [(pts[i], pts[i + 1], math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])) for i in range(len(pts) - 1)]
    tot = sum(s[2] for s in segs)
    for k in range(3):
        d = (f - k * 0.08) * tot
        if d < 0 or d > tot: continue
        for p, q, l in segs:
            if d <= l:
                x, y = lp(p, q, d / l); glow(c, x, y, 34, col, 0.7 * a); c.arc(x, y, 9, 0, 2 * math.pi); fill(c, YEL, a); c.fill(); break
            d -= l


WIRE_A = [(CR[0], 1030), (270, 1030), (270, 900), (GAP_X, 900), (GAP_X, GAP_T - 40)]
WIRE_B = [(ANVIL_X + 10, CR[1] + CR[3]), (ANVIL_X + 10, 1220), (GAP_X, 1220), (GAP_X, GAP_B + 40)]


def draw(c, t):
    A = 1 - cta_amount(t)
    hx, bx, imp, last = mech(t)
    trig = (B_REST - bx) / (B_REST - B_PRESS)

    hook_title(c, t, "NO BATTERY.", "SO WHERE'S THE SPARK?", S("click"))
    end = ease(pr(t, wt("loop", "that's") - 0.1, 0.4))
    if end > 0:
        text(c, "NO BATTERY.", 540, 250, 74, WHITE, "black", a=A * end)
        text(c, "SO WHERE'S THE SPARK?", 540, 345, 66, YEL, "black", a=A * end)

    # ---- the lighter (always) ----
    hand_hi = ease(pr(t, wt("click", "click") - 0.2, 0.3)) * (1 - ease(pr(t, wt("click", "hammer") - 0.1, 0.4)))
    lighter(c, t, A, trig, hand_hi)
    lit = max(1 - ease(pr(t, S("click") - 0.2, 0.4)), ease(pr(t, wt("spark", "light") - 0.1, 0.3)))
    flame(c, t, TIP[0] + 4, TIP[1], 1.0, A * lit)
    # tip spark on "spark" in the hook
    hs = 1 - pr(t, wt("hook", "spark"), 0.35)
    if 0 < hs < 1:
        bolt(c, 182, 520, 150, 580, t, A * hs, amp=10, seed=3)

    # ---- intro / outro: battery crossed out ----
    bat = max(1 - ease(pr(t, S("click") - 0.25, 0.35)), ease(pr(t, wt("loop", "that's") - 0.2, 0.45)))
    if bat > 0:
        sc = 1.0 + 0.04 * math.sin(t * 4)
        battery_x(c, 540, 1020, 1.5 * sc, A * bat)
        q = win(t, wt("hook", "where"), S("click") + 0.1)
        if q > 0: text(c, "?", 890, 850, 140, YEL, "black", a=A * q * bat)
        q2 = ease(pr(t, wt("loop", "battery") - 0.3, 0.3))
        if q2 > 0: text(c, "?", 890, 850, 140, YEL, "black", a=A * q2)

    # ---- cutaway panel ----
    pa = ease(pr(t, S("click") - 0.15, 0.4)) * (1 - ease(pr(t, wt("loop", "that's") - 0.3, 0.4)))
    if pa > 0:
        a = A * pa
        px, py, pw, ph = PANEL
        # zoom wedge from the handle
        c.move_to(640, 605); c.line_to(px + pw - 4, 605 + 2); c.line_to(px + pw, py); c.line_to(px + 320, py); c.close_path()
        fill(c, CYAN, 0.07 * a); c.fill()
        rr(c, px, py, pw, ph, 36); fill(c, "#0B1222", 0.96 * a); c.fill()
        rr(c, px, py, pw, ph, 36); c.set_line_width(5); fill(c, CYAN, 0.7 * a); c.stroke()
        text(c, "INSIDE THE HANDLE", px + pw - 40, py + 52, 26, CYAN, "xbold", align="right", a=0.8 * a)

        my = CR[1] + CR[3] / 2
        # guide rail
        rr(c, ANVIL_X + 20, my + 66, 420, 10, 5); fill(c, "#1E293B", a); c.fill()

        # wires + spark gap electrodes
        wire(c, WIRE_A, a); wire(c, WIRE_B, a)
        rr(c, GAP_X - 10, GAP_T - 60, 20, 60, 6); fill(c, METAL, a); c.fill()
        rr(c, GAP_X - 10, GAP_B, 20, 60, 6); fill(c, METAL, a); c.fill()
        c.move_to(GAP_X - 10, GAP_T); c.line_to(GAP_X, GAP_T + 12); c.line_to(GAP_X + 10, GAP_T); fill(c, METAL, a); c.fill()
        c.move_to(GAP_X - 10, GAP_B); c.line_to(GAP_X, GAP_B - 12); c.line_to(GAP_X + 10, GAP_B); fill(c, METAL, a); c.fill()

        # crystal
        sq = imp
        cw = CR[2] * (1 - 0.08 * sq)
        cx0 = ANVIL_X - cw
        hi_c = win(t, wt("hit", "crystal"), E("squeeze"))
        if hi_c > 0 or sq > 0: glow(c, cx0 + cw / 2, my, 150, CRYST, a * max(0.35 * hi_c, 0.6 * sq))
        c.move_to(cx0 + 22, CR[1]); c.line_to(cx0 + cw - 22, CR[1]); c.line_to(cx0 + cw, my); c.line_to(cx0 + cw - 22, CR[1] + CR[3])
        c.line_to(cx0 + 22, CR[1] + CR[3]); c.line_to(cx0, my); c.close_path()
        fill(c, CRYST, 0.9 * a); c.fill()
        c.move_to(cx0 + 22, CR[1]); c.line_to(cx0 + cw - 22, CR[1]); c.line_to(cx0 + cw - 40, my - 20); c.line_to(cx0 + 40, my - 20); c.close_path()
        fill(c, WHITE, 0.25 * a); c.fill()
        # electrode faces
        rr(c, cx0 - 12, CR[1] + 6, 12, CR[3] - 12, 4); fill(c, METAL, a); c.fill()
        rr(c, ANVIL_X, CR[1] - 10, 20, CR[3] + 20, 5); fill(c, METAL, a); c.fill()

        # charges: mixed -> split
        split = max(ease(pr(t, wt("squeeze", "pushed") - 0.2, 0.7)) * (1 - ease(pr(t, S("volts") + 0.4, 0.5))), sq)
        chg = win(t, wt("squeeze", "charges") - 0.1, S("volts") + 0.6) if t < S("spark") else 0
        chg = max(chg, sq * (1 if t > S("squeeze") else 0))
        if chg > 0:
            for k in range(8):
                pos = k % 2 == 0
                row = k // 2
                yy = CR[1] + 22 + row * 22
                x_mix = cx0 + 34 + (k * 37 % 70)
                x_to = cx0 + 22 if pos else cx0 + cw - 22
                x_ = lerp(x_mix, x_to, split) + 2 * math.sin(t * 11 + k)
                col = RED if pos else CYAN
                c.arc(x_, yy, 11, 0, 2 * math.pi); fill(c, DARK, a * chg); c.fill()
                text(c, "+" if pos else "−", x_, yy + 10, 28, col, "black", a=a * chg)
        # squeeze arrows
        sqz = win(t, wt("squeeze", "squeeze"), wt("squeeze", "and"))
        if sqz > 0:
            wob = 10 * math.sin(t * 12)
            for side in (-1, 1):
                x0 = cx0 + cw / 2 + side * (cw / 2 + 90 + wob)
                xe = cx0 + cw / 2 + side * (cw / 2 + 25)
                c.set_line_width(12); fill(c, AMBER, a * sqz); c.move_to(x0, my - 110); c.line_to(xe, my - 110); c.stroke()
                c.move_to(xe, my - 110); c.line_to(xe + side * 22, my - 126); c.line_to(xe + side * 22, my - 94); c.close_path(); c.fill()

        # hammer
        hhi = win(t, wt("click", "hammer"), wt("hit", "crystal") + 0.3)
        if hhi > 0: glow(c, hx + 45, my, 130, AMBER, 0.4 * hhi * a)
        rr(c, hx, my - 58, 90, 116, 14); fill(c, "#94A3B8", a); c.fill()
        rr(c, hx + 6, my - 52, 30, 104, 10); fill(c, "#E2E8F0", 0.5 * a); c.fill()
        if hhi > 0:
            rr(c, hx, my - 58, 90, 116, 14); c.set_line_width(6); fill(c, AMBER, hhi * a); c.stroke()
        # spring between hammer and button
        spring(c, hx + 90, bx, my, a, "#E2E8F0")
        # button
        rr(c, bx, my - 80, 60, 160, 16); fill(c, BODY, a); c.fill()
        rr(c, bx + 60, my - 30, 70, 60, 10); fill(c, BODY_D, a); c.fill()
        # press arrow on the button
        pa_ = max(win(t, wt("hit", "press"), wt("hit", "smacks") + 0.1), win(t, wt("click", "click") - 0.5, wt("click", "click") + 0.2))
        if pa_ > 0:
            ax = 1000 + 8 * math.sin(t * 10)
            c.set_line_width(12); fill(c, WHITE, a * pa_); c.move_to(ax, my); c.line_to(ax - 50, my); c.stroke()
            c.move_to(ax - 66, my); c.line_to(ax - 44, my - 18); c.line_to(ax - 44, my + 18); c.close_path(); c.fill()

        # impact flash
        if sq > 0 and t >= S("click"):
            glow(c, ANVIL_X + 10, my, 120, WHITE, 0.6 * sq * a)
            for k in range(6):
                ang = k * math.pi / 3 + 0.3
                r0, r1 = 70, 70 + 50 * eout(1 - sq)
                c.set_line_width(6); fill(c, YEL, sq * a)
                c.move_to(ANVIL_X + 10 + math.cos(ang) * r0, my + math.sin(ang) * r0)
                c.line_to(ANVIL_X + 10 + math.cos(ang) * r1, my + math.sin(ang) * r1); c.stroke()

        # electricity to the gap + spark (from the volts line on)
        if last >= wt("volts", "hit") - 0.01:
            f = pr(t, last, 0.3)
            ea = a * (1 - pr(t, last + 0.3, 0.2))
            pulse_along(c, WIRE_A, f, ea); pulse_along(c, WIRE_B, f, ea)
            big = 1.5 if last >= wt("spark", "spark") - 0.01 else 1.0
            sp = pr(t, last + 0.22, 0.01) * (1 - pr(t, last + 0.5 * big, 0.25))
            bolt(c, GAP_X, GAP_T + 10, GAP_X, GAP_B - 10, t, a * sp, amp=8 * big, seed=1)
        # steady spark highlight during "gap"
        gh = win(t, wt("spark", "gap"), wt("spark", "spark"))
        if gh > 0:
            rr(c, GAP_X - 34, GAP_T - 8, 68, GAP_B - GAP_T + 16, 12); c.set_line_width(4); fill(c, YEL, a * gh); c.stroke()
        # gas puff + ignition in the panel
        gas = win(t, wt("spark", "light") - 0.6, E("spark") + 0.3)
        if gas > 0:
            for k in range(7):
                ph = (t * 0.9 + k / 7) % 1
                gx = GAP_X + 90 - 70 * ph + 12 * math.sin(k * 2 + t * 3)
                gy = GAP_T + 20 - 120 * ph + (k - 3) * 6
                c.arc(gx, gy, 10, 0, 2 * math.pi); fill(c, GAS, a * gas * 0.7 * math.sin(ph * math.pi)); c.fill()
        ign = ease(pr(t, wt("spark", "light") - 0.05, 0.3)) * (1 - ease(pr(t, S("loop") + 0.6, 0.4)))
        if ign > 0:
            flame(c, t, GAP_X + 30, GAP_T - 110, 0.8, a * ign)

        # volts readout
        va = ease(pr(t, wt("volts", "thousands") - 0.15, 0.3)) * (1 - ease(pr(t, S("spark") + 0.3, 0.4)))
        if va > 0:
            bx_, by_ = 590, 900
            rr(c, bx_ - 30, by_ - 52, 400, 92, 22); fill(c, DARK, a * va); c.fill()
            rr(c, bx_ - 30, by_ - 52, 400, 92, 22); c.set_line_width(4); fill(c, AMBER, a * va); c.stroke()
            fil = eout(pr(t, wt("volts", "thousands") - 0.1, 0.7))
            rr(c, bx_ + 70, by_ - 22, 270 * fil, 32, 10); fill(c, AMBER, a * va); c.fill()
            bolt(c, bx_ + 18, by_ - 40, bx_ + 18, by_ + 28, t, a * va, col=YEL, lw=5, amp=9, seed=5)

    # ---- pills ----
    def P(lab, lid, w, until, col, bg, size=32, nth=0):
        p = pr(t, wt(lid, w, nth) - 0.2, 0.4)
        a_ = A * ease(p) * (1 - ease(pr(t, until - 0.3, 0.3)))
        pill(c, lab, 540, 440, size, bg, col, a=a_, sc=back(p), pad=22, outline=col)

    P("CLICK = HAMMER", "click", "hammer", S("hit") + 0.2, AMBER, DARK, 32)
    P("PIEZO CRYSTAL", "hit", "crystal", S("squeeze") + 0.2, CRYST, DARK, 32)
    P("SQUEEZE IT", "squeeze", "squeeze", wt("squeeze", "charges"), AMBER, DARK, 32)
    P("CHARGES SPLIT", "squeeze", "charges", S("volts") + 0.2, CRYST, DARK, 32)
    P("THOUSANDS OF VOLTS", "volts", "thousands", S("spark") + 0.2, AMBER, DARK, 32)
    P("SPARK JUMPS THE GAP", "spark", "gap", wt("spark", "light"), YEL, DARK, 30)
    P("GAS LIGHTS", "spark", "light", S("loop") + 0.2, GREEN, "#052E2B", 32)

    for lid, lab, col in (("click", "THE CLICK", AMBER), ("hit", "THE HIT", CRYST), ("squeeze", "PIEZO EFFECT", CRYST),
                          ("volts", "THE VOLTAGE", AMBER), ("spark", "THE SPARK", YEL)):
        scene_label(c, t, lid, lab, col)
    a_ = ease(pr(t, S("loop"), 0.35)) * (1 - ease(pr(t, wt("loop", "that's") - 0.3, 0.3)))
    if a_ > 0:
        pill(c, "EVERY CLICK = ITS OWN POWER", 540, 220, 36, DARK, GREEN, a=A * a_, sc=0.9 + 0.1 * back(pr(t, S("loop"), 0.35)), pad=30, outline=GREEN)


def win(t, a0, a1, d=0.3):
    return ease(pr(t, a0 - 0.15, d)) * (1 - ease(pr(t, a1 - 0.15, d)))


def SFX():
    return [(wt("hook", "battery") - 0.1, "warn"), (wt("hook", "spark") - 0.05, "tick"),
            (wt("click", "click") - 0.02, "tick"), (wt("click", "hammer") - 0.1, "pop"),
            (wt("hit", "press") - 0.1, "rise"), (wt("hit", "smacks") - 0.02, "tick"), (wt("hit", "crystal") - 0.1, "ping"),
            (wt("squeeze", "squeeze") - 0.1, "low"), (wt("squeeze", "pushed") - 0.1, "blip"),
            (wt("volts", "hit") - 0.02, "tick"), (wt("volts", "thousands") - 0.1, "wake"),
            (wt("spark", "gap") - 0.1, "blip"), (wt("spark", "spark") - 0.02, "tick"), (wt("spark", "light") - 0.1, "success"),
            (wt("loop", "click") - 0.02, "tick"), (wt("loop", "battery") - 0.1, "resolve")]
