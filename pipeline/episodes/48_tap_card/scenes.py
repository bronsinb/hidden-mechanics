"""Episode 48: Your tap-to-pay card has no battery. So how does it talk to the reader? (Inside the plastic is a wire
loop joined to a chip. The reader's magnetic field alternates at 13.56 MHz; near the reader it induces a current in the
loop, which powers the chip. The chip answers with a cryptogram unique to that transaction. Away from the reader, it is
unpowered again.)"""
from hm.core import *
from hm.props import *
import hm.core as core

DARK = "#0F172A"
COPPER = "#FB923C"
CARD = "#4338CA"
CARD_D = "#312E81"
CW, CH = 600, 378            # card size at scale 1
CHIP = (-150, 0)             # chip, in card coordinates
RX, RY, RW, RH = 330, 960, 420, 360   # reader body
HOME = (540, 640, 1.0)       # card x, y, scale at rest
NEAR = (540, 725, 1.0)       # card held at the reader
BIG = (540, 860, 1.5)        # x-ray close-up


def win(t, a0, a1, d=0.3):
    return ease(pr(t, a0 - 0.15, d)) * (1 - ease(pr(t, a1 - 0.15, d)))


def sc_in(t, t0):
    return back(pr(t, t0 - 0.15, 0.35))


def tag(c, t, s, x, y, col, t0, t1, a, size=32):
    w = win(t, t0 - 0.05, t1)
    if w > 0: pill(c, s, x, y, size, DARK, col, a=a * w, outline=col, pad=20, sc=sc_in(t, t0))


# ---------------- props ----------------
def rect_pt(hw, hh, f):
    """point at fraction f around a rectangle outline (clockwise from the chip side)"""
    per = 4 * (hw + hh)
    d = (f % 1) * per
    if d < hh: return -hw, -d
    d -= hh
    if d < 2 * hw: return -hw + d, -hh
    d -= 2 * hw
    if d < 2 * hh: return hw, -hh + d
    d -= 2 * hh
    if d < 2 * hw: return hw - d, hh
    return -hw, hh - (d - 2 * hw)


def card(c, x, y, s, a, t, xray=0.0, wire=1.0, chip=1.0, power=0.0, awake=0.0, ang=0.0, col=CARD, col_d=CARD_D):
    if a <= 0: return
    c.save(); c.translate(x, y); c.rotate(ang); safe_scale(c, s, s)
    if power > 0: glow(c, 0, 0, 430, AMBER, 0.28 * power * a)
    rr(c, -CW / 2, -CH / 2, CW, CH, 34)
    fill(c, DARK, a); c.fill_preserve()
    fill(c, col, a * lerp(1, 0.28, xray)); c.fill_preserve()
    c.set_line_width(5); fill(c, "#818CF8" if col == CARD else RED, a); c.stroke()
    pa = a * (1 - xray)
    if pa > 0:   # printed face
        c.save(); rr(c, -CW / 2, -CH / 2, CW, CH, 34); c.clip()
        c.arc(CW / 2 - 40, CH / 2 + 40, 250, 0, 2 * math.pi); fill(c, col_d, pa * 0.7); c.fill()
        c.restore()
        text(c, "YOUR CARD", -CW / 2 + 40, -CH / 2 + 70, 38, WHITE, "black", align="left", a=pa)
        text(c, "••••  ••••  ••••  1234", -CW / 2 + 40, CH / 2 - 50, 34, "#C7D2FE", "xbold", align="left", a=pa)
        c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(8); fill(c, WHITE, pa)
        for k in range(4):   # tap symbol
            c.arc(170, 0, 16 + 17 * k, -0.7, 0.7); c.stroke()
    if xray > 0 and wire > 0:   # copper loop, several windings
        for k in range(4):
            hw, hh = CW / 2 - 26 - 13 * k, CH / 2 - 26 - 13 * k
            c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_BUTT)
            fill(c, lerp_col("#C2570C", AMBER, power), a * xray)
            per = 4 * (hw + hh) - (8 - 2 * math.pi) * 22
            if wire < 1: c.set_dash([per * wire, per * 2], 0)
            rr(c, -hw, -hh, 2 * hw, 2 * hh, 22); c.stroke(); c.set_dash([])
        # leads to the chip
        lead = ease(pr(wire, 0.9, 0.1))
        if lead > 0:
            c.set_line_width(5); fill(c, lerp_col("#C2570C", AMBER, power), a * xray * lead)
            for dy in (-22, 22):
                c.move_to(-CW / 2 + 65, dy); c.line_to(CHIP[0], dy); c.stroke()
        if power > 0.02:   # charge running round the loop
            for k in range(14):
                px, py = rect_pt(CW / 2 - 45, CH / 2 - 45, k / 14 + t * 0.28)
                glow(c, px, py, 26, YEL, 0.8 * a * xray * power)
                c.arc(px, py, 8, 0, 2 * math.pi); fill(c, YEL, a * xray * power); c.fill()
    if chip > 0:
        c.save(); c.translate(*CHIP); safe_scale(c, chip, chip)
        if awake > 0: glow(c, 0, 0, 130, GREEN, 0.75 * a * awake)
        rr(c, -48, -40, 96, 80, 14)
        fill(c, lerp_col("#D4A94A" if xray < 0.5 else "#64748B", GREEN, awake), a); c.fill()
        c.set_line_width(4); fill(c, DARK, a * 0.7)
        for yy in (-14, 14): c.move_to(-48, yy); c.line_to(48, yy); c.stroke()
        rr(c, -20, -24, 40, 48, 8); c.stroke()
        c.restore()
    c.restore()


