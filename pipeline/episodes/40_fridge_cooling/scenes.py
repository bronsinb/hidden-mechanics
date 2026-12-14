"""Episode 40: Your fridge doesn't make cold, it moves heat. (Vapor-compression cycle: refrigerant at low pressure
boils in the evaporator inside and soaks up heat from the food; the compressor squeezes the vapor so it gets hotter
than the kitchen; the condenser coils outside dump that heat into the room; a thin capillary tube drops the pressure
again. So an open fridge door warms the kitchen instead of cooling it.)"""
from hm.core import *
from hm.props import *

DARK = "#0F172A"
BODY = "#E2E8F0"
BODY_D = "#94A3B8"
INNER = "#0B1730"
PIPE = "#475569"
HOT = "#F97316"
ICE = "#7DD3FC"

# ---- geometry ----
FX0, FY0, FX1, FY1 = 120, 560, 600, 1300      # fridge body
WALL = 36
IX0, IY0, IX1, IY1 = FX0 + WALL, FY0 + WALL, FX1 - WALL, FY1 - WALL
COMP = (725, 1225)                              # compressor centre
THERMO = (975, 640, 1120)                       # x, top y, bottom y


def serp(x0, x1, ys):
    pts = []
    for i, y in enumerate(ys):
        a, b = (x0, x1) if i % 2 == 0 else (x1, x0)
        pts += [(a, y), (b, y)]
    return pts


EVAP_YS = [650 + i * 38 for i in range(8)]            # 650..916
COND_YS = [1110 - i * 46 for i in range(11)]          # 1110..650
EVAP = serp(IX1 - 10, IX1 - 110, EVAP_YS)              # starts right, ends left/right alternating
COND = serp(850, 672, COND_YS)                         # starts right (bottom), ends left (top)

CAP = [(COND[-1][0], 620), (IX1 - 10, 620), EVAP[0]]
SUCT = [EVAP[-1], (IX1 + 18, EVAP[-1][1] + 22), (632, EVAP[-1][1] + 22), (632, COMP[1] - 10), (COMP[0] - 40, COMP[1] - 10)]
DISCH = [(COMP[0] + 40, COMP[1] - 20), (850, COMP[1] - 20), COND[0]]

# whole loop in order, with a "zone" tag for each segment start
LOOP = []
ZONE = []
for pts, z in ((CAP, "cap"), (EVAP, "evap"), (SUCT, "suct"), ([(COMP[0] - 40, COMP[1] - 10), (COMP[0] + 40, COMP[1] - 20)], "comp"),
               (DISCH, "disch"), (COND, "cond")):
    for p in pts:
        if LOOP and math.hypot(p[0] - LOOP[-1][0], p[1] - LOOP[-1][1]) < 0.5: continue
        LOOP.append(p); ZONE.append(z)
LOOP.append(LOOP[0]); ZONE.append("cap")


def seglens(pts):
    return [math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)]


LL = seglens(LOOP)
TOT = sum(LL)
CUM = [0]
for l in LL: CUM.append(CUM[-1] + l)


def zone_span(z):
    idx = [i for i in range(len(LOOP) - 1) if ZONE[i] == z]
    return CUM[idx[0]], CUM[idx[-1] + 1]


SPANS = {z: zone_span(z) for z in ("cap", "evap", "suct", "comp", "disch", "cond")}


def at(d):
    d %= TOT
    for i, l in enumerate(LL):
        if d <= l: return lp(LOOP[i], LOOP[i + 1], d / l if l else 0)
        d -= l
    return LOOP[-1]


def temp_col(d):
    """fluid colour along the loop: cold blue -> (after compressor) hot -> cools in condenser."""
    d %= TOT
    c0, c1 = SPANS["cond"]
    if d < SPANS["comp"][0]:
        return ICE
    if d < SPANS["cond"][0]:
        return HOT
    f = (d - c0) / (c1 - c0)
    return HOT if f < 0.45 else (AMBER if f < 0.8 else ICE)


def win(t, a0, a1, d=0.3):
    return ease(pr(t, a0 - 0.15, d)) * (1 - ease(pr(t, a1 - 0.15, d)))


def poly(c, pts):
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)


