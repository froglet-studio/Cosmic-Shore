"""Music written down: five lines, and marks hung on them, going right round the world and back to the first bar.

The height of a mark is the sound and the way along is the time, so a pilot who keeps to the lines at one speed is reading. The great notes
between the staves have come loose. They are the ones everybody remembers.
"""
import math

import numpy as np

import land
import world as W

KEY = "staves"
SEED = 1091
NAME = "From the Top"
DESCRIPTION = "Sheet music with no sheet. Four staves loop round the whole world with their notes strung along them like birds on wires. Fly between the lines in time, slip under a slur, go round the great clef, and take it again from the top."
ORIGIN = {
    "maker": "singers that wrote the song on the air so as not to lose it",
    "today": "calls here are heard and leave nothing behind (Docs/AudioSystem)",
    "needs": "a sound that stays where it was sung",
}
H = W.frame([0.49, 0.42, 0.76], [0.8, 0.3, -0.6])
G0, GAP = 456.0, 21.0
# the axis each stave goes round, its middle height, how far it swings up and down, and how often
ROADS = [((0.15, 0.10, 1.0), 640, 60, 3), ((1.0, 0.25, 0.10), 800, 80, 2), ((-0.2, 1.0, 0.25), 930, 70, 3), ((0.6, -0.55, 0.6), 1040, 38, 4)]
CLEF = [(0.05, -0.16), (0.20, -0.02), (0.10, 0.20), (-0.18, 0.20), (-0.34, -0.02), (-0.24, -0.30), (0.06, -0.40), (0.36, -0.26), (0.42, 0.04), (0.20, 0.36), (-0.06, 0.62), (-0.16, 0.92), (-0.04, 1.24), (0.10, 1.34), (0.20, 1.14),
        (0.14, 0.80), (0.06, 0.20), (0.14, -0.50), (0.18, -0.82), (0.02, -1.02), (-0.18, -0.92), (-0.16, -0.74)]


def smooth(P, n=8):
    P = np.array(P, float)
    P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(P) - 2):
        for t in np.linspace(0, 1, n, endpoint=False):
            a, b, c, d = P[i - 1:i + 3]
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [P[-2]])


CURL = smooth(CLEF)


def road(j):
    ax, r, swing, m = ROADS[j]
    ax = W.unit(H @ np.array(ax))
    a, b = W.tangent_pair(ax)

    def at(e, v=0.0, lift=0.0):
        """The place at the angle e, v gaps up the page and `lift` off it; and the way along, the way up the page, and the way out of it."""
        d = W.unit(a * math.cos(e) + b * math.sin(e) + ax * 0.16 * math.sin(m * e + j))
        q = W.unit(a * math.cos(e + 0.01) + b * math.sin(e + 0.01) + ax * 0.16 * math.sin(m * (e + 0.01) + j))
        h, h2 = (r + swing * math.sin(m * x + 2 * j) for x in (e, e + 0.01))
        go = W.unit(q * h2 - d * h)
        lean = 0.75 * math.sin(m * e * 0.5 * 2 + 1.3 * j)        # the page turns over a little as it goes
        up = W.unit(d - go * (d @ go))
        s = np.cross(go, up)
        up = up * math.cos(lean) + s * math.sin(lean)
        n = np.cross(go, up)
        return d * h + up * v * GAP + n * lift, go, up, n
    return at, r


def note(w, p, go, up, n, s, team, kind, down=False, flag=0):
    """A head leaning a little uphill, open or filled, a stem, and flags."""
    k = 1 if not down else -1
    x = W.unit(go + 0.42 * up)
    y = np.cross(n, x)
    w.part = "head"
    if kind == 0:                                                # filled: three plates across
        for i, (wd, ln) in enumerate(((0.52, 1.02), (0.52, 1.45), (0.52, 1.02))):
            w.plate(p + y * (i - 1) * 0.56 * s, n, x, (wd * s, 0.62 * s, ln * s), team)
    else:
        for i in range(8):
            e = math.tau * i / 8
            o = x * math.cos(e) * 0.86 + y * math.sin(e) * 0.60
            t = -x * math.sin(e) * 0.86 + y * math.cos(e) * 0.60
            w.plate(p + o * s, n, t, (0.27 * s, 0.6 * s, 0.50 * s), team)
    if kind == 2:
        return None
    foot = p + go * 0.86 * s * k
    top = foot + up * k * 3.5 * s
    w.part = "stem"
    w.rod([foot + up * k * 0.45 * s, top], 0.19 * s, 0.3 * s, 1.2 * s, team, normal=n, fill=0.95)
    for i in range(flag):
        r = top - up * k * 0.85 * s * i
        pts = [r + go * (0.10 + 1.15 * math.sin(2.2 * t)) * s - up * k * 2.1 * t * s for t in np.linspace(0.06, 1, 14)]
        w.part = "flag"
        w.rod(np.array(pts), 0.46 * s, 0.3 * s, 0.62 * s, team, normal=n, fill=0.92, taper=lambda t: 1.25 - 0.8 * t)
    return top


