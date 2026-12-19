"""Episode 45: Your bathroom outlet has two buttons. What is it watching? (A GFCI compares the current going out on
the hot wire with the current coming back on the neutral. Both wires pass through a magnetic ring; equal and
opposite currents make fields that cancel. If some current leaks out through water or a person, the fields no
longer cancel, a sensing coil picks up the imbalance and a trip coil opens the contacts. OSHA: trips at about
5 mA difference, in as little as 1/40 s.)"""
from hm.core import *
from hm.props import *
import hm.core as core

DARK = "#0F172A"
PLATE = "#E5E7EB"
PLATE_D = "#9CA3AF"
FACE = "#F3F4F6"
FERR = "#64748B"
FERR_BACK = "#475569"
HOT = AMBER
NEU = CYAN

# circuit layout (scene B)
OX, OY = 170, 820          # small outlet
HY, NY = 760, 880          # hot / neutral wire y
RX, RY = 470, 820          # ring centre
SWX = 340                  # trip switch on the hot wire
DX0 = 720                  # dryer left edge (wires end here)
BIG = (540, 860)           # big outlet centre (scene A)


def win(t, a0, a1, d=0.3):
    return ease(pr(t, a0 - 0.15, d)) * (1 - ease(pr(t, a1 - 0.15, d)))


def sc_in(t, t0):
    return back(pr(t, t0 - 0.15, 0.35))


# ---------------- props ----------------
def receptacle(c, x, y, s, a):
    rr(c, x - 115 * s, y - 85 * s, 230 * s, 170 * s, 60 * s); fill(c, FACE, a); c.fill_preserve()
    c.set_line_width(4 * s); fill(c, PLATE_D, a); c.stroke()
    for dx, h in ((-48, 62), (48, 50)):
        rr(c, x + dx * s - 9 * s, y - 52 * s, 18 * s, h * s, 4 * s); fill(c, "#1F2937", a); c.fill()
    c.move_to(x - 16 * s, y + 52 * s); c.line_to(x - 16 * s, y + 36 * s)
    c.arc(x, y + 36 * s, 16 * s, math.pi, 0); c.line_to(x + 16 * s, y + 52 * s); c.close_path()
    fill(c, "#1F2937", a); c.fill()


def outlet(c, x, y, s, a, t, test_hi=0.0, reset_hi=0.0, reset_out=0.0, led=1.0):
    """GFCI outlet face plate. reset_out 0..1 pops the RESET button out (tripped)."""
    if a <= 0: return
    c.save()
    glow(c, x, y, 420 * s, "#FFFFFF", 0.06 * a)
    rr(c, x - 185 * s, y - 320 * s, 370 * s, 640 * s, 34 * s); fill(c, PLATE, a); c.fill_preserve()
    c.set_line_width(6 * s); fill(c, PLATE_D, a); c.stroke()
    receptacle(c, x, y - 190 * s, s, a)
    receptacle(c, x, y + 190 * s, s, a)
    # buttons
    for k, (lab, col, hi) in enumerate((("TEST", "#111827", test_hi), ("RESET", "#111827", reset_hi))):
        bx = x + (-70 if k == 0 else 70) * s
        by = y
        if hi > 0: glow(c, bx, by, 120 * s, YEL, 0.75 * hi * a)
        pop = (reset_out * 8 * s) if k == 1 else 0
        rr(c, bx - 58 * s, by - 34 * s + 6 * s, 116 * s, 68 * s, 14 * s); fill(c, "#6B7280", a); c.fill()
        rr(c, bx - 58 * s, by - 34 * s - pop, 116 * s, 68 * s, 14 * s)
        fill(c, "#DC2626" if k == 0 else "#F9FAFB", a); c.fill_preserve()
        c.set_line_width(4 * s); fill(c, YEL if hi > 0.3 else "#6B7280", a); c.stroke()
        text(c, lab, bx, by + 11 * s - pop, 30 * s, WHITE if k == 0 else col, "black", a=a)
    # status LED
    c.arc(x, y + 60 * s, 8 * s, 0, 2 * math.pi); fill(c, lerp_col(RED, GREEN, led), a); c.fill()
    glow(c, x, y + 60 * s, 24 * s, GREEN if led > 0.5 else RED, 0.6 * a)
    c.restore()


