"""Episode 33: Why is the hook on your tape measure loose? (true zero for inside and outside measurements)."""
from hm.core import *
from hm.props import *

DARK = "#0F172A"
TAPE = "#FACC15"
CASE = "#EAB308"
GRIP = "#1E293B"
STEEL = "#CBD5E1"
STEEL_D = "#64748B"
WOOD = "#B45309"
WOOD_L = "#D97706"
WALL = "#475569"
T = 44              # hook thickness (exaggerated)
BY = 880            # blade top
BH = 64             # blade height
TAB_BOT = BY + BH + 125
EDGE = 300          # x of the board edge / wall face
UNIT = 80           # px per "inch" on the blade


def keys(t, v, steps):
    for t0, d, target in steps:
        v = v + (target - v) * eio(pr(t, t0, d))
    return v


def arrow(c, x1, y1, x2, y2, col, a, lw=10, head=24):
    if a <= 0: return
    ang = math.atan2(y2 - y1, x2 - x1)
    fill(c, col, a); c.set_line_width(lw); c.set_line_cap(1)
    hx, hy = x2 - head * 0.8 * math.cos(ang), y2 - head * 0.8 * math.sin(ang)
    c.move_to(x1, y1); c.line_to(hx, hy); c.stroke(); c.set_line_cap(0)
    c.move_to(x2, y2)
    c.line_to(x2 - head * math.cos(ang - 0.5), y2 - head * math.sin(ang - 0.5))
    c.line_to(x2 - head * math.cos(ang + 0.5), y2 - head * math.sin(ang + 0.5))
    c.close_path(); c.fill()


def bracket(c, x1, x2, y, col, a, up=False):
    if a <= 0: return
    k = -14 if up else 14
    c.set_line_width(5); fill(c, col, a)
    c.move_to(x1, y - k); c.line_to(x1, y); c.line_to(x2, y); c.line_to(x2, y - k); c.stroke()


