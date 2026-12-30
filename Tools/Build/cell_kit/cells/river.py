"""One river that runs round the world and into itself, high over the country it drains.

It is cut the way rivers cut: the outside of every bend is a cliff, the inside a beach, and the deep water keeps to the cliff. A pilot
flies down the bed as down a flume. Springs near the sky feed it by five steep streams, it spills over in falls to the ground,
and the ground is all gravel bars, each shaped by the current that goes round it.
"""
import math

import numpy as np

import detail
import land
import world as W

KEY = "river"
SEED = 163
NAME = "Riverrun"
DESCRIPTION = "One river runs round the world and back into itself. Race down its bed between cliff and beach, bend after bend, climb a side stream to its spring, or go over the edge with a waterfall."
ORIGIN = {
    "maker": "a stream of loose prisms that never stopped, and wore the outside of its bends away and laid what it took on the inside",
    "today": "a prism is laid or eaten whole and nothing wears (ECOSYSTEM 41.3.3); trails stay where a vessel left them",
    "needs": "mass that moves along a line, and takes from what it runs against to leave it where it runs slow",
}
GROUND = 450.0
E1 = W.unit([0.9, 0.35, -0.25])
E3 = W.unit(np.cross(E1, [0.1, 0.3, 1.0]))
E2 = np.cross(E3, E1)
TURNS = 6                                                                 # bends in one lap
N = 1600


def course():
    """The river's middle line: a seam round the ball, with bends that lean downstream as real ones do."""
    u = np.linspace(0, math.tau, N, endpoint=False)
    p = TURNS * u
    off = 0.125 * np.sin(p + 0.25 * np.sin(p)) * (1 + 0.15 * np.sin(3 * u + 1))
    lat = 0.74 * np.sin(2 * u) + off
    lon = u + 0.03 * np.sin(2 * p)
    d = np.cos(lat)[:, None] * (np.cos(lon)[:, None] * E1 + np.sin(lon)[:, None] * E2) + np.sin(lat)[:, None] * E3
    return W.unit(d) * (775 + 85 * np.sin(3 * u + 0.6))[:, None]


C = course()
GO = W.unit(np.roll(C, -3, 0) - np.roll(C, 3, 0))
UP = W.unit(C - GO * (C * GO).sum(1)[:, None])
SIDE = np.cross(GO, UP)
S = np.r_[0, np.cumsum(np.linalg.norm(np.roll(C, -1, 0) - C, axis=1))]
LONG = S[-1]
_bend = ((np.roll(GO, -8, 0) - np.roll(GO, 8, 0)) * SIDE).sum(1) / (16 * LONG / N) * 200
BEND = np.convolve(np.r_[_bend[-40:], _bend, _bend[:40]], np.ones(41) / 41, "same")[40:-40]
BEND = np.clip(BEND, -1, 1)                                               # which way it turns here, and how hard: -1..1


def at(s, x, h):
    """s along the river, x across it (-1..1 is the water, beyond is bank), h above the water line."""
    q = (s % LONG) / LONG * N
    i, f = int(q) % N, q - int(q)
    j = (i + 1) % N
    mix = lambda a: a[i] * (1 - f) + a[j] * f
    half = 74 + 6 * math.sin(s / 260)
    return mix(C) + W.unit(mix(SIDE)) * x * half + W.unit(mix(UP)) * h


def bend(s):
    return float(BEND[int((s % LONG) / LONG * N) % N])


def shape(s, x):
    """The river's section: height of bed and bank at x. x > 0 is the side it turns toward when bend is positive."""
    b = bend(s)
    inner = x * (1 if b > 0 else -1)                                     # > 0 on the beach side
    k = min(1, abs(b) * 1.5)
    if abs(x) <= 1:
        return -30 * (1 - x * x) * (1 - 0.55 * k * inner) - 8
    t = abs(x) - 1
    if inner > 0:
        return t * (58 * (1 - k) + 14 * k) + 5 * math.sin(9 * t)          # beach
    return 150 * k * min(1, t / 0.30) ** 0.7 + t * 34 + 75 * k * max(0, t - 0.55) / 0.35 + 20 * (1 - k)         # cliff


SPILLS = [LONG * q for q in (0.035, 0.235, 0.44, 0.63, 0.845)]
gap = lambda s, w=58: any(abs((s - g + LONG / 2) % LONG - LONG / 2) < w for g in SPILLS)
low = lambda s: -1 if bend(s) > 0 else 1                                  # the cliff side: here the water breaks through


