"""Episode 26: Why your brake pedal buzzes on ice (ABS)."""
from hm.core import *
from hm.props import *

DARK = "#0F172A"
ICEC = "#BAE6FD"
ROADC = "#1E293B"
BODY = "#3B82F6"


def topcar(c, x, y, a, steer=0.0, yaw=0.0, wheel_col=("#0B1220",) * 4, s=1.0):
    """Top-down car facing up. steer = front-wheel angle (rad). wheel_col: FL, FR, RL, RR."""
    if a <= 0: return
    c.save(); c.translate(x, y); c.rotate(yaw); safe_scale(c, s, s)
    glow(c, 0, 10, 160, "#000000", 0.4 * a)
    for i, (wx, wy) in enumerate(((-70, -90), (70, -90), (-70, 90), (70, 90))):
        c.save(); c.translate(wx, wy)
        if i < 2: c.rotate(steer)
        rr(c, -16, -30, 32, 60, 8); fill(c, wheel_col[i], a); c.fill()
        c.restore()
    rr(c, -62, -150, 124, 300, 40); fill(c, BODY, a); c.fill()
    rr(c, -48, -70, 96, 60, 14); fill(c, "#0B1220", 0.85 * a); c.fill()       # windshield
    rr(c, -48, 40, 96, 44, 12); fill(c, "#0B1220", 0.7 * a); c.fill()         # rear window
    rr(c, -44, -6, 88, 40, 10); fill(c, "#60A5FA", a); c.fill()               # roof
    for sx in (-1, 1):
        rr(c, sx * 40 - 12, -152, 24, 10, 4); fill(c, "#FEF08A", a); c.fill()
        rr(c, sx * 40 - 12, 142, 24, 10, 4); fill(c, RED, a); c.fill()
    c.restore()


def road(c, a, t, scroll, icy=1.0):
    if a <= 0: return
    c.rectangle(260, 560, 560, 780); fill(c, ROADC, a); c.fill()
    c.rectangle(0, 560, 260, 780); fill(c, "#E2E8F0", 0.85 * a); c.fill()
    c.rectangle(820, 560, 260, 780); fill(c, "#E2E8F0", 0.85 * a); c.fill()
    for k in range(8):
        y = 560 + ((k * 120 + scroll) % 960) - 100
        rr(c, 534, y, 12, 60, 4); fill(c, YEL, 0.8 * a); c.fill()
    if icy > 0:
        for k in range(6):
            y = 560 + ((k * 180 + scroll * 1.0 + 40) % 900) - 60
            x = 300 + (k * 137) % 420
            c.save(); c.translate(x, y); c.scale(1.6, 0.6)
            c.arc(0, 0, 60, 0, 2 * math.pi); c.restore(); c.set_source_rgba(*hexc(ICEC)[:3], 0.35 * a * icy); c.fill()


def pedal(c, x, y, a, t, buzz=0.0, press=0.0):
    if a <= 0: return
    j = 6 * buzz * math.sin(t * 90)
    c.save(); c.translate(x + j, y + 40 * press)
    rr(c, -70, -110, 140, 220, 24); fill(c, "#334155", a); c.fill()
    for k in range(5):
        rr(c, -50, -90 + k * 40, 100, 14, 6); fill(c, "#0B1220", a); c.fill()
    c.restore()
    if buzz > 0:
        c.set_line_width(5); fill(c, YEL, a * buzz)
        for sx in (-1, 1):
            for k in range(3):
                xx = x + sx * (100 + k * 22)
                c.move_to(xx, y - 50); c.line_to(xx + sx * 10, y - 20); c.line_to(xx, y + 10); c.line_to(xx + sx * 10, y + 40); c.stroke()


def tone_wheel(c, x, y, a, t, spin, flag=0.0):
    if a <= 0: return
    r = 170
    c.arc(x, y, r, 0, 2 * math.pi); fill(c, "#0B1220", a); c.fill()
    c.arc(x, y, r - 40, 0, 2 * math.pi); fill(c, "#334155", a); c.fill()
    n = 30
    for k in range(n):
        ang = spin + k * 2 * math.pi / n
        c.save(); c.translate(x + (r - 70) * math.cos(ang), y + (r - 70) * math.sin(ang)); c.rotate(ang)
        c.rectangle(-8, -6, 16, 12); fill(c, "#94A3B8", a); c.fill(); c.restore()
    c.arc(x, y, 40, 0, 2 * math.pi); fill(c, "#64748B", a); c.fill()
    # sensor
    sx, sy = x + r - 40, y - 30
    rr(c, sx, sy - 20, 120, 40, 10); fill(c, CYAN if flag == 0 else lerp_col(CYAN, RED, flag), a); c.fill()
    c.set_line_width(4); fill(c, CYAN, a); c.move_to(sx + 120, sy); c.curve_to(sx + 180, sy, sx + 160, sy - 120, sx + 220, sy - 140); c.stroke()


