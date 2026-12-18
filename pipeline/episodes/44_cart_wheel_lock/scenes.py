"""Episode 44: Push a shopping cart too far and a wheel freezes. (A wire buried around the lot carries a faint,
low-frequency signal. A coil in the wheel picks it up only when it rolls right over the wire; the wheel's electronics
then run a small motor that drives a brake inside the wheel. It stays locked until staff unlock it with a remote.)"""
from hm.core import *
from hm.props import *
import hm.core as core

DARK = "#0F172A"
METAL = "#CBD5E1"
STEEL = "#94A3B8"
PIPE = "#475569"
COPPER = "#F59E0B"
ASPH = "#1E293B"

GY = 1180            # ground line
WX = 760             # buried wire x (edge of the lot)
WY = 1250            # buried wire y
WR = 34              # wheel radius
FRONT = 130          # front wheel offset from cart centre
SPEED = 110.0        # px / s
LENS = (540, 720, 250)


def win(t, a0, a1, d=0.3):
    return ease(pr(t, a0 - 0.15, d)) * (1 - ease(pr(t, a1 - 0.15, d)))


def stop_x():
    return WX - FRONT


def cart_state(t):
    """returns (centre x, alpha, locked 0..1, jolt) for the main side view"""
    T = core.TOTAL
    t_hit = wt("hook", "freezes")
    if t < S("weak"):
        if t < t_hit: return stop_x() - SPEED * (t_hit - t), 1.0, 0.0, 0.0
        return stop_x(), 1.0, 1.0, math.exp(-7 * (t - t_hit)) * math.sin(22 * (t - t_hit))
    t_w = wt("weak", "wire") - 0.05
    if t < S("stuck") + 3.0 and t < wt("stuck", "remote") + 0.3:
        if t < t_w:
            a = ease(pr(t, S("weak") - 0.05, 0.3))
            x0 = stop_x() - SPEED * 1.0 * (t_w - S("weak"))
            if t < S("weak") + 0.25: return stop_x(), 1 - ease(pr(t, S("weak") - 0.3, 0.25)), 1.0, 0.0
            return lerp(x0, stop_x(), (t - S("weak")) / (t_w - S("weak"))), a, 0.0, 0.0
        lk = 1.0 if t < wt("stuck", "unlocks") + 0.1 else 1 - pr(t, wt("stuck", "unlocks") + 0.1, 0.3)
        return stop_x(), 1.0, lk, math.exp(-7 * (t - t_w)) * math.sin(22 * (t - t_w))
    t_back = wt("stuck", "remote") + 0.3
    if t < t_back + 1.0:   # worker wheels it back toward the store
        return stop_x() - 900 * eio(pr(t, t_back, 1.0)), 1.0, 0.0, 0.0
    return stop_x() - SPEED * (T + 3.0 - t), 1.0, 0.0, 0.0


def wheel(c, x, y, r, ang, a, col=STEEL):
    c.arc(x, y, r, 0, 2 * math.pi); fill(c, "#0B1220", a); c.fill_preserve()
    c.set_line_width(r * 0.32); fill(c, "#334155", a); c.stroke()
    c.set_line_width(max(2, r * 0.08)); fill(c, col, a)
    for k in range(3):
        an = ang + k * 2 * math.pi / 3
        c.move_to(x, y); c.line_to(x + math.cos(an) * r * 0.75, y + math.sin(an) * r * 0.75); c.stroke()
    c.arc(x, y, r * 0.2, 0, 2 * math.pi); fill(c, METAL, a); c.fill()


