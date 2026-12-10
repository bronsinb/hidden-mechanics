"""Episode 36: What holds a zipper shut? (bump-and-hollow teeth nest like stacked cups; the slider's Y channel meshes them, its wedge tilts them apart)."""
from hm.core import *
from hm.props import *

DARK = "#0F172A"
TAPE_L = "#1E40AF"
TAPE_R = "#6D28D9"
TOOTH_L = "#D99A2B"
TOOTH_R = "#F5C451"
STEEL = "#CBD5E1"
STEEL_D = "#64748B"

# main zipper (left, top-down view)
ZX = 285
ZY0, ZY1 = 545, 1300
TH = 34                    # half pitch (left/right teeth alternate)
SY_MID, SY_TOP, SY_BOT = 880, 720, 1150
# zoom panel (right, side view)
PX0, PX1, PY0, PY1 = 565, 1030, 545, 1300
XC = 800
TK = 56                    # tooth thickness = nested pitch
YB = 1070                  # bottom tooth centre
NT = 5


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


def slider_y(t):
    y = SY_MID
    y = lerp(y, SY_TOP, eio(pr(t, wt("close", "zip") - 0.1, E("close") - wt("close", "zip"))))
    y = lerp(y, SY_BOT, eio(pr(t, wt("open", "tilt") - 0.2, E("open") - wt("open", "tilt") + 0.2)))
    y = lerp(y, SY_MID, eio(pr(t, S("loop") + 0.1, 1.6)))
    return y


def win(t, a0, a1, d=0.3):
    return ease(pr(t, a0 - 0.15, d)) * (1 - ease(pr(t, a1 - 0.15, d)))


# ---------------- main zipper ----------------
def spread(y, sy):
    return cl((sy - 70 - y) * 0.4, 0, 100)


def zipper(c, t, A, sy, jig, y_glow, wedge_glow, squeeze):
    c.save(); c.rectangle(0, ZY0, PX0 - 15, ZY1 - ZY0); c.clip()
    ys = [ZY0 - 10 + 10 * k for k in range(int((ZY1 - ZY0) / 10) + 3)]
    for side, col in ((-1, TAPE_L), (1, TAPE_R)):
        inner = [ZX + side * (36 + spread(y, sy) + (jig if y > sy else 0)) for y in ys]
        c.move_to(inner[0], ys[0])
        for x, y in zip(inner, ys): c.line_to(x, y)
        for x, y in zip(reversed(inner), reversed(ys)): c.line_to(x + side * 125, y)
        c.close_path(); fill(c, col, A); c.fill()
        # stitching
        c.set_line_width(3); c.set_dash([12, 10]); fill(c, "#94A3B8", 0.45 * A)
        c.move_to(inner[0] + side * 30, ys[0])
        for x, y in zip(inner, ys): c.line_to(x + side * 30, y)
        c.stroke(); c.set_dash([])
    # teeth
    k = 0
    while True:
        y = ZY0 + 14 + k * TH
        if y > ZY1: break
        side = -1 if k % 2 == 0 else 1
        sp = spread(y + 14, sy) + (jig if y > sy else 0)
        x0 = ZX + side * sp
        if side < 0: rr(c, x0 - 58, y, 84, 28, 8)
        else: rr(c, x0 - 26, y, 84, 28, 8)
        fill(c, TOOTH_L if side < 0 else TOOTH_R, A); c.fill()
        hx = x0 + side * 12
        c.arc(hx, y + 14, 7, 0, 2 * math.pi); fill(c, "#FFF3C4", 0.55 * A); c.fill()
        k += 1
    # slider
    top, bot = sy - 85, sy + 50
    if y_glow > 0: glow(c, ZX, sy - 20, 150, GREEN, 0.5 * y_glow * A)
    if wedge_glow > 0: glow(c, ZX, sy - 50, 120, AMBER, 0.55 * wedge_glow * A)
    c.move_to(ZX - 104, top + 14); c.line_to(ZX - 104, top + 40); c.line_to(ZX - 74, bot); c.line_to(ZX + 74, bot)
    c.line_to(ZX + 104, top + 40); c.line_to(ZX + 104, top + 14); c.curve_to(ZX + 104, top, ZX + 90, top, ZX + 80, top)
    c.line_to(ZX - 80, top); c.curve_to(ZX - 90, top, ZX - 104, top, ZX - 104, top + 14); c.close_path()
    fill(c, STEEL, A); c.fill()
    # Y channel grooves
    gcol = GREEN if y_glow > 0.4 else "#475569"
    c.set_line_width(14); c.set_line_cap(1); fill(c, gcol, A)
    c.move_to(ZX - 72, top + 4); c.line_to(ZX, sy - 5); c.line_to(ZX + 72, top + 4); c.stroke()
    c.move_to(ZX, sy - 5); c.line_to(ZX, bot - 4); c.stroke(); c.set_line_cap(0)
    # wedge (the post between the arms)
    c.move_to(ZX - 30, top + 2); c.line_to(ZX + 30, top + 2); c.line_to(ZX, sy - 30); c.close_path()
    fill(c, AMBER if wedge_glow > 0.4 else STEEL_D, A); c.fill()
    # pull tab
    rr(c, ZX - 30, bot - 8, 60, 160, 24); fill(c, "#94A3B8", A); c.fill()
    rr(c, ZX - 12, bot + 92, 24, 40, 12); fill(c, "#334155", A); c.fill()
    c.restore()
    if squeeze > 0:
        o = 14 * math.sin(t * 9)
        arrow(c, ZX - 200 - o, top - 70, ZX - 125, top - 20, GREEN, A * squeeze, lw=10, head=26)
        arrow(c, ZX + 200 + o, top - 70, ZX + 125, top - 20, GREEN, A * squeeze, lw=10, head=26)


