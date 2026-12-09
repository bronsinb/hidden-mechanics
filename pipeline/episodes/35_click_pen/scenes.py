"""Episode 35: How does a click pen know whether to stay out or go in? (rotating cam ring + notches of two depths)."""
from hm.core import *
from hm.props import *

DARK = "#0F172A"
BODY = "#1D4ED8"
BODY_L = "#3B82F6"
GLASS = "#93C5FD"
STEEL = "#CBD5E1"
STEEL_D = "#64748B"
INK = "#60A5FA"
WALLC = "#475569"

# pen (left)
PX = 290
BAR_T, BAR_B = 610, 1170
CONE_B = 1250
# unrolled cam strip (right)
BX0, BX1, BY0, BY1 = 545, 1015, 545, 1050
WT, WB = 600, 800          # wall top / bottom edge (notches cut up into it)
STEP = 110
TX = (670, 890)            # ring teeth (screen x, fixed)
DEEP, SHORT = 165, 62
TW = 50                    # tooth width
NW = 60                    # notch width
TH = DEEP + 25             # tooth height


def depth(k):
    return DEEP if k % 2 == 0 else SHORT


def clicks():
    return [wt("hook", "click"), wt("hook", "click", 1), wt("twist", "twist"), wt("twist", "click"),
            wt("out", "click"), wt("in", "click"), wt("loop", "step"), wt("loop", "click")]


def state(t):
    """-> (scroll offset in px, tooth top y, press 0..1, clicks done)"""
    n = 0; press = 0.0; off = 0.0
    for c0 in clicks():
        s = c0 - 0.12
        if t >= s + 0.3: n += 1
        pdn = eio(pr(t, s, 0.22)); pup = eio(pr(t, s + 0.36, 0.24))
        press = max(press, min(pdn, 1 - pup))
        off += STEP * eio(pr(t, s + 0.16, 0.3))
    rest = WB - depth(n)
    ty = lerp(rest, WB + 8, press)
    return off, ty, press, n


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


def pen(c, t, A, ext, press, spring_a, ring_a, btn_a):
    # button
    bh = 70 - 38 * press
    if btn_a > 0:
        glow(c, PX, BAR_T - bh / 2, 90, AMBER, 0.45 * btn_a * A)
    rr(c, PX - 26, BAR_T - bh - 6, 52, bh + 12, 14); fill(c, STEEL, A); c.fill()
    # clip
    rr(c, PX + 52, BAR_T + 10, 22, 300, 10); fill(c, STEEL_D, A); c.fill()
    # barrel (see-through)
    rr(c, PX - 62, BAR_T, 124, BAR_B - BAR_T, 22); fill(c, BODY, 0.35 * A); c.fill()
    c.move_to(PX - 62, BAR_B - 2); c.line_to(PX + 62, BAR_B - 2); c.line_to(PX + 18, CONE_B); c.line_to(PX - 18, CONE_B); c.close_path()
    fill(c, BODY, 0.55 * A); c.fill()
    # refill
    top = 690 + ext; bot = CONE_B - 6 + ext
    rr(c, PX - 12, top, 24, bot - top - 40, 8); fill(c, GLASS, 0.9 * A); c.fill()
    rr(c, PX - 9, top + 60, 18, bot - top - 130, 6); fill(c, INK, A); c.fill()
    c.move_to(PX - 12, bot - 40); c.line_to(PX + 12, bot - 40); c.line_to(PX + 4, bot - 4); c.line_to(PX - 4, bot - 4); c.close_path()
    fill(c, STEEL, A); c.fill()
    c.arc(PX, bot - 3, 5, 0, 2 * math.pi); fill(c, "#F8FAFC", A); c.fill()
    # cam ring at the top of the refill
    ry = top - 44
    if ring_a > 0:
        glow(c, PX, ry + 18, 80, AMBER, 0.5 * ring_a * A)
    rr(c, PX - 44, ry, 88, 36, 8); fill(c, AMBER, A); c.fill()
    fill(c, "#92400E", A)
    for k in range(4):
        x = PX - 34 + k * 22
        c.move_to(x, ry); c.line_to(x + 14, ry); c.line_to(x + 7, ry - 12); c.close_path(); c.fill()
    # spring: refill shoulder -> cone
    s0 = 1010 + ext; s1 = BAR_B - 6
    if spring_a > 0:
        glow(c, PX, (s0 + s1) / 2, 100, GREEN, 0.45 * spring_a * A)
    c.set_line_width(6); fill(c, GREEN if spring_a > 0.5 else STEEL, A)
    coils = 9
    c.move_to(PX - 30, s0)
    for k in range(1, coils * 2 + 1):
        c.line_to(PX + (30 if k % 2 else -30), s0 + (s1 - s0) * k / (coils * 2))
    c.stroke()
    # barrel outline last
    rr(c, PX - 62, BAR_T, 124, BAR_B - BAR_T, 22); c.set_line_width(5); fill(c, BODY_L, A); c.stroke()
    return ry


