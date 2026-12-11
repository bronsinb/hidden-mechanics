"""Episode 37: How does a thermos know to keep coffee hot and ice cold? (it doesn't: two walls with a near vacuum
between them block conduction and convection, shiny walls reflect radiant heat, so heat can't cross either way)."""
from hm.core import *
from hm.props import *

DARK = "#0F172A"
STEEL = "#CBD5E1"
STEEL_D = "#64748B"
SHELL = "#475569"
VAC = "#070B16"
COFFEE = "#6B3A1E"
WATER = "#7DD3FC"
ICE = "#E0F2FE"

XS = (290, 790)                 # thermos centres: coffee, ice
OUT = (150, 600, 1290)          # outer half-width, top, bottom
INN = (100, 642, 1246)          # inner bottle half-width, top, bottom
GAP_IN = (138, 614, 1274)       # vacuum region (inside the outer wall)
WALL_A = 0                      # filled in per frame


def arrow(c, x1, y1, x2, y2, col, a, lw=9, head=22, wavy=0.0, t=0.0):
    if a <= 0: return
    ang = math.atan2(y2 - y1, x2 - x1)
    L = math.hypot(x2 - x1, y2 - y1)
    if L < 2: return
    nx, ny = -math.sin(ang), math.cos(ang)
    fill(c, col, a); c.set_line_width(lw); c.set_line_cap(1)
    hl = max(0.0, L - head * 0.8)
    n = 24
    for i in range(n + 1):
        s = hl * i / n
        w = wavy * math.sin(s / 14 - t * 10) * min(1, s / 20)
        px = x1 + math.cos(ang) * s + nx * w
        py = y1 + math.sin(ang) * s + ny * w
        if i == 0: c.move_to(px, py)
        else: c.line_to(px, py)
    c.stroke(); c.set_line_cap(0)
    c.move_to(x2, y2)
    c.line_to(x2 - head * math.cos(ang - 0.5), y2 - head * math.sin(ang - 0.5))
    c.line_to(x2 - head * math.cos(ang + 0.5), y2 - head * math.sin(ang + 0.5))
    c.close_path(); c.fill()


def win(t, a0, a1, d=0.3):
    return ease(pr(t, a0 - 0.15, d)) * (1 - ease(pr(t, a1 - 0.15, d)))


