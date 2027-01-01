"""Grady's narration at his natural pace: EP/narration.mp3 + script.json -> voice.wav + timeline.json.

  python3 -m hm.calmvoice EP

Never sped up. Pauses between sentences are kept (longest 0.55 s). Word times come from hexvoice's matching and are then
snapped to the real pauses in the recording, so "Pop!" on screen lands on the spoken "Pop!".
"""
import json, re, sys
import numpy as np, soundfile as sf
from . import hexvoice as hv


def _quiet(a, sr, th, least):
    h = sr // 100; r = np.array([np.sqrt((a[i:i + h] ** 2).mean()) for i in range(0, len(a) - h, h)]); q = r < th; out = []; i = 0
    while i < len(q):
        j = i
        while j < len(q) and q[j]: j += 1
        if j - i >= least: out.append((i / 100, j / 100))
        i = max(j, i + 1)
    return out


def _tighten(a, mx=.55):
    keep = np.ones(len(a), bool); sr = hv.SR; n = len(a) / sr
    for s, e in _quiet(a, sr, .012, 2):
        if s == 0: keep[:int(max(0, e - .03) * sr)] = False
        elif e > n - .03: keep[int((s + .05) * sr):] = False
        elif e - s > mx: keep[int((s + mx / 2) * sr):int((e - mx / 2) * sr)] = False
    return a[keep]


def snap(T, a, sr):
    P = [p for p in _quiet(a, sr, .015, 7) if p[0] > .05]; W = [w for l in T["lines"] for w in l["words"]]; moved = 0
    first = next((e for s, e in _quiet(a, sr, .015, 3) if s < .02), W[0]["s"]); W[0]["s"] = round(first, 3)
    # every sentence start gets its own pause, in order (so "Pop!" and the sentence after it can't claim the same one)
    def assign(idx, least, reach, skip):
        C = [p for p in P if p[1] - p[0] >= least]; n, m = len(idx), len(C); INF = 1e9; D = np.full((n + 1, m + 1), INF); D[0] = 0; B = {}
        for i in range(1, n + 1):
            t = W[idx[i - 1]]["s"]
            for j in range(m + 1):
                o = [(D[i - 1, j] + skip, None)]
                if j: o.append((D[i, j - 1], "left"))
                if j and abs(C[j - 1][1] - t) <= reach: o.append((D[i - 1, j - 1] + abs(C[j - 1][1] - t) - 1.2 * min(C[j - 1][1] - C[j - 1][0], .5), "take"))
                D[i, j], B[i, j] = min(o, key=lambda q: q[0])
        i, j, got = n, m, {}
        while i:
            k = B[i, j]
            if k == "take": got[idx[i - 1]] = C[j - 1][1]; i -= 1; j -= 1
            elif k == "left": j -= 1
            else: i -= 1
        return got
    new = assign([i for i in range(1, len(W)) if re.search(r"[.?!]$", W[i - 1]["w"])], .22, .85, .45)
    com = assign([i for i in range(1, len(W)) if re.search(r"[,;:]$", W[i - 1]["w"])], .12, .50, .15); new.update({k: v for k, v in com.items() if v not in new.values()})
    for i, w in enumerate(W[1:], 1):
        if i not in new:
            c = [e for s, e in P if abs(e - w["s"]) <= .12 and e not in new.values()]
            if c: new[i] = min(c, key=lambda e: abs(e - w["s"]))
    for i, t in new.items(): moved = max(moved, abs(t - W[i]["s"])); W[i]["s"] = round(t, 3)
    for i in range(1, len(W)):                                            # keep the order
        if W[i]["s"] <= W[i - 1]["s"] + .05: W[i]["s"] = round(W[i - 1]["s"] + .06, 3)
    for p, w in zip(W, W[1:]):
        q = [s for s, e in P if p["s"] + .08 < s and e <= w["s"] + .02]
        p["e"] = round(min(w["s"] - .01, (q[0] if q and re.search(r"[.?!,]$", p["w"]) else 1e9), max(p["e"], p["s"] + .08)), 3)
    for l in T["lines"]: l["s"], l["e"] = l["words"][0]["s"], l["words"][-1]["e"]
    return moved


def make(ep):
    old = hv.tighten; hv.tighten = _tighten
    try: hv.make(ep, 1e9)
    finally: hv.tighten = old
    a, sr = sf.read(f"{ep}/voice.wav"); T = json.load(open(f"{ep}/timeline.json")); m = snap(T, a, sr); json.dump(T, open(f"{ep}/timeline.json", "w"), indent=1)
    W = [w for l in T["lines"] for w in l["words"]]; wpm = len(W) / (W[-1]["e"] - W[0]["s"]) * 60
    print(f"snapped to the real pauses (largest move {m:.2f}s); {wpm:.0f} words a minute, {T['total']:.1f}s"); print("sentence starts:", ", ".join(f"{w['w']} {w['s']:.2f}" for p, w in zip([{"w": "."}] + W, W) if re.search(r"[.?!]$", p["w"])))
    if wpm > 175: print("WARNING: over 175 words a minute is hard to follow. Shorten the script, never speed it up.")
    if T["total"] > 36: print("WARNING: over 36 s. Cut a line and record again only if the credit limit allows it.")


if __name__ == "__main__":
    make(sys.argv[1].rstrip("/"))