def snowflake(c, x, y, s, col, a, lw=10):
    if a <= 0: return
    c.save(); c.set_line_cap(1); c.set_line_width(lw); fill(c, col, a)
    for k in range(6):
        ang = k * math.pi / 3
        dx, dy = math.cos(ang), math.sin(ang)
        c.move_to(x, y); c.line_to(x + dx * s, y + dy * s)
        bx, by = x + dx * s * 0.6, y + dy * s * 0.6
        for sg in (1, -1):
            a2 = ang + sg * 0.7
            c.move_to(bx, by); c.line_to(bx + math.cos(a2) * s * 0.3, by + math.sin(a2) * s * 0.3)
    c.stroke(); c.restore()


def heat_wave(c, x, y, ang, t, a, col=HOT, n=3, length=150, lw=7, speed=1.0, amp=10):
    """wavy heat lines drifting along direction ang from (x, y)"""
    if a <= 0: return
    dx, dy = math.cos(ang), math.sin(ang)
    nx, ny = -dy, dx
    c.set_line_width(lw); c.set_line_cap(1)
    for k in range(n):
        f = (t * 0.8 * speed + k / n) % 1
        al = a * math.sin(math.pi * f)
        if al <= 0: continue
        ox, oy = x + dx * f * length, y + dy * f * length
        off = (k - (n - 1) / 2) * 34
        ox += nx * off; oy += ny * off
        fill(c, col, al)
        c.move_to(ox, oy)
        for j in range(1, 9):
            s = j / 8 * 60
            w = amp * math.sin(j * 1.6 + t * 6)
            c.line_to(ox + dx * s + nx * w, oy + dy * s + ny * w)
        c.stroke()
    c.set_line_cap(0)


# ---------- pieces ----------
def food(c, a, t, warm):
    # shelves
    for sy in (980, 1150):
        rr(c, IX0 + 6, sy, IX1 - IX0 - 12, 10, 4); fill(c, "#334155", a); c.fill()
    # milk carton
    rr(c, 200, 850, 70, 130, 6); fill(c, WHITE, a); c.fill()
    c.move_to(200, 850); c.line_to(235, 815); c.line_to(270, 850); c.close_path(); fill(c, "#CBD5E1", a); c.fill()
    rr(c, 200, 890, 70, 34, 4); fill(c, CYAN, a); c.fill()
    # apple
    c.arc(325, 945, 34, 0, 2 * math.pi); fill(c, "#EF4444", a); c.fill()
    c.set_line_width(5); fill(c, "#78350F", a); c.move_to(325, 912); c.line_to(330, 896); c.stroke()
    # leftovers box + bowl on lower shelf
    rr(c, 190, 1085, 120, 65, 10); fill(c, "#A3E635", 0.9 * a); c.fill()
    rr(c, 190, 1078, 120, 16, 6); fill(c, "#65A30D", a); c.fill()
    c.move_to(330, 1110); c.curve_to(330, 1155, 420, 1155, 420, 1110); c.close_path(); fill(c, AMBER, a); c.fill()
    if warm > 0:
        for (x, y) in ((235, 830), (325, 905), (250, 1070), (375, 1100)):
            glow(c, x, y, 60, HOT, 0.35 * warm * a)


def fridge(c, t, a, door_open):
    # body shell
    rr(c, FX0, FY0, FX1 - FX0, FY1 - FY0, 30); fill(c, BODY, a); c.fill()
    rr(c, IX0, IY0, IX1 - IX0, IY1 - IY0, 14); fill(c, INNER, a); c.fill()
    rr(c, IX0, IY0, IX1 - IX0, IY1 - IY0, 14); c.set_line_width(4); fill(c, BODY_D, a); c.stroke()
    # feet
    for fx in (FX0 + 40, FX1 - 60):
        rr(c, fx, FY1 - 6, 24, 22, 4); fill(c, PIPE, a); c.fill()
    # door: slab on the front (left); swings out to the left when open
    dw = lerp(36, 22, door_open)
    dx = lerp(FX0 - 30, FX0 - 100, door_open)
    rr(c, dx, FY0 - 4, dw, FY1 - FY0 + 8, 10); fill(c, "#CBD5E1", a * (1 - 0.35 * door_open)); c.fill()
    rr(c, dx + dw - 6, 760, 10, 140, 4); fill(c, BODY_D, a * (1 - door_open)); c.fill()


