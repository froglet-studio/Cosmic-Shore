"""Two metres of thread, put away in something too small to see.

Every cell of you has the whole of it. It goes twice round a spool, on to the next spool and twice round that, and the spools stack into a coil, and the
coil into a bigger coil, and still any word in it can be found in a minute. In one place it has been let down, because somebody is reading.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "twometres"
SEED = 937
NAME = "Two Metres"
DESCRIPTION = "Two metres of thread are packed round the core, wound twice about every spool, and the spools coil into a tunnel. Fly the tunnel from pole to pole. Halfway along the thread is let down into a ladder, where a small machine is reading it."
ORIGIN = {
    "maker": "every living thing, each time it divides, and it has never once lost the end",
    "today": "a lifeform hands on its element and its form, and keeps no record of who came before",
    "needs": "a lifeform that carries its line's history wound up inside it, which a pilot could let down and read",
}
UP = W.unit(np.array([0.22, 0.30, 0.93]))
EX, EY = W.tangent_pair(UP)
FAR = 790.0                                                               # from the core's middle to the middle of the tunnel
TURNS = 1.75
BORE, PITCH, PER = 184.0, 150.0, 6                                        # the coil of spools: how wide, how steep, how many to a turn
DRUM, TALL = 53.0, 74.0
OPEN = (0.452, 0.565)                                                     # the stretch that is let down


def go(p):
    return np.asarray(p, float)


def line(n=1600):
    """The middle of the tunnel: one thread of a sphere from near one pole to near the other, with the frame that turns least along it."""
    u = np.linspace(0, 1, n)
    lat = -1.12 + 2.24 * u
    lon = math.tau * TURNS * u
    P = FAR * (np.cos(lat) * np.cos(lon))[:, None] * EX + FAR * (np.cos(lat) * np.sin(lon))[:, None] * EY + FAR * np.sin(lat)[:, None] * UP
    P = W.resample(P, 6.0)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    N = [W.unit(P[0] - T[0] * (P[0] @ T[0]))]
    for t in T[1:]:
        N.append(W.unit(N[-1] - t * (N[-1] @ t)))
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    return P, T, np.array(N), s


P, T, N, S = line()
LONG = S[-1]


def frame(s):
    i = int(np.clip(np.searchsorted(S, s), 0, len(S) - 1))
    return P[i], T[i], N[i], np.cross(T[i], N[i])


def spool(w, c, t, out, axle):
    """A drum of two halves on an axle, open down the middle, with the thread one and three quarter times round it. Gives the thread's two ends."""
    m = 9
    for half, team in ((-1, W.TEAMS[0]), (1, W.TEAMS[1])):
        w.part = "blue half" if half < 0 else "red half"
        for j in range(m):
            e = math.tau * (j + 0.25 * half) / m
            d = out * math.cos(e) + t * math.sin(e)
            w.plate(go(c + d * (DRUM - 7) + axle * half * TALL / 4), go(d), go(axle), (math.tau * DRUM / m * 0.86, 13, TALL / 2 * 0.92), team)
    ends = []
    w.part = "thread"
    n, wind = 19, 1.75
    for j in range(n):
        f = (j + 0.5) / n
        e = math.tau * wind * (f - 0.5) + math.pi                         # both ends come away on the outside, so the tunnel stays clear
        d = out * math.cos(e) + t * math.sin(e)
        along = W.unit((-out * math.sin(e) + t * math.cos(e)) * math.tau * wind * 64 + axle * 46)
        w.plate(go(c + d * 64 + axle * 46 * (f - 0.5)), go(d), go(along), (19, 10, math.tau * wind * 64 / n * 0.93), W.TEAMS[2])
        if j in (0, n - 1):
            ends.append(c + d * 66 + axle * 46 * (f - 0.5))
    return ends


def coil(w):
    """The tunnel. Six spools to a turn, each lying on its side so the thread goes round it in line with the tunnel."""
    k, last = 0, None
    while True:
        s = 40 + PITCH * k / PER
        if s > LONG - 40:
            break
        u = s / LONG
        if OPEN[0] < u < OPEN[1]:
            last = None
            k += 1
            continue
        p, t, n, b = frame(s)
        e = math.tau * k / PER + 0.045 * k
        out = n * math.cos(e) + b * math.sin(e)
        axle = np.cross(t, out)
        a, z = spool(w, p + out * BORE, t, out, axle)
        if last is not None:                                             # on to the next one
            w.part = "link"
            q = a - last
            L = np.linalg.norm(q)
            for i in range(3):
                w.plate(go(last + q * (0.10 + 0.80 * (i + 0.5) / 3) + out * 7), go(out), go(q / L), (15, 9, L * 0.80 / 3 * 0.94), W.TEAMS[2])
        last = z
        k += 1


