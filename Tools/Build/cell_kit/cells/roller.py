"""A scarab has the core for its ball. It is rolling it backwards with its hind legs, head down, wing cases just parting, and the ball
has picked up a skin of straw from everywhere it has been.

It steers by the river of stars overhead, as they do, so the cell has one: a broad band of them, thick down the middle, and the beetle
is lined up on it exactly.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "roller"
SEED = 112
NAME = "The Roller"
DESCRIPTION = "A giant scarab is rolling the core home by starlight. Slip under its belly between six toothed legs, skim the wound straw of the ball, and follow the river of stars."
PARTS = {"nucleus": "Beetleball", "membrane": "Glyphs", "cytoplasm": ("Tether", "even"), "sky": "Pyramids"}
ORIGIN = {
    "maker": "a living beetle that takes the brightest thing in any cell for its own and starts for home with it",
    "today": "the core stays where it is, whatever happens round it",
    "needs": "a core that can be pushed: the whole cell turning slowly under everyone as the beetle walks",
}
OUT = W.unit(np.array([0.30, 0.62, 0.72]))               # from the core to the beetle
HEAD = W.unit(np.cross(W.unit(np.array([0.95, -0.15, -0.2])), OUT))
S = np.cross(OUT, HEAD)
CASE, BELLY, LEG = W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]


def arc(a, r, s=0.0):
    """a radians toward the head from over the ball's top."""
    return (OUT * math.cos(a) + HEAD * math.sin(a)) * r + S * s


BODY = B.Body(lambda q: arc(0.80 - 1.55 * q, 830), [(0, 60), (0.08, 150), (0.24, 222), (0.33, 225), (0.60, 268), (0.85, 200), (1, 70)],
              [(0, 45), (0.08, 80), (0.24, 128), (0.33, 128), (0.60, 172), (0.85, 128), (1, 45)])


def beetle(w):
    # the belly: plates in rings, drawn close under the case
    w.part = "belly"
    BODY.lay(w, 22, 46, lambda s, f, i, k: W.BLUE if i % 4 == 3 else BELLY, thick=15, first=0.30, last=0.99, skip=lambda s, f, i, k: abs(f) < 1.75)
    # the shield behind the head: one smooth dome with a groove down it
    w.part = "shield"
    BODY.lay(w, 7, 42, lambda s, f, i, k: W.BLUE if i == 6 else CASE, thick=13, first=0.075, last=0.315, stagger=0.5, skip=lambda s, f, i, k: abs(f) > 2.0 or abs(f) < 0.07)
    # the wing cases: each half swung out a little about its shoulder, ribbed along its length
    hinge = BODY.at(0.33, 0, 8)
    for m in (-1, 1):
        ax = W.unit(BODY.frame(0.33)[2])
        turn = 0.24 * m
        lift = 0.10

        def swing(p, m=m, ax=ax, turn=turn):
            v = p - hinge
            v = v * math.cos(turn) + np.cross(ax, v) * math.sin(turn) + ax * (ax @ v) * (1 - math.cos(turn))
            return hinge + v + ax * lift * max(0.0, float(v @ -HEAD))
        rows, cols = 21, 11
        w.part = "case"
        for i in range(rows):
            s0 = 0.335 + 0.645 * (i + 0.5) / rows
            for k in range(cols):
                f = m * (0.03 + 1.80 * (k + 0.5) / cols)
                rib = 12 if k % 3 == 1 else 0
                p = swing(BODY.at(s0, f, 14 + rib))
                a = swing(BODY.at(s0, f + 0.05, 14 + rib)) - swing(BODY.at(s0, f - 0.05, 14 + rib))
                c = swing(BODY.at(min(1, s0 + 0.01), f, 14 + rib)) - swing(BODY.at(s0 - 0.01, f, 14 + rib))
                w.plate(p, np.cross(a, c), c, (np.linalg.norm(a) * 10 * 1.80 / cols * 0.86, 11, np.linalg.norm(c) * 50 * 0.645 / rows * 0.87), W.BLUE if rib and i % 3 == 0 else CASE)
        w.part = "wing"                                      # the folded wing showing through the gap
        root = BODY.at(0.36, m * 0.12, 24)
        for q in range(6):
            tip = arc(-0.62 - 0.05 * q, 1010 + 10 * q, m * (30 + 34 * q))
            w.rod(B.bezier([root, (root + tip) / 2 + OUT * 62, tip], 14), 27, 6, 40, LEG if q % 2 else W.BLUE, normal=OUT, taper=lambda t: 0.5 + 0.7 * t)
    # the head: a spade with six teeth
    w.part = "head"
    c, z, o, b = BODY.frame(0.05)
    z = -z
    for i in range(5):
        r = 40 + 36 * i
        n = 4 + 2 * i
        for k in range(n):
            f = ((k + 0.5) / n - 0.5) * 2.5
            g = z * math.cos(f) + b * math.sin(f)
            w.plate(c - z * 40 + g * r - o * (0.0021 * r * r), o + g * 0.004 * r, g, (2.5 * r / n * 0.86, 12, 32), W.BLUE if i == 4 else CASE)
    for k in range(6):
        f = ((k + 0.5) / 6 - 0.5) * 2.0
        g = z * math.cos(f) + b * math.sin(f)
        w.rod([c - z * 40 + g * 196 - o * 78, c - z * 40 + g * 236 - o * 122], 33, 14, 24, CASE, normal=o, taper=lambda t: 1.1 - 0.6 * t)
    for m in (-1, 1):
        w.ring(c + b * 74 * m + o * 34 + z * 12, b * m + o * 0.5, 17, 15, 13, 7, W.BLUE, face="out")
        w.part = "feeler"                                    # feelers that end in a fan of leaves
        P = B.bezier([c + b * 60 * m + z * 60, c + b * 150 * m + z * 120 + o * 40, c + b * 210 * m + z * 170 + o * 10], 8)
        w.rod(P, 11, 10, 24, LEG, normal=o)
        for q in range(4):
            g = W.unit(z * 0.6 + b * m * (0.2 + 0.35 * q) + o * 0.1)
            w.plate(P[-1] + g * 36, o, g, (17, 6, 58), LEG)
        w.part = "head"
    w.sow(BODY.at(0.20, 0.4, 24), BODY.out(0.20, 0.4), W.LEDGE)


