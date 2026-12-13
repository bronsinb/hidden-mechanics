"""Episode 39: A gas pump nozzle has no electronics, so how does it know the tank is full? (Venturi auto shut-off:
flowing fuel sucks air in through a tiny hole near the spout tip and up a thin tube; when fuel covers the hole the air
is cut off, suction builds in a chamber, pulls a rubber diaphragm, which trips a latch, and a spring slams the valve)."""
from hm.core import *
from hm.props import *

DARK = "#0F172A"
FUEL = "#F59E0B"
FUEL_D = "#B45309"
BODY = "#16A34A"
BODY_D = "#14532D"
METAL = "#CBD5E1"
METAL_D = "#64748B"
RUBBER = "#A78BFA"

# ---- stage A geometry (world) ----
B = (585, 612)                  # spout root at the handle
T = (340, 985)                  # spout tip
_len = math.hypot(T[0] - B[0], T[1] - B[1])
D = ((T[0] - B[0]) / _len, (T[1] - B[1]) / _len)   # along spout toward tip
N = (-D[1], D[0])               # normal (points down-right)
if N[0] < 0: N = (-N[0], -N[1])
HW = 17                          # spout half width


def P(base, a, b):
    """point = base + a*D + b*N"""
    return (base[0] + a * D[0] + b * N[0], base[1] + a * D[1] + b * N[1])


H = P(T, -16, HW)                # the sensing hole (outer wall, near the tip)
TUBE = [P(T, -16, HW - 6), P(T, -26, 10), P(B, 0, 10), (700, 600)]
AIR = [P(H, 0, 26), H] + TUBE[1:]
NECK_L, NECK_R, NECK_T = 250, 450, 870
TANK = (110, 1060, 860, 262)     # x, y, w, h
L0, LFULL, LNECK = 1255, 1066, 945
MAG = (300, 640, 160)            # magnifier cx, cy, r
MAGK = 3.4


def win(t, a0, a1, d=0.3):
    return ease(pr(t, a0 - 0.15, d)) * (1 - ease(pr(t, a1 - 0.15, d)))


def level(t):
    if t > E("vacuum"): return L0
    tank = ease(pr(t, 0.4, wt("cover", "rises") + 0.4 - 0.4))
    lv = lerp(L0, LFULL, tank * 0.25 + 0.75 * eio(tank))
    neck = eio(pr(t, wt("cover", "covers") - 0.15, 0.55))
    return lerp(lv, LNECK, neck)


def path_len(pts):
    return [math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)]


def at_dist(pts, d):
    ls = path_len(pts)
    for i, l in enumerate(ls):
        if d <= l: return lp(pts[i], pts[i + 1], d / l if l else 0)
        d -= l
    return pts[-1]


def dots_along(c, pts, t, a, col=CYAN, r=5, speed=180, gap=34):
    if a <= 0: return
    tot = sum(path_len(pts))
    off = (t * speed) % gap
    d = off
    while d < tot:
        x, y = at_dist(pts, d)
        c.arc(x, y, r, 0, 2 * math.pi); fill(c, col, a); c.fill()
        d += gap


def poly(c, pts):
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)


def chip_x(c, x, y, s, a):
    if a <= 0: return
    rr(c, x - 70 * s, y - 70 * s, 140 * s, 140 * s, 18 * s); fill(c, "#1E293B", a); c.fill()
    rr(c, x - 70 * s, y - 70 * s, 140 * s, 140 * s, 18 * s); c.set_line_width(7 * s); fill(c, MUTED, a); c.stroke()
    rr(c, x - 34 * s, y - 34 * s, 68 * s, 68 * s, 8 * s); fill(c, MUTED, 0.6 * a); c.fill()
    c.set_line_width(8 * s); fill(c, MUTED, a)
    for k in range(3):
        o = (k - 1) * 38 * s
        for sx, sy, ex, ey in ((x + o, y - 70 * s, x + o, y - 98 * s), (x + o, y + 70 * s, x + o, y + 98 * s),
                               (x - 70 * s, y + o, x - 98 * s, y + o), (x + 70 * s, y + o, x + 98 * s, y + o)):
            c.move_to(sx, sy); c.line_to(ex, ey); c.stroke()
    cross(c, x, y, 105 * s, RED, a=a, lw=16 * s)