# ---------------- zoom panel ----------------
def ztooth(c, side, dx, cy, ang, A, bump_hi=0.0, hollow_hi=0.0):
    """Side view of one tooth. side -1 = from the left tape (head at XC), +1 = from the right."""
    col = TOOTH_L if side < 0 else TOOTH_R
    x_tail = -195 if side < 0 else 195
    c.save(); c.translate(XC + dx, cy)
    c.translate(x_tail, 0); c.rotate(side * ang); c.translate(-x_tail, 0)
    x0, x1 = (-195, 55) if side < 0 else (-55, 195)
    c.save()
    rr(c, x0, -TK / 2, x1 - x0, TK, 12); c.clip()
    c.rectangle(x0 - 5, -TK, x1 - x0 + 10, 2 * TK)
    c.new_sub_path(); c.arc(0, TK / 2, 21, 0, 2 * math.pi)
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); fill(c, col, A); c.fill()
    c.set_fill_rule(cairo.FILL_RULE_WINDING)
    c.restore()
    c.new_path(); c.arc(0, -TK / 2, 20, math.pi, 2 * math.pi); c.close_path(); fill(c, col, A); c.fill()
    # shine
    rr(c, x0 + 14, -TK / 2 + 7, (x1 - x0) * 0.45, 6, 3); fill(c, "#FFFFFF", 0.25 * A); c.fill()
    if bump_hi > 0:
        glow(c, 0, -TK / 2 - 4, 60, AMBER, 0.7 * bump_hi * A)
        c.set_line_width(5); fill(c, AMBER, bump_hi * A)
        c.arc(0, -TK / 2, 22, math.pi, 2 * math.pi); c.stroke()
    if hollow_hi > 0:
        glow(c, 0, TK / 2 + 2, 60, CYAN, 0.7 * hollow_hi * A)
        c.set_line_width(5); fill(c, CYAN, hollow_hi * A)
        c.arc(0, TK / 2, 19, math.pi, 2 * math.pi); c.stroke()
    c.restore()


