"""Episode 30: Your smoke alarm might be radioactive (ionization chamber, americium-241, vs. photoelectric)."""
import random
from hm.core import *
from hm.props import *

DARK = "#0F172A"
SHELL = "#E2E8F0"
SHELL_D = "#94A3B8"
INNER = "#0B1220"
SMOKE = "#9CA3AF"

# ionization chamber geometry
X0, X1, Y0, Y1 = 170, 910, 640, 1200
SRC = (250, 920)                 # americium source
RANGE = 420                      # how far the alpha streaks reach (drawn "a few inches")

_r = random.Random(30)
MOLS = []
while len(MOLS) < 22:
    x, y = _r.uniform(330, 830), _r.uniform(730, 1110)
    if all(math.hypot(x - a, y - b) > 70 for a, b in MOLS):
        MOLS.append((x, y))
BLOBS = [(_r.uniform(380, 800), _r.uniform(760, 1080), _r.uniform(0, 6.28)) for _ in range(7)]
PH_SMOKE = [(470, 840), (560, 880), (650, 850), (520, 900), (610, 820)]


def trefoil(c, x, y, r, a, glow_a=0.0):
    if a <= 0 or r <= 0: return
    if glow_a > 0: glow(c, x, y, r * 2.0, AMBER, glow_a * a)
    c.arc(x, y, r, 0, 2 * math.pi); fill(c, YEL, a); c.fill()
    fill(c, "#111827", a)
    for k in range(3):
        mid = math.pi / 2 + k * 2 * math.pi / 3
        c.new_path(); c.arc(x, y, r * 0.86, mid - math.pi / 6, mid + math.pi / 6)
        c.arc_negative(x, y, r * 0.3, mid + math.pi / 6, mid - math.pi / 6); c.close_path(); c.fill()
    c.arc(x, y, r * 0.18, 0, 2 * math.pi); c.fill()


def alarm(c, x, y, R, a, t, tre=1.0, tre_sc=1.0, led=GREEN, flash=0.0, tre_glow=0.5):
    if a <= 0 or R <= 0: return
    glow(c, x, y, R * 1.5, WHITE, 0.10 * a)
    if flash > 0: glow(c, x, y, R * 1.7, RED, 0.55 * a * flash)
    c.arc(x, y, R, 0, 2 * math.pi); fill(c, SHELL, a); c.fill()
    c.set_line_width(R * 0.025); c.arc(x, y, R * 0.8, 0, 2 * math.pi); fill(c, SHELL_D, a); c.stroke()
    c.set_line_width(R * 0.035); c.set_line_cap(1); fill(c, "#64748B", a)
    for k in range(28):
        an = k * 2 * math.pi / 28
        c.move_to(x + math.cos(an) * R * 0.85, y + math.sin(an) * R * 0.85)
        c.line_to(x + math.cos(an) * R * 0.94, y + math.sin(an) * R * 0.94); c.stroke()
    c.set_line_cap(0)
    c.arc(x, y, R * 0.62, 0, 2 * math.pi); fill(c, "#CBD5E1", a); c.fill()
    trefoil(c, x, y, R * 0.42 * tre_sc, a * tre, glow_a=tre_glow)
    blink = 0.5 + 0.5 * math.sin(t * 6)
    lx, ly = x + R * 0.52, y + R * 0.52
    glow(c, lx, ly, R * 0.14, led, 0.8 * a * blink)
    c.arc(lx, ly, R * 0.045, 0, 2 * math.pi); fill(c, led, a * (0.5 + 0.5 * blink)); c.fill()


