"""Episode 29: What happens if your elevator cable snaps? (ropes, overspeed governor, safety wedges, Otis 1854)."""
from hm.core import *
from hm.props import *

DARK = "#0F172A"
STEEL = "#CBD5E1"
STEEL_D = "#64748B"
CAR = "#334155"
CAR_L = "#475569"
INNER = "#0B1220"

# geometry
SH_T, SH_B = 520, 1300          # shaft top / bottom
RL, RR_ = 262, 638               # rail centres
CX0, CX1 = 290, 610              # car left / right
CW = CX1 - CX0
CH = 250                         # car height
Y0 = 650                         # car top at rest
DROP = 330                       # how far it falls
TOP = (450, 565)                 # hoist sheave
GX, GY, GR = 840, 650, 92        # governor wheel
TX, TY, TRAD = 840, 1235, 36     # governor tension sheave
GL = GX - GR                     # governor rope left run (attached to car)


def clamp_(x): return max(0.0, min(1.0, x))


# ---------------- motion ----------------
def car_y(t):
    """Car top y."""
    y = Y0
    # tiny jolt at "snaps" in the hook
    j = pr(t, wt("hook", "snaps") - 0.05, 0.5)
    y += 14 * math.sin(j * math.pi) if 0 < j < 1 else 0
    # gentle ride while the governor is introduced
    g = pr(t, S("governor"), E("governor") - S("governor") + 0.2)
    if 0 < g < 1:
        y += 70 * math.sin(g * math.pi) * math.sin(g * 2.2 * math.pi) * 0.5
    # the fall: accelerates from "drops", wedges stop it on "brakes"
    t0, t1 = wt("fly", "drops") - 0.1, wt("brakes", "brakes") - 0.05
    f = pr(t, t0, t1 - t0)
    y += DROP * f ** 2
    # Otis: ride the platform back up
    u = eio(pr(t, wt("otis", "rode") - 0.3, 1.3))
    y -= DROP * u
    return y


def car_v(t):
    return (car_y(t + 0.02) - car_y(t - 0.02)) / 0.04


def governor_angle(t):
    """Wheel angle: rolls with the car until it locks on "lock"; frees again for Otis."""
    lock = wt("fly", "lock") - 0.05
    if lock <= t < S("otis"):
        return (car_y(lock) - Y0) / GR
    return (car_y(t) - Y0) / GR


def locked(t):
    return wt("fly", "lock") - 0.05 <= t < S("otis") + 0.3


# ---------------- drawing ----------------
def shaft(c, a):
    rr(c, 230, SH_T, 440, SH_B - SH_T, 18); fill(c, INNER, a); c.fill()
    c.set_line_width(4); rr(c, 230, SH_T, 440, SH_B - SH_T, 18); fill(c, STEEL_D, 0.6 * a); c.stroke()
    for x in (RL, RR_):
        c.rectangle(x - 7, SH_T + 10, 14, SH_B - SH_T - 20); fill(c, STEEL_D, a); c.fill()
        c.rectangle(x - 2, SH_T + 10, 4, SH_B - SH_T - 20); fill(c, STEEL, 0.6 * a); c.fill()
    # hoist machine
    c.arc(*TOP, 40, 0, 2 * math.pi); fill(c, STEEL_D, a); c.fill()
    c.arc(*TOP, 14, 0, 2 * math.pi); fill(c, STEEL, a); c.fill()
    rr(c, TOP[0] - 70, SH_T - 6, 140, 26, 8); fill(c, CAR_L, a); c.fill()


