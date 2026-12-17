"""Episode 43: A candle's wick isn't the fuel. (The flame melts wax, the wick soaks it up, heat turns it to vapor and
the vapor burns. White smoke after blowing out = condensed wax vapor, so lighting the smoke relights the candle.)"""
from hm.core import *
from hm.props import *

DARK = "#0F172A"
WAX, WAXD, LIQ = "#F1DFBB", "#CDB282", "#F59E0B"
HOT = "#F97316"
CX, TOP, BOT, HW = 540, 1030, 1325, 235      # candle: centre, rim, bottom, half width
TIP = (556, 858)                             # wick tip
MATCH = (0, 590)                             # height where the match meets the smoke


def win(t, a0, a1, d=0.3):
    return ease(pr(t, a0 - 0.15, d)) * (1 - ease(pr(t, a1 - 0.15, d)))


def hsh(k): return (math.sin(k * 12.9898 + 4.1) * 43758.5453) % 1


def wick_pt(f):
    """0 = deep in the wax, 1 = tip"""
    y = lerp(1235, TIP[1], f)
    return (CX + 16 * ease((960 - y) / 102), y)


def smoke_x(y, t):
    k = cl((TIP[1] - y) / 380)
    return TIP[0] + (46 * math.sin(y * 0.017 + t * 2.6) + 16 * math.sin(y * 0.041 + t * 4.1)) * k ** 0.8


def T_OUT(): return wt("smoke", "out") - 0.05
def T_LIT(): return wt("jump", "smoke") - 0.05
def T_RUN(): return wt("jump", "jumps") - 0.05
def T_ON(): return wt("jump", "down", end=True)


def flame(c, x, y, h, w, t, a, lean=0.0, inner=0.0, seed=0.0):
    """teardrop flame, base at (x, y)"""
    if a <= 0 or h < 2: return
    fl = 1 + 0.035 * math.sin(t * 11 + seed) + 0.025 * math.sin(t * 17.3 + seed * 2)
    sw = lean * h + h * (0.035 * math.sin(t * 5.2 + seed) + 0.02 * math.sin(t * 9.7))
    h *= fl

    def path(hh, ww, b=0):
        s = sw * hh / h
        c.new_path(); c.move_to(x + s, y - hh)
        c.curve_to(x + s * .55 + ww * .35, y - hh * .72, x + ww * 1.12 + s * .2, y - hh * .5, x + ww, y - hh * .24 - b)
        c.curve_to(x + ww * .9, y - b, x + ww * .4, y + h * .02 - b, x, y + h * .02 - b)
        c.curve_to(x - ww * .4, y + h * .02 - b, x - ww * .9, y - b, x - ww, y - hh * .24 - b)
        c.curve_to(x - ww * 1.12 + s * .2, y - hh * .5, x + s * .55 - ww * .35, y - hh * .72, x + s, y - hh)
        c.close_path()

    glow(c, x + sw * .4, y - h * .45, h * 1.15, HOT, 0.42 * a)
    path(h, w)
    g = cairo.LinearGradient(0, y - h, 0, y)
    for p, col, al in ((0, "#F97316", .92), (.35, "#FBBF24", 1), (.72, "#FDBA3A", .95), (.9, "#60A5FA", .75), (1, "#2563EB", .6)):
        g.add_color_stop_rgba(p, *hexc(col)[:3], al * a)
    c.set_source(g); c.fill()
    path(h * .74, w * .62, h * .05)
    g = cairo.LinearGradient(0, y - h * .8, 0, y)
    g.add_color_stop_rgba(0, 1, .98, .82, .95 * a); g.add_color_stop_rgba(.65, 1, .9, .5, .75 * a); g.add_color_stop_rgba(1, 1, .8, .3, 0)
    c.set_source(g); c.fill()
    if inner > 0:                       # dark zone around the wick, where the wax vapor sits
        path(h * .44, w * .52, h * .015); fill(c, "#5B2A0C", .72 * inner * a); c.fill()