def thermos(c, t, x, kind, A, lift, outer_hi, inner_hi, air, shine, vac_hi):
    ow, ot, ob = OUT
    gw, gt, gb = GAP_IN
    # cap + neck (outer)
    rr(c, x - 92, 548, 184, 70, 14); fill(c, SHELL, A); c.fill()
    rr(c, x - 104, 506, 208, 52, 16); fill(c, "#334155", A); c.fill()
    rr(c, x - 104, 506, 208, 52, 16); c.set_line_width(4); fill(c, STEEL_D, A); c.stroke()
    # outer bottle
    if outer_hi > 0: glow(c, x, (ot + ob) / 2, 260, CYAN, 0.35 * outer_hi * A)
    rr(c, x - ow, ot, 2 * ow, ob - ot, 44); fill(c, SHELL, A); c.fill()
    if outer_hi > 0:
        rr(c, x - ow, ot, 2 * ow, ob - ot, 44); c.set_line_width(8); fill(c, CYAN, outer_hi * A); c.stroke()
    # vacuum gap
    rr(c, x - gw, gt, 2 * gw, gb - gt, 34); fill(c, VAC, A); c.fill()
    if vac_hi > 0:
        rr(c, x - gw, gt, 2 * gw, gb - gt, 34); c.set_line_width(5); fill(c, PURPLE, vac_hi * A); c.stroke()
    # air particles in the gap
    if air > 0:
        for k in range(26):
            side = -1 if k % 2 == 0 else 1
            yy = gt + 40 + (k * 47.3) % (gb - gt - 80)
            jitter = 4 * math.sin(t * 9 + k)
            px = x + side * (INN[0] + GAP_IN[0]) / 2 + jitter
            # sucked out toward the bottom-centre pump
            sx = lerp(px, x, 1 - air)
            sy = lerp(yy, gb + 20, 1 - air)
            c.arc(sx, sy, 6, 0, 2 * math.pi); fill(c, "#93C5FD", A * min(1, air * 1.5)); c.fill()
    # inner bottle (can lift out)
    iw, it, ib = INN
    dy = -lift
    c.save(); c.translate(0, dy)
    if inner_hi > 0: glow(c, x, (it + ib) / 2, 220, AMBER, 0.3 * inner_hi * A)
    rr(c, x - iw, it, 2 * iw, ib - it, 28); fill(c, STEEL, A); c.fill()
    rr(c, x - iw + 9, it + 9, 2 * iw - 18, ib - it - 18, 22); fill(c, DARK, A); c.fill()
    if inner_hi > 0:
        rr(c, x - iw, it, 2 * iw, ib - it, 28); c.set_line_width(7); fill(c, AMBER, inner_hi * A); c.stroke()
    # contents
    cx0, cx1 = x - iw + 12, x + iw - 12
    top = 720
    if kind == "hot":
        rr(c, cx0, top, cx1 - cx0, ib - 12 - top, 18); fill(c, COFFEE, A); c.fill()
        glow(c, x, 980, 150, RED, 0.35 * A)
        # surface wobble
        c.move_to(cx0, top + 6)
        for i in range(21):
            px = lerp(cx0, cx1, i / 20)
            c.line_to(px, top + 6 + 5 * math.sin(i * 0.9 + t * 4))
        c.set_line_width(5); fill(c, "#A16207", A); c.stroke()
    else:
        rr(c, cx0, top + 30, cx1 - cx0, ib - 42 - top, 18); fill(c, WATER, 0.55 * A); c.fill()
        glow(c, x, 980, 150, CYAN, 0.3 * A)
        cubes = [(-42, 790, 0.2), (36, 840, -0.3), (-18, 935, 0.5), (42, 1000, 0.1), (-42, 1070, -0.2), (14, 1140, 0.35)]
        for i, (ox, oy, rot) in enumerate(cubes):
            c.save(); c.translate(x + ox, oy + 4 * math.sin(t * 2.2 + i)); c.rotate(rot + 0.05 * math.sin(t * 1.7 + i))
            rr(c, -32, -32, 64, 64, 11); fill(c, ICE, 0.95 * A); c.fill()
            rr(c, -21, -23, 24, 9, 5); fill(c, WHITE, 0.8 * A); c.fill()
            c.restore()
    # shine sweep on the shiny walls
    if shine > 0:
        c.save(); rr(c, x - iw - 6, it - 6, 2 * iw + 12, ib - it + 12, 32); c.new_sub_path(); rr(c, x - iw + 9, it + 9, 2 * iw - 18, ib - it - 18, 22)
        c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.clip(); c.set_fill_rule(cairo.FILL_RULE_WINDING)
        c.new_path()
        sy = lerp(it - 120, ib + 120, (t * 0.6) % 1.0)
        g = cairo.LinearGradient(0, sy - 120, 0, sy + 120)
        g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(0.5, 1, 1, 1, 0.95 * shine * A); g.add_color_stop_rgba(1, 1, 1, 1, 0)
        c.set_source(g); c.paint(); c.restore()
        rr(c, x - iw, it, 2 * iw, ib - it, 28); c.set_line_width(5); fill(c, WHITE, 0.7 * shine * A); c.stroke()
    c.restore()


def steam(c, t, x, A):
    for k in range(3):
        ox = (k - 1) * 46
        ph = (t * 0.7 + k * 0.33) % 1.0
        a = A * 0.6 * math.sin(ph * math.pi)
        c.set_line_width(9); c.set_line_cap(1); fill(c, "#E2E8F0", a)
        y0 = 495 - ph * 40
        c.move_to(x + ox, y0)
        for i in range(1, 9):
            c.line_to(x + ox + 10 * math.sin(i * 0.9 + t * 3 + k), y0 - i * 9)
        c.stroke(); c.set_line_cap(0)


