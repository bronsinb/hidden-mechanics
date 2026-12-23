"""Episode 49: Open a musical card and it sings. How does it know? (A plastic strip fixed to the cover crosses the fold and
sits between two sprung metal contacts. Closed: the insulator breaks the circuit. Opening the card pulls the strip out,
the contacts meet, the battery feeds the chip and it plays. Closing slides the strip back in.)"""
from hm.core import *
from hm.props import *
import hm.core as core

DARK = "#0F172A"
PAPER, PAPER_D = "#FFF7ED", "#E7D9C6"
COVER, COVER_D = "#B91C1C", "#7F1D1D"
COPPER = "#FB923C"
PW, PH = 430, 640          # one panel of the card (front view)
FY = 830                   # card centre y (front view)
# parts on the right-hand panel, relative to the fold (x) and card centre (y)
P_CON, P_BAT, P_CHIP, P_SPK = (130, -190), (310, -190), (130, 20), (290, 170)
# side view
HX, HY = 540, 1020         # fold (hinge)
MOUTH, GLUE, INNER = 95, 95, 250   # strip leaves the slot / is glued on the cover / length of strip inside when closed
CONX = HX + MOUTH + 115    # where the contacts pinch


def win(t, a0, a1, d=0.3):
    return ease(pr(t, a0 - 0.15, d)) * (1 - ease(pr(t, a1 - 0.15, d)))


def sc_in(t, t0): return back(pr(t, t0 - 0.15, 0.35))


def tag(c, t, s, x, y, col, t0, t1, a, size=36):
    w = win(t, t0 - 0.05, t1)
    if w > 0: pill(c, s, x, y, size, DARK, col, a=a * w, outline=col, pad=22, sc=sc_in(t, t0))


def note(c, x, y, s, col, a, rot=0.0, double=False):
    if a <= 0 or s <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); safe_scale(c, s, s); fill(c, col, a)
    c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    for nx in ((-26, 30) if double else (0,)):
        c.save(); c.translate(nx, 34); c.rotate(-0.35); safe_scale(c, 1.35, 1); c.arc(0, 0, 15, 0, 2 * math.pi); c.restore(); c.fill()
        c.move_to(nx + 16, 30); c.line_to(nx + 16, -40); c.stroke()
    if double:
        c.set_line_width(16); c.move_to(-10, -40); c.line_to(46, -40); c.stroke()
    else:
        c.move_to(16, -40); c.curve_to(22, -18, 44, -16, 38, 10); c.stroke()
    c.restore()


def notes(c, t, a, x, y, spread=330, rise=330, n=7):
    """notes floating up out of (x, y); periodic so any time offset looks populated"""
    if a <= 0: return
    cols = [YEL, CYAN, GREEN, PURPLE, "#F472B6", COPPER, YEL]
    for k in range(n):
        f = (t * 0.42 + k / n) % 1
        dx = ((k * 0.618) % 1 - 0.5) * 2 * spread
        al = min(1, f * 6) * (1 - ease(pr(f, 0.7, 0.3)))
        note(c, x + dx * (0.35 + 0.65 * f) + 14 * math.sin(t * 3 + k), y - rise * f, 0.9 + 0.35 * ((k * 0.37) % 1), cols[k % 7],
             a * al, 0.2 * math.sin(t * 2.2 + k * 2), k % 2 == 0)


# ---------------- components ----------------
def coin(c, x, y, r, a, on=0.0):
    if a <= 0 or r <= 1: return
    if on > 0: glow(c, x, y, r * 1.9, AMBER, 0.55 * a * on)
    c.arc(x, y, r, 0, 2 * math.pi); fill(c, "#94A3B8", a); c.fill()
    c.arc(x, y, r * 0.84, 0, 2 * math.pi); fill(c, "#CBD5E1", a); c.fill()
    text(c, "+", x, y + r * 0.34, r, "#334155", "black", a=a)