def cart(c, cx, a, locked, jolt, t, roll):
    if a <= 0: return
    c.save(); c.translate(cx, GY); c.rotate(-0.03 * jolt); c.translate(-cx, -GY)
    c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND)
    top, bot = 760, 990
    tl, tr_, bl, br = cx - 210, cx + 220, cx - 150, cx + 175
    # basket body
    c.move_to(tl, top); c.line_to(tr_, top); c.line_to(br, bot); c.line_to(bl, bot); c.close_path()
    fill(c, "#0B1426", 0.85 * a); c.fill_preserve(); c.set_line_width(9); fill(c, METAL, a); c.stroke()
    # wire mesh
    c.set_line_width(3); fill(c, STEEL, 0.6 * a)
    for k in range(1, 9):
        f = k / 9
        c.move_to(lerp(tl, tr_, f), top); c.line_to(lerp(bl, br, f), bot); c.stroke()
    for k in range(1, 5):
        f = k / 5; y = lerp(top, bot, f)
        c.move_to(lerp(tl, bl, f), y); c.line_to(lerp(tr_, br, f), y); c.stroke()
    # handle
    c.set_line_width(9); fill(c, METAL, a)
    c.move_to(tl, top); c.line_to(cx - 275, 700); c.stroke()
    c.set_line_width(22); fill(c, RED, a); c.move_to(cx - 290, 690); c.line_to(cx - 262, 712); c.stroke()
    # frame + legs + bottom rack
    c.set_line_width(9); fill(c, METAL, a)
    rx, fx = cx - 150, cx + FRONT
    c.move_to(bl + 10, bot); c.line_to(rx, GY - WR - 22); c.stroke()
    c.move_to(br - 10, bot); c.line_to(fx, GY - WR - 22); c.stroke()
    c.move_to(rx - 10, GY - WR - 22); c.line_to(fx + 10, GY - WR - 22); c.stroke()
    c.set_line_width(5)
    c.move_to(rx + 20, GY - WR - 52); c.line_to(fx - 20, GY - WR - 52); c.stroke()
    # wheels
    for x in (rx, fx):
        rr(c, x - 14, GY - WR - 26, 28, 22, 5); fill(c, PIPE, a); c.fill()
    wheel(c, rx, GY - WR, WR, roll, a)
    ang_f = roll if locked < 0.5 else roll_at_lock[0]
    wheel(c, fx, GY - WR, WR, ang_f, a, RED if locked > 0.5 else STEEL)
    c.restore()


roll_at_lock = [0.0]


def ground(c, t, a):
    rr(c, -20, GY, 1120, 150, 0); fill(c, ASPH, a); c.fill()
    c.set_line_width(5); fill(c, "#475569", a); c.move_to(0, GY); c.line_to(1080, GY); c.stroke()
    # dirt layer
    rr(c, -20, GY + 40, 1120, 110, 0); fill(c, "#1A1F2E", a); c.fill()
    for i in range(30):
        x = (i * 137) % 1080; y = GY + 60 + (i * 53) % 80
        c.arc(x, y, 3 + i % 3, 0, 2 * math.pi); fill(c, "#2B3245", a); c.fill()
    # painted edge line on the asphalt (visible from frame 0)
    c.set_line_width(8); fill(c, YEL, 0.55 * a); c.set_dash([16, 12])
    c.move_to(WX - 40, GY + 6); c.line_to(WX + 40, GY + 6); c.stroke(); c.set_dash([])


def store(c, a):
    # store front on the left, lamp post on the right: sets the scene
    rr(c, -40, 560, 120, 620, 0); fill(c, "#13203A", a); c.fill()
    rr(c, -40, 540, 140, 40, 8); fill(c, "#1D4ED8", a); c.fill()
    rr(c, 10, 900, 60, 280, 6); fill(c, "#FDE68A", 0.18 * a); c.fill()
    c.set_line_width(10); fill(c, PIPE, a); c.move_to(990, GY); c.line_to(990, 640); c.line_to(940, 640); c.stroke()
    rr(c, 900, 632, 60, 18, 6); fill(c, "#FDE68A", a); c.fill()
    glow(c, 930, 700, 140, "#FDE68A", 0.12 * a)


def buried_wire(c, t, a, rings, rmax=150, col=AMBER):
    if a <= 0: return
    glow(c, WX, WY, 70, col, 0.7 * a)
    c.arc(WX, WY, 15, 0, 2 * math.pi); fill(c, COPPER, a); c.fill_preserve()
    c.set_line_width(4); fill(c, "#FDE68A", a); c.stroke()
    if rings > 0:
        for k in range(3):
            f = (t * 1.1 + k / 3) % 1
            c.set_line_width(5); fill(c, col, a * rings * (1 - f) * 0.9)
            c.arc(WX, WY, 20 + rmax * f, 0, 2 * math.pi); c.stroke()


