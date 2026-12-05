"""Episode 31: Why is the bottom of a soda can caved in? (the pressure dome)."""
from hm.core import *
from hm.props import *

DARK = "#0F172A"
SILVER = "#CBD5E1"
SLEEVE = "#DC2626"
DRINK = "#7C2D12"
BUB = "#FDBA74"
WATER = "#3B82F6"
ROCK = "#475569"
CY = 860            # can centre y
FOOT = 305          # local y of the standing ring


def can_path(c, d):
    """Can silhouette in local coords. d: 1 = dome (caved in), 0 = flat, -1 = bulged out."""
    by = FOOT - 100 * d
    c.move_to(-125, -310); c.line_to(125, -310)
    c.curve_to(150, -300, 170, -275, 170, -250); c.line_to(170, 255)
    c.curve_to(170, 280, 140, 300, 118, FOOT)
    c.curve_to(60, by, -60, by, -118, FOOT)
    c.curve_to(-140, 300, -170, 280, -170, 255); c.line_to(-170, -250)
    c.curve_to(-170, -275, -150, -300, -125, -310); c.close_path()


def bottom_path(c, d):
    by = FOOT - 100 * d
    c.move_to(118, FOOT); c.curve_to(60, by, -60, by, -118, FOOT)


def arrow(c, x1, y1, x2, y2, col, a, lw=10, head=22):
    if a <= 0: return
    ang = math.atan2(y2 - y1, x2 - x1)
    fill(c, col, a); c.set_line_width(lw); c.set_line_cap(1)
    hx, hy = x2 - head * 0.8 * math.cos(ang), y2 - head * 0.8 * math.sin(ang)
    c.move_to(x1, y1); c.line_to(hx, hy); c.stroke(); c.set_line_cap(0)
    c.move_to(x2, y2)
    c.line_to(x2 - head * math.cos(ang - 0.5), y2 - head * math.sin(ang - 0.5))
    c.line_to(x2 - head * math.cos(ang + 0.5), y2 - head * math.sin(ang + 0.5))
    c.close_path(); c.fill()


def can(c, t, A, d, sleeve, bcol, bglow):
    # drink + bubbles (visible when the sleeve is see-through)
    can_path(c, d); fill(c, DRINK, A); c.fill()
    c.save(); can_path(c, d); c.clip()
    for k in range(22):
        x = -150 + (k * 67) % 300
        f = (t * (0.35 + 0.04 * (k % 5)) + k * 0.137) % 1
        y = 290 - f * 580
        c.arc(x + 6 * math.sin(t * 3 + k), y, 5 + (k % 3) * 3, 0, 2 * math.pi)
        fill(c, BUB, 0.55 * A * (1 - sleeve)); c.fill()
    if sleeve > 0:
        c.rectangle(-200, -260, 400, 520); fill(c, SLEEVE, A * sleeve); c.fill()
        c.set_line_width(26); fill(c, WHITE, 0.9 * A * sleeve)
        c.move_to(-200, 40); c.curve_to(-80, -60, 60, 120, 200, 0); c.stroke()
        c.rectangle(-200, -330, 400, 75); fill(c, SILVER, A * sleeve); c.fill()
        c.rectangle(-200, 255, 400, 140); fill(c, SILVER, A * sleeve); c.fill()
    c.restore()
    c.set_line_width(8); fill(c, SILVER, A); can_path(c, d); c.stroke()
    rr(c, -40, -322, 80, 14, 6); fill(c, SILVER, A); c.fill()      # tab
    # the bottom profile, highlighted
    if bglow > 0:
        c.set_line_width(26); c.set_line_cap(1); fill(c, bcol, 0.3 * A * bglow); bottom_path(c, d); c.stroke()
    c.set_line_width(12); c.set_line_cap(1); fill(c, bcol, A); bottom_path(c, d); c.stroke(); c.set_line_cap(0)


