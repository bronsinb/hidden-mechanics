"""Episode 27: Why your phone ignores you when you wear gloves (capacitive touchscreens)."""
from hm.core import *
from hm.props import *

DARK = "#0F172A"


def clamp(x, lo, hi): return max(lo, min(hi, x))

SKIN = "#E8B48A"
SKIN_D = "#C98E62"
GLOVE = "#B91C1C"
GLOVE_D = "#7F1D1D"
SAUS = "#D9480F"
SAUS_L = "#FB923C"

# phone + screen geometry
PX, PY, PW, PH = 310, 540, 460, 800
SX, SY, SW, SH = 330, 560, 420, 760
NC, NR = 6, 10
COLS = [SX + SW * (i + 0.5) / NC for i in range(NC)]
ROWS = [SY + SH * (j + 0.5) / NR for j in range(NR)]
TX, TY = COLS[3], ROWS[4]
ANG = -0.45          # hand comes from the lower right
ICON_COLS = ["#22C55E", "#3B82F6", "#F59E0B", "#EC4899", "#8B5CF6", "#06B6D4", "#EF4444", "#84CC16"]


def phone(c, a, icons=1.0):
    glow(c, 540, 940, 420, "#1D4ED8", 0.18 * a)
    rr(c, PX, PY, PW, PH, 64); fill(c, "#1E293B", a); c.fill()
    rr(c, SX, SY, SW, SH, 46); fill(c, "#0B1220", a); c.fill()
    rr(c, 490, 576, 100, 26, 13); fill(c, "#000000", a); c.fill()              # camera pill
    if icons > 0:
        k = 0
        for j in range(6):
            for i in range(4):
                x = SX + SW * (i + 0.5) / 4; y = 660 + j * 112
                rr(c, x - 36, y - 36, 72, 72, 18); fill(c, ICON_COLS[k % len(ICON_COLS)], a * icons * 0.9); c.fill()
                k += 3
        rr(c, 480, 1290, 120, 8, 4); fill(c, WHITE, 0.6 * a * icons); c.fill()


def grid(c, a, t, prog=1.0, flash_y=None):
    if a <= 0: return
    c.set_line_width(3)
    for i, x in enumerate(COLS):
        p = clamp((prog * 1.6 - i * 0.1), 0, 1)
        if p <= 0: continue
        fill(c, CYAN, 0.55 * a); c.move_to(x, SY + 12); c.line_to(x, SY + 12 + (SH - 24) * p); c.stroke()
    for j, y in enumerate(ROWS):
        p = clamp((prog * 1.6 - 0.3 - j * 0.07), 0, 1)
        if p <= 0: continue
        fill(c, CYAN, 0.55 * a); c.move_to(SX + 12, y); c.line_to(SX + 12 + (SW - 24) * p, y); c.stroke()


def charges(c, a, t, drain=0.0, flash_y=None):
    """Amber dot at every crossing; dots near the tap point lose charge by `drain`."""
    if a <= 0: return
    for x in COLS:
        for y in ROWS:
            d = math.hypot(x - TX, y - TY)
            lv = 1 - drain * clamp(1.5 - d / 140, 0, 1)
            fl = 0
            if flash_y is not None:
                fl = clamp(1 - abs(y - flash_y) / 40, 0, 1)
            col = lerp_col(AMBER, WHITE, fl)
            if lv > 0.15:
                glow(c, x, y, 26, AMBER, 0.45 * a * lv)
            if lv > 0.15:
                c.arc(x, y, 6 + 3 * lv, 0, 2 * math.pi); fill(c, col, a * lv); c.fill()
            else:
                c.set_line_width(3); c.arc(x, y, 8, 0, 2 * math.pi); fill(c, MUTED, a * 0.8); c.stroke()


def ripple(c, x, y, p, col, a):
    if a <= 0 or p <= 0 or p >= 1: return
    c.set_line_width(8 * (1 - p) + 2)
    c.arc(x, y, 20 + 90 * eout(p), 0, 2 * math.pi); fill(c, col, a * (1 - p)); c.stroke()


