"""Episode 50: Snow globe snow falls in slow motion. What slows it? (Glycerin makes the water thicker, drag balances the
flake's weight at a lower speed. Twist: Erwin Perzy, Vienna 1900, was trying to make a brighter lamp for surgeons.)"""
import random
from hm.core import *
from hm.props import *
import hm.core as core

DARK = "#0F172A"
GLASS = "#BAE6FD"
WOOD, WOOD_D = "#B45309", "#78350F"
GX, GY, GR = 540, 780, 320        # the hero globe
_r = random.Random(7)
FL = [(_r.uniform(-1, 1), _r.random(), _r.uniform(0.75, 1.3), _r.uniform(0, 6.28), _r.uniform(5, 10)) for _ in range(120)]


def win(t, a0, a1, d=0.3):
    return ease(pr(t, a0 - 0.15, d)) * (1 - ease(pr(t, a1 - 0.15, d)))


def sc_in(t, t0): return back(pr(t, t0 - 0.15, 0.35))


def tag(c, t, s, x, y, col, t0, t1, a, size=38):
    w = win(t, t0 - 0.05, t1)
    if w > 0: pill(c, s, x, y, size, DARK, col, a=a * w, outline=col, pad=22, sc=sc_in(t, t0))


def flake(c, x, y, r, a, rot=0.0, col=WHITE):
    """a big six-armed flake"""
    c.save(); c.translate(x, y); c.rotate(rot); fill(c, col, a); c.set_line_width(max(2, r * 0.11)); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(6):
        c.save(); c.rotate(k * math.pi / 3); c.move_to(0, 0); c.line_to(0, -r)
        for q in (0.45, 0.72):
            c.move_to(0, -r * q); c.line_to(-r * 0.22, -r * (q + 0.2)); c.move_to(0, -r * q); c.line_to(r * 0.22, -r * (q + 0.2))
        c.stroke(); c.restore()
    c.restore()


def tree(c, x, y, s, a):
    c.save(); c.translate(x, y); safe_scale(c, s, s)
    c.rectangle(-11, -30, 22, 32); fill(c, "#92400E", a); c.fill()
    for yy, w in ((-26, 82), (-78, 66), (-128, 48)):
        c.move_to(-w, yy); c.line_to(0, yy - 88); c.line_to(w, yy); c.close_path(); fill(c, "#15803D", a); c.fill()
        c.move_to(-w * 0.45, yy - 48); c.line_to(0, yy - 88); c.line_to(w * 0.45, yy - 48); c.close_path(); fill(c, WHITE, a * 0.9); c.fill()
    c.restore()


def cabin(c, x, y, s, a, t):
    c.save(); c.translate(x, y); safe_scale(c, s, s)
    c.rectangle(-80, -100, 160, 102); fill(c, "#B91C1C", a); c.fill()
    c.rectangle(38, -205, 28, 70); fill(c, "#7F1D1D", a); c.fill()
    c.move_to(-105, -95); c.line_to(0, -190); c.line_to(105, -95); c.close_path(); fill(c, WHITE, a); c.fill()
    glow(c, -38, -52, 70, AMBER, 0.55 * a)
    c.rectangle(-60, -76, 44, 44); fill(c, YEL, a); c.fill()
    c.rectangle(16, -70, 38, 72); fill(c, "#450A0A", a); c.fill()
    c.restore()


def drift(c, t, x, y, R, a, speed=0.13, n=110):
    """endless slow snow inside a globe"""
    for k in range(n):
        u, p, v, ph, r = FL[k]
        f = (p + t * speed * v) % 1
        px = u * 0.9 * R + 16 * math.sin(t * 1.1 + ph); py = lerp(-R, R * 0.72, f)
        if math.hypot(px, py) > R * 0.94: continue
        c.new_sub_path(); c.arc(x + px, y + py, r * R / 320, 0, 2 * math.pi)
        fill(c, WHITE, a * min(1, f * 8, (1 - f) * 9)); c.fill()