def draw(c, t):
    A = 1 - cta_amount(t)
    hook_title(c, t, "WHY IS THE BOTTOM", "CAVED IN?", S("pressure"))
    end = ease(pr(t, wt("ring", "that's") - 0.1, 0.4))
    if end > 0:
        text(c, "WHY IS THE BOTTOM", 540, 250, 74, WHITE, "black", a=A * end)
        text(c, "CAVED IN?", 540, 345, 66, YEL, "black", a=A * end)

    # ---- state over time ----
    flip = math.pi * eio(pr(t, wt("hook", "over") - 0.3, 0.55)) + math.pi * eio(pr(t, wt("hook", "in") + 0.05, 0.55))
    sleeve = 1 - ease(pr(t, wt("pressure", "inside") - 0.2, 0.5)) + ease(pr(t, wt("ring", "that's") - 0.2, 0.5))
    sleeve = cl(sleeve)
    d = 1 - ease(pr(t, wt("flat", "flat") - 0.2, 0.4)) - eio(pr(t, wt("flat", "bulge") - 0.15, 0.4)) \
        + 2 * eio(pr(t, wt("arch", "pressed") - 0.15, 0.6))
    cx = 540 - 160 * eio(pr(t, S("thin") - 0.1, 0.6)) + 160 * eio(pr(t, wt("ring", "and") - 0.2, 0.6))
    rock = 0.13 * math.sin((t - wt("flat", "rock")) * 7.5) * ease(pr(t, wt("flat", "rock") - 0.1, 0.25)) \
        * (1 - ease(pr(t, S("arch") - 0.1, 0.4)))
    bulge = max(0.0, -d)
    table_y = CY + FOOT + 75 * bulge
    tab_a = A * ease(pr(t, S("flat") - 0.2, 0.4)) * (1 - ease(pr(t, wt("ring", "that's") - 0.2, 0.4)))

    # colour of the bottom profile per beat
    if t < S("flat") - 0.1: bcol = AMBER
    elif t < wt("arch", "pressed") - 0.1: bcol = RED
    elif t < wt("ring", "that's") - 0.1: bcol = GREEN
    else: bcol = AMBER
    bglow = 0.6 + 0.4 * math.sin(t * 6)

    # table
    if tab_a > 0:
        c.set_line_width(8); fill(c, MUTED, tab_a)
        c.move_to(cx - 300, table_y); c.line_to(cx + 300, table_y); c.stroke()

    c.save()
    if rock != 0:
        c.translate(cx, table_y); c.rotate(rock); c.translate(-cx, -table_y)
    c.translate(cx, CY); c.rotate(flip)
    can(c, t, A, d, sleeve, bcol, bglow)

    # pressure arrows inside the can
    pa = ease(pr(t, wt("pressure", "pushes") - 0.2, 0.4)) * (1 - ease(pr(t, S("thin") + 0.6, 0.4)))
    pa2 = ease(pr(t, wt("arch", "holding") - 0.2, 0.4)) * (1 - ease(pr(t, S("ring") - 0.1, 0.4)))
    pa3 = ease(pr(t, wt("flat", "bulge") - 0.2, 0.3)) * (1 - ease(pr(t, wt("flat", "and") - 0.1, 0.3)))
    pulse = 14 * math.sin(t * 7)
    if pa > 0:
        for y in (-170, -50, 70, 180):
            arrow(c, -50, y, -145 - pulse, y, AMBER, A * pa)
            arrow(c, 50, y, 145 + pulse, y, AMBER, A * pa)
        arrow(c, 0, -140, 0, -280 - pulse, AMBER, A * pa)
    for amt, col in ((pa2, GREEN), (pa3, RED)):
        if amt > 0:
            for x in (-70, 0, 70):
                by = FOOT - 100 * d * 0.75 - (10 if x else 0) * d
                arrow(c, x, by - 130, x, by - 18 + (pulse if col == RED else 0) * 0.6, col, A * amt)
    c.restore()

    # question mark at the bottom while the can is flipped
    qa = A * ease(pr(t, wt("hook", "bottom") - 0.2, 0.3)) * (1 - ease(pr(t, wt("hook", "in") + 0.1, 0.3)))
    if qa > 0:
        glow(c, cx, CY - FOOT + 60, 110, AMBER, 0.5 * qa)
        text(c, "?", cx + 230, CY - FOOT + 40, 120, AMBER, "black", a=qa)

    # magnifier on the wall
    mg = pr(t, wt("thin", "thinner") - 0.4, 0.45)
    mga = A * ease(mg) * (1 - ease(pr(t, S("flat") - 0.2, 0.4)))
    if mga > 0:
        mx, my, R = 830, 760, 170
        c.set_line_width(4); fill(c, CYAN, 0.7 * mga)
        c.move_to(cx + 172, CY - 60); c.line_to(mx - R * 0.9, my + 60); c.stroke()
        c.save(); c.translate(mx, my); safe_scale(c, back(mg), back(mg))
        c.arc(0, 0, R, 0, 2 * math.pi); fill(c, DARK, mga); c.fill()
        c.save(); c.arc(0, 0, R, 0, 2 * math.pi); c.clip()
        c.rectangle(-R, -R, R - 4, 2 * R); fill(c, DRINK, mga); c.fill()
        for k in range(6):
            f = (t * 0.5 + k / 6) % 1
            c.arc(-110 + (k * 37) % 90, 140 - f * 280, 9, 0, 2 * math.pi); fill(c, BUB, 0.6 * mga); c.fill()
        c.rectangle(-4, -R, 8, 2 * R); fill(c, SILVER, mga); c.fill()
        br = ease(pr(t, wt("thin", "tenth") - 0.2, 0.4))
        c.set_line_width(4); c.set_dash([10, 8]); fill(c, AMBER, mga * br)
        c.rectangle(-4, -95, 70, 190); c.stroke(); c.set_dash([])
        c.restore()
        c.set_line_width(8); fill(c, CYAN, mga); c.arc(0, 0, R, 0, 2 * math.pi); c.stroke()
        c.restore()
        text(c, "0.1 mm", mx + 30, my + R + 60, 40, AMBER, "black", a=mga * ease(pr(t, wt("thin", "tenth") - 0.2, 0.4)))
        text(c, "WALL", mx, my - R - 30, 34, SILVER, "black", a=mga)

    # bulge: red cross
    bx = pr(t, wt("flat", "bulge") - 0.1, 0.4)
    bxa = A * ease(bx) * (1 - ease(pr(t, S("arch") - 0.2, 0.4)))
    if bxa > 0:
        cross(c, 830, 900, 110 * back(bx), RED, a=bxa, lw=16)

    # arch dam (top view): water pushes on the curve, the curve pushes into the rock
    dm = pr(t, wt("arch", "arch") - 0.3, 0.45)
    dma = A * ease(dm) * (1 - ease(pr(t, S("ring") + 0.3, 0.4)))
    if dma > 0:
        c.save(); c.translate(830, 900); safe_scale(c, back(dm), back(dm))
        rr(c, -150, -230, 300, 150, 18); fill(c, WATER, 0.6 * dma); c.fill()
        c.set_line_width(4); fill(c, "#93C5FD", 0.8 * dma)
        for k in range(3):
            yy = -200 + k * 40 + 6 * math.sin(t * 4 + k)
            c.move_to(-130, yy); c.curve_to(-60, yy - 10, 60, yy + 10, 130, yy); c.stroke()
        rr(c, -170, -90, 50, 110, 8); fill(c, ROCK, dma); c.fill()
        rr(c, 120, -90, 50, 110, 8); fill(c, ROCK, dma); c.fill()
        c.set_line_width(20); c.set_line_cap(1); fill(c, GREEN, dma)
        c.move_to(-125, -40); c.curve_to(-60, -120, 60, -120, 125, -40); c.stroke(); c.set_line_cap(0)
        ap = ease(pr(t, wt("arch", "holding") - 0.2, 0.4))
        for x in (-60, 0, 60):
            arrow(c, x, -200, x, -118 + (8 if x else 0), WHITE, dma * ap, lw=8, head=18)
        c.restore()
        text(c, "ARCH DAM", 830, 1010, 40, GREEN, "black", a=dma)
        text(c, "(seen from above)", 830, 1055, 28, MUTED, "bold", a=dma)

    # standing ring
    rg = pr(t, wt("ring", "stands") - 0.2, 0.4)
    rga = A * ease(rg) * (1 - ease(pr(t, wt("ring", "that's") - 0.1, 0.4)))
    if rga > 0:
        y = CY + FOOT
        c.set_line_width(8); fill(c, GREEN, rga)
        c.save(); c.translate(cx, y); safe_scale(c, 1, 0.2); c.arc(0, 0, 118 * back(rg), 0, 2 * math.pi); c.restore(); c.stroke()
        for sx in (-1, 1):
            glow(c, cx + sx * 118, y, 60, GREEN, 0.8 * rga)
            c.arc(cx + sx * 118, y, 14, 0, 2 * math.pi); fill(c, GREEN, rga); c.fill()
    st = pr(t, wt("ring", "steady") - 0.2, 0.4)
    if st > 0:
        check(c, 830, 880, 120 * back(st), GREEN, a=A * ease(st) * (1 - ease(pr(t, wt("ring", "that's") - 0.1, 0.4))), lw=16)

    # ---- pills ----
    def P(lab, lid, w, until, col, bg, size=30):
        p = pr(t, wt(lid, w) - 0.2, 0.4)
        a_ = A * ease(p) * (1 - ease(pr(t, until - 0.3, 0.3)))
        pill(c, lab, 540, 470, size, bg, col, a=a_, sc=back(p), pad=22, outline=col)

    P("FLIP IT OVER", "hook", "flip", wt("hook", "why"), AMBER, DARK, 32)
    P("FIZZ PUSHES OUT", "pressure", "pushes", wt("pressure", "six"), AMBER, DARK)
    P("UP TO 6x AIR PRESSURE", "pressure", "six", S("thin") + 0.2, AMBER, DARK, 32)
    P("THINNER THAN 0.1 MM", "thin", "thinner", S("flat") + 0.2, CYAN, DARK, 32)
    P("FLAT BOTTOM = BULGE", "flat", "bulge", wt("flat", "rock"), RED, "#450A0A", 32)
    P("...AND IT ROCKS", "flat", "rock", S("arch") + 0.2, RED, "#450A0A", 32)
    P("PRESSED INTO A DOME", "arch", "pressed", wt("arch", "arch"), GREEN, "#052E2B", 32)
    P("WORKS LIKE AN ARCH DAM", "arch", "arch", S("ring") + 0.2, GREEN, "#052E2B", 30)
    P("STANDS ON A THIN RING", "ring", "stands", wt("ring", "that's") + 0.1, GREEN, "#052E2B", 32)

    for lid, s, col in (("pressure", "THE PRESSURE", AMBER), ("thin", "THE WALLS", CYAN),
                        ("flat", "THE PROBLEM", RED), ("arch", "THE FIX", GREEN)):
        scene_label(c, t, lid, s, col)
    a_ = ease(pr(t, S("ring"), 0.35)) * (1 - ease(pr(t, wt("ring", "that's") - 0.3, 0.3)))
    if a_ > 0:
        pill(c, "THE RING", 540, 200, 38, DARK, GREEN, a=A * a_, sc=0.9 + 0.1 * back(pr(t, S("ring"), 0.35)), pad=30, outline=GREEN)


def SFX():
    return [(wt("hook", "over") - 0.3, "rise"), (wt("hook", "bottom") - 0.2, "ping"),
            (wt("pressure", "inside") - 0.2, "blip"), (wt("pressure", "pushes") - 0.2, "rumble"), (wt("pressure", "six") - 0.2, "warn"),
            (wt("thin", "thinner") - 0.3, "pop"), (wt("thin", "tenth") - 0.2, "tick"),
            (wt("flat", "flat") - 0.2, "low"), (wt("flat", "bulge") - 0.2, "warn"), (wt("flat", "rock") - 0.1, "tick"),
            (wt("arch", "pressed") - 0.2, "rise"), (wt("arch", "dome") - 0.1, "ok"), (wt("arch", "arch") - 0.2, "pop"),
            (wt("arch", "holding") - 0.2, "success"),
            (wt("ring", "stands") - 0.2, "ping"), (wt("ring", "steady") - 0.2, "ok"), (wt("ring", "that's") - 0.2, "resolve")]