def hand(c, x, y, a, kind="glove", lift=0.0, sausage=0.0):
    """Hand pointing at (x, y) from the lower right. kind: glove | skin. sausage>0: glove holds a sausage instead."""
    if a <= 0: return
    dx, dy = -math.sin(ANG), math.cos(ANG)           # along the arm, away from the tip
    s = 0.85 * (1 + 0.1 * lift)
    c.save(); c.translate(x + dx * 70 * lift, y + dy * 70 * lift); c.rotate(ANG); safe_scale(c, s, s)
    base = GLOVE if kind == "glove" else SKIN
    dark = GLOVE_D if kind == "glove" else SKIN_D
    glow(c, 40, 260, 220, "#000000", 0.35 * a)
    if sausage > 0:
        # sausage stick poking out of a fist
        rr(c, -32, -14, 64, 300, 32); fill(c, SAUS, a * sausage); c.fill()
        rr(c, -20, 6, 14, 240, 7); fill(c, SAUS_L, a * sausage * 0.8); c.fill()
        c.set_line_width(3); fill(c, "#7C2D12", a * sausage)
        for k in range(3):
            c.move_to(-32, 60 + k * 70); c.curve_to(-10, 50 + k * 70, 10, 50 + k * 70, 32, 60 + k * 70); c.stroke()
        rr(c, -60, 200, 200, 190, 70); fill(c, base, a); c.fill()            # fist
        for k in range(3):
            rr(c, -58, 214 + k * 44, 70, 34, 17); fill(c, dark, a * 0.6); c.fill()
    else:
        rr(c, -30, 0, 60, 260, 30); fill(c, base, a); c.fill()               # index finger
        if kind == "skin":
            rr(c, -18, 10, 36, 46, 16); fill(c, "#F5D0B5", a); c.fill()        # nail
            c.set_line_width(3); fill(c, dark, a)
            c.move_to(-16, 120); c.line_to(16, 120); c.stroke()
        else:
            c.set_line_width(4); fill(c, dark, a)
            for k in range(5):
                c.move_to(-28, 40 + k * 40); c.line_to(28, 40 + k * 40); c.stroke()
        rr(c, -40, 200, 190, 190, 70); fill(c, base, a); c.fill()            # palm
        rr(c, 20, 200, 52, 120, 26); fill(c, dark, a * 0.45); c.fill()       # curled fingers
        rr(c, 76, 206, 52, 110, 26); fill(c, dark, a * 0.45); c.fill()
    c.save(); c.translate(-30, 300); c.rotate(-0.6)
    rr(c, -26, -80, 52, 120, 26); fill(c, base, a); c.fill(); c.restore()   # thumb
    if kind == "glove":
        rr(c, -50, 370, 210, 120, 16); fill(c, GLOVE_D, a); c.fill()        # knit cuff
        c.set_line_width(5); fill(c, "#FCA5A5", a * 0.7)
        for k in range(6):
            c.move_to(-30 + k * 34, 380); c.line_to(-30 + k * 34, 480); c.stroke()
    else:
        rr(c, -40, 370, 190, 160, 40); fill(c, SKIN_D, a); c.fill()          # wrist
        rr(c, -60, 470, 230, 120, 20); fill(c, "#334155", a); c.fill()       # sleeve
    c.restore()


def tapper(t, period=0.9, t0=0.0):
    """0 = touching, 1 = lifted; also returns phase index (count of contacts so far)."""
    u = (t - t0) / period
    ph = u - math.floor(u)
    lift = 0.5 - 0.5 * math.cos(2 * math.pi * ph)
    return lift, ph


def title(c, a):
    if a <= 0: return
    text(c, "WHY YOUR PHONE", 540, 250, 74, WHITE, "black", a=a)
    text(c, "IGNORES GLOVES", 540, 345, 66, YEL, "black", a=a)