COLUMNS = np.r_[-1.90, -1.67, -1.45, -1.24, np.linspace(-0.98, 0.98, 8), 1.24, 1.45, 1.67, 1.90]


def bed(w):
    """Bed and banks, drawn as the water draws them: unbroken strands that run with it, wide apart outside a bend and close inside."""
    fine = np.linspace(0, LONG, 1400)
    for c, x in enumerate(COLUMNS):
        P = np.array([at(s, x, shape(s, x)) for s in fine])
        run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        n = round(run[-1] / 38)
        for i in range(n):
            s = float(np.interp((i + 0.5 * (c % 2) + 0.25) * run[-1] / n, run, fine))
            if gap(s) and x * low(s) > 0.9:
                continue
            water, inner = abs(x) < 1, x * bend(s) > 0
            if water and (i + 3 * c) % 23 == 0 and 5 < c < 10:                 # holes in the bed, to drop out through
                continue
            reach = s / LONG * 2 * TURNS                                     # one colour a bend, and the next bend's on the far bank
            k = int(reach + 0.25) % 3
            along = at(s + 8, x, shape(s + 8, x)) - at(s - 8, x, shape(s - 8, x))
            across = at(s, x + 0.05, shape(s, x + 0.05)) - at(s, x - 0.05, shape(s, x - 0.05))
            wide = np.linalg.norm(across) / 0.10 * (0.28 if water else 0.21)
            if water:
                w.part, dom = "bed", W.BLUE if c in (6, 9) else W.TEAMS[k]
            elif inner:
                w.part, dom = "beach", W.TEAMS[(k + 1) % 3]
            else:
                w.part, dom = "cliff", W.TEAMS[(k + 2) % 3] if abs(x) != 1.45 else W.TEAMS[k]
            w.plate(at(s, x, shape(s, x)), np.cross(along, across), along, (min(48, wide * 0.84), 6, run[-1] / n * 0.87), dom)
    for i in range(96):
        s = LONG * i / 96
        for side in (-1, 1):
            if not gap(s, 90):
                q = at(s, side * 1.45, shape(s, side * 1.45) + 9)
                w.sow(q, W.unit(q), W.BED if side * bend(s) > 0 else W.LEDGE)


def current(w):
    """Threads of quick water over the bed, crossing to the outside of each bend, and the rocks that part them."""
    w.part = "current"
    for k in range(3):
        s = k * 97.0
        while s < LONG - 60:
            L = 150 + 70 * math.sin(s * 0.013 + k)
            x0 = (k - 1) * 0.42
            path = []
            for t in np.linspace(0, 1, 9):
                q = s + L * t
                x = np.clip(x0 - 0.34 * bend(q), -0.85, 0.85)
                path.append(at(q, x, shape(q, x) + 26 + 7 * math.sin(q / 23 + k)))
            w.rod(path, 9, 4, 27, W.BLUE if k == 1 else W.TEAMS[(int(s / 400) + k) % 3], normal=lambda c: c, taper=lambda t: 0.4 + 0.8 * math.sin(math.pi * t), fill=0.8)
            s += L + 95


