"""Episode 52: Why do windshields have black dots round the edge? (The black frit band shades the urethane glue from the sun;
the shrinking dots soften the jump in temperature. Twist: many passenger airbags brace against the glued-in glass.)"""
import random
from hm.core import *
from hm.props import *
import hm.core as core

DARK = "#0F172A"
INK = "#05070D"
GLUE = "#F59E0B"
GLASS = "#BAE6FD"
_r = random.Random(4)
RN = [(_r.random(), _r.random(), _r.random()) for _ in range(80)]
BAND = 62                       # width of the solid black band


def win(t, a0, a1, d=0.3):
    return ease(pr(t, a0 - 0.15, d)) * (1 - ease(pr(t, a1 - 0.15, d)))


def sc_in(t, t0): return back(pr(t, t0 - 0.15, 0.35))


def tag(c, t, s, x, y, col, t0, t1, a, size=38):
    w = win(t, t0 - 0.05, t1)
    if w > 0: pill(c, s, x, y, size, DARK, col, a=a * w, outline=col, pad=22, sc=sc_in(t, t0))


def ci(c, x, y, r, col, a=1.0):
    if r <= 0: return
    c.new_sub_path(); c.arc(x, y, r, 0, 2 * math.pi); fill(c, col, a); c.fill()


# ---------- the windshield outline, sampled clockwise ----------
def _outline(step):
    V = [(200, 465), (880, 465), (1015, 1235), (65, 1235)]; R = 105; pts = []
    for i in range(4):
        p0, p, p1 = V[i - 1], V[i], V[(i + 1) % 4]
        def toward(q):
            d = math.hypot(q[0] - p[0], q[1] - p[1]); return (p[0] + (q[0] - p[0]) * R / d, p[1] + (q[1] - p[1]) * R / d)
        a, b = toward(p0), toward(p1)
        pts += [((1 - f) ** 2 * a[0] + 2 * f * (1 - f) * p[0] + f * f * b[0], (1 - f) ** 2 * a[1] + 2 * f * (1 - f) * p[1] + f * f * b[1]) for f in [k / 24 for k in range(25)]]
    out = []; n = len(pts)                # resample evenly
    seg = [math.dist(pts[i], pts[(i + 1) % n]) for i in range(n)]; tot = sum(seg); N = round(tot / step); i = 0; acc = 0
    for k in range(N):
        s = tot * k / N
        while acc + seg[i] < s: acc += seg[i]; i += 1
        out.append(lp(pts[i], pts[(i + 1) % n], (s - acc) / seg[i] if seg[i] else 0))
    return out


def inset(pts, d):
    out = []; n = len(pts)
    for i in range(n):
        a, b = pts[i - 1], pts[(i + 1) % n]; L_ = math.dist(a, b)
        out.append((pts[i][0] - (b[1] - a[1]) / L_ * d, pts[i][1] + (b[0] - a[0]) / L_ * d))
    return out


EDGE = _outline(10)
_D = _outline(34)
ROWS = [(BAND + 4, 14.5), (BAND + 30, 11.5), (BAND + 54, 8.5), (BAND + 75, 5.5), (BAND + 92, 3.2)]
DOTS = []
for j, (d, r) in enumerate(ROWS):
    q = inset(_D, d)
    if j % 2: q = [lp(q[i], q[(i + 1) % len(q)], 0.5) for i in range(len(q))]
    keep = []                       # tight corners fold the inset over itself: drop strays and crowding
    for p in q:
        if min(math.dist(p, e) for e in EDGE) > d - 3 and all(math.dist(p, k) > 25 for k in keep): keep.append(p)
    DOTS.append((keep, r))
BEAD = inset(EDGE, 32)


def poly(c, pts, close=True):
    c.new_path()
    for p in pts: c.line_to(*p)
    if close: c.close_path()