def ladder(w):
    """The thread let down: two rails that turn about each other, pale rungs between them, each rung in two halves that fit only one way."""
    s0, s1 = OPEN[0] * LONG - 30, OPEN[1] * LONG + 30
    n = int((s1 - s0) / 17)
    R = 96.0
    for j in range(n):
        s = s0 + (j + 0.5) * (s1 - s0) / n
        p, t, x, y = frame(s)
        e = math.tau * s / 520
        for side, team in ((0, W.TEAMS[2]), (2.35, W.TEAMS[2])):
            d = x * math.cos(e + side) + y * math.sin(e + side)
            g = W.unit(t * 520 + (-x * math.sin(e + side) + y * math.cos(e + side)) * math.tau * R)
            w.part = "rail"
            w.plate(go(p + d * R), go(d), go(g), (30, 15, math.hypot((s1 - s0) / n, math.tau * R / 520 * (s1 - s0) / n) * 0.93), team)
        if j % 3 == 0:
            a = x * math.cos(e) + y * math.sin(e)
            c = x * math.cos(e + 2.35) + y * math.sin(e + 2.35)
            q = (c - a) * R
            L = np.linalg.norm(q)
            cut = 0.42 if (j // 3 * 7) % 5 < 2 else 0.58
            for lo, hi, dom in ((0.10, cut, W.BLUE), (cut, 0.90, W.BLUE)):
                w.part = "rung"
                w.plate(go(p + a * R + q * (lo + hi) / 2), go(t), go(q / L), (15, 11, L * (hi - lo) * 0.92), dom)


def reader(w):
    """The machine on the ladder: a clamp of two jaws round the rails, and the copy it is making coming away behind it."""
    mid = (OPEN[0] + OPEN[1]) / 2 * LONG
    for i in range(3):
        p, t, x, y = frame(mid + 36 * (i - 1))
        x = W.unit(p - t * (p @ t))
        y = np.cross(t, x)                                               # the gap between the jaws faces out, so the ladder shows through
        r = 158 + (16 if i == 1 else 0)
        m = 20
        for j in range(m):
            e = math.tau * (j + 0.5 * (i % 2)) / m
            if math.cos(e) > 0.45 or math.cos(e) < -0.93:                                   # where the jaws meet
                continue
            d = x * math.cos(e) + y * math.sin(e)
            w.part = "jaw"
            w.plate(go(p + d * r), go(d), go(t), (math.tau * r / m * 0.9, 20, 31), W.TEAMS[0] if math.sin(e) > 0 else W.TEAMS[1])
    p, t, x, y = frame(mid)
    out = W.unit(p)
    side = W.unit(np.cross(out, t))
    Q = np.array([p + out * 190 + t * (-10 - 11 * j) + out * (92 * math.sin(j / 17)) + side * (46 * math.sin(j / 5.2)) for j in range(46)])
    w.part = "copy"
    for j in range(len(Q) - 1):
        g = Q[j + 1] - Q[j]
        c = (Q[j + 1] + Q[j]) / 2
        if np.linalg.norm(c) < 1120:
            w.plate(go(c), go(out), go(W.unit(g)), (20, 10, np.linalg.norm(g) * 0.92), W.BLUE if j % 4 == 0 else W.TEAMS[1])


def build(w):
    coil(w)
    ladder(w)
    reader(w)
    for k in range(24):
        s = LONG * (0.03 + 0.94 * k / 23)
        if OPEN[0] - 0.03 < s / LONG < OPEN[1] + 0.03:
            s = LONG * (0.30 + 0.02 * (k % 4))
        p, t, x, y = frame(s)
        e = 2.4 * k
        d = x * math.cos(e) + y * math.sin(e)
        w.sow(go(p + d * (BORE + 92)), go(d), (W.BED, W.LEDGE, W.CLIMB, W.WATER)[k // 2 % 4])
    land.first(w, "rung", "copy", "jaw", "rail", "link", "thread", "blue half", "red half")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": go(p).round(1).tolist(), "target": go(q).round(1).tolist(), "fov": fov, "up": go(up).round(3).tolist()}


def near(u, r=0.0, e=0.0):
    p, _t, x, y = frame(u * LONG)
    return p + (x * math.cos(e) + y * math.sin(e)) * r


_M = W.unit(near(0.508))
_SIDE = W.unit(np.cross(UP, _M))
SHOTS = {
    "whole": eye(W.unit(_M + _SIDE * 0.75 + UP * 0.62) * 1140, _M * 90, 112),
    "tunnel": eye(near(0.20), near(0.235), 104),
    "ladder": eye(near(0.508) + _M * 250 + _SIDE * 330 + UP * 150, near(0.506), 92),
    "reading": eye(near(0.462, 30), near(0.510), 96),
    "spools": eye(near(0.80) * 1.38 - UP * 60, near(0.83), 92),
}
PARTS = {"nucleus": "Chromatin", "membrane": "Foam", "cytoplasm": ("Helix", "even"), "sky": "Starfield"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Tendril", "element": "Time", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.4},
    {"species": "StarMoss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Plume", "Time"), ("Glasscud", "Time"), ("Wisp", "Space"), ("Spore", "Charge"), ("Isopod", "Mass"))]
HIVES = []