def speed_graph(c, a, t, p, dip=0.0):
    if a <= 0: return
    ox, oy, w, h = 160, 1300, 760, 220
    c.set_line_width(4); fill(c, MUTED, a); c.move_to(ox, oy - h); c.line_to(ox, oy); c.line_to(ox + w, oy); c.stroke()
    text(c, "CAR", ox + w + 0, oy - h * 0.85 + 0, 22, WHITE, "black", align="right", a=a)
    pts_car, pts_wh = [], []
    for i in range(0, 101):
        u = i / 100
        car_v = 1 - 0.5 * u
        wh_v = car_v - dip * 0.75 * math.exp(-((u - 0.62) / 0.06) ** 2)
        pts_car.append((ox + w * u, oy - h * car_v)); pts_wh.append((ox + w * u, oy - h * wh_v))
    m = max(2, int(101 * p))
    c.set_line_width(5); c.set_dash([10, 8]); fill(c, WHITE, 0.6 * a)
    c.move_to(*pts_car[0]); [c.line_to(*q) for q in pts_car[1:m]]; c.stroke(); c.set_dash([])
    c.set_line_width(7); fill(c, CYAN, a)
    c.move_to(*pts_wh[0]); [c.line_to(*q) for q in pts_wh[1:m]]; c.stroke()
    text(c, "WHEEL", ox + 10, oy - h - 16, 22, CYAN, "black", align="left", a=a)
    if dip > 0 and p > 0.62:
        x, y = pts_wh[62]
        glow(c, x, y, 50, RED, 0.8 * a * dip)
        c.arc(x, y, 12, 0, 2 * math.pi); fill(c, RED, a * dip); c.fill()


def pressure_graph(c, a, t, p):
    if a <= 0: return
    ox, oy, w, h = 140, 1230, 800, 520
    rr(c, ox - 20, oy - h - 40, w + 40, h + 90, 24); fill(c, "#0B1220", a); c.fill()
    c.set_line_width(4); fill(c, MUTED, a); c.move_to(ox, oy - h); c.line_to(ox, oy); c.line_to(ox + w, oy); c.stroke()
    text(c, "BRAKE PRESSURE", ox + 10, oy - h - 6, 24, MUTED, "black", align="left", a=a)
    text(c, "1 SECOND →", ox + w, oy + 40, 24, MUTED, "black", align="right", a=a)
    m = int(300 * p)
    c.set_line_width(6); fill(c, RED, a)
    c.move_to(ox, oy)
    for i in range(1, m + 1):
        u = i / 300
        cyc = (u * 15) % 1
        v = 0.85 * (1 - math.exp(-cyc * 8)) if cyc < 0.6 else 0.85 * (1 - math.exp(-0.6 * 8)) * math.exp(-(cyc - 0.6) * 10) + 0.15
        c.line_to(ox + w * u, oy - h * min(v, 0.88) * 0.9)
    c.stroke()