def road(c, tt):
    """the view outside, driving forward"""
    g = cairo.LinearGradient(0, 460, 0, 860); g.add_color_stop_rgb(0, *hexc("#38BDF8")[:3]); g.add_color_stop_rgb(1, *hexc("#E0F2FE")[:3])
    c.set_source(g); c.rectangle(0, 400, 1080, 900); c.fill()
    glow(c, 760, 640, 190, "#FEF08A", 0.9); ci(c, 760, 640, 48, "#FEF9C3")
    for x, y, r in ((180, 880, 190), (430, 905, 170), (690, 900, 180), (930, 885, 200)): ci(c, x, y + 40, r, "#4ADE80" if x % 20 else "#34D399")
    c.rectangle(0, 850, 1080, 500); fill(c, "#22C55E"); c.fill()
    poly(c, [(520, 850), (560, 850), (1010, 1300), (70, 1300)]); fill(c, "#475569"); c.fill()
    for k in range(7):                       # centre dashes and roadside trees rush by
        z = 1 - ((k / 7 + tt * 0.5) % 1); y = 850 + 26 / (z + 0.055); y2 = 850 + 26 / (z + 0.1); w = (y - 850) * 0.045
        poly(c, [(540 - w, y), (540 + w, y), (540 + w * .6, y2), (540 - w * .6, y2)]); fill(c, YEL); c.fill()
    for k in range(6):
        z = 1 - ((k / 6 + tt * 0.5) % 1); d = 26 / (z + 0.055)
        for q in (-1, 1):
            x = 540 + q * (30 + d * 1.55); y = 850 + d; s = d / 150
            c.rectangle(x - 9 * s, y - 60 * s, 18 * s, 60 * s); fill(c, "#92400E"); c.fill()
            ci(c, x, y - 105 * s, 62 * s, "#15803D")


def shield(c, tt, a=1.0, band=1.0, bead=0.0, dots=1.0, glow_a=0.0):
    """view from the driver's seat. band = opacity of the black, bead = how much of the glue line is drawn (0..1)"""
    if a <= 0: return
    c.push_group()
    poly(c, inset(EDGE, -34)); fill(c, "#64748B"); c.fill()                 # pillars / roof trim
    c.save(); poly(c, EDGE); c.clip(); road(c, tt)
    # mirror
    c.rectangle(532, 460, 16, 130); fill(c, "#1E293B"); c.fill(); rr(c, 425, 570, 230, 84, 34); fill(c, "#1E293B"); c.fill()
    rr(c, 439, 583, 202, 58, 24); fill(c, "#94A3B8"); c.fill()
    if band > 0:
        poly(c, EDGE); c.set_line_width(BAND * 2); fill(c, INK, band); c.stroke()
        for j, (q, r) in enumerate(DOTS):
            rr_ = r * back(cl(dots * 2.2 - j * 0.24))
            for x, y in q: ci(c, x, y, rr_, INK, band)
    c.restore()
    if bead > 0:
        n = max(2, int(len(BEAD) * cl(bead)))
        for w, col, al in ((60, GLUE, 0.25 + 0.3 * glow_a), (30, GLUE, 1), (9, "#FDE68A", 0.9)):
            poly(c, BEAD[:n], bead >= 1); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); fill(c, col, al); c.stroke()
    poly(c, EDGE); c.set_line_width(5); fill(c, "#CBD5E1"); c.stroke()
    # steering wheel, low in front of the driver
    c.save(); poly(c, inset(EDGE, -34)); c.clip()
    c.new_sub_path(); c.arc(300, 1370, 190, 0, 2 * math.pi); c.set_line_width(34); fill(c, "#1E293B"); c.stroke_preserve(); c.set_line_width(6); fill(c, "#64748B"); c.stroke()
    c.restore()
    c.pop_group_to_source(); c.paint_with_alpha(a)


def lens(c, tt, x, y, R, z, a):
    """magnifier over the dots"""
    if a <= 0: return
    c.save(); c.translate(x, y); c.rotate(0.75); rr(c, R - 4, -22, 190, 44, 20); fill(c, "#B45309", a); c.fill(); c.restore()
    c.save(); c.new_path(); c.arc(x, y, R, 0, 2 * math.pi); c.clip()
    c.translate(x, y); c.scale(z, z); c.translate(-x, -y); shield(c, tt, a); c.restore()
    c.new_sub_path(); c.arc(x, y, R, 0, 2 * math.pi); c.set_line_width(20); fill(c, YEL, a); c.stroke()
    c.new_sub_path(); c.arc(x, y, R - 24, math.radians(200), math.radians(250)); c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND); fill(c, WHITE, 0.6 * a); c.stroke()