# ---------- stage A pieces ----------
def tank(c, t, a, lv, flowing):
    x, y, w, h = TANK
    # fuel in tank (and neck when above tank top)
    wob = 4 * math.sin(t * 5)
    if lv < y + h:
        c.save()
        rr(c, x, y, w, h, 30); c.new_sub_path()
        c.rectangle(NECK_L, NECK_T, NECK_R - NECK_L, y - NECK_T + 20)
        c.clip()
        c.move_to(x - 10, lv + wob)
        for k in range(1, 21):
            xx = lerp(x - 10, x + w + 10, k / 20)
            c.line_to(xx, lv + wob * math.sin(k * 0.9 + t * 6) * 0.6)
        c.line_to(x + w + 10, y + h + 10); c.line_to(x - 10, y + h + 10); c.close_path()
        fill(c, FUEL, 0.85 * a); c.fill()
        c.rectangle(x, lv - 2, w, 6); fill(c, YEL, 0.35 * a); c.fill()
        c.restore()
    # outline: tank + neck
    c.set_line_width(8); c.set_line_join(1); fill(c, METAL_D, a)
    c.move_to(NECK_L, NECK_T); c.line_to(NECK_L, y)
    c.line_to(x + 30, y); c.curve_to(x, y, x, y, x, y + 30)
    c.line_to(x, y + h - 30); c.curve_to(x, y + h, x, y + h, x + 30, y + h)
    c.line_to(x + w - 30, y + h); c.curve_to(x + w, y + h, x + w, y + h, x + w, y + h - 30)
    c.line_to(x + w, y + 30); c.curve_to(x + w, y, x + w, y, x + w - 30, y)
    c.line_to(NECK_R, y); c.line_to(NECK_R, NECK_T); c.stroke(); c.set_line_join(0)
    rr(c, NECK_L - 26, NECK_T - 14, 52, 18, 6); fill(c, METAL, a); c.fill()
    rr(c, NECK_R - 26, NECK_T - 14, 52, 18, 6); fill(c, METAL, a); c.fill()
    text(c, "FUEL TANK", x + w - 40, y + 60, 30, MUTED, "xbold", align="right", a=0.8 * a)
    # stream from the tip
    if flowing > 0 and lv > T[1] + 10:
        c.set_line_width(14); c.set_line_cap(1); fill(c, FUEL, 0.9 * a * flowing)
        c.move_to(T[0] - 2, T[1] + 6); c.curve_to(T[0] - 10, T[1] + 40, T[0] - 12, T[1] + 60, T[0] - 12, lv)
        c.stroke(); c.set_line_cap(0)
        for k in range(4):
            ph = (t * 2.5 + k / 4) % 1
            yy = lerp(T[1] + 20, lv, ph)
            c.arc(T[0] - 12, yy, 4, 0, 2 * math.pi); fill(c, YEL, 0.7 * a * flowing); c.fill()
        # splash ring
        sp = (t * 3) % 1
        c.save(); c.translate(T[0] - 12, lv); safe_scale(c, 1, 0.3)
        c.arc(0, 0, 18 + 40 * sp, 0, 2 * math.pi); c.set_line_width(5); fill(c, YEL, 0.5 * (1 - sp) * a * flowing); c.stroke()
        c.restore()