def legs(w):
    for m in (-1, 1):
        for q, (s, knee, foot, size) in enumerate((
                (0.20, arc(1.05, 720, 430 * m), arc(1.42, 452, 205 * m), 1.0),
                (0.42, arc(0.10, 690, 600 * m), arc(0.12, 340, 330 * m), 1.0),
                (0.66, arc(-0.72, 760, 560 * m), arc(-1.28, 440, 225 * m), 1.15))):
            hip = BODY.at(s, m * 2.05, 6)
            foot = W.unit(foot) * 446
            shin = lambda t, a=knee, b=foot: a + (b - a) * t + W.unit(a) * 34 * math.sin(math.pi * t)
            w.part = "leg"
            th = B.bezier([hip, (hip + knee) / 2 + OUT * 40, knee], 12)
            B.Body(lambda t, C=th: C[min(11, int(t * 11))] + (C[min(11, int(t * 11) + 1)] - C[min(11, int(t * 11))]) * ((t * 11) % 1), [(0, 34 * size), (0.5, 40 * size), (1, 24 * size)]).lay(w, 7, 34, lambda t, f, i, k: W.BLUE if i == 6 else LEG, thick=8, stagger=0.5)
            B.Body(shin, [(0, 22 * size), (0.75, 34 * size), (1, 20 * size)], [(0, 17), (1, 14)]).lay(w, 9, 27, lambda t, f, i, k: LEG, thick=7, stagger=0.5)
            w.part = "tooth"
            out = W.unit(np.cross(foot - knee, W.unit(knee)))
            out = out if out @ (S * m) > 0 else -out
            for t in (0.35, 0.55, 0.75, 0.93):
                p = shin(t)
                w.rod([p + out * 24 * size, p + out * 58 * size + (foot - knee) * 0.09], 21, 12, 23, W.BLUE if t > 0.9 else LEG, normal=W.unit(p), taper=lambda e: 1.2 - 0.7 * e)
            w.part = "foot"
            g = W.unit(W.unit(np.cross(S, foot)) * (1 if q < 1 else -1) + S * m * 0.5)
            P = [B.over(W.unit(foot), g, 0.05 * i, 444 + 3 * (i % 2)) for i in range(5)]
            w.rod(P, 12, 10, 21, LEG, normal=W.unit)


