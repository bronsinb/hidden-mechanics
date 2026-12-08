"""Episode 34: Why does your seatbelt lock when you yank it? (emergency-locking retractor: centrifugal clutch + pendulum)."""
from hm.core import *
from hm.props import *

DARK = "#0F172A"
STEEL = "#CBD5E1"
STEEL_D = "#64748B"
WEB = "#334155"
WEB_L = "#475569"
STRAP = "#1E293B"
STRAP_L = "#64748B"

G = (600, 860)        # spool centre
R_TIP, R_ROOT, N_T = 175, 148, 24
R_WEB = 125
PV = (270, 700)       # pawl pivot
P_LEN = 219
ANG_OFF, ANG_ON = math.radians(50), math.radians(33.5)
PP = (300, 800)       # pendulum pivot
BOB_L = 168
CAR = (800, 1230)
STRAP_Y = G[1] + R_WEB - 18
SC, MC = 1.3, (620, 840)   # mechanism zoom: local -> screen


def M(x, y):
    return MC[0] + SC * (x - G[0]), MC[1] + SC * (y - G[1])


def _t_end():
    return wt("tip", "pull", end=True) + 0.15


def keys(t, v, steps):
    for t0, d, target in steps:
        v = v + (target - v) * eio(pr(t, t0, d))
    return v


def arrow(c, x1, y1, x2, y2, col, a, lw=10, head=24):
    if a <= 0: return
    ang = math.atan2(y2 - y1, x2 - x1)
    fill(c, col, a); c.set_line_width(lw); c.set_line_cap(1)
    hx, hy = x2 - head * 0.8 * math.cos(ang), y2 - head * 0.8 * math.sin(ang)
    c.move_to(x1, y1); c.line_to(hx, hy); c.stroke(); c.set_line_cap(0)
    c.move_to(x2, y2)
    c.line_to(x2 - head * math.cos(ang - 0.5), y2 - head * math.sin(ang - 0.5))
    c.line_to(x2 - head * math.cos(ang + 0.5), y2 - head * math.sin(ang + 0.5))
    c.close_path(); c.fill()


# ---------------- state over time ----------------
def payout(t):
    p = 0.0
    p += 50 * eio(pr(t, 0.35, 1.5))                         # slow pull: glides
    p += 130 * pr(t, wt("hook", "yank"), 0.48) ** 1.6       # yank: then stops dead
    p -= 180 * eio(pr(t, wt("spool", "winds") - 0.1, 1.2))  # spring winds it back
    k = pr(t, wt("clutch", "yank"), wt("clutch", "teeth") - wt("clutch", "yank"))
    p += 1900 * k ** 2.2                                    # accelerating spin, hard stop
    p -= 1900 * eio(pr(t, S("pendulum"), 1.0))
    p += 40 * eio(pr(t, wt("swing", "and"), 1.1))           # body lurches forward
    p -= 40 * eio(pr(t, S("tip"), 0.6))
    p -= 0 * t
    return p


def engaged(t):
    return keys(t, 0.0, [(wt("hook", "locks") - 0.2, 0.2, 1), (wt("spool", "the") - 0.3, 0.4, 0),
                         (wt("clutch", "pushing"), 0.6, 1), (S("pendulum") + 0.1, 0.4, 0),
                         (wt("swing", "jamming") - 0.1, 0.4, 1), (S("tip") + 0.05, 0.35, 0),
                         (wt("tip", "swings") + 0.1, 0.45, 1), (_t_end() - 0.2, 0.5, 0)])


def pend_angle(t):
    a = keys(t, 0.0, [(wt("swing", "swings") - 0.1, 0.4, -0.5), (S("tip"), 0.4, 0),
                      (wt("tip", "swings") - 0.15, 0.4, -0.62), (_t_end() - 0.25, 0.5, 0)])
    moving = ease(pr(t, S("pendulum"), 0.5)) * (1 - ease(pr(t, wt("swing", "brake"), 0.3)))
    return a + 0.06 * moving * math.sin(t * 9)


