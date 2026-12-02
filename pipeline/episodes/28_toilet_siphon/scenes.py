"""Episode 28: Your toilet has no pump. How does it flush? (the siphon)."""
from hm.core import *
from hm.props import *

DARK = "#0F172A"
PORC = "#E2E8F0"
WATER = "#3B82F6"
WATER_L = "#93C5FD"
TUBE_IN = "#0B1220"


def bez(p0, p1, p2, p3, n):
    out = []
    for k in range(n):
        u = k / n
        x = (1 - u) ** 3 * p0[0] + 3 * (1 - u) ** 2 * u * p1[0] + 3 * (1 - u) * u ** 2 * p2[0] + u ** 3 * p3[0]
        y = (1 - u) ** 3 * p0[1] + 3 * (1 - u) ** 2 * u * p1[1] + 3 * (1 - u) * u ** 2 * p2[1] + u ** 3 * p3[1]
        out.append((x, y))
    return out


# centerline of the trapway: out of the bowl, up over the crest, down to the sewer
PTS = (bez((360, 1100), (430, 1175), (575, 1175), (600, 1010), 40)
       + bez((600, 1010), (615, 880), (705, 860), (730, 960), 40)
       + bez((730, 960), (755, 1050), (790, 1090), (800, 1180), 30)
       + [(800, 1180 + k * 10) for k in range(15)])
N = len(PTS)
CREST = min(range(N), key=lambda i: PTS[i][1])
CREST_Y = PTS[CREST][1]
REST = CREST_Y + 8                      # resting water level (just below the crest)
LEN = [0.0]
for i in range(1, N):
    LEN.append(LEN[-1] + math.hypot(PTS[i][0] - PTS[i - 1][0], PTS[i][1] - PTS[i - 1][1]))


def bowl_path(c):
    c.move_to(130, 820); c.line_to(530, 820)
    c.curve_to(520, 960, 455, 1080, 405, 1112); c.line_to(300, 1112)
    c.curve_to(215, 1060, 148, 960, 130, 820); c.close_path()


def tube_stroke(c, idx, col, a, lw):
    """Stroke the tube centerline over sample runs where idx(i) is True."""
    c.set_line_width(lw); c.set_line_cap(1); c.set_line_join(1); fill(c, col, a)
    run = False
    for i in range(N):
        if idx(i):
            if not run: c.move_to(*PTS[i]); run = True
            else: c.line_to(*PTS[i])
        elif run:
            c.stroke(); run = False
    if run: c.stroke()
    c.set_line_cap(0)


def toilet(c, a, t, level, tank, tube_water, flow=0.0, air=0.0, glow_tube=0.0):
    """level: bowl water surface y. tank: 0..1 water in tank. tube_water(i) -> bool."""
    if a <= 0: return
    # sewer pipe and tube shell
    tube_stroke(c, lambda i: True, PORC, a, 92)
    tube_stroke(c, lambda i: True, TUBE_IN, a, 70)
    if glow_tube > 0:
        tube_stroke(c, lambda i: True, AMBER, 0.35 * a * glow_tube, 70)
    # water inside the tube (air pockets travel along it when `air` > 0)
    def wet(i):
        if not tube_water(i): return False
        if air > 0:
            ph = (LEN[i] * 0.012 - t * 3.2) % 1
            return ph > air * 0.75
        return True
    tube_stroke(c, wet, WATER, a, 58)
    if flow > 0:   # moving streaks show the flow direction
        c.set_line_width(10); c.set_line_cap(1); fill(c, WATER_L, 0.75 * a * flow)
        for i in range(1, N):
            ph = (LEN[i] * 0.01 - t * 2.4) % 1
            if ph < 0.18 and wet(i) and wet(i - 1):
                c.move_to(*PTS[i - 1]); c.line_to(*PTS[i]); c.stroke()
        c.set_line_cap(0)
    # tank
    rr(c, 150, 560, 260, 210, 22); fill(c, PORC, a); c.fill()
    rr(c, 164, 574, 232, 182, 14); fill(c, TUBE_IN, a); c.fill()
    if tank > 0.01:
        h = 170 * tank
        rr(c, 168, 752 - h, 224, h, 10); fill(c, WATER, a); c.fill()
    rr(c, 120, 590, 46, 18, 6); fill(c, PORC, a); c.fill()                 # handle
    rr(c, 250, 770, 40, 50, 4); fill(c, PORC, a); c.fill()                 # tank -> rim
    # bowl
    bowl_path(c); fill(c, TUBE_IN, a); c.fill()
    c.save(); bowl_path(c); c.clip()
    c.rectangle(100, level, 460, 400); fill(c, WATER, a); c.fill()
    c.set_line_width(4); fill(c, WATER_L, 0.8 * a)
    c.move_to(100, level + 2 + 3 * math.sin(t * 5)); c.line_to(560, level + 2 - 3 * math.sin(t * 5)); c.stroke()
    c.restore()
    c.set_line_width(14); fill(c, PORC, a); bowl_path(c); c.stroke()
    rr(c, 110, 806, 440, 26, 12); fill(c, PORC, a); c.fill()               # rim
    text(c, "SEWER", 700, 1310, 26, MUTED, "black", a=a * 0.9)