def streams(w):
    """Five side streams, from a spring under the sky down to the river by steps."""
    for k in range(5):
        s = LONG * (0.13 + k / 5)
        end = at(s, low(s) * -1.75, shape(s, -1.75 * low(s)) + 34)
        d1 = W.unit(end)
        i = int(s / LONG * N) % N
        d0 = W.unit(d1 - low(s) * SIDE[i] * 0.95 + GO[i] * -0.45)
        n = W.unit(np.cross(d0, d1))
        r1 = np.linalg.norm(end)

        def mid(t, d0=d0, d1=d1, n=n, r1=r1):
            a = W.unit(d0 * (1 - t) + d1 * t) + n * 0.075 * math.sin(3.0 * math.tau * t) * math.sin(math.pi * t) ** 0.5
            drop = 1 - (math.floor(t * 6) + min(1, (t * 6 % 1) * 4)) / 6 if t < 1 else 0          # pools and steps
            return W.unit(a) * (r1 + (1090 - r1) * drop)
        T = np.linspace(0, 1, 60)
        P = [mid(t) for t in T]
        own, other = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
        for x, h, dom in ((-34, 13, own), (-17, 0, other), (0, -4, W.BLUE), (17, 0, other), (34, 13, own)):
            line = []
            for j, c in enumerate(P):
                go = W.unit(P[min(59, j + 1)] - P[max(0, j - 1)])
                side = W.unit(np.cross(go, c))
                line.append(c + side * x * (0.75 + 0.5 * T[j]) + W.unit(c) * h)
            w.part = "stream"
            w.rod(line, 15, 5, 30, dom, normal=lambda c, x=x: c, fill=0.84)
        w.part = "spring"                                                  # the stones it comes out from under
        top, u, v = P[0], *W.tangent_pair(P[0])
        for r, h, m in ((56, 6, 9), (70, 26, 11)):
            for j in range(m):
                a = math.tau * (j + 0.5 * (r > 60)) / m
                g = u * math.cos(a) + v * math.sin(a)
                if g @ W.unit(P[6] - P[0]) < 0.55:
                    w.plate(top + g * r + W.unit(top) * h, g, W.unit(top), (30, 9, 24), own if j % 2 else other)
        w.sow(top + W.unit(top) * 18, W.unit(top), W.BED)


def falls(w):
    """Where the river breaks its cliff it goes over, a curtain wide enough to fly behind, into a plunge pool."""
    for k, s in enumerate(SPILLS):
        side = low(s)
        own = W.TEAMS[k % 3]
        lip = [at(s + q, side * 1.02, -4) for q in np.linspace(-46, 46, 7)]
        out = W.unit(at(s, side * 2, 0) - at(s, side, 0))
        w.part = "fall"
        for j, c in enumerate(lip):
            down = np.linalg.norm(c) - GROUND - 10
            path = [W.unit(c + out * (26 + 95 * math.sqrt(t))) * (np.linalg.norm(c) - down * t ** 1.5) for t in np.linspace(0, 1, 24)]
            w.rod(path, 12, 4, (33, 41, 37)[j % 3], W.BLUE if j % 3 == 0 else own if j % 3 == 1 else W.TEAMS[(k + 1) % 3], normal=out, fill=0.8)
        foot = W.unit(c0 := (lip[3] + out * 121))
        w.part = "pool"
        for i, r in enumerate((62, 88, 116)):
            w.ring(foot * (GROUND + 2 + 3 * i), foot, r, 14, 5, round(math.tau * r / 29), W.BLUE if i == 1 else own, face="axis")
        w.sow(foot * (GROUND + 6), foot, W.WATER)


FEET = [W.unit(at(s, low(s) * 1.02, -4) + W.unit(at(s, low(s) * 2, 0) - at(s, low(s), 0)) * 121) for s in SPILLS]


def bars(w):
    """The ground: gravel bars like long leaves, each lying along the current, the small ones filling in between the large."""
    run = detail.wander(SEED, 1.7, lean=E3)
    rng = np.random.default_rng(SEED)
    laid = np.zeros((0, 4))
    w.part = "bar"
    for size, tries in ((0.23, 260), (0.14, 1400), (0.085, 2600)):
        for d in W.unit(rng.normal(size=(tries, 3))):
            if any(d @ f > math.cos(0.30 + size * 0.5) for f in FEET):
                continue
            if len(laid) and (np.arccos(np.clip(laid[:, :3] @ d, -1, 1)) < 0.72 * (laid[:, 3] + size)).any():
                continue
            laid = np.vstack([laid, [*d, size]])
            g = run(d)
            q = np.cross(d, g)
            k = len(laid)
            own = W.TEAMS[k % 3]
            for ring, dom in ((1.0, own), (0.52, W.TEAMS[(k + 1) % 3])):
                if ring < 1 and size < 0.1:
                    continue
                for side in (-1, 1):
                    path = [W.unit(d + g * size * ring * (t - 0.12 * math.cos(math.pi * t / 2)) * 0.92 + q * side * size * ring * 0.40 * (math.cos(math.pi * t / 2) ** 0.8 * (1 - 0.30 * t) + 0.05))
                            * (GROUND + (16 if ring < 1 else 3)) for t in np.linspace(-0.88, 0.88, 13)]
                    w.rod(path, 15 if size > 0.1 else 11, 5, 30 if size > 0.1 else 22, dom, normal=lambda c: c)
            if size > 0.1:
                w.sow(d * (GROUND + (22 if size > 0.2 else 14)), d, W.BASKET if k % 3 == 0 else W.BED)
    w.part = "ripple"                                                      # quick water round their heads
    for i, (x, y, z, size) in enumerate(laid[: 60]):
        d = np.array((x, y, z))
        g, q = run(d), np.cross(d, run(d))
        path = [W.unit(d - g * size * (1.22 - 0.35 * a * a) + q * size * 0.5 * a) * (GROUND + 2) for a in np.linspace(-1, 1, 9)]
        w.rod(path, 8, 4, 21, W.BLUE, normal=lambda c: c)