def pipes(c, t, a, hi):
    # tubes
    c.set_line_join(1)
    for pts, w in ((CAP, 5), (EVAP, 11), (SUCT, 11), (DISCH, 11), (COND, 11)):
        c.set_line_width(w + 6); fill(c, "#0B1222", a); poly(c, pts); c.stroke()
        c.set_line_width(w); fill(c, PIPE, a); poly(c, pts); c.stroke()
    c.set_line_join(0)
    # condenser fins
    for k in range(7):
        x = 685 + k * 26
        c.rectangle(x, 635, 3, 490); fill(c, PIPE, 0.55 * a); c.fill()
    # compressor dome
    cx, cy = COMP
    if hi["comp"] > 0:
        glow(c, cx, cy, 120 + 10 * math.sin(t * 10), HOT, 0.45 * hi["comp"] * a)
    vib = 2.5 * math.sin(t * 50) * hi["comp"]
    c.save(); c.translate(cx + vib, cy)
    c.move_to(-58, 40); c.line_to(-58, -10); c.curve_to(-58, -70, 58, -70, 58, -10); c.line_to(58, 40); c.close_path()
    fill(c, "#334155", a); c.fill()
    c.move_to(-58, 40); c.line_to(-58, -10); c.curve_to(-58, -70, 58, -70, 58, -10); c.line_to(58, 40); c.close_path()
    c.set_line_width(4); fill(c, BODY_D, a); c.stroke()
    rr(c, -70, 36, 140, 14, 5); fill(c, PIPE, a); c.fill()
    c.restore()
    # fluid dots
    spd = 230
    n = int(TOT / 30)
    for k in range(n):
        d = (k * TOT / n + t * spd) % TOT
        x, y = at(d)
        col = temp_col(d)
        r = 5.5
        z0, z1 = SPANS["evap"]
        # in the capillary / evaporator start the liquid is small, then "boils" into bigger bubbles
        if z0 <= d < z1 and hi["boil"] > 0:
            r += 3 * hi["boil"] * min(1, (d - z0) / (z1 - z0) * 2)
        c.arc(x, y, r, 0, 2 * math.pi); fill(c, col, 0.95 * a); c.fill()


def thermometer(c, t, a, lvl):
    if a <= 0: return
    x, y0, y1 = THERMO
    rr(c, x - 20, y0, 40, y1 - y0, 20); fill(c, "#1E293B", a); c.fill()
    rr(c, x - 20, y0, 40, y1 - y0, 20); c.set_line_width(4); fill(c, BODY_D, a); c.stroke()
    c.arc(x, y1 + 10, 36, 0, 2 * math.pi); fill(c, RED, a); c.fill()
    top = lerp(y1 - 140, y0 + 40, lvl)
    rr(c, x - 9, top, 18, y1 - top + 10, 9); fill(c, RED, a); c.fill()
    for k in range(6):
        yy = y0 + 50 + k * 70
        c.rectangle(x + 24, yy, 18, 4); fill(c, BODY_D, a); c.fill()
    text(c, "KITCHEN", x, y1 + 96, 26, MUTED, "xbold", a=0.9 * a)


