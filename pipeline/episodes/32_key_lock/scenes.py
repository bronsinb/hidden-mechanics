"""Episode 32: Why does only your key open your door? (the pin tumbler lock)."""
from hm.core import *
from hm.props import *

DARK = "#0F172A"
HOUSING = "#334155"
PLUG = "#475569"
BORE = "#1E293B"
BRASS = "#FBBF24"
KEYPIN = "#FB923C"
SILVER = "#CBD5E1"

X0, X1 = 300, 980          # lock body
HT = 520                   # housing top
SY = 800                   # shear line (plug / housing boundary)
PB = 1060                  # plug bottom
KW = (870, 1050)           # keyway channel
PX = [420, 540, 660, 780, 900]
LEN = [120, 170, 100, 150, 130]   # key pin lengths
DRV = 150                  # driver pin length
REST = 1030                # key pin bottom with no key
PW = 46
SHO, TIP = 300, 965        # key blade, local x (inserted)
KEY_OUT = (0, 230)         # key offset when out of the lock


def key_profile():
    pts = [(SHO, 885)]
    for i, x in enumerate(PX):
        kt = SY + LEN[i]
        pts += [(x - 16, kt), (x + 16, kt)]
        if i + 1 < len(PX):
            v = min(1000, max(kt, SY + LEN[i + 1]) + 28)
            pts.append(((x + PX[i + 1]) / 2, v))
    pts.append((TIP, 1036))
    return pts

PROF = key_profile()


def keytop(xl):
    if xl < SHO or xl > TIP: return None
    for (a, ya), (b, yb) in zip(PROF, PROF[1:]):
        if a <= xl <= b:
            return lerp(ya, yb, (xl - a) / (b - a) if b > a else 0)
    return None


def draw_key(c, kx, ky, a, glowa=0.0):
    if a <= 0: return
    c.save(); c.translate(kx, ky)
    if glowa > 0:
        glow(c, 210, 960, 160, BRASS, 0.45 * glowa)
    # bow
    c.arc(210, 960, 85, 0, 2 * math.pi); fill(c, BRASS, a); c.fill()
    c.arc(185, 960, 26, 0, 2 * math.pi); fill(c, DARK, a); c.fill()
    rr(c, 270, 900, 40, 140, 8); fill(c, BRASS, a); c.fill()
    # blade
    c.move_to(SHO, 1045)
    for p in PROF: c.line_to(*p)
    c.line_to(TIP - 12, 1048); c.line_to(SHO, 1048); c.close_path()
    fill(c, BRASS, a); c.fill()
    c.set_line_width(3); fill(c, "#B45309", 0.8 * a)
    c.move_to(SHO + 10, 1022); c.line_to(TIP - 40, 1022); c.stroke()
    c.restore()


def spring(c, x, y0, y1, a):
    n = 7; h = (y1 - y0) / (2 * n)
    c.set_line_width(5); fill(c, "#94A3B8", a)
    c.move_to(x, y0)
    for k in range(2 * n):
        c.line_to(x + (14 if k % 2 == 0 else -14), y0 + h * (k + 0.5))
    c.line_to(x, y1); c.stroke()


def key_state(t):
    """(kx, ky, side_view_alpha_mult) for the key."""
    if t >= wt("turn", "that's") - 0.1:
        return KEY_OUT
    m1 = eio(pr(t, E("block") - 0.1, 0.45))
    m2 = eio(pr(t, S("cuts") + 0.05, 0.35))
    m3 = eio(pr(t, wt("cuts", "key") - 0.15, 1.2))
    kx = lerp(KEY_OUT[0], -700, m1) + 700 * m3
    ky = KEY_OUT[1] * (1 - m2)
    return kx, ky


