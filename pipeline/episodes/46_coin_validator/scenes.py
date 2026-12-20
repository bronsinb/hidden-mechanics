"""Episode 46: A vending machine can't see your coin. So how does it spot a fake? (Electronic coin acceptors roll the
coin past a coil; the coil's alternating magnetic field induces eddy currents in the metal, which push back on the
coil. How much depends on the alloy and how the coin is built: its electromagnetic signature. A coin that doesn't
match is diverted to the return. The US golden (Sacagawea) dollar's manganese-brass cladding was chosen so coin
acceptors read it like the cupronickel Susan B. Anthony dollar.)"""
from hm.core import *
from hm.props import *
import hm.core as core

DARK = "#0F172A"
SILVER = "#CBD5E1"
SILVER_D = "#94A3B8"
GOLD = "#FBBF24"
GOLD_D = "#B45309"
COPPER = "#F59E0B"
SLUG = "#6B7280"
SLUG_D = "#374151"
BODY = "#1E3A8A"
BODY_D = "#172554"

# machine (scene A)
MX, MY, MW, MH = 170, 470, 560, 830
SLOT = (655, 640)
# rail (scene B)
P0, P1 = (130, 560), (790, 800)
COIL = (440, 590)
CR = 58
CUP = (800, 1210)
BOX = (965, 900)
PANEL = (80, 1020, 560, 290)   # x, y, w, h of the signature graph


def win(t, a0, a1, d=0.3):
    return ease(pr(t, a0 - 0.15, d)) * (1 - ease(pr(t, a1 - 0.15, d)))


def sc_in(t, t0):
    return back(pr(t, t0 - 0.15, 0.35))


# ---------------- props ----------------
def coin(c, x, y, r, a, kind="quarter", label=None, spin=0.0):
    """flat coin. kind: quarter (silver), gold, slug (washer with a hole)"""
    if a <= 0: return
    face, rim = {"quarter": (SILVER, SILVER_D), "gold": (GOLD, GOLD_D), "slug": (SLUG, SLUG_D),
                 "copper": ("#FB923C", "#9A3412"), "steel": ("#94A3B8", "#475569")}[kind]
    glow(c, x, y, r * 1.8, face, 0.18 * a)
    c.arc(x, y, r, 0, 2 * math.pi); fill(c, rim, a); c.fill()
    c.arc(x, y, r * 0.86, 0, 2 * math.pi); fill(c, face, a); c.fill()
    if kind == "slug":
        c.arc(x, y, r * 0.3, 0, 2 * math.pi); fill(c, DARK, a); c.fill()
        return
    # reeded rim ticks, rotating as it rolls
    c.set_line_width(max(2, r * 0.05)); fill(c, rim, a * 0.8)
    for k in range(16):
        an = spin + k * 2 * math.pi / 16
        c.move_to(x + math.cos(an) * r * 0.86, y + math.sin(an) * r * 0.86)
        c.line_to(x + math.cos(an) * r * 0.74, y + math.sin(an) * r * 0.74); c.stroke()
    if label:
        text(c, label, x, y + r * 0.2, r * 0.55, rim, "black", a=a)


def machine(c, a, t):
    if a <= 0: return
    x, y, w, h = MX, MY, MW, MH
    glow(c, x + w / 2, y + h / 2, 600, "#3B82F6", 0.08 * a)
    rr(c, x, y, w, h, 34); fill(c, BODY, a); c.fill_preserve()
    c.set_line_width(6); fill(c, "#3B82F6", a); c.stroke()
    # glass with snack rows
    gx, gy, gw, gh = x + 30, y + 40, 370, h - 230
    rr(c, gx, gy, gw, gh, 18); fill(c, "#0B1426", a); c.fill()
    cols = ["#EF4444", "#22C55E", "#F59E0B", "#A855F7", "#06B6D4", "#F97316"]
    for row in range(4):
        ry = gy + 30 + row * 135
        for k in range(3):
            bob = 3 * math.sin(t * 2 + row + k)
            rr(c, gx + 28 + k * 113, ry + bob, 88, 82, 12); fill(c, cols[(row * 3 + k) % 6], a * 0.9); c.fill()
        c.set_line_width(5); fill(c, "#64748B", a)
        c.move_to(gx + 14, ry + 98); c.line_to(gx + gw - 14, ry + 98); c.stroke()
    c.set_line_width(3); fill(c, "#FFFFFF", 0.12 * a)
    c.move_to(gx + 40, gy + 20); c.line_to(gx + 150, gy + gh - 20); c.stroke()
    # side panel: coin slot, keypad
    px = x + 420
    rr(c, px, y + 120, 110, 54, 12); fill(c, BODY_D, a); c.fill()
    rr(c, SLOT[0] - 8, SLOT[1] - 30, 16, 60, 6); fill(c, "#020617", a); c.fill()
    for r_ in range(3):
        for k in range(2):
            rr(c, px + 12 + k * 50, y + 290 + r_ * 56, 38, 40, 8); fill(c, "#334155", a); c.fill()
    # pickup bin + return cup
    rr(c, gx, y + h - 160, gw, 110, 16); fill(c, "#020617", a); c.fill()
    rr(c, px + 10, y + h - 230, 90, 70, 14); fill(c, "#020617", a); c.fill()
    text(c, "RETURN", px + 55, y + h - 135, 20, MUTED, "xbold", a=a)