def reader(c, a, t, msg="TAP TO PAY", col=CYAN, on=0.0):
    if a <= 0: return
    glow(c, 540, RY + 60, 380, col, (0.14 + 0.2 * on) * a)
    rr(c, RX, RY, RW, RH, 44); fill(c, "#1E293B", a); c.fill_preserve()
    c.set_line_width(6); fill(c, "#64748B", a); c.stroke()
    rr(c, RX + 34, RY + 34, RW - 68, 132, 18); fill(c, "#020617", a); c.fill_preserve()
    c.set_line_width(4); fill(c, col, a * 0.8); c.stroke()
    text(c, msg, 540, RY + 116, 40, col, "black", a=a)
    for r_ in range(3):
        for k in range(4):
            rr(c, RX + 48 + k * 84, RY + 192 + r_ * 50, 70, 36, 9)
            fill(c, ["#475569", "#475569", "#475569", (RED, YEL, GREEN)[r_]][k], a); c.fill()


def field(c, a, t, speed=5.0, top=RY):
    """magnetic field loops around the reader's top; direction and color flip back and forth"""
    if a <= 0: return
    osc = math.sin(t * speed)
    col = lerp_col(PURPLE, CYAN, 0.5 + 0.5 * osc)
    shift = -math.cos(t * speed) * 55
    for side in (-1, 1):
        for k, (rx, ry) in enumerate(((100, 135), (165, 215), (228, 290))):
            cx_, cy_ = 540 + side * (rx + 14), top - 20
            c.set_line_width(7); fill(c, col, a * (0.95 - 0.2 * k))
            c.set_dash([30, 18], shift * side)
            c.save(); c.translate(cx_, cy_); safe_scale(c, rx / 100, ry / 100)
            c.arc(0, 0, 100, math.pi, 2 * math.pi); c.restore(); c.stroke(); c.set_dash([])
            d = (1 if osc > 0 else -1) * side      # arrowhead at the top of each loop
            m = min(1, abs(osc) * 2)
            tx, ty = cx_, cy_ - ry
            c.move_to(tx + d * 24 * m, ty); c.line_to(tx - d * 12 * m, ty - 19); c.line_to(tx - d * 12 * m, ty + 19)
            c.close_path(); fill(c, WHITE, a * m); c.fill()


def battery(c, x, y, s, a, level=1.0, col=GREEN):
    if a <= 0 or s <= 0: return
    c.save(); c.translate(x, y); safe_scale(c, s, s)
    rr(c, -75, -42, 150, 84, 16); fill(c, DARK, a); c.fill_preserve(); c.set_line_width(8); fill(c, WHITE, a); c.stroke()
    rr(c, 80, -18, 14, 36, 5); fill(c, WHITE, a); c.fill()
    if level > 0: rr(c, -62, -29, 124 * level, 58, 8); fill(c, col, a); c.fill()
    c.restore()