def wick(c, a, soak, blue, ember, warn):
    pts = [wick_pt(i / 30) for i in range(31)]

    def line(w, col, al, i0=0):
        c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.move_to(*pts[i0])
        for p in pts[i0 + 1:]: c.line_to(*p)
        fill(c, col, al); c.stroke()
    if warn > 0: line(64, RED, .35 * warn * a, 16); line(44, RED, .9 * warn * a, 16)
    if blue > 0: line(62, CYAN, .28 * blue * a, 15); line(46, CYAN, .95 * blue * a, 15)
    line(34, "#1E293B", a); line(28, "#E7E0D2", a)
    if soak > 0:
        n = int(30 * soak)
        if n > 1:
            c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:n + 1]]
            c.set_line_width(28); fill(c, LIQ, .8 * a); c.stroke()
    for i in range(1, 30):              # braid
        x, y = pts[i]; c.set_line_width(4); fill(c, "#7C6A4D", .65 * a)
        c.move_to(x - 11, y + 5); c.line_to(x + 11, y - 5); c.stroke()
    c.move_to(*pts[26]); [c.line_to(*p) for p in pts[27:]]
    c.set_line_width(28); fill(c, "#231815", .9 * a); c.stroke()
    if ember > 0:
        glow(c, TIP[0], TIP[1], 60, RED, .9 * ember * a)
        c.arc(TIP[0], TIP[1], 11, 0, 2 * math.pi); fill(c, "#FF7A2E", ember * a); c.fill()
    c.set_line_cap(cairo.LINE_CAP_BUTT)


def candle(c, t, a, pool, hi):
    rr(c, CX - 330, BOT - 6, 660, 30, 15); fill(c, "#475569", a); c.fill()
    rr(c, CX - 210, BOT + 20, 420, 16, 8); fill(c, "#334155", a); c.fill()
    if hi > 0: glow(c, CX, 1180, 420, AMBER, .6 * hi * a)
    d = 22 + 78 * pool; pw = 130 + 70 * pool
    c.new_path(); c.move_to(CX - HW, BOT); c.line_to(CX - HW, TOP + 14); c.curve_to(CX - HW, TOP - 8, CX - HW + 30, TOP - 8, CX - pw, TOP + 6)
    c.curve_to(CX - pw * .75, TOP + d * 1.25, CX + pw * .75, TOP + d * 1.25, CX + pw, TOP + 6)
    c.curve_to(CX + HW - 30, TOP - 8, CX + HW, TOP - 8, CX + HW, TOP + 14); c.line_to(CX + HW, BOT); c.close_path()
    g = cairo.LinearGradient(CX - HW, 0, CX + HW, 0)
    g.add_color_stop_rgba(0, *hexc(WAXD)[:3], a); g.add_color_stop_rgba(.3, *hexc(WAX)[:3], a); g.add_color_stop_rgba(.75, *hexc(WAX)[:3], a); g.add_color_stop_rgba(1, *hexc(WAXD)[:3], a)
    c.set_source(g); c.fill_preserve()
    c.set_line_width(5 + 5 * hi); fill(c, lerp_col("#8B7247", AMBER, hi), a); c.stroke()
    # liquid wax
    lv = TOP + 14
    k = pw * .97
    c.move_to(CX - k, lv); c.curve_to(CX - k * .74, TOP + d * 1.23, CX + k * .74, TOP + d * 1.23, CX + k, lv)
    for i in range(21):
        x = CX + k - i * k / 10; c.line_to(x, lv + 2.5 * math.sin(t * 5 + i * .9))
    c.close_path(); fill(c, LIQ, .88 * a); c.fill()
    c.set_line_width(5); fill(c, "#FDE68A", .9 * a); c.move_to(CX - k + 8, lv); c.line_to(CX + k - 8, lv); c.stroke()


def towel(c, x, y, r, t, a):
    """lens: paper towel with its end in a glass of liquid, soaking it up"""
    if a <= 0: return
    c.arc(x, y, r, 0, 2 * math.pi); fill(c, "#0B1426", .97 * a); c.fill_preserve(); c.set_line_width(7); fill(c, AMBER, a); c.stroke()
    s = ease(pr(t, wt("melt", "like") - .1, .95))
    rr(c, x - 44, y - 108, 88, 178, 6); fill(c, WHITE, a); c.fill()
    top = lerp(y + 45, y - 70, s)
    c.move_to(x - 44, y + 70); c.line_to(x - 44, top)
    for i in range(9): c.line_to(x - 44 + i * 11, top + 6 * math.sin(i * 1.7 + t * 3))
    c.line_to(x + 44, y + 70); c.close_path(); fill(c, LIQ, .75 * a); c.fill()
    for i in range(5):
        for j in range(9): c.arc(x - 34 + i * 17, y - 98 + j * 18, 2.6, 0, 2 * math.pi); fill(c, "#94A3B8", .55 * a); c.fill()
    c.rectangle(x - 78, y + 42, 156, 52); fill(c, LIQ, .6 * a); c.fill()
    c.set_line_width(7); fill(c, "#CBD5E1", a); c.move_to(x - 81, y + 5); c.line_to(x - 81, y + 97); c.line_to(x + 81, y + 97); c.line_to(x + 81, y + 5); c.stroke()


