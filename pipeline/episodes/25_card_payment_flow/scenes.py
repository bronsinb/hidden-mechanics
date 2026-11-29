"""Episode 25: What happens when you click Buy (card authorization + settlement), Cyber Monday."""
from hm.core import *
from hm.props import *

DARK = "#0F172A"
PAY = "#A78BFA"
OKG = GREEN

NODES = [("YOUR CART", 300, 650, PAY), ("PROCESSOR", 780, 830, CYAN), ("CARD NETWORK", 300, 1010, AMBER), ("YOUR BANK", 780, 1190, OKG)]


def node(c, i, a, hi=0.0):
    if a <= 0: return
    lab, x, y, col = NODES[i]
    if hi > 0: glow(c, x, y, 130, col, 0.55 * a * hi)
    rr(c, x - 150, y - 60, 300, 120, 26); fill(c, "#111827", a); c.fill_preserve()
    c.set_line_width(5); fill(c, col, a * (0.45 + 0.55 * hi)); c.stroke()
    # icon
    ix = x - 105
    if i == 0:
        rr(c, ix - 22, y - 24, 44, 40, 6); fill(c, col, a); c.fill()
        c.arc(ix - 10, y + 26, 6, 0, 2 * math.pi); c.arc(ix + 12, y + 26, 6, 0, 2 * math.pi); c.fill()
    elif i == 1:
        for k in range(3):
            rr(c, ix - 24, y - 30 + k * 22, 48, 16, 4); fill(c, col, a); c.fill()
    elif i == 2:
        for k in range(6):
            ang = k * math.pi / 3
            c.set_line_width(4); fill(c, col, a)
            c.move_to(ix, y); c.line_to(ix + 26 * math.cos(ang), y + 26 * math.sin(ang)); c.stroke()
            c.arc(ix + 26 * math.cos(ang), y + 26 * math.sin(ang), 6, 0, 2 * math.pi); c.fill()
    else:
        c.move_to(ix - 30, y - 10); c.line_to(ix, y - 32); c.line_to(ix + 30, y - 10); c.close_path(); fill(c, col, a); c.fill()
        for k in range(4):
            c.rectangle(ix - 24 + k * 15, y - 6, 8, 30); c.fill()
    text(c, lab, x + 38, y + 10, 25, WHITE, "black", a=a)


def link(c, i, a, lit=0.0):
    if a <= 0: return
    _, x0, y0, _ = NODES[i]; _, x1, y1, col = NODES[i + 1]
    c.set_line_width(6); c.set_dash([14, 10]); fill(c, lerp_col("#334155", col, lit), a)
    c.move_to(x0, y0 + 60); c.curve_to(x0, y0 + 110, x1, y1 - 110, x1, y1 - 60); c.stroke(); c.set_dash([])


def link_pt(i, u):
    _, x0, y0, _ = NODES[i]; _, x1, y1, _ = NODES[i + 1]
    p0, p1, p2, p3 = (x0, y0 + 60), (x0, y0 + 110), (x1, y1 - 110), (x1, y1 - 60)
    v = 1 - u
    return (v ** 3 * p0[0] + 3 * v * v * u * p1[0] + 3 * v * u * u * p2[0] + u ** 3 * p3[0],
            v ** 3 * p0[1] + 3 * v * v * u * p1[1] + 3 * v * u * u * p2[1] + u ** 3 * p3[1])


def packet(c, x, y, a, label, col):
    if a <= 0: return
    glow(c, x, y, 60, col, 0.8 * a)
    rr(c, x - 80, y - 26, 160, 52, 14); fill(c, col, a); c.fill()
    text(c, label, x, y + 10, 24, DARK, "black", a=a)


def phone(c, a, t, tapped, approved):
    if a <= 0: return
    x, y = 540, 930
    rr(c, x - 190, y - 340, 380, 680, 50); fill(c, "#1E293B", a); c.fill()
    rr(c, x - 170, y - 310, 340, 620, 36); fill(c, "#F8FAFC", a); c.fill()
    rr(c, x - 130, y - 260, 260, 200, 20); fill(c, "#E9D5FF", a); c.fill()
    c.save(); c.translate(x, y - 160); c.scale(1, 0.8)
    c.arc(0, 0, 60, 0, 2 * math.pi); c.restore(); fill(c, PAY, a); c.fill()
    text(c, "HEADPHONES", x, y - 10, 30, DARK, "black", a=a)
    text(c, "CYBER MONDAY DEAL", x, y + 30, 22, "#7C3AED", "black", a=a)
    sc = 1 - 0.08 * math.sin(math.pi * cl(tapped * 2)) if tapped < 0.5 else 1
    c.save(); c.translate(x, y + 150); safe_scale(c, sc, sc)
    rr(c, -130, -40, 260, 80, 40); fill(c, OKG if approved > 0.5 else PAY, a); c.fill()
    text(c, "APPROVED" if approved > 0.5 else "BUY NOW", 0, 12, 32, WHITE, "black", a=a)
    c.restore()
    if approved > 0:
        check(c, x, y + 260, 30, OKG, a=a * approved, p=approved)