def stave(w, j):
    at, r = road(j)
    n = 400
    E = np.linspace(0, math.tau, n, endpoint=False)
    w.part = "stave"
    for v in range(-2, 3):
        w.rod(np.array([at(e, v)[0] for e in E]), 3.6, 5, 38, W.BLUE, normal=lambda q: W.tangent_pair(W.unit(q))[0], fill=0.96, closed=True)
    bars = max(8, round(math.tau * r / 330))
    rng = np.random.default_rng(SEED + j)
    team, other, third = (W.TEAMS[(j + i) % 3] for i in range(3))
    for b in range(bars):
        e0, e1 = math.tau * b / bars, math.tau * (b + 1) / bars
        p, go, up, nn = at(e0)
        w.part = "bar"
        w.plate(p, nn, up, (5, 8, 4 * GAP), other)
        if b == 0:                                               # the beginning and the end: a double bar, dots, and the clef
            w.plate(p - go * 14, nn, up, (12, 9, 4 * GAP), other)
            for z in (-0.5, 0.5):
                w.plate(p + up * z * GAP + go * 14, nn, up, (8, 7, 8), other)
            c, g, u, m = at(e0 + 74 / r)
            w.part = "clef"
            w.rod(np.array([c + g * q[0] * 62 + u * (q[1] * 62 - 7) + m * (20 + 9 * math.sin(9 * i / len(CURL))) for i, q in enumerate(CURL)]), 10, 11, 15, third, normal=lambda q: m, fill=0.93)
            continue
        kind = int(rng.integers(5))
        colour = (team, team, third)[b % 3]
        tune = np.clip(np.cumsum(rng.integers(-2, 3, 8)) + int(rng.integers(-1, 2)), -4, 4) / 2
        if kind == 0:                                            # one long note, or a chord
            for i, v in enumerate((-1.5, 0, 1.5)):
                p, go, up, nn = at((e0 + e1) / 2, v, 14)
                note(w, p, go, up, nn, GAP * 0.92, colour, 2)
        elif kind == 1:                                          # two halves
            for i in range(2):
                p, go, up, nn = at(e0 + (e1 - e0) * (0.3 + 0.42 * i), tune[i], 14)
                note(w, p, go, up, nn, GAP * 0.92, colour, 1, tune[i] > 0)
        elif kind == 2:                                          # four, the last with a flag
            for i in range(4):
                p, go, up, nn = at(e0 + (e1 - e0) * (0.17 + 0.22 * i), tune[i], 14)
                note(w, p, go, up, nn, GAP * 0.92, colour, 0, tune[i] > 0, 2 if i == 3 else 0)
        else:                                                    # six under a beam
            m = 6
            V = tune[:m]
            tops = []
            for i in range(m):
                p, go, up, nn = at(e0 + (e1 - e0) * (0.14 + 0.143 * i), V[i], 14)
                h = 3.4 + (V[0] + (V[-1] - V[0]) * i / (m - 1)) - V[i]
                x = p + go * 0.80 * GAP
                a = W.unit(go + 0.42 * up)
                y = np.cross(nn, a)
                w.part = "head"
                for q, ln in ((-1, 0.98), (0, 1.38), (1, 0.98)):
                    w.plate(p + y * q * 0.52 * GAP, nn, a, (0.48 * GAP, 0.6 * GAP, ln * GAP), colour)
                w.part = "stem"
                top = x + up * max(2.0, h) * GAP
                w.rod([x + up * 0.5 * GAP, top], 4, 6, 24, colour, normal=nn, fill=0.95)
                tops.append((top, nn, up))
            w.part = "beam"
            for q in range(2):
                w.rod(np.array([t + u * (-11 * q) for t, _, u in tops]), 7.5, 8, 26, colour, normal=lambda _c, u=tops[2][2]: u, fill=0.95)
        if b % 3 == 1:                                           # a slur over two bars
            pts = []
            for t in np.linspace(0, 1, 40):
                p, go, up, nn = at(e0 + (e1 - e0) * (0.2 + 1.6 * t), -3.0 - 2.6 * math.sin(math.pi * t))
                pts.append(p)
            w.part = "slur"
            w.rod(np.array(pts), 8, 7, 26, other, normal=lambda q: q, fill=0.93, taper=lambda t: 0.45 + 0.75 * math.sin(math.pi * t))