def car(c, y, a, walls=1.0, person=0.0, t=0.0):
    # safety blocks (bottom corners, around the rails)
    for x in (RL, RR_):
        rr(c, x - 20, y + CH - 46, 40, 46, 6); fill(c, STEEL_D, a); c.fill()
    # floor / platform
    rr(c, CX0, y + CH - 22, CW, 22, 6); fill(c, STEEL, a); c.fill()
    if walls > 0:
        rr(c, CX0, y, CW, CH - 18, 14); fill(c, CAR, a * walls); c.fill()
        # doors
        rr(c, 365, y + 40, 82, CH - 70, 6); fill(c, CAR_L, a * walls); c.fill()
        rr(c, 453, y + 40, 82, CH - 70, 6); fill(c, CAR_L, a * walls); c.fill()
        c.set_line_width(3); fill(c, STEEL_D, a * walls); c.move_to(450, y + 40); c.line_to(450, y + CH - 30); c.stroke()
        # floor indicator
        rr(c, 410, y + 14, 80, 20, 6); fill(c, INNER, a * walls); c.fill()
    # Otis-era open platform: frame + generic person
    if walls < 1:
        b = a * (1 - walls)
        c.set_line_width(8); fill(c, STEEL, b)
        c.move_to(CX0 + 8, y + CH - 20); c.line_to(CX0 + 8, y + 10); c.line_to(CX1 - 8, y + 10); c.line_to(CX1 - 8, y + CH - 20); c.stroke()
    if person > 0:
        px, fy = 450, y + CH - 22
        fill(c, WHITE, a * person)
        c.save(); c.translate(px, fy); c.scale(0.72, 0.72); c.translate(-px, -fy)
        c.arc(px, fy - 175, 22, 0, 2 * math.pi); c.fill()
        rr(c, px - 26, fy - 202, 52, 12, 4); c.fill()                   # hat brim
        rr(c, px - 16, fy - 236, 32, 36, 4); c.fill()                   # top hat
        c.set_line_width(14); c.set_line_cap(1)
        c.move_to(px, fy - 150); c.line_to(px, fy - 75); c.stroke()     # body
        wave = 0.35 * math.sin(t * 6)
        c.move_to(px, fy - 135); c.line_to(px - 45, fy - 95); c.stroke()
        c.move_to(px, fy - 135); c.line_to(px + 40, fy - 175 + 15 * wave); c.stroke()  # arm raised
        c.move_to(px, fy - 75); c.line_to(px - 25, fy - 5); c.stroke()
        c.move_to(px, fy - 75); c.line_to(px + 25, fy - 5); c.stroke()
        c.restore()
        c.set_line_cap(0)


def ropes(c, t, y, a, n, hi=-1, dim=0.0, snap=0.0, snap_n=None, crack=0.0):
    """n hoist ropes from the car top to the sheave. snap 0..1 retracts them (broken)."""
    if a <= 0: return
    xs = [450] if n <= 1 else [450 + (k - (n - 1) / 2) * 22 for k in range(n)]
    for k, x in enumerate(xs):
        aa = a * (1 - dim if k != hi else 1)
        col = GREEN if k == hi and dim > 0 else STEEL
        top = TOP[1]
        if snap > 0:
            # upper piece springs up, lower piece goes slack and falls with the car
            cut = lerp(top + 40, y, 0.35)
            up_end = lerp(cut, top + 20, eout(snap))
            c.set_line_width(7); fill(c, col, aa)
            c.move_to(x, top); c.line_to(x + 6 * math.sin(t * 20 + k) * (1 - snap), up_end); c.stroke()
            lo = lerp(cut, y - 40, eout(snap))
            c.move_to(x, y); c.curve_to(x + 30 * snap, (y + lo) / 2, x - 30 * snap, lo + 10, x + 20 * snap, lo); c.stroke()
        else:
            c.set_line_width(7 if n > 1 else 12); fill(c, col, aa)
            c.move_to(x, top); c.line_to(x, y); c.stroke()
    if crack > 0:   # red flashing nick in the single cable
        my = (TOP[1] + y) / 2
        glow(c, 450, my, 60, RED, 0.6 * a * crack)
        c.set_line_width(5); fill(c, RED, a * crack)
        c.move_to(436, my - 10); c.line_to(458, my - 2); c.line_to(442, my + 4); c.line_to(464, my + 12); c.stroke()