def settle(c, tau, x, y, R, a, rate, n=110):
    """snow stirred up at tau = 0, sinking once. rate = globe heights per second."""
    for k in range(n):
        u, p, v, ph, r = FL[k]
        st = ease(pr(tau, 0, 0.35))
        y0 = lerp(0.70, -0.9 + 1.3 * p, st)
        yy = y0 + max(0, tau - 0.35) * rate * v
        floor = 0.73 + 0.10 * (1 - u * u) * ((k * 0.37) % 1 - 1)
        moving = yy < floor
        yy = min(yy, floor)
        half = math.sqrt(max(0.02, 1 - yy * yy)) * 0.92
        px = u * half * R + (10 * math.sin(tau * 2.4 + ph) if moving else 0)
        c.new_sub_path(); c.arc(x + px, y + yy * R, r * R / 300, 0, 2 * math.pi); fill(c, WHITE, a); c.fill()


def globe(c, x, y, R, a, t, inside=None, tint=None, tint_a=0.0, base=1.0, village=1.0):
    """glass ball, water, little village and wooden base; inside() draws the snow, clipped to the glass"""
    if a <= 0: return
    k = R / 320
    glow(c, x, y, R * 1.7, "#38BDF8", 0.16 * a)
    if base > 0:
        c.save(); c.translate(0, (1 - base) * 60)
        by = y + R * 0.80
        c.move_to(x - R * 0.62, by); c.line_to(x + R * 0.62, by); c.line_to(x + R * 0.84, by + R * 0.52); c.line_to(x - R * 0.84, by + R * 0.52); c.close_path()
        fill(c, WOOD, a * base); c.fill()
        rr(c, x - R * 0.9, by + R * 0.46, R * 1.8, R * 0.14, 14 * k); fill(c, WOOD_D, a * base); c.fill()
        rr(c, x - R * 0.36, by + R * 0.23, R * 0.72, R * 0.16, 8 * k); fill(c, YEL, a * base * 0.85); c.fill()
        c.restore()
    c.save(); c.new_path(); c.arc(x, y, R, 0, 2 * math.pi); c.clip()
    g = cairo.LinearGradient(0, y - R, 0, y + R)
    for o, col in ((0, "#0B3A5E"), (1, "#0E5A86")): g.add_color_stop_rgba(o, *hexc(col)[:3], a)
    c.set_source(g); c.paint()
    if tint and tint_a > 0: fill(c, tint, a * tint_a); c.paint()
    # snowy ground
    c.save(); c.translate(x, y + R * 1.12); safe_scale(c, 1.5, 0.62); c.arc(0, 0, R * 0.72, 0, 2 * math.pi); c.restore(); fill(c, "#E2E8F0", a * max(0.0, village)); c.fill()
    if village > 0:
        tree(c, x - 150 * k, y + 232 * k, 0.95 * k, a * village); tree(c, x + 165 * k, y + 236 * k, 0.75 * k, a * village)
        cabin(c, x + 10 * k, y + 238 * k, 0.95 * k, a * village, t)
    if inside: inside()
    c.restore()
    c.new_sub_path(); c.arc(x, y, R, 0, 2 * math.pi); c.set_line_width(9 * k + 2); fill(c, GLASS, a * 0.9); c.stroke()
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(16 * k); fill(c, WHITE, a * 0.45)
    c.new_sub_path(); c.arc(x, y, R * 0.85, math.radians(200), math.radians(242)); c.stroke()
    c.new_sub_path(); c.arc(x, y, R * 0.85, math.radians(250), math.radians(255)); c.stroke()


def hero(c, t, tt, a, base=1.0, village=1.0):
    globe(c, GX, GY, GR, a, t, lambda: drift(c, tt + 20, GX, GY, GR, a), base=base, village=village)


def arrow(c, x, y0, y1, col, a, w=30):
    """vertical arrow from y0 to y1"""
    if a <= 0 or abs(y1 - y0) < 8: return
    d = 1 if y1 > y0 else -1
    h = min(54, abs(y1 - y0) * 0.6)
    fill(c, col, a)
    c.move_to(x - w / 2, y0); c.line_to(x + w / 2, y0); c.line_to(x + w / 2, y1 - d * h); c.line_to(x + w * 1.25, y1 - d * h)
    c.line_to(x, y1); c.line_to(x - w * 1.25, y1 - d * h); c.line_to(x - w / 2, y1 - d * h); c.close_path(); c.fill()


