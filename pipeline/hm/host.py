"""Hex, the robot host: full-screen opener clip, corner reactions, shared titles. See pipeline/host/HEX.md.

An episode that uses Hex has EP/opener.mp4 (5 s, 9:16, 24 fps). Reactions come from pipeline/host/react.mp4.
Clips play one source frame per output frame (24 fps footage at 30 fps = 1.25x), which stays smooth.
"""
import os, math, subprocess, urllib.request
import cairo, numpy as np, soundfile as sf
from . import core
from .core import (cl, pr, ease, eio, back, lerp, fill, rr, glow, text, safe_scale, hexc, WHITE, YEL, CYAN, RED, GREEN, AMBER)

HOST = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "host")
REACT_URL = ("https://d8j0ntlcm91z4.cloudfront.net/user_3NE2teHXw1ANxujAnatlQ8Owbfz/"
             "hf_20261227_062404_788af39a-ded0-4104-bb64-6c3326d395d4.mp4")
# mood -> (first second in react.mp4, seconds, ring colour). 3.3-4.9 s is unusable (the antenna glitches).
MOODS = {"curious": (0.2, 1.6, CYAN), "stuck": (2.6, 0.7, RED), "happy": (5.0, 1.3, GREEN), "oops": (6.6, 1.3, AMBER)}
_ep, _v, _sr, _cache = None, None, 24000, {}


def react_clip():
    p = os.path.join(HOST, "react.mp4")
    if not os.path.exists(p):
        with urllib.request.urlopen(REACT_URL, timeout=60) as r, open(p + ".part", "wb") as f: f.write(r.read())
        os.replace(p + ".part", p)
    return p


def _extract(src, size):
    out = os.path.join(_ep, "frames", "clip_" + os.path.basename(src)[:-4])
    if not os.path.isdir(out):
        tmp = out + f".{os.getpid()}"; os.makedirs(tmp)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf", f"scale={size}:flags=lanczos", "-compression_level", "1",
                        f"{tmp}/%04d.png"], check=True)
        try: os.rename(tmp, out)
        except OSError: pass                                   # the other render process got there first
    return out


def load(ep):
    """Call once at the top of scenes.py: host.load(os.path.dirname(__file__))."""
    global _ep, _v, _sr
    _ep = os.path.abspath(ep); os.makedirs(f"{_ep}/frames", exist_ok=True)
    _v, _sr = sf.read(f"{_ep}/voice.wav")
    load.opener = _extract(f"{_ep}/opener.mp4", "1080:1920")
    load.react = _extract(react_clip(), "480:480")


def _frame(d, k):
    n = getattr(_frame, "n", {}); _frame.n = n
    if d not in n: n[d] = len(os.listdir(d))
    p = f"{d}/{int(cl(round(k) + 1, 1, n[d])):04d}.png"
    if p not in _cache:
        if len(_cache) > 3: _cache.clear()
        _cache[p] = cairo.ImageSurface.create_from_png(p)
    return _cache[p]


def _loud(t):
    i = int(t * _sr); s = _v[max(0, i - _sr // 27):i + _sr // 27]
    return cl(float(np.sqrt((s ** 2).mean())) * 5) if len(s) else 0


def opener(c, k, a=1.0, zoom=1.0, focus=(776, 940)):
    if a <= 0: return
    c.save(); c.translate(*focus); c.scale(zoom, zoom); c.translate(-focus[0], -focus[1])
    c.set_source_surface(_frame(load.opener, k), 0, 0); c.paint_with_alpha(a); c.restore()


def frame_story(c, t, inside, outside, focus, line1, line2):
    """Opener -> zoom into `focus` at time `inside` ... back out at `outside`, playing backwards to frame 0 (seamless loop).
    Draws the titles too. Returns the 0..1 visibility to multiply the mechanism scenes by."""
    f = core.FPS
    if t < inside + .2: opener(c, t * f, 1 - ease(pr(t, inside - .15, .3)), 1 + 3 * eio(pr(t, inside - .5, .55)), focus)
    if t > outside - .2:
        opener(c, max(0, core.TOTAL - t - 1 / f) * f, ease(pr(t, outside - .1, .3)), 4 - 3 * eio(pr(t, outside - .15, .55)), focus)
    a = max(1 - ease(pr(t, inside - .5, .35)), ease(pr(t, outside + .15, .35)))
    text(c, line1, 540, 270, 92, WHITE, "black", a=a, stroke=10)
    text(c, line2, 540, 372, 86, YEL, "black", a=a, stroke=10)
    return ease(pr(t, inside - .2, .3)) * (1 - ease(pr(t, outside - .1, .3)))


def reactions(c, t, beats, a, x=215, y=1192, r=178):
    """Hex in the corner. beats = [(start, end, mood), ...]; each mood clip plays back and forth for its beat."""
    if a <= 0 or not beats: return
    for t0, t1, mood in beats:
        if t0 <= t < t1:
            cs, cd, col = MOODS[mood]
            u = ((t - t0) * 1.25) % (2 * cd); u = u if u < cd else 2 * cd - u
            s = _frame(load.react, (cs + u) * 24)
            first = beats[0][0]
            sc = back(pr(t, first, .45)) if t < first + .5 else 1 + .08 * math.sin(math.pi * pr(t, t0, .25))
            c.save(); c.translate(x, y); safe_scale(c, sc, sc)
            glow(c, 0, 0, r * 1.5, col, .35 * a)
            c.save(); c.arc(0, 0, r, 0, 2 * math.pi); c.clip()
            k = 2 * r / s.get_width() * 1.12; c.scale(k, k)
            c.set_source_surface(s, -s.get_width() / 2, -s.get_height() * .47); c.paint_with_alpha(a); c.restore()
            v = _loud(t)                                       # the ring pulses with the voice (Hex has no mouth)
            c.set_line_width(7 + 9 * v); fill(c, col, a); c.arc(0, 0, r + 3 + 4 * v, 0, 2 * math.pi); c.stroke()
            c.restore()


# ---- shaded materials for the mechanism ----
STEEL = [(0, "#64748B"), (.28, "#F1F5F9"), (.5, "#CBD5E1"), (1, "#475569")]
COPPER = [(0, "#9A3412"), (.28, "#FDBA74"), (.5, "#FB923C"), (1, "#7C2D12")]
REDS = [(0, "#7F1D1D"), (.28, "#FECACA"), (.5, "#F87171"), (1, "#7F1D1D")]
BRASS = [(0, "#FDE68A"), (.35, "#FBBF24"), (.75, "#D97706"), (1, "#92400E")]


def grad(c, x0, y0, x1, y1, stops, a=1.0):
    """Set a linear gradient as the source (then c.fill()). Across the width of a rod = round shiny metal."""
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for p, col in stops: g.add_color_stop_rgba(p, *hexc(col)[:3], a)
    c.set_source(g)
