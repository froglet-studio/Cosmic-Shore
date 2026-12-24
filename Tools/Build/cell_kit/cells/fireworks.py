"""One great shell burst with the core at its middle, and the others were all lit from it. Nothing here falls, because there is no
down: every trail runs straight out, then curls the way the whole display was turning.

Each burst is a kind of its own: the peony, a ball of sparks; the willow, long drooping hair; the ring; the palm, a few thick arms;
the wheel; the crossed one whose sparks each split in four. A burst is one team with a second at its tips.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "fireworks"
SEED = 86
NAME = "The Display"
DESCRIPTION = "Every shell went up at once and the whole sky stopped at its brightest. Shoot through the heart of a burst, ride a long curling trail out of it, and thread the ring beyond."
PARTS = {"nucleus": "Shattered", "membrane": "Roots", "cytoplasm": ("Ash", "streams"), "sky": "Abyss"}
ORIGIN = {
    "maker": "a crystal that was struck too often and went up, and set off every other crystal in reach",
    "today": "a crystal is taken quietly, and what it was worth goes to the taker",
    "needs": "a crystal that bursts and lights its neighbours, so that one shot can run right round a cell",
}
TURN = W.unit(np.array([0.30, 0.85, -0.43]))


def curl(p, a):
    """The whole display turned a little as it went, more the further out."""
    c, s = math.cos(a), math.sin(a)
    return p * c + np.cross(TURN, p) * s + TURN * (TURN @ p) * (1 - c)


def trail(w, c, d, reach, droop, team, tip, wide=15, first=0.12, step=31, swing=0.0):
    """One spark's path from c along d. It bends toward `droop` as it slows; the prisms grow toward the head."""
    P = []
    for t in np.linspace(first, 1, 26):
        q = c + d * reach * (1 - (1 - t) ** 1.8) + droop * reach * t ** 2.6
        q = c + curl(q - c, swing * t * t) if swing else q
        P.append(q)
    keep = []
    for q in P:
        if not 448 < np.linalg.norm(q) < 1140:
            break
        keep.append(q)
    if len(keep) < 5:
        return None
    w.rod(keep, wide, wide * 0.6, step, lambda k, n: W.BLUE if k == n - 1 and n > 6 else (tip if k >= n - 3 else team), normal=TURN, taper=lambda t: 0.45 + 0.75 * t)
    return keep


def great(w):
    """The first burst, from the core itself: ninety arms of two lengths, with a crown at the end of every long one."""
    w.part = "great arm"
    three = W.frame(TURN).T
    for k, d in enumerate(W.fibonacci(96)):
        if k % 3 == 0:
            continue
        t = W.TEAMS[int((math.atan2(three[1] @ d, three[0] @ d) / math.tau + 0.5) * 12) % 3]
        long = k % 3 == 1
        P = []
        for s in np.linspace(0, 1, 40):
            P.append(curl(d * (446 + (640 if long else 330) * (1 - (1 - s) ** 1.7)), 0.85 * s * s))
        P = [q for q in P if np.linalg.norm(q) < 1130]
        w.rod(P, 25 if long else 19, 12, 37, lambda i, n: W.BLUE if i % 7 == 6 else t, normal=TURN, taper=lambda s: 1.2 - 0.6 * s)
        if long:
            e, g = P[-1], W.unit(P[-1] - P[-3])
            u, v = W.tangent_pair(g)
            w.part = "crown"
            for i in range(7):
                a = i * math.tau / 7
                o = u * math.cos(a) + v * math.sin(a)
                w.rod([e + o * 12, e + o * 30 + g * 14, e + o * 42 + g * 2], 9, 7, 17, W.TEAMS[(W.TEAMS.index(t) + 1) % 3], normal=g)
            w.part = "great arm"


