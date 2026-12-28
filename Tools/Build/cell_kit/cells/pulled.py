"""Inside a spider, where the thread is made.

It is kept as a syrup, in a sac, with every molecule lying whichever way it fell. Then there is a pipe, folded three times to fit, and narrower all the way.
In the pipe they have to line up to get along, and by the last bend they are lying side by side and have taken hold of one another, and what comes out of the
tap at the end is not a syrup any more. It is stronger than anything we can make, and it was made at the temperature of a garden. Nothing pushes it. The
spider fixes the end to something and walks away.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "pulled"
SEED = 1069
NAME = "Pulled, Not Pushed"
DESCRIPTION = "Inside a spider, where thread comes from. The core is in the sac, and the silk in there is still a tangle. Go into the pipe with it. The pipe is folded three times and gets narrower all the way, and by the last bend everything round you is lying straight. Out of the tap, turn, and follow the rope across the open side."
ORIGIN = {
    "maker": "a spider, for four hundred million years, at the temperature of a garden",
    "today": "a spider's web is laid whole",
    "needs": "a creature that draws a real thread behind it from a store, and runs out",
}
PIPE, SAC, SILK = W.TEAMS


def at(az, lat, r):
    return np.array([math.cos(az) * math.cos(lat), math.sin(az) * math.cos(lat), math.sin(lat)]) * r


def smooth(P, step):
    """A rounded line through a few points."""
    P = np.array(P, float)
    for _ in range(4):
        Q = [P[0]]
        for a, b in zip(P[:-1], P[1:]):
            Q += [a * 0.75 + b * 0.25, a * 0.25 + b * 0.75]
        P = np.array(Q + [P[-1]])
    return W.resample(P, step)


R = 865.0
KEYS = [np.array([0, 0, 545.0]), np.array([0, 0, 760.0]), at(0.0, 1.30, 930), at(0.0, 0.95, 880), at(0.0, 0.5, R), at(0.0, 0.0, R), at(0.0, -0.5, R), at(0.02, -0.98, R), at(0.45, -1.16, R),
        at(1.02, -0.92, R), at(1.05, -0.5, R), at(1.05, 0.0, R), at(1.05, 0.45, R), at(1.10, 0.90, R), at(1.58, 1.02, R), at(1.98, 0.74, R), at(2.0, 0.3, R), at(2.0, -0.1, R),
        at(2.02, -0.42, R), at(2.25, -0.66, 880), at(2.62, -0.66, 890), at(2.95, -0.56, 900)]
LINE = smooth(KEYS, 50.0)


def bore(s):
    """How wide the pipe is, all the way down it."""
    return 178 - 112 * s ** 0.8


def rope(s):
    """The rope of threads, from the taps, across the open side, to where it is fixed."""
    return at(3.05 + 2.75 * s, -0.56 + 1.15 * s ** 2.2 - 0.34 * math.sin(math.pi * s), 890 + 110 * s ** 2 - 110 * math.sin(math.pi * s))


def build(w):
    rng = w.rng
    n = len(LINE)
    tang = np.gradient(LINE, axis=0)
    tang /= np.linalg.norm(tang, axis=1)[:, None]
    ref = np.array([1.0, 0, 0])
    for m in range(n):                                                    # the pipe: thin plates between hoops, with a long slit on the outside to look in by
        s = m / (n - 1)
        c, ax = LINE[m], tang[m]
        ref = W.unit(ref - ax * (ax @ ref))                               # carried along, so that it does not twist
        y = np.cross(ax, ref)
        r = bore(s)
        k = max(int(math.tau * r / 54), 7)
        up = W.unit(c)
        hoop = m % 6 == 0
        for i in range(k):
            q = math.tau * (i + 0.5 * (m % 2)) / k
            o = ref * math.cos(q) + y * math.sin(q)
            p = c + o * r
            if np.linalg.norm(p) > 1130 or np.linalg.norm(p) < 566:
                continue
            if o @ up > 0.86 and (m // 9) % 2 and not hoop and s < 0.9:
                continue
            w.part = "hoop" if hoop else "pipe"
            w.plate(p, o, ax, (math.tau * r / k * 0.93, 26 if hoop else 11, 45), W.BLUE if hoop else PIPE)
    w.part = "sac"                                                        # the sac: tall cells side by side, each leaking a little into the middle
    for i, d in enumerate(W.fibonacci(960)):
        if d[2] > 0.945 or (d @ at(4.55, 0.02, 1.0) > 0.74):              # the neck, and the open side
            continue
        w.plate(d * 566, d, W.unit(np.cross(d, (0.1, 0, 1.0))), (55, 24 + 14 * ((i * 7) % 5) / 4, 55), W.BLUE if i % 9 == 0 else SAC)
        if i % 3 == 0:
            w.part = "bulb"
            w.plate(d * 612, d, W.unit(np.cross(d, (0.1, 0, 1.0))), (32, 44, 32), SAC)
            w.part = "sac"
    w.part = "rim"
    a = at(4.55, 0.02, 1.0)
    x, y = W.tangent_pair(a)
    T = [W.unit(a * 0.74 + (x * math.cos(q) + y * math.sin(q)) * 0.6726) * 572 for q in np.linspace(0, math.tau, 70)]
    w.rod(np.array(T), 34, 40, 46, W.BLUE, fill=0.96)
    w.part = "tangle"                                                     # the syrup: short lengths, every way at once
    for i, d in enumerate(W.fibonacci(330)):
        u = W.unit(rng.normal(size=3) - d * 0.2)
        u = W.unit(u - d * (u @ d) * 0.75)
        c = d * (478 + 26 * rng.normal() * 0.6)
        bend = np.cross(d, u) * 12
        P = np.array([c - u * 34 + bend, c, c + u * 34 + bend])
        if np.linalg.norm(P, axis=1).min() < 428:
            continue
        w.rod(P, 15, 15, 33, SILK, fill=0.93)
    w.part = "silk"                                                       # and in the pipe, lying straighter and closer the further it goes
    ref = np.array([1.0, 0, 0])
    for m in range(n):
        s = m / (n - 1)
        c, ax = LINE[m], tang[m]
        ref = W.unit(ref - ax * (ax @ ref))
        y = np.cross(ax, ref)
        wild = max(1 - s * 1.5, 0) ** 1.3
        for i in range(9):
            q = math.tau * i / 9 + (1.7 * m if s < 0.25 else 0.45 * m * wild + 0.02 * m)
            o = ref * math.cos(q) + y * math.sin(q)
            u = W.unit(ax + wild * 1.6 * np.cross(ax, rng.normal(size=3)))
            p = c + o * (bore(s) - 27 - 6 * wild)
            if np.linalg.norm(p) < 600 or rng.random() < 0.35 * wild:
                continue
            w.plate(p, o, W.unit(u - o * (u @ o)), (13, 13, 48), SILK)
    # the taps, on their two hills: one long one that this pipe comes to, and the others beside it
    tips = []
    w.part = "tap"
    end, u = LINE[-1], tang[-1]
    spots = [(end, u, 66, 150)]
    for k in range(9):
        az, lat = 2.86 + 0.17 * (k % 3) - 0.10, -0.86 - 0.17 * (k // 3) if k < 6 else -0.24 + 0.0 * k
        if k >= 6:
            az, lat = 2.78 + 0.17 * (k - 6), -0.22
        c = at(az, lat, 900)
        spots.append((c, W.unit(rope(0.10) - c + 0.6 * W.unit(at(3.4, -0.5, 1.0))), 40 + 6 * (k % 3), 116))
    for c, d, r, long in spots:
        x, y = W.tangent_pair(d)
        rows = int(long / 28)
        for m in range(rows):
            t = m / rows
            rr = r * (1 - 0.72 * t)
            k = max(int(math.tau * rr / 24), 5)
            for i in range(k):
                q = math.tau * (i + 0.5 * (m % 2)) / k
                o = x * math.cos(q) + y * math.sin(q)
                w.plate(c + d * 28 * (m + 0.5) + o * rr, W.unit(o + d * 0.4), W.unit(d - o * 0.4), (math.tau * rr / k * 0.9, 11, 26), W.BLUE if m == 0 or m == rows - 1 else SAC)
        tips.append((c + d * (long + 6), d))
    w.part = "thread"                                                     # out they come, and lie together, and are one rope
    for j, (p, d) in enumerate(tips):
        g = math.tau * j / len(tips)
        P = [p, p + d * 60]
        for s in np.linspace(0.13, 1.0, 46):
            c, t = rope(s), W.unit(rope(min(s + 0.01, 1.0)) - rope(max(s - 0.01, 0)))
            a = W.unit(np.cross(t, c))
            b = np.cross(t, a)
            tight = 40 + 150 * max(1 - s / 0.8, 0) ** 1.2 + 150 * max((s - 0.86) / 0.14, 0) ** 1.5
            h = g + 5.2 * s
            P.append(c + (a * math.cos(h) + b * math.sin(h)) * tight)
        w.rod(np.array(P), 15, 15, 46, lambda i, n, j=j: W.BLUE if (i + 5 * j) % 14 == 0 else SILK, fill=0.96)
    w.part = "paste"                                                      # and there it is fixed, with a scribble
    c = rope(1.0)
    d = W.unit(c)
    x, y = W.tangent_pair(d)
    for j in range(5):
        S = np.linspace(0, 1, 40)
        P = np.array([W.unit(c + (x * math.cos(1.26 * j + 0.9 * math.sin(19 * s)) + y * math.sin(1.26 * j + 0.9 * math.sin(19 * s))) * (60 + 230 * s)) * 1105 for s in S])
        w.rod(P, 17, 13, 40, SILK, fill=0.96)
    w.part = "guy"                                                        # strands that hold the sac and the pipe in their places
    for k in range(16):
        d = W.fibonacci(16)[k]
        b = d * 1130
        near = min(range(n), key=lambda i: np.linalg.norm(LINE[i] - b))
        if np.linalg.norm(LINE[near] - b) > 430 or d @ at(4.55, 0.02, 1) > 0.55:
            continue
        e = LINE[near] + W.unit(b - LINE[near]) * (bore(near / n) + 14)
        w.rod(np.array([b, (b + e) / 2 + rng.normal(size=3) * 16, e]), 17, 17, 50, SAC, fill=0.96)
    k = 0
    for t in range(600):
        m = (t * 37) % n
        s = m / (n - 1)
        if s > 0.8 or s < 0.08:
            continue
        o = W.unit(np.cross(tang[m], LINE[m])) * (1 if t % 2 else -1)
        w.sow(LINE[m] + o * (bore(s) + 12), o, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[k // 2 % 4])
        k += 1
        if k == 24:
            break
    land.first(w, "rim", "hoop", "thread", "tap", "silk")
    room.open_starts(w)


def eye(p, q, fov=92, up=(0, 0, 1)):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": list(up)}


_m = int(len(LINE) * 0.30)
SHOTS = {
    "whole": eye(at(4.05, 0.30, 1165), at(4.05, -0.5, 90), 94),
    "back": eye(at(1.35, 0.05, 1140), (0, 0, 0), 112),
    "inside": eye(LINE[_m], LINE[_m + 8], 108, W.unit(LINE[_m]).round(3).tolist()),
    "taps": eye(at(3.55, -0.72, 1120), at(2.9, -0.55, 860), 100),
}
PARTS = {"nucleus": "Spinningwheel", "membrane": "Itiscoming", "cytoplasm": ("Playroom", "streams"), "sky": "Yarnballs"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Tendril", "element": "Charge", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.4},
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PassionFlower", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Weaver", "Space"), ("PeacockSpider", "Time"), ("Trapdoor", "Charge"), ("Silkmoth", "Mass"))]
HIVES = []