def nozzle(c, t, a, flowing, tube_hi, hole_hi):
    # hose
    c.set_line_width(46); c.set_line_cap(1); fill(c, "#1E293B", a)
    c.move_to(990, 575); c.curve_to(1040, 570, 1060, 540, 1100, 470); c.stroke()
    c.set_line_width(46); fill(c, "#334155", a); c.move_to(990, 575); c.line_to(1000, 575); c.stroke()
    c.set_line_cap(0)
    # spout
    p1, p2, p3, p4 = P(B, 0, -HW), P(T, 0, -HW), P(T, 0, HW), P(B, 0, HW)
    poly(c, [p1, p2, p3, p4]); c.close_path(); fill(c, METAL, a); c.fill()
    poly(c, [P(B, 0, -HW + 3), P(T, -4, -HW + 3), P(T, -4, -HW + 9), P(B, 0, -HW + 9)]); c.close_path(); fill(c, WHITE, 0.35 * a); c.fill()
    # fuel moving down the spout
    if flowing > 0:
        for k in range(8):
            f = ((t * 1.6) + k / 8) % 1
            q = P(B, f * _len, -3)
            c.arc(q[0], q[1], 5, 0, 2 * math.pi); fill(c, FUEL, 0.8 * a * flowing); c.fill()
    # thin sensing tube
    c.set_line_width(4); fill(c, CYAN if tube_hi > 0 else METAL_D, a * (0.6 + 0.4 * tube_hi)); poly(c, TUBE); c.stroke()
    if tube_hi > 0:
        glow(c, (B[0] + T[0]) / 2 + 10, (B[1] + T[1]) / 2, 120, CYAN, 0.18 * tube_hi * a)
    # hole
    c.arc(H[0], H[1], 5, 0, 2 * math.pi); fill(c, DARK, a); c.fill()
    if hole_hi > 0:
        pu = 1 + 0.15 * math.sin(t * 9)
        c.arc(H[0], H[1], 22 * pu, 0, 2 * math.pi); c.set_line_width(5); fill(c, YEL, hole_hi * a); c.stroke()
    # handle body
    c.move_to(560, 560); c.line_to(960, 540); c.curve_to(1000, 540, 1005, 560, 1000, 590)
    c.line_to(990, 640); c.curve_to(985, 655, 970, 660, 950, 660)
    c.line_to(600, 660); c.curve_to(570, 660, 555, 640, 555, 610); c.close_path()
    fill(c, BODY, a); c.fill()
    rr(c, 600, 556, 360, 14, 7); fill(c, "#4ADE80", 0.5 * a); c.fill()
    # trigger guard + lever
    c.set_line_width(12); fill(c, BODY_D, a)
    c.move_to(620, 660); c.curve_to(620, 760, 700, 770, 940, 750); c.line_to(950, 660); c.stroke()
    rr(c, 650, 680, 270, 26, 12); fill(c, METAL_D, a); c.fill()