def loose(w):
    """The great ones that have come off the page."""
    n = 0
    for m, d in enumerate(W.fibonacci(52) @ H.T):
        r = 590 + 440 * ((m * 0.618) % 1.0)
        c = d * r
        clear = True
        for j in range(4):
            at, _ = road(j)
            q = np.array([at(e)[0] for e in np.linspace(0, math.tau, 90)])
            clear &= np.linalg.norm(q - c, axis=1).min() > 118
        if not clear or n > 15:
            continue
        a, b = W.tangent_pair(d)
        go = a * math.cos(2.4 * m) + b * math.sin(2.4 * m)
        up = W.unit(d + 0.35 * np.cross(d, go) * math.sin(m))
        go = W.unit(go - up * (go @ up))
        nn = np.cross(go, up)
        team = W.TEAMS[n % 3]
        s = 30 + 9 * math.sin(3 * m)
        c = c - up * 1.4 * s
        if n % 4 == 3:                                           # a pair under one beam
            for z in (0, 1):
                p = c + go * (z * 2.6 - 1.3) * s + up * z * 0.35 * s
                t = note(w, p, go, up, nn, s, team, 0)
                w.part = "beam"
                if z == 0:
                    t0 = t
            for q in range(3):
                w.plate(t0 + (t - t0) * (q + 0.5) / 3 - up * 0.1 * s, up, t - t0, (0.36 * s, 0.6 * s, np.linalg.norm(t - t0) / 3 * 0.94), team)
        else:
            note(w, c, go, up, nn, s, team, 1 if n % 4 == 2 else 0, False, (1, 2, 0)[n % 4])
        n += 1


def paper(w):
    """The page itself is the ground, ruled in fives and still empty."""
    rows = 41
    for j in range(rows):
        la = math.pi * ((j + 0.5) / rows - 0.5) * 0.985
        if j % 6 == 5:
            for i in range(max(3, round(math.tau * math.cos(la) * G0 / 105))):
                e = math.tau * i / max(3, round(math.tau * math.cos(la) * G0 / 105))
                d = H @ np.array([math.cos(la) * math.cos(e), math.cos(la) * math.sin(e), math.sin(la)])
                w.sow(d * G0, d, (W.BED, W.CLIMB, W.WATER)[(i + j) % 3])
            continue
        n = max(4, round(math.tau * math.cos(la) * G0 / 36))
        for i in range(n):
            e = math.tau * (i + 0.5) / n
            d = H @ np.array([math.cos(la) * math.cos(e), math.cos(la) * math.sin(e), math.sin(la)])
            t = H @ np.array([-math.sin(e), math.cos(e), 0.0])
            w.part = "paper"
            w.plate(d * (G0 - 5), d, t, (15, 7, math.tau * math.cos(la) * G0 / n * 0.94), W.TEAMS[(j // 6) % 3] if i % 12 == 0 else W.BLUE)


def build(w):
    for j in range(4):
        stave(w, j)
    loose(w)
    paper(w)
    land.first(w, "clef", "head", "stem", "beam", "flag", "bar", "slur", "stave")


def by(j, e, along, out, up, fov=86):
    at, r = road(j)
    p, go, u, n = at(e)
    return {"pos": (p + go * along + n * out + u * up).tolist(), "target": (p + go * 40).tolist(), "fov": fov, "up": u.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 24, "radius": 960, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "clef": by(1, 0.12, -40, 230, 40),
    "bars": by(2, 1.3, -130, 200, 50),
    "between": by(1, 2.4, -190, 48, 6, 96),
    "low": by(0, 3.6, -120, 210, 30),
}
PARTS = {"nucleus": "MusicBox", "membrane": "Score", "cytoplasm": ("Schoolroom", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Trumpet", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Foxglove", "element": "Time", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.5},
    {"species": "Calla", "element": "Mass", "count": 4, "cap": 7, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Time", 9), ("Hummingbird", "Space", 5), ("Firefly", "Charge", 6), ("Beetle", "Mass", 4))]
HIVES = []