def ball(w):
    """Straw, wound on by the rolling: long flat stalks laid round and round, each layer a little across the last."""
    w.part = "straw"
    for layer, (tilt, apart, r) in enumerate(((0.0, 0.105, 443), (0.55, 0.200, 457))):
        ax = W.unit(S + HEAD * tilt + OUT * 0.3 * tilt)
        field = lambda d, ax=ax: W.unit(np.cross(ax, d) + 0.30 * ax * math.sin(5 * (d @ HEAD) + 3 * (d @ OUT)) + 1e-9)
        for k, line in enumerate(D.streams(lambda d, field=field: W.unit(field(d) - d * (field(d) @ d)), apart, step=0.04, longest=(20, 30)[layer], shortest=5, seed=2 + layer)):
            t = W.TEAMS[(k + layer) % 3] if layer else W.TEAMS[int(3 + 2.4 * math.sin(3 * (line[0] @ S) + 1)) % 3]
            w.rod(line * r, 15 if layer else 25, 8, 38, lambda i, n, t=t: W.BLUE if i == n // 2 else t, normal=W.unit)
            if layer == 0 and k % 3 == 0:
                q = W.unit(line[-1] + (line[-1] - line[-2]))
                w.sow(q * 424, q, (W.BED, W.CLIMB)[k // 3 % 2])


def star(w, p, n, r, team, k):
    """A star: thin points round a bright middle, long and short by turns."""
    u, v = W.tangent_pair(n)
    for i in range(n_ := (8 if r > 26 else 5)):
        a = i * math.tau / n_ + k
        g = u * math.cos(a) + v * math.sin(a)
        L = r * (1 if i % 2 == 0 or n_ == 5 else 0.6)
        w.plate(p + g * (L * 0.62 + 4), n, g, (max(5, r * 0.20), 5, L), team)
        if r > 26:
            w.plate(p + g * (L * 1.32 + 4), n, g, (max(4, r * 0.11), 4, L * 0.40), W.BLUE)
    if r > 26:
        for s in (-1, 1):
            w.plate(p + n * s * r * 0.55, u, n, (r * 0.18, 5, r * 0.75), team)


def stars(w):
    """The river of stars: a band on the great circle the beetle walks, bright and close down its middle, thin at the banks."""
    rng = np.random.default_rng(SEED)
    rm = D.Room(w)
    w.part = "star"
    n = 0
    for k in range(9000):
        a = rng.uniform(0, math.tau)
        off = rng.normal(0, 0.24)
        if abs(off) > 0.62:
            continue
        d = W.unit(OUT * math.cos(a) + HEAD * math.sin(a) + S * (off + 0.12 * math.sin(3 * a)))
        r = 46 * rng.uniform(0.25, 1.0) ** 1.6 + 11
        p = d * rng.uniform(930, 1165 - 1.7 * r)
        if not rm.free(p, r * 1.7 + 8, 14):
            continue
        star(w, p, W.unit(d + rng.normal(0, 0.25, 3)), r, W.TEAMS[(1, 1, 2, 1, 0)[int(a / math.tau * 15 + 0.5 * math.sin(9 * off)) % 5]], k)
        n += 1
        if n % 4 == 0:
            rm.see()
        if n >= 210:
            break
    w.part = "dust"
    for k in range(5000):                                    # and away from it only a few, small
        d = W.unit(rng.normal(size=3))
        p = d * rng.uniform(600, 1130)
        if abs(d @ S) < 0.45 or not rm.free(p, 58, 20):
            continue
        star(w, p, d, rng.uniform(13, 25), W.TEAMS[1 if k % 3 else 0], k)
        rm.see()
        n += 1
        if n >= 285:
            break


def build(w):
    beetle(w)
    legs(w)
    ball(w)
    stars(w)
    B.first(w, "tooth", "feeler")
    B.plots(w, W.LEDGE, 9, parts=("case", "shield"))
    B.plots(w, W.BASKET, 9, air=(580, 780))
    B.plots(w, W.WATER, 9, air=(600, 1080))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": (W.unit(S + OUT * 0.45 + HEAD * 0.22) * 1240).tolist(), "target": (OUT * 260).tolist(), "fov": 86},
    "back": {"pos": (W.unit(OUT * 0.6 - HEAD * 0.85 + S * 0.35) * 1240).tolist(), "target": (OUT * 420).tolist(), "fov": 80},
    "head": {"pos": (W.unit(HEAD * 1.0 + OUT * 0.35 + S * 0.35) * 1130).tolist(), "target": arc(0.75, 760).tolist(), "fov": 80},
    "under": {"pos": (arc(-0.55, 560, 60)).tolist(), "target": arc(0.7, 620, -60).tolist(), "fov": 98},
}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.5},
    {"species": "Clover", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Ocotillo", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "AirPlant", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.6},
    {"species": "VeilLantern", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.6},
    {"species": "Thistledown", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Time"), ("Beetle", "Mass"), ("Beetle", "Charge"), ("Swift", "Time"), ("Bee", "Space"), ("Wisp", "Time"))]
HIVES = []