def chip(c, x, y, s, a, on=0.0):
    if a <= 0 or s <= 0: return
    c.save(); c.translate(x, y); safe_scale(c, s, s)
    if on > 0: glow(c, 0, 0, 130, GREEN, 0.7 * a * on)
    fill(c, "#CBD5E1", a)
    for k in (-30, 0, 30):
        for q in (-1, 1): c.rectangle(q * 60 - 12, k - 6, 24, 12)
    c.fill()
    rr(c, -54, -50, 108, 100, 12); fill(c, lerp_col("#1E293B", GREEN, on), a); c.fill_preserve()
    c.set_line_width(4); fill(c, "#64748B", a); c.stroke()
    note(c, -4, 0, 0.7, WHITE if on < 0.5 else DARK, a)
    c.restore()


def speaker(c, x, y, r, a, t, on=0.0):
    if a <= 0 or r <= 1: return
    for k in range(3):
        f = (t * 1.3 + k / 3) % 1
        if on > 0:
            c.new_sub_path(); c.arc(x, y, r * (1 + 0.7 * f), 0, 2 * math.pi); c.set_line_width(6)
            fill(c, CYAN, a * on * (1 - f) * 0.8); c.stroke()
    w = r * (1 + 0.03 * on * math.sin(t * 60))
    for f, col in ((1, "#64748B"), (0.86, "#1E293B"), (0.5, "#475569"), (0.24, "#94A3B8")):
        c.new_sub_path(); c.arc(x, y, w * f, 0, 2 * math.pi); fill(c, col, a); c.fill()


def tree(c, x, y, s, a, t):
    c.save(); c.translate(x, y); safe_scale(c, s, s)
    rr(c, -16, 120, 32, 50, 4); fill(c, "#92400E", a); c.fill()
    for yy, w in ((130, 130), (50, 105), (-25, 78)):
        c.move_to(-w, yy); c.line_to(0, yy - 125); c.line_to(w, yy); c.close_path(); fill(c, "#15803D", a); c.fill()
    for k, (px, py) in enumerate(((-60, 105), (20, 95), (70, 112), (-38, 30), (35, 25), (0, -45))):
        c.new_sub_path(); c.arc(px, py, 10, 0, 2 * math.pi)
        fill(c, [YEL, CYAN, RED][k % 3], a * (0.7 + 0.3 * math.sin(t * 6 + k * 2))); c.fill()
    c.new_sub_path()
    for k in range(10):
        r = 28 if k % 2 == 0 else 12; an = -math.pi / 2 + k * math.pi / 5
        c.line_to(r * math.cos(an), -155 + r * math.sin(an))
    c.close_path(); fill(c, YEL, a); c.fill()
    c.restore()