def talk(c, a, t, y0, y1, col=CYAN):
    """little arcs travelling from card to reader"""
    if a <= 0: return
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(3):
        f = (t * 0.9 + k / 3) % 1
        y = lerp(y0, y1, f)
        c.set_line_width(9); fill(c, col, a * math.sin(f * math.pi))
        r = 60 + 60 * f
        c.new_sub_path(); c.arc(540, y - r * 0.8, r, math.pi / 2 - 0.65, math.pi / 2 + 0.65); c.stroke()


def code_chip(c, x, y, a, col, s=1.0):
    pill(c, "7F3A-91C2", x, y, 38, DARK, col, a=a, outline=col, pad=24, sc=s)


def mixp(p, q, f): return tuple(lerp(u, v, f) for u, v in zip(p, q))


# ---------------- frame ----------------
def draw(c, t):
    A = 1 - cta_amount(t)
    T = core.TOTAL
    w_, f_, p_, k_, l_ = S("wire"), S("field"), S("power"), S("code"), S("loop")
    pull = wt("loop", "pull")
    copied = wt("code", "copied")

    # --- reader ---
    ra = 1 - win(t, w_, f_ + 0.05, 0.4)
    ok = win(t, wt("code", "purchase") - 0.1, copied - 0.05)
    bad = win(t, wt("code", "useless") - 0.1, l_)
    msg, col = "TAP TO PAY", CYAN
    if ok > 0.5: msg, col = "APPROVED", GREEN
    if bad > 0.5: msg, col = "CODE USED", RED

    # --- field ---
    fa = max(win(t, wt("field", "magnetic"), k_ + 0.1) * (0.55 if t > wt("power", "close") else 1),
             0.8 * win(t, wt("loop", "battery") - 0.1, T - 0.7))
    if t < wt("power", "bring"): sp = 5.0 if t < wt("field", "millions") else 11.0
    else: sp = 8.0
    field(c, A * fa * (0.55 if l_ < t else 1), t, sp)

    # --- card path ---
    x, y, s = HOME
    bob = 8 * math.sin(t * 2.4)
    big = ease(pr(t, w_ - 0.15, 0.45)) * (1 - ease(pr(t, f_ - 0.2, 0.45)))
    away = win(t, f_ - 0.05, wt("power", "bring") - 0.05, 0.45)
    near = ease(pr(t, wt("power", "card"), 0.5)) * (1 - eio(pr(t, pull, 0.55)))
    again = win(t, wt("loop", "how"), T - 1.0, 0.4)      # last line: card comes back and talks once more
    near = max(near, again)
    x, y, s = mixp(mixp(HOME, BIG, big), NEAR, near)
    y += bob * (1 - near) * (1 - big)
    y -= 420 * away * (1 - big)
    ca = 1 - away
    xr = ease(pr(t, wt("wire", "inside") - 0.05, 0.5)) * (1 - ease(pr(t, T - 1.0, 0.4)))
    wire = eio(pr(t, wt("wire", "loop") - 0.1, 0.9)) if t < f_ else 1
    chip = sc_in(t, wt("wire", "tiny")) if wt("wire", "inside") + 0.3 < t < f_ else 1
    if wt("wire", "inside") - 0.05 < t <= wt("wire", "inside") + 0.3:
        chip = 1 - ease(pr(t, wt("wire", "inside") - 0.05, 0.3))
    power = ease(pr(t, wt("power", "pushes") - 0.05, 0.5)) * (1 - ease(pr(t, wt("loop", "away"), 0.35)))
    awake = ease(pr(t, wt("power", "wakes") - 0.05, 0.3)) * (1 - ease(pr(t, wt("loop", "away"), 0.35)))
    power, awake = max(power, again), max(awake, again)
    # the copycat pushes the real card aside
    cc = win(t, copied - 0.05, l_ - 0.02, 0.4)
    card(c, x - 700 * cc, y, s, A * ca * (1 - cc), t, xr, wire, chip, power, awake)
    if cc > 0:
        card(c, 540 + 700 * (1 - cc), NEAR[1], 1.0, A * cc, t, col="#7F1D1D", col_d="#450A0A")
        pill(c, "COPY", 540 + 700 * (1 - cc) + 190, NEAR[1] - 125, 34, DARK, RED, a=A * cc, outline=RED, pad=20)

    reader(c, A * ra, t, msg, col, on=max(ok, bad, 0.8 * fa))

    # ===== hook =====
    nb = win(t, wt("hook", "no") - 0.1, wt("hook", "so"))
    if nb > 0:
        z = sc_in(t, wt("hook", "no"))
        battery(c, 540, 895, z * 1.05, A * nb, 0.35, RED)
        cross(c, 540, 895, 130 * pr(t, wt("hook", "battery") - 0.05, 0.2), RED, a=A * nb, lw=16)
    talk(c, A * win(t, wt("hook", "how"), w_), t, 850, 950)
    if t < 1.2: talk(c, A * (1 - pr(t, 0.9, 0.3)), t + 0.35, 850, 950)
    qa = win(t, wt("hook", "talk") - 0.05, w_)
    if qa > 0:
        for qx, d in ((150, 0), (930, 0.3)):
            text(c, "?", qx, 930 + 12 * math.sin(t * 5 + d * 9), 150 * sc_in(t, wt("hook", "talk") + d * 0.5) + 1, YEL, "black", a=A * qa)

    # ===== wire =====
    if w_ - 0.2 < t < f_ + 0.3:
        tag(c, t, "X-RAY VIEW", 540, 480, CYAN, wt("wire", "inside"), wt("wire", "loop") - 0.1, A)
        tag(c, t, "WIRE LOOP", 540, 480, COPPER, wt("wire", "loop"), f_, A, 38)
        tag(c, t, "CHIP", 540 + CHIP[0] * 1.5 + 200, 860, GREEN, wt("wire", "tiny"), f_, A, 38)

    # ===== field =====
    mf = wt("field", "magnetic")
    tag(c, t, "MAGNETIC FIELD", 540, 520, CYAN, mf, wt("field", "flips") - 0.05, A, 38)
    tag(c, t, "FLIP... FLOP... FLIP...", 540, 520, PURPLE, wt("field", "flips"), wt("field", "millions") - 0.05, A, 38)
    ma = win(t, wt("field", "millions") - 0.05, p_)
    if ma > 0:
        z = sc_in(t, wt("field", "millions"))
        c.save(); c.translate(540, 500); safe_scale(c, z, z)
        text(c, "13.56 MILLION", 0, 0, 92, YEL, "black", a=A * ma)
        text(c, "CYCLES PER SECOND", 0, 62, 46, WHITE, "xbold", a=A * ma); c.restore()

    # ===== power =====
    tag(c, t, "ELECTRICITY FLOWS", 540, 480, AMBER, wt("power", "electricity"), wt("power", "chip") - 0.1, A, 36)
    tag(c, t, "CHIP: AWAKE", 540, 480, GREEN, wt("power", "wakes"), k_ + 0.1, A, 38)
    pb = win(t, wt("power", "wakes") - 0.05, k_)
    if pb > 0:
        for j in range(3):
            f = ((t - wt("power", "wakes")) * 1.1 + j / 3) % 1
            c.new_sub_path(); c.arc(x + CHIP[0] * s, y, 50 + 110 * f, 0, 2 * math.pi)
            c.set_line_width(6); fill(c, GREEN, A * pb * (1 - f)); c.stroke()

    # ===== code =====
    tc = wt("code", "code")
    if tc - 0.2 < t < copied:
        z = sc_in(t, tc)
        g = eio(pr(t, wt("code", "one") - 0.1, 0.5))
        cx_, cy_ = lp((590, NEAR[1]), (540, 930), g)
        code_chip(c, cx_, cy_, A * z * (1 - ease(pr(t, wt("code", "purchase") + 0.45, 0.25))), GREEN, z * (1.15 if g < 0.5 else 1))
        tag(c, t, "ONE-TIME CODE", 540, 480, GREEN, tc, copied - 0.05, A, 38)
    if t > copied:
        tl = wt("code", "later")
        z = sc_in(t, tl - 0.1)
        g = eio(pr(t, tl + 0.1, 0.4))
        ea = A * win(t, tl - 0.1, l_)
        cx_, cy_ = lp((590, NEAR[1]), (540, 930), g)
        code_chip(c, cx_, cy_, ea, RED, z)
        cross(c, 540, 700, 220 * pr(t, wt("code", "useless") - 0.05, 0.2), RED, a=A * win(t, wt("code", "useless"), l_), lw=24)
        tag(c, t, "SAME CODE, TRIED AGAIN", 540, 480, RED, tl, l_, A, 36)

    # ===== loop =====
    tag(c, t, "CHIP: OFF", 540, 380, RED, wt("loop", "dead") - 0.2, wt("loop", "reader") - 0.05, A, 36)
    ba = win(t, wt("loop", "battery") - 0.1, wt("loop", "how") - 0.1)
    if ba > 0:
        z = sc_in(t, wt("loop", "battery"))
        battery(c, 540, 895, 1.15 * z, A * ba, 0.35 + 0.65 * ease(pr(t, wt("loop", "battery"), 0.6)))
    talk(c, A * ease(pr(t, T - 0.8, 0.3)), t - T + 0.35, 850, 950)

    tag(c, t, "CARD TALKS", 540, 480, GREEN, wt("loop", "talks"), T - 1.0, A, 38)

    # ===== titles =====
    L1, L2 = "YOUR CARD HAS NO BATTERY", "SO HOW DOES IT TALK?"
    c.save(); hook_small(c, t, L1, L2, w_, A); c.restore()
    b = ease(pr(t, T - 0.75, 0.4))
    if b > 0:
        text(c, L1, 540, 250, 60, WHITE, "black", a=A * b); text(c, L2, 540, 345, 70, YEL, "black", a=A * b)
    for lid, lab, col in (("wire", "HIDDEN IN THE PLASTIC", COPPER), ("field", "THE READER", CYAN), ("power", "POWER THROUGH THE AIR", AMBER),
                          ("code", "THE REPLY", GREEN)):
        scene_label(c, t, lid, lab, col)
    lb = win(t, l_ + 0.15, T - 0.75)
    if lb > 0:
        if t < wt("loop", "reader"): pill(c, "NO FIELD, NO POWER", 540, 200, 38, DARK, RED, a=A * lb, outline=RED, pad=30)
        else: pill(c, "THE READER IS THE BATTERY", 540, 200, 38, DARK, GREEN, a=A * lb, outline=GREEN, pad=30)