def magnifier(c, t, a, lv):
    if a <= 0: return
    mx, my, r = MAG
    # leader line
    c.set_line_width(4); fill(c, YEL, 0.6 * a)
    ang = math.atan2(H[1] - my, H[0] - mx)
    c.move_to(mx + r * math.cos(ang), my + r * math.sin(ang)); c.line_to(H[0] - 14, H[1] - 14); c.stroke()
    c.save()
    c.arc(mx, my, r, 0, 2 * math.pi); c.clip()
    c.arc(mx, my, r, 0, 2 * math.pi); fill(c, "#0B1222", 0.97 * a); c.fill()
    c.translate(mx, my); safe_scale(c, MAGK, MAGK); c.translate(-H[0], -H[1])
    # spout tip (world coords, magnified)
    poly(c, [P(T, -90, -HW), P(T, 0, -HW), P(T, 0, HW), P(T, -90, HW)]); c.close_path(); fill(c, METAL, a); c.fill()
    poly(c, [P(T, -90, -HW + 4), P(T, 0, -HW + 4), P(T, 0, HW - 9), P(T, -90, HW - 9)]); c.close_path(); fill(c, FUEL_D, a); c.fill()
    for k in range(5):
        f = ((t * 1.6) + k / 5) % 1
        q = P(T, -90 + f * 90, -3)
        c.arc(q[0], q[1], 2.2, 0, 2 * math.pi); fill(c, YEL, 0.8 * a); c.fill()
    # thin tube channel inside the wall
    poly(c, [P(T, -90, HW - 7.5), P(T, -16, HW - 7.5), P(T, -16, HW - 4.5), P(T, -90, HW - 4.5)]); c.close_path()
    fill(c, "#082F49", a); c.fill()
    # the hole
    poly(c, [P(T, -18.5, HW - 6), P(T, -13.5, HW - 6), P(T, -13.5, HW + 0.5), P(T, -18.5, HW + 0.5)]); c.close_path()
    fill(c, "#082F49", a); c.fill()
    hr = win(t, wt("hole", "tiny"), wt("cover", "covers") + 0.3)
    if hr > 0:
        c.arc(H[0], H[1], 7 + 0.8 * math.sin(t * 9), 0, 2 * math.pi); c.set_line_width(1.6); fill(c, YEL, a * hr); c.stroke()
    # air drawn in
    airon = win(t, wt("air", "sucks") - 0.3, wt("cover", "covers") + 0.35)
    if airon > 0:
        apath = [P(H, 0, 16), P(H, 0, 1), P(T, -16, HW - 6), P(T, -95, HW - 6)]
        dots_along(c, apath, t, a * airon, CYAN, r=1.6, speed=40, gap=7)
    c.restore()
    # fuel in the magnifier (horizontal surface)
    c.save(); c.arc(mx, my, r, 0, 2 * math.pi); c.clip()
    yy = my + MAGK * (lv - H[1])
    if yy < my + r:
        c.move_to(mx - r, yy)
        for k in range(1, 13):
            c.line_to(mx - r + 2 * r * k / 12, yy + 5 * math.sin(k * 1.3 + t * 7))
        c.line_to(mx + r, my + r); c.line_to(mx - r, my + r); c.close_path()
        fill(c, FUEL, 0.78 * a); c.fill()
    c.restore()
    c.arc(mx, my, r, 0, 2 * math.pi); c.set_line_width(7); fill(c, YEL, a); c.stroke()
    lab = win(t, wt("hole", "tiny"), wt("air", "sucks"))
    if lab > 0: text(c, "TINY HOLE", mx, my + r + 46, 30, YEL, "black", a=a * lab)
    lab2 = win(t, wt("air", "sucks"), wt("cover", "covers"))
    if lab2 > 0: text(c, "AIR IN", mx, my + r + 46, 30, CYAN, "black", a=a * lab2)
    cut = win(t, wt("cover", "cut"), S("vacuum") + 0.4)
    if cut > 0:
        cross(c, mx, my, 70, RED, a=a * cut, lw=14)
        text(c, "AIR BLOCKED", mx, my + r + 46, 30, RED, "black", a=a * cut)


# ---------- stage B: inside the handle ----------
PANEL = (60, 620, 960, 700)
CH_T, CH_B = 1110, 1190
THR = (420, 540)
VX = 800
CHAM = (360, 830, 200, 160)