# ---------------- front view ----------------
def front(c, t, a, op, xray=0.0, parts=(1, 1, 1), strip=0.0, on=0.0):
    """card seen from the front. op 0 = closed, 1 = lying open. The fold slides so the card stays centred."""
    if a <= 0: return
    fold = 540 - PW / 2 * (1 - ease(op))
    y0 = FY - PH / 2
    glow(c, 540, FY, 620, AMBER if on > 0 else "#1E40AF", (0.14 + 0.16 * on) * a)
    # right (inside) panel
    rr(c, fold, y0, PW, PH, 14); fill(c, lerp_col(PAPER, "#1E293B", xray), a); c.fill_preserve()
    c.set_line_width(4); fill(c, lerp_col(PAPER_D, CYAN, xray), a); c.stroke()
    pa = a * (1 - xray)
    if pa > 0:
        for k, s in enumerate(("HAPPY", "HOLIDAYS")):
            text(c, s, fold + PW / 2, FY - 60 + 80 * k, 66, COVER, "black", a=pa)
        for k in range(3):
            rr(c, fold + 85, FY + 90 + 44 * k, PW - 170 - 60 * (k == 2), 10, 5); fill(c, PAPER_D, pa); c.fill()
    if xray > 0:
        ax = a * xray
        cn, bt, ch, sp = [(fold + p[0], FY + p[1]) for p in (P_CON, P_BAT, P_CHIP, P_SPK)]
        z0, z1, z2 = parts
        wa = ax * min(1, z0, z1, z2)
        c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        fill(c, lerp_col(COPPER, YEL, on), wa)
        c.move_to(bt[0] - 60, bt[1]); c.line_to(cn[0] + 30, cn[1]); c.stroke()
        c.move_to(cn[0], cn[1] + 34); c.line_to(ch[0], ch[1] - 50); c.stroke()
        c.move_to(bt[0] + 20, bt[1] + 60); c.line_to(bt[0] + 20, ch[1]); c.line_to(ch[0] + 70, ch[1]); c.stroke()
        c.move_to(ch[0], ch[1] + 50); c.line_to(ch[0], sp[1]); c.line_to(sp[0] - 80, sp[1]); c.stroke()
        rr(c, cn[0] - 32, cn[1] - 36, 64, 72, 10); fill(c, COPPER, wa); c.fill()
        coin(c, *bt, 70 * z0, ax, on); chip(c, *ch, z1, ax, on); speaker(c, *sp, 100 * z2, ax, t, on)
    # cover: a flap turning about the fold (closed: over the right panel; open: to the left)
    k = math.cos(math.pi * op)           # 1 closed .. -1 open
    out = k < 0
    skew = 70 * math.sin(math.pi * op)
    x1 = fold + PW * k
    c.move_to(fold, y0); c.line_to(x1, y0 - skew); c.line_to(x1, y0 + PH + skew); c.line_to(fold, y0 + PH); c.close_path()
    fill(c, lerp_col(PAPER, "#1E293B", xray) if out else COVER, a); c.fill_preserve()
    c.set_line_width(4); fill(c, lerp_col(PAPER_D, CYAN, xray) if out else COVER_D, a); c.stroke()
    if not out and k > 0.02:
        c.save(); c.translate(fold + PW * k / 2, FY); safe_scale(c, k, 1)
        rr(c, -PW / 2 + 22, -PH / 2 + 22, PW - 44, PH - 44, 10); c.set_line_width(4); fill(c, "#FCA5A5", a); c.stroke()
        tree(c, 0, 40, 1.05, a, t); text(c, "OPEN ME", 0, -PH / 2 + 95, 58, WHITE, "black", a=a)
        c.restore()
    if out and op < 0.995:               # shade while it turns
        c.move_to(fold, y0); c.line_to(x1, y0 - skew); c.line_to(x1, y0 + PH + skew); c.line_to(fold, y0 + PH); c.close_path()
        fill(c, "#000000", a * 0.25 * (1 + k)); c.fill()
    # strip across the fold
    if strip > 0 and xray > 0:
        cx_ = fold + P_CON[0]
        x2 = lerp(cx_ - 200 - 90, cx_ + 20 - 60, strip)
        rr(c, cx_ - 290, FY + P_CON[1] - 22, max(8, x2 - (cx_ - 290)), 44, 8); fill(c, YEL, a * 0.92 * xray); c.fill()
        rr(c, cx_ - 300, FY + P_CON[1] - 32, 64, 64, 8); fill(c, "#A16207", a * xray); c.fill()
    if op > 0.6:
        c.set_line_width(5); fill(c, "#94A3B8", a * 0.8); c.set_dash([14, 12], 0)
        c.move_to(fold, y0); c.line_to(fold, y0 + PH); c.stroke(); c.set_dash([])