def smoke(c, t, a, y_top, y_bot=None):
    y_bot = y_bot or TIP[1] - 6
    if a <= 0 or y_top >= y_bot - 8: return
    n = 60
    for lw, al in ((64, .10), (36, .20), (15, .70)):
        L_, R_ = [], []
        for i in range(n + 1):
            y = lerp(y_bot, y_top, i / n); q = cl((TIP[1] - y) / 380); x = smoke_x(y, t)
            hw = lw * (.25 + .75 * q) / 2 + 1.5
            L_.append((x - hw, y)); R_.append((x + hw, y))
        c.new_path(); c.move_to(*L_[0])
        for p in L_[1:] + R_[::-1]: c.line_to(*p)
        c.close_path()
        g = cairo.LinearGradient(0, TIP[1], 0, min(y_top, TIP[1] - 30))
        rgb = hexc("#E2E8F0")[:3]
        g.add_color_stop_rgba(0, *rgb, a * al); g.add_color_stop_rgba(.55, *rgb, a * al * .85); g.add_color_stop_rgba(1, *rgb, 0)
        c.set_source(g); c.fill()


def match(c, x, y, t, a, lit=1.0):
    if a <= 0: return
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(19); fill(c, "#D9A765", a)
    c.move_to(x, y); c.line_to(x + 640, y + 165); c.stroke()
    c.set_line_width(19); fill(c, "#3F2A1D", a); c.move_to(x, y); c.line_to(x + 60, y + 15); c.stroke()
    c.arc(x, y, 17, 0, 2 * math.pi); fill(c, "#7F1D1D", a); c.fill(); c.set_line_cap(cairo.LINE_CAP_BUTT)
    flame(c, x + 4, y + 12, 120 * lit, 33, t, a, seed=2.0)


def arrow(c, p, q, col, a, lw=12, h=26):
    if a <= 0: return
    an = math.atan2(q[1] - p[1], q[0] - p[0])
    c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); fill(c, col, a)
    c.move_to(*p); c.line_to(*q)
    c.move_to(q[0] - h * math.cos(an - .6), q[1] - h * math.sin(an - .6)); c.line_to(*q); c.line_to(q[0] - h * math.cos(an + .6), q[1] - h * math.sin(an + .6)); c.stroke()
    c.set_line_cap(cairo.LINE_CAP_BUTT)


