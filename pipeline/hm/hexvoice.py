"""Hex's narration: EP/narration.mp3 (Eleven v4, voice Miles) + script.json -> voice.wav + timeline.json.

  python3 -m hm.hexvoice EP [target_seconds=26]

Shortens long pauses, speeds up slightly if needed (max 1.15x, pitch kept), then finds every word's time by matching
the recording against a Kokoro reading of the same text whose word times are known (dynamic time warping).
"""
import json, os, subprocess, sys, tempfile
import numpy as np, soundfile as sf

SR, LEAD, TAIL, HOP = 24000, 0.25, 0.75, 480            # HOP = 20 ms


def feats(a):
    n = 1024; w = np.hanning(n)
    a = np.concatenate([np.zeros(n // 2), a, np.zeros(n)])
    fr = np.stack([a[i:i + n] * w for i in range(0, len(a) - n, HOP)])
    p = np.abs(np.fft.rfft(fr)) ** 2; f = np.fft.rfftfreq(n, 1 / SR)
    mel = lambda x: 2595 * np.log10(1 + x / 700)
    e = np.linspace(mel(80), mel(7500), 28); m = mel(f)
    fb = np.stack([np.clip(np.minimum((m - e[i]) / (e[i + 1] - e[i]), (e[i + 2] - m) / (e[i + 2] - e[i + 1])), 0, None) for i in range(26)])
    x = np.log(p @ fb.T + 1e-6 * p.max())
    lv = x.mean(1, keepdims=True); shape = x - lv
    k = np.arange(26); dct = np.cos(np.pi * np.outer(np.arange(1, 13), k + .5) / 26)
    q = np.hstack([shape @ dct.T, (lv - lv.max()) * 1.5]); q = (q - q.mean(0)) / (q.std(0) + 1e-6)
    d = np.gradient(q, axis=0)
    return np.hstack([q, d])


def dtw(A, B):
    D = np.sqrt(np.maximum(0, (A ** 2).sum(1)[:, None] + (B ** 2).sum(1)[None] - 2 * A @ B.T))
    n, m = D.shape; C = np.full((n + 1, m + 1), np.inf); C[0, 0] = 0
    band = max(150, int(.18 * m))
    for i in range(1, n + 1):
        c = int(i * m / n); Ci, Cp, Di = C[i], C[i - 1], D[i - 1]
        for j in range(max(1, c - band), min(m, c + band) + 1):
            Ci[j] = Di[j - 1] + min(Cp[j - 1], Cp[j] + .3, Ci[j - 1] + .3)
    i, j, path = n, m, []
    while i > 0 and j > 0:
        path.append((i - 1, j - 1)); s = np.argmin([C[i - 1, j - 1], C[i - 1, j], C[i, j - 1]])
        i, j = (i - 1, j - 1) if s == 0 else ((i - 1, j) if s == 1 else (i, j - 1))
    return np.array(path[::-1])


def tighten(a):
    h = SR // 100; r = np.array([np.sqrt((a[i:i + h] ** 2).mean()) for i in range(0, len(a) - h, h)])
    q = r < .012; keep = np.ones(len(a), bool); i = 0
    while i < len(q):
        if not q[i]: i += 1; continue
        j = i
        while j < len(q) and q[j]: j += 1
        if i == 0: keep[:max(0, j - 3) * h] = False
        elif j == len(q): keep[(i + 5) * h:] = False
        elif j - i > 30: keep[(i + 15) * h:(j - 15) * h] = False
        i = j
    return a[keep]


def make(ep, target=26.0):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{ep}/narration.mp3", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    a = tighten(np.frombuffer(raw, np.float32)); tempo = min(1.15, max(1.0, len(a) / SR / target))
    with tempfile.TemporaryDirectory() as d:
        sf.write(f"{d}/a.wav", a, SR)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{d}/a.wav", "-af", f"atempo={tempo}", f"{d}/b.wav"], check=True)
        a = sf.read(f"{d}/b.wav")[0]
        S = json.load(open(f"{ep}/script.json"))
        json.dump({**S, "voice": "am_puck", "speed": 1.0}, open(f"{d}/script.json", "w"))
        from . import voice
        voice.make(d); ref = sf.read(f"{d}/voice.wav")[0]; T = json.load(open(f"{d}/timeline.json"))
    v = np.concatenate([np.zeros(int(LEAD * SR)), a, np.zeros(int(TAIL * SR))]); v = v / np.abs(v).max() * .89
    P = dtw(feats(ref), feats(v)); x, i0 = np.unique(P[:, 0], return_index=True)
    y = np.array([P[P[:, 0] == k, 1].mean() for k in x]) * HOP / SR; at = lambda t: float(np.interp(t, x * HOP / SR, y))
    for l in T["lines"]:
        for w in l["words"]: w["s"], w["e"] = round(at(w["s"]), 3), round(max(at(w["e"]), at(w["s"]) + .06), 3)
        l["s"], l["e"] = l["words"][0]["s"], l["words"][-1]["e"]
    T["total"] = round(len(v) / SR, 3)
    sf.write(f"{ep}/voice.wav", v.astype("float32"), SR); json.dump(T, open(f"{ep}/timeline.json", "w"), indent=1)
    print(f"total {T['total']}s, sped up {tempo:.2f}x")
    for l in T["lines"]: print(f"  {l['id']:10s} {l['s']:6.2f}-{l['e']:6.2f}")


if __name__ == "__main__":
    make(sys.argv[1].rstrip("/"), float(sys.argv[2]) if len(sys.argv) > 2 else 26.0)