def handle_inside(c, t, a):
    px, py, pw, ph = PANEL
    rr(c, px, py, pw, ph, 36); fill(c, "#0B1222", 0.97 * a); c.fill()
    rr(c, px, py, pw, ph, 36); c.set_line_width(5); fill(c, CYAN, 0.7 * a); c.stroke()
    text(c, "INSIDE THE HANDLE", px + pw - 40, py + 52, 26, CYAN, "xbold", align="right", a=0.8 * a)

    suck = ease(pr(t, wt("vacuum", "suction") - 0.1, 1.2))
    pull = 0.5 * eio(pr(t, wt("vacuum", "pulls") - 0.1, 0.6)) + 0.5 * eio(pr(t, wt("snap", "trips") - 0.05, 0.35))
    drop = eio(pr(t, wt("snap", "slams") - 0.08, 0.14))
    shut = drop
    flow = 1 - shut

    # main fuel channel with venturi throat
    top = [(px + pw, CH_T), (THR[1] + 40, CH_T), (THR[1], CH_T + 22), (THR[0], CH_T + 22), (THR[0] - 40, CH_T), (px, CH_T)]
    bot = [(px, CH_B), (THR[0] - 40, CH_B), (THR[0], CH_B - 22), (THR[1], CH_B - 22), (THR[1] + 40, CH_B), (px + pw, CH_B)]
    c.save(); rr(c, px, py, pw, ph, 36); c.clip()
    poly(c, top + bot); c.close_path(); fill(c, "#1E293B", a); c.fill()
    # fuel: right side stays, left side drains after shut
    c.save(); poly(c, top + bot); c.close_path(); c.clip()
    c.rectangle(VX, CH_T, px + pw - VX, CH_B - CH_T); fill(c, FUEL, 0.85 * a); c.fill()
    c.rectangle(px, CH_T, VX - px, CH_B - CH_T); fill(c, FUEL, 0.85 * a * (1 - 0.75 * shut)); c.fill()
    for k in range(16):
        f = (t * 0.35 * flow + k / 16) % 1 if flow > 0.02 else (k / 16 + 0.35 * wt("snap", "slams") * 0.0)
        xx = px + pw - f * pw
        sp = 1.0
        if THR[0] - 20 < xx < THR[1] + 20: sp = 1.6
        c.set_line_width(5); fill(c, YEL, 0.6 * a * (flow if xx < VX else 1) * (0.4 + 0.6 * flow))
        c.move_to(xx, (CH_T + CH_B) / 2); c.line_to(xx + 22 * sp, (CH_T + CH_B) / 2); c.stroke()
    c.restore()
    c.set_line_width(6); fill(c, METAL_D, a); poly(c, top); c.stroke(); poly(c, bot); c.stroke()
    c.restore()
    text(c, "FROM HOSE", px + pw - 40, CH_B + 50, 26, MUTED, "xbold", align="right", a=0.8 * a)
    text(c, "TO SPOUT", px + 40, CH_B + 50, 26, MUTED, "xbold", align="left", a=0.8 * a)
    vt = win(t, S("vacuum"), wt("vacuum", "handle") + 0.6)
    if vt > 0:
        pill(c, "NARROW = SUCTION", (THR[0] + THR[1]) / 2, CH_B + 60, 24, DARK, AMBER, a=a * vt, pad=16, outline=AMBER)

    # venturi port up to the chamber
    cx, cy, cw, chh = CHAM
    port_x = (THR[0] + THR[1]) / 2
    c.rectangle(port_x - 9, cy + chh, 18, CH_T + 22 - cy - chh); fill(c, "#1E293B", a); c.fill()
    c.set_line_width(4); fill(c, METAL_D, a)
    c.move_to(port_x - 11, cy + chh); c.line_to(port_x - 11, CH_T + 22); c.stroke()
    c.move_to(port_x + 11, cy + chh); c.line_to(port_x + 11, CH_T + 22); c.stroke()

    # sensing tube from the tip hole
    ty = cy + 80
    c.rectangle(px, ty - 8, cx - px, 16); fill(c, "#082F49", a); c.fill()
    c.set_line_width(4); fill(c, CYAN, 0.8 * a)
    c.move_to(px, ty - 10); c.line_to(cx, ty - 10); c.stroke(); c.move_to(px, ty + 10); c.line_to(cx, ty + 10); c.stroke()
    text(c, "FROM TIP HOLE", px + 40, ty - 30, 24, CYAN, "xbold", align="left", a=0.85 * a)
    bl = win(t, S("vacuum") - 0.2, wt("vacuum", "pulls"))
    if bl > 0:
        cross(c, px + 60, ty, 26, RED, a=a * bl, lw=8)

    # chamber (fills red as suction builds)
    rr(c, cx, cy, cw, chh, 14); fill(c, "#0F172A", a); c.fill()
    rr(c, cx, cy, cw, chh, 14); fill(c, RED, 0.28 * suck * a); c.fill()
    if suck > 0:
        glow(c, cx + cw / 2, cy + chh / 2, 150, RED, 0.25 * suck * a * (0.8 + 0.2 * math.sin(t * 8)))
    c.set_line_width(6); fill(c, METAL_D, a)
    c.move_to(cx + cw, cy); c.line_to(cx, cy); c.line_to(cx, cy + chh); c.line_to(cx + cw, cy + chh); c.stroke()
    # remaining air being pulled out, down the port
    out = win(t, wt("vacuum", "suction") - 0.2, wt("vacuum", "diaphragm") + 0.4) * (1 - shut)
    if out > 0:
        dots_along(c, [(cx + 50, cy + 40), (port_x, cy + chh - 10), (port_x, CH_T + 20)], t, a * out, CYAN, r=6, speed=160, gap=40)
        for k in range(4):
            ang = k * math.pi / 2 + 0.785
            f = (t * 1.5 + k * 0.25) % 1
            r0 = lerp(80, 30, f)
            ax, ay = cx + cw / 2 + math.cos(ang) * r0, cy + chh / 2 + math.sin(ang) * r0 * 0.7
            c.arc(ax, ay, 5, 0, 2 * math.pi); fill(c, RED, a * out * (1 - f)); c.fill()
    text(c, "SUCTION", cx + cw / 2 - 32, cy + chh / 2 + 10, 26, RED, "black", a=a * suck)

    # diaphragm (right wall), bows in when pulled
    dx = cx + cw
    bow = 55 * pull
    dhi = win(t, wt("vacuum", "rubber") - 0.1, S("snap") + 0.3)
    if dhi > 0: glow(c, dx - bow * 0.6, cy + chh / 2, 120, RUBBER, 0.4 * dhi * a)
    c.set_line_width(14); c.set_line_cap(1); fill(c, RUBBER, a)
    c.move_to(dx, cy); c.curve_to(dx - bow * 1.3, cy + chh * 0.3, dx - bow * 1.3, cy + chh * 0.7, dx, cy + chh); c.stroke()
    c.set_line_cap(0)
    dl = win(t, wt("vacuum", "rubber"), S("snap") + 0.2)
    if dl > 0: text(c, "DIAPHRAGM", dx + 10, cy - 22, 26, RUBBER, "black", a=a * dl)

    # latch bar attached to diaphragm centre
    lx0 = dx - bow
    LBW = 228
    collar_y = 860 + 95 * drop
    lhi = win(t, wt("snap", "trips") - 0.1, wt("snap", "spring"))
    rr(c, lx0, collar_y if False else 890, LBW, 18, 6); fill(c, AMBER if lhi > 0 else METAL, a); c.fill()
    rr(c, lx0 + LBW - 22, 878, 22, 30, 5); fill(c, AMBER if lhi > 0 else METAL, a); c.fill()
    if lhi > 0: glow(c, lx0 + LBW - 10, 890, 70, AMBER, 0.5 * lhi * a)
    ll = win(t, wt("snap", "trips"), wt("snap", "spring"))
    if ll > 0: text(c, "LATCH", lx0 + LBW / 2, 960, 28, AMBER, "black", a=a * ll)

    # valve: spring, collar, stem, disc
    sp_hi = win(t, wt("snap", "spring") - 0.1, wt("snap", "shut"))
    rr(c, VX - 70, 690, 140, 16, 6); fill(c, METAL_D, a); c.fill()
    n = 7
    c.set_line_width(7); c.set_line_join(1); fill(c, AMBER if sp_hi > 0 else "#E2E8F0", a)
    y1, y2 = 706, collar_y
    c.move_to(VX, y1)
    for i in range(1, n * 2):
        c.line_to(VX + (-34 if i % 2 else 34), lerp(y1, y2, i / (n * 2)))
    c.line_to(VX, y2); c.stroke(); c.set_line_join(0)
    if sp_hi > 0: glow(c, VX, (y1 + y2) / 2, 100, AMBER, 0.35 * sp_hi * a)
    disc_y = 1015 + 95 * drop
    rr(c, VX - 6, collar_y + 28, 12, disc_y - collar_y - 28, 4); fill(c, METAL, a); c.fill()
    rr(c, VX - 40, collar_y, 80, 30, 8); fill(c, METAL, a); c.fill()
    # valve bore in the channel wall
    c.rectangle(VX - 36, 1000, 72, CH_T - 1000 + 3); fill(c, "#1E293B", a); c.fill()
    c.set_line_width(5); fill(c, METAL_D, a)
    c.move_to(VX - 38, 990); c.line_to(VX - 38, CH_T); c.stroke(); c.move_to(VX + 38, 990); c.line_to(VX + 38, CH_T); c.stroke()
    rr(c, VX - 34, disc_y, 68, 80, 10); fill(c, RED if shut > 0.5 else "#94A3B8", a); c.fill()
    vl = 1 - ease(pr(t, wt("snap", "slams") - 0.2, 0.3))
    text(c, "VALVE", VX + 60, 1060, 26, MUTED, "xbold", align="left", a=0.85 * a * vl)

    # click flash
    ck = pr(t, wt("snap", "slams") + 0.06, 0.01) * (1 - ease(pr(t, wt("snap", "slams") + 0.3, 0.5)))
    if ck > 0:
        glow(c, VX, CH_T + 40, 140, WHITE, 0.5 * ck * a)
        for k in range(8):
            ang = k * math.pi / 4
            r0, r1 = 70, 110
            c.set_line_width(6); fill(c, YEL, ck * a)
            c.move_to(VX + math.cos(ang) * r0, CH_T + 40 + math.sin(ang) * r0)
            c.line_to(VX + math.cos(ang) * r1, CH_T + 40 + math.sin(ang) * r1); c.stroke()
    cl_ = pr(t, wt("snap", "click") - 0.1, 0.25)
    cla = back(cl_) * (1 - ease(pr(t, S("loop") - 0.2, 0.3)))
    if cla > 0:
        c.save(); c.translate(610, 760); safe_scale(c, max(0.01, cla), max(0.01, cla)); c.rotate(-0.12)
        text(c, "CLICK!", 0, 0, 64, YEL, "black", a=a)
        c.restore()


