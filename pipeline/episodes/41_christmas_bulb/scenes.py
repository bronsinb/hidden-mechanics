"""Episode 41: One Christmas bulb dies, why do the rest stay lit? (Series-wired incandescent mini lights: each bulb
hides an insulated shunt wire wrapped around its posts under the filament. Filament breaks -> full outlet voltage
across that bulb -> insulation breaks down -> shunt conducts. Survivors then share more voltage and run hotter.)"""
from hm.core import *
from hm.props import *

DARK = "#0F172A"
WIRE = "#15803D"
WIRE_D = "#14532D"
METAL = "#CBD5E1"
HOT = "#F97316"
COLS = [RED, AMBER, GREEN, CYAN, PURPLE, "#F472B6"]

# ---- geometry: one loop, outlet at the top, the big x-ray bulb in series at the bottom ----
XL, XR, YT, YB = 140, 940, 520, 1190
CX = 540
PL_, PR_ = 478, 602                 # posts
FIL_Y, SH_Y, BEAD_Y = 800, 925, 1010
TOP, NECK = 630, 1085

# small bulbs: (x, y, angle the bulb points to)
SMALL = [(265, YT, 90), (385, YT, 90), (XL, 640, 0), (XL, 780, 0), (XL, 920, 0), (XL, 1060, 0),
         (695, YT, 90), (815, YT, 90), (XR, 640, 180), (XR, 780, 180), (XR, 920, 180), (XR, 1060, 180)]
VICTIM = 9

LEFT = [(CX - 60, YT), (XL, YT), (XL, YB), (CX - 80, YB), (PL_, YB - 40), (PL_, NECK)]
RIGHT = [(PR_, NECK), (PR_, YB - 40), (CX + 80, YB), (XR, YB), (XR, YT), (CX + 60, YT)]
FIL = LEFT + [(PL_, FIL_Y), (PL_ + 25, FIL_Y - 40), (PR_ - 25, FIL_Y - 40), (PR_, FIL_Y)] + RIGHT
SHU = LEFT + [(PL_, SH_Y), (PR_, SH_Y)] + RIGHT


def plen(pts): return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))


def at(pts, d):
    for a, b in zip(pts, pts[1:]):
        l = math.hypot(b[0] - a[0], b[1] - a[1])
        if d <= l: return lp(a, b, d / l if l else 0)
        d -= l
    return pts[-1]


def win(t, a0, a1, d=0.3):
    return ease(pr(t, a0 - 0.15, d)) * (1 - ease(pr(t, a1 - 0.15, d)))


def poly(c, pts):
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)


def small_bulb(c, x, y, ang, col, lit, a, t, i, dead=0.0):
    c.save(); c.translate(x, y); c.rotate(math.radians(ang))
    lv = lit * (1 - dead)
    if lv > 0: glow(c, 66, 0, 88 + 30 * max(0, lv - 1), col, min(1, 0.6 * lv) * a)
    # socket
    rr(c, -14, -17, 46, 34, 8); fill(c, WIRE, a); c.fill()
    # pointed glass
    c.move_to(30, -15); c.curve_to(48, -27, 78, -21, 106, 0); c.curve_to(78, 21, 48, 27, 30, 15); c.close_path()
    k = min(1, lv)
    d = hexc("#334155"); o = hexc(col)
    c.set_source_rgba(*(lerp(d[j], o[j], k) for j in range(3)), a); c.fill_preserve()
    c.set_line_width(3); fill(c, "#64748B" if k < .5 else WHITE, a * 0.55); c.stroke()
    if k > 0:
        c.arc(60, 0, 9, 0, 2 * math.pi); fill(c, "#FFF7ED", 0.9 * k * a); c.fill()
    c.restore()


def outlet(c, a, hot, t):
    if hot > 0: glow(c, CX, YT, 150, YEL, 0.5 * hot * a)
    rr(c, CX - 62, YT - 62, 124, 124, 20); fill(c, "#E2E8F0", a); c.fill_preserve()
    c.set_line_width(5); fill(c, YEL if hot > 0.5 else "#94A3B8", a); c.stroke()
    for x in (-22, 22):
        rr(c, CX + x - 6, YT - 34, 12, 34, 4); fill(c, "#1E293B", a); c.fill()
    c.arc(CX, YT + 26, 11, 0, 2 * math.pi); c.fill()