def sun(c, x, y, r, t, a):
    glow(c, x, y, r * 3, AMBER, 0.6 * a)
    for k in range(12):
        q = k * math.pi / 6 + t * 0.6
        c.move_to(x + r * 1.25 * math.cos(q), y + r * 1.25 * math.sin(q)); c.line_to(x + r * 1.6 * math.cos(q), y + r * 1.6 * math.sin(q))
        c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND); fill(c, YEL, a); c.stroke()
    ci(c, x, y, r, YEL, a)


def ray(c, x0, y0, x1, y1, t, a, k):
    """a run of short dashes flowing from 0 to 1"""
    d = math.dist((x0, y0), (x1, y1)); n = int(d / 62) + 1
    c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        f = ((i + (t * 4.5 + k * 0.37) % 1) * 62) / d
        if f > 1: continue
        p, q = lp((x0, y0), (x1, y1), f), lp((x0, y0), (x1, y1), min(1, f + 32 / d)); c.move_to(*p); c.line_to(*q); fill(c, YEL, a); c.stroke()


def pane(c, t, a, heat, warp, frac):
    """close-up of the glass: black on the left, clear on the right. frac 0 = hard edge, 1 = dots"""
    x0, y0, w, h, m = 90, 470, 900, 790, 440
    c.push_group()
    c.save(); rr(c, x0, y0, w, h, 40); c.clip()
    g = cairo.LinearGradient(0, y0, 0, y0 + h); g.add_color_stop_rgb(0, *hexc("#7DD3FC")[:3]); g.add_color_stop_rgb(1, *hexc("#E0F2FE")[:3]); c.set_source(g); c.paint()
    def bend(x, y): return (x + warp * 62 * math.exp(-max(0, x - m) / 150) * math.sin(y / 62 + t * 2.4), y + warp * 46 * math.exp(-max(0, x - m) / 150) * math.sin(x / 40 + t * 2))
    # a building seen through the glass, so bending is obvious
    P = lambda pts: poly(c, [bend(*p) for p in pts])
    def box(x, y, bw, bh): return [(x + bw * i / 12, y) for i in range(13)] + [(x + bw, y + bh * i / 24) for i in range(25)] + [(x + bw - bw * i / 12, y + bh) for i in range(13)] + [(x, y + bh - bh * i / 24) for i in range(25)]
    P(box(395, 640, 420, 640)); fill(c, "#F97316"); c.fill()
    for i in range(4):
        for j in range(5): P(box(425 + i * 98, 675 + j * 118, 66, 80)); fill(c, "#FEF3C7"); c.fill()
    P(box(840, 860, 240, 420)); fill(c, "#A78BFA"); c.fill()
    for i in range(2):
        for j in range(3): P(box(862 + i * 72, 890 + j * 118, 48, 74)); fill(c, "#EDE9FE"); c.fill()
    c.rectangle(x0, y0, m - x0, h); fill(c, INK); c.fill()
    if frac > 0:
        for j in range(7):
            r = (31 - j * 4.1) * back(cl(frac * 2.6 - j * 0.27)); x = m + 6 + j * 47
            for i in range(-1, 15): ci(c, x, y0 + 20 + i * 58 + (29 if j % 2 else 0), r, INK)
    # heat: hard step, or a soft fade across the dots
    q = heat * (0.85 + 0.15 * math.sin(t * 5))
    e = lerp(6, 380, ease(cl(frac)))
    g = cairo.LinearGradient(x0, 0, m + e, 0); R_ = hexc("#EF4444")[:3]; s = (m - x0) / (m + e - x0)
    g.add_color_stop_rgba(0, *R_, 0.55 * q); g.add_color_stop_rgba(s * 0.93, *R_, 0.52 * q); g.add_color_stop_rgba(1, *R_, 0); c.set_source(g); c.rectangle(x0, y0, w, h); c.fill()
    for k in range(5):                      # heat squiggles rising
        yy = 1230 - ((t * 0.45 + k / 5) % 1) * 720; xx = 140 + 62 * k
        c.move_to(xx, yy)
        for i in range(1, 13): c.line_to(xx + 14 * math.sin(i * 1.05 + t * 5), yy - i * 9)
        c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND); fill(c, "#FED7AA", 0.85 * heat); c.stroke()
    c.restore()
    rr(c, x0, y0, w, h, 40); c.set_line_width(7); fill(c, GLASS); c.stroke()
    c.pop_group_to_source(); c.paint_with_alpha(a)