def draw(c, t):
    A = 1 - cta_amount(t)

    hook_title(c, t, "IT DOESN'T MAKE COLD.", "SO WHERE'S THE HEAT GO?", S("pipe"))
    end = ease(pr(t, wt("loop", "that's") - 0.1, 0.4))
    if end > 0:
        c.save(); c.translate(540, 250)
        text(c, "IT DOESN'T MAKE COLD.", 0, 0, 74, WHITE, "black", a=A * end); c.restore()
        text(c, "SO WHERE'S THE HEAT GO?", 540, 345, 66, YEL, "black", a=A * end)

    hi = {
        "comp": win(t, wt("pump", "compressor"), S("dump") + 0.3) + 0.3 * win(t, wt("door", "warms"), S("loop") + 0.2),
        "boil": win(t, wt("boil", "boils"), S("pump") + 0.2),
    }
    door = eio(pr(t, wt("door", "door") - 0.1, 0.5)) * (1 - eio(pr(t, S("loop") - 0.1, 0.5)))

    fridge(c, t, A, door)
    food(c, A, t, win(t, wt("boil", "soaking"), S("pump") + 0.2))
    pipes(c, t, A, hi)

    # kitchen thermometer: rises as heat is dumped, more when the door is open
    lvl = 0.25 + 0.3 * ease(pr(t, wt("dump", "dump"), 1.5)) + 0.4 * ease(pr(t, wt("door", "warms") - 0.4, 1.2))
    lvl = lerp(lvl, 0.25, ease(pr(t, S("loop") + 0.6, 1.5)))
    thermometer(c, t, A, lvl)

    # ---- hook: crossed-out snowflake + "?" at the back ----
    sf = max(1 - ease(pr(t, S("pipe") - 0.2, 0.35)), ease(pr(t, wt("loop", "doesn't") - 0.2, 0.35)))
    if sf > 0:
        p = 1 + 0.04 * math.sin(t * 4)
        c.arc(360, 790, 125 * p, 0, 2 * math.pi); fill(c, DARK, 0.85 * A * sf); c.fill()
        c.arc(360, 790, 125 * p, 0, 2 * math.pi); c.set_line_width(6); fill(c, ICE, A * sf); c.stroke()
        snowflake(c, 360, 790, 80 * p, ICE, A * sf, lw=12)
        cross(c, 360, 790, 150, RED, a=A * sf, lw=16)
    q = max(win(t, wt("hook", "heat"), S("pipe") + 0.1), ease(pr(t, wt("loop", "make") - 0.2, 0.3)))
    if q > 0:
        heat_wave(c, 760, 860, -0.15, t, A * q, HOT, n=3, length=90)
        text(c, "?", 975, 560, 110, YEL, "black", a=A * q * (0.85 + 0.15 * math.sin(t * 6)))

    # ---- pipe: trace the loop ----
    tr = win(t, wt("pipe", "loops"), S("boil") + 0.2)
    if tr > 0:
        f = (t * 0.5) % 1
        x, y = at(f * TOT)
        glow(c, x, y, 70, YEL, 0.7 * A * tr)
    li = win(t, wt("pipe", "inside"), S("boil") + 0.2)
    if li > 0:
        pill(c, "INSIDE", 330, 640, 28, DARK, ICE, a=A * li, outline=ICE, pad=18)
    lo = win(t, wt("pipe", "out"), S("boil") + 0.2)
    if lo > 0:
        pill(c, "OUTSIDE", 760, 1310, 28, DARK, HOT, a=A * lo, outline=HOT, pad=18)

    # ---- boil: low pressure, heat from food flows into the coils ----
    lp_ = win(t, wt("boil", "low"), S("pump") + 0.2)
    if lp_ > 0:
        glow(c, (EVAP[0][0] + EVAP[1][0]) / 2, 785, 140, ICE, 0.35 * lp_ * A)
    bl = win(t, wt("boil", "boils"), S("pump") + 0.1)
    if bl > 0:
        for k in range(10):
            f = (t * 0.9 + k * 0.137) % 1
            bx = IX1 - 110 + (k * 37 % 100)
            by = 920 - f * 280
            c.arc(bx, by, 4 + 6 * f, 0, 2 * math.pi); c.set_line_width(3); fill(c, ICE, A * bl * (1 - f)); c.stroke()
    sk = win(t, wt("boil", "soaking"), S("pump") + 0.2)
    if sk > 0:
        for (x0, y0) in ((235, 830), (325, 905), (250, 1070), (375, 1100)):
            for k in range(3):
                f = (t * 0.7 + k / 3 + x0 * 0.01) % 1
                tx, ty = lerp(x0, IX1 - 60, f), lerp(y0, 780, f) + 10 * math.sin(f * 9 + t * 4)
                c.arc(tx, ty, 7, 0, 2 * math.pi); fill(c, HOT, A * sk * math.sin(math.pi * f)); c.fill()

    # ---- pump: compressor squeezes -> hot ----
    sq = win(t, wt("pump", "squeezes"), S("dump") + 0.3)
    if sq > 0:
        cx, cy = COMP
        k = 1 - 0.15 * (0.5 + 0.5 * math.sin(t * 12))
        c.set_line_width(8); c.set_line_cap(1); fill(c, YEL, A * sq)
        for sgn in (-1, 1):
            xx = cx + sgn * 100 * k
            c.move_to(xx, cy - 30); c.line_to(xx - sgn * 26, cy - 8); c.line_to(xx, cy + 14); c.stroke()
        c.set_line_cap(0)
    ht = win(t, wt("pump", "hotter"), S("dump") + 0.3)
    if ht > 0:
        glow(c, 850, 1120, 120, HOT, 0.5 * ht * A)
        pill(c, "HOTTER THAN THE ROOM", 760, 1345, 26, DARK, HOT, a=A * ht, outline=HOT, pad=18,
             sc=back(pr(t, wt("pump", "hotter") - 0.1, 0.35)))

    # ---- dump: heat leaves the coils into the room ----
    dp = win(t, wt("dump", "coils") - 0.2, S("door") + 0.4)
    if dp > 0:
        glow(c, 760, 880, 190, HOT, 0.25 * dp * A)
        for yy in (720, 880, 1040):
            heat_wave(c, 830, yy, -0.05, t, A * dp, HOT, n=2, length=90, lw=6)

    # ---- door: cold spills out front, more heat out the back ----
    dr = win(t, wt("door", "open"), S("loop") + 0.2)
    if dr > 0:
        for k in range(5):
            f = (t * 0.6 + k / 5) % 1
            yy = 700 + k * 110
            c.set_line_width(8); c.set_line_cap(1); fill(c, ICE, A * dr * math.sin(math.pi * f))
            x0 = IX0 - 10 - f * 120
            c.move_to(x0, yy)
            c.curve_to(x0 - 25, yy - 15, x0 - 45, yy + 15, x0 - 70, yy + 30 * f); c.stroke(); c.set_line_cap(0)
        pill(c, "COLD OUT FRONT", 300, 1345, 26, DARK, ICE, a=A * dr, outline=ICE, pad=16)
    wm = win(t, wt("door", "warms") - 0.3, S("loop") + 0.3)
    if wm > 0:
        glow(c, 760, 880, 260, RED, 0.35 * wm * A)
        for yy in (680, 800, 920, 1040):
            heat_wave(c, 830, yy, -0.05, t, A * wm, RED, n=2, length=110, lw=8, speed=1.6, amp=14)
        pill(c, "MORE HEAT OUT BACK", 780, 1345, 26, DARK, RED, a=A * wm, outline=RED, pad=16,
             sc=back(pr(t, wt("door", "warms") - 0.35, 0.35)))

    # ---- pills ----
    def PL(lab, lid, w, until, col, bg=DARK, size=32, nth=0):
        p = pr(t, wt(lid, w, nth) - 0.2, 0.4)
        a_ = A * ease(p) * (1 - ease(pr(t, until - 0.3, 0.3)))
        pill(c, lab, 540, 470, size, bg, col, a=a_, sc=back(p), pad=22, outline=col)

    PL("REFRIGERANT", "pipe", "fluid", S("boil") + 0.2, CYAN)
    PL("LOW PRESSURE", "boil", "low", wt("boil", "boils"), ICE)
    PL("IT BOILS WHILE COLD", "boil", "boils", wt("boil", "soaking"), ICE)
    PL("SOAKS UP HEAT", "boil", "soaking", S("pump") + 0.2, HOT)
    PL("COMPRESSOR", "pump", "compressor", wt("pump", "hotter"), AMBER)
    PL("SQUEEZED = HOT", "pump", "hotter", S("dump") + 0.2, HOT)
    PL("CONDENSER COILS", "dump", "coils", wt("dump", "dump"), HOT)
    PL("HEAT INTO THE ROOM", "dump", "dump", S("door") + 0.2, RED)
    PL("DOOR OPEN?", "door", "door", wt("door", "warms"), ICE)
    PL("ROOM GETS WARMER", "door", "warms", S("loop") + 0.2, RED)

    for lid, lab, col in (("pipe", "THE LOOP", CYAN), ("boil", "INSIDE", ICE), ("pump", "THE SQUEEZE", AMBER),
                          ("dump", "OUTSIDE", HOT), ("door", "THE TWIST", RED)):
        scene_label(c, t, lid, lab, col)
    a_ = ease(pr(t, S("loop"), 0.35)) * (1 - ease(pr(t, wt("loop", "that's") - 0.3, 0.3)))
    if a_ > 0:
        pill(c, "IT JUST MOVES HEAT", 540, 220, 40, DARK, GREEN, a=A * a_, sc=0.9 + 0.1 * back(pr(t, S("loop"), 0.35)),
             pad=30, outline=GREEN)


def SFX():
    return [(wt("hook", "cold") - 0.1, "warn"), (wt("hook", "heat") - 0.1, "blip"),
            (wt("pipe", "fluid") - 0.1, "ping"), (wt("pipe", "loops") - 0.1, "rise"),
            (wt("boil", "low") - 0.1, "low"), (wt("boil", "boils") - 0.1, "pop"), (wt("boil", "soaking") - 0.1, "rise"),
            (wt("pump", "compressor") - 0.1, "rumble"), (wt("pump", "hotter") - 0.1, "warn"),
            (wt("dump", "coils") - 0.1, "blip"), (wt("dump", "dump") - 0.1, "rise"),
            (wt("door", "door") - 0.1, "pop"), (wt("door", "warms") - 0.1, "warn"),
            (wt("loop", "heat") - 0.1, "ping"), (wt("loop", "cold") - 0.1, "resolve")]