def bolt(c, x, y, s, col, a):
    if a <= 0: return
    c.save(); c.translate(x, y); safe_scale(c, s, s)
    c.move_to(10, -50); c.line_to(-26, 8); c.line_to(-4, 8); c.line_to(-12, 50); c.line_to(26, -10); c.line_to(4, -10); c.close_path()
    fill(c, col, a); c.fill_preserve(); fill(c, "#020617", a * .8); c.set_line_width(4); c.stroke(); c.restore()


def glass_path(c):
    c.new_path()
    c.move_to(CX - 88, NECK); c.curve_to(CX - 160, 980, CX - 165, 790, CX, TOP)
    c.curve_to(CX + 165, 790, CX + 160, 980, CX + 88, NECK); c.close_path()


def big_bulb(c, t, a, lit, broken, gap_t, sh_a, sh_glow, burnt, carry):
    if lit > 0: glow(c, CX, 840, 300, AMBER, 0.5 * lit * a)
    glass_path(c); fill(c, "#1E293B", 0.78 * a); c.fill()
    if lit > 0: glass_path(c); fill(c, AMBER, 0.2 * lit * a); c.fill()
    if broken > 0 and lit <= 0:
        glass_path(c); fill(c, "#020617", 0.25 * a * broken); c.fill()
    # posts
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_width(10); fill(c, METAL, a)
    for x in (PL_, PR_):
        c.move_to(x, NECK + 10); c.line_to(x, FIL_Y); c.stroke()
    # glass bead holding the posts
    rr(c, PL_ - 24, BEAD_Y, PR_ - PL_ + 48, 34, 16); fill(c, "#64748B", a); c.fill()
    # filament: coil arching between the post tips
    N = 120; pts = []
    for k in range(N + 1):
        f = k / N
        bx = lerp(PL_, PR_, f); by = FIL_Y - 46 * math.sin(math.pi * f)
        pts.append((bx + 6 * math.cos(f * 70), by + 11 * math.sin(f * 70) * min(1, f * 8, (1 - f) * 8)))
    g = 0.16 * eout(pr(t, gap_t, 0.25)) if broken > 0 else 0.0
    for lo, hi, sg in ((0, 0.5 - g, 1), (0.5 + g, 1, -1)):
        seg = pts[int(lo * N):int(hi * N) + 1]
        dr = 20 * g / 0.16
        def sh(p, f): return (p[0], p[1] + dr * f ** 2)
        c.set_line_width(6); fill(c, YEL if lit > 0.3 else "#94A3B8", a)
        for j, p in enumerate(seg):
            f = j / len(seg) if sg == 1 else 1 - j / len(seg)
            (c.move_to if j == 0 else c.line_to)(*sh(p, f))
        c.stroke()
    if lit > 0: glow(c, CX, FIL_Y - 34, 120, "#FFF7ED", 0.75 * lit * a)
    # shunt: bare wire wrapped round both posts, with an insulating sleeve that burns away
    if sh_a > 0:
        aa = a * sh_a
        if sh_glow > 0: glow(c, CX, SH_Y, 150, CYAN, 0.55 * sh_glow * a)
        def wire(w, col, al):
            c.set_line_width(w); fill(c, col, al)
            for x in (PL_, PR_):
                for j in range(4):
                    yy = SH_Y - 24 + j * 16
                    c.move_to(x - 14, yy + 5); c.line_to(x + 14, yy - 5)
                c.stroke()
            c.move_to(PL_ + 12, SH_Y); c.line_to(PR_ - 12, SH_Y); c.stroke()
        if burnt < 1:
            wire(17, AMBER, aa * (1 - burnt))
        wire(7, lerp_col("#B45309", CYAN, max(carry, burnt)), aa)
    c.set_line_cap(cairo.LINE_CAP_BUTT)
    # glass outline and highlight
    glass_path(c); c.set_line_width(6); fill(c, WHITE if lit > .4 else "#94A3B8", 0.85 * a); c.stroke()
    c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND); fill(c, WHITE, 0.28 * a)
    c.move_to(CX - 108, 930); c.curve_to(CX - 112, 850, CX - 88, 780, CX - 52, 728); c.stroke(); c.set_line_cap(cairo.LINE_CAP_BUTT)
    # socket
    c.move_to(CX - 100, NECK - 6); c.line_to(CX + 100, NECK - 6); c.line_to(CX + 84, 1235); c.line_to(CX - 84, 1235); c.close_path()
    fill(c, WIRE, a); c.fill()
    rr(c, CX - 112, NECK - 16, 224, 32, 12); fill(c, "#16A34A", a); c.fill()