def tape(c, t, A, gx, s):
    """Tape measure in side view; gx = screen x of the zero point, s = hook slide (0 pushed in .. T pulled out)."""
    # blade
    bx0, bx1 = gx + T, gx + 520
    rr(c, bx0, BY, bx1 - bx0, BH, 6); fill(c, TAPE, A); c.fill()
    c.save(); c.rectangle(bx0, BY, bx1 - bx0, BH); c.clip()
    fill(c, "#111827", A)
    for k in range(0, 66):
        x = gx + k * UNIT / 8
        h = 30 if k % 8 == 0 else (20 if k % 4 == 0 else (13 if k % 2 == 0 else 8))
        c.rectangle(x - 1.5, BY, 3, h); c.fill()
        if k % 8 == 0 and k > 0:
            text(c, str(k // 8), x + 14, BY + 54, 26, "#111827", "black", a=A)
    c.restore()
    # case
    cx0 = gx + 470
    rr(c, cx0, BY - 200, 250, 266, 46); fill(c, CASE, A); c.fill()
    rr(c, cx0 + 40, BY - 160, 170, 186, 34); fill(c, GRIP, A); c.fill()
    c.arc(cx0 + 125, BY - 67, 52, 0, 2 * math.pi); fill(c, CASE, 0.9 * A); c.fill()
    c.arc(cx0 + 125, BY - 67, 16, 0, 2 * math.pi); fill(c, GRIP, A); c.fill()
    rr(c, cx0 + 95, BY - 222, 60, 30, 10); fill(c, GRIP, A); c.fill()           # lock button
    rr(c, cx0 - 8, BY - 4, 24, BH + 8, 6); fill(c, GRIP, A); c.fill()          # mouth
    # hook: top plate (riveted over the blade) + tab hanging down
    tl = gx - s
    c.move_to(tl, BY - 16); c.line_to(tl + 150, BY - 16); c.line_to(tl + 150, BY + 2)
    c.line_to(tl + T, BY + 2); c.line_to(tl + T, TAB_BOT); c.line_to(tl, TAB_BOT); c.close_path()
    fill(c, STEEL, A); c.fill_preserve(); c.set_line_width(3); fill(c, STEEL_D, A); c.stroke()
    # slots in the plate, rivets fixed on the blade
    for rx in (gx + 92, gx + 126):
        rr(c, rx - s - 4, BY - 13, T + 8, 12, 6); fill(c, STEEL_D, A); c.fill()
        c.arc(rx, BY - 7, 7, 0, 2 * math.pi); fill(c, "#F8FAFC", A); c.fill()
    return tl


def draw(c, t):
    A = 1 - cta_amount(t)
    hook_title(c, t, "WHY IS THE HOOK", "LOOSE?", S("two"))
    end = ease(pr(t, wt("zero", "that's") - 0.1, 0.4))
    if end > 0:
        text(c, "WHY IS THE HOOK", 540, 250, 74, WHITE, "black", a=A * end)
        text(c, "LOOSE?", 540, 345, 66, YEL, "black", a=A * end)

    # ---- state ----
    pull_t = wt("pull", "pull")
    push_t = wt("push", "against")
    pushed = wt("zero", "pushed")
    And = wt("zero", "and")
    gx = keys(t, EDGE, [(S("pull") - 0.15, 0.45, EDGE - T), (pull_t - 0.15, 0.55, EDGE),
                        (S("push") - 0.15, 0.45, EDGE + T), (push_t - 0.15, 0.55, EDGE),
                        (S("slide") - 0.15, 0.4, EDGE)])
    sb = keys(t, T / 2, [(S("pull") - 0.15, 0.45, 0), (pull_t - 0.15, 0.55, T),
                         (S("push") - 0.15, 0.45, T), (push_t - 0.15, 0.55, 0),
                         (S("slide") - 0.15, 0.4, T / 2),
                         (S("zero") - 0.15, 0.3, T), (pushed - 0.1, 0.35, 0), (And - 0.05, 0.4, T / 2)])
    wig = (1 - ease(pr(t, S("two") + 0.5, 0.5))) + ease(pr(t, And + 0.2, 0.4))
    osc = ease(pr(t, wt("slide", "hook", 1) - 0.3, 0.4)) * (1 - ease(pr(t, S("zero") - 0.3, 0.3)))
    s = sb + wig * (T / 2) * math.sin(t * 11) + osc * (T / 2) * math.sin((t - wt("slide", "hook", 1)) * 4.5 - math.pi / 2)
    s = cl(s, 0, T)

    board = ease(pr(t, wt("pull", "board's") - 0.3, 0.4)) * (1 - ease(pr(t, S("push") - 0.25, 0.3)))
    board = max(board, ease(pr(t, S("zero") - 0.2, 0.3)) * (1 - ease(pr(t, pushed - 0.2, 0.25))))
    wall = ease(pr(t, S("push") - 0.25, 0.35)) * (1 - ease(pr(t, S("slide") - 0.25, 0.3)))
    wall = max(wall, ease(pr(t, pushed - 0.2, 0.25)) * (1 - ease(pr(t, And - 0.1, 0.35))))

    # board (slides in from the right) and wall (from the left)
    if board > 0:
        off = 260 * (1 - board)
        rr(c, EDGE + off, BY + BH, 760, 125, 8); fill(c, WOOD, A * board); c.fill()
        c.set_line_width(3); fill(c, WOOD_L, A * board * 0.7)
        for k in range(3):
            y = BY + BH + 30 + k * 32
            c.move_to(EDGE + off + 20, y); c.curve_to(EDGE + off + 250, y - 12, EDGE + off + 500, y + 12, EDGE + off + 760, y); c.stroke()
        text(c, "BOARD", 720 + off, BY + BH + 180, 34, WOOD_L, "black", a=A * board)
    if wall > 0:
        off = 200 * (1 - wall)
        c.rectangle(EDGE - 260 - off, 700, 260, 480); fill(c, WALL, A * wall); c.fill()
        c.set_line_width(3); fill(c, "#64748B", A * wall)
        for k in range(6):
            y = 730 + k * 80
            c.move_to(EDGE - 260 - off, y); c.line_to(EDGE - off, y); c.stroke()
        c.rectangle(EDGE - 8 - off, 700, 8, 480); fill(c, "#94A3B8", A * wall); c.fill()
        text(c, "WALL", EDGE - 130 - off, 1230, 34, "#94A3B8", "black", a=A * wall)

    # zero line (behind the tape)
    z1 = ease(pr(t, wt("pull", "inner") - 0.2, 0.35)) * (1 - ease(pr(t, S("push") - 0.2, 0.25)))
    z2 = ease(pr(t, wt("push", "outer") - 0.2, 0.35)) * (1 - ease(pr(t, S("slide") + 0.2, 0.3)))
    z3 = ease(pr(t, wt("zero", "zero") - 0.2, 0.35)) * (1 - ease(pr(t, And + 0.1, 0.3)))
    za = A * max(z1, z2, z3)
    if za > 0:
        zx = gx
        glow(c, zx, 760, 70, GREEN, 0.5 * za)
        c.set_line_width(5); c.set_dash([16, 10]); fill(c, GREEN, za)
        c.move_to(zx, 800); c.line_to(zx, 1180); c.stroke(); c.set_dash([])
        text(c, "0", zx, 790, 64, GREEN, "black", a=za)

    tl = tape(c, t, A, gx, s)

    # face highlights
    def face(x, col, a):
        if a <= 0: return
        c.set_line_width(18); fill(c, col, 0.3 * a); c.move_to(x, BY + 4); c.line_to(x, TAB_BOT); c.stroke()
        c.set_line_width(7); fill(c, col, a); c.move_to(x, BY + 4); c.line_to(x, TAB_BOT); c.stroke()
    two_a = ease(pr(t, wt("two", "two") - 0.2, 0.35)) * (1 - ease(pr(t, S("pull") - 0.1, 0.3)))
    sl_a = ease(pr(t, wt("slide", "faces") - 0.2, 0.35)) * (1 - ease(pr(t, wt("slide", "so") - 0.1, 0.3)))
    inner_a = max(two_a, sl_a, ease(pr(t, wt("pull", "inner") - 0.2, 0.3)) * (1 - ease(pr(t, S("push") - 0.2, 0.25))))
    outer_a = max(two_a, sl_a, ease(pr(t, wt("push", "outer") - 0.2, 0.3)) * (1 - ease(pr(t, S("slide") - 0.1, 0.25))))
    face(tl + T, GREEN, A * inner_a)
    face(tl, CYAN, A * outer_a)
    la = A * max(two_a, sl_a)
    if la > 0:
        text(c, "OUTER", tl - 70, TAB_BOT + 60, 36, CYAN, "black", a=la)
        text(c, "INNER", tl + T + 80, TAB_BOT + 60, 36, GREEN, "black", a=la)

    # hook: wiggle arrows + question mark
    qa = A * (1 - ease(pr(t, S("two") + 0.3, 0.4)))
    qa = max(qa, A * ease(pr(t, And + 0.2, 0.4)))
    if qa > 0:
        p = 0.5 + 0.5 * math.sin(t * 11)
        arrow(c, tl + T / 2, 815, tl + T / 2 - 60 - 8 * p, 815, AMBER, qa, lw=8, head=20)
        arrow(c, tl + T / 2, 815, tl + T / 2 + 60 + 8 * p, 815, AMBER, qa, lw=8, head=20)
        glow(c, 160, 1000, 80, AMBER, 0.4 * qa)
        text(c, "?", 160, 1040, 120, AMBER, "black", a=qa)
    nb = pr(t, wt("hook", "not") - 0.2, 0.35)
    nba = A * ease(nb) * (1 - ease(pr(t, S("two") + 0.1, 0.3)))
    if nba > 0:
        check(c, 860, 600, 90 * back(nb), GREEN, a=nba, lw=14)

    # pull / push motion arrows
    pa = ease(pr(t, pull_t - 0.25, 0.3)) * (1 - ease(pr(t, wt("pull", "you") + 0.2, 0.3)))
    if pa > 0:
        arrow(c, gx + 760, 780, gx + 760 + 120 * eout(pr(t, pull_t - 0.25, 0.6)), 780, AMBER, A * pa, lw=12, head=30)
    ua = ease(pr(t, push_t - 0.25, 0.3)) * (1 - ease(pr(t, wt("push", "you") + 0.2, 0.3)))
    if ua > 0:
        arrow(c, gx + 820, 1100, gx + 820 - 120 * eout(pr(t, push_t - 0.25, 0.6)), 1100, AMBER, A * ua, lw=12, head=30)

    # contact checks
    ca = ease(pr(t, wt("pull", "inner") - 0.1, 0.35)) * (1 - ease(pr(t, S("push") - 0.2, 0.25)))
    cb = ease(pr(t, wt("push", "outer") - 0.1, 0.35)) * (1 - ease(pr(t, S("slide") - 0.1, 0.25)))
    cz = ease(pr(t, wt("zero", "edge") - 0.2, 0.35)) * (1 - ease(pr(t, And - 0.1, 0.3)))
    for amt, start in ((ca, wt("pull", "inner") - 0.1), (cb, wt("push", "outer") - 0.1), (cz, wt("zero", "edge") - 0.2)):
        if amt > 0:
            check(c, 540, 640, 80 * back(pr(t, start, 0.35)), GREEN, a=A * amt, lw=13)

    # slide beat: thickness bracket + travel bracket
    th = ease(pr(t, wt("slide", "thickness") - 0.2, 0.35)) * (1 - ease(pr(t, S("zero") - 0.2, 0.3)))
    if th > 0:
        bracket(c, tl, tl + T, TAB_BOT + 30, AMBER, A * th)
        text(c, "THICKNESS", tl + T / 2, TAB_BOT + 125, 34, AMBER, "black", a=A * th)
    tr = ease(pr(t, wt("slide", "slides") - 0.2, 0.35)) * (1 - ease(pr(t, S("zero") - 0.2, 0.3)))
    if tr > 0:
        bracket(c, gx - T, gx, 790, CYAN, A * tr, up=True)
        c.set_line_width(3); c.set_dash([8, 6]); fill(c, CYAN, 0.7 * A * tr)
        for x in (gx - T, gx):
            c.move_to(x, 790); c.line_to(x, BY - 18); c.stroke()
        c.set_dash([])
        text(c, "TRAVEL", gx - T / 2, 760, 34, CYAN, "black", a=A * tr)
        eq = ease(pr(t, wt("slide", "exactly") - 0.2, 0.35)) * tr
        text(c, "TRAVEL = THICKNESS", 640, 1260, 44, YEL, "black", a=A * eq)

    # ---- pills ----
    def P(lab, lid, w, until, col, bg, size=30, nth=0):
        p = pr(t, wt(lid, w, nth) - 0.2, 0.4)
        a_ = A * ease(p) * (1 - ease(pr(t, until - 0.3, 0.3)))
        pill(c, lab, 540, 470, size, bg, col, a=a_, sc=back(p), pad=22, outline=col)

    P("IT'S NOT BROKEN", "hook", "not", S("two") + 0.2, GREEN, "#052E2B", 34)
    P("TWO SIDES TO MEASURE FROM", "two", "two", S("pull") + 0.2, CYAN, DARK, 30)
    P("HOOK OVER THE EDGE", "pull", "hook", pull_t, AMBER, DARK, 32)
    P("PULL: HOOK SLIDES OUT", "pull", "pull", wt("pull", "inner"), AMBER, DARK, 32)
    P("ZERO = INNER FACE", "pull", "inner", S("push") + 0.2, GREEN, "#052E2B", 34)
    P("PUSH: HOOK SLIDES IN", "push", "against", wt("push", "outer"), AMBER, DARK, 32)
    P("ZERO = OUTER FACE", "push", "outer", S("slide") + 0.2, CYAN, DARK, 34)
    P("FACES 1 THICKNESS APART", "slide", "faces", wt("slide", "slides"), AMBER, DARK, 30)
    P("SLIDES EXACTLY THAT FAR", "slide", "slides", S("zero") + 0.2, CYAN, DARK, 30)
    P("PULLED OUT", "zero", "pulled", pushed, AMBER, DARK, 34)
    P("PUSHED IN", "zero", "pushed", wt("zero", "zero"), AMBER, DARK, 34)
    P("ZERO = THE EDGE", "zero", "zero", wt("zero", "that's") + 0.1, GREEN, "#052E2B", 34)

    for lid, lab, col in (("two", "TWO SIDES", CYAN), ("pull", "HOOKED ON", AMBER),
                          ("push", "PRESSED IN", AMBER), ("slide", "THE TRICK", GREEN)):
        scene_label(c, t, lid, lab, col)
    a_ = ease(pr(t, S("zero"), 0.35)) * (1 - ease(pr(t, wt("zero", "that's") - 0.3, 0.3)))
    if a_ > 0:
        pill(c, "TRUE ZERO", 540, 200, 38, DARK, GREEN, a=A * a_, sc=0.9 + 0.1 * back(pr(t, S("zero"), 0.35)), pad=30, outline=GREEN)


def SFX():
    return [(wt("hook", "hook") - 0.2, "tick"), (wt("hook", "loose") - 0.1, "blip"), (wt("hook", "not") - 0.2, "ok"),
            (wt("two", "two") - 0.2, "pop"), (wt("two", "sides") - 0.1, "blip"),
            (wt("pull", "board's") - 0.3, "low"), (wt("pull", "pull") - 0.2, "rise"), (wt("pull", "inner") - 0.1, "ping"),
            (wt("push", "wall") - 0.3, "low"), (wt("push", "against") - 0.2, "rise"), (wt("push", "outer") - 0.1, "ping"),
            (wt("slide", "thickness") - 0.2, "tick"), (wt("slide", "slides") - 0.2, "blip"), (wt("slide", "exactly") - 0.2, "success"),
            (wt("zero", "pulled") - 0.1, "tick"), (wt("zero", "pushed") - 0.1, "tick"), (wt("zero", "edge") - 0.2, "ok"),
            (wt("zero", "that's") - 0.2, "resolve")]