def draw(c, t):
    A = 1 - cta_amount(t)
    hook_title(c, t, "WHAT HAPPENS WHEN", "YOU CLICK BUY?", S("proc"))

    ph_a = A * ease(pr(t, 0.05, 0.5)) * (1 - ease(pr(t, S("proc") - 0.2, 0.4)))
    ch_a = A * ease(pr(t, S("proc") - 0.1, 0.5)) * (1 - ease(pr(t, S("hold") - 0.2, 0.4)))
    hd_a = A * ease(pr(t, S("hold") - 0.1, 0.5))

    if ph_a > 0:
        tp = pr(t, wt("hook", "buy") - 0.3, 0.5)
        ap = ease(pr(t, wt("hook", "approved") - 0.3, 0.3))
        phone(c, ph_a, t, tp, ap)
        rt = pr(t, wt("hook", "round") - 0.3, 0.4)
        pill(c, "A ROUND TRIP IN SECONDS", 540, 470, 30, DARK, PAY, a=ph_a * ease(rt), sc=back(rt), pad=22, outline=PAY)

    if ch_a > 0:
        # reveal nodes progressively
        reveal = [S("proc") - 0.1, wt("proc", "processor") - 0.4, wt("network", "network") - 0.4, wt("issuer", "bank") - 0.4]
        for i in range(3):
            lit = ease(pr(t, reveal[i + 1] - 0.2, 0.6))
            link(c, i, ch_a * ease(pr(t, reveal[i + 1] - 0.4, 0.4)), lit)
        for i in range(4):
            na = ease(pr(t, reveal[i], 0.4))
            hi = 1.0 if (i == 3 and t > reveal[3]) or (i < 3 and reveal[i] <= t < (reveal[i + 1] if i < 3 else 99)) else 0.3
            node(c, i, ch_a * na, hi)
        # outbound packet
        if t < S("reply"):
            seg = None
            for i in range(3):
                t0 = reveal[i + 1] - 0.6
                if t0 <= t < t0 + 1.0:
                    seg = (i, eio(pr(t, t0, 0.9)))
            if seg:
                x, y = link_pt(seg[0], seg[1])
                packet(c, x, y, ch_a, "•••• 4242", PAY)
            # bank checks
            if t > wt("issuer", "checks") - 0.3:
                for k, (lab, w) in enumerate((("CARD VALID", "valid"), ("FUNDS OR CREDIT", "funds"))):
                    q = ease(pr(t, wt("issuer", w) - 0.3, 0.4))
                    rr(c, 560, 1270 + k * 0 - 0, 0, 0, 0)
                    text(c, lab, 640 - 240 * (1 - k) * 0 + (-300 if k == 0 else 160), 1320, 26, WHITE, "black", a=ch_a * q, stroke=6)
                    check(c, (-300 if k == 0 else 160) + 640 + (130 if k == 0 else 150), 1310, 18, OKG, a=ch_a * q, p=q)
        else:
            # reply: travel back up all three links
            u = eio(pr(t, wt("reply", "races") - 0.3, 1.6))
            k = min(2, int(u * 3)); f = u * 3 - k
            if u < 1:
                x, y = link_pt(2 - k, 1 - f)
                packet(c, x, y, ch_a, "APPROVED", OKG)
            else:
                packet(c, 300, 560, ch_a, "APPROVED", OKG)
            dc = pr(t, wt("reply", "declined") - 0.2, 0.4) * (1 - ease(pr(t, wt("reply", "few") - 0.3, 0.3)))
            pill(c, "OR: DECLINED", 780, 560, 28, "#450A0A", RED, a=ch_a * ease(dc), sc=back(dc), pad=18, outline=RED)
        # pills
        p1 = pr(t, wt("proc", "processor") - 0.2, 0.4) * (1 - ease(pr(t, S("network") - 0.1, 0.3)))
        pill(c, "STEP 1 · PAYMENT PROCESSOR", 540, 470, 28, DARK, CYAN, a=ch_a * ease(p1), sc=back(p1), pad=22, outline=CYAN)
        p2 = pr(t, wt("network", "visa") - 0.3, 0.4) * (1 - ease(pr(t, S("issuer") - 0.1, 0.3)))
        pill(c, "STEP 2 · VISA, MASTERCARD...", 540, 470, 28, DARK, AMBER, a=ch_a * ease(p2), sc=back(p2), pad=22, outline=AMBER)
        p3 = pr(t, wt("issuer", "bank") - 0.2, 0.4) * (1 - ease(pr(t, S("reply") - 0.1, 0.3)))
        pill(c, "STEP 3 · YOUR BANK DECIDES", 540, 470, 28, "#052E2B", OKG, a=ch_a * ease(p3), sc=back(p3), pad=22, outline=OKG)
        p4 = pr(t, wt("reply", "seconds") - 0.4, 0.4)
        pill(c, "ALL IN A FEW SECONDS", 540, 470, 30, DARK, PAY, a=ch_a * ease(p4), sc=back(p4), pad=22, outline=PAY)

    if hd_a > 0:
        # bank account with a hold, then settlement days later
        rr(c, 140, 620, 800, 300, 30); fill(c, "#111827", hd_a); c.fill()
        text(c, "YOUR ACCOUNT", 190, 680, 26, MUTED, "black", align="left", a=hd_a)
        text(c, "$1,000", 190, 760, 60, WHITE, "black", align="left", a=hd_a)
        hl = ease(pr(t, wt("hold", "hold") - 0.3, 0.4))
        if hl > 0:
            rr(c, 600, 700, 300, 80, 18); fill(c, AMBER, hd_a * hl); c.fill()
            lock_icon(c, 650, 740, 0.6, False, DARK, hd_a * hl)
            text(c, "HOLD $79", 780, 752, 32, DARK, "black", a=hd_a * hl)
        nm = pr(t, wt("hold", "money") - 0.3, 0.4) * (1 - ease(pr(t, wt("hold", "hold") - 0.3, 0.3)))
        pill(c, "NO MONEY HAS MOVED YET", 540, 470, 30, "#450A0A", AMBER, a=hd_a * ease(nm), sc=back(nm), pad=22, outline=AMBER)
        hp = pr(t, wt("hold", "hold") - 0.2, 0.4) * (1 - ease(pr(t, wt("hold", "settlement") - 0.3, 0.3)))
        pill(c, "JUST A HOLD", 540, 470, 32, DARK, AMBER, a=hd_a * ease(hp), sc=back(hp), pad=22, outline=AMBER)
        st = pr(t, wt("hold", "settlement") - 0.2, 0.4)
        pill(c, "SETTLEMENT: 1–3 BUSINESS DAYS", 540, 470, 28, "#052E2B", OKG, a=hd_a * ease(st), sc=back(st), pad=22, outline=OKG)
        # calendar strip
        cd = ease(pr(t, wt("hold", "business") - 0.4, 0.4))
        for k in range(4):
            x = 200 + k * 180
            rr(c, x, 980, 140, 140, 16); fill(c, "#1E293B", hd_a * cd); c.fill()
            rr(c, x, 980, 140, 34, 16); fill(c, RED, hd_a * cd); c.fill()
            text(c, f"DAY {k}", x + 70, 1080, 30, WHITE, "black", a=hd_a * cd)
        mv = eio(pr(t, wt("hold", "days") - 0.2, 1.0))
        if mv > 0:
            packet(c, lerp(270, 830, mv), 1170, hd_a, "$79 → STORE", OKG)
        pn = pr(t, wt("pending", "pending") - 0.4, 0.4)
        if pn > 0:
            rr(c, 140, 1220, 800, 90, 20); fill(c, "#111827", hd_a * ease(pn)); c.fill()
            text(c, "HEADPHONES  -$79", 180, 1278, 30, WHITE, "black", align="left", a=hd_a * ease(pn))
            rr(c, 700, 1240, 210, 50, 25); fill(c, "#475569", hd_a * ease(pn)); c.fill()
            text(c, "PENDING", 805, 1275, 26, WHITE, "black", a=hd_a * ease(pn))

    for lid, s, col in (("proc", "THE HANDOFF", CYAN), ("network", "THE NETWORK", AMBER), ("issuer", "THE DECISION", OKG),
                        ("reply", "THE ANSWER", PAY), ("hold", "THE TWIST", AMBER), ("pending", "THE TWIST", AMBER)):
        scene_label(c, t, lid, s, col)


def SFX():
    return [(wt("hook", "buy") - 0.3, "tick"), (wt("hook", "approved") - 0.3, "success"),
            (wt("proc", "processor") - 0.6, "blip"), (wt("network", "network") - 0.6, "blip"), (wt("issuer", "bank") - 0.6, "blip"),
            (wt("issuer", "valid") - 0.3, "ping"), (wt("issuer", "funds") - 0.3, "ping"),
            (wt("reply", "races") - 0.3, "rise"), (wt("reply", "declined") - 0.2, "warn"),
            (wt("hold", "hold") - 0.3, "low"), (wt("hold", "days") - 0.2, "rise"), (wt("pending", "pending") - 0.4, "resolve")]