def hook_small(c, t, l1, l2, end_t, A):
    """hook_title with a slightly smaller first line so 24 characters fit the frame"""
    ha = A * (1 - ease(pr(t, end_t - 0.1, 0.4)))
    if ha <= 0: return
    z = 1.06 - 0.06 * eout(pr(t, 0, 0.3))
    c.save(); c.translate(540, 250); safe_scale(c, z, z); text(c, l1, 0, 0, 60, WHITE, "black", a=ha); c.restore()
    c.save(); c.translate(540, 345); safe_scale(c, z, z); text(c, l2, 0, 0, 70, YEL, "black", a=ha); c.restore()


def SFX():
    return [(wt("hook", "no") - 0.1, "low"), (wt("hook", "talk") - 0.1, "blip"),
            (wt("wire", "inside") - 0.1, "rise"), (wt("wire", "loop") - 0.1, "ping"), (wt("wire", "tiny") - 0.1, "pop"),
            (wt("field", "magnetic") - 0.1, "ping"), (wt("field", "flips") - 0.05, "tick"), (wt("field", "back") - 0.05, "tick"),
            (wt("field", "forth") - 0.05, "tick"), (wt("field", "millions") - 0.1, "pop"),
            (wt("power", "pushes") - 0.1, "rise"), (wt("power", "wakes") - 0.1, "wake"),
            (wt("code", "code") - 0.1, "pop"), (wt("code", "purchase") - 0.05, "ok"), (wt("code", "copied") - 0.1, "low"),
            (wt("code", "useless") - 0.1, "warn"),
            (wt("loop", "dead") - 0.1, "low"), (wt("loop", "battery") - 0.1, "success"), (wt("loop", "talks") - 0.1, "blip")]