def panel(c, t, A, gap, shake, tilts, slides, bump_hi, hollow_hi, q):
    rr(c, PX0, PY0, PX1 - PX0, PY1 - PY0, 26); fill(c, "#0B1222", 0.85 * A); c.fill()
    rr(c, PX0, PY0, PX1 - PX0, PY1 - PY0, 26); c.set_line_width(4); fill(c, "#334155", A); c.stroke()
    text(c, "ZOOM: SIDE VIEW", (PX0 + PX1) / 2, PY0 + 48, 30, MUTED, "black", a=A)
    c.save(); c.rectangle(PX0 + 4, PY0 + 70, PX1 - PX0 - 8, PY1 - PY0 - 74); c.clip()
    for i in range(NT):
        side = -1 if i % 2 == 0 else 1
        cy = YB - i * (TK + gap)
        dx = side * (shake + slides[i])
        ztooth(c, side, dx, cy, tilts[i], A,
               bump_hi if i == 2 else 0.0, hollow_hi if i == 3 else 0.0)
    c.restore()
    # side tags
    text(c, "LEFT", PX0 + 70, PY1 - 40, 28, TOOTH_L, "black", a=A)
    text(c, "RIGHT", PX1 - 80, PY1 - 40, 28, TOOTH_R, "black", a=A)
    if q > 0:
        text(c, "?", XC, YB - 2 * TK - 230, 120, YEL, "black", a=A * q)