def alarm_back(c, x, y, R, a):
    if a <= 0: return
    c.arc(x, y, R, 0, 2 * math.pi); fill(c, SHELL_D, a); c.fill()
    c.set_line_width(6); c.arc(x, y, R * 0.9, 0, 2 * math.pi); fill(c, "#64748B", a); c.stroke()
    for an in (0.3, 0.3 + math.pi):            # mounting slots
        c.set_line_width(22); c.set_line_cap(1)
        c.arc(x, y, R * 0.78, an - 0.25, an + 0.25); fill(c, "#475569", a); c.stroke(); c.set_line_cap(0)
    rr(c, x - 250, y - 140, 500, 280, 18); fill(c, WHITE, a); c.fill()
    trefoil(c, x, y - 80, 38, a)
    text(c, "CONTAINS", x, y - 10, 30, "#111827", "black", a=a)
    text(c, "AMERICIUM-241", x, y + 42, 44, RED, "black", a=a)
    text(c, "RADIOACTIVE MATERIAL", x, y + 92, 26, "#111827", "xbold", a=a)


def ion(c, x, y, plus, a):
    if a <= 0: return
    col = AMBER if plus else CYAN
    c.arc(x, y, 15, 0, 2 * math.pi); fill(c, col, a); c.fill()
    fill(c, DARK, a); c.set_line_width(4)
    c.move_to(x - 7, y); c.line_to(x + 7, y)
    if plus: c.move_to(x, y - 7); c.line_to(x, y + 7)
    c.stroke()


def smoke_blob(c, x, y, s, a, ph):
    if a <= 0: return
    for k, (dx, dy, r) in enumerate(((0, 0, 34), (30, -14, 26), (-28, 10, 28), (8, 22, 22))):
        w = 4 * math.sin(ph + k)
        c.arc(x + dx * s + w, y + dy * s - w, r * s, 0, 2 * math.pi); fill(c, SMOKE, 0.55 * a); c.fill()


def chamber_box(c, a, flash=0.0):
    if a <= 0: return
    if flash > 0: glow(c, 540, 920, 520, RED, 0.35 * a * flash)
    rr(c, X0, Y0, X1 - X0, Y1 - Y0, 30); fill(c, INNER, a); c.fill_preserve()
    fill(c, lerp_col(SHELL_D, RED, flash), a); c.set_line_width(6); c.stroke()