def eye(c, x, y, s, a, slash):
    if a <= 0: return
    c.save(); c.translate(x, y); safe_scale(c, s, s)
    c.move_to(-90, 0); c.curve_to(-40, -60, 40, -60, 90, 0); c.curve_to(40, 60, -40, 60, -90, 0); c.close_path()
    fill(c, DARK, a); c.fill_preserve(); c.set_line_width(7); fill(c, YEL, a); c.stroke()
    c.arc(0, 0, 24, 0, 2 * math.pi); fill(c, YEL, a); c.fill()
    if slash > 0:
        c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND); fill(c, RED, a)
        c.move_to(-80, -70); c.line_to(-80 + 160 * slash, -70 + 140 * slash); c.stroke()
    c.restore()


def rail_pt(f):
    """coin centre for fraction f along the rail (sitting on top of it)"""
    x, y = lp(P0, P1, f)
    dx, dy = P1[0] - P0[0], P1[1] - P0[1]
    L_ = math.hypot(dx, dy)
    nx, ny = dy / L_, -dx / L_
    return x + nx * (CR + 8), y + ny * (CR + 8)


def rail(c, a):
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_width(18); fill(c, "#475569", a); c.move_to(*P0); c.line_to(*P1); c.stroke()


def coil(c, a, on, t):
    if a <= 0: return
    x, y = COIL
    if on > 0: glow(c, x, y, 190, COPPER, 0.35 * on * a)
    rr(c, x - 36, y - 120, 72, 240, 14); fill(c, "#334155", a); c.fill()
    c.set_line_width(9); fill(c, lerp_col("#B45309", COPPER, on), a)
    for k in range(9):
        yy = y - 100 + k * 25
        c.move_to(x - 48, yy); c.line_to(x + 48, yy + 8); c.stroke()


def field_lines(c, a, t):
    if a <= 0: return
    x, y = COIL
    c.set_line_width(5)
    for k, (rx, ry) in enumerate(((150, 190), (230, 260), (310, 320))):
        fill(c, CYAN, a * (0.8 - 0.2 * k))
        c.set_dash([22, 16], -t * 60)
        c.save(); c.translate(x, y); safe_scale(c, rx / 100, ry / 100)
        c.arc(0, 0, 100, 0, 2 * math.pi); c.restore(); c.stroke()
    c.set_dash([])


def swirl(c, x, y, r, col, a, t, direction=1):
    """eddy-current loops: dashed circle with rotating arrowheads"""
    if a <= 0: return
    c.set_line_width(6); fill(c, col, a)
    c.set_dash([20, 12], -direction * t * 90); c.arc(x, y, r, 0, 2 * math.pi); c.stroke(); c.set_dash([])
    for k in range(3):
        an = direction * t * 3 + k * 2 * math.pi / 3
        px, py = x + math.cos(an) * r, y + math.sin(an) * r
        tx, ty = -math.sin(an) * direction, math.cos(an) * direction
        nx, ny = math.cos(an), math.sin(an)
        c.move_to(px + tx * 16, py + ty * 16)
        c.line_to(px - tx * 7 + nx * 11, py - ty * 7 + ny * 11)
        c.line_to(px - tx * 7 - nx * 11, py - ty * 7 - ny * 11); c.close_path(); fill(c, col, a); c.fill()