def draw(c, t):
    A = 1 - cta_amount(t)
    sb = ease(pr(t, S("vacuum") - 0.3, 0.4)) * (1 - ease(pr(t, S("loop") - 0.2, 0.4)))
    sa = 1 - sb

    hook_title(c, t, "NO ELECTRONICS.", "SO HOW DOES IT KNOW?", S("hole"))
    end = ease(pr(t, wt("loop", "that's") - 0.1, 0.4))
    if end > 0:
        text(c, "NO ELECTRONICS.", 540, 250, 74, WHITE, "black", a=A * end)
        text(c, "SO HOW DOES IT KNOW?", 540, 345, 66, YEL, "black", a=A * end)

    if sa > 0.001:
        a = A * sa
        lv = level(t)
        flowing = 1.0
        tank(c, t, a, lv, flowing)
        tube_hi = win(t, wt("air", "up") - 0.2, S("vacuum") + 0.2)
        hole_hi = win(t, wt("hole", "hole"), wt("air", "sucks"))
        nozzle(c, t, a, flowing, tube_hi, hole_hi)
        # air dots (world scale) up the thin tube
        airon = win(t, wt("air", "sucks") - 0.2, wt("cover", "covers") + 0.3)
        if airon > 0:
            dots_along(c, AIR, t, a * airon, CYAN, r=5, speed=150, gap=30)
        # chip crossed out (hook + end)
        chip = max(1 - ease(pr(t, S("hole") - 0.25, 0.3)), ease(pr(t, wt("loop", "that's") - 0.15, 0.4)))
        if chip > 0:
            sc = 1.0 + 0.03 * math.sin(t * 4)
            chip_x(c, MAG[0], MAG[1], 1.05 * sc, a * chip)
        # "?" on the tank in the hook / at the end
        q = max(win(t, wt("hook", "tank"), S("hole") + 0.1), ease(pr(t, wt("loop", "electronics") - 0.2, 0.3)))
        if q > 0: text(c, "?", 760, 1240, 130, YEL, "black", a=a * q * (0.85 + 0.15 * math.sin(t * 6)))
        # full tick on cover
        fl = win(t, wt("cover", "covers"), S("vacuum") + 0.3)
        if fl > 0:
            pill(c, "FUEL REACHES THE HOLE", 700, 950, 26, DARK, FUEL, a=a * fl, pad=18, outline=FUEL)
        mg = ease(pr(t, wt("hole", "see") - 0.1, 0.35)) * (1 - ease(pr(t, S("vacuum") - 0.3, 0.3)))
        magnifier(c, t, a * mg, lv)

    if sb > 0.001:
        handle_inside(c, t, A * sb)

    # ---- pills ----
    def PL(lab, lid, w, until, col, bg=DARK, size=32, nth=0):
        p = pr(t, wt(lid, w, nth) - 0.2, 0.4)
        a_ = A * ease(p) * (1 - ease(pr(t, until - 0.3, 0.3)))
        pill(c, lab, 540, 470, size, bg, col, a=a_, sc=back(p), pad=22, outline=col)

    PL("SENSING HOLE", "hole", "hole", S("air") + 0.2, YEL)
    PL("FLOWING FUEL SUCKS AIR IN", "air", "sucks", wt("air", "up"), CYAN, size=28)
    PL("UP A THIN TUBE", "air", "up", S("cover") + 0.2, CYAN)
    PL("HOLE COVERED", "cover", "covers", wt("cover", "air"), FUEL)
    PL("NO MORE AIR", "cover", "air", S("vacuum") + 0.2, RED)
    PL("SUCTION BUILDS", "vacuum", "suction", wt("vacuum", "pulls"), RED)
    PL("PULLS THE DIAPHRAGM", "vacuum", "pulls", S("snap") + 0.2, RUBBER)
    PL("LATCH TRIPS", "snap", "trips", wt("snap", "spring"), AMBER)
    PL("SPRING SLAMS IT SHUT", "snap", "spring", S("loop") + 0.2, GREEN, "#052E2B", 30)

    for lid, lab, col in (("hole", "THE TIP", YEL), ("air", "AIR IN", CYAN), ("cover", "TANK FULL", FUEL),
                          ("vacuum", "THE SUCTION", RED), ("snap", "THE SHUT-OFF", GREEN)):
        scene_label(c, t, lid, lab, col)
    a_ = ease(pr(t, S("loop"), 0.35)) * (1 - ease(pr(t, wt("loop", "that's") - 0.3, 0.3)))
    if a_ > 0:
        pill(c, "NO CHIPS. JUST AIR.", 540, 220, 40, DARK, GREEN, a=A * a_, sc=0.9 + 0.1 * back(pr(t, S("loop"), 0.35)), pad=30, outline=GREEN)


def SFX():
    return [(wt("hook", "electronics") - 0.1, "warn"), (wt("hook", "full") - 0.1, "blip"),
            (wt("hole", "hole") - 0.1, "ping"),
            (wt("air", "sucks") - 0.1, "rise"), (wt("air", "tube") - 0.1, "blip"),
            (wt("cover", "covers") - 0.1, "pop"), (wt("cover", "cut") - 0.05, "warn"),
            (wt("vacuum", "suction") - 0.1, "low"), (wt("vacuum", "pulls") - 0.1, "rumble"),
            (wt("snap", "trips") - 0.05, "tick"), (wt("snap", "slams") + 0.04, "tick"),
            (wt("snap", "click") - 0.05, "success"),
            (wt("loop", "air") - 0.1, "ping"), (wt("loop", "electronics") - 0.1, "resolve")]