def draw(c, t):
    A = 1 - cta_amount(t)
    hook_title(c, t, "WHY YOUR BRAKE PEDAL", "BUZZES ON ICE", S("lock"))

    hk_a = A * ease(pr(t, 0.05, 0.5)) * (1 - ease(pr(t, S("lock") - 0.2, 0.4)))
    lk_a = A * ease(pr(t, S("lock") - 0.1, 0.5)) * (1 - ease(pr(t, S("sensors") - 0.2, 0.4)))
    sn_a = A * ease(pr(t, S("sensors") - 0.1, 0.5)) * (1 - ease(pr(t, S("pulse") - 0.2, 0.4)))
    pu_a = A * ease(pr(t, S("pulse") - 0.1, 0.5)) * (1 - ease(pr(t, S("steer") - 0.2, 0.4)))
    st_a = A * ease(pr(t, S("steer") - 0.1, 0.5)) * (1 - ease(pr(t, S("tip") - 0.2, 0.4)))
    tp_a = A * ease(pr(t, S("tip") - 0.1, 0.5))

    if hk_a > 0:
        speed = 1 - 0.85 * ease(pr(t, wt("hook", "slam") - 0.2, 3.0))
        c.save(); c.rectangle(0, 560, 1080, 780); c.clip()
        road(c, hk_a, t, t * 520 * speed)
        topcar(c, 540, 1060, hk_a)
        c.restore()
        bz = ease(pr(t, wt("hook", "buzzing") - 0.3, 0.3))
        pedal(c, 880, 720, hk_a * bz, t, buzz=bz, press=1.0)
        ab = pr(t, wt("hook", "anti") - 0.3, 0.4)
        pill(c, "ANTI-LOCK BRAKES (ABS)", 540, 470, 30, DARK, YEL, a=hk_a * ease(ab), sc=back(ab), pad=22, outline=YEL)

    if lk_a > 0:
        c.save(); c.rectangle(0, 560, 1080, 780); c.clip()
        road(c, lk_a, t, 0)
        u = eio(pr(t, S("lock") - 0.1, 5.5))
        cy = lerp(1250, 820, u)
        # skid marks
        c.set_line_width(14); fill(c, "#0B1220", 0.7 * lk_a)
        for sx in (-70, 70):
            c.move_to(540 + sx, 1330); c.line_to(540 + sx, cy + 90); c.stroke()
        st = ease(pr(t, wt("lock", "steer") - 0.8, 0.4))
        topcar(c, 540, cy, lk_a, steer=-0.45 * st, wheel_col=(RED, RED, RED, RED))
        if st > 0:
            c.set_line_width(6); c.set_dash([14, 10]); fill(c, GREEN, 0.6 * lk_a * st)
            c.move_to(500, cy - 160); c.curve_to(480, cy - 210, 420, cy - 230, 360, cy - 240); c.stroke(); c.set_dash([])
            cross(c, 360, cy - 225, 30, RED, a=lk_a * st)
        c.restore()
        lp = pr(t, wt("lock", "locks") - 0.2, 0.4) * (1 - ease(pr(t, wt("lock", "grips") - 0.3, 0.3)))
        pill(c, "LOCKED WHEELS SKID", 540, 470, 30, "#450A0A", RED, a=lk_a * ease(lp), sc=back(lp), pad=22, outline=RED)
        gp = pr(t, wt("lock", "grips") - 0.2, 0.4) * (1 - ease(pr(t, wt("lock", "sliding") - 0.3, 0.3)))
        pill(c, "LESS GRIP THAN ROLLING", 540, 470, 30, "#450A0A", RED, a=lk_a * ease(gp), sc=back(gp), pad=22, outline=RED)
        sp = pr(t, wt("lock", "sliding") - 0.2, 0.4)
        pill(c, "AND YOU CAN'T STEER", 540, 470, 30, "#450A0A", RED, a=lk_a * ease(sp), sc=back(sp), pad=22, outline=RED)

    if sn_a > 0:
        dip = ease(pr(t, wt("sensors", "suspiciously") - 0.4, 0.5))
        spin_rate = 6 * (1 - 0.8 * dip * (1 - ease(pr(t, wt("sensors", "lock") - 0.2, 0.4))))
        tone_wheel(c, 440, 860, sn_a, t, t * spin_rate, flag=dip)
        speed_graph(c, sn_a, t, eio(pr(t, wt("sensors", "computer") - 0.3, 2.6)), dip=dip)
        ss = pr(t, wt("sensors", "sensor") - 0.3, 0.4) * (1 - ease(pr(t, wt("sensors", "computer") - 0.3, 0.3)))
        pill(c, "A SPEED SENSOR ON EVERY WHEEL", 540, 470, 28, DARK, CYAN, a=sn_a * ease(ss), sc=back(ss), pad=22, outline=CYAN)
        wf = pr(t, wt("sensors", "computer") - 0.2, 0.4) * (1 - ease(pr(t, wt("sensors", "sign") - 0.3, 0.3)))
        pill(c, "WATCHING FOR A SUDDEN SLOWDOWN", 540, 470, 28, DARK, WHITE, a=sn_a * ease(wf), sc=back(wf), pad=22, outline=MUTED)
        lk = pr(t, wt("sensors", "sign") - 0.2, 0.4)
        pill(c, "ABOUT TO LOCK!", 540, 470, 32, "#450A0A", RED, a=sn_a * ease(lk), sc=back(lk), pad=22, outline=RED)

    if pu_a > 0:
        pressure_graph(c, pu_a, t, eio(pr(t, wt("pulse", "release") - 0.3, 3.2)))
        rl = pr(t, wt("pulse", "release") - 0.2, 0.4) * (1 - ease(pr(t, wt("pulse", "fifteen") - 0.3, 0.3)))
        pill(c, "RELEASE · REAPPLY · REPEAT", 540, 470, 30, DARK, RED, a=pu_a * ease(rl), sc=back(rl), pad=22, outline=RED)
        ft = pr(t, wt("pulse", "fifteen") - 0.2, 0.4)
        pill(c, "UP TO 15 TIMES A SECOND", 540, 470, 32, DARK, YEL, a=pu_a * ease(ft), sc=back(ft), pad=22, outline=YEL)

    if st_a > 0:
        c.save(); c.rectangle(0, 560, 1080, 780); c.clip()
        road(c, st_a, t, 0)
        u = eio(pr(t, S("steer") - 0.1, 4.2))
        # obstacle (mid-path)
        c.move_to(540, 910); c.line_to(510, 980); c.line_to(570, 980); c.close_path(); fill(c, "#F97316", st_a); c.fill()
        rr(c, 500, 976, 80, 14, 4); fill(c, "#F97316", st_a); c.fill()
        x = 540 - 170 * math.sin(math.pi * min(1.0, u * 1.05)) if u < 0.95 else 540 - 170 * math.sin(math.pi * 0.9975)
        x = 540 - 190 * math.sin(math.pi * u)
        y = lerp(1300, 600, u)
        yaw = -0.5 * math.cos(math.pi * u)
        topcar(c, x, y, st_a, steer=-0.35 * math.cos(math.pi * u), yaw=yaw * 0.6, wheel_col=(GREEN,) * 4)
        c.restore()
        gr = pr(t, wt("steer", "rolling") - 0.3, 0.4)
        pill(c, "WHEELS KEEP ROLLING", 540, 470, 30, "#052E2B", GREEN, a=st_a * ease(gr) * (1 - ease(pr(t, wt("steer", "steer") - 0.3, 0.3))), sc=back(gr), pad=22, outline=GREEN)
        sp = pr(t, wt("steer", "steer") - 0.2, 0.4)
        pill(c, "YOU CAN STILL STEER", 540, 470, 30, "#052E2B", GREEN, a=st_a * ease(sp), sc=back(sp), pad=22, outline=GREEN)

    if tp_a > 0:
        pd = ease(pr(t, wt("tip", "press") - 0.3, 0.3))
        pedal(c, 540, 900, tp_a, t, buzz=pd, press=pd)
        dp = pr(t, wt("tip", "pump") - 0.3, 0.4)
        pill(c, "DON'T PUMP THE BRAKES", 540, 470, 30, "#450A0A", RED, a=tp_a * ease(dp) * (1 - ease(pr(t, wt("tip", "press") - 0.3, 0.3))), sc=back(dp), pad=22, outline=RED)
        for k, (lab, w) in enumerate((("PRESS HARD", "press"), ("HOLD IT", "hold"), ("STEER", "steer"))):
            q = pr(t, wt("tip", w) - 0.2, 0.4)
            pill(c, lab, 540, 1130 + k * 72, 30, "#052E2B", GREEN, a=tp_a * ease(q), sc=back(q), pad=20, outline=GREEN)

    for lid, s, col in (("lock", "THE PROBLEM", RED), ("sensors", "THE SENSORS", CYAN), ("pulse", "THE PULSE", YEL),
                        ("steer", "THE PAYOFF", GREEN), ("tip", "THE TIP", GREEN)):
        scene_label(c, t, lid, s, col)


def SFX():
    return [(wt("hook", "slam") - 0.2, "rumble"), (wt("hook", "buzzing") - 0.3, "warn"), (wt("hook", "anti") - 0.3, "pop"),
            (wt("lock", "locks") - 0.2, "low"), (wt("lock", "steer") - 0.8, "warn"),
            (wt("sensors", "sensor") - 0.3, "ping"), (wt("sensors", "suspiciously") - 0.4, "low"), (wt("sensors", "sign") - 0.2, "warn"),
            (wt("pulse", "release") - 0.3, "tick"), (wt("pulse", "fifteen") - 0.2, "pop"),
            (wt("steer", "steer") - 0.2, "success"), (wt("tip", "pump") - 0.3, "warn"), (wt("tip", "press") - 0.3, "ok")]