def spark(c, x, y, t, t0, a, col=AMBER):
    p = pr(t, t0, 0.6)
    if p <= 0 or p >= 1: return
    glow(c, x, y, 90 * eout(p), col, 0.8 * a * (1 - p))
    c.set_line_width(5); c.set_line_cap(1); fill(c, YEL, a * (1 - p))
    for k in range(10):
        ang = k * 2 * math.pi / 10 + 0.3
        r0, r1 = 20 + 60 * eout(p), 40 + 90 * eout(p)
        c.move_to(x + r0 * math.cos(ang), y + r0 * math.sin(ang)); c.line_to(x + r1 * math.cos(ang), y + r1 * math.sin(ang)); c.stroke()
    c.set_line_cap(0)


def governor(c, t, y, a, ang, out, lockflash, hl):
    if a <= 0: return
    # governor rope: around the wheel and the tension sheave; left run tied to the car's arm
    c.set_line_width(6); fill(c, CYAN if hl > 0 else STEEL, a * (0.6 + 0.4 * hl))
    c.move_to(GL, GY); c.line_to(GL, TY)
    c.move_to(GX + GR, GY); c.line_to(GX + TRAD, TY); c.stroke()
    c.arc(TX, TY, TRAD, 0, math.pi); c.stroke()
    c.arc(GX, GY, GR, math.pi, 2 * math.pi); c.stroke()
    c.arc(TX, TY, TRAD - 6, 0, 2 * math.pi); fill(c, STEEL_D, a); c.fill()
    # arm from the car to the rope
    ay = y + 60
    c.set_line_width(10); fill(c, AMBER if hl > 0 else STEEL, a)
    c.move_to(CX1, ay); c.line_to(GL, ay); c.stroke()
    c.arc(GL, ay, 9, 0, 2 * math.pi); c.fill()
    # wheel
    if hl > 0: glow(c, GX, GY, GR + 70, CYAN, 0.35 * a * hl)
    c.arc(GX, GY, GR, 0, 2 * math.pi); fill(c, CAR, a); c.fill()
    c.set_line_width(8); c.arc(GX, GY, GR - 4, 0, 2 * math.pi); fill(c, STEEL, a); c.stroke()
    # stationary ratchet ring (teeth pointing inward)
    for k in range(16):
        b = k * 2 * math.pi / 16
        c.move_to(GX + 82 * math.cos(b), GY + 82 * math.sin(b))
        c.line_to(GX + 82 * math.cos(b + 0.25), GY + 82 * math.sin(b + 0.25))
        c.line_to(GX + 70 * math.cos(b + 0.25), GY + 70 * math.sin(b + 0.25)); c.close_path()
    fill(c, RED if lockflash > 0 else STEEL_D, a * (0.6 + 0.4 * lockflash)); c.fill()
    # flyweights: pivot on the spinning hub, swing outward with speed
    for s in (0, math.pi):
        b = ang + s
        px, py = GX + 22 * math.cos(b), GY + 22 * math.sin(b)
        sw = b + math.pi / 2 - 1.15 * (1 - out)
        r = 46
        ex, ey = px + r * math.cos(sw), py + r * math.sin(sw)
        c.set_line_width(8); fill(c, AMBER, a); c.move_to(px, py); c.line_to(ex, ey); c.stroke()
        c.arc(ex, ey, 13, 0, 2 * math.pi); fill(c, AMBER, a); c.fill()
    c.arc(GX, GY, 12, 0, 2 * math.pi); fill(c, WHITE, a); c.fill()
    if lockflash > 0:
        glow(c, GX, GY, GR + 40, RED, 0.5 * a * lockflash)