def strip(c, t, A, off, ty, hi):
    """Unrolled view of the barrel's notches and the ring's teeth."""
    rr(c, BX0, BY0, BX1 - BX0, BY1 - BY0, 26); fill(c, "#0B1222", 0.85 * A); c.fill()
    rr(c, BX0, BY0, BX1 - BX0, BY1 - BY0, 26); c.set_line_width(4); fill(c, "#334155", A); c.stroke()
    text(c, "INSIDE THE BARREL", (BX0 + BX1) / 2, BY0 + 48, 30, MUTED, "black", a=A)
    c.save(); c.rectangle(BX0 + 4, BY0 + 66, BX1 - BX0 - 8, BY1 - BY0 - 70); c.clip()
    k0 = int(math.floor((off - (BX1 - TX[0])) / STEP)) - 2
    k1 = int(math.ceil((off + (TX[0] - BX0)) / STEP)) + 2
    # wall
    c.move_to(BX0 - 50, WT); c.line_to(BX1 + 50, WT); c.line_to(BX1 + 50, WB);
    for k in range(k1, k0 - 1, -1):
        x = TX[0] + k * STEP - off; d = depth(k)
        c.line_to(x + NW / 2 + 26, WB); c.line_to(x + NW / 2, WB - d); c.line_to(x - NW / 2, WB - d); c.line_to(x - NW / 2, WB)
    c.line_to(BX0 - 50, WB); c.close_path()
    fill(c, WALLC, A); c.fill()
    # notch highlights
    for k in range(k0, k1 + 1):
        x = TX[0] + k * STEP - off; d = depth(k)
        a_ = hi["deep"] if d == DEEP else hi["short"]
        if a_ > 0:
            col = CYAN if d == DEEP else GREEN
            rr(c, x - NW / 2 + 4, WB - d + 4, NW - 8, d - 4, 8); fill(c, col, 0.35 * a_ * A); c.fill()
            c.set_line_width(5); fill(c, col, a_ * A)
            c.move_to(x - NW / 2, WB); c.line_to(x - NW / 2, WB - d); c.line_to(x + NW / 2, WB - d); c.line_to(x + NW / 2 + 26, WB); c.stroke()
        ta = hi["turns"]
        if ta > 0:
            col = CYAN if d == DEEP else GREEN
            text(c, "D" if d == DEEP else "S", x, WT + 32, 34, col, "black", a=ta * A)
    # ring body + teeth
    rr(c, BX0 - 20, ty + TH - 6, BX1 - BX0 + 40, 90, 10); fill(c, AMBER, A); c.fill()
    for x in TX:
        c.move_to(x - TW / 2, ty + TH); c.line_to(x - TW / 2, ty); c.line_to(x + TW / 2, ty + 22); c.line_to(x + TW / 2, ty + TH); c.close_path()
        fill(c, AMBER, A); c.fill()
        if hi["slant"] > 0:
            c.set_line_width(9); fill(c, YEL, hi["slant"] * A); c.set_line_cap(1)
            c.move_to(x - TW / 2, ty); c.line_to(x + TW / 2, ty + 22); c.stroke(); c.set_line_cap(0)
    if hi["ring"] > 0:
        glow(c, (BX0 + BX1) / 2, ty + TH + 20, 200, AMBER, 0.35 * hi["ring"] * A)
    c.restore()
    text(c, "RING", BX1 - 70, min(ty + TH + 42, BY1 - 16), 30, "#78350F", "black", a=A)