def bursts(w):
    rng = np.random.default_rng(SEED)
    spots = []
    for _ in range(9000):
        d = W.unit(rng.normal(size=3))
        r = rng.uniform(150, 215) if len(spots) < 8 else rng.uniform(85, 130)
        p = d * rng.uniform(450 + r, 1140 - r)
        if all(np.linalg.norm(p - q) > (r + s) * 0.98 for q, s in spots):
            spots.append((p, r))
        if len(spots) >= 24:
            break
    for k, (c, r) in enumerate(spots):
        team, tip = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
        kind = k % 6
        ax = W.unit(rng.normal(size=3))
        u, v = W.tangent_pair(ax)
        out = W.unit(c)
        if kind == 0:
            w.part = "peony"
            for i, d in enumerate(W.fibonacci(46)):
                trail(w, c, d, r, out * 0.0, team, tip, 14, 0.34, 27)
        elif kind == 1:
            w.part = "willow"
            for i, d in enumerate(W.fibonacci(38)):
                if d @ out > -0.45:
                    trail(w, c, W.unit(d + out * 0.4), r * 1.1, -out * 0.75, team, tip, 11, 0.16, 28)
        elif kind == 2:
            w.part = "ring"
            for i in range(26):
                a = i * math.tau / 26
                trail(w, c, u * math.cos(a) + v * math.sin(a), r * 1.15, out * 0, team, tip, 17, 0.52, 24)
            for d in W.fibonacci(16):
                w.add(c + d * r * 0.24, W.frame(d), (13, 13, 22), tip)
        elif kind == 3:
            w.part = "palm"
            for d in W.fibonacci(11):
                P = trail(w, c, d, r * 1.1, -out * 0.35, team, tip, 27, 0.08, 29)
                if P:
                    for i in range(8, len(P) - 2, 4):
                        g = W.unit(P[i + 1] - P[i])
                        x, y = W.tangent_pair(g)
                        for h in range(4):
                            o = x * math.cos(h * 1.571 + i) + y * math.sin(h * 1.571 + i)
                            w.add(P[i] + o * 28 + g * 8, W.frame(o + g * 0.6, g), (8, 7, 25), tip)
        elif kind == 4:
            w.part = "wheel"
            for arm in range(9):
                a0 = arm * math.tau / 9
                P = [c + (u * math.cos(a0 + 2.1 * s) + v * math.sin(a0 + 2.1 * s)) * r * (0.18 + 0.95 * s) + ax * 34 * math.sin(math.pi * s) for s in np.linspace(0, 1, 18)]
                P = [q for q in P if 448 < np.linalg.norm(q) < 1140]
                if len(P) > 4:
                    w.rod(P, 21, 9, 28, lambda i, n, arm=arm: W.BLUE if i == n - 1 else W.TEAMS[(k + arm // 3) % 3], normal=ax, taper=lambda s: 0.6 + 0.6 * s)
            for m in (-1, 1):
                w.ring(c, ax, 16, 14, 12, 7, tip, face="out")
        else:
            w.part = "crossed"
            for d in W.fibonacci(14):
                P = trail(w, c, d, r * 0.62, out * 0, team, team, 15, 0.22, 25)
                if not P:
                    continue
                e = P[-1]
                x, y = W.tangent_pair(d)
                for h in range(4):
                    o = W.unit(x * math.cos(h * 1.571) + y * math.sin(h * 1.571) + d * 0.55)
                    trail(w, e, o, r * 0.46, out * 0, tip, tip, 11, 0.18, 21)
        w.sow(c + out * r * 0.16, out, (W.LEDGE, W.BASKET)[k % 2])


def smoke(w):
    """The path each shell climbed on, still hanging: a twist of short dashes back to the core."""
    rng = np.random.default_rng(SEED + 3)
    rm = D.Room(w)
    w.part = "spark"
    n = 0
    for _ in range(9000):
        d = W.unit(rng.normal(size=3))
        p = d * rng.uniform(470, 1130)
        if not rm.free(p, 19, 12):
            continue
        g = W.unit(np.cross(TURN, d) + d * rng.uniform(0.2, 1.4))
        w.add(p, W.frame(g, d), (7, 7, 24), W.TEAMS[n % 3] if n % 6 else W.BLUE)
        n += 1
        if n % 25 == 0:
            rm.see()
        if n >= 520:
            break


def ground(w):
    """Scorched ground: star-shaped marks, big and small, each the shadow of something that went up."""
    rng = np.random.default_rng(SEED + 1)
    spots = []
    for want, r in ((10, 86), (28, 52), (60, 29)):
        got = 0
        for _ in range(5000):
            d = W.unit(rng.normal(size=3))
            if all(math.acos(float(np.clip(d @ e, -1, 1))) * 436 > (r + q) * 0.92 for e, q in spots):
                spots.append((d, r))
                got += 1
                if got == want:
                    break
    for k, (d, r) in enumerate(spots):
        u, v = W.tangent_pair(d)
        n = {86: 13, 52: 9, 29: 6}[r]
        w.part = "scorch"
        for i in range(n):
            a = i * math.tau / n + k
            o = u * math.cos(a) + v * math.sin(a)
            long = r * (0.95 if i % 2 else 0.68)
            P = [W.unit(d * 436 + o * s) * 432 for s in np.linspace(12 + r * 0.12, long, 5)]
            w.rod(P, 5 + r * 0.15, 6, 25, W.TEAMS[k % 3] if i % 2 or r < 40 else W.TEAMS[(k + 1) % 3], normal=W.unit, taper=lambda t: 1.25 - 0.85 * t)
        if r > 40:
            w.ring(d * 434, d, 8 + r * 0.06, 9, 9, 7, W.BLUE, face="axis")
        else:
            w.sow(d * 424, d, (W.BED, W.CLIMB)[k % 2])


def build(w):
    bursts(w)
    great(w)
    ground(w)
    smoke(w)
    B.plots(w, W.WATER, 9, air=(600, 1090))
    room.open_starts(w)


_x, _y = W.tangent_pair(TURN)
SHOTS = {
    "whole": {"pos": (TURN * 1650 - _x * 700 - _y * 750).tolist(), "target": [0, 0, 0], "fov": 62},
    "among": {"pos": (_x * 800 + _y * 200 + TURN * 120).tolist(), "target": (_x * 500 + _y * 850).tolist(), "fov": 90},
    "arms": {"pos": (-_x * 620 + TURN * 260).tolist(), "target": (-_x * 700 - _y * 600 + TURN * 200).tolist(), "fov": 92},
    "low": {"pos": (_y * 540 - TURN * 200).tolist(), "target": (_y * 420 - TURN * 700 + _x * 200).tolist(), "fov": 92},
}
FLORA = [
    {"species": "Thistledown", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.7},
    {"species": "Ocotillo", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Sundew", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
    {"species": "GlowThreads", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.5},
    {"species": "Radiolarian", "element": "Charge", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Charge"), ("Wisp", "Time"), ("Silkmoth", "Time"), ("Swift", "Charge"), ("Spore", "Time"), ("Dragonfly", "Space"))]
HIVES = []