def draw(c, t):
    A = 1 - cta_amount(t)
    hook_title(c, t, "YOUR TOILET HAS", "NO PUMP", S("tube"))
    end = ease(pr(t, wt("gurgle", "no") - 0.2, 0.4))
    if end > 0:
        text(c, "YOUR TOILET HAS", 540, 250, 74, WHITE, "black", a=A * end)
        text(c, "NO PUMP", 540, 345, 66, YEL, "black", a=A * end)

    # ---- water state over time ----
    t_fl, t_fill = wt("fast", "flush") - 0.1, wt("fast", "fills") - 0.3
    rise = eio(pr(t, t_fl, 1.4))
    fill_p = eio(pr(t, t_fill, 1.1))
    drain = eio(pr(t, wt("siphon", "falling") - 0.6, 2.6))
    air = ease(pr(t, wt("gurgle", "gurgle") - 0.3, 0.6))
    empty_tube = ease(pr(t, wt("gurgle", "siphon") - 0.1, 0.6))
    refill = eio(pr(t, wt("gurgle", "siphon") - 0.1, 1.5))
    tank = 1 - eio(pr(t, t_fl, 1.6)) + eio(pr(t, wt("gurgle", "breaking"), 1.8))
    tank = clamp_(tank)
    level = REST - 75 * rise + (1112 - (REST - 75)) * drain * 0.92
    level = lerp(level, REST, refill)
    full = fill_p * (1 - empty_tube)

    def tube_water(i):
        x, y = PTS[i]
        if i <= CREST:
            return y >= level - 6 or full > 0.98 or (full > 0 and level < CREST_Y)
        d = (LEN[i] - LEN[CREST]) / (LEN[-1] - LEN[CREST])
        return fill_p > 0 and empty_tube <= d <= fill_p

    c.save(); c.translate(110, 0)          # centre the drawing
    flow = ease(pr(t, wt("siphon", "siphon") - 0.3, 0.4)) * (1 - ease(pr(t, wt("gurgle", "siphon"), 0.4)))
    gtube = ease(pr(t, wt("tube", "sshaped") - 0.3, 0.4)) * (1 - ease(pr(t, S("slow") - 0.2, 0.4)))
    toilet(c, A, t, level, tank, tube_water, flow=flow, air=air * (1 - empty_tube), glow_tube=gtube)

    # tube tracer arrows: up, over, down
    if gtube > 0:
        u = pr(t, wt("tube", "climbs") - 0.2, 1.4)
        if u > 0:
            j = min(N - 1, int(u * (N - 1)))
            glow(c, *PTS[j], 50, AMBER, 0.8 * A * gtube)
            c.arc(*PTS[j], 16, 0, 2 * math.pi); fill(c, AMBER, A * gtube); c.fill()
        up = pr(t, wt("tube", "climbs") - 0.2, 0.4)
        pill(c, "UP", 650, 1090, 28, DARK, AMBER, a=A * gtube * ease(up), sc=back(up), pad=16, outline=AMBER)
        dn = pr(t, wt("tube", "drops") - 0.2, 0.4)
        pill(c, "DOWN", 885, 1150, 28, DARK, AMBER, a=A * gtube * ease(dn), sc=back(dn), pad=16, outline=AMBER)

    # slow pour from a cup: spills over the crest, nothing happens
    sl_a = A * ease(pr(t, wt("slow", "pour") - 0.3, 0.4)) * (1 - ease(pr(t, S("fast") - 0.2, 0.4)))
    if sl_a > 0:
        c.save(); c.translate(560, 680); c.rotate(-0.9)
        rr(c, -50, -60, 100, 120, 14); fill(c, PORC, sl_a); c.fill()
        rr(c, -38, -60, 76, 40, 8); fill(c, WATER, sl_a); c.fill()
        c.restore()
        c.set_line_width(8); fill(c, WATER_L, 0.9 * sl_a)
        c.move_to(500, 650); c.curve_to(470, 660, 455, 700, 455, REST); c.stroke()
        sp = ease(pr(t, wt("slow", "spills") - 0.3, 0.4))
        for k in range(7):
            f = (t * 1.3 + k / 7) % 1
            j = CREST + int(f * (N - 1 - CREST))
            x, y = PTS[j]
            c.arc(x - 8, y + 4, 8, 0, 2 * math.pi); fill(c, WATER_L, sl_a * sp); c.fill()
        nx = pr(t, wt("slow", "nothing") - 0.2, 0.4)
        cross(c, 330, 960, 46 * back(nx), RED, a=sl_a * ease(nx), lw=12)

    # flush: rim jets pour the tank into the bowl
    jet = ease(pr(t, t_fl, 0.3)) * (1 - ease(pr(t, t_fl + 1.5, 0.4)))
    if jet > 0:
        c.set_line_width(10); fill(c, WATER_L, 0.9 * A * jet)
        for k, x0 in enumerate((150, 210, 450, 510)):
            ph = (t * 4 + k * 0.3) % 1
            c.move_to(x0, 836); c.curve_to(x0 + (40 if x0 < 330 else -40), 880, 330 + (x0 - 330) * 0.3, 900 + 20 * ph, 330 + (x0 - 330) * 0.2, level)
            c.stroke()
        c.set_line_width(8); fill(c, AMBER, A * jet)
        c.move_to(120, 600); c.line_to(100, 640); c.stroke()

    # air bubbles at the end
    if air > 0 and empty_tube < 1:
        for k in range(10):
            f = (t * 0.9 + k / 10) % 1
            j = int(f * (N - 1))
            x, y = PTS[j]
            r = 10 + 5 * math.sin(t * 9 + k)
            c.set_line_width(4); c.arc(x, y, r, 0, 2 * math.pi); fill(c, WHITE, 0.85 * A * air * (1 - empty_tube)); c.stroke()

    c.restore()

    # ---- pills ----
    def P(lab, lid, w, until, col, bg, size=30):
        p = pr(t, wt(lid, w) - 0.2, 0.4)
        a_ = A * ease(p) * (1 - ease(pr(t, until - 0.3, 0.3)))
        pill(c, lab, 540, 470, size, bg, col, a=a_, sc=back(p), pad=22, outline=col)

    P("NO PUMP. NO MOTOR.", "hook", "no", S("tube"), RED, "#450A0A", 32)
    P("A HIDDEN S-SHAPED TUBE", "tube", "hidden", S("slow") + 0.2, AMBER, DARK)
    P("SLOW WATER SPILLS OVER", "slow", "spills", wt("slow", "nothing"), CYAN, DARK)
    P("NOTHING HAPPENS", "slow", "nothing", S("fast") + 0.2, RED, "#450A0A", 32)
    P("THE WHOLE TANK, IN SECONDS", "fast", "dumps", wt("fast", "fills"), CYAN, DARK)
    P("THE TUBE FILLS UP", "fast", "fills", S("siphon") + 0.2, AMBER, DARK, 32)
    P("NOW IT'S A SIPHON", "siphon", "siphon", wt("siphon", "falling"), GREEN, "#052E2B", 32)
    P("FALLING WATER PULLS THE REST", "siphon", "falling", S("gurgle") + 0.2, GREEN, "#052E2B", 28)
    P("AIR BREAKS THE SIPHON", "gurgle", "air", wt("gurgle", "no"), WHITE, DARK, 30)
    P("NO PUMP AT ALL", "gurgle", "no", wt("gurgle", "all", end=True) + 0.5, RED, "#450A0A", 32)

    for lid, s, col in (("tube", "THE TRAPWAY", AMBER), ("slow", "THE TRICK", CYAN), ("fast", "THE FLUSH", CYAN),
                        ("siphon", "THE SIPHON", GREEN)):
        scene_label(c, t, lid, s, col)
    a_ = ease(pr(t, S("gurgle"), 0.35)) * (1 - ease(pr(t, wt("gurgle", "no") - 0.3, 0.3)))
    if a_ > 0:
        pill(c, "THE GURGLE", 540, 200, 38, DARK, WHITE, a=A * a_, sc=0.9 + 0.1 * back(pr(t, S("gurgle"), 0.35)), pad=30, outline=WHITE)


def clamp_(x): return max(0.0, min(1.0, x))


def SFX():
    return [(wt("hook", "no") - 0.2, "warn"), (wt("tube", "hidden") - 0.2, "pop"), (wt("tube", "climbs") - 0.2, "rise"),
            (wt("tube", "drops") - 0.2, "low"), (wt("slow", "pour") - 0.2, "blip"), (wt("slow", "nothing") - 0.2, "warn"),
            (wt("fast", "flush") - 0.1, "rumble"), (wt("fast", "fills") - 0.2, "rise"),
            (wt("siphon", "siphon") - 0.2, "success"), (wt("siphon", "falling") - 0.3, "low"),
            (wt("gurgle", "gurgle") - 0.2, "tick"), (wt("gurgle", "air") - 0.1, "blip"), (wt("gurgle", "no") - 0.2, "resolve")]