def lot_map(c, t, a, sig):
    """top view inset: store, lot, wire around the edge"""
    if a <= 0: return
    x0, y0, w, h = 250, 420, 580, 300
    rr(c, x0 - 20, y0 - 20, w + 40, h + 40, 26); fill(c, DARK, 0.96 * a); c.fill_preserve()
    c.set_line_width(4); fill(c, PIPE, a); c.stroke()
    rr(c, x0, y0, w, h, 14); fill(c, ASPH, a); c.fill()
    rr(c, x0 + 190, y0 + 14, 200, 60, 8); fill(c, "#1D4ED8", a); c.fill()
    text(c, "STORE", x0 + 290, y0 + 56, 28, WHITE, "xbold", a=a)
    for k in range(6):
        c.set_line_width(4); fill(c, WHITE, 0.35 * a)
        x = x0 + 70 + k * 88; c.move_to(x, y0 + 130); c.line_to(x, y0 + 200); c.stroke()
    # perimeter wire, drawn on as it is named
    pts = [(x0 + 12, y0 + 12), (x0 + w - 12, y0 + 12), (x0 + w - 12, y0 + h - 12), (x0 + 12, y0 + h - 12)]
    per = 2 * (w + h - 48)
    draw_p = ease(pr(t, wt("wire", "around") - 0.1, 0.8))
    c.set_line_width(7); fill(c, AMBER, a); c.set_line_cap(cairo.LINE_CAP_ROUND)
    left = per * draw_p
    c.move_to(*pts[0])
    for i in range(4):
        p, q = pts[i], pts[(i + 1) % 4]
        seg = math.hypot(q[0] - p[0], q[1] - p[1])
        if left <= 0: break
        f = min(1, left / seg); c.line_to(*lp(p, q, f)); left -= seg
    c.stroke()
    if sig > 0:   # pulses running along the wire
        for k in range(6):
            d = ((t * 260) + k * per / 6) % per
            for i in range(4):
                p, q = pts[i], pts[(i + 1) % 4]
                seg = math.hypot(q[0] - p[0], q[1] - p[1])
                if d <= seg:
                    x, y = lp(p, q, d / seg); glow(c, x, y, 30, YEL, 0.9 * a * sig)
                    c.arc(x, y, 8, 0, 2 * math.pi); fill(c, "#FFFFFF", a * sig); c.fill(); break
                d -= seg
    # tiny cart icon stuck at the edge
    cx, cy = x0 + w - 12, y0 + 235
    rr(c, cx - 22, cy - 14, 44, 28, 6); fill(c, METAL, a); c.fill()
    c.set_line_cap(cairo.LINE_CAP_BUTT)


def lens_bg(c, a, col):
    x, y, r = LENS
    c.arc(x, y, r, 0, 2 * math.pi); fill(c, "#0B1426", 0.97 * a); c.fill_preserve()
    c.set_line_width(8); fill(c, col, a); c.stroke()


def lens_link(c, a, col, cx):
    x, y, r = LENS
    fx = cx + FRONT
    c.set_line_width(5); fill(c, col, 0.7 * a)
    for s_ in (-1, 1):
        c.move_to(x + s_ * r * 0.5, y + r * 0.87); c.line_to(fx + s_ * WR * 1.4, GY - WR); c.stroke()
    c.arc(fx, GY - WR, WR * 1.6, 0, 2 * math.pi); c.set_line_width(6); fill(c, col, a); c.stroke()