def draw(c, t):
    A = 1 - cta_amount(t)
    to, tl, tr, tn = T_OUT(), T_LIT(), T_RUN(), T_ON()
    back_ = ease(pr(t, wt("loop", "because") - .05, .4))
    hook_title(c, t, "IT'S NOT THE WICK.", "SO WHAT'S BURNING?", S("melt"))
    if back_ > 0:
        text(c, "IT'S NOT THE WICK.", 540, 250, 74, WHITE, "black", a=A * back_)
        text(c, "SO WHAT'S BURNING?", 540, 345, 66, YEL, "black", a=A * back_)

    pool = .3 + .7 * ease(pr(t, wt("melt", "melts") - .1, 1.0)) - .7 * ease(pr(t, S("loop") + .3, 2.6))
    soak = .55 + .45 * ease(pr(t, wt("melt", "soaks") - .1, .7))
    if t < wt("melt", "soaks") - .1: soak = .0 + .55 * ease(pr(t, wt("melt", "melts"), .8))
    soak *= 1 - ease(pr(t, S("loop") + .3, 2.4))
    z = ease(pr(t, S("gas") - .25, .7)) * (1 - ease(pr(t, S("smoke") - .3, .6)))
    inner = .45 + .55 * z
    lit = (1 - eout(pr(t, to, .22))) if t < tn else back(pr(t, tn - .05, .35))
    blow = pr(t, wt("smoke", "blow") - .1, .2) * (1 - pr(t, to + .25, .3))
    lean = .75 * ease(blow) if t < tn else 0

    c.save()
    s = 1 + .62 * z
    c.translate(540, lerp(0, 915, z)); safe_scale(c, s, s); c.translate(-540, -lerp(0, 872, z))

    hk = (1 - ease(pr(t, S("melt") - .15, .3))) + ease(pr(t, wt("loop", "wick") - .35, .3))
    candle(c, t, A, pool, max(win(t, wt("melt", "wax"), wt("melt", "melts")), .0))
    cool = win(t, wt("cool", "protects"), S("smoke") - .1)
    # flame behind, then wick, so the wick stays readable
    flame(c, 548, 966, 385 * lit, 92 * (.5 + .5 * lit), t, A * cl((lit - .12) * 3), lean, inner)
    puls = .75 + .25 * math.sin(t * 7)
    wick(c, A, soak, cool * puls, (pr(t, to, .2) * (1 - pr(t, tn - .1, .2))) * (.7 + .3 * math.sin(t * 8)), min(1, hk) * puls)

    # heat going down onto the wax
    hd = win(t, wt("melt", "flame"), wt("melt", "wick") - .1)
    if hd > 0:
        for sx in (-1, 1):
            f = (t * 1.7) % 1; yy = 925 + 46 * f
            arrow(c, (CX + sx * 128, yy - 45), (CX + sx * 128, yy + 22), HOT, A * hd * (1 - .5 * f), 13, 26)
    # liquid climbing the wick
    cl_ = win(t, wt("melt", "soaks"), S("smoke") - .3)
    if cl_ > 0:
        for k in range(7):
            f = (t * .55 + k / 7) % 1
            x, y = wick_pt(.35 + .6 * f)
            c.arc(x, y, 7.5, 0, 2 * math.pi); fill(c, "#FEF3C7", A * cl_ * math.sin(math.pi * f) ** .5); c.fill()
    # wax vapor leaving the wick, igniting further out
    gs = win(t, wt("gas", "turns"), S("smoke") - .2)
    burn = ease(pr(t, wt("gas", "gas", 1) - .05, .4))
    if gs > 0:
        for k in range(34):
            f = (t * .55 + k / 34 + .02 * hsh(k + 90)) % 1
            y0 = 872 + (k * 37) % 72; sx = 1 if hsh(k + 40) > .5 else -1
            x = wick_pt((1235 - y0) / (1235 - TIP[1]))[0] + sx * (15 + (12 + 54 * hsh(k)) * eout(f) * (1 - .55 * f)) + 5 * math.sin(t * 5 + k * 2); y = y0 - 205 * f ** 1.25
            hotf = burn * ease((f - .45) / .25)
            r = 5 + 4 * f + 2 * ((k * .29) % 1)
            al = A * gs * min(1, f * 8) * (1 - ease((f - .75) / .25))
            if hotf > .05: glow(c, x, y, 34, YEL, .8 * hotf * al)
            c.arc(x, y, r, 0, 2 * math.pi); fill(c, lerp_col("#C4B5FD", "#FFFBEB", hotf), al); c.fill_preserve()
            c.set_line_width(2.5); fill(c, lerp_col("#4C1D95", "#EA580C", hotf), al); c.stroke()
    # heat carried away
    ha = win(t, wt("cool", "carries"), S("smoke") - .1)
    if ha > 0:
        for k, an in enumerate((-155, -190, -25, 10)):
            f = (t * 1.1 + k * .25) % 1; an = math.radians(an)
            ox, oy = 550 + math.cos(an) * (78 + 55 * f), 905 + math.sin(an) * (78 + 55 * f)
            arrow(c, (ox, oy), (ox + math.cos(an) * 62, oy + math.sin(an) * 62), RED, A * ha * math.sin(math.pi * f), 10, 22)
    c.restore()

    if z > 0:       # keep the caption zone clean while zoomed in
        g = cairo.LinearGradient(0, 1300, 0, 1400)
        g.add_color_stop_rgba(0, *hexc("#080D19")[:3], 0); g.add_color_stop_rgba(1, *hexc("#080D19")[:3], .94 * z)
        c.set_source(g); c.rectangle(0, 1300, W, H - 1300); c.fill()
    # ---- hook labels ----
    if hk > 0:
        al = A * min(1, hk)
        c.set_line_width(5); fill(c, RED, al); c.move_to(770, 905); c.line_to(592, 905); c.stroke()
        pill(c, "WICK", 845, 905, 40, DARK, RED, a=al, outline=RED, pad=26)
        x_ = pr(t, wt("hook", "isn't") - .05, .25) if t < S("melt") + 1 else pr(t, wt("loop", "isn't") - .1, .25)
        if x_ > 0: cross(c, 845, 905, 110 * back(x_), RED, a=al, lw=15)
    q = win(t, wt("hook", "what's"), S("melt") + .1)
    if q > 0:
        p = back(pr(t, wt("hook", "what's") - .15, .35)) * (1 + .05 * math.sin(t * 9))
        for (x, y, sz) in ((240, 730, 170), (820, 660, 120)):
            c.save(); c.translate(x, y + 12 * math.sin(t * 4 + x)); safe_scale(c, p, p); text(c, "?", 0, 50, sz, YEL, "black", a=A * q); c.restore()
    # ---- melt ----
    wx = win(t, wt("melt", "wax"), wt("melt", "pool"))
    if wx > 0: pill(c, "WAX = THE FUEL", 540, 1235, 42, DARK, AMBER, a=A * wx, outline=AMBER, sc=back(pr(t, wt("melt", "wax") - .15, .35)))
    po = win(t, wt("melt", "pool"), S("gas"))
    if po > 0:
        pill(c, "MELTED WAX", 540, 1235, 38, DARK, AMBER, a=A * po, outline=AMBER, sc=back(pr(t, wt("melt", "pool") - .15, .35)))
    tw_ = win(t, wt("melt", "soaks") + .1, S("gas") - .05)
    if tw_ > 0:
        towel(c, 215, 750, 155 * back(pr(t, wt("melt", "soaks") - .05, .35)), t, A * tw_)
        pill(c, "SOAKS UP", 820, 830, 38, DARK, AMBER, a=A * tw_, outline=AMBER)
        f = (t * 1.5) % 1
        arrow(c, (820, 770 - 18 * f), (820, 680 - 18 * f), AMBER, A * tw_, 14, 30)

    # ---- pills at the top of the stage ----
    def PL(lab, lid, w, until, col, nth=0, y=440):
        p = pr(t, wt(lid, w, nth) - .2, .4)
        pill(c, lab, 540, y, 40, DARK, col, a=A * ease(p) * (1 - ease(pr(t, until - .3, .3))), sc=back(p), pad=24, outline=col)

    def side(lab, x, y, target, col, a0, a1):
        al = A * win(t, a0, a1)
        if al <= 0: return
        c.set_line_width(5); fill(c, col, al); c.move_to(x, y); c.line_to(*target); c.stroke()
        c.arc(*target, 8, 0, 2 * math.pi); c.fill()
        pill(c, lab, x, y, 34, DARK, col, a=al, outline=col, sc=back(pr(t, a0 - .15, .35)), pad=20)
    side("LIQUID WAX", 200, 1130, (528, 1040), AMBER, wt("gas", "liquid"), S("cool") - .1)
    side("WAX GAS", 890, 890, (620, 850), PURPLE, wt("gas", "gas"), S("cool") - .1)
    PL("WHAT'S BURNING: WAX GAS", "gas", "gas", S("cool") + .05, YEL, nth=1, y=315)
    PL("GAS CARRIES HEAT AWAY", "cool", "carries", S("smoke"), CYAN, y=315)
    side("WICK PROTECTED", 225, 1130, (530, 985), CYAN, wt("cool", "wick"), S("smoke") - .1)

    # ---- smoke: blow it out ----
    if blow > 0:
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for k in range(6):
            f = (t * 2.6 + k * .37) % 1; y = 700 + k * 46; x = lerp(40, 420, f)
            c.set_line_width(11); fill(c, "#BAE6FD", A * blow * math.sin(math.pi * f)); c.move_to(x, y); c.curve_to(x + 35, y - 14, x + 70, y + 14, x + 110, y); c.stroke()
        c.set_line_cap(cairo.LINE_CAP_BUTT)
    grow = eout(pr(t, to + .05, .9))
    if t > to:
        yt = lerp(TIP[1], 495, grow)
        run = eio(pr(t, tr, tn - tr))
        fy = lerp(MATCH[1], TIP[1] + 40, run)
        if t < tl: smoke(c, t, A, yt)
        elif t < tn:
            smoke(c, t, A * (1 - .9 * pr(t, tl, .3)), yt, MATCH[1])
            smoke(c, t, A, fy, None)
            # flame running down the trail, with a fading streak behind it
            tail = min(fy - MATCH[1], 190) * ease(pr(t, tr, .2))
            if tail > 8:
                for lw, col, al in ((44, HOT, .30), (26, AMBER, .55), (11, "#FEF3C7", .9)):
                    L_, R_ = [], []
                    for i in range(25):
                        f = i / 24; y = fy - tail * f; x = smoke_x(y, t); hw = lw / 2 * (1 - f)
                        L_.append((x - hw, y)); R_.append((x + hw, y))
                    c.new_path(); c.move_to(*L_[0])
                    for p in L_[1:] + R_[::-1]: c.line_to(*p)
                    c.close_path(); fill(c, col, A * al); c.fill()
            flame(c, smoke_x(fy, t), fy + 34, 135 * back(pr(t, tl, .25)), 40, t, A)
        else: smoke(c, t, A * (1 - pr(t, tn, .35)), yt, TIP[1] - 200)
    ws = win(t, wt("smoke", "white"), S("jump") + .05)
    if ws > 0:
        ok = t >= wt("smoke", "unburned") - .1
        c.set_line_width(5); fill(c, WHITE, A * ws); c.move_to(720, 700); c.line_to(600, 700); c.stroke()
        pill(c, "WHITE SMOKE", 845, 700, 36, DARK, WHITE, a=A * ws, outline=WHITE, pad=20, sc=back(pr(t, wt("smoke", "white") - .15, .35)))
        if ok: pill(c, "= UNBURNED WAX", 835, 785, 36, DARK, AMBER, a=A * ws, outline=AMBER, pad=20, sc=back(pr(t, wt("smoke", "unburned") - .15, .35)))
    # ---- match ----
    tm = S("jump") - .35
    if t > tm:
        into = eout(pr(t, tm, .65)); out = ease(pr(t, wt("loop", "because") - .25, .6))
        mx = lerp(1180, smoke_x(MATCH[1], tl) + 42, into) + 900 * out
        match(c, mx, MATCH[1] + 12, t, A)
    jm = win(t, tr, S("loop") + .05)
    if jm > 0:
        f = (t * 1.8) % 1
        arrow(c, (385, 640 + 50 * f), (385, 800 + 50 * f), HOT, A * jm, 16, 36)
        pill(c, "FLAME JUMPS", 210, 740, 34, DARK, HOT, a=A * jm, outline=HOT, pad=20, sc=back(pr(t, tr - .15, .35)))
    nt = win(t, wt("loop", "never") - .1, wt("loop", "because") + .05)
    if nt > 0:      # the gap between match and wick
        c.set_line_width(6); fill(c, GREEN, A * nt)
        c.move_to(760, 665); c.line_to(760, 858); c.stroke()
        for y in (665, 858): c.move_to(735, y); c.line_to(785, y); c.stroke()
        pill(c, "NEVER TOUCHED", 870, 910, 34, DARK, GREEN, a=A * nt, outline=GREEN, pad=20, sc=back(pr(t, wt("loop", "never") - .25, .35)))
    for lid, lab, col in (("melt", "STEP 1: MELT", AMBER), ("gas", "STEP 2: LIQUID TO GAS", PURPLE), ("cool", "WHY THE WICK SURVIVES", CYAN),
                          ("smoke", "THE PROOF", GREEN), ("jump", "LIGHT THE SMOKE", HOT)):
        scene_label(c, t, lid, lab, col)
    a_ = ease(pr(t, S("loop"), .35)) * (1 - back_)
    if a_ > 0: pill(c, "THE WICK? UNTOUCHED.", 540, 200, 38, DARK, GREEN, a=A * a_, pad=30, outline=GREEN)


def SFX():
    return [(wt("hook", "isn't"), "warn"), (wt("hook", "what's") - .1, "blip"), (wt("melt", "wax") - .05, "ok"), (wt("melt", "melts"), "low"),
            (wt("melt", "soaks") - .1, "rise"), (wt("melt", "like"), "blip"), (wt("gas", "turns"), "rise"), (wt("gas", "gas") - .1, "pop"),
            (wt("gas", "gas", 1) - .1, "success"), (wt("cool", "protects") - .1, "wake"), (wt("cool", "carries"), "ping"),
            (T_OUT(), "low"), (wt("smoke", "white") - .1, "pop"), (wt("smoke", "unburned") - .1, "ok"), (T_LIT(), "pop"), (T_RUN(), "rise"),
            (T_ON() - .05, "success"), (wt("loop", "never") - .1, "blip"), (wt("loop", "isn't"), "warn")]