# ---------------- side view ----------------
def side(c, t, a, op):
    """edge-on cut through the card. op 0 = closed .. 1 = open flat. Returns 1 once the contacts touch."""
    if a <= 0: return 0
    th = lerp(math.radians(13), math.radians(172), op)
    ux, uy = math.cos(th), -math.sin(th)
    gx, gy = HX + GLUE * ux * 1.0, HY - 30 + GLUE * uy
    mx, my = HX + MOUTH, HY - 34
    d0 = 2 * GLUE * math.sin(math.radians(13) / 2)
    pulled = math.hypot(gx - mx, gy - my) - d0
    tip = mx + INNER - pulled
    touch = ease(pr(CONX - tip, 4, 26)) if tip < CONX else 0
    on = touch
    # housing (inside page + module)
    glow(c, CONX, HY - 40, 380, GREEN if on > 0.5 else RED, 0.22 * a)
    rr(c, HX + 60, HY - 160, 400, 185, 22); fill(c, "#1E293B", a); c.fill_preserve(); c.set_line_width(4); fill(c, "#64748B", a); c.stroke()
    rr(c, HX - 6, HY + 25, 480, 20, 8); fill(c, PAPER, a); c.fill()
    # cover board
    L_ = 440
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(20)
    lift = lerp(150, 0, ease(pr(op, 0, 0.45)))       # closed cover rests above the module
    hx, hy = HX, HY + 30
    ex, ey = hx + L_ * ux, hy + L_ * uy - lift
    if lift > 1:
        fill(c, COVER, a); c.move_to(hx, hy); c.curve_to(hx - 26, hy - lift * 0.6, hx - 4, hy - lift - 40, hx + 70 * ux + lift * 0.13, hy + 70 * uy - lift * 1.13)
        c.line_to(ex, ey); c.stroke()
    else:
        fill(c, COVER, a); c.move_to(hx, hy); c.line_to(ex, ey); c.stroke()
    # strip: glued to cover, through the slot, between the contacts
    c.set_line_width(16); c.set_line_cap(cairo.LINE_CAP_BUTT); fill(c, YEL, a)
    g_ = lerp(GLUE, 78, lift / 150)
    ggx, ggy = hx + g_ * ux + lift * 0.13, hy + g_ * uy - lift * 1.1
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(ggx, ggy); c.curve_to(lerp(HX + 20, HX, op), lerp(my, my + 20, op), mx - 40, my, mx, my); c.line_to(tip, my); c.stroke()
    c.new_sub_path(); c.arc(ggx, ggy, 15, 0, 2 * math.pi); fill(c, "#A16207", a); c.fill()
    # contacts: two springs meeting at CONX
    gap = lerp(12, 0, touch)
    cc = lerp_col(COPPER, YEL, on)
    c.set_line_width(13); c.set_line_cap(cairo.LINE_CAP_ROUND); fill(c, cc, a)
    for q in (-1, 1):
        c.move_to(HX + 420, my + q * 40); c.line_to(CONX + 80, my + q * 40); c.line_to(CONX, my + q * (gap + 7)); c.line_to(CONX - 26, my + q * (gap + 24)); c.stroke()
    if on > 0.3:
        glow(c, CONX, my, 80, YEL, a * on)
        for k in range(9):       # current: in on the top spring, back on the lower one
            f = (k / 9 + t * 0.55) % 1
            if f < 0.5: g = f * 2; p = (lerp(HX + 420, CONX + 80, g / 0.6), my - 40) if g < 0.6 else lp((CONX + 80, my - 40), (CONX, my), (g - 0.6) / 0.4)
            else: g = f * 2 - 1; p = lp((CONX, my), (CONX + 80, my + 40), g / 0.4) if g < 0.4 else (lerp(CONX + 80, HX + 420, (g - 0.4) / 0.6), my + 40)
            glow(c, *p, 24, YEL, a); c.new_sub_path(); c.arc(*p, 7, 0, 2 * math.pi); fill(c, WHITE, a); c.fill()
    # the rest of the circuit, shown as icons under the card
    wx = HX + 445
    c.set_line_width(7); fill(c, lerp_col("#475569", YEL, on), a); c.set_line_join(cairo.LINE_JOIN_ROUND)
    ym, yb = 1180, 1262      # one series loop: contact, battery, chip, speaker, back to the other contact
    c.move_to(HX + 420, my + 40); c.line_to(HX + 420, ym); c.line_to(130, ym); c.line_to(130, yb); c.line_to(wx, yb)
    c.line_to(wx, my - 40); c.line_to(HX + 420, my - 40); c.stroke()
    coin(c, 760, ym, 56, a, on); chip(c, 500, ym, 0.95, a, on); speaker(c, 225, ym, 66, a, t, on)
    return on