def draw(c, t):
    A = 1 - cta_amount(t)
    sy = slider_y(t)

    hook_title(c, t, "NO GLUE. NO MAGNETS.", "WHAT HOLDS IT?", S("teeth"))
    end = ease(pr(t, wt("loop", "that's") - 0.1, 0.4))
    if end > 0:
        text(c, "NO GLUE. NO MAGNETS.", 540, 250, 74, WHITE, "black", a=A * end)
        text(c, "WHAT HOLDS IT?", 540, 345, 66, YEL, "black", a=A * end)

    # ---- zoom state ----
    gap = 40 * eout(pr(t, S("teeth") - 0.1, 0.5))
    snap = pr(t, wt("nest", "snaps") - 0.1, 0.35)
    gap *= 1 - eout(snap)
    if 0 < snap < 1: gap += 6 * math.sin(snap * math.pi)
    pull = win(t, wt("hold", "pull"), S("open") + 0.1)
    shake = pull * 5 * abs(math.sin(t * 22))
    tilts, slides = [0.0] * NT, [0.0] * NT
    t0 = wt("open", "tilt") - 0.1
    back_in = eio(pr(t, S("loop") + 0.1, 1.2))
    for j, i in enumerate(range(NT - 1, -1, -1)):
        s = t0 + j * 0.42
        tl = 0.32 * eout(pr(t, s, 0.3)) * (1 - eout(pr(t, s + 0.3, 0.35)) * 0.4)
        sl = 120 * eio(pr(t, s + 0.22, 0.45))
        tilts[i] = tl * (1 - back_in); slides[i] = sl * (1 - back_in)
    bump_hi = win(t, wt("teeth", "bump"), wt("teeth", "hollow"))
    hollow_hi = win(t, wt("teeth", "hollow"), E("teeth"))
    q = win(t, wt("hook", "what"), S("teeth") + 0.1)

    y_glow = win(t, wt("close", "yshaped"), wt("close", "together"))
    squeeze = win(t, wt("close", "squeezes"), E("close") + 0.1)
    wedge_glow = win(t, wt("open", "wedge"), E("open"))
    jig = pull * 4 * abs(math.sin(t * 22))

    zipper(c, t, A, sy, jig, y_glow, wedge_glow, squeeze)
    panel(c, t, A, gap, shake, tilts, slides, bump_hi, hollow_hi, q)

    # pull arrows (both views)
    if pull > 0:
        o = 8 * math.sin(t * 10)
        arrow(c, ZX - 175, 1060, ZX - 255 - o, 1060, RED, A * pull, lw=11, head=28)
        arrow(c, ZX + 175, 1060, ZX + 255 + o, 1060, RED, A * pull, lw=11, head=28)
        yy = YB - 2 * TK
        arrow(c, XC - 140, yy - 170, XC - 210 - o, yy - 170, RED, A * pull, lw=11, head=28)
        arrow(c, XC + 140, yy - 170, XC + 210 + o, yy - 170, RED, A * pull, lw=11, head=28)
    lock = win(t, wt("hold", "hooks"), S("open") + 0.1)
    if lock > 0:
        check(c, XC, YB - 2 * TK - 260, 40, GREEN, a=A * lock, lw=12, p=eout(pr(t, wt("hold", "hooks") - 0.1, 0.35)))

    # tooth tags in zoom
    if bump_hi > 0:
        yb = YB - 2 * (TK + gap) - TK / 2 - 20
        text(c, "BUMP", XC + 120, yb, 30, AMBER, "black", a=A * bump_hi)
    if hollow_hi > 0:
        yh = YB - 3 * (TK + gap) + TK / 2 + 26
        text(c, "HOLLOW", XC - 110, yh, 30, CYAN, "black", a=A * hollow_hi)

    # ---- pills ----
    def P(lab, lid, w, until, col, bg, size=32, nth=0):
        p = pr(t, wt(lid, w, nth) - 0.2, 0.4)
        a_ = A * ease(p) * (1 - ease(pr(t, until - 0.3, 0.3)))
        pill(c, lab, 540, 470, size, bg, col, a=a_, sc=back(p), pad=22, outline=col)

    P("NO GLUE", "hook", "glue", wt("hook", "magnets"), RED, "#3B0A0A", 34)
    P("NO MAGNETS", "hook", "magnets", wt("hook", "what"), RED, "#3B0A0A", 34)
    P("BUMP ON TOP", "teeth", "bump", wt("teeth", "hollow"), AMBER, DARK, 34)
    P("HOLLOW UNDERNEATH", "teeth", "hollow", S("close") + 0.2, CYAN, DARK, 32)
    P("Y-SHAPED CHANNEL", "close", "yshaped", wt("close", "squeezes"), GREEN, "#052E2B", 32)
    P("SQUEEZES THE ROWS", "close", "squeezes", S("nest") + 0.2, GREEN, "#052E2B", 32)
    P("BUMP INTO HOLLOW", "nest", "snaps", wt("nest", "like"), AMBER, DARK, 32)
    P("LIKE STACKED CUPS", "nest", "like", S("hold") + 0.2, YEL, DARK, 32)
    P("PULL STRAIGHT APART", "hold", "pull", wt("hold", "hooks"), RED, "#3B0A0A", 32)
    P("LOCKED", "hold", "hooks", S("open") + 0.2, GREEN, "#052E2B", 36)
    P("THE WEDGE", "open", "wedge", wt("open", "tilt"), AMBER, DARK, 34)
    P("ONE TOOTH AT A TIME", "open", "one", S("loop") + 0.2, AMBER, DARK, 32)

    for lid, lab, col in (("teeth", "THE TEETH", AMBER), ("close", "ZIPPING UP", GREEN),
                          ("nest", "THE LOCK", AMBER), ("hold", "TRY TO PULL", RED), ("open", "UNZIPPING", CYAN)):
        scene_label(c, t, lid, lab, col)
    a_ = ease(pr(t, S("loop"), 0.35)) * (1 - ease(pr(t, wt("loop", "that's") - 0.3, 0.3)))
    if a_ > 0:
        pill(c, "BUMPS IN HOLLOWS", 540, 200, 38, DARK, YEL, a=A * a_, sc=0.9 + 0.1 * back(pr(t, S("loop"), 0.35)), pad=30, outline=YEL)


def SFX():
    out = [(wt("hook", "glue") - 0.1, "warn"), (wt("hook", "magnets") - 0.1, "warn"), (wt("hook", "what") - 0.1, "blip"),
           (wt("teeth", "bump") - 0.1, "pop"), (wt("teeth", "hollow") - 0.1, "ping"),
           (wt("close", "zip") - 0.1, "rise"), (wt("close", "squeezes") - 0.1, "blip"),
           (wt("nest", "snaps") - 0.05, "tick"), (wt("nest", "snaps") + 0.1, "ok"), (wt("nest", "cups") - 0.1, "pop"),
           (wt("hold", "pull") - 0.1, "rumble"), (wt("hold", "hooks") - 0.1, "success"),
           (wt("open", "wedge") - 0.1, "blip"), (wt("loop", "tiny") - 0.1, "wake"), (wt("loop", "shut") - 0.1, "resolve")]
    t0 = wt("open", "tilt") - 0.1
    out += [(t0 + j * 0.42 + 0.1, "tick") for j in range(NT)]
    return out