def draw(c, t):
    A = 1 - cta_amount(t)
    hook_title(c, t, "YOUR SMOKE ALARM", "MIGHT BE RADIOACTIVE", S("speck"))
    t_end = wt("label", "americium") - 0.25
    end = ease(pr(t, t_end, 0.4))
    if end > 0:
        text(c, "YOUR SMOKE ALARM", 540, 250, 74, WHITE, "black", a=A * end)
        text(c, "MIGHT BE RADIOACTIVE", 540, 345, 66, YEL, "black", a=A * end)

    # ---------------- the alarm (hook, speck, end) ----------------
    t_ch = wt("speck", "inside") - 0.1
    zoom = eio(pr(t, t_ch, 0.7))
    al_a = A * (1 - zoom) + A * end
    if al_a > 0:
        pop = 1 + 0.12 * math.sin(math.pi * pr(t, wt("hook", "radioactive") - 0.05, 0.4))
        R = 290 + 260 * zoom * (1 - end)
        sp = ease(pr(t, wt("speck", "speck") - 0.3, 0.5)) * (1 - end)
        alarm(c, 540, 880, R, al_a, t, tre=1 - sp, tre_sc=pop, tre_glow=0.45 + 0.25 * math.sin(t * 4))
        # radiation sparkle from the badge (hook) - keeps frame 0 complete and alive
        for k in range(8):
            ph = (t * 0.9 + k / 8) % 1
            an = k * 2.4
            d = 140 + 120 * ph
            fill(c, AMBER, al_a * (1 - ph) * 0.8 * (1 - sp))
            c.arc(540 + math.cos(an) * d, 880 + math.sin(an) * d, 6, 0, 2 * math.pi); c.fill()
        if sp > 0:                       # the tiny speck in the middle
            glow(c, 540, 880, 110 * sp, AMBER, 0.9 * al_a * sp)
            c.arc(540, 880, 22 * back(pr(t, wt("speck", "speck") - 0.3, 0.5)), 0, 2 * math.pi)
            fill(c, AMBER, al_a * sp); c.fill()

    # ---------------- back label (last line) ----------------
    bk = ease(pr(t, wt("label", "check") - 0.3, 0.45)) * (1 - end)
    if bk > 0:
        s_ = 0.9 + 0.1 * back(pr(t, wt("label", "check") - 0.3, 0.45))
        c.save(); c.translate(540, 880); safe_scale(c, s_, s_)
        alarm_back(c, 0, 0, 300, A * bk)
        c.restore()
        hl = ease(pr(t, wt("label", "label") - 0.2, 0.4))
        if hl > 0:
            c.set_line_width(8); fill(c, AMBER, A * bk * hl * (0.6 + 0.4 * math.sin(t * 8)))
            rr(c, 540 - 270 * s_, 880 - 160 * s_, 540 * s_, 320 * s_, 26); c.stroke()

    # ---------------- chamber (ions, smoke, safe, light) ----------------
    ch_a = A * ease(pr(t, t_ch + 0.25, 0.5)) * (1 - ease(pr(t, S("label") - 0.1, 0.4)))
    if ch_a > 0:
        t_sm = wt("smoke", "smoke") - 0.2
        t_light = wt("light", "light") - 0.3
        flash = ease(pr(t, wt("smoke", "alarm") - 0.15, 0.25)) * (1 - ease(pr(t, S("safe"), 0.4)))
        flash *= 0.6 + 0.4 * math.sin(t * 22)
        chamber_box(c, ch_a, flash)
        io_a = ch_a * (1 - ease(pr(t, t_light, 0.5)))        # ionization internals
        ph_a = ch_a * ease(pr(t, t_light + 0.2, 0.5))        # photoelectric internals

        cur = ease(pr(t, wt("ions", "current") - 0.3, 0.6)) * (1 - 0.85 * ease(pr(t, wt("smoke", "drops") - 0.25, 0.5)))
        cur = cur * (1 - ease(pr(t, S("safe") + 0.3, 0.5))) + 0.0
        ionize = ease(pr(t, wt("ions", "charged") - 0.2, 0.5))
        grab = ease(pr(t, wt("smoke", "grabs") - 0.2, 0.8))
        sm_in = eio(pr(t, t_sm, 1.4))
        safe_p = ease(pr(t, S("safe") + 0.1, 0.5))
        busy = 1 - safe_p * 0.85                     # dim ions/smoke during the safety beat

        if io_a > 0:
            # plates + wire loop
            rr(c, 230, 655, 620, 20, 8); fill(c, AMBER, io_a); c.fill()
            rr(c, 230, 1165, 620, 20, 8); fill(c, CYAN, io_a); c.fill()
            text(c, "+", 205, 680, 44, AMBER, "black", a=io_a)
            text(c, "-", 205, 1192, 50, CYAN, "black", a=io_a)
            c.set_line_width(6); fill(c, "#475569", io_a)
            c.move_to(850, 665); c.line_to(965, 665); c.line_to(965, 1175); c.line_to(850, 1175); c.stroke()
            if cur > 0.02:
                for k in range(9):
                    f = (t * 0.6 * (0.3 + cur) + k / 9) % 1
                    L_ = f * (115 + 510 + 115)
                    if L_ < 115: px, py = 850 + L_, 665
                    elif L_ < 625: px, py = 965, 665 + (L_ - 115)
                    else: px, py = 965 - (L_ - 625), 1175
                    glow(c, px, py, 22, AMBER, 0.7 * io_a * cur)
                    c.arc(px, py, 8, 0, 2 * math.pi); fill(c, AMBER, io_a * cur); c.fill()

            # air molecules -> ion pairs that drift to the plates
            for i, (mx, my) in enumerate(MOLS):
                stuck = grab * (1 if i % 4 else 0.6)
                a_m = io_a * busy
                if ionize < 1:
                    c.arc(mx, my, 13, 0, 2 * math.pi); fill(c, "#475569", a_m * (1 - ionize) * ease(pr(t, t_ch + 0.4, 0.5))); c.fill()
                if ionize > 0:
                    ph = (t * 0.45 + i * 0.618) % 1
                    vis = math.sin(math.pi * ph) ** 0.5
                    flow = ionize * (1 - stuck)
                    ion(c, mx + 10, lerp(my, 1150, ph * flow), True, a_m * ionize * vis * (1 - 0.9 * stuck))
                    ion(c, mx - 10, lerp(my, 690, ph * flow), False, a_m * ionize * vis * (1 - 0.9 * stuck))

            # smoke drifts in from the right and swallows the ions
            if sm_in > 0:
                for k, (bx, by, ph0) in enumerate(BLOBS):
                    x = lerp(1050 + 60 * k, bx, sm_in) + 12 * math.sin(t * 1.3 + ph0)
                    y = by + 10 * math.cos(t * 1.1 + ph0)
                    a_b = io_a * min(1.0, sm_in * 1.5) * busy
                    smoke_blob(c, x, y, 1.0, a_b, t * 2 + ph0)
                    for j in range(3):
                        an = ph0 + j * 2.1 + t
                        ion(c, x + math.cos(an) * 30, y + math.sin(an) * 22, j % 2 == 0, a_b * grab * 0.9)

            # source + alpha streaks
            if ionize > 0 or safe_p > 0 or True:
                fire = ease(pr(t, wt("ions", "fires") - 0.2, 0.4))
                glow(c, SRC[0], SRC[1], 90, AMBER, 0.8 * io_a)
                rr(c, SRC[0] - 34, SRC[1] - 30, 30, 60, 8); fill(c, "#64748B", io_a); c.fill()
                c.arc(SRC[0], SRC[1], 16, 0, 2 * math.pi); fill(c, AMBER, io_a); c.fill()
                if fire > 0:
                    c.save(); rr(c, X0 + 6, Y0 + 6, X1 - X0 - 12, Y1 - Y0 - 12, 26); c.clip()
                    c.set_line_cap(1)
                    for k in range(12):
                        ph = (t * 1.5 + k / 12) % 1
                        an = -0.95 + 1.9 * ((k * 0.381) % 1)
                        d0 = 30 + ph * (RANGE - 60); d1 = d0 + 60
                        c.set_line_width(7); fill(c, YEL, io_a * fire * (1 - ph ** 3))
                        c.move_to(SRC[0] + math.cos(an) * d0, SRC[1] + math.sin(an) * d0)
                        c.line_to(SRC[0] + math.cos(an) * d1, SRC[1] + math.sin(an) * d1); c.stroke()
                    c.set_line_cap(0); c.restore()

            # safety beat: range boundary + sealed capsule
            if safe_p > 0:
                rng = ease(pr(t, wt("safe", "few") - 0.3, 0.5))
                if rng > 0:
                    c.save(); rr(c, X0 + 6, Y0 + 6, X1 - X0 - 12, Y1 - Y0 - 12, 26); c.clip()
                    c.set_line_width(6); c.set_dash([18, 14], -t * 40); fill(c, GREEN, io_a * rng)
                    c.arc(SRC[0], SRC[1], RANGE + 20, -1.4, 2.8 * rng - 1.4); c.stroke(); c.set_dash([]); c.restore()
                    scale_bar(c, (SRC[0], 1120), (SRC[0] + RANGE + 20, 1120), "A FEW INCHES", io_a * rng)
                sl = pr(t, wt("safe", "sealed") - 0.2, 0.45)
                if sl > 0:
                    c.set_line_width(7); fill(c, GREEN, io_a * ease(sl))
                    rr(c, SRC[0] - 55, SRC[1] - 55, 110, 110, 28); c.stroke()
                    lock_icon(c, SRC[0], SRC[1] - 120, 0.9 * back(sl), False, GREEN, a=io_a * ease(sl))
                ok = pr(t, wt("safe", "safe") - 0.15, 0.4)
                if ok > 0:
                    glow(c, 700, 860, 170, GREEN, 0.5 * io_a * ease(ok))
                    check(c, 700, 860, 170, GREEN, a=io_a * ease(ok), lw=22, p=eout(ok))

            # current meter
            m_a = io_a * ease(pr(t, wt("ions", "current") - 0.3, 0.4)) * (1 - safe_p)
            if m_a > 0:
                text(c, "CURRENT", 300, 1283, 34, WHITE, "black", a=m_a)
                rr(c, 400, 1252, 460, 40, 20); fill(c, "#1E293B", m_a); c.fill()
                col = lerp_col(RED, AMBER, cl((cur - 0.15) / 0.5))
                if cur > 0.01:
                    rr(c, 400, 1252, max(40, 460 * cur), 40, 20); fill(c, col, m_a); c.fill()

        # alarm screaming (small, top right of the chamber)
        sc_p = pr(t, wt("smoke", "alarm") - 0.2, 0.35)
        sc_a = ch_a * ease(sc_p) * (1 - ease(pr(t, S("safe") + 0.1, 0.4)))
        if sc_a > 0:
            alarm(c, 850, 660, 85 * back(sc_p), sc_a, t, led=RED, flash=0.6 + 0.4 * math.sin(t * 22), tre_glow=0)
            waves(c, 850, 660, -math.pi / 2, RED, t, sc_a, r0=100, r1=210, spread=1.0, speed=2.2)
            text(c, "BEEP!", 640, 610, 56, RED, "black", a=sc_a)

        # photoelectric internals
        if ph_a > 0:
            led_p = pr(t, wt("light", "light") - 0.1, 0.4)
            # LED
            rr(c, 205, 820, 60, 80, 12); fill(c, "#64748B", ph_a); c.fill()
            glow(c, 270, 860, 70, AMBER, 0.8 * ph_a)
            c.arc(270, 860, 22, -math.pi / 2, math.pi / 2); fill(c, AMBER, ph_a); c.fill()
            text(c, "LIGHT", 240, 790, 28, AMBER, "black", a=ph_a)
            # beam to a light trap on the far wall
            bm = eout(led_p)
            if bm > 0:
                g = cairo.LinearGradient(0, 830, 0, 890)
                for st, al in ((0, 0), (0.5, 0.55), (1, 0)):
                    rgb = hexc(AMBER); g.add_color_stop_rgba(st, rgb[0], rgb[1], rgb[2], al * ph_a)
                c.set_source(g); c.rectangle(290, 830, (850 - 290) * bm, 60); c.fill()
            c.move_to(880, 800); c.line_to(840, 860); c.line_to(880, 920); c.close_path(); fill(c, "#1E293B", ph_a); c.fill()
            # sensor below, out of the beam's path
            on = ease(pr(t, wt("light", "sensor") - 0.3, 0.4))
            if on > 0: glow(c, 560, 1110, 120, GREEN, 0.8 * ph_a * on)
            rr(c, 500, 1110, 120, 50, 10); fill(c, "#64748B", ph_a); c.fill()
            c.arc(560, 1110, 34, math.pi, 2 * math.pi); fill(c, lerp_col("#334155", GREEN, on), ph_a); c.fill()
            text(c, "SENSOR", 560, 1250, 28, lerp_col(MUTED, GREEN, on), "black", a=ph_a)
            # smoke particles drift into the beam
            sp_in = eio(pr(t, wt("light", "smoke") - 0.3, 0.9))
            for k, (px, py) in enumerate(PH_SMOKE):
                x = lerp(px + 280, px, sp_in) + 8 * math.sin(t * 1.7 + k)
                y = py + 8 * math.cos(t * 1.3 + k)
                c.arc(x, y, 14, 0, 2 * math.pi); fill(c, SMOKE, ph_a * sp_in * 0.9); c.fill()
                scat = pr(t, wt("light", "scatters") - 0.2 + k * 0.08, 0.5)
                if scat > 0 and bm > 0.5:
                    dashed_beam(c, (x, y + 16), (560 + (k - 2) * 12, 1080), YEL, t, ph_a * 0.9, prog=eout(scat), lw=5)
            nr = ease(pr(t, S("light") - 0.1, 0.4))
            text(c, "NO RADIATION", 540, 1310, 34, WHITE, "black", a=ph_a * nr)

    # ---------------- pills ----------------
    def P(lab, lid, w, until, col, bg, size=30, nth=0):
        p = pr(t, wt(lid, w, nth) - 0.2, 0.4)
        a_ = A * ease(p) * (1 - ease(pr(t, until - 0.3, 0.3)))
        pill(c, lab, 540, 470, size, bg, col, a=a_, sc=back(p), pad=22, outline=col)

    P("A TINY SPECK OF AMERICIUM-241", "speck", "americium", S("ions") + 0.2, AMBER, DARK, 30)
    P("ALPHA PARTICLES", "ions", "alpha", wt("ions", "charged"), YEL, DARK, 32)
    P("AIR BECOMES CHARGED IONS", "ions", "charged", wt("ions", "current"), CYAN, DARK, 30)
    P("A TINY CURRENT FLOWS", "ions", "current", S("smoke") + 0.2, AMBER, DARK, 32)
    P("SMOKE GRABS THE IONS", "smoke", "grabs", wt("smoke", "drops"), WHITE, DARK, 30)
    P("CURRENT DROPS = ALARM", "smoke", "drops", S("safe") + 0.2, RED, "#450A0A", 32)
    P("ONLY TRAVELS A FEW INCHES", "safe", "few", wt("safe", "sealed"), GREEN, "#052E2B", 30)
    P("SEALED INSIDE", "safe", "sealed", wt("safe", "safe"), GREEN, "#052E2B", 32)
    P("SAFE", "safe", "safe", S("light") + 0.2, GREEN, "#052E2B", 36)
    P("SMOKE SCATTERS THE BEAM", "light", "scatters", wt("light", "sensor"), YEL, DARK, 30)
    P("LIGHT HITS THE SENSOR", "light", "sensor", S("label") + 0.2, GREEN, "#052E2B", 30)
    P("CHECK THE LABEL", "label", "check", t_end + 0.1, AMBER, DARK, 32)

    for lid, s, col in (("speck", "INSIDE", AMBER), ("ions", "IONIZATION ALARM", CYAN), ("smoke", "SMOKE!", RED),
                        ("safe", "IS IT SAFE?", GREEN), ("light", "PHOTOELECTRIC ALARM", CYAN)):
        scene_label(c, t, lid, s, col)
    a_ = ease(pr(t, S("label"), 0.35)) * (1 - ease(pr(t, t_end - 0.3, 0.3)))
    if a_ > 0:
        pill(c, "WHAT'S IN YOURS?", 540, 200, 38, DARK, AMBER, a=A * a_, sc=0.9 + 0.1 * back(pr(t, S("label"), 0.35)), pad=30, outline=AMBER)


def SFX():
    return [(wt("hook", "radioactive") - 0.1, "tick"), (wt("speck", "speck") - 0.2, "pop"), (wt("speck", "inside") - 0.1, "rise"),
            (wt("ions", "fires") - 0.2, "blip"), (wt("ions", "charged") - 0.2, "ping"), (wt("ions", "current") - 0.2, "wake"),
            (wt("smoke", "smoke") - 0.2, "low"), (wt("smoke", "drops") - 0.2, "warn"), (wt("smoke", "alarm") - 0.2, "warn"),
            (wt("safe", "few") - 0.2, "tick"), (wt("safe", "sealed") - 0.2, "ok"), (wt("safe", "safe") - 0.15, "success"),
            (wt("light", "light") - 0.2, "rise"), (wt("light", "scatters") - 0.2, "ping"), (wt("light", "sensor") - 0.2, "ok"),
            (wt("label", "check") - 0.2, "pop"), (wt("label", "americium") - 0.2, "resolve")]