def carousel(c, t, A, off, hi):
    cx, cy, R = 780, 1185, 82
    rot = -off / STEP * (math.pi / 4)
    if hi > 0:
        glow(c, cx, cy, 150, AMBER, 0.4 * hi * A)
    c.set_line_width(22); fill(c, "#334155", A); c.arc(cx, cy, R, 0, 2 * math.pi); c.stroke()
    for k in range(8):
        ang = rot + k * math.pi / 4 - math.pi / 2
        col = CYAN if k % 2 == 0 else GREEN
        L_ = 36 if k % 2 == 0 else 20
        c.save(); c.translate(cx + R * math.cos(ang), cy + R * math.sin(ang)); c.rotate(ang + math.pi / 2)
        rr(c, -9, -L_ / 2, 18, L_, 5); fill(c, col, A); c.fill(); c.restore()
    c.arc(cx, cy, 30, 0, 2 * math.pi); fill(c, AMBER, A); c.fill()
    c.move_to(cx, cy - R - 28); c.line_to(cx - 16, cy - R - 54); c.line_to(cx + 16, cy - R - 54); c.close_path(); fill(c, YEL, A); c.fill()
    text(c, "TOP VIEW", cx - 195, cy + 10, 28, MUTED, "black", a=A)


def draw(c, t):
    A = 1 - cta_amount(t)
    off, ty, press, n = state(t)
    ext = 70 * (ty - (WB - DEEP)) / (DEEP - SHORT)

    hook_title(c, t, "CLICK OUT. CLICK IN.", "HOW?", S("twist"))
    end = ease(pr(t, wt("loop", "you") - 0.1, 0.4))
    if end > 0:
        text(c, "CLICK OUT. CLICK IN.", 540, 250, 74, WHITE, "black", a=A * end)
        text(c, "HOW?", 540, 345, 66, YEL, "black", a=A * end)

    def win(a0, a1, d=0.3):
        return ease(pr(t, a0 - 0.15, d)) * (1 - ease(pr(t, a1 - 0.15, d)))

    btn_a = win(wt("twist", "button"), wt("twist", "toothed"))
    ring_a = win(wt("twist", "toothed"), wt("twist", "slanted"))
    slant_a = win(wt("twist", "slanted"), S("notches"))
    spring_a = win(wt("in", "spring"), E("in"))
    hi = {"ring": ring_a, "slant": slant_a,
          "short": max(win(wt("notches", "short"), wt("notches", "taking")), win(wt("out", "short"), S("in"))),
          "deep": max(win(wt("notches", "deep"), wt("notches", "taking")), win(wt("in", "deep"), wt("in", "spring"))),
          "turns": win(wt("notches", "taking"), S("out") + 0.3)}
    two = win(wt("notches", "two"), wt("notches", "short"))
    hi["short"] = max(hi["short"], two); hi["deep"] = max(hi["deep"], two)

    # zoom guides from the pen's ring to the strip
    ry_est = 690 + ext - 44
    c.set_line_width(3); c.set_dash([10, 8]); fill(c, CYAN, 0.35 * A)
    c.move_to(PX + 46, ry_est); c.line_to(BX0, BY0 + 30); c.stroke()
    c.move_to(PX + 46, ry_est + 36); c.line_to(BX0, BY1 - 30); c.stroke(); c.set_dash([])

    pen(c, t, A, ext, press, spring_a, ring_a, btn_a)
    strip(c, t, A, off, ty, hi)
    car_a = max(win(S("loop"), wt("loop", "you")), 0.0)
    carousel(c, t, A, off, car_a)

    # press arrows on each click
    for c0 in clicks():
        a_ = ease(pr(t, c0 - 0.3, 0.15)) * (1 - ease(pr(t, c0 + 0.2, 0.2)))
        if a_ > 0:
            arrow(c, PX, BAR_T - 175, PX, BAR_T - 95, AMBER, A * a_, lw=12, head=30)
    # twist arrows in the strip during each slide
    for c0 in clicks():
        a_ = ease(pr(t, c0 - 0.0, 0.12)) * (1 - ease(pr(t, c0 + 0.3, 0.2)))
        if a_ > 0:
            arrow(c, TX[0] - 60, BY1 - 40, TX[0] + 80, BY1 - 40, YEL, A * a_ * 0.9, lw=9, head=24)

    # tip status near the tip
    tip_y = CONE_B + 60
    if ext > 35 and press < 0.3:
        text(c, "OUT", PX, tip_y + 40, 40, GREEN, "black", a=A)
    elif press < 0.3:
        text(c, "IN", PX, tip_y + 40, 40, CYAN, "black", a=A)

    # ---- pills ----
    def P(lab, lid, w, until, col, bg, size=32, nth=0):
        p = pr(t, wt(lid, w, nth) - 0.2, 0.4)
        a_ = A * ease(p) * (1 - ease(pr(t, until - 0.3, 0.3)))
        pill(c, lab, 540, 470, size, bg, col, a=a_, sc=back(p), pad=22, outline=col)

    P("PUSH THE BUTTON", "twist", "button", wt("twist", "toothed"), AMBER, DARK)
    P("TOOTHED RING", "twist", "toothed", wt("twist", "slanted"), AMBER, DARK, 34)
    P("SLANTS = TWIST", "twist", "slanted", S("notches") + 0.2, YEL, DARK, 34)
    P("TWO DEPTHS", "notches", "two", wt("notches", "short"), CYAN, DARK, 34)
    P("SHORT", "notches", "short", wt("notches", "deep"), GREEN, "#052E2B", 36)
    P("SHORT + DEEP", "notches", "deep", wt("notches", "taking"), CYAN, DARK, 34)
    P("THEY ALTERNATE", "notches", "taking", S("out") + 0.2, YEL, DARK, 34)
    P("SHORT NOTCH", "out", "short", wt("out", "tip"), GREEN, "#052E2B", 34)
    P("TIP STAYS OUT", "out", "tip", S("in") + 0.2, GREEN, "#052E2B", 36)
    P("DEEP SLOT", "in", "deep", wt("in", "spring"), CYAN, DARK, 34)
    P("SPRING PUSHES IT IN", "in", "spring", S("loop") + 0.2, GREEN, "#052E2B", 32)
    P("ONE STEP PER CLICK", "loop", "step", wt("loop", "you"), AMBER, DARK, 32)

    for lid, lab, col in (("twist", "THE TWIST", AMBER), ("notches", "THE NOTCHES", CYAN),
                          ("out", "CLICK 1", GREEN), ("in", "CLICK 2", CYAN)):
        scene_label(c, t, lid, lab, col)
    a_ = ease(pr(t, S("loop"), 0.35)) * (1 - ease(pr(t, wt("loop", "you") - 0.3, 0.3)))
    if a_ > 0:
        pill(c, "A TINY CAROUSEL", 540, 200, 38, DARK, AMBER, a=A * a_, sc=0.9 + 0.1 * back(pr(t, S("loop"), 0.35)), pad=30, outline=AMBER)


def SFX():
    out = []
    for c0 in clicks():
        out += [(c0 - 0.12, "tick"), (c0 + 0.3, "tick")]
    out += [(wt("twist", "button") - 0.1, "blip"), (wt("twist", "toothed") - 0.15, "pop"), (wt("twist", "slanted") - 0.1, "blip"),
            (wt("notches", "two") - 0.15, "pop"), (wt("notches", "short") - 0.1, "ping"), (wt("notches", "deep") - 0.1, "low"),
            (wt("out", "tip") - 0.1, "ok"), (wt("in", "spring") - 0.15, "rise"), (wt("in", "in") - 0.1, "ok"),
            (wt("loop", "carousel") - 0.2, "wake"), (wt("loop", "pen") - 0.1, "resolve")]
    return out
