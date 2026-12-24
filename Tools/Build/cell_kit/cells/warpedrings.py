"""The core wears rings like a planet, but each ring leans a little further than the one inside it, so the whole system is one
slow twist, flat nowhere, that turns from edge-on to face-on as it leaves the core.

The bands are ice: slabs and rubble in close lanes, combed into waves by the small moons that keep the gaps open.
One ring near the wall is braided from three strands. Under it all the core is pocked by what has fallen.
"""
import math

import numpy as np

import detail as D
import room
import world as W

KEY = "warpedrings"
SEED = 73
NAME = "Leaning Rings"
DESCRIPTION = "Ring after ring of ice, each tipped a little further than the last. Skim one flat out, drop through the gap a moon has swept, and come out over a ring that leans the other way."
PARTS = {"nucleus": "Basalt", "membrane": "Cilia", "cytoplasm": ("Snowflake", "layers"), "sky": "River"}
ORIGIN = {
    "maker": "a creature of many hearts that came too near the core and was pulled apart; its prisms never fell",
    "today": "prisms stay where a lifeform left them, for good",
    "needs": "wreckage that spreads along the path its owner was flying, instead of hanging where it died",
}
POLE = W.unit(np.array([0.25, 0.80, 0.55]))
HINGE = W.unit(np.cross(POLE, np.array([0.9, -0.1, 0.4])))
TWIST = math.radians(74)
#         inner  outer  lanes  team
BANDS = [(446, 520, 3, 0), (526, 606, 3, 1), (672, 762, 4, 2), (768, 834, 3, 0), (840, 884, 2, 1), (944, 1008, 3, 2), (1014, 1066, 2, 0)]
MOONS = [(639, 0.6, 1), (914, 2.9, 2), (914, 5.4, 0)]
BRAID = 1112


def tilt(r):
    """The ring at distance r: two directions in its plane and the way its flat side faces."""
    a = TWIST * (r - 450) / 680 - 0.35
    n = POLE * math.cos(a) + np.cross(HINGE, POLE) * math.sin(a)
    return HINGE, np.cross(n, HINGE), n


def at(r, a, h=0.0):
    u, v, n = tilt(r)
    return (u * math.cos(a) + v * math.sin(a)) * r + n * h


def bands(w):
    rng = np.random.default_rng(SEED)
    for b, (r0, r1, lanes, team) in enumerate(BANDS):
        _u, _v, n = tilt((r0 + r1) / 2)                      # one band is one flat sheet
        U, V = HINGE, np.cross(n, HINGE)
        wide = (r1 - r0) / lanes
        arms = 5 + 2 * b
        for j in range(lanes):
            r = r0 + (j + 0.5) * wide
            count = int(math.tau * r / (wide * 1.55))
            for k in range(count):
                a = (k + 0.5 * (j % 2)) * math.tau / count
                o, t = U * math.cos(a) + V * math.sin(a), -U * math.sin(a) + V * math.cos(a)
                wave = math.sin(arms * a - 0.055 * (r - r0) * 2.2)
                if wave < -0.93 and b % 2:                   # torn lanes
                    continue
                w.part = "slab"
                lift = 7 * wave
                dom = W.BLUE if wave > 0.94 else W.TEAMS[(team + (1 if math.sin(3 * a + b) > 0.80 else 0)) % 3]
                w.plate(o * r + n * lift, n + t * 0.16 * math.cos(arms * a), t,
                        (wide * (0.80 + 0.07 * wave), 7 + 3 * wave, math.tau * r / count * 0.86), dom)
                if rng.random() < 0.09:                      # boulders that stand out of the sheet and throw a shadow
                    w.part = "boulder"
                    s = rng.uniform(16, 30)
                    w.add(o * r + n * (lift + 10 + s) * (1 if k % 2 else -1), W.frame(W.unit(rng.normal(size=3)), n), (s, s * 0.8, s * 1.25), W.TEAMS[(team + 1) % 3])
        for k in range(6 if r0 > 600 else 3):
            a = k * math.tau / 6 + b
            o = U * math.cos(a) + V * math.sin(a)
            w.sow(o * (r0 + r1) / 2 + n * 14, n, (W.LEDGE, W.BASKET)[k % 2])