def callout(c, t, a, clamp_p):
    """Zoom on the right rail: a steel wedge rises and pinches the rail."""
    if a <= 0: return
    X, Y, R = 850, 960, 165
    c.set_line_width(4); fill(c, STEEL_D, 0.7 * a)
    c.move_to(RR_ + 20, 1150); c.line_to(X - R * 0.8, Y + R * 0.55); c.stroke()
    c.save(); c.arc(X, Y, R, 0, 2 * math.pi); fill(c, INNER, a); c.fill_preserve(); c.clip()
    c.rectangle(X - 22, Y - R, 44, 2 * R); fill(c, STEEL_D, a); c.fill()           # rail
    c.rectangle(X - 6, Y - R, 12, 2 * R); fill(c, STEEL, 0.5 * a); c.fill()
    # tapered housing on each side of the rail
    for sgn in (-1, 1):
        c.move_to(X + sgn * 110, Y - 90); c.line_to(X + sgn * 60, Y - 90); c.line_to(X + sgn * 34, Y + 90); c.line_to(X + sgn * 110, Y + 90); c.close_path()
        fill(c, CAR_L, a); c.fill()
        # wedge: slides up, gap closes
        up = 70 * eio(clamp_p)
        wy = Y + 40 - up
        gap = lerp(18, 0, eio(clamp_p))
        c.move_to(X + sgn * (22 + gap), wy - 40); c.line_to(X + sgn * (22 + gap + 22 + 30 * (1 - (wy - 40 - (Y - 90)) / 180)), wy - 40)
        c.line_to(X + sgn * (22 + gap + 40), wy + 40); c.line_to(X + sgn * (22 + gap), wy + 40); c.close_path()
        fill(c, AMBER, a); c.fill()
    if clamp_p >= 1:
        sp = pr(t, wt("brakes", "grab") + 0.2, 0.8)
        glow(c, X, Y - 20, 80, YEL, 0.5 * a * (1 - sp))
    c.restore()
    c.set_line_width(6); c.arc(X, Y, R, 0, 2 * math.pi); fill(c, AMBER, a); c.stroke()
    text(c, "RAIL", X, Y + R + 44, 26, MUTED, "black", a=a)