def draw(c, t):
    A = 1 - cta_amount(t)
    hook_title(c, t, "WHY ONLY YOUR KEY", "OPENS YOUR DOOR?", S("pins"))
    end = ease(pr(t, wt("turn", "that's") - 0.1, 0.4))
    if end > 0:
        text(c, "WHY ONLY YOUR KEY", 540, 250, 74, WHITE, "black", a=A * end)
        text(c, "OPENS YOUR DOOR?", 540, 345, 66, YEL, "black", a=A * end)

    # side view <-> front view
    fv = ease(pr(t, wt("turn", "the", 0) + 0.3, 0.4)) * (1 - ease(pr(t, wt("turn", "that's") - 0.25, 0.35)))
    sv = A * (1 - fv)
    kx, ky = key_state(t)
    reset = 1 - ease(pr(t, wt("turn", "that's") - 0.25, 0.3))

    # plug shake when it tries to turn with no key
    jam = ease(pr(t, wt("block", "jam") - 0.1, 0.2)) * (1 - ease(pr(t, E("block") - 0.2, 0.3)))
    dx = 7 * math.sin(t * 55) * jam

    if sv > 0:
        # housing + plug
        rr(c, X0, HT, X1 - X0, SY - HT, 26); fill(c, HOUSING, sv); c.fill()
        c.rectangle(X0, SY - 20, X1 - X0, 20); c.fill()
        c.save(); c.translate(dx, 0)
        rr(c, X0, SY, X1 - X0, PB - SY, 26); fill(c, PLUG, sv); c.fill()
        c.rectangle(X0, SY, X1 - X0, 20); c.fill()
        c.rectangle(X0, KW[0], X1 - X0 + 2, KW[1] - KW[0]); fill(c, BORE, sv); c.fill()
        for x in PX:
            c.rectangle(x - PW / 2 - 4, SY, PW + 8, KW[0] - SY); fill(c, BORE, sv); c.fill()
        c.restore()
        for x in PX:
            c.rectangle(x - PW / 2 - 4, HT + 6, PW + 8, SY - HT - 6); fill(c, BORE, sv); c.fill()

        # key (behind the pins)
        kglow = ease(pr(t, wt("hook", "key") - 0.2, 0.3)) * (1 - ease(pr(t, S("pins"), 0.4)))
        draw_key(c, kx, ky + 6 * math.sin(t * 2.2) * (1 if ky > 100 else 0), sv, kglow)

        # pins
        spr = ease(pr(t, wt("pins", "springs") - 0.15, 0.2)) * (1 - ease(pr(t, E("pins") + 0.1, 0.4)))
        red = ease(pr(t, wt("block", "top") - 0.15, 0.3)) * (1 - ease(pr(t, S("cuts"), 0.4)))
        gl = ease(pr(t, wt("line", "lines") - 0.15, 0.3)) * reset
        for i, x in enumerate(PX):
            ktop = keytop(x - kx) if ky < 5 else None
            bot = REST if ktop is None else min(REST, ktop)
            bounce = spr * 10 * math.sin((t - wt("pins", "springs")) * 14 + i) * math.exp(-2.0 * max(0, t - wt("pins", "springs")))
            bot += bounce
            kp_top = bot - LEN[i]
            dr_top = kp_top - DRV
            spring(c, x, HT + 8, dr_top, sv)
            # stack highlight
            hl = pr(t, wt("pins", "stacks") + 0.15 * i - 0.1, 0.25)
            hla = ease(hl) * (1 - ease(pr(t, wt("pins", "pushed"), 0.4)))
            if hla > 0:
                glow(c, x, (dr_top + bot) / 2, 150, AMBER, 0.45 * hla)
            # driver pin
            dcol = lerp_col(SILVER, RED, red) if red > 0 else SILVER
            rr(c, x - PW / 2, dr_top, PW, DRV - 3, 10); fill(c, dcol, sv); c.fill()
            # key pin (moves with the plug)
            c.save(); c.translate(dx, 0)
            c.move_to(x - PW / 2, kp_top + 3); c.line_to(x + PW / 2, kp_top + 3)
            c.line_to(x + PW / 2, bot - 14); c.line_to(x, bot); c.line_to(x - PW / 2, bot - 14); c.close_path()
            fill(c, KEYPIN, sv); c.fill()
            c.restore()
            # split marker
            sp = ease(pr(t, wt("block", "split") - 0.1 + 0.08 * i, 0.25)) * (1 - ease(pr(t, wt("block", "key") , 0.4)))
            sp2 = ease(pr(t, wt("line", "every") + 0.12 * i - 0.1, 0.25)) * reset
            if sp > 0:
                glow(c, x, kp_top + 1, 50, WHITE, 0.8 * sp)
            if sp2 > 0 and fv < 1:
                glow(c, x, kp_top + 1, 60, GREEN, 0.9 * sp2 * sv)
                c.rectangle(x - PW / 2 - 6, kp_top - 2, PW + 12, 5); fill(c, GREEN, sv * sp2); c.fill()

        # shear line
        sla = ease(pr(t, wt("block", "split") - 0.1, 0.3)) * reset
        if sla > 0:
            col = lerp_col(CYAN, GREEN, gl)
            if red > 0 and gl == 0: col = lerp_col(CYAN, RED, red)
            c.set_line_width(6 if gl == 0 else 6 + 3 * math.sin(t * 7) * gl); c.set_dash([18, 12], -t * 40 * gl)
            fill(c, col, sv * sla); c.move_to(X0 - 20, SY); c.line_to(X1 + 20, SY); c.stroke(); c.set_dash([])

        # hook question mark
        qa = sv * ease(pr(t, wt("hook", "only") - 0.1, 0.3)) * (1 - ease(pr(t, S("pins"), 0.4)))
        qa2 = A * ease(pr(t, wt("turn", "why") - 0.2, 0.4))
        qq = max(qa, qa2)
        if qq > 0:
            glow(c, 160, 680, 110, AMBER, 0.45 * qq)
            text(c, "?", 160, 720, 130, AMBER, "black", a=qq)
        # jam: red lock icon
        ja = sv * ease(pr(t, wt("block", "jam") - 0.15, 0.3)) * (1 - ease(pr(t, S("cuts"), 0.4)))
        if ja > 0:
            lock_icon(c, 160, 690, 1.5 * back(pr(t, wt("block", "jam") - 0.15, 0.3)), 0, RED, ja)
            text(c, "STUCK", 160, 800, 34, RED, "black", a=ja)
        # line: green check on the left
        ca = sv * ease(pr(t, wt("line", "gap") - 0.15, 0.3)) * (1 - ease(pr(t, wt("turn", "core") - 0.1, 0.3)))
        if ca > 0:
            check(c, 160, 690, 120, GREEN, a=ca, lw=16, p=ease(pr(t, wt("line", "gap") - 0.15, 0.4)))

        # height brackets on "different height"
        ha = sv * ease(pr(t, wt("cuts", "different") - 0.2, 0.3)) * (1 - ease(pr(t, S("line") + 0.3, 0.4)))
        if ha > 0:
            for i, x in enumerate(PX):
                y = SY + LEN[i]
                c.set_line_width(4); fill(c, YEL, ha)
                c.move_to(x - 40, y); c.line_to(x + 40, y); c.stroke()
                c.arc(x, y, 7, 0, 2 * math.pi); c.fill()

    # ---- front view: the core turns ----
    if fv > 0:
        cx, cy = 540, 860
        rot = (math.pi / 2) * eio(pr(t, wt("turn", "spins") - 0.25, 0.8))
        c.arc(cx, cy, 300, 0, 2 * math.pi); fill(c, HOUSING, A * fv); c.fill()
        rr(c, cx - 30, cy - 300, 60, 120, 8); fill(c, BORE, A * fv); c.fill()
        rr(c, cx - 23, cy - 300, 46, 108, 10); fill(c, SILVER, A * fv); c.fill()   # driver stays put
        sg = 0.5 + 0.5 * math.sin(t * 6)
        glow(c, cx, cy, 260, GREEN, 0.25 * fv * sg)
        c.save(); c.translate(cx, cy); c.rotate(rot)
        c.arc(0, 0, 190, 0, 2 * math.pi); fill(c, PLUG, A * fv); c.fill()
        c.set_line_width(8); fill(c, GREEN, A * fv); c.arc(0, 0, 190, 0, 2 * math.pi); c.stroke()
        rr(c, -23, -190, 46, 80, 10); fill(c, KEYPIN, A * fv); c.fill()
        # keyway with key end
        c.move_to(-18, -110); c.line_to(18, -110); c.line_to(8, -40); c.line_to(22, 20); c.line_to(6, 110)
        c.line_to(-18, 110); c.line_to(-6, 30); c.line_to(-20, -30); c.close_path()
        fill(c, BRASS, A * fv); c.fill()
        c.restore()
        text(c, "SHEAR LINE", cx, cy + 360, 34, GREEN, "black", a=A * fv)
        oa = A * fv * ease(pr(t, wt("turn", "spins") + 0.4, 0.3))
        if oa > 0:
            lock_icon(c, cx + 370, cy - 250, 1.3, eout(pr(t, wt("turn", "spins") + 0.4, 0.5)), GREEN, oa)

    # ---- pills ----
    def P(lab, lid, w, until, col, bg, size=32):
        p = pr(t, wt(lid, w) - 0.2, 0.4)
        a_ = A * ease(p) * (1 - ease(pr(t, until - 0.3, 0.3)))
        pill(c, lab, 540, 450, size, bg, col, a=a_, sc=back(p), pad=22, outline=col)

    P("5-6 PIN STACKS", "pins", "five", wt("pins", "pushed"), AMBER, DARK)
    P("PUSHED DOWN BY SPRINGS", "pins", "pushed", E("pins") + 0.2, CYAN, DARK, 30)
    P("EACH STACK IS SPLIT", "block", "split", wt("block", "no"), CYAN, DARK)
    P("NO KEY = TOP PINS JAM", "block", "no", S("cuts") + 0.1, RED, "#450A0A", 30)
    P("BUMPS LIFT THE PINS", "cuts", "lift", wt("cuts", "different"), AMBER, DARK)
    P("EACH CUT = ONE HEIGHT", "cuts", "different", S("line") + 0.2, YEL, DARK, 30)
    P("ALL SPLITS ON THE GAP", "line", "lines", wt("line", "gap"), GREEN, "#052E2B", 30)
    P("THE SHEAR LINE", "line", "gap", S("turn") + 0.2, GREEN, "#052E2B")
    P("NOTHING BLOCKS IT", "turn", "nothing", wt("turn", "core") + 0.2, GREEN, "#052E2B")

    for lid, s, col in (("pins", "INSIDE THE LOCK", AMBER), ("block", "THE BLOCK", RED),
                        ("cuts", "THE KEY", YEL), ("line", "THE MATCH", GREEN)):
        scene_label(c, t, lid, s, col)
    a_ = ease(pr(t, S("turn"), 0.35)) * (1 - ease(pr(t, wt("turn", "that's") - 0.3, 0.3)))
    if a_ > 0:
        pill(c, "IT TURNS", 540, 200, 38, DARK, GREEN, a=A * a_, sc=0.9 + 0.1 * back(pr(t, S("turn"), 0.35)), pad=30, outline=GREEN)


def SFX():
    return [(wt("hook", "key") - 0.2, "ping"),
            (wt("pins", "stacks") - 0.1, "blip"), (wt("pins", "tiny") - 0.1, "tick"), (wt("pins", "springs") - 0.15, "pop"),
            (wt("block", "split") - 0.1, "blip"), (wt("block", "jam") - 0.15, "warn"), (wt("block", "core") - 0.1, "low"),
            (S("cuts") - 0.2, "rise"), (wt("cuts", "lift") - 0.1, "tick"), (wt("cuts", "stack") - 0.1, "tick"),
            (wt("cuts", "different") - 0.2, "pop"),
            (wt("line", "lines") - 0.15, "rise"), (wt("line", "split") - 0.1, "ping"), (wt("line", "gap") - 0.15, "ok"),
            (wt("turn", "nothing") - 0.1, "blip"), (wt("turn", "spins") - 0.25, "success"), (wt("turn", "that's") - 0.2, "resolve")]