def dryer(c, a, t, on):
    if a <= 0: return
    # motor housing + barrel + handle (side view), pointing right
    rr(c, 800, 980, 70, 150, 26); fill(c, "#7C3AED", a); c.fill()            # handle
    rr(c, DX0, 690, 150, 260, 60); fill(c, "#8B5CF6", a); c.fill()          # housing
    rr(c, 840, 740, 190, 120, 30); fill(c, "#8B5CF6", a); c.fill()          # barrel
    rr(c, 1010, 730, 34, 140, 12); fill(c, "#6D28D9", a); c.fill()          # nozzle
    c.arc(DX0 + 70, 820, 46, 0, 2 * math.pi); fill(c, "#4C1D95", a); c.fill()
    c.save(); c.translate(DX0 + 70, 820); c.rotate(t * 18 * on)
    for k in range(4):
        c.rotate(math.pi / 2); rr(c, -7, -40, 14, 34, 5); fill(c, "#C4B5FD", a); c.fill()
    c.restore()
    if on > 0:   # warm air
        for k in range(3):
            f = (t * 1.8 + k / 3) % 1
            c.set_line_width(6); fill(c, "#FDBA74", a * on * (1 - f) * 0.8)
            y = 770 + k * 30
            c.move_to(1050 + 30 * f, y); c.curve_to(1060 + 30 * f, y - 10, 1066 + 30 * f, y + 10, 1078 + 30 * f, y); c.stroke()


def person(c, x, y, a, t, zap):
    """simple figure reaching up to the dryer; zap 0..1 shows current through them"""
    if a <= 0: return
    col = lerp_col("#E2E8F0", RED, zap)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    if zap > 0: glow(c, x, y + 120, 200, RED, 0.35 * zap * a)
    c.arc(x, y, 40, 0, 2 * math.pi); fill(c, col, a); c.fill()
    c.set_line_width(22); fill(c, col, a)
    c.move_to(x, y + 45); c.line_to(x, y + 190); c.stroke()                     # body
    c.move_to(x, y + 70); c.line_to(x - 60, y + 20); c.line_to(x - 85, y - 40); c.stroke()   # arm up to dryer
    c.move_to(x, y + 70); c.line_to(x + 50, y + 150); c.stroke()
    c.move_to(x, y + 190); c.line_to(x - 40, y + 290); c.stroke()
    c.move_to(x, y + 190); c.line_to(x + 40, y + 290); c.stroke()


def ground_sym(c, x, y, a, col):
    c.set_line_width(7); fill(c, col, a)
    for k, w in enumerate((70, 46, 22)):
        c.move_to(x - w / 2, y + k * 16); c.line_to(x + w / 2, y + k * 16); c.stroke()


def ring_half(c, front, a, hot=0.0):
    """ferrite ring around both wires, seen at an angle; drawn in two halves for depth"""
    if a <= 0: return
    col = lerp_col(FERR, RED, hot)
    c.save(); c.translate(RX, RY); safe_scale(c, 0.42, 1)
    c.set_line_width(46)
    if front: c.arc(0, 0, 130, -math.pi / 2, math.pi / 2)
    else: c.arc(0, 0, 130, math.pi / 2, 3 * math.pi / 2)
    fill(c, col if front else lerp_col(FERR_BACK, "#7F1D1D", hot), a); c.stroke()
    c.restore()


def wire(c, x0, x1, y, col, a, lw=16):
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(lw + 8); fill(c, "#0B1220", a)
    c.move_to(x0, y); c.line_to(x1, y); c.stroke()
    c.set_line_width(lw); fill(c, col, a); c.move_to(x0, y); c.line_to(x1, y); c.stroke()


def dots(c, x0, x1, y, col, a, phase, direction, skip=0):
    """current as moving dots; skip>0 drops every skip-th dot (less current)"""
    if a <= 0: return
    gap = 62
    n = int((x1 - x0) / gap) + 2
    for k in range(n):
        if skip and k % skip == 0: continue
        d = (phase + k * gap) % (x1 - x0)
        x = x0 + d if direction > 0 else x1 - d
        glow(c, x, y, 20, col, 0.7 * a)
        c.arc(x, y, 7, 0, 2 * math.pi); fill(c, "#FFFFFF", a); c.fill()