def arrow(c, x0, y0, x1, y1, col, a, p=1.0, w=26):
    if a <= 0 or p <= 0.05: return
    d = math.dist((x0, y0), (x1, y1)) * p; h = min(50, d * 0.6)
    c.save(); c.translate(x0, y0); c.rotate(math.atan2(y1 - y0, x1 - x0))
    poly(c, [(0, -w / 2), (d - h, -w / 2), (d - h, -w * 1.2), (d, 0), (d - h, w * 1.2), (d - h, w / 2), (0, w / 2)]); fill(c, col, a); c.fill(); c.restore()


GA, GB = (190, 1040), (560, 560)            # side view: bottom and top of the slanted glass


def cabin(c, t, a, bag, hit, spot):
    c.push_group()
    c.save(); rr(c, 60, 440, 960, 850, 44); c.clip(); fill(c, "#0B2A45"); c.paint()
    # interior
    poly(c, [GA, GB, (1100, 530), (1100, 1300), (190, 1300)]); fill(c, "#1E3A5F"); c.fill()
    # roof and hood
    poly(c, [(545, 525), (1100, 490), (1100, 560), (570, 580)]); fill(c, "#DC2626"); c.fill()
    poly(c, [(0, 1090), (195, 1030), (235, 1075), (235, 1300), (0, 1300)]); fill(c, "#DC2626"); c.fill()
    # dashboard
    c.move_to(205, 1075); c.curve_to(300, 1020, 400, 1030, 440, 1080); c.line_to(455, 1300); c.line_to(205, 1300); c.close_path(); fill(c, "#334155"); c.fill()
    # seat
    c.save(); c.translate(915, 1270); c.rotate(0.10); rr(c, -45, -430, 120, 460, 46); fill(c, "#475569"); c.fill(); rr(c, -30, -545, 90, 120, 34); c.fill(); c.restore()
    rr(c, 640, 1215, 330, 110, 40); fill(c, "#475569"); c.fill()
    # crash-test dummy
    lean = -14 * math.sin(cl(hit) * math.pi)
    rr(c, 780 + lean * 0.6, 930, 130, 310, 56); fill(c, "#EAB308"); c.fill()
    c.set_line_width(56); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); fill(c, "#CA8A04"); c.move_to(840, 1210); c.line_to(640, 1195); c.line_to(600, 1330); c.stroke()
    hx, hy = 828 + lean, 850; ci(c, hx, hy, 76, "#FACC15")
    ci(c, hx + 8, hy, 36, INK)
    for q in (0, math.pi): c.move_to(hx + 8, hy); c.arc(hx + 8, hy, 34, q, q + math.pi / 2); c.close_path(); fill(c, WHITE); c.fill()
    # airbag: out of the dash, up the glass, back at the passenger
    if bag > 0:
        b = back(bag); ox, oy = 370, 1045
        c.save(); poly(c, [(GA[0] + 14, GA[1] + 10), (GB[0] + 14, GB[1] + 10), (1020, 560), (1020, 1300), (190, 1300)]); c.clip(); c.translate(ox, oy); safe_scale(c, b, b)
        c.move_to(-35, 0); c.curve_to(-120, -90, -60, -190, 50, -315); c.curve_to(130, -385, 330, -340, 372, -230); c.curve_to(400, -110, 330, 10, 200, 25); c.curve_to(120, 34, 60, 20, 35, 0); c.close_path()
        fill(c, "#F1F5F9"); c.fill_preserve(); c.set_line_width(7); fill(c, "#94A3B8"); c.stroke()
        c.move_to(20, -30); c.curve_to(70, -120, 130, -210, 250, -285); c.move_to(60, -20); c.curve_to(150, -60, 240, -110, 320, -150); c.set_line_width(5); fill(c, "#CBD5E1"); c.stroke(); c.restore()
    # glass with its black band at both ends, and the glue
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for w, col in ((30, "#E0F2FE"), (18, "#7DD3FC")): c.set_line_width(w); c.move_to(*GA); c.line_to(*GB); fill(c, col); c.stroke()
    for p, q in ((GA, GB), (GB, GA)):
        e = lp(p, q, 0.13); c.move_to(*p); c.line_to(*e); c.set_line_width(18); fill(c, INK); c.stroke()
        m = lp(p, q, 0.05); nx, ny = 0.79, 0.61
        glow(c, m[0] + nx * 26, m[1] + ny * 26, 110, GLUE, 0.9 * spot * (0.75 + 0.25 * math.sin(t * 8))); ci(c, m[0] + nx * 26, m[1] + ny * 26, 22, GLUE)
    c.restore()
    rr(c, 60, 440, 960, 850, 44); c.set_line_width(5); fill(c, GLASS, 0.6); c.stroke()
    c.pop_group_to_source(); c.paint_with_alpha(a)