def bottle(c, x, y, rot, a):
    """glycerin bottle, neck at the origin"""
    if a <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot)
    rr(c, -24, 0, 48, 70, 8); fill(c, "#FDE68A", a * 0.55); c.fill()
    rr(c, -88, 58, 176, 290, 34); fill(c, "#FDE68A", a * 0.5); c.fill_preserve(); c.set_line_width(6); fill(c, "#FEF3C7", a); c.stroke()
    rr(c, -88, 140, 176, 110, 0); fill(c, WHITE, a); c.fill()
    text(c, "GLYCERIN", 0, 206, 30, DARK, "black", a=a)
    c.restore()


def bulb(c, x, y, s, a, on):
    c.save(); c.translate(x, y); safe_scale(c, s, s)
    glow(c, 0, 0, 260, AMBER, 0.75 * a * on)
    c.move_to(-34, 92); c.curve_to(-40, 60, -82, 40, -82, -14); c.arc(0, -14, 82, math.pi, 0); c.curve_to(82, 40, 40, 60, 34, 92); c.close_path()
    fill(c, lerp_col("#334155", "#FDE68A", on), a * 0.85); c.fill_preserve(); c.set_line_width(5); fill(c, WHITE, a); c.stroke()
    c.set_line_width(6); c.set_line_join(cairo.LINE_JOIN_ROUND); fill(c, lerp_col("#94A3B8", "#EA580C", on), a)
    c.move_to(-14, 90); c.line_to(-26, 0)
    for k in range(5): c.line_to(-26 + 13 * k, -22 if k % 2 else 4)
    c.line_to(14, 90); c.stroke()
    for k in range(3): rr(c, -36, 92 + 18 * k, 72, 14, 6); fill(c, "#94A3B8", a); c.fill()
    c.restore()


def beam(c, x0, y0, h0, x1, h1, a):
    if a <= 0: return
    g = cairo.LinearGradient(x0, 0, x1, 0); rgb = hexc(AMBER)[:3]
    g.add_color_stop_rgba(0, *rgb, 0.75 * a); g.add_color_stop_rgba(1, *rgb, 0.12 * a)
    c.move_to(x0, y0 - h0); c.line_to(x1, y0 - h1); c.line_to(x1, y0 + h1); c.line_to(x0, y0 + h0); c.close_path(); c.set_source(g); c.fill()


def scalpel(c, x, y, a, lit):
    c.save(); c.translate(x, y); c.rotate(-0.5)
    glow(c, 0, 0, 190, AMBER, 0.55 * a * lit)
    rr(c, -14, 0, 28, 150, 10); fill(c, lerp_col("#475569", "#CBD5E1", lit), a); c.fill()
    c.move_to(-14, 0); c.line_to(-14, -70); c.curve_to(-8, -120, 14, -90, 14, 0); c.close_path(); fill(c, lerp_col("#64748B", WHITE, lit), a); c.fill()
    c.restore()


def teddy(c, x, y, s, a):
    if a <= 0 or s <= 0: return
    c.save(); c.translate(x, y); safe_scale(c, s, s)
    B, B2 = "#D97706", "#FDE68A"
    def ci(px, py, r, col): c.new_sub_path(); c.arc(px, py, r, 0, 2 * math.pi); fill(c, col, a); c.fill()
    for q in (-1, 1): ci(q * 58, -130, 30, B); ci(q * 58, -130, 15, B2); ci(q * 84, 20, 32, B); ci(q * 52, 108, 38, B)
    ci(0, 40, 88, B); ci(0, 50, 52, B2); ci(0, -80, 76, B); ci(0, -58, 32, B2); ci(0, -70, 11, DARK)
    for q in (-1, 1): ci(q * 28, -98, 9, DARK)
    c.restore()