def car_tilt(t):
    return keys(t, 0.0, [(wt("swing", "brake"), 0.25, -0.07), (wt("swing", "forward"), 0.4, 0),
                         (wt("tip", "tips") - 0.1, 0.45, -math.pi / 2), (_t_end() - 0.25, 0.5, 0)])


# ---------------- drawing ----------------
def spool(c, A, phi, rw, hi_spring, hi_teeth, hi_spool, hi_weight):
    gx, gy = G
    # ratchet gear (sawtooth)
    c.save(); c.translate(gx, gy); c.rotate(phi)
    if hi_teeth > 0: glow(c, 0, 0, R_TIP + 60, AMBER, 0.35 * hi_teeth * A)
    c.new_path()
    for i in range(N_T):
        a0 = 2 * math.pi * i / N_T; a1 = 2 * math.pi * (i + 1) / N_T
        c.line_to(R_ROOT * math.cos(a0), R_ROOT * math.sin(a0))
        c.line_to(R_TIP * math.cos(a1 - 0.02), R_TIP * math.sin(a1 - 0.02))
    c.close_path()
    fill(c, lerp_col(STEEL_D, AMBER, hi_teeth), A); c.fill_preserve()
    c.set_line_width(3); fill(c, "#0B1220", A); c.stroke()
    # webbing roll
    c.arc(0, 0, R_WEB, 0, 2 * math.pi); fill(c, WEB, A); c.fill()
    c.set_line_width(3); fill(c, WEB_L, A)
    for r in range(70, R_WEB, 12):
        c.arc(0, 0, r, 0, 2 * math.pi); c.stroke()
    if hi_spool > 0:
        c.set_line_width(8); fill(c, CYAN, hi_spool * A); c.arc(0, 0, R_WEB + 2, 0, 2 * math.pi); c.stroke()
    # hub with coil spring
    c.arc(0, 0, 60, 0, 2 * math.pi); fill(c, "#0B1220", A); c.fill()
    if hi_spring > 0: glow(c, 0, 0, 90, CYAN, 0.5 * hi_spring * A)
    c.set_line_width(5); fill(c, lerp_col("#94A3B8", CYAN, hi_spring), A)
    c.new_path()
    for k in range(0, 160):
        th = k * 0.13; r = 8 + th * 2.4
        if r > 54: break
        c.line_to(r * math.cos(th), r * math.sin(th))
    c.stroke()
    # centrifugal weight on a lever, held by a little spring
    if hi_weight > 0: glow(c, rw, 0, 70, AMBER, 0.6 * hi_weight * A)
    c.set_line_width(4); fill(c, "#94A3B8", A)
    c.new_path()
    for k in range(9):
        x = 50 + (rw - 72) * k / 8
        c.line_to(x, (-7 if k % 2 else 7) if 0 < k < 8 else 0)
    c.stroke()
    rr(c, rw - 22, -16, 44, 32, 9); fill(c, AMBER, A); c.fill()
    c.restore()
    c.arc(gx, gy, 9, 0, 2 * math.pi); fill(c, STEEL, A); c.fill()


def pawl(c, A, e, hi):
    ang = ANG_OFF + (ANG_ON - ANG_OFF) * e
    tx, ty = PV[0] + P_LEN * math.cos(ang), PV[1] + P_LEN * math.sin(ang)
    col = lerp_col("#94A3B8", GREEN, hi)
    if hi > 0: glow(c, tx, ty, 80, GREEN, 0.5 * hi * A)
    c.save(); c.translate(*PV); c.rotate(ang)
    c.move_to(-18, -16); c.line_to(P_LEN - 26, -12); c.line_to(P_LEN + 6, 4); c.line_to(P_LEN - 30, 14); c.line_to(-18, 16)
    c.close_path(); fill(c, col, A); c.fill_preserve(); c.set_line_width(3); fill(c, "#0B1220", A); c.stroke()
    c.restore()
    c.arc(PV[0], PV[1], 15, 0, 2 * math.pi); fill(c, STEEL_D, A); c.fill()
    c.arc(PV[0], PV[1], 6, 0, 2 * math.pi); fill(c, "#0B1220", A); c.fill()
    return tx, ty