def curve_pts(shape, x0, y0, w, h, n=60):
    """signature curve: a dip whose depth/width/position depend on the metal"""
    depth, width, pos = shape
    pts = []
    for i in range(n + 1):
        u = i / n
        v = depth * math.exp(-((u - pos) / width) ** 2)
        pts.append((x0 + u * w, y0 + h * 0.2 + v * h * 0.65))
    return pts


def poly(c, pts):
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)


SHAPES = {"quarter": (0.9, 0.16, 0.5), "copper": (0.45, 0.25, 0.45), "steel": (0.7, 0.08, 0.6),
          "slug": (0.35, 0.3, 0.55), "gold": (0.9, 0.16, 0.5)}


def mix_shape(s1, s2, f):
    return tuple(lerp(p, q, f) for p, q in zip(s1, s2))


def panel(c, a, shape, col, template=0.0, title="SIGNATURE"):
    if a <= 0: return
    x, y, w, h = PANEL
    rr(c, x, y, w, h, 24); fill(c, DARK, 0.95 * a); c.fill_preserve()
    c.set_line_width(4); fill(c, "#334155", a); c.stroke()
    text(c, title, x + 30, y + 46, 28, MUTED, "xbold", align="left", a=a)
    gx, gy, gw, gh = x + 30, y + 60, w - 60, h - 80
    if template > 0:
        c.set_line_width(6); fill(c, WHITE, a * template * 0.6); c.set_dash([14, 12])
        poly(c, curve_pts(SHAPES["quarter"], gx, gy, gw, gh)); c.stroke(); c.set_dash([])
    c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    fill(c, col, a); poly(c, curve_pts(shape, gx, gy, gw, gh)); c.stroke()