def heat_rays(c, t, A, mode, p, bounce, wavy):
    """Coffee: heat tries to go OUT. Ice: heat tries to come IN. p = travel 0..1, bounce 0..1 = reflected back."""
    if A <= 0: return
    xc, xi = XS
    for yy in (860, 1040):
        # coffee: from centre outward to the inner wall
        for side in (-1, 1):
            x0 = xc + side * 30
            xw = xc + side * (INN[0] - 4)
            if bounce > 0:
                xe = lerp(xw, x0, eout(bounce))
                arrow(c, xw, yy, xe, yy, "#FF6B6B", A, lw=12, head=22, wavy=wavy, t=t) if abs(xe - xw) > 10 else None
            else:
                xe = lerp(x0, xw, eout(p))
                arrow(c, x0, yy, xe, yy, "#FF6B6B", A, lw=12, head=22, wavy=wavy, t=t) if abs(xe - x0) > 10 else None
        # ice: from outside inward to the outer wall
        for side in (-1, 1):
            if side < 0: x0, xw = 548, xi - OUT[0] - 4
            else: x0, xw = 1060, xi + OUT[0] + 4
            if bounce > 0:
                xe = lerp(xw, x0, eout(bounce))
                arrow(c, xw, yy + 90, xe, yy + 90, AMBER, A, lw=9, head=22, wavy=wavy, t=t) if abs(xe - xw) > 10 else None
            else:
                xe = lerp(x0, xw, eout(p))
                arrow(c, x0, yy + 90, xe, yy + 90, AMBER, A, lw=9, head=22, wavy=wavy, t=t) if abs(xe - x0) > 10 else None
    if mode == "blocked" and p >= 1:
        for yy in (860, 1040):
            for side in (-1, 1):
                cross(c, xc + side * (INN[0] + GAP_IN[0]) / 2, yy, 16, RED, a=A, lw=7)