def big_wheel(c, t, a, ang, coil_hi, coil_on, motor, brake, locked):
    """cutaway of the front wheel inside the lens"""
    x, y, _ = LENS
    y += 20
    R = 175
    c.arc(x, y, R, 0, 2 * math.pi); fill(c, "#111827", a); c.fill_preserve()
    c.set_line_width(46); fill(c, "#334155", a); c.stroke()
    # tread marks rotate with the wheel
    c.set_line_width(8); fill(c, "#1E293B", a)
    for k in range(16):
        an = ang + k * math.pi / 8
        c.move_to(x + math.cos(an) * (R - 18), y + math.sin(an) * (R - 18))
        c.line_to(x + math.cos(an) * (R + 18), y + math.sin(an) * (R + 18)); c.stroke()
    # inner rim (the brake rubs on this)
    c.arc(x, y, R - 40, 0, 2 * math.pi); c.set_line_width(10); fill(c, RED if locked > 0.5 else STEEL, a); c.stroke()
    # hub electronics: board + coil + motor (fixed inside the hub, wheel spins around them)
    rr(c, x - 95, y - 40, 120, 80, 10); fill(c, "#065F46", a); c.fill()
    for k in range(3):
        rr(c, x - 80 + k * 34, y - 18, 24, 36, 4); fill(c, "#0F172A", a); c.fill()
    text(c, "CHIP", x - 35, y + 62, 22, MUTED, "xbold", a=a)
    # coil: loops of copper wire
    if coil_hi > 0: glow(c, x - 35, y - 90, 110, COPPER, 0.8 * coil_hi * a)
    for k in range(5):
        c.save(); c.translate(x - 35, y - 88); safe_scale(c, 1, 0.38)
        c.arc(0, 0, 58 - k * 3, 0, 2 * math.pi); c.restore()
        c.set_line_width(6); fill(c, lerp_col(COPPER, "#FDE68A", coil_on), a); c.stroke()
        c.translate(0, 0)
    # motor
    mx, my = x + 70, y - 10
    rr(c, mx - 10, my - 36, 70, 72, 12); fill(c, PIPE, a); c.fill()
    if motor > 0: glow(c, mx + 25, my, 70, GREEN, 0.6 * motor * a)
    c.save(); c.translate(mx + 25, my); c.rotate(t * 14 * motor)
    for k in range(6):
        c.rotate(math.pi / 3); rr(c, -6, -26, 12, 16, 3); fill(c, METAL, a); c.fill()
    c.arc(0, 0, 16, 0, 2 * math.pi); fill(c, METAL, a); c.fill(); c.restore()
    # brake shoe driven outwards to the rim
    bx = lerp(mx + 62, x + R - 58, brake)
    c.set_line_width(10); fill(c, STEEL, a); c.move_to(mx + 60, my); c.line_to(bx, my); c.stroke()
    rr(c, bx - 4, my - 48, 22, 96, 6); fill(c, RED, a); c.fill()