def draw(c, t):
    A = 1 - cta_amount(t)
    hook_title(c, t, "WHY YOUR PHONE", "IGNORES GLOVES", S("grid"))
    end = ease(pr(t, wt("sausage", "gloves") - 0.1, 0.4))       # back to the opening frame for the loop
    title(c, A * end)

    # screen content: full icons at start and end, dimmed while we look under the glass
    dim = ease(pr(t, wt("grid", "glass") - 0.3, 0.5)) * (1 - ease(pr(t, S("sausage") + 0.2, 0.6)))
    phone(c, A, icons=1 - 0.8 * dim)

    # grid + charges (hidden in the opening and the closing frames)
    gvis = ease(pr(t, wt("grid", "grid") - 0.4, 0.3)) * (1 - 0.5 * ease(pr(t, S("sausage") + 0.2, 0.6))) * (1 - end)
    gprog = eio(pr(t, wt("grid", "grid") - 0.4, 1.4))
    grid(c, A * gvis, t, gprog)
    cvis = ease(pr(t, wt("grid", "crossing") - 0.2, 0.5)) * (1 - 0.3 * ease(pr(t, S("sausage") + 0.2, 0.6))) * (1 - end)
    fy = None
    sc0, sc1 = wt("chip", "scans") - 0.1, wt("chip", "finds")
    if sc0 <= t <= sc1 + 0.2:
        fy = SY + SH * eio(pr(t, sc0, sc1 - sc0))
    drain_f = ease(pr(t, wt("finger", "pulls") - 0.1, 0.8)) * (1 - ease(pr(t, E("chip") - 0.3, 0.4)))
    drain_s = ease(pr(t, wt("sausage", "sausages") - 0.6, 0.6)) * (1 - ease(pr(t, wt("sausage", "gloves") - 0.4, 0.3)))
    drain = max(drain_f, drain_s)
    # charge pulse on "charge"
    pulse = 1 + 0.0 * t
    charges(c, A * cvis, t, drain=drain, flash_y=fy)
    if fy is not None:
        a_ = A * (1 - ease(pr(t, sc1, 0.2)))
        c.rectangle(SX + 6, fy - 4, SW - 12, 8); fill(c, CYAN, 0.8 * a_); c.fill()
        glow(c, 540, fy, 120, CYAN, 0.25 * a_)

    # charge flowing into the finger
    if drain_f > 0.05:
        fa = A * drain_f * (1 - ease(pr(t, wt("chip", "tap") - 0.2, 0.3)))
        for x in COLS:
            for y in ROWS:
                d = math.hypot(x - TX, y - TY)
                if 0 < d < 150:
                    for k in range(2):
                        f = (t * 1.4 + k * 0.5 + (x + y) * 0.003) % 1
                        px, py = lerp(x, TX, eio(f)), lerp(y, TY, eio(f))
                        c.arc(px, py, 5, 0, 2 * math.pi); fill(c, YEL, fa * (1 - f)); c.fill()

    # ---- the chip (off to the side of the phone) ----
    ch = pr(t, wt("chip", "chip") - 0.2, 0.4)
    ch_a = A * ease(ch) * (1 - ease(pr(t, E("chip") - 0.1, 0.4)))
    if ch_a > 0:
        cx, cy = 160, 1170
        c.set_line_width(5); fill(c, CYAN, 0.7 * ch_a)
        c.move_to(PX, cy); c.line_to(cx + 60, cy); c.stroke()
        c.save(); c.translate(cx, cy); safe_scale(c, back(ch), back(ch))
        for k in range(4):
            for sx_ in (-1, 1):
                rr(c, sx_ * 58 - 9, -36 + k * 24, 18, 8, 3); fill(c, MUTED, ch_a); c.fill()
        rr(c, -50, -50, 100, 100, 14); fill(c, "#334155", ch_a); c.fill()
        rr(c, -30, -30, 60, 60, 8); fill(c, CYAN, ch_a * (0.5 + 0.5 * (fy is not None))); c.fill()
        c.restore()
        text(c, "CHIP", cx, cy + 90, 28, MUTED, "black", a=ch_a)

    # target + tap confirm
    tg = pr(t, wt("chip", "dropped") - 0.3, 0.4)
    tg_a = A * ease(tg) * (1 - ease(pr(t, E("chip") - 0.2, 0.3)))
    if tg_a > 0:
        c.set_line_width(5); fill(c, AMBER, tg_a)
        r = 70 + 20 * (1 - back(tg))
        c.arc(TX, TY, r, 0, 2 * math.pi); c.stroke()
        for ang in range(4):
            aa = ang * math.pi / 2
            c.move_to(TX + math.cos(aa) * (r - 14), TY + math.sin(aa) * (r - 14)); c.line_to(TX + math.cos(aa) * (r + 22), TY + math.sin(aa) * (r + 22)); c.stroke()
    tp = pr(t, wt("chip", "tap") - 0.15, 0.7)
    ripple(c, TX, TY, tp, GREEN, A)

    # ---- hands ----
    # opening: glove tapping, nothing happens
    hk_a = A * (1 - ease(pr(t, S("grid") - 0.1, 0.4)))
    if hk_a > 0:
        lift, ph = tapper(t)
        out = ease(pr(t, S("grid") - 0.1, 0.4))
        hand(c, TX + 300 * out, TY + 500 * out, hk_a, "glove", lift=lift)
        ripple(c, TX, TY, ph / 0.45, RED, hk_a * 0.8)
    # bare finger
    fin_in = eout(pr(t, wt("finger", "skin") - 0.2, 0.6))
    fin_touch = ease(pr(t, wt("finger", "fingertip") - 0.3, 0.3))
    fin_out = ease(pr(t, wt("chip", "tap") + 0.1, 0.5))
    fi_a = A * ease(pr(t, wt("finger", "skin") - 0.2, 0.3)) * (1 - fin_out)
    if fi_a > 0:
        hand(c, TX + 320 * (1 - fin_in) + 260 * fin_out, TY + 520 * (1 - fin_in) + 420 * fin_out, fi_a, "skin",
             lift=1 - fin_touch + fin_out)
    # glove again: presses, nothing changes
    gl_in = eout(pr(t, S("gloves") - 0.1, 0.5))
    gl_out = ease(pr(t, S("sausage") - 0.1, 0.4))
    gl_a = A * ease(pr(t, S("gloves") - 0.1, 0.3)) * (1 - gl_out)
    if gl_a > 0:
        press = ease(pr(t, wt("gloves", "leather") - 0.2, 0.25)) * (1 - ease(pr(t, wt("gloves", "nothing") + 0.4, 0.3)))
        hand(c, TX + 320 * (1 - gl_in) + 300 * gl_out, TY + 520 * (1 - gl_in) + 500 * gl_out, gl_a, "glove", lift=1 - press)
        ripple(c, TX, TY, pr(t, wt("gloves", "don't") - 0.2, 0.7), RED, gl_a)
        nx = pr(t, wt("gloves", "nothing") - 0.2, 0.4)
        cross(c, TX - 150, TY - 150, 46 * back(nx), RED, a=gl_a * ease(nx), lw=12)

    # snow for the cold snap
    sn = ease(pr(t, wt("sausage", "cold") - 0.3, 0.5)) * (1 - ease(pr(t, wt("sausage", "sausages") + 0.3, 0.8)))
    if sn > 0:
        for k in range(46):
            x = (k * 233 + 40) % 1080 + 20 * math.sin(t * 1.3 + k)
            y = ((k * 157) % 1400 + t * (110 + (k % 5) * 30)) % 1400 + 380
            c.arc(x, y, 4 + (k % 3) * 2, 0, 2 * math.pi); fill(c, WHITE, 0.75 * A * sn); c.fill()

    # sausage stylus: taps and works
    ss_in = eout(pr(t, wt("sausage", "tapped") - 0.3, 0.5))
    ss_touch = ease(pr(t, wt("sausage", "iphones") - 0.1, 0.3))
    swap = ease(pr(t, wt("sausage", "gloves") - 0.3, 0.3))
    ss_a = A * ease(pr(t, wt("sausage", "tapped") - 0.3, 0.3)) * (1 - swap)
    if ss_a > 0:
        hand(c, TX + 320 * (1 - ss_in), TY + 520 * (1 - ss_in), ss_a, "glove", lift=1 - ss_touch, sausage=1.0)
        ripple(c, TX, TY, pr(t, wt("sausage", "sausages") - 0.1, 0.7), GREEN, ss_a)
        ok = pr(t, wt("sausage", "meat") - 0.2, 0.4)
        check(c, TX - 150, TY - 150, 50 * back(ok), GREEN, a=ss_a * ease(ok), lw=12)
    # closing: plain glove tapping again, exactly like the opening frame
    if swap > 0:
        lift, ph = tapper(t, t0=wt("sausage", "gloves") - 0.3 + 0.0)
        hand(c, TX, TY, A * swap, "glove", lift=lift)
        ripple(c, TX, TY, ph / 0.45, RED, A * swap * 0.8)

    # ---- pills ----
    def P(lab, lid, w, until, col, bg, size=30):
        p = pr(t, wt(lid, w) - 0.2, 0.4)
        a_ = A * ease(p) * (1 - ease(pr(t, until - 0.3, 0.3)))
        pill(c, lab, 540, 470, size, bg, col, a=a_, sc=back(p), pad=22, outline=col)

    P("NO RESPONSE", "hook", "ignore", S("grid"), RED, "#450A0A", 32)
    P("A GRID OF WIRES", "grid", "grid", wt("grid", "crossing"), CYAN, DARK)
    P("EVERY CROSSING HOLDS A CHARGE", "grid", "crossing", E("grid") + 0.2, AMBER, DARK, 28)
    P("SKIN CONDUCTS", "finger", "conducts", wt("finger", "pulls"), GREEN, "#052E2B", 32)
    P("CHARGE FLOWS INTO YOUR FINGER", "finger", "pulls", E("finger") + 0.2, AMBER, DARK, 28)
    P("SCANS EVERY CROSSING", "chip", "scans", wt("chip", "dropped"), CYAN, DARK)
    P("CHARGE DROPPED HERE", "chip", "dropped", wt("chip", "tap"), AMBER, DARK)
    P("THAT'S YOUR TAP", "chip", "tap", E("chip") + 0.2, GREEN, "#052E2B", 32)
    P("WOOL & LEATHER DON'T CONDUCT", "gloves", "conduct", wt("gloves", "nothing"), RED, "#450A0A", 28)
    P("NOTHING CHANGES", "gloves", "nothing", E("gloves") + 0.2, RED, "#450A0A", 32)
    P("2010 · SOUTH KOREA", "sausage", "2010", wt("sausage", "tapped"), CYAN, DARK)
    P("SAUSAGE STYLUS", "sausage", "tapped", wt("sausage", "meat"), AMBER, DARK, 32)
    P("MEAT CONDUCTS", "sausage", "meat", wt("sausage", "gloves"), GREEN, "#052E2B", 32)
    P("GLOVES DON'T", "sausage", "gloves", wt("sausage", "don't", end=True) + 0.4, RED, "#450A0A", 32)

    for lid, s, col in (("grid", "THE SENSOR", CYAN), ("finger", "YOUR FINGER", GREEN), ("chip", "THE CHIP", CYAN),
                        ("gloves", "THE PROBLEM", RED)):
        scene_label(c, t, lid, s, col)
    # the last line's label hands the top back to the title for the loop
    a_ = ease(pr(t, S("sausage"), 0.35)) * (1 - ease(pr(t, wt("sausage", "gloves") - 0.3, 0.3)))
    if a_ > 0:
        pill(c, "THE HACK", 540, 200, 38, DARK, AMBER, a=A * a_, sc=0.9 + 0.1 * back(pr(t, S("sausage"), 0.35)), pad=30, outline=AMBER)


def SFX():
    return [(0.05, "tick"), (0.95, "tick"), (wt("hook", "ignore") - 0.2, "warn"),
            (wt("grid", "grid") - 0.3, "rise"), (wt("grid", "crossing") - 0.2, "blip"), (wt("grid", "charge") - 0.1, "ping"),
            (wt("finger", "fingertip") - 0.1, "tick"), (wt("finger", "pulls") - 0.1, "low"),
            (wt("chip", "chip") - 0.2, "pop"), (wt("chip", "scans") - 0.1, "rise"), (wt("chip", "dropped") - 0.2, "blip"),
            (wt("chip", "tap") - 0.15, "success"),
            (wt("gloves", "leather") - 0.2, "tick"), (wt("gloves", "nothing") - 0.2, "warn"),
            (wt("sausage", "2010") - 0.2, "pop"), (wt("sausage", "iphones") - 0.1, "tick"),
            (wt("sausage", "sausages") - 0.1, "success"), (wt("sausage", "gloves") - 0.2, "warn")]