def draw(c, t):
    A = 1 - cta_amount(t)
    xc, xi = XS

    hook_title(c, t, "HOT COFFEE. ICE COLD.", "HOW DOES IT KNOW?", S("walls"))
    end = ease(pr(t, wt("loop", "that's") - 0.1, 0.4))
    if end > 0:
        text(c, "HOT COFFEE. ICE COLD.", 540, 250, 72, WHITE, "black", a=A * end)
        text(c, "HOW DOES IT KNOW?", 540, 345, 66, YEL, "black", a=A * end)

    # ---- state ----
    lift = 150 * eio(pr(t, wt("walls", "inside") - 0.15, 0.45)) * (1 - eio(pr(t, E("walls") - 0.05, 0.5)))
    outer_hi = win(t, wt("walls", "two"), S("vacuum"))
    inner_hi = win(t, wt("walls", "inside"), S("vacuum"))
    air = ease(pr(t, S("vacuum") - 0.1, 0.3)) * (1 - eio(pr(t, wt("vacuum", "pumped") - 0.05, 0.9)))
    vac_hi = win(t, wt("vacuum", "vacuum"), E("conduct"))
    shine = win(t, wt("mirror", "shiny"), S("both") + 0.2)

    for x, kind in ((xc, "hot"), (xi, "cold")):
        thermos(c, t, x, kind, A, lift, outer_hi, inner_hi, air, shine, vac_hi)
    steam(c, t, xc, A)

    # pump arrow during "pumped out"
    pump = win(t, wt("vacuum", "pumped"), wt("vacuum", "leaving") + 0.3)
    if pump > 0:
        for x in XS:
            arrow(c, x, OUT[2] - 10, x, OUT[2] + 70 + 10 * math.sin(t * 8), CYAN, A * pump, lw=10, head=24)
    if vac_hi > 0:
        for x in XS:
            c.save(); c.translate(x - (INN[0] + GAP_IN[0]) / 2, 1040); c.rotate(-math.pi / 2)
            text(c, "VACUUM", 0, 0, 30, PURPLE, "black", a=A * vac_hi)
            c.restore()

    # conduct: heat travels to the wall and stops
    cond = win(t, wt("conduct", "heat"), S("mirror") + 0.1)
    if cond > 0:
        p = pr(t, wt("conduct", "heat") - 0.1, 0.6)
        heat_rays(c, t, A * cond, "blocked", p, 0.0, 6)
    swirl = win(t, wt("conduct", "swirl"), S("mirror") + 0.1)
    if swirl > 0:
        for x in XS:
            cy = 720
            c.set_line_width(7); fill(c, RED, A * swirl)
            a0 = t * 5
            c.set_line_width(9); c.arc(x + OUT[0] + 40, cy, 36, a0, a0 + 4.6); c.stroke()
            cross(c, x + OUT[0] + 40, cy, 28, RED, a=A * swirl, lw=9)

    # mirror + both: heat glows to the wall and bounces back
    for a0, a1, w in ((wt("mirror", "reflect"), S("both") + 0.1, "glow"),):
        m = win(t, a0, a1)
        if m > 0:
            ph = ((t - a0 + 0.1) / 1.2) % 1.0
            p = cl(ph * 2); b = cl(ph * 2 - 1)
            heat_rays(c, t, A * m, "reflect", p, b, 9)
    both = win(t, S("both"), S("loop") + 0.1)
    if both > 0:
        ph = ((t - S("both")) / 1.1) % 1.0
        p = cl(ph * 2); b = cl(ph * 2 - 1)
        heat_rays(c, t, A * both, "reflect", p, b, 9)
        ok1 = ease(pr(t, wt("both", "leave") - 0.1, 0.3))
        ok2 = ease(pr(t, wt("both", "sneak") - 0.1, 0.3))
        check(c, xc, 1345, 40, GREEN, a=A * both * ok1, lw=10, p=eout(pr(t, wt("both", "leave") - 0.1, 0.35)))
        check(c, xi, 1345, 40, GREEN, a=A * both * ok2, lw=10, p=eout(pr(t, wt("both", "sneak") - 0.1, 0.35)))

    # question mark on "which"
    q = win(t, wt("hook", "which"), S("walls") + 0.2)
    if q > 0:
        text(c, "?", 540, 900, 150, YEL, "black", a=A * q)
    # "it doesn't" cross
    nd = win(t, wt("walls", "doesn't"), wt("walls", "two"))
    if nd > 0:
        text(c, "?", 540, 900, 150, YEL, "black", a=A * nd * 0.4)
        cross(c, 540, 860, 60, RED, a=A * nd, lw=14)

    # ---- pills ----
    def P(lab, lid, w, until, col, bg, size=32, nth=0):
        p = pr(t, wt(lid, w, nth) - 0.2, 0.4)
        a_ = A * ease(p) * (1 - ease(pr(t, until - 0.3, 0.3)))
        pill(c, lab, 540, 440, size, bg, col, a=a_, sc=back(p), pad=22, outline=col)

    P("IT DOESN'T", "walls", "doesn't", wt("walls", "two"), RED, "#3B0A0A", 36)
    P("TWO BOTTLES", "walls", "two", S("vacuum") + 0.2, CYAN, DARK, 34)
    P("AIR PUMPED OUT", "vacuum", "pumped", wt("vacuum", "vacuum"), CYAN, DARK, 32)
    P("NEAR VACUUM", "vacuum", "vacuum", S("conduct") + 0.2, PURPLE, DARK, 34)
    P("NO CONDUCTION", "conduct", "seep", wt("conduct", "swirl"), RED, "#3B0A0A", 32)
    P("NO CONVECTION", "conduct", "swirl", S("mirror") + 0.2, RED, "#3B0A0A", 32)
    P("SHINY WALLS", "mirror", "shiny", wt("mirror", "reflect"), WHITE, DARK, 32)
    P("RADIANT HEAT BOUNCES", "mirror", "reflect", S("both") + 0.2, AMBER, DARK, 30)
    P("HEAT STAYS IN", "both", "leave", wt("both", "sneak"), GREEN, "#052E2B", 32)
    P("HEAT STAYS OUT", "both", "sneak", S("loop") + 0.2, GREEN, "#052E2B", 32)

    for lid, lab, col in (("walls", "THE SECRET", CYAN), ("vacuum", "THE GAP", PURPLE), ("conduct", "BLOCK #1 + #2", RED),
                          ("mirror", "BLOCK #3", AMBER), ("both", "BOTH WAYS", GREEN)):
        scene_label(c, t, lid, lab, col)
    a_ = ease(pr(t, S("loop"), 0.35)) * (1 - ease(pr(t, wt("loop", "that's") - 0.3, 0.3)))
    if a_ > 0:
        pill(c, "HEAT JUST CAN'T CROSS", 540, 220, 38, DARK, YEL, a=A * a_, sc=0.9 + 0.1 * back(pr(t, S("loop"), 0.35)), pad=30, outline=YEL)


def SFX():
    return [(wt("hook", "coffee") - 0.1, "pop"), (wt("hook", "ice") - 0.1, "ping"), (wt("hook", "which") - 0.1, "blip"),
            (wt("walls", "doesn't") - 0.1, "warn"), (wt("walls", "two") - 0.1, "pop"), (wt("walls", "inside") - 0.1, "rise"),
            (wt("vacuum", "pumped") - 0.1, "low"), (wt("vacuum", "vacuum") - 0.1, "wake"),
            (wt("conduct", "seep") - 0.1, "tick"), (wt("conduct", "swirl") - 0.1, "tick"), (wt("conduct", "gap") - 0.1, "ok"),
            (wt("mirror", "shiny") - 0.1, "ping"), (wt("mirror", "reflect") - 0.1, "blip"),
            (wt("both", "leave") - 0.1, "success"), (wt("both", "sneak") - 0.1, "success"),
            (wt("loop", "never") - 0.1, "wake"), (wt("loop", "cold") - 0.1, "resolve")]