def draw(c, t):
    A = 1 - cta_amount(t)
    T = core.TOTAL
    cx, ca, locked, jolt = cart_state(t)
    roll = (cx / WR)
    if locked > 0.5 and t < S("weak"): roll_at_lock[0] = (stop_x()) / WR
    elif locked > 0.5: roll_at_lock[0] = stop_x() / WR

    store(c, A)
    ground(c, t, A)

    # ---- buried wire: hidden in the hook, revealed on "buried" ----
    rev = max(ease(pr(t, wt("wire", "buried") - 0.1, 0.35)) * (1 - ease(pr(t, S("loop") + 0.2, 0.4))),
              0.0)
    rings = max(win(t, wt("wire", "signal"), S("coil") + 0.2), win(t, S("weak"), S("lock") + 0.1),
                win(t, S("stuck"), wt("stuck", "unlocks")))
    weakR = win(t, S("weak"), S("lock") + 0.1)
    buried_wire(c, t, A * rev, rings, rmax=lerp(150, 95, weakR))
    if rev > 0 and t < S("coil"):
        pill(c, "BURIED WIRE", WX, GY + 160, 30, DARK, AMBER, a=A * win(t, wt("wire", "buried"), wt("wire", "faint")), outline=AMBER, pad=18,
             sc=back(pr(t, wt("wire", "buried") - 0.15, 0.35)))

    # ---- cart ----
    cart(c, cx, A * ca, locked, jolt, t, roll)

    # signal reaching the wheel when it is right on top of the wire
    fx = cx + FRONT
    near = math.exp(-((fx - WX) / 70.0) ** 2) * ca
    if t >= S("weak") and t < S("lock") + 0.2:
        # signal meter
        a = A * win(t, S("weak") + 0.2, S("lock") + 0.1)
        lv = near
        rr(c, 260, 440, 560, 54, 27); fill(c, DARK, a); c.fill_preserve(); c.set_line_width(4); fill(c, PIPE, a); c.stroke()
        rr(c, 268, 448, max(38, 544 * lv), 38, 19); fill(c, GREEN if lv > 0.8 else AMBER, a); c.fill()
        c.set_line_width(4); fill(c, WHITE, a); c.move_to(268 + 544 * 0.8, 430); c.line_to(268 + 544 * 0.8, 504); c.stroke()
        text(c, "SIGNAL THE WHEEL HEARS", 540, 560, 30, MUTED, "xbold", a=a)
        if near > 0.3:
            waves(c, fx, GY + 10, -math.pi / 2 + 1.2, AMBER, t, A * near, n=3, r0=20, r1=70, spread=0.5)
        wk = win(t, wt("weak", "weak"), wt("weak", "right"))
        if wk > 0: pill(c, "WEAK ON PURPOSE", WX, GY + 160, 30, DARK, AMBER, a=A * wk, outline=AMBER, pad=18,
                        sc=back(pr(t, wt("weak", "weak") - 0.15, 0.35)))
        ov = win(t, wt("weak", "right"), S("lock") + 0.1)
        if ov > 0: pill(c, "RIGHT OVER THE WIRE", WX - 60, GY + 160, 30, DARK, GREEN, a=A * ov, outline=GREEN, pad=18,
                        sc=back(pr(t, wt("weak", "right") - 0.15, 0.35)))
        if t < wt("weak", "wire"):
            hr = win(t, wt("weak", "hears") - 0.2, wt("weak", "wire"))
            if hr > 0 and near < 0.3: cross(c, fx, GY - WR - 80, 50, RED, a=A * hr * 0.8, lw=10)

    # lock badge over the front wheel
    lb = max(win(t, wt("hook", "freezes"), wt("hook", "how") + 0.05), win(t, S("stuck"), wt("stuck", "remote") + 0.6),
             win(t, wt("weak", "wire"), S("lock") + 0.1))
    if lb > 0:
        op = ease(pr(t, wt("stuck", "unlocks") + 0.1, 0.3)) if t > S("stuck") else 0
        col = GREEN if op > 0.5 else RED
        glow(c, fx, GY - WR, 90, col, 0.6 * A * lb)
        sc = back(pr(t, wt("hook", "freezes") - 0.1, 0.35)) if t < S("wire") else 1.0
        lock_icon(c, fx, GY - WR - 130, 1.1 * sc, op, col, a=A * lb)

    # ---- hook ----
    hook_title(c, t, "PUSH A CART TOO FAR...", "WHY DOES IT FREEZE?", S("wire"))
    if t < wt("hook", "freezes"):
        for k in range(3):   # motion lines behind the moving cart
            f = (t * 2.5 + k / 3) % 1
            c.set_line_width(6); fill(c, WHITE, A * 0.4 * (1 - f))
            y = 820 + k * 70; c.move_to(cx - 300 - 40 * f, y); c.line_to(cx - 230 - 40 * f, y); c.stroke()
    q = win(t, wt("hook", "how"), S("wire") + 0.1)
    if q > 0:
        p = 1 + 0.06 * math.sin(t * 8)
        c.arc(WX, GY + 70, 60 * p, 0, 2 * math.pi); fill(c, DARK, 0.92 * A * q); c.fill_preserve()
        c.set_line_width(6); fill(c, YEL, A * q); c.stroke()
        text(c, "?", WX, GY + 103, 88, YEL, "black", a=A * q)
    if t < 2.0:
        pill(c, "EDGE OF THE LOT", WX + 120, GY + 160, 28, DARK, YEL, a=A * (1 - ease(pr(t, 1.6, 0.3))), outline=YEL, pad=18)

    # ---- wire: top-view map ----
    mp = win(t, wt("wire", "around") - 0.1, S("coil") + 0.1)
    lot_map(c, t, A * mp, ease(pr(t, wt("wire", "signal") - 0.1, 0.3)))
    sg = win(t, wt("wire", "faint"), S("coil") + 0.1)
    if sg > 0: pill(c, "FAINT, LOW-FREQUENCY SIGNAL", 690, GY + 160, 30, DARK, YEL, a=A * sg, outline=YEL, pad=18,
                    sc=back(pr(t, wt("wire", "faint") - 0.15, 0.35)))

    # ---- coil + lock: cutaway lens of the front wheel ----
    lz = max(win(t, S("coil") + 0.05, S("weak") + 0.05), win(t, S("lock") + 0.05, S("stuck") + 0.05))
    if lz > 0:
        col = COPPER if t < S("weak") + 0.5 else RED
        lens_link(c, A * lz, col, cx)
        lens_bg(c, A * lz, col)
        if t < S("weak") + 0.5:
            ang = t * 2.2
            hi = win(t, wt("coil", "coil"), wt("coil", "listens"))
            on = win(t, wt("coil", "listens"), S("weak") + 0.1)
            big_wheel(c, t, A * lz, ang, max(hi, on), on, 0, 0, 0)
            x, y, _ = LENS
            if on > 0: waves(c, x - 35, y + 230, -math.pi / 2, AMBER, t, A * lz * on, n=3, r0=40, r1=150, spread=0.45)
            PL_ = win(t, wt("coil", "coil"), S("weak") + 0.1)
            if PL_ > 0: pill(c, "COIL", x - 35, y - 160, 30, DARK, COPPER, a=A * PL_ * lz, outline=COPPER, pad=18,
                              sc=back(pr(t, wt("coil", "coil") - 0.15, 0.35)))
            if on > 0: pill(c, "LISTENING", x, 1060, 32, DARK, AMBER, a=A * on * lz, outline=AMBER, pad=20,
                            sc=back(pr(t, wt("coil", "listens") - 0.15, 0.35)))
        else:
            t_b = wt("lock", "brake") - 0.1
            t_l = wt("lock", "locked") - 0.1
            mot = win(t, wt("lock", "motor") - 0.1, t_l + 0.2)
            br = ease(pr(t, t_b, 0.45))
            spin = 3.0 * (1 - ease(pr(t, t_b + 0.2, 0.6)))
            # integrate rotation: angle = 3*t until braking, then decelerate
            tb = t_b + 0.2
            ang = 3.0 * min(t, tb) + (3.0 * 0.3 * ease(pr(t, tb, 0.6)) if t > tb else 0)
            big_wheel(c, t, A * lz, ang, 0, 0.3, mot, br, 1.0 if t > t_l else 0.0)
            x, y, _ = LENS
            mp_ = win(t, wt("lock", "motor"), S("stuck") + 0.1)
            if mp_ > 0: pill(c, "MOTOR", x + 95, y - 110, 30, DARK, GREEN, a=A * mp_ * lz, outline=GREEN, pad=18,
                              sc=back(pr(t, wt("lock", "motor") - 0.15, 0.35)))
            bp = win(t, wt("lock", "brake"), S("stuck") + 0.1)
            if bp > 0: pill(c, "BRAKE", x + 130, y + 130, 30, DARK, RED, a=A * bp * lz, outline=RED, pad=18,
                            sc=back(pr(t, wt("lock", "brake") - 0.15, 0.35)))
            lk = win(t, wt("lock", "locked"), S("stuck") + 0.1)
            if lk > 0:
                r = pr(t, t_l + 0.1, 0.5)
                if r < 1:
                    c.arc(x, y + 20, 180 + 120 * eout(r), 0, 2 * math.pi); c.set_line_width(10); fill(c, RED, A * (1 - r)); c.stroke()
                pill(c, "LOCKED", x, 1060, 40, DARK, RED, a=A * lk * lz, outline=RED, pad=26, sc=back(pr(t, t_l, 0.35)))

    # ---- stuck: worker's remote ----
    rm = win(t, wt("stuck", "worker"), wt("stuck", "remote") + 1.0)
    if rm > 0:
        rx, ry = 860, 560 + 20 * math.sin(t * 3)
        c.save(); c.translate(rx, ry); safe_scale(c, back(pr(t, wt("stuck", "worker") - 0.15, 0.35)), back(pr(t, wt("stuck", "worker") - 0.15, 0.35)))
        rr(c, -48, -90, 96, 180, 22); fill(c, "#1F2937", A * rm); c.fill_preserve(); c.set_line_width(5); fill(c, CYAN, A * rm); c.stroke()
        rr(c, -32, -70, 64, 50, 8); fill(c, "#0EA5E9", 0.5 * A * rm); c.fill()
        for k in range(2):
            c.arc(-16 + k * 32, 20, 14, 0, 2 * math.pi); fill(c, GREEN if k == 0 else RED, A * rm); c.fill()
        c.restore()
        ub = win(t, wt("stuck", "unlocks") - 0.1, wt("stuck", "remote") + 0.8)
        if ub > 0:
            dashed_beam(c, (rx - 40, ry + 60), (fx + 30, GY - WR - 150), CYAN, t, A * ub, prog=eout(pr(t, wt("stuck", "unlocks") - 0.1, 0.3)))
        wp = win(t, wt("stuck", "worker"), wt("stuck", "remote") + 0.8)
        pill(c, "STAFF REMOTE", rx - 30, 440, 30, DARK, CYAN, a=A * wp, outline=CYAN, pad=18, sc=back(pr(t, wt("stuck", "worker") - 0.15, 0.35)))
        un = win(t, wt("stuck", "unlocks") + 0.1, wt("stuck", "remote") + 0.8)
        if un > 0: pill(c, "UNLOCKED", 420, 600, 36, DARK, GREEN, a=A * un, outline=GREEN, pad=22, sc=back(pr(t, wt("stuck", "unlocks"), 0.35)))
    st = win(t, S("stuck"), wt("stuck", "worker"))
    if st > 0: pill(c, "STILL LOCKED", 420, 600, 36, DARK, RED, a=A * st, outline=RED, pad=22)

    # ---- loop: invisible fence ----
    fz = win(t, wt("loop", "invisible") - 0.1, T - 0.7, 0.4)
    if fz > 0:
        for k in range(10):
            y = 480 + k * 70
            sh = 0.5 + 0.5 * math.sin(t * 6 + k * 0.8)
            c.set_line_width(6); fill(c, AMBER, A * fz * (0.35 + 0.5 * sh))
            c.move_to(WX, y); c.line_to(WX, y + 40); c.stroke()
        glow(c, WX, 830, 260, AMBER, 0.15 * A * fz)
        buried_wire(c, t, A * fz, 1.0, rmax=110)
        pill(c, "INVISIBLE FENCE", WX - 60, 430, 36, DARK, AMBER, a=A * win(t, wt("loop", "invisible"), wt("loop", "next")), outline=AMBER, pad=22,
             sc=back(pr(t, wt("loop", "invisible") - 0.15, 0.35)))
    back_ = ease(pr(t, wt("loop", "next") - 0.1, 0.4))
    if back_ > 0:
        text(c, "PUSH A CART TOO FAR...", 540, 250, 74, WHITE, "black", a=A * back_)
        text(c, "WHY DOES IT FREEZE?", 540, 345, 66, YEL, "black", a=A * back_)

    for lid, lab, col in (("wire", "THE INVISIBLE LINE", AMBER), ("coil", "INSIDE THE WHEEL", COPPER), ("weak", "ONLY AT THE EDGE", GREEN),
                          ("lock", "THE LOCK", RED), ("stuck", "GETTING IT BACK", CYAN)):
        scene_label(c, t, lid, lab, col)


def SFX():
    return [(wt("hook", "freezes"), "warn"), (wt("hook", "how") - 0.1, "blip"),
            (wt("wire", "buried") - 0.1, "pop"), (wt("wire", "around"), "rise"), (wt("wire", "faint") - 0.1, "ping"),
            (wt("coil", "coil") - 0.1, "blip"), (wt("coil", "listens") - 0.1, "wake"),
            (wt("weak", "weak") - 0.1, "low"), (wt("weak", "wire") - 0.05, "ok"),
            (wt("lock", "motor") - 0.1, "rumble"), (wt("lock", "brake") - 0.1, "tick"), (wt("lock", "locked") - 0.1, "warn"),
            (wt("stuck", "worker") - 0.1, "pop"), (wt("stuck", "unlocks") - 0.1, "success"),
            (wt("loop", "invisible") - 0.1, "rise")]