def eye(c, x, y, s, a, t):
    if a <= 0: return
    c.save(); c.translate(x, y); safe_scale(c, s, s)
    c.move_to(-110, 0); c.curve_to(-50, -80, 50, -80, 110, 0); c.curve_to(50, 80, -50, 80, -110, 0); c.close_path()
    fill(c, WHITE, a); c.fill()
    px = 24 * math.sin(t * 5)
    c.arc(px, 0, 40, 0, 2 * math.pi); fill(c, CYAN, a); c.fill(); c.arc(px, 0, 18, 0, 2 * math.pi); fill(c, DARK, a); c.fill()
    c.restore()


# ---------------- frame ----------------
START = 0.62      # how open the card is on the first and last frame


def front_open(t):
    T = core.TOTAL
    if t < S("shut") + 0.4:
        o = lerp(START, 1, eio(pr(t, 0.25, 0.9)))
        return o - 0.12 * win(t, wt("hook", "opened") - 0.1, wt("hook", "opened") + 0.35, 0.3)
    return START * eio(pr(t, wt("loop", "flip") - 0.1, 0.9))


def draw(c, t):
    A = 1 - cta_amount(t)
    T = core.TOTAL
    p_, st, sh, op_, cl_, lp_ = [S(k) for k in ("peel", "strip", "shut", "open", "close", "loop")]

    # ===== side view =====
    sv = win(t, sh, lp_, 0.4)
    if sv > 0:
        o = ease(pr(t, wt("open", "open"), (wt("open", "out", end=True) + 0.2 - wt("open", "open")) / 0.6))
        o *= 1 - eio(pr(t, wt("close", "close"), wt("close", "back", end=True) - wt("close", "close")))
        on = side(c, t, A * sv, o)
        notes(c, t, A * sv * on * ease(pr(t, wt("open", "chip"), 0.4)), 330, 830, 230, 400)
        quiet = A * sv
        tag(c, t, "SIDE VIEW", 540, 330, MUTED, sh + 0.1, wt("shut", "strip"), A, 34)
        tag(c, t, "PLASTIC STRIP", 540, 330, YEL, wt("shut", "strip"), wt("shut", "two") - 0.05, A, 40)
        tag(c, t, "METAL CONTACTS", 540, 330, COPPER, wt("shut", "two"), wt("shut", "plastic") - 0.1, A, 40)
        tag(c, t, "CIRCUIT BROKEN", 540, 330, RED, wt("shut", "blocks"), op_, A, 40)
        ha = win(t, wt("shut", "two"), wt("shut", "plastic"))
        if ha > 0:
            c.new_sub_path(); c.arc(CONX + 10, HY - 34, 90 + 8 * math.sin(t * 9), 0, 2 * math.pi)
            c.set_line_width(8); fill(c, WHITE, quiet * ha); c.stroke()
        xa = win(t, wt("shut", "electricity"), op_)
        if xa > 0:
            cross(c, CONX + 6, HY - 230, 80 * sc_in(t, wt("shut", "electricity")), RED, a=A * xa, lw=18)
            glow(c, HX + 400, HY - 74, 50 + 14 * math.sin(t * 12), AMBER, A * xa)
        tag(c, t, "NO SOUND", 250, 1060, RED, wt("shut", "sound"), op_, A, 38)
        tag(c, t, "STRIP PULLED OUT", 540, 330, YEL, wt("open", "pulls"), wt("open", "metal") - 0.05, A, 40)
        tag(c, t, "CIRCUIT COMPLETE", 540, 330, GREEN, wt("open", "metal"), cl_, A, 40)
        tag(c, t, "STRIP BACK IN", 540, 330, YEL, wt("close", "strip"), wt("close", "silence") - 0.05, A, 40)
        tag(c, t, "SILENCE", 540, 330, RED, wt("close", "silence"), lp_, A, 40)

    # ===== front view =====
    fv = 1 - sv if sv > 0 else 1
    o = front_open(t)
    if fv > 0:
        xr = ease(pr(t, wt("peel", "paper") - 0.1, 0.5)) if t < lp_ - 0.5 else 0
        parts = [sc_in(t, wt("peel", w)) for w in ("battery", "chip", "speaker")]
        sp = eio(pr(t, wt("strip", "plastic") - 0.05, wt("strip", "fold") - wt("strip", "plastic")))
        front(c, t, A * fv, o, xr, parts, sp)
        if xr < 1:
            la = 1 - ease(pr(t, p_ - 0.15, 0.4)) if t < sh else ease(pr(t, wt("loop", "switch") - 0.1, 0.4))
            tt = t if t < sh else t - T          # same note positions on last and first frame
            notes(c, tt + 7.0, A * fv * la, 560, 740, 420, 330, 9)
        # hook extras
        qa = win(t, wt("hook", "how") - 0.05, p_)
        for qx, d in ((130, 0), (950, 0.35)):
            text(c, "?", qx, 1335 + 12 * math.sin(t * 5 + d * 9), 170 * sc_in(t, wt("hook", "how") + d) + 1, YEL, "black", a=A * qa)
        # peel labels
        if t < sh:
            fold = 540
            tag(c, t, "COIN BATTERY", fold - 215, FY + P_BAT[1], AMBER, wt("peel", "battery"), st, A)
            tag(c, t, "MUSIC CHIP", fold - 215, FY + P_CHIP[1], GREEN, wt("peel", "chip"), st, A)
            tag(c, t, "SPEAKER", fold - 215, FY + P_SPK[1], CYAN, wt("peel", "speaker"), st, A)
            tag(c, t, "PLASTIC STRIP", fold - 215, FY - 60, YEL, wt("strip", "strip"), sh, A)
            tag(c, t, "THE FOLD", fold, 1230, WHITE, wt("strip", "fold"), sh, A)
        # loop: no eyes in there
        ea = win(t, wt("loop", "card"), wt("loop", "flip") - 0.1)
        eye(c, 540, 800, 1.25 * sc_in(t, wt("loop", "card")), A * ea, t)
        cross(c, 540, 800, 260 * pr(t, wt("loop", "never"), 0.2), RED, a=A * ea, lw=26)
        tag(c, t, "YOU = THE SWITCH", 540, 1255, GREEN, wt("loop", "switch"), T - 0.45, A, 44)

    # ===== titles =====
    L1, L2 = "THIS CARD SINGS", "HOW DOES IT KNOW?"
    hook_title(c, t, L1, L2, p_)
    b = ease(pr(t, T - 0.75, 0.4))
    if b > 0:
        text(c, L1, 540, 250, 74, WHITE, "black", a=A * b); text(c, L2, 540, 345, 66, YEL, "black", a=A * b)
    for lid, lab, col in (("peel", "UNDER THE PAPER", CYAN), ("strip", "THE HIDDEN PART", YEL), ("shut", "CARD CLOSED", RED),
                          ("open", "CARD OPEN", GREEN), ("close", "CLOSED AGAIN", RED)):
        scene_label(c, t, lid, lab, col)
    lb = win(t, lp_ + 0.15, T - 0.75)
    if lb > 0: pill(c, "IT CAN'T SEE YOU", 540, 200, 38, DARK, CYAN, a=A * lb, outline=CYAN, pad=30)


def SFX():
    return [(0.3, "success"), (wt("hook", "how") - 0.1, "low"), (wt("hook", "opened"), "blip"),
            (wt("peel", "paper") - 0.1, "rise"), (wt("peel", "battery") - 0.1, "pop"), (wt("peel", "chip") - 0.1, "pop"),
            (wt("peel", "speaker") - 0.1, "pop"), (wt("strip", "plastic") - 0.05, "ping"), (wt("strip", "fold") - 0.1, "blip"),
            (wt("shut", "two") - 0.1, "blip"), (wt("shut", "blocks"), "warn"), (wt("shut", "sound"), "low"),
            (wt("open", "pulls") - 0.1, "rise"), (wt("open", "touches") - 0.1, "ok"), (wt("open", "power") - 0.1, "wake"),
            (wt("open", "plays") - 0.1, "success"), (wt("close", "slides") - 0.1, "blip"), (wt("close", "silence") - 0.1, "low"),
            (wt("loop", "never") - 0.1, "warn"), (wt("loop", "switch") - 0.1, "resolve")]