def draw(c, t):
    A = 1 - cta_amount(t)
    tb, tk = wt("row", "break"), wt("row", "kill")
    sn, cls = wt("volt", "snaps"), wt("burn", "closes")
    die = wt("loop", "dies") - 0.05
    back_ = ease(pr(t, wt("loop", "another") - 0.1, 0.4))      # drift back to the first frame

    # ---- circuit state ----
    if t < S("row"): broken, gap_t, others = 1, -1, 1.0
    elif t < S("shunt"):
        broken, gap_t = (1, tb) if t >= tb else (0, 0)
        others = 1 - pr(t, tb + 0.12, 0.15)
    elif t < S("burn"):
        broken, gap_t = (1, sn) if t >= sn else (0, 0)
        others = ease(pr(t, S("shunt"), 0.3)) if t < sn else 1 - pr(t, sn + 0.05, 0.12)
    else:
        broken, gap_t = 1, -1
        others = pr(t, cls, 0.12) * (0.75 + 0.25 * math.sin(t * 60) if t < cls + 0.35 else 1)
    lit_big = 0 if broken else (ease(pr(t, S("row"), 0.25)) if t < S("shunt") else ease(pr(t, S("shunt"), 0.3)))
    burnt = ease(pr(t, wt("burn", "burns") + 0.1, wt("burn", "so") - wt("burn", "burns") - 0.1))
    if t < S("row"): burnt = 1
    hot = ease(pr(t, wt("loop", "run") - 0.2, 0.5)) * (1 - 0.8 * back_)
    carry = pr(t, cls, 0.15)
    sh_a = 0.35 if t < S("row") else 0.0
    if t >= S("row"): sh_a = 0.35 * (1 - ease(pr(t, S("row"), 0.3))) + ease(pr(t, wt("shunt", "hides"), 0.5))
    sh_a *= 1 - 0.65 * back_
    sh_g = max(win(t, wt("shunt", "tiny"), wt("shunt", "wrapped")), carry * (1 - back_))

    # ---- titles ----
    hook_title(c, t, "ONE BULB DIES.", "WHY DO THE REST GLOW?", S("row"))
    if back_ > 0:
        text(c, "ONE BULB DIES.", 540, 250, 74, WHITE, "black", a=A * back_)
        text(c, "WHY DO THE REST GLOW?", 540, 345, 66, YEL, "black", a=A * back_)

    # ---- wire loop ----
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    for pts in (LEFT[:4], RIGHT[2:]):
        c.set_line_width(16); fill(c, WIRE_D, A); poly(c, pts); c.stroke()
        c.set_line_width(8); fill(c, WIRE, A); poly(c, pts); c.stroke()
    c.set_line_join(cairo.LINE_JOIN_MITER)

    path = SHU if (t >= S("burn") or t < S("row")) else FIL
    T = plen(path)
    flow = others * (1 - back_) if t > S("row") else 0.0

    def dots(a):
        n = 34
        for k in range(n):
            x, y = at(path, (k * T / n + t * 260) % T)
            if math.hypot(x - CX, y - YT) < 62: continue
            c.arc(x, y, 7 + 2 * hot, 0, 2 * math.pi); fill(c, HOT if hot > .5 else YEL, a); c.fill()

    # ---- bulbs ----
    for i, (x, y, ang) in enumerate(SMALL):
        tw_ = 0.85 + 0.15 * math.sin(t * 3 + i * 1.7)
        lv = others * tw_ * (1 + 0.5 * hot)
        dead = 0.0
        if i == VICTIM and t > die - 0.8:
            dead = 1.0 if t >= die else (0.6 if math.sin(t * 45) > 0.2 else 0.0)
        # wire highlight "like beads on a string": bulbs pop one after another
        ph = pr(t, wt("row", "beads") - 0.2 + i * 0.07, 0.3)
        s_ = 1 + 0.28 * math.sin(math.pi * ph)
        c.save(); c.translate(x, y); safe_scale(c, s_, s_); c.translate(-x, -y)
        small_bulb(c, x, y, ang, COLS[i % 6], lv, A, t, i, dead)
        c.restore()
        if hot > 0 and not dead:
            dx, dy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            glow(c, x + dx * 66, y + dy * 66, 105 + 10 * math.sin(t * 8 + i), HOT, 0.45 * hot * A)
    big_bulb(c, t, A, lit_big, broken, gap_t, sh_a, sh_g, burnt, carry if t > S("row") else 0)
    if flow > 0: dots(A * min(1, flow))
    fv = win(t, wt("volt", "outlet's"), S("burn") + 0.3)
    outlet(c, A, fv, t)

    # ---- hook: dead bulb marker, others fine ----
    hk = max(1 - ease(pr(t, S("row") - 0.1, 0.3)) if t < S("row") + .3 else 0, back_)
    if hk > 0:
        p = 1 + 0.05 * math.sin(t * 5)
        cross(c, CX, 905, 130 * p, RED, a=A * hk, lw=24)
        pill(c, "DEAD", CX, 1160, 44, DARK, RED, a=A * hk, outline=RED, pad=24)
        ck = pr(t, wt("hook", "rest") - 0.1, 0.35) * (1 - ease(pr(t, S("row") - 0.1, 0.3)))
        if ck > 0 and t < S("row") + 0.3:
            pill(c, "STILL LIT?", CX, 1320, 40, DARK, GREEN, a=A * ease(ck), sc=back(ck), outline=GREEN, pad=24)

    # ---- row: one shared wire ----
    sw = win(t, wt("row", "share"), tb)
    if sw > 0:
        f = pr(t, wt("row", "share") - 0.1, tb - wt("row", "share"))
        x, y = at(path, f * T); glow(c, x, y, 110, YEL, 0.9 * sw * A)
    bk = win(t, tb, S("shunt") + 0.1)
    if bk > 0:
        r = pr(t, tb, 0.4)
        c.arc(CX, FIL_Y - 30, 30 + 90 * eout(r), 0, 2 * math.pi); c.set_line_width(8); fill(c, RED, A * (1 - r)); c.stroke()
        c.arc(CX, FIL_Y - 30, 62, 0, 2 * math.pi); c.set_line_width(6); fill(c, RED, A * bk); c.stroke()

    # ---- shunt: name the parts ----
    fl = win(t, wt("shunt", "filament"), wt("shunt", "backup"))
    if fl > 0: pill(c, "FILAMENT", CX, 690, 30, DARK, YEL, a=A * fl, outline=YEL, pad=18)
    si = win(t, wt("shunt", "backup"), sn)
    if si > 0:
        pill(c, "BACKUP WIRE", CX, 865, 30, DARK, CYAN, a=A * si, outline=CYAN, pad=18, sc=back(pr(t, wt("shunt", "backup") - .15, .35)))
    sl = win(t, wt("shunt", "wrapped"), sn)
    if sl > 0:
        p = 0.5 + 0.5 * math.sin(t * 7)
        glow(c, CX, SH_Y, 110, AMBER, 0.45 * sl * p * A)
        pill(c, "INSULATION", CX, 980, 30, DARK, AMBER, a=A * sl, outline=AMBER, pad=18, sc=back(pr(t, wt("shunt", "wrapped") - .15, .35)))

    # ---- volt: filament snaps, all the voltage piles onto one bulb ----
    r = pr(t, sn, 0.5)
    if 0 < r < 1:
        glow(c, CX, FIL_Y - 30, 190, WHITE, 0.9 * (1 - r) * A)
        for k in range(9):
            an = k * 0.7; d = 30 + 130 * eout(r)
            c.arc(CX + math.cos(an) * d, FIL_Y - 30 + math.sin(an) * d, 7 * (1 - r) + 1, 0, 2 * math.pi); fill(c, YEL, A); c.fill()
    if fv > 0:
        # energy rushes down both wires from the outlet to the dead bulb
        half = plen(LEFT)
        f0 = pr(t, wt("volt", "outlet's") - 0.1, wt("volt", "lands") - wt("volt", "outlet's") + 0.1)
        for side in (LEFT, RIGHT[::-1]):
            for k in range(7):
                d = (f0 * 1.1 - k * 0.035) * half
                if 0 < d < half:
                    x, y = at(side, d); glow(c, x, y, 70, YEL, 0.75 * A * fv)
                    c.arc(x, y, 9, 0, 2 * math.pi); fill(c, WHITE, A * fv); c.fill()
        ld = win(t, wt("volt", "lands"), wt("burn", "so"))
        if ld > 0:
            j = 1 + 0.1 * math.sin(t * 22)
            glow(c, PL_, 890, 150, YEL, 0.5 * ld * A); glow(c, PR_, 890, 150, YEL, 0.5 * ld * A)
            bolt(c, 340, 905, 1.5 * j, YEL, A * ld); bolt(c, 740, 905, 1.5 * j, YEL, A * ld)

    # ---- burn: insulation goes, shunt takes over ----
    bn = win(t, wt("burn", "burns"), wt("burn", "so") + 0.1)
    if bn > 0:
        glow(c, CX, SH_Y, 170, HOT, (0.7 + 0.2 * math.sin(t * 30)) * bn * A)
        for k in range(16):
            f = (t * 1.6 + k * 0.618) % 1
            x0 = lerp(PL_ - 10, PR_ + 10, (k * 0.37) % 1)
            c.arc(x0 + 34 * math.sin(k * 5.1) * f, SH_Y - 130 * f + 60 * f * f, 8 * (1 - f) + 1, 0, 2 * math.pi)
            fill(c, (YEL, HOT, RED)[k % 3], A * bn * (1 - f)); c.fill()
    r = pr(t, cls, 0.6)
    if 0 < r < 1:
        c.arc(CX, SH_Y, 40 + 420 * eout(r), 0, 2 * math.pi); c.set_line_width(10); fill(c, CYAN, A * (1 - r) * .8); c.stroke()
    by = win(t, wt("burn", "backup"), S("loop") + 0.2)
    if by > 0:
        pill(c, "DETOUR", CX, 985, 32, DARK, CYAN, a=A * by, outline=CYAN, pad=20, sc=back(pr(t, wt("burn", "backup") - .15, .35)))

    # ---- last: another one goes ----
    if t >= die:
        x, y, ang = SMALL[VICTIM]
        dx = math.cos(math.radians(ang)) * 62
        r = pr(t, die, 0.4)
        c.arc(x + dx, y, 30 + 80 * eout(r), 0, 2 * math.pi); c.set_line_width(8); fill(c, RED, A * (1 - r)); c.stroke()
        cross(c, x + dx, y, 62, RED, a=A * ease(pr(t, die, 0.15)), lw=13)

    # ---- pills ----
    def PL(lab, lid, w, until, col, y=1320, size=36, nth=0):
        p = pr(t, wt(lid, w, nth) - 0.2, 0.4)
        pill(c, lab, 540, y, size, DARK, col, a=A * ease(p) * (1 - ease(pr(t, until - 0.3, 0.3))), sc=back(p), pad=24, outline=col)

    PL("SAME WIRE, EVERY BULB", "row", "share", tb, GREEN)
    PL("ONE BREAK...", "row", "break", tk + 0.1, RED)
    PL("...ALL DARK", "row", "kill", S("shunt") + 0.1, RED)
    PL("INSIDE EVERY BULB", "shunt", "each", wt("shunt", "wrapped"), CYAN)
    PL("NOT CONNECTED YET", "shunt", "wrapped", S("volt") + 0.2, AMBER)
    PL("SNAP!", "volt", "snaps", wt("volt", "full"), RED)
    PL("FULL VOLTAGE, ONE BULB", "volt", "full", S("burn") + 0.2, YEL)
    PL("INSULATION BURNS OFF", "burn", "burns", wt("burn", "backup"), HOT)
    PL("CIRCUIT CLOSED", "burn", "closes", S("loop") + 0.3, GREEN)
    PL("MORE VOLTAGE EACH", "loop", "dead", wt("loop", "run"), AMBER)
    PL("RUNNING HOTTER", "loop", "run", wt("loop", "dies"), HOT)

    for lid, lab, col in (("row", "ONE BIG LOOP", GREEN), ("shunt", "THE HIDDEN PART", CYAN), ("volt", "THE SNAP", RED),
                          ("burn", "THE RESCUE", CYAN)):
        scene_label(c, t, lid, lab, col)
    a_ = ease(pr(t, S("loop"), 0.35)) * (1 - ease(pr(t, wt("loop", "another") - 0.3, 0.3)))
    if a_ > 0:
        pill(c, "THE CATCH", 540, 200, 38, DARK, HOT, a=A * a_, pad=30, outline=HOT)


def SFX():
    return [(wt("hook", "dies") - 0.1, "warn"), (wt("hook", "rest") - 0.1, "blip"),
            (wt("row", "share") - 0.1, "ping"), (wt("row", "beads") - 0.1, "rise"), (wt("row", "break"), "pop"), (wt("row", "kill"), "warn"),
            (wt("shunt", "filament") - 0.1, "blip"), (wt("shunt", "backup") - 0.1, "wake"), (wt("shunt", "wrapped") - 0.1, "pop"),
            (wt("volt", "snaps"), "warn"), (wt("volt", "outlet's") - 0.1, "rise"), (wt("volt", "lands"), "rumble"),
            (wt("burn", "burns"), "low"), (wt("burn", "backup") - 0.1, "blip"), (wt("burn", "closes"), "success"),
            (wt("loop", "dead") - 0.1, "blip"), (wt("loop", "run") - 0.1, "rise"), (wt("loop", "dies"), "low")]