def pendulum(c, A, ang, e, hi):
    # housing
    rr(c, 140, 765, 255, 250, 20); fill(c, "#111A2E", A); c.fill()
    c.set_line_width(3); fill(c, lerp_col("#334155", PURPLE, hi), A); rr(c, 140, 765, 255, 250, 20); c.stroke()
    if hi > 0: glow(c, PP[0], PP[1] + BOB_L, 110, PURPLE, 0.55 * hi * A)
    # cap pushing the pawl from below (rises with the pawl)
    pawl_ang = ANG_OFF + (ANG_ON - ANG_OFF) * e
    cap_y = PV[1] + (PP[0] - PV[0]) * math.tan(pawl_ang) + 12
    c.set_line_width(8); fill(c, STEEL_D, A); c.move_to(PP[0], PP[1]); c.line_to(PP[0], cap_y + 6); c.stroke()
    rr(c, PP[0] - 22, cap_y, 44, 14, 5); fill(c, PURPLE if hi > 0.3 else STEEL, A); c.fill()
    # rod + bob
    bx, by = PP[0] + BOB_L * math.sin(-ang) * -1, PP[1] + BOB_L * math.cos(ang)
    bx = PP[0] + BOB_L * math.sin(ang)
    c.set_line_width(7); fill(c, "#94A3B8", A); c.move_to(*PP); c.line_to(bx, by); c.stroke()
    c.arc(bx, by, 30, 0, 2 * math.pi); fill(c, lerp_col("#7C3AED", PURPLE, hi), A); c.fill()
    c.arc(bx - 9, by - 9, 9, 0, 2 * math.pi); fill(c, WHITE, 0.35 * A); c.fill()
    c.arc(PP[0], PP[1], 10, 0, 2 * math.pi); fill(c, STEEL, A); c.fill()


def strap(c, A, p, tug):
    y0 = STRAP_Y - 18
    x0 = G[0]
    c.rectangle(x0, y0, 860 - x0, 36); fill(c, STRAP, A); c.fill()
    c.set_line_width(2); fill(c, STRAP_L, A)
    c.move_to(x0, y0 + 4); c.line_to(860, y0 + 4); c.move_to(x0, y0 + 32); c.line_to(860, y0 + 32); c.stroke()
    c.save(); c.rectangle(x0, y0, 860 - x0, 36); c.clip()
    fill(c, STRAP_L, A); c.set_line_width(5)
    off = p % 70
    x = x0 - 70 + off
    while x < 1100:
        c.move_to(x, y0 + 8); c.line_to(x + 14, y0 + 28); c.stroke(); x += 70
    c.restore()
    # latch plate at the end
    lx = 830 + tug
    rr(c, lx, y0 - 22, 90, 80, 14); fill(c, STEEL, A); c.fill()
    rr(c, lx + 18, y0 - 4, 54, 44, 8); fill(c, "#0B1220", A); c.fill()


def side_car(c, A, tilt, brake, t, moving):
    cx, cy = CAR
    c.save(); c.translate(cx, cy); c.rotate(tilt)
    # speed lines behind (car faces left)
    if moving > 0:
        c.set_line_width(5); c.set_line_cap(1)
        for i, yy in enumerate((-40, -5, 30)):
            ph = (t * 3.1 + i * 0.37) % 1
            fill(c, CYAN, A * moving * (1 - ph))
            x = 175 + 40 * ph
            c.move_to(x, yy); c.line_to(x + 70, yy); c.stroke()
        c.set_line_cap(0)
    rr(c, -150, -38, 300, 72, 22); fill(c, "#2563EB", A); c.fill()
    c.move_to(-80, -36); c.line_to(-40, -86); c.line_to(70, -86); c.line_to(110, -36); c.close_path()
    fill(c, "#2563EB", A); c.fill()
    c.move_to(-62, -40); c.line_to(-34, -74); c.line_to(10, -74); c.line_to(10, -40); c.close_path(); fill(c, "#93C5FD", A); c.fill()
    c.move_to(22, -40); c.line_to(22, -74); c.line_to(64, -74); c.line_to(92, -40); c.close_path(); fill(c, "#93C5FD", A); c.fill()
    rr(c, -152, -20, 18, 14, 4); fill(c, YEL, A); c.fill()                       # headlight (front = left)
    rr(c, 136, -22, 16, 16, 4); fill(c, RED, A); c.fill()
    if brake > 0: glow(c, 150, -14, 70, RED, 0.8 * brake * A)
    for wx in (-90, 90):
        c.arc(wx, 36, 32, 0, 2 * math.pi); fill(c, "#0B1220", A); c.fill()
        c.arc(wx, 36, 13, 0, 2 * math.pi); fill(c, STEEL_D, A); c.fill()
    c.restore()