def moons(w):
    for r, a, team in MOONS:
        u, v, n = tilt(r)
        c = at(r, a)
        t = -u * math.sin(a) + v * math.cos(a)
        o = W.unit(c)
        w.part = "moon"
        R = 27.0
        for i in range(5):                                   # a small world in five belts, a ridge round its middle
            th = (i + 0.5) / 5 * math.pi
            m = max(4, int(math.tau * R * math.sin(th) / 17))
            for k in range(m):
                f = k * math.tau / m + i * 0.4
                d = n * math.cos(th) + (o * math.cos(f) + t * math.sin(f)) * math.sin(th)
                w.plate(c + d * R, d, np.cross(n, d) + 1e-6 * o, (15, 7, math.tau * R * math.sin(th) / m * 0.8), W.BLUE if i == 2 else W.TEAMS[team])
        w.part = "wake"                                      # scallops it raises on both shores of its gap
        for m in (-1, 1):
            for k in range(1, 15):
                aa = a + m * (0.07 + 0.055 * k)
                side = m
                q = at(r + side * 21, aa)
                tall = 74 * math.exp(-0.10 * k) * (0.6 + 0.4 * math.cos(k * 1.7))
                nn = tilt(r)[2]
                tt = -u * math.sin(aa) + v * math.cos(aa)
                w.rod([q - nn * tall * 0.5, q + W.unit(q) * side * 7, q + nn * tall * 0.5], 21, 7, 25, W.TEAMS[(team + k // 5) % 3], normal=tt)


def braid(w):
    w.part = "braid"
    u, v, n = tilt(BRAID)
    for m in range(3):
        P = []
        for t in np.linspace(0, math.tau, 330, endpoint=False):
            f = 17 * t + m * math.tau / 3
            rr = BRAID + 25 * math.cos(f) + 11 * math.sin(3 * t)
            P.append((u * math.cos(t) + v * math.sin(t)) * rr + n * (27 * math.sin(2 * f) * 0.7 + 24 * math.sin(2 * t)))
        w.rod(P, 15, 9, 31, lambda i, k, m=m: W.BLUE if i % 13 == 12 else W.TEAMS[m], normal=n, closed=True)


def geysers(w):
    """Ice blown out of the core at the two places no ring crosses: jets that rise, spread and hang like a fountain's head."""
    w.part = "geyser"
    axis = tilt(600)[2]
    u, v = W.tangent_pair(axis)
    for m in (-1, 1):
        for k in range(26):
            a, wide = k * W.GOLDEN, 0.16 + 0.80 * math.sqrt((k + 0.5) / 26)
            o = u * math.cos(a) + v * math.sin(a)
            top = 640 + 470 * (1 - 0.55 * wide)
            P = [(axis * m * math.cos(wide * t) + o * math.sin(wide * t)) * (440 + (top - 440) * math.sin(min(1.0, 1.15 * t) * math.pi / 2)) for t in np.linspace(0.06, 1, 26)]
            for i in range(len(P) - 1):
                g = P[i + 1] - P[i]
                s = 9 + 15 * i / len(P)
                w.add((P[i] + P[i + 1]) / 2, W.frame(g, o), (s, 7, np.linalg.norm(g) * (0.84 - 0.25 * i / len(P))), W.BLUE if i == len(P) - 2 else W.TEAMS[(k + (m > 0)) % 3])
            w.part = "flake"
            q, z = P[-1], W.unit(P[-1])
            e, f = W.tangent_pair(z)
            for s in range(6):                               # each jet ends in one six-armed flake
                b = s * math.pi / 3
                h = e * math.cos(b) + f * math.sin(b)
                w.plate(q + z * 24 + h * 22, z, h, (8, 5, 25), W.TEAMS[(k + (m > 0)) % 3])
            w.part = "geyser"
        w.ring(axis * m * 447, axis * m, 60, 24, 12, 16, W.TEAMS[1 + (m > 0)], face="out")


def falling(w):
    """Streams of rubble drawn off the rings, winding in to the core."""
    w.part = "stream"
    for k in range(12):
        P = []
        for t in np.linspace(0, 1, 60):
            r = 1090 - 640 * t ** 1.3
            n = tilt(r)[2]
            P.append(W.unit(at(r, k * math.tau / 12 + 2.6 * t) / r + n * 0.42 * math.sin(math.pi * t) * (1 if k % 2 else -1)) * r)
        for i in range(0, 59):
            g = P[i + 1] - P[i]
            s = 12 + 7 * math.sin(1.9 * i + k)
            w.add(P[i], W.frame(g + 0.2 * W.unit(P[i]) * math.sin(i) * 20, P[i]), (s, s * 0.7, np.linalg.norm(g) * 0.72), W.BLUE if i % 9 == 8 else W.TEAMS[(k // 2) % 3])


def ground(w):
    """Craters, each a rim of leaning slabs, a peak, and rays of what it threw."""
    rng = np.random.default_rng(SEED + 1)
    spots = []
    for want, apart, r in ((9, 0.62, 62), (22, 0.30, 34), (70, 0.13, 17)):
        for _ in range(4000):
            d = W.unit(rng.normal(size=3))
            if all(math.acos(float(np.clip(d @ e, -1, 1))) > (r + q) / 430 + 0.035 for e, q in spots):
                spots.append((d, r))
                want -= 1
                if not want:
                    break
    for k, (d, r) in enumerate(spots):
        u, v = W.tangent_pair(d)
        team = W.TEAMS[int(np.argmax(np.abs([d @ POLE, d @ HINGE, d @ np.cross(POLE, HINGE)])))]
        n = max(6, int(math.tau * r / 23))
        w.part = "rim"
        for i in range(n):
            a = (i + 0.5) * math.tau / n
            o = u * math.cos(a) + v * math.sin(a)
            L = math.tau * r / n * 0.86
            w.plate(W.unit(d * 429 + o * r) * 436, W.unit(d - o * 0.75), np.cross(d, o), (15 + r * 0.12, 6, L), W.BLUE if r > 50 and i % 4 == 0 else team)
        if r > 30:
            w.part = "peak"
            w.rod([d * 424, d * (430 + r * 0.55)], 13, 13, 18, team, normal=u, taper=lambda t: 1.2 - 0.6 * t)
            w.sow(d * 424 + u * r * 0.5, d, W.BED)
            w.part = "ray"
            for i in range(7 if r > 50 else 4):
                a = i * W.GOLDEN + k
                o = u * math.cos(a) + v * math.sin(a)
                q0 = 1.5 * r + 8
                P = [W.unit(d * 428 + o * s) * 432 for s in np.linspace(q0, q0 + r * 1.2 + 26, 7)]
                w.rod(P, 9, 5, 24, W.TEAMS[(W.TEAMS.index(team) + 1) % 3], normal=W.unit, taper=lambda t: 1.2 - 0.7 * t)
        else:
            w.sow(d * 424, d, (W.CLIMB, W.BED)[k % 2])


def rain(w):
    """Rubble leaking from the innermost ring, falling to the core in long slants."""
    w.part = "rain"
    rng = np.random.default_rng(SEED + 2)
    rm = D.Room(w)
    for k in range(260):
        d = W.unit(rng.normal(size=3))
        r = rng.uniform(470, 1120)
        p = d * r
        n = tilt(r)[2]
        if abs(d @ n) < 0.12 or not rm.free(p, 20):
            continue
        s = rng.uniform(8, 17)
        t = W.unit(np.cross(n, d))
        w.add(p, W.frame(t + d * 0.3, d), (s, s * 0.7, s * 2.1), W.TEAMS[int((math.atan2(d @ np.cross(n, HINGE), d @ HINGE) / math.tau + 0.5) * 3) % 3])


def build(w):
    bands(w)
    braid(w)
    moons(w)
    ground(w)
    geysers(w)
    falling(w)
    rain(w)
    import bodies as B
    B.plots(w, W.WATER, 9, air=(700, 1080))
    room.open_starts(w)


_c = np.cross(POLE, HINGE)
SHOTS = {
    "whole": {"pos": (POLE * 1150 + HINGE * 1300 - _c * 850).tolist(), "target": [0, 0, 0], "fov": 56},
    "skim": {"pos": at(700, 1.3, 46).tolist(), "target": at(705, 2.05, 10).tolist(), "fov": 92},
    "moon": {"pos": at(655, 0.12, 60).tolist(), "target": at(639, 0.6).tolist(), "fov": 80},
    "gap": {"pos": at(925, 4.4, 150).tolist(), "target": at(700, 5.3).tolist(), "fov": 86},
}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.7},
    {"species": "MapLichen", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Radiolarian", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.6},
    {"species": "MossCampion", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.5},
    {"species": "Thistledown", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Welwitschia", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swift", "Space"), ("Swift", "Time"), ("Glasscud", "Time"), ("Wisp", "Mass"), ("Ray", "Time"), ("Dragonfly", "Charge"))]
HIVES = []