def draw(c, t):
    A = 1 - cta_amount(t)
    y = car_y(t)

    # ---- hook title (frame 0) and its return at the very end for the loop ----
    hook_title(c, t, "WHAT IF THE", "CABLE SNAPS?", S("ropes"))
    end = ease(pr(t, wt("otis", "cut", end=True) + 0.05, 0.3))
    if end > 0:
        text(c, "WHAT IF THE", 540, 250, 74, WHITE, "black", a=A * end)
        text(c, "CABLE SNAPS?", 540, 345, 66, YEL, "black", a=A * end)

    shaft(c, A)
    qa = (1 - ease(pr(t, wt("ropes", "one") - 0.4, 0.3))) + end
    if qa > 0:
        qs = 1 + 0.04 * math.sin(t * 5)
        c.save(); c.translate(845, 820); safe_scale(c, qs, qs)
        glow(c, 0, -60, 170, RED, 0.35 * A * min(1, qa))
        text(c, "?", 0, 0, 300, RED, "black", a=A * min(1, qa))
        c.restore()

    # ---- ropes ----
    n_on = ease(pr(t, wt("ropes", "one") - 0.2, 0.5))
    n = 1 if n_on < 0.5 else 6
    otis_back = ease(pr(t, wt("otis", "rode") - 0.3, 0.5))
    if t >= wt("otis", "rode") - 0.3:
        n = 1
    dim = ease(pr(t, wt("ropes", "one", nth=1) - 0.2, 0.4)) * (1 - ease(pr(t, S("governor"), 0.4)))
    snapped = wt("fly", "drops") - 0.1
    snap = eout(pr(t, snapped, 0.5)) if snapped <= t < wt("otis", "rode") - 0.3 else 0.0
    rope_a = A
    if snapped <= t < wt("otis", "rode") - 0.3:
        rope_a = A * (1 - ease(pr(t, S("brakes"), 0.6)) * 0.6)
    cut_t = wt("otis", "cut") - 0.1
    if t >= cut_t:
        snap = eout(pr(t, cut_t, 0.4))
    elif wt("otis", "rode") - 0.3 <= t:
        rope_a = A * otis_back
    crack = 0.0
    hp = pr(t, wt("hook", "cable") - 0.1, 0.3)
    if hp > 0 and t < S("ropes"):
        crack = ease(hp) * (0.75 + 0.25 * math.sin(t * 18))
    ropes(c, t, y, rope_a, n, hi=2, dim=dim, snap=snap, crack=crack)
    spark(c, 450, TOP[1] + 60, t, wt("hook", "snaps") - 0.05, A, RED)
    spark(c, 450, lerp(TOP[1] + 40, y, 0.35), t, snapped, A, RED)
    spark(c, 450, lerp(TOP[1] + 40, y, 0.35), t, cut_t, A, RED)

    # ---- car ----
    walls = 1 - ease(pr(t, wt("otis", "otis") - 0.3, 0.5)) + ease(pr(t, wt("otis", "cut") + 0.2, 0.4))
    walls = clamp_(walls)
    person = ease(pr(t, wt("otis", "otis") - 0.1, 0.4)) * (1 - ease(pr(t, wt("otis", "cut") + 0.2, 0.4)))
    # speed lines while falling
    v = car_v(t)
    if v > 120 and t < S("otis"):
        k = clamp_((v - 120) / 500)
        c.set_line_width(5); c.set_line_cap(1); fill(c, RED, 0.7 * A * k)
        for i, x in enumerate((320, 380, 520, 580)):
            ph = (t * 3 + i * 0.27) % 1
            yy = y - 30 - 120 * ph
            c.move_to(x, yy); c.line_to(x, yy - 70 * k); c.stroke()
        c.set_line_cap(0)
    car(c, y, A, walls=walls, person=person, t=t)

    # ---- wedges on the rails at the car (small, in the shaft) ----
    clamp_p = ease(pr(t, wt("brakes", "brakes") - 0.25, 0.3))
    if t >= S("otis") + 0.5: clamp_p *= 1 - ease(pr(t, wt("otis", "rode") - 0.5, 0.3))
    if clamp_p > 0:
        for x in (RL, RR_):
            for sgn in (-1, 1):
                wx = x + sgn * 11
                wy = y + CH - 40 - 18 * clamp_p
                c.move_to(wx, wy); c.line_to(wx + sgn * 12, wy); c.line_to(wx + sgn * 6, wy + 34); c.line_to(wx, wy + 34); c.close_path()
                fill(c, AMBER, A * clamp_p); c.fill()
    spark(c, RL, y + CH - 30, t, wt("brakes", "brakes") - 0.05, A)
    spark(c, RR_, y + CH - 30, t, wt("brakes", "brakes") - 0.05, A)

    # ---- governor ----
    gov_a = A * ease(pr(t, wt("governor", "wheel") - 0.25, 0.4)) * (1 - 0.75 * ease(pr(t, wt("brakes", "steel") - 0.3, 0.4))) \
        * (1 - ease(pr(t, S("otis") - 0.1, 0.4)))
    if t < S("governor"):
        gov_a = 0
    ang = governor_angle(t)
    out = ease(pr(t, wt("fly", "weights") - 0.25, 0.6)) * (1 - ease(pr(t, S("otis"), 0.4)))
    out = max(out * 0.25, out * clamp_((abs(car_v(t)) + (400 if locked(t) else 0)) / 400))
    lockflash = ease(pr(t, wt("fly", "lock") - 0.1, 0.2)) * (1 - ease(pr(t, wt("brakes", "steel"), 0.4)))
    hl = ease(pr(t, wt("governor", "governor") - 0.2, 0.3)) * (1 - ease(pr(t, S("fly") + 0.3, 0.4)))
    governor(c, t, y, gov_a, ang, out, lockflash, hl)
    # lock icon at "lock"
    lp_ = pr(t, wt("fly", "lock") - 0.15, 0.35)
    la = A * ease(lp_) * (1 - ease(pr(t, wt("brakes", "steel") - 0.3, 0.3)))
    if la > 0:
        c.save(); c.translate(GX, GY - GR - 70); safe_scale(c, back(lp_), back(lp_))
        lock_icon(c, 0, 0, 0.8, 0, RED, a=la); c.restore()
    # rope yank arrow on "yanks"
    ya = A * ease(pr(t, wt("brakes", "yanks") - 0.2, 0.3)) * (1 - ease(pr(t, wt("brakes", "steel") - 0.2, 0.3)))
    if ya > 0:
        ax, ay = GL + 46, y + 60
        c.set_line_width(8); fill(c, AMBER, ya)
        c.move_to(ax, ay + 60); c.line_to(ax, ay - 40); c.stroke()
        c.move_to(ax - 18, ay - 20); c.line_to(ax, ay - 46); c.line_to(ax + 18, ay - 20); c.stroke()

    # ---- wedge callout ----
    co_a = A * ease(pr(t, wt("brakes", "steel") - 0.3, 0.4)) * (1 - ease(pr(t, S("otis") - 0.1, 0.4)))
    callout(c, t, co_a, ease(pr(t, wt("brakes", "grab") - 0.3, 0.45)))
    sp = pr(t, wt("brakes", "stops") - 0.25, 0.4)
    sa = A * ease(sp) * (1 - ease(pr(t, S("otis") - 0.1, 0.3)))
    if sa > 0:
        c.save(); c.translate(450, y - 70); safe_scale(c, back(sp), back(sp))
        c.arc(0, 0, 48, 0, 2 * math.pi); fill(c, "#052E2B", sa); c.fill()
        c.set_line_width(5); c.arc(0, 0, 48, 0, 2 * math.pi); fill(c, GREEN, sa); c.stroke()
        check(c, 0, 0, 52, GREEN, a=sa, p=pr(t, wt("brakes", "stops") - 0.1, 0.4))
        c.restore()

    # ---- rope count badges ----
    if t < S("governor") + 0.3:
        bp = pr(t, wt("ropes", "four") - 0.2, 0.4)
        ba = A * ease(bp) * (1 - ease(pr(t, wt("ropes", "one", nth=1) - 0.3, 0.3)))
        if ba > 0:
            c.save(); c.translate(840, 760); safe_scale(c, back(bp), back(bp))
            text(c, "4-8", 0, 0, 150, AMBER, "black", a=ba)
            text(c, "ROPES", 0, 70, 44, WHITE, "black", a=ba)
            c.restore()
        hp2 = pr(t, wt("ropes", "hold") - 0.2, 0.4)
        ha = A * ease(hp2) * (1 - ease(pr(t, S("governor") - 0.1, 0.3)))
        if ha > 0:
            c.save(); c.translate(840, 760); safe_scale(c, back(hp2), back(hp2))
            text(c, "1", 0, 0, 170, GREEN, "black", a=ha)
            text(c, "IS ENOUGH", 0, 70, 44, WHITE, "black", a=ha)
            c.restore()
        xp = pr(t, wt("ropes", "one") - 0.2, 0.4)
        xa = A * ease(xp) * (1 - ease(pr(t, wt("ropes", "four") - 0.3, 0.3)))
        if xa > 0:
            c.save(); c.translate(840, 760); safe_scale(c, back(xp), back(xp))
            text(c, "NOT 1", 0, 0, 110, RED, "black", a=xa)
            c.restore()

    # ---- Otis 1854 ----
    op = pr(t, wt("otis", "1854") - 0.2, 0.45)
    oa = A * ease(op) * (1 - ease(pr(t, wt("otis", "cut") + 0.1, 0.3)))
    if oa > 0:
        c.save(); c.translate(845, 700); safe_scale(c, back(op), back(op))
        text(c, "1854", 0, 0, 120, AMBER, "black", a=oa)
        text(c, "NEW YORK", 0, 62, 36, WHITE, "black", a=oa)
        c.restore()
    np_ = pr(t, wt("otis", "otis") - 0.2, 0.4)
    na = A * ease(np_) * (1 - ease(pr(t, wt("otis", "cut") + 0.1, 0.3)))
    if na > 0:
        pill(c, "ELISHA OTIS", 845, 880, 30, DARK, WHITE, a=na, sc=back(np_), pad=20, outline=WHITE)
    # scissors-ish cut mark at "cut"
    kp = pr(t, wt("otis", "rope") - 0.15, 0.3)
    ka = A * ease(kp) * (1 - ease(pr(t, wt("otis", "cut") + 0.5, 0.3)))
    if ka > 0:
        my = lerp(TOP[1] + 40, y, 0.35)
        c.set_line_width(7); c.set_line_cap(1); fill(c, RED, ka)
        o = 26 * (1 - ease(pr(t, wt("otis", "cut") - 0.1, 0.2)))
        c.move_to(390, my - 30 - o); c.line_to(450, my); c.move_to(390, my + 30 + o); c.line_to(450, my); c.stroke()
        c.arc(378, my - 36 - o, 12, 0, 2 * math.pi); c.stroke(); c.arc(378, my + 36 + o, 12, 0, 2 * math.pi); c.stroke()
        c.set_line_cap(0)

    # ---- pills ----
    def P(lab, lid, w, until, col, bg, size=30, nth=0):
        p = pr(t, wt(lid, w, nth=nth) - 0.2, 0.4)
        a_ = A * ease(p) * (1 - ease(pr(t, until - 0.3, 0.3)))
        pill(c, lab, 540, 455, size, bg, col, a=a_, sc=back(p), pad=22, outline=col)

    P("THERE ISN'T JUST ONE", "ropes", "isn't", wt("ropes", "four"), CYAN, DARK)
    P("EACH ONE CAN HOLD THE CAR", "ropes", "one", S("governor") + 0.2, GREEN, "#052E2B", 28, nth=1)
    P("SPINS WITH THE CAR", "governor", "spins", S("fly") + 0.2, CYAN, DARK)
    P("TOO FAST?", "fly", "fast", wt("fly", "weights"), RED, "#450A0A", 32)
    P("WEIGHTS FLING OUT", "fly", "fling", wt("fly", "lock"), AMBER, DARK)
    P("WHEEL LOCKS", "fly", "lock", S("brakes") + 0.2, RED, "#450A0A", 32)
    P("ROPE YANKS THE BRAKES", "brakes", "yanks", wt("brakes", "steel"), AMBER, DARK)
    P("WEDGES GRAB THE RAILS", "brakes", "grab", S("otis") + 0.2, GREEN, "#052E2B", 30)
    P("HE HAD THE ROPE CUT", "otis", "rope", wt("otis", "cut") + 0.4, RED, "#450A0A", 30)

    for lid, s, col in (("ropes", "THE ROPES", CYAN), ("governor", "THE GOVERNOR", CYAN), ("fly", "THE FALL", RED),
                        ("brakes", "THE SAFETY BRAKES", GREEN)):
        scene_label(c, t, lid, s, col)
    a_ = ease(pr(t, S("otis"), 0.35)) * (1 - end)
    if a_ > 0:
        pill(c, "THE PROOF", 540, 200, 38, DARK, AMBER, a=A * a_, sc=0.9 + 0.1 * back(pr(t, S("otis"), 0.35)), pad=30, outline=AMBER)


def SFX():
    return [(wt("hook", "snaps") - 0.1, "warn"), (wt("ropes", "one") - 0.2, "pop"), (wt("ropes", "four") - 0.2, "blip"),
            (wt("ropes", "hold") - 0.2, "ok"), (wt("governor", "wheel") - 0.2, "pop"), (wt("governor", "spins") - 0.2, "tick"),
            (wt("fly", "drops") - 0.15, "warn"), (wt("fly", "drops"), "low"), (wt("fly", "fling") - 0.2, "rise"),
            (wt("fly", "lock") - 0.1, "tick"), (wt("brakes", "brakes") - 0.1, "rumble"), (wt("brakes", "grab") - 0.2, "success"),
            (wt("otis", "1854") - 0.2, "blip"), (wt("otis", "rode") - 0.2, "rise"), (wt("otis", "cut") - 0.1, "warn")]