def draw(c, t):
    A = 1 - cta_amount(t); T = core.TOTAL
    ra, sy, dr, la, fl, lp_ = [S(k) for k in ("race", "syrup", "drag", "lamp", "flop", "loop")]

    # ===== hook =====
    a = A * (1 - ease(pr(t, ra - 0.15, 0.3)))
    if a > 0:
        hero(c, t, t, a)
        w = win(t, wt("hook", "slow"), wt("hook", "so"))
        if w > 0:
            for k in range(3):      # slow-motion chevrons
                y = 640 + 90 * k + 18 * math.sin(t * 4)
                for x in (130, 950):
                    c.move_to(x - 40, y); c.line_to(x, y + 34); c.line_to(x + 40, y); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
                    fill(c, CYAN, a * w * (0.35 + 0.65 * (math.sin(t * 5 - k * 1.2) * 0.5 + 0.5))); c.stroke()
        q = win(t, wt("hook", "what's"), ra)
        for x, d in ((130, 0), (950, 0.3)):
            text(c, "?", x, 830 + 14 * math.sin(t * 5 + d * 9), 190 * sc_in(t, wt("hook", "what's") + d) + 1, YEL, "black", a=a * q)

    # ===== race: same flakes, two liquids =====
    a = A * win(t, ra, sy)
    if a > 0:
        t0 = wt("race", "plain")
        for x, rate, lab, col in ((285, 0.95, "PLAIN WATER", RED), (795, 0.17, "SNOW GLOBE", GREEN)):
            wob = 26 * math.sin((t - t0 + 0.35) * 26) * win(t, t0 - 0.2, t0 + 0.35, 0.15)
            globe(c, x + wob, 800, 215, a, t, lambda: settle(c, t - t0 + 0.2, x + wob, 800, 215, a, rate), village=1)
            tag(c, t, lab, x, 500, col, ra + 0.15, sy, A, 36)
        tag(c, t, "ALREADY OVER", 285, 1215, RED, wt("race", "over"), sy, A, 36)
        tag(c, t, "STILL SNOWING", 795, 1215, GREEN, wt("race", "too"), sy, A, 36)

    # ===== glycerin goes in, then vanishes =====
    a = A * win(t, sy, dr)
    if a > 0:
        pour = win(t, wt("syrup", "mix"), wt("syrup", "syrupy"), 0.4)
        mix = ease(pr(t, wt("syrup", "mix"), 1.4)); gone = ease(pr(t, wt("syrup", "liquid"), 0.8))
        gx, gy, gr = 540, 940, 250
        def ins():
            for k in range(7):          # syrup swirls through the water
                if pour * a <= 0 and gone >= 1: break
                c.set_line_width(20); c.set_line_cap(cairo.LINE_CAP_ROUND); fill(c, AMBER, a * mix * (1 - gone) * 0.5)
                for i in range(25):
                    f = i / 24; px = gx + math.sin(f * 5 + t * 1.6 + k) * gr * (0.15 + 0.6 * f * (k + 1) / 7); py = gy - gr + 2 * gr * f * mix
                    (c.line_to if i else c.move_to)(px, py)
                c.stroke()
            drift(c, t + 3, gx, gy, gr, a, 0.13, 60)
        globe(c, gx, gy, gr, a, t, ins, AMBER, 0.30 * mix * (1 - gone))
        if pour > 0:
            rr(c, gx - 12, 560, 24, (gy - gr + 25 - 560) * pour, 12); fill(c, "#FDE68A", a * pour); c.fill()
        ba = ease(pr(t, wt("syrup", "many"), 0.35)); up = 1 - ease(pr(t, wt("syrup", "liquid"), 0.4))
        tilt = eio(pr(t, wt("syrup", "many") + 0.1, 0.5))
        bottle(c, lerp(760, 548, tilt), 575, lerp(0.3, 2.2, tilt), a * ba * up)
        tag(c, t, "THICK + CLEAR", 820, 590, AMBER, wt("syrup", "glycerin"), wt("syrup", "you") - 0.05, A, 40)
        tag(c, t, "NOW IT'S INVISIBLE", 540, 540, CYAN, wt("syrup", "you"), dr, A, 44)

    # ===== forces on one flake =====
    a = A * win(t, dr, la)
    if a > 0:
        thick = ease(pr(t, wt("drag", "thicker"), 0.7))
        push = ease(pr(t, wt("drag", "pushes") - 0.1, 0.8))
        rr(c, 110, 440, 860, 860, 40); fill(c, lerp_col("#0B3A5E", "#1D5C7A", thick), a * 0.9); c.fill_preserve(); c.set_line_width(5); fill(c, GLASS, a * 0.7); c.stroke()
        c.save(); rr(c, 113, 443, 854, 854, 38); c.clip()
        # liquid streaming past: fast at first, slow once it is thick (distance = integral of speed)
        t1 = wt("drag", "thicker"); d = min(t, t1) - dr
        dist = 900 * d + (0 if t < t1 else 900 * 0.35 + 170 * (t - t1) - 900 * 0.35 * math.exp(-(t - t1) / 0.35))
        for k in range(46):
            u, p, v, ph, r = FL[k]
            x = 540 + u * 415; y = 1300 - (p * 900 + dist) % 900
            ln = lerp(80, 22, thick)
            if abs(x - 540) < 130: x += 130 * (1 if x > 540 else -1) * 0.7
            c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND); fill(c, lerp_col(GLASS, AMBER, thick), a * 0.45); c.move_to(x, y); c.line_to(x, y + ln); c.stroke()
        c.restore()
        fy = 850 + 10 * math.sin(t * 2)
        fr = 125
        glow(c, 540, fy, 260, WHITE, 0.25 * a)
        flake(c, 540, fy, fr, a, 0.35 * math.sin(t * 1.4))
        gp = back(pr(t, wt("drag", "gravity"), 0.4))
        arrow(c, 540, fy + 140, fy + 140 + 200 * gp, RED, a, 36)
        arrow(c, 540, fy - 140, fy - 140 - lerp(75, 200, push) * ease(pr(t, wt("drag", "down"), 0.3)), GREEN, a, 36)
        tag(c, t, "GRAVITY", 760, 1120, RED, wt("drag", "gravity"), la, A, 40)
        tag(c, t, "PUSHES BACK", 770, 600, GREEN, wt("drag", "pushes"), la, A, 40)
        tag(c, t, "SLOW DRIFT", 295, 1120, CYAN, wt("drag", "drifts"), la, A, 40)

    # ===== the lamp, 1900 =====
    a = A * win(t, la, lp_) if t < lp_ + 0.3 else 0
    if a > 0:
        toy = win(t, wt("lamp", "toy") - 0.5, wt("lamp", "he") - 0.05)
        intro = 1 - ease(pr(t, wt("lamp", "he") - 0.1, 0.35))
        sc = a * (1 - intro * 0.0)
        y = 830; flop = ease(pr(t, wt("flop", "flopped") - 0.1, 0.35))
        on = ease(pr(t, wt("lamp", "wanted"), 0.4)); lit = on * (1 - 0.8 * flop)
        fade = 1 - 0.88 * toy
        beam(c, 270, y, 50, 400, 130, sc * lit * fade)
        beam(c, 700, y, 130, 920, 75, sc * lit * fade * ease(pr(t, wt("lamp", "brighter"), 0.4)))
        bulb(c, 185, y, 1.05, sc * fade, max(0.12, lit) * (1 if flop < 0.05 or flop > 0.95 else 0.6 + 0.4 * math.sin(t * 60)))
        t2 = wt("flop", "poured") + 0.25
        def ins():
            if t > t2:
                for k in range(80):
                    u, p, v, ph, r = FL[k]
                    tau = t - t2 - p * 1.3
                    if tau < 0: continue
                    yy = min(0.8, -0.95 + 0.42 * v * tau); half = math.sqrt(max(0, 1 - yy * yy)) * 0.9
                    px = u * half * 170 * min(1, 0.15 + tau * 1.1) + 7 * math.sin(tau * 3 + ph)
                    c.new_sub_path(); c.arc(550 + px, y + yy * 170, r * 0.62, 0, 2 * math.pi); fill(c, WHITE, sc); c.fill()
        globe(c, 550, y, 170, sc * fade, t, ins, AMBER, 0.32 * lit, base=0, village=0)
        # stand
        c.set_line_width(14); fill(c, "#94A3B8", sc * fade); c.move_to(550, y + 175); c.line_to(550, y + 290); c.move_to(460, y + 290); c.line_to(640, y + 290); c.stroke()
        c.move_to(185, y + 155); c.line_to(185, y + 290); c.move_to(110, y + 290); c.line_to(260, y + 290); c.stroke()
        scalpel(c, 920, y - 10, sc * fade * ease(pr(t, wt("lamp", "surgeons") - 0.35, 0.3)), lit)
        if toy > 0:
            teddy(c, 540, 830, 1.5 * sc_in(t, wt("lamp", "toy") - 0.4), a * toy)
            cross(c, 540, 840, 330 * pr(t, wt("lamp", "toy"), 0.2), RED, a=a * toy, lw=30)
        tag(c, t, "VIENNA, 1900", 540, 340, YEL, wt("lamp", "vienna"), wt("lamp", "wasn't"), A, 44)
        tag(c, t, "NOT A TOY", 540, 340, RED, wt("lamp", "toy"), wt("lamp", "he"), A, 44)
        tag(c, t, "LAMP", 185, 580, AMBER, wt("lamp", "wanted"), fl, A, 36)
        tag(c, t, "GLOBE OF WATER", 550, 580, CYAN, wt("lamp", "brighter"), fl, A, 36)
        tag(c, t, "SURGEON", 910, 580, WHITE, wt("lamp", "surgeons") - 0.2, wt("flop", "lamp"), A, 36)
        pa = win(t, wt("flop", "poured"), wt("flop", "of") + 0.3)
        if pa > 0:                       # paper scoop of flakes
            c.save(); c.translate(640, 560); c.rotate(-0.55 * ease(pr(t, wt("flop", "poured"), 0.4)))
            c.move_to(-90, -40); c.line_to(100, -70); c.line_to(80, 40); c.line_to(-60, 30); c.close_path(); fill(c, "#D6B98C", sc * pa); c.fill()
            c.restore()
            for k in range(26):
                f = (t * 1.7 + FL[k][1]) % 1
                c.new_sub_path(); c.arc(556 + 16 * FL[k][0], lerp(585, 672, f), 5, 0, 2 * math.pi); fill(c, WHITE, sc * pa); c.fill()
        tag(c, t, "WHITE FLAKES", 540, 340, WHITE, wt("flop", "white"), wt("flop", "lamp") - 0.05, A, 42)
        tag(c, t, "NOT BRIGHTER", 540, 340, RED, wt("flop", "flopped") - 0.1, lp_, A, 44)
        xa = win(t, wt("flop", "flopped"), lp_)
        cross(c, 185, y - 10, 200 * pr(t, wt("flop", "flopped"), 0.2), RED, a=A * xa, lw=24)

    # ===== loop: the ball becomes the snow globe =====
    a = A * ease(pr(t, lp_ - 0.15, 0.4))
    if a > 0:
        b = back(pr(t, wt("loop", "became") - 0.2, 0.5)); v = ease(pr(t, wt("loop", "like") - 0.1, 0.5))
        hero(c, t, t - T, a, base=cl(b, 0, 1.1), village=v)

    # ===== titles =====
    L1, L2 = "SLOW-MOTION SNOW", "WHAT SLOWS IT DOWN?"
    hook_title(c, t, L1, L2, ra)
    b = ease(pr(t, T - 0.75, 0.4))
    if b > 0:
        text(c, L1, 540, 250, 74, WHITE, "black", a=A * b); text(c, L2, 540, 345, 66, YEL, "black", a=A * b)
    for lid, lab, col in (("race", "SAME FLAKES, TWO LIQUIDS", CYAN), ("syrup", "THE SECRET INGREDIENT", AMBER), ("drag", "ONE FLAKE, UP CLOSE", GREEN),
                          ("lamp", "THE ACCIDENT", YEL), ("flop", "THE EXPERIMENT", CYAN)):
        scene_label(c, t, lid, lab, col)
    lb = win(t, lp_ + 0.15, T - 0.75)
    if lb > 0: pill(c, "BUT LOOK INSIDE...", 540, 200, 38, DARK, CYAN, a=A * lb, outline=CYAN, pad=30)


def SFX():
    return [(0.2, "resolve"), (wt("hook", "slow") - 0.1, "blip"), (wt("hook", "what's") - 0.1, "low"),
            (wt("race", "plain") - 0.2, "rise"), (wt("race", "over") - 0.1, "warn"), (wt("race", "too") + 0.1, "ok"),
            (wt("syrup", "mix"), "ping"), (wt("syrup", "glycerin") - 0.1, "pop"), (wt("syrup", "you") - 0.1, "wake"),
            (wt("drag", "gravity") - 0.05, "low"), (wt("drag", "thicker") - 0.1, "blip"), (wt("drag", "pushes") - 0.1, "rise"), (wt("drag", "drifts") - 0.1, "ok"),
            (wt("lamp", "vienna") - 0.1, "pop"), (wt("lamp", "toy"), "warn"), (wt("lamp", "wanted"), "wake"), (wt("lamp", "surgeons") - 0.2, "pop"),
            (wt("flop", "white") - 0.1, "blip"), (wt("flop", "flopped") - 0.1, "warn"),
            (wt("loop", "like") - 0.1, "rise"), (wt("loop", "became") - 0.2, "success")]