def pads(w):
    """Great lily pads that the river has let go of: discs with a turned-up rim and one notch, afloat in the air beside it."""
    room = detail.Room(w)
    laid = 0
    for i in range(700):
        s, x = LONG * ((i * 0.6180339) % 1), (1 if i % 2 else -1) * (2.5 + 1.3 * ((i * 0.37) % 1))
        c = at(s, x, -90 + 260 * ((i * 0.7548) % 1))
        r = 30 + 26 * ((i * 0.41) % 1)
        if not 520 < np.linalg.norm(c) < 1090 or not room.free(c, r + 16):
            continue
        up = W.unit(W.unit(c) + 0.25 * W.unit(at(s, 0, 0) - c))
        u, v = W.tangent_pair(up)
        own = W.TEAMS[laid % 3]
        w.part = "pad"
        m = max(9, round(math.tau * r / 21))
        for j in range(1, m):                                              # j = 0 is the notch
            a = math.tau * j / m
            g = u * math.cos(a) + v * math.sin(a)
            w.plate(c + g * r * 0.64, up, g, (r * 0.34 * math.tau / m * 0.95, 4, r * 0.55), own)
            w.plate(c + g * (r * 1.02) + up * 7, g - up * 0.35, np.cross(up, g), (13, 4, math.tau * r / m * 0.80), W.BLUE if j % 2 else W.TEAMS[(laid + 1) % 3])
        w.rod([c - up * (8 + 90 * t) + u * 18 * math.sin(4 * t) for t in np.linspace(0, 1, 7)], 6, 5, 19, own, normal=u, taper=lambda t: 1.2 - 0.8 * t)
        if laid % 2 == 0:
            w.sow(c + up * 7, up, W.CLIMB)
        laid += 1
        room.see()
        if laid >= 46:
            break


def build(w):
    bed(w)
    falls(w)
    streams(w)
    current(w)
    bars(w)
    pads(w)
    water, green, rock = W.TEAMS
    detail.paint(w, bed=water, stream=water, pool=water, fall=water, current=water, beach=green, pad=green, bar=green, cliff=rock, spring=rock)


def ride(q, x, h, q2, x2, h2, fov=84):
    p = at(LONG * q, x, h)
    return {"pos": p.tolist(), "target": at(LONG * q2, x2, h2).tolist(), "fov": fov, "up": W.unit(p).tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 30, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "bed": ride(0.295, 0.0, 40, 0.36, 0.0, 10),
    "bend": ride(0.49, 0.4, 250, 0.57, 0.0, -30, 74),
    "fall": ride(0.24, 3.6 * low(LONG * 0.235), -40, 0.235, low(LONG * 0.235), -120, 86),
    "stream": ride(0.33, -2.6 * low(LONG * 0.33), 200, 0.352, 0.0, 20, 80),
}
PARTS = {"nucleus": "Pleasedonotgetup", "membrane": "Cataract", "cytoplasm": ("Glide", "streams"), "sky": "Lighthouses"}
FLORA = [
    {"species": "GiantPad", "element": "Mass", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Papyrus", "element": "Time", "count": 9, "cap": 13, "sites": W.BED, "scale": 1.0},
    {"species": "Cattail", "element": "Space", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.0},
    {"species": "TravellersPalm", "element": "Time", "count": 5, "cap": 7, "sites": W.BASKET, "scale": 1.0},
    {"species": "BeardLichen", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Crocodile", "Mass", 3), ("Koi", "Time", 6), ("Platypus", "Charge", 3), ("WaterStrider", "Space", 5), ("Crayfish", "Mass", 4), ("Sawfish", "Charge", 3), ("Dragonfly", "Time", 4))]
HIVES = []