# ---------------- frame ----------------
def draw(c, t):
    A = 1 - cta_amount(t)
    T = core.TOTAL
    t_loop = S("loop")

    # ===== scene A: the machine (hook + loop) =====
    aA = max(1 - ease(pr(t, S("coil") - 0.15, 0.35)), ease(pr(t, t_loop - 0.1, 0.4)))
    if aA > 0:
        a = A * aA
        machine(c, a, t)
        # your coin, hovering by the slot (gently bobbing so frame 0 and the last frame match)
        bob = 10 * math.sin(t * 2.4)
        coin(c, 895, 600 + bob, 92, a, "quarter", "25¢", spin=0.0)
        # "can't see": eye with a slash
        es = win(t, wt("hook", "see") - 0.1, wt("hook", "so") + 0.1)
        if es > 0 and t < S("coil"):
            eye(c, 895, 800, sc_in(t, wt("hook", "see")), a * es, ease(pr(t, wt("hook", "see"), 0.25)))
        # "a fake": a washer slug appears
        fk = win(t, wt("hook", "fake") - 0.1, S("coil") + 0.2)
        if fk > 0 and t < S("coil") + 0.3:
            s_ = sc_in(t, wt("hook", "fake"))
            c.save(); c.translate(895, 860); safe_scale(c, s_, s_)
            coin(c, 0, 0, 80, a * fk, "slug")
            c.restore()
            pill(c, "FAKE?", 895, 990, 34, DARK, RED, a=a * fk, outline=RED, pad=20, sc=s_)
        # loop: doesn't see -> feels
        ds = win(t, wt("loop", "see") - 0.1, wt("loop", "feels") - 0.05)
        if ds > 0:
            eye(c, 895, 830, sc_in(t, wt("loop", "see")), a * ds, ease(pr(t, wt("loop", "see"), 0.25)))
        fl = win(t, wt("loop", "feels") - 0.1, T - 0.8, 0.3)
        if fl > 0:
            for k in range(3):
                f = (t * 0.9 + k / 3) % 1
                c.arc(SLOT[0], SLOT[1], 40 + 150 * f, 0, 2 * math.pi)
                c.set_line_width(6); fill(c, CYAN, a * fl * (1 - f)); c.stroke()
            pill(c, "FEELS IT", 895, 830, 36, DARK, CYAN, a=a * win(t, wt("loop", "feels") - 0.1, wt("loop", "how") + 0.1),
                 outline=CYAN, pad=22, sc=sc_in(t, wt("loop", "feels")))
            sp = win(t, wt("loop", "spots") - 0.1, T - 0.8)
            if sp > 0:
                coin(c, 895, 860, 70, a * sp, "slug")
                cross(c, 895, 860, 110, RED, a=a * sp * ease(pr(t, wt("loop", "fake"), 0.2)), lw=14)

    # ===== scene B: the coin path =====
    aB = win(t, S("coil"), S("dollar"))
    if aB > 0:
        a = A * aB
        coil_on = ease(pr(t, wt("coil", "magnetic") - 0.1, 0.3))
        is_fake = t >= S("reject") - 0.1
        # coin position along the rail
        f_coil = 0.47
        if not is_fake:
            f = lerp(0.0, f_coil, eout(pr(t, S("coil") + 0.1, wt("coil", "passes") - S("coil"))))
        else:
            f = f_coil + (1 - f_coil) * eio(pr(t, wt("reject", "flips"), 0.35))
        cx_, cy_ = rail_pt(f)
        drop = eio(pr(t, wt("reject", "coin") - 0.05, 0.45)) if is_fake else 0
        if drop > 0:
            cx_, cy_ = lerp(cx_, CUP[0], drop), lerp(cy_, CUP[1] - 40, drop)
        # cash box + return cup
        text(c, "CASH BOX", BOX[0], BOX[1] - 70, 26, MUTED, "xbold", a=a)
        rr(c, BOX[0] - 80, BOX[1] - 50, 160, 110, 16); fill(c, "#1E293B", a); c.fill()
        c.set_line_width(5); fill(c, "#475569", a)
        c.move_to(P1[0] + 10, P1[1] + 10); c.line_to(BOX[0] - 70, BOX[1] - 50); c.stroke()
        cup_hi = win(t, wt("reject", "return") - 0.1, S("dollar"))
        rr(c, CUP[0] - 90, CUP[1] - 30, 180, 90, 18); fill(c, "#1E293B", a); c.fill_preserve()
        c.set_line_width(5); fill(c, lerp_col("#475569", RED, cup_hi), a); c.stroke()
        text(c, "RETURN", CUP[0], CUP[1] + 100, 26, lerp_col(MUTED, RED, cup_hi), "xbold", a=a)
        field_lines(c, a * coil_on, t)
        coil(c, a * sc_in(t, wt("coil", "coil")) if t < wt("coil", "coil") + 0.5 else a, coil_on, t)
        rail(c, a)
        # gate at the rail end
        g = ease(pr(t, wt("reject", "gate") - 0.05, 0.25)) if is_fake else 0
        gh = win(t, wt("reject", "gate") - 0.1, wt("reject", "return"))
        if gh > 0: glow(c, P1[0], P1[1], 90, YEL, 0.6 * a * gh)
        an = math.radians(lerp(-20, 70, g))
        c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND); fill(c, YEL if gh > 0.3 else "#94A3B8", a)
        c.move_to(P1[0], P1[1]); c.line_to(P1[0] + 110 * math.cos(an), P1[1] + 110 * math.sin(an)); c.stroke()
        c.arc(P1[0], P1[1], 12, 0, 2 * math.pi); fill(c, WHITE, a); c.fill()
        if gh > 0:
            pill(c, "GATE", P1[0] - 60, P1[1] + 130, 30, DARK, YEL, a=a * gh, outline=YEL, pad=18, sc=sc_in(t, wt("reject", "gate")))

        # metal cycling during "every metal pushes back differently"
        kinds = ["copper", "steel", "gold"]
        kind = "quarter"
        if is_fake:
            kind = "slug"
        else:
            m0, m1 = wt("sig", "every") - 0.1, wt("sig", "that's")
            if m0 <= t < m1:
                kind = kinds[min(2, int((t - m0) / ((m1 - m0) / 3)))]
        spin = (f * 9) if not is_fake else f * 9
        coin(c, cx_, cy_, CR, a, kind, "25¢" if kind == "quarter" else None, spin=spin)
        # eddy currents inside the coin
        sw = win(t, wt("coil", "currents") - 0.15, wt("reject", "flips"))
        if sw > 0:
            swirl(c, cx_, cy_, CR * 0.55, RED if is_fake else AMBER, a * sw, t)
        # push-back arrows: coin -> coil
        pb = win(t, wt("sig", "pushes") - 0.1, wt("reject", "flips"))
        if pb > 0:
            for k in range(3):
                ph = (t * 1.6 + k / 3) % 1
                x = lerp(cx_ - CR - 10, COIL[0] + 50, ph)
                y = lerp(cy_ - 30 + k * 30, COIL[1] - 20 + k * 30, ph)
                c.move_to(x - 16, y); c.line_to(x + 4, y - 12); c.line_to(x + 4, y + 12); c.close_path()
                fill(c, AMBER, a * pb * (1 - ph)); c.fill()
        # labels
        cl_ = win(t, wt("coil", "coil") - 0.1, wt("coil", "currents"))
        if cl_ > 0: pill(c, "COIL", COIL[0], COIL[1] - 180, 30, DARK, COPPER, a=a * cl_, outline=COPPER, pad=18, sc=sc_in(t, wt("coil", "coil")))
        mf = win(t, wt("coil", "magnetic") - 0.1, wt("coil", "currents"))
        if mf > 0: pill(c, "MAGNETIC FIELD", 800, 470, 30, DARK, CYAN, a=a * mf, outline=CYAN, pad=18, sc=sc_in(t, wt("coil", "magnetic")))
        ec = win(t, wt("coil", "currents") - 0.1, S("sig") + 0.2)
        if ec > 0: pill(c, "CURRENTS SWIRL", 760, 470, 30, DARK, AMBER, a=a * ec, outline=AMBER, pad=18, sc=sc_in(t, wt("coil", "currents")))
        if not is_fake and kind != "quarter":
            names = {"copper": "COPPER", "steel": "STEEL", "gold": "BRASS"}
            pill(c, names[kind], 760, 470, 30, DARK, WHITE, a=a, outline=WHITE, pad=18)
        # rolling-in arrow hint at the start of the line
        ri = win(t, wt("coil", "rolls") - 0.1, wt("coil", "coil"))
        if ri > 0: pill(c, "ROLLS IN", 260, 440, 30, DARK, WHITE, a=a * ri, outline=WHITE, pad=18, sc=sc_in(t, wt("coil", "rolls")))

        # signature panel
        pa = win(t, wt("sig", "differently") - 0.6, wt("reject", "return"))
        if pa > 0:
            if is_fake:
                shape = mix_shape(SHAPES["quarter"], SHAPES["slug"], ease(pr(t, S("reject") - 0.1, 0.4)))
                col = RED
            else:
                shape = SHAPES.get(kind if kind in SHAPES else "quarter")
                col = {"copper": "#FB923C", "steel": SILVER_D, "gold": GOLD}.get(kind, GREEN)
            tmpl = ease(pr(t, wt("sig", "signature") - 0.1, 0.3))
            panel(c, a * pa, shape, col, template=tmpl)
            if is_fake:
                cross(c, PANEL[0] + PANEL[2] - 60, PANEL[1] + 40, 44, RED, a=a * pa * ease(pr(t, wt("reject", "wrong"), 0.2)), lw=9)
            elif tmpl > 0.5:
                check(c, PANEL[0] + PANEL[2] - 60, PANEL[1] + 40, 1, GREEN, a=a * pa, lw=9)
        es_ = win(t, wt("sig", "electromagnetic") - 0.1, S("reject"))
        if es_ > 0:
            pill(c, "ELECTROMAGNETIC SIGNATURE", 540, 1360, 32, DARK, GREEN, a=a * es_, outline=GREEN, pad=22, sc=sc_in(t, wt("sig", "electromagnetic")))
        wr = win(t, wt("reject", "wrong") - 0.1, wt("reject", "gate"))
        if wr > 0:
            pill(c, "NO MATCH", 760, 470, 32, DARK, RED, a=a * wr, outline=RED, pad=20, sc=sc_in(t, wt("reject", "wrong")))

    # ===== scene C: the golden dollar =====
    aC = win(t, S("dollar"), t_loop + 0.05)
    if aC > 0:
        a = A * aC
        conv = ease(pr(t, wt("dollar", "read") - 0.1, 0.6))
        gx, sx = 300, 780
        cy = 720
        sg = sc_in(t, wt("dollar", "golden"))
        c.save(); c.translate(gx, cy); safe_scale(c, sg, sg)
        coin(c, 0, 0, 165, a, "gold", "$1", spin=t * 0.4)
        c.restore()
        text(c, "GOLDEN DOLLAR", gx, cy + 225, 32, GOLD, "black", a=a * sg if sg > 0 else 0)
        ss = sc_in(t, wt("dollar", "like"))
        if t > wt("dollar", "like") - 0.2:
            c.save(); c.translate(sx, cy); safe_scale(c, ss, ss)
            coin(c, 0, 0, 165, a, "quarter", "$1", spin=-t * 0.4)
            c.restore()
            text(c, "OLD SILVER DOLLAR", sx, cy + 225, 32, SILVER, "black", a=a * ss)
        # "tuned": a dial over the gold coin
        tu = win(t, wt("dollar", "tuned") - 0.1, wt("dollar", "read"))
        if tu > 0:
            pill(c, "TUNED BRASS", gx, cy - 225, 30, DARK, GOLD, a=a * tu, outline=GOLD, pad=18, sc=sc_in(t, wt("dollar", "tuned")))
            an = math.sin(t * 7) * 0.9
            c.set_line_width(8); fill(c, GOLD, a * tu)
            c.arc(gx + 200, cy - 150, 44, 0, 2 * math.pi); c.stroke()
            c.move_to(gx + 200, cy - 150); c.line_to(gx + 200 + 34 * math.sin(an), cy - 150 - 34 * math.cos(an)); c.stroke()
        # machine reads both: curves converge
        pm = win(t, wt("dollar", "machines") - 0.2, t_loop + 0.05)
        if pm > 0:
            x, y, w, h = 160, 1030, 760, 270
            rr(c, x, y, w, h, 24); fill(c, DARK, 0.95 * a * pm); c.fill_preserve()
            c.set_line_width(4); fill(c, "#334155", a * pm); c.stroke()
            text(c, "WHAT THE MACHINE READS", x + 30, y + 46, 28, MUTED, "xbold", align="left", a=a * pm)
            gx2, gy2, gw2, gh2 = x + 30, y + 60, w - 60, h - 80
            gs = mix_shape((0.5, 0.28, 0.4), SHAPES["quarter"], conv)
            c.set_line_width(7); fill(c, WHITE, a * pm * 0.7); c.set_dash([14, 12])
            poly(c, curve_pts(SHAPES["quarter"], gx2, gy2, gw2, gh2)); c.stroke(); c.set_dash([])
            c.set_line_width(9); fill(c, GOLD, a * pm); poly(c, curve_pts(gs, gx2, gy2, gw2, gh2)); c.stroke()
            if conv > 0.9:
                check(c, x + w - 60, y + 40, 1, GREEN, a=a * pm, lw=9)
        eqa = win(t, wt("dollar", "like") - 0.1, t_loop + 0.05)
        if eqa > 0:
            text(c, "=", 540, cy + 30, 120, GREEN, "black", a=a * eqa)
            pill(c, "SAME SIGNATURE", 540, 1360, 34, DARK, GREEN, a=a * eqa, outline=GREEN, pad=22, sc=sc_in(t, wt("dollar", "like")))

    # ===== titles and beat labels =====
    hook_title(c, t, "IT CAN'T SEE YOUR COIN", "HOW DOES IT SPOT A FAKE?", S("coil"))
    back_ = ease(pr(t, T - 0.75, 0.4))
    if back_ > 0:
        text(c, "IT CAN'T SEE YOUR COIN", 540, 250, 74, WHITE, "black", a=A * back_)
        text(c, "HOW DOES IT SPOT A FAKE?", 540, 345, 66, YEL, "black", a=A * back_)

    for lid, lab, col in (("coil", "THE HIDDEN COIL", COPPER), ("sig", "EVERY METAL IS DIFFERENT", AMBER),
                          ("reject", "REJECTED", RED), ("dollar", "THE GOLDEN DOLLAR TRICK", GOLD)):
        scene_label(c, t, lid, lab, col)


def SFX():
    return [(wt("hook", "see") - 0.05, "blip"), (wt("hook", "fake") - 0.1, "warn"),
            (wt("coil", "rolls") - 0.1, "rise"), (wt("coil", "coil") - 0.1, "pop"), (wt("coil", "magnetic") - 0.1, "wake"),
            (wt("coil", "currents") - 0.1, "ping"),
            (wt("sig", "every") - 0.05, "tick"), (wt("sig", "pushes") - 0.05, "tick"), (wt("sig", "differently") - 0.05, "tick"),
            (wt("sig", "electromagnetic") - 0.1, "ok"),
            (wt("reject", "wrong") - 0.1, "warn"), (wt("reject", "gate") - 0.05, "blip"), (wt("reject", "return") - 0.1, "low"),
            (wt("dollar", "golden") - 0.1, "pop"), (wt("dollar", "tuned") - 0.1, "rise"), (wt("dollar", "like") - 0.1, "pop"),
            (wt("dollar", "silver") - 0.1, "success"),
            (wt("loop", "see") - 0.05, "blip"), (wt("loop", "feels") - 0.1, "resolve"), (wt("loop", "fake") - 0.1, "low")]