def draw(c, t):
    A = 1 - cta_amount(t)
    hook_title(c, t, "WHY DOES A YANK", "LOCK YOUR SEATBELT?", S("spool"))
    end = ease(pr(t, _t_end() - 0.1, 0.5))
    if end > 0:
        text(c, "WHY DOES A YANK", 540, 250, 74, WHITE, "black", a=A * end)
        text(c, "LOCK YOUR SEATBELT?", 540, 345, 66, YEL, "black", a=A * end)

    p = payout(t)
    phi = -p / R_WEB
    e = engaged(t)
    tug_on = ease(pr(t, wt("tip", "no") - 0.1, 0.3)) * (1 - ease(pr(t, _t_end() - 0.3, 0.3)))
    tug = tug_on * 10 * max(0, math.sin((t - wt("tip", "no")) * 7))

    def win(a0, a1, f=0.3):
        return ease(pr(t, a0, f)) * (1 - ease(pr(t, a1, f)))

    hi_spring = win(wt("spool", "springloaded") - 0.2, wt("spool", "spool") + 0.1)
    hi_spool = win(wt("spool", "spool") - 0.15, wt("spool", "ring") - 0.05)
    hi_teeth = max(win(wt("spool", "ring") - 0.15, E("spool") - 0.1), win(wt("clutch", "teeth") - 0.1, E("clutch") - 0.1))
    fling = keys(t, 0.0, [(wt("clutch", "flings") - 0.1, 0.35, 1), (S("pendulum") + 0.1, 0.4, 0)])
    hi_weight = win(wt("clutch", "weight") - 0.15, E("clutch") - 0.2)
    rw = 88 + 30 * fling
    lock_hi = max(win(wt("hook", "locks") - 0.05, S("spool") - 0.1), win(wt("clutch", "teeth") - 0.05, E("clutch") - 0.1),
                  win(wt("swing", "same") - 0.1, E("swing") - 0.1), win(wt("tip", "belt") - 0.05, _t_end() - 0.25))
    hi_pend = max(win(wt("pendulum", "tiny") - 0.15, E("pendulum") + 0.3), win(wt("swing", "swings") - 0.2, wt("swing", "jamming") + 0.3),
                  win(wt("tip", "swings") - 0.2, wt("tip", "belt")))

    # car (context for the crash triggers)
    car_a = A * win(S("pendulum") - 0.1, _t_end() - 0.2, 0.4)
    if car_a > 0:
        moving = win(S("pendulum"), wt("swing", "brake") + 0.1)
        brake = win(wt("swing", "brake") - 0.05, wt("swing", "jamming") + 0.3)
        brake = max(brake, win(wt("tip", "tips"), _t_end() - 0.3) * 0.0)
        drift = 60 * (1 - eout(pr(t, S("pendulum") - 0.1, 0.6)))
        c.save(); c.translate(drift, 0)
        side_car(c, car_a, car_tilt(t), brake, t, moving)
        c.restore()
        fa = win(wt("swing", "brake") - 0.1, wt("swing", "jamming"))
        if fa > 0:
            arrow(c, CAR[0] - 175, CAR[1] - 10, CAR[0] - 175 - 150 * eout(pr(t, wt("swing", "brake"), 0.5)), CAR[1] - 10, RED, A * fa, lw=12, head=30)
            text(c, "FORWARD", CAR[0] - 255, CAR[1] - 50, 30, RED, "black", a=A * fa)

    c.save(); c.translate(MC[0], MC[1]); safe_scale(c, SC, SC); c.translate(-G[0], -G[1])
    strap(c, A, p, tug)
    spool(c, A, phi, rw, hi_spring, hi_teeth, hi_spool, hi_weight)
    pendulum(c, A, pend_angle(t), e, hi_pend)
    tx, ty = pawl(c, A, e, lock_hi)

    # spring pull-back arrow on the strap
    sa = win(wt("spool", "winds") - 0.1, wt("spool", "ring"))
    if sa > 0:
        k = eout(pr(t, wt("spool", "winds") - 0.1, 0.8))
        arrow(c, 820, STRAP_Y + 60, 820 - 150 * k, STRAP_Y + 60, CYAN, A * sa, lw=10, head=26)

    # spin streaks while the spool whips round
    spin = win(wt("clutch", "spins") - 0.1, wt("clutch", "teeth"), 0.2)
    if spin > 0:
        c.set_line_width(8); c.set_line_cap(1)
        for k in range(3):
            a0 = -t * 9 + k * 2.09
            fill(c, AMBER, 0.6 * A * spin)
            c.arc_negative(G[0], G[1], R_TIP + 28, a0, a0 - 0.7); c.stroke()
            c.new_path()
        c.set_line_cap(0)

    # weight -> pawl push hint
    ha = win(wt("clutch", "pushing") - 0.1, wt("clutch", "teeth") + 0.2)
    if ha > 0:
        c.set_line_width(5); c.set_dash([14, 10]); fill(c, AMBER, A * ha)
        c.move_to(G[0] - 60, G[1] - 40); c.line_to(tx + 18, ty - 6); c.stroke(); c.set_dash([])

    c.restore()
    # pull arrows (hand on the strap), screen space
    SY = M(0, STRAP_Y)[1]
    def pull_arrow(a0, a1, length, col):
        a_ = win(a0, a1, 0.2)
        if a_ > 0:
            k = eout(pr(t, a0, 0.4))
            arrow(c, 780, SY - 95, 780 + length * k, SY - 95, col, A * a_, lw=12, head=30)
    pull_arrow(0.3, wt("hook", "glides") + 0.4, 110, GREEN)
    pull_arrow(wt("hook", "yank") - 0.1, wt("hook", "why"), 200, RED)
    pull_arrow(wt("clutch", "yank") - 0.1, wt("clutch", "teeth"), 200, RED)
    pull_arrow(wt("tip", "no") - 0.1, _t_end() - 0.3, 110, GREEN)

    # lock icon / question mark on the right
    lp_ = max(pr(t, wt("hook", "locks") - 0.05, 0.35) * (t < S("spool") - 0.1),
              pr(t, wt("clutch", "teeth") - 0.05, 0.35) * (t < E("clutch") - 0.1),
              pr(t, wt("swing", "same") - 0.1, 0.35) * (t < E("swing") - 0.1),
              pr(t, wt("tip", "belt") - 0.05, 0.35) * (t < _t_end() - 0.25))
    if lock_hi > 0:
        glow(c, 930, 600, 110, GREEN, 0.45 * lock_hi * A)
        lock_icon(c, 930, 610, 1.25 * back(lp_), 0, GREEN, a=A * lock_hi)
    qa = win(wt("hook", "why") - 0.15, S("spool") + 0.2)
    qa = max(qa, ease(pr(t, _t_end() + 0.2, 0.4)))
    qa0 = A * (1 - ease(pr(t, 0.6, 0.4)))         # first frame shows the question too
    q = max(qa, qa0) * (1 - lock_hi)
    if q > 0:
        glow(c, 930, 590, 90, AMBER, 0.4 * q * A)
        text(c, "?", 930, 635, 130, AMBER, "black", a=A * q)

    # ---- pills ----
    def P(lab, lid, w, until, col, bg, size=32, nth=0):
        pp = pr(t, wt(lid, w, nth) - 0.2, 0.4)
        a_ = A * ease(pp) * (1 - ease(pr(t, until - 0.3, 0.3)))
        pill(c, lab, 540, 470, size, bg, col, a=a_, sc=back(pp), pad=22, outline=col)

    P("SLOW PULL: IT GLIDES", "hook", "slowly", wt("hook", "yank"), GREEN, "#052E2B")
    P("YANK: IT LOCKS", "hook", "yank", S("spool") + 0.2, RED, "#2A0E12", 34)
    P("SPRING-LOADED SPOOL", "spool", "springloaded", wt("spool", "ring"), CYAN, DARK)
    P("RING OF TEETH", "spool", "ring", S("clutch") + 0.2, AMBER, DARK, 34)
    P("SPOOL SPINS FAST", "clutch", "spins", wt("clutch", "weight"), AMBER, DARK)
    P("WEIGHT FLINGS OUT", "clutch", "weight", wt("clutch", "pushing"), AMBER, DARK)
    P("HOOK INTO THE TEETH", "clutch", "pushing", S("pendulum") + 0.2, GREEN, "#052E2B")
    P("A CRASH MAY NOT YANK", "pendulum", "crashes", wt("pendulum", "second"), RED, "#2A0E12")
    P("SECOND TRIGGER", "pendulum", "second", wt("pendulum", "tiny"), PURPLE, DARK, 34)
    P("TINY PENDULUM", "pendulum", "tiny", S("swing") + 0.2, PURPLE, DARK, 34)
    P("BRAKE HARD", "swing", "brake", wt("swing", "swings"), RED, "#2A0E12", 34)
    P("PENDULUM SWINGS", "swing", "swings", wt("swing", "jamming"), PURPLE, DARK)
    P("SAME HOOK: LOCKED", "swing", "jamming", S("tip") + 0.2, GREEN, "#052E2B")
    P("CAR TIPS OVER", "tip", "tips", wt("tip", "swings"), RED, "#2A0E12", 34)
    P("PENDULUM SWINGS", "tip", "swings", wt("tip", "belt"), PURPLE, DARK)
    P("BELT LOCKS", "tip", "belt", wt("tip", "no"), GREEN, "#052E2B", 34)
    P("EVEN IF YOU PULL SLOWLY", "tip", "no", _t_end(), GREEN, "#052E2B", 30)

    for lid, lab, col in (("spool", "INSIDE THE REEL", CYAN), ("clutch", "TRIGGER 1: THE YANK", AMBER),
                          ("pendulum", "TRIGGER 2", PURPLE), ("swing", "HARD BRAKING", RED)):
        scene_label(c, t, lid, lab, col)
    ra = A * ease(pr(t, S("tip"), 0.35)) * (1 - ease(pr(t, _t_end() - 0.2, 0.3)))
    if ra > 0:
        pill(c, "ROLLOVER", 540, 200, 38, DARK, RED, a=ra, sc=0.9 + 0.1 * back(pr(t, S("tip"), 0.35)), pad=30, outline=RED)


def SFX():
    return [(wt("hook", "slowly") - 0.1, "tick"), (wt("hook", "yank") - 0.05, "rise"), (wt("hook", "locks") - 0.05, "ok"),
            (wt("hook", "why") - 0.1, "blip"),
            (wt("spool", "springloaded") - 0.1, "pop"), (wt("spool", "ring") - 0.1, "ping"),
            (wt("clutch", "yank") - 0.05, "rise"), (wt("clutch", "weight") - 0.1, "blip"), (wt("clutch", "teeth") - 0.05, "ok"),
            (wt("pendulum", "crashes") - 0.1, "warn"), (wt("pendulum", "second") - 0.1, "pop"), (wt("pendulum", "tiny") - 0.1, "ping"),
            (wt("swing", "brake") - 0.1, "low"), (wt("swing", "swings") - 0.1, "tick"), (wt("swing", "jamming") - 0.05, "ok"),
            (wt("tip", "tips") - 0.1, "rumble"), (wt("tip", "belt") - 0.05, "success"), (wt("tip", "pull") + 0.2, "resolve")]