def lens_pos(tt): return 235 + 45 * math.sin(tt * 1.1), 1010 + 85 * math.sin(tt * 1.6)


def draw(c, t):
    A = 1 - cta_amount(t); T = core.TOTAL
    gl, su, he, do, ba, lo = [S(k) for k in ("glue", "sun", "heat", "dots", "bag", "loop")]

    # ===== hook + glue: driver's view, then the band turns see-through =====
    a = A * (1 - ease(pr(t, su - 0.15, 0.3)))
    if a > 0:
        x = ease(pr(t, wt("glue", "behind"), 0.5))
        bead = pr(t, wt("glue", "band") - 0.1, 1.1)
        shield(c, t, a, lerp(1, 0.30, x), bead, 1, math.sin(t * 6) * 0.5 + 0.5)
        lens(c, t, *lens_pos(t), 165, 2.1, a * (1 - ease(pr(t, gl - 0.1, 0.3))))
        q = win(t, wt("hook", "what"), gl)
        for px, d in ((480, 0), (650, 0.15), (820, 0.3)):
            text(c, "?", px, 960 + 14 * math.sin(t * 5 + d * 9), 190 * sc_in(t, wt("hook", "what") + d) + 1, YEL, "black", a=a * q, stroke=22)
        tag(c, t, "GLUE", 540, 800, GLUE, wt("glue", "glue"), su, A, 72)
        h = win(t, wt("glue", "holding"), su); p = eout(pr(t, wt("glue", "holding"), 0.35)); s = 10 * math.sin(t * 9)
        arrow(c, 330 + s, 960, 190 + s, 960, GLUE, a * h, p, 34); arrow(c, 750 - s, 960, 890 - s, 960, GLUE, a * h, p, 34)
        tag(c, t, "HOLDS THE GLASS IN", 540, 960, WHITE, wt("glue", "holding"), su, A, 34)

    # ===== sun: cut through the edge =====
    a = A * win(t, su, he)
    if a > 0:
        sun(c, 230, 520, 78, t, a)
        gy = 850; on = eio(pr(t, wt("sun", "band") - 0.3, 0.45)); hurt = ease(pr(t, wt("sun", "breaks"), 0.7)) * (1 - 0.0 * on)
        heal = ease(pr(t, wt("sun", "is"), 0.5)); bad = hurt * (1 - heal)
        # metal body, glue, band, glass
        rr(c, 110, gy + 270, 560, 90, 20); fill(c, "#DC2626", a); c.fill()
        c.save(); jit = 3 * math.sin(t * 50) * bad; c.translate(jit, 0)
        c.move_to(230, gy + 74); c.curve_to(200, gy + 170, 180, gy + 220, 190, gy + 272); c.line_to(530, gy + 272); c.curve_to(540, gy + 220, 520, gy + 170, 490, gy + 74); c.close_path()
        fill(c, lerp_col(GLUE, "#8B7355", bad), a); c.fill()
        if bad > 0:
            c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND); fill(c, INK, a * bad)
            for k, xx in enumerate((262, 330, 400, 462)):
                c.move_to(xx, gy + 80); 
                for i in range(1, 6): c.line_to(xx + (16 if i % 2 else -14), gy + 80 + 34 * i * hurt)
                c.stroke()
        c.restore()
        rr(c, 110, gy, 860, 56, 14); fill(c, GLASS, a * 0.75); c.fill()
        c.save(); c.rectangle(110, gy + 50, 480 * on, 30); c.clip(); rr(c, 110, gy + 54, 470, 24, 6); fill(c, INK, a); c.fill_preserve(); c.set_line_width(3); fill(c, "#64748B", a); c.stroke(); c.restore()
        if on > 0.05 and on < 1: ci(c, 110 + 470 * on, gy + 66, 16, CYAN, a)
        for k in range(5):
            x0 = 290 + 22 * k; x1 = 225 + 68 * k
            stop = gy + 50 if on * 480 + 110 > x1 else gy + 130
            ray(c, x0, 625 - 12 * k, x1, stop, t, a, k)
            if stop < gy + 60: glow(c, x1, gy + 50, 46, YEL, 0.7 * a)
        for k in range(3): ray(c, 330 + 40 * k, 560 - 14 * k, 775 + 80 * k, gy + 250, t, a * 0.8, k)
        tag(c, t, "GLASS", 850, gy - 60, CYAN, su + 0.1, he, A, 36)
        tag(c, t, "GLUE", 620, gy + 205, GLUE, wt("sun", "glue") - 0.3, he, A, 40)
        tag(c, t, "BREAKING DOWN", 380, gy + 415, RED, wt("sun", "breaks"), wt("sun", "so"), A, 40)
        tag(c, t, "BLACK BAND = SUNSCREEN", 540, gy + 415, GREEN, wt("sun", "sunscreen"), he, A, 44)
        if t > wt("sun", "sunscreen"): check(c, 360, gy + 175, 90, WHITE, a, 18, pr(t, wt("sun", "sunscreen"), 0.3))

    # ===== heat, then dots: same close-up =====
    a = A * win(t, he, ba)
    if a > 0:
        fr = pr(t, wt("dots", "dots") - 0.1, 1.2)
        warp = eout(pr(t, wt("heat", "warp") - 0.15, 0.4)) * (1 - ease(pr(t, wt("dots", "dots"), 0.9)))
        pane(c, t, a, ease(pr(t, wt("heat", "black"), 0.7)), warp, fr)
        tag(c, t, "BLACK: HOT", 262, 540, RED, wt("heat", "heats") - 0.1, do, A, 36)
        tag(c, t, "CLEAR: COOLER", 780, 540, CYAN, wt("heat", "clear") - 0.1, do, A, 36)
        tag(c, t, "WARPED VIEW", 700, 1190, RED, wt("heat", "warp"), do, A, 44)
        s = win(t, wt("dots", "shrink"), wt("dots", "fading") - 0.05)
        if s > 0: arrow(c, 450, 545, 850, 545, AMBER, a * s, eout(pr(t, wt("dots", "shrink"), 0.6)), 32)
        tag(c, t, "HOT", 230, 540, RED, wt("dots", "fading"), ba, A, 40); tag(c, t, "WARM", 540, 540, AMBER, wt("dots", "heat"), ba, A, 40); tag(c, t, "COOL", 850, 540, CYAN, wt("dots", "out"), ba, A, 40)
        tag(c, t, "CLEAR VIEW", 740, 1190, GREEN, wt("dots", "gently"), ba, A, 44)

    # ===== airbag, side view =====
    a = A * win(t, ba, lo)
    if a > 0:
        b0 = wt("bag", "airbags") - 0.05
        push = win(t, wt("bag", "push"), lo + 0.5)
        cabin(c, t, a, pr(t, b0, 0.32), pr(t, b0 + 0.25, 0.7), 1 - 0.4 * ease(pr(t, b0, 0.3)))
        tag(c, t, "GLUE", 400, 505, GLUE, wt("bag", "glue"), lo, A, 38); tag(c, t, "GLUE", 170, 1165, GLUE, wt("bag", "glue") + 0.12, lo, A, 38)
        s = 10 * math.sin(t * 10); p = eout(pr(t, wt("bag", "push"), 0.3))
        arrow(c, 480 - s, 860 - s * .7, 345 - s, 760 - s * .7, RED, a * push, p, 30)
        arrow(c, 540 + s, 870, 715 + s, 870, GREEN, a * push, p, 30)
        tag(c, t, "GLASS = BACKSTOP", 270, 650, CYAN, wt("bag", "windshield") - 0.1, lo, A, 34)

    # ===== loop: back to the driver's view, glue showing, then covered again =====
    a = A * ease(pr(t, lo - 0.15, 0.35))
    if a > 0:
        cov = ease(pr(t, wt("loop", "band") - 0.25, 0.45)); dd = pr(t, wt("loop", "tiny") - 0.35, 0.8); tt = t - T
        shield(c, tt, a, lerp(0.30, 1, cov), 1.0 if cov < 0.98 else 0, 1 if cov == 0 else dd, 1) if cov in (0, 1) else None
        if 0 < cov < 1:
            shield(c, tt, a, 0.30, 1, 1 - cov, 1); shield(c, tt, a * cov, 1, 0, dd)
        k = win(t, wt("loop", "stay") - 0.1, wt("loop", "guarding"))
        if k > 0: lock_icon(c, 540, 880, 3.0 * sc_in(t, wt("loop", "stay") - 0.1), 1 - ease(pr(t, wt("loop", "put") - 0.1, 0.2)), GREEN, a * k)
        tag(c, t, "GLUE", 540, 800, GLUE, wt("loop", "guarding") + 0.1, wt("loop", "that"), A, 72)
        lens(c, tt, *lens_pos(tt), 165, 2.1, A * ease(pr(t, wt("loop", "black") - 0.1, 0.35)))

    # ===== titles =====
    L1, L2 = "TINY BLACK DOTS", "WHAT ARE THEY HIDING?"
    hook_title(c, t, L1, L2, gl)
    t2 = wt("loop", "tiny") - 0.1; b = ease(pr(t, t2, 0.35))
    if b > 0:
        text(c, L1, 540, 250, 74, WHITE, "black", a=A * b); text(c, L2, 540, 345, 66, YEL, "black", a=A * b)
    for lid, lab, col in (("glue", "BEHIND THE BLACK", GLUE), ("sun", "THE EDGE, SLICED OPEN", YEL), ("heat", "THE HEAT PROBLEM", RED), ("dots", "THE DOT TRICK", GREEN), ("bag", "WHY THE GLUE MATTERS", CYAN)):
        scene_label(c, t, lid, lab, col)
    lb = win(t, lo + 0.15, t2)
    if lb > 0: pill(c, "THE GLASS MUST STAY PUT", 540, 200, 38, DARK, GREEN, a=A * lb, outline=GREEN, pad=30)


def SFX():
    return [(0.2, "resolve"), (wt("hook", "what") - 0.1, "low"), (wt("glue", "band") - 0.1, "rise"), (wt("glue", "glue") - 0.1, "pop"), (wt("glue", "holding"), "ok"),
            (wt("sun", "breaks"), "warn"), (wt("sun", "band") - 0.2, "wake"), (wt("sun", "sunscreen") - 0.1, "ok"),
            (wt("heat", "heats") - 0.1, "rumble"), (wt("heat", "clear") - 0.1, "blip"), (wt("heat", "warp") - 0.1, "warn"),
            (wt("dots", "dots") - 0.1, "rise"), (wt("dots", "shrink"), "blip"), (wt("dots", "gently") - 0.1, "ok"),
            (wt("bag", "glue") - 0.1, "pop"), (wt("bag", "airbags") - 0.05, "rumble"), (wt("bag", "push"), "ping"), (wt("bag", "windshield") - 0.1, "pop"),
            (wt("loop", "put") - 0.1, "ok"), (wt("loop", "band") - 0.2, "rise"), (wt("loop", "tiny") - 0.1, "success")]