def bar_pair(c, t, a, back_frac, y0=1110):
    if a <= 0: return
    x0, w = 90, 470
    for k, (lab, col, f) in enumerate((("OUT", HOT, 1.0), ("BACK", NEU, back_frac))):
        y = y0 + k * 80
        text(c, lab, x0, y + 16, 34, col, "black", align="left", a=a)
        rr(c, x0 + 120, y - 22, w - 120, 44, 22); fill(c, "#1E293B", a); c.fill()
        rr(c, x0 + 120, y - 22, max(44, (w - 120) * f), 44, 22); fill(c, col, a); c.fill()


def switch(c, a, open_):
    """contact in the hot wire next to the outlet"""
    if a <= 0: return
    x0, x1 = SWX - 40, SWX + 40
    c.arc(x0, HY, 10, 0, 2 * math.pi); fill(c, WHITE, a); c.fill()
    c.arc(x1, HY, 10, 0, 2 * math.pi); fill(c, WHITE, a); c.fill()
    ang = -0.75 * open_
    c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND); fill(c, RED if open_ > 0.5 else WHITE, a)
    c.move_to(x0, HY); c.line_to(x0 + 80 * math.cos(ang), HY + 80 * math.sin(ang)); c.stroke()


def trip_coil(c, a, t, on):
    if a <= 0: return
    x, y = SWX, 610
    if on > 0: glow(c, x, y, 90, RED, 0.7 * on * a)
    rr(c, x - 46, y - 30, 92, 60, 12); fill(c, "#334155", a); c.fill()
    c.set_line_width(6); fill(c, lerp_col(COPPER_, RED, on), a)
    for k in range(5):
        xx = x - 34 + k * 17
        c.move_to(xx, y - 26); c.line_to(xx, y + 26); c.stroke()
    # plunger to the switch
    c.set_line_width(6); fill(c, PLATE_D, a)
    c.move_to(x, y + 30); c.line_to(x, HY - 40 - 20 * on); c.stroke()


COPPER_ = "#F59E0B"


def field_ring(c, x, y, r, col, a, t, direction):
    """circular field line with arrowheads rotating around a wire cross-section"""
    if a <= 0: return
    c.set_line_width(6); fill(c, col, a * 0.85)
    c.set_dash([26, 16], -direction * t * 80); c.arc(x, y, r, 0, 2 * math.pi); c.stroke(); c.set_dash([])
    for k in range(3):
        an = direction * t * 1.6 + k * 2 * math.pi / 3
        px, py = x + math.cos(an) * r, y + math.sin(an) * r
        tx, ty = -math.sin(an) * direction, math.cos(an) * direction
        nx, ny = math.cos(an), math.sin(an)
        c.move_to(px + tx * 18, py + ty * 18)
        c.line_to(px - tx * 8 + nx * 12, py - ty * 8 + ny * 12)
        c.line_to(px - tx * 8 - nx * 12, py - ty * 8 - ny * 12); c.close_path()
        fill(c, col, a); c.fill()


def closeup(c, t, a, imb):
    """ring cross-section with both wires through it. imb 0..1: neutral field weaker"""
    if a <= 0: return
    cx, cy = 540, 800
    c.arc(cx, cy, 330, 0, 2 * math.pi); fill(c, "#0B1426", 0.97 * a); c.fill()
    c.arc(cx, cy, 300, 0, 2 * math.pi); c.set_line_width(56); fill(c, FERR, a); c.stroke()
    c.arc(cx, cy, 300, 0, 2 * math.pi); c.set_line_width(3); fill(c, "#94A3B8", 0.5 * a); c.stroke()
    hx, nx_ = cx - 85, cx + 85
    fa = ease(pr(t, wt("ring", "fields") - 0.1, 0.35))
    for k in range(2):
        field_ring(c, hx, cy, 80 + k * 50, HOT, a * fa, t, 1)
        field_ring(c, nx_, cy, 80 + k * 50, NEU, a * fa * (1 - 0.6 * imb), t, -1)
    # wire cross-sections: out of the screen (dot) vs into it (cross)
    for x, col, sym in ((hx, HOT, 0), (nx_, NEU, 1)):
        glow(c, x, cy, 80, col, 0.5 * a)
        c.arc(x, cy, 46, 0, 2 * math.pi); fill(c, "#0B1220", a); c.fill_preserve()
        c.set_line_width(10); fill(c, col, a); c.stroke()
        if sym == 0:
            c.arc(x, cy, 12, 0, 2 * math.pi); fill(c, col, a); c.fill()
        else:
            cross(c, x, cy, 36, col, a=a, lw=8)
    text(c, "OUT", hx, cy + 105, 30, HOT, "black", a=a * (1 - fa * 0.0))
    text(c, "BACK", nx_, cy + 105, 30, NEU, "black", a=a)


def meter(c, t, a, level, y=1225):
    """what the ring 'feels': a needle meter"""
    if a <= 0: return
    cx = 540
    rr(c, cx - 230, y - 70, 460, 120, 26); fill(c, DARK, 0.95 * a); c.fill_preserve()
    c.set_line_width(4); fill(c, "#334155", a); c.stroke()
    rr(c, cx - 200, y - 14, 400, 28, 14); fill(c, "#1E293B", a); c.fill()
    w = 400 * level
    if w > 4:
        rr(c, cx - 200, y - 14, max(28, w), 28, 14); fill(c, RED, a); c.fill()
    text(c, "RING FEELS", cx, y - 30, 26, MUTED, "xbold", a=a)


# ---------------- frame ----------------
def draw(c, t):
    A = 1 - cta_amount(t)
    T = core.TOTAL

    t_trip = wt("trip", "snaps")
    t_loop = S("loop")

    # ===== scene A: the big outlet (hook + loop) =====
    aA = max(1 - ease(pr(t, S("flow") - 0.15, 0.35)), ease(pr(t, t_loop - 0.1, 0.4)))
    if aA > 0:
        btn = win(t, wt("hook", "two"), wt("hook", "so"))
        tst = btn * (0.6 + 0.4 * math.sin(t * 10))
        rst = btn * (0.6 + 0.4 * math.sin(t * 10 + 1.5))
        bx, by = BIG
        bob = 1 + 0.012 * math.sin(t * 2.2)
        outlet(c, bx, by, 1.0 * bob, A * aA, t, tst, rst)
        if btn > 0:
            pill(c, "TEST", bx - 290, by - 10, 32, DARK, RED, a=A * btn, outline=RED, pad=18, sc=sc_in(t, wt("hook", "two")))
            pill(c, "RESET", bx + 300, by - 10, 32, DARK, WHITE, a=A * btn, outline=WHITE, pad=18, sc=sc_in(t, wt("hook", "two") + 0.1))
        # "what is it watching?" eye that scans
        ey = win(t, wt("hook", "watching") - 0.1, S("flow") + 0.05)
        if ey > 0 and t < S("flow") + 0.5:
            ex, eyy = bx, by + 470
            c.save(); c.translate(ex, eyy); safe_scale(c, sc_in(t, wt("hook", "watching") - 0.1), sc_in(t, wt("hook", "watching") - 0.1))
            c.move_to(-90, 0); c.curve_to(-40, -60, 40, -60, 90, 0); c.curve_to(40, 60, -40, 60, -90, 0); c.close_path()
            fill(c, DARK, A * ey); c.fill_preserve(); c.set_line_width(7); fill(c, YEL, A * ey); c.stroke()
            px = 30 * math.sin(t * 5)
            c.arc(px, 0, 24, 0, 2 * math.pi); fill(c, YEL, A * ey); c.fill()
            c.restore()

    # ===== scene B: the circuit =====
    aB = max(win(t, S("flow"), wt("ring", "ring")), win(t, S("leak"), t_loop + 0.05))
    swo = ease(pr(t, t_trip - 0.05, 0.12))                # switch open
    if aB > 0:
        a = A * aB
        leak = ease(pr(t, wt("leak", "sneaks") - 0.1, 0.4)) * (1 - swo)
        hot_ring = ease(pr(t, wt("trip", "milliamps") - 0.2, 0.3)) * (1 - ease(pr(t, t_loop - 0.4, 0.3)))
        flow = 1 - swo
        ring_half(c, False, a, hot_ring)
        # wires
        wire(c, OX + 90, SWX - 40, HY, HOT, a)
        wire(c, SWX + 40, DX0 + 20, HY, HOT, a)
        wire(c, OX + 90, DX0 + 20, NY, NEU, a)
        switch(c, a, swo)
        phase = 170 * min(t, t_trip) if True else 0
        dots(c, SWX + 50, DX0, HY, HOT, a * flow, phase, 1)
        dots(c, OX + 100, SWX - 50, HY, HOT, a * flow, phase, 1)
        dots(c, OX + 100, DX0, NY, NEU, a * flow, phase, -1, skip=3 if leak > 0.5 else 0)
        ring_half(c, True, a, hot_ring)
        outlet(c, OX, OY, 0.42, a, t, reset_out=swo, led=1 - swo)
        dryer(c, a, t, flow)

        # labels for the wires
        lw_ = win(t, wt("flow", "out") - 0.1, S("ring") + 0.05)
        pill(c, "OUT", 560, HY - 70, 30, DARK, HOT, a=A * min(aB, lw_), outline=HOT, pad=18, sc=sc_in(t, wt("flow", "out")))
        lb_ = win(t, wt("flow", "back") - 0.1, S("ring") + 0.05)
        pill(c, "BACK", 560, NY + 70, 30, DARK, NEU, a=A * min(aB, lb_), outline=NEU, pad=18, sc=sc_in(t, wt("flow", "back")))

        # equal bars (flow) / unequal (leak)
        bars_a = max(win(t, wt("flow", "normally") - 0.1, S("ring") + 0.05), win(t, wt("leak", "less") - 0.2, wt("trip", "five")))
        bf = 1 - 0.28 * ease(pr(t, wt("leak", "less") - 0.1, 0.5))
        bar_pair(c, t, A * bars_a, bf)
        eq = win(t, wt("flow", "exact"), S("ring") + 0.05)
        if eq > 0:
            pill(c, "EXACTLY EQUAL", 315, 1300, 32, DARK, GREEN, a=A * eq, outline=GREEN, pad=20, sc=sc_in(t, wt("flow", "exact")))
            check(c, 1, 1, 1, GREEN, a=0)
        ls = win(t, wt("leak", "less"), wt("trip", "five"))
        if ls > 0:
            pill(c, "LESS COMES BACK", 315, 1300, 32, DARK, RED, a=A * ls, outline=RED, pad=20, sc=sc_in(t, wt("leak", "less")))

        # leak: water drop + person
        lk = win(t, wt("leak", "sneaks") - 0.1, t_loop + 0.05)
        if lk > 0:
            # water drop on the dryer
            wd = win(t, wt("leak", "water") - 0.1, t_loop + 0.05)
            if wd > 0:
                s_ = sc_in(t, wt("leak", "water"))
                c.save(); c.translate(760, 650); safe_scale(c, s_, s_)
                c.move_to(0, -46); c.curve_to(30, -6, 34, 10, 34, 20); c.arc(0, 20, 34, 0, math.pi)
                c.curve_to(-34, 10, -30, -6, 0, -46); fill(c, "#38BDF8", A * wd); c.fill()
                c.restore()
                pill(c, "WATER", 640, 610, 28, DARK, "#38BDF8", a=A * win(t, wt("leak", "water"), wt("leak", "or") + 0.3), outline="#38BDF8", pad=16)
            yo = win(t, wt("leak", "you") - 0.15, t_loop + 0.05)
            zap = yo * (1 - swo)
            person(c, 960, 1010, A * yo, t, zap)
            if yo > 0:
                ground_sym(c, 960, 1320, A * yo, RED if zap > 0.3 else MUTED)
                pill(c, "YOU", 960, 1400 - 30, 30, DARK, RED, a=A * win(t, wt("leak", "you"), wt("leak", "less")), outline=RED, pad=16) if False else None
                # red leak dots: dryer -> hand -> feet -> ground
                if zap > 0.05:
                    path = [(DX0 + 120, 940), (875, 970), (900, 1030), (960, 1080), (960, 1200), (960, 1300)]
                    segs = [math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(path, path[1:])]
                    tot = sum(segs)
                    for k in range(6):
                        d = (t * 200 + k * tot / 6) % tot
                        for (p, q), sl in zip(zip(path, path[1:]), segs):
                            if d <= sl:
                                x, y = lp(p, q, d / sl)
                                glow(c, x, y, 24, RED, 0.8 * A * zap)
                                c.arc(x, y, 8, 0, 2 * math.pi); fill(c, "#FFFFFF", A * zap); c.fill()
                                break
                            d -= sl
            sn = win(t, wt("leak", "sneaks"), wt("leak", "water"))
            if sn > 0: pill(c, "LEAK!", 900, 600, 34, DARK, RED, a=A * sn, outline=RED, pad=20, sc=sc_in(t, wt("leak", "sneaks")))

        # trip: 5 mA, coil, switch, 1/40 s
        if t > S("trip") - 0.3:
            ma = win(t, wt("trip", "five"), wt("trip", "coil"))
            if ma > 0:
                pill(c, "JUST 5 mA MISSING", 540, 1160, 40, DARK, RED, a=A * ma, outline=RED, pad=26, sc=sc_in(t, wt("trip", "five")))
            co = win(t, wt("trip", "coil") - 0.1, t_loop + 0.05)
            on = ease(pr(t, wt("trip", "coil"), 0.3)) * (1 - ease(pr(t, t_trip + 0.4, 0.4)) * 0.6)
            trip_coil(c, A * co, t, on)
            if co > 0:
                dashed_beam(c, (RX, RY - 140), (SWX + 50, 610), RED, t, A * co * on, prog=eout(pr(t, wt("trip", "coil") - 0.1, 0.3)))
                pill(c, "TRIP COIL", SWX, 520, 28, DARK, RED, a=A * co, outline=RED, pad=16, sc=sc_in(t, wt("trip", "coil")))
            if swo > 0:
                r = pr(t, t_trip, 0.5)
                if r < 1:
                    c.arc(SWX, HY, 40 + 160 * eout(r), 0, 2 * math.pi); c.set_line_width(10); fill(c, RED, A * (1 - r)); c.stroke()
                po = win(t, wt("trip", "power"), wt("trip", "fortieth") + 0.1)
                pill(c, "POWER OFF", 540, 1160, 40, DARK, RED, a=A * po * aB, outline=RED, pad=26, sc=sc_in(t, wt("trip", "power")))
                ft = win(t, wt("trip", "fortieth") - 0.1, t_loop + 0.05)
                if ft > 0:
                    s_ = sc_in(t, wt("trip", "fortieth"))
                    c.save(); c.translate(540, 1185); safe_scale(c, s_, s_)
                    rr(c, -230, -75, 460, 150, 30); fill(c, DARK, 0.95 * A * ft); c.fill_preserve()
                    c.set_line_width(5); fill(c, YEL, A * ft); c.stroke()
                    text(c, "1/40 s", -40, 30, 76, YEL, "black", a=A * ft)
                    # stopwatch
                    c.arc(150, 4, 44, 0, 2 * math.pi); c.set_line_width(8); fill(c, YEL, A * ft); c.stroke()
                    an = -math.pi / 2 + 2 * math.pi * eout(pr(t, wt("trip", "fortieth"), 0.6)) * 0.07
                    c.move_to(150, 4); c.line_to(150 + 32 * math.cos(an), 4 + 32 * math.sin(an)); c.stroke()
                    rr(c, 140, -58, 20, 14, 4); fill(c, YEL, A * ft); c.fill()
                    c.restore()

    # ===== scene C: inside the ring =====
    aC = win(t, wt("ring", "ring") - 0.25, S("leak") + 0.05)
    if aC > 0:
        # link line from the small ring to the close-up during the zoom
        closeup(c, t, A * aC, 0)
        cn = win(t, wt("ring", "cancel"), S("leak") + 0.05)
        if cn > 0:
            pill(c, "FIELDS CANCEL", 540, 1110, 34, DARK, GREEN, a=A * cn, outline=GREEN, pad=22, sc=sc_in(t, wt("ring", "cancel")))
        ml = win(t, wt("ring", "feels") - 0.1, S("leak") + 0.05)
        if ml > 0:
            meter(c, t, A * ml, 0.0)
            text(c, "NOTHING", 540, 1262, 30, GREEN, "black", a=A * ml)
        pl = win(t, wt("ring", "ring") - 0.1, wt("ring", "cancel"))
        if pl > 0:
            pill(c, "MAGNETIC RING", 540, 1110, 34, DARK, MUTED, a=A * pl, outline=MUTED, pad=22, sc=sc_in(t, wt("ring", "ring")))
    # small-ring highlight before the zoom
    rh = win(t, wt("ring", "pass") - 0.1, wt("ring", "ring"))
    if rh > 0:
        p = 1 + 0.08 * math.sin(t * 9)
        c.save(); c.translate(RX, RY); safe_scale(c, 0.5 * p, 1.1 * p)
        c.arc(0, 0, 150, 0, 2 * math.pi); c.restore()
        c.set_line_width(7); fill(c, YEL, A * rh); c.stroke()

    # ===== loop: not the power... you =====
    np_ = win(t, wt("loop", "not") - 0.1, wt("loop", "it's", nth=1) + 0.1)
    if np_ > 0:
        bx, by = BIG
        s_ = sc_in(t, wt("loop", "power") - 0.1)
        c.save(); c.translate(bx, by + 470); safe_scale(c, s_, s_)
        c.move_to(16, -70); c.line_to(-36, 10); c.line_to(4, 10); c.line_to(-12, 72); c.line_to(40, -12); c.line_to(2, -12); c.close_path()
        fill(c, HOT, A * np_); c.fill()
        c.restore()
        cross(c, bx, by + 470, 150, RED, a=A * np_ * ease(pr(t, wt("loop", "power"), 0.2)), lw=14)
    fy = win(t, wt("loop", "for") - 0.15, T - 0.75, 0.3)
    if fy > 0:
        bx, by = BIG
        s_ = sc_in(t, wt("loop", "you") - 0.1)
        c.save(); c.translate(bx, by + 470); safe_scale(c, s_, s_)
        # shield with a person inside
        c.move_to(0, -85); c.line_to(72, -58); c.curve_to(72, 20, 40, 66, 0, 90); c.curve_to(-40, 66, -72, 20, -72, -58); c.close_path()
        fill(c, DARK, A * fy); c.fill_preserve(); c.set_line_width(8); fill(c, GREEN, A * fy); c.stroke()
        c.arc(0, -22, 18, 0, 2 * math.pi); fill(c, GREEN, A * fy); c.fill()
        c.move_to(-34, 44); c.curve_to(-30, 4, 30, 4, 34, 44); c.close_path(); fill(c, GREEN, A * fy); c.fill()
        c.restore()
        glow(c, bx, by + 470, 200, GREEN, 0.25 * A * fy)

    # ===== titles and beat labels =====
    hook_title(c, t, "2 BUTTONS. WHY?", "WHAT'S IT WATCHING?", S("flow"))
    back_ = ease(pr(t, T - 0.75, 0.4))
    if back_ > 0:
        text(c, "2 BUTTONS. WHY?", 540, 250, 74, WHITE, "black", a=A * back_)
        text(c, "WHAT'S IT WATCHING?", 540, 345, 66, YEL, "black", a=A * back_)

    for lid, lab, col in (("flow", "OUT AND BACK", HOT), ("ring", "THE HIDDEN RING", MUTED), ("leak", "A LEAK", RED),
                          ("trip", "TRIPPED", RED)):
        scene_label(c, t, lid, lab, col)


def SFX():
    return [(wt("hook", "two") - 0.05, "blip"), (wt("hook", "watching") - 0.1, "ping"),
            (wt("flow", "out") - 0.1, "rise"), (wt("flow", "back") - 0.1, "blip"), (wt("flow", "exact") - 0.1, "ok"),
            (wt("ring", "ring") - 0.15, "pop"), (wt("ring", "cancel") - 0.1, "resolve"), (wt("ring", "feels") - 0.05, "tick"),
            (wt("leak", "sneaks") - 0.1, "warn"), (wt("leak", "you") - 0.1, "low"), (wt("leak", "less") - 0.05, "blip"),
            (wt("trip", "five") - 0.1, "ping"), (wt("trip", "coil") - 0.1, "wake"), (t_snap(), "warn"),
            (wt("trip", "fortieth") - 0.1, "tick"),
            (wt("loop", "power") - 0.1, "low"), (wt("loop", "you") - 0.1, "success")]


def t_snap():
    return wt("trip", "snaps") - 0.05
