"""An eye, open, with the core for its pupil. The iris is a disc of folded fibres you can fly between: an inner fringe that pulls
the pupil shut, a zigzag ridge, and long outer strands that pull it open, all on two levels.

Above and below stand the lids, two arches with a row of lashes each, and behind it all the nerve leaves in a tapering rope.
"""
import math

import numpy as np

import bodies as B
import detail as D
import land
import room
import world as W

KEY = "greateye"
SEED = 93
NAME = "The Great Eye"
DESCRIPTION = "The core is the pupil. Skim the folds of the iris, weave the lashes, then cut through behind and follow the forking veins to the great nerve."
PARTS = {"nucleus": "Youarefeelingsleepy", "membrane": "Somebodythere", "cytoplasm": ("Jelly", "even"), "sky": "Peacocks"}
ORIGIN = {
    "maker": "a creature so large that only its eye has come into the cell, to look at what the core is",
    "today": "nothing in a cell ever looks at a vessel",
    "needs": "a gaze: something great that turns to face whoever holds the most of the cell, so that everyone can see who leads",
}
A = W.unit(np.array([0.55, 0.18, 0.82]))                 # the way it looks
U = W.unit(np.array([0.0, 1.0, 0.0]) - A * A[1])         # its own up
S = np.cross(U, A)


def disc(r, f, h=0.0):
    """r out from the line of sight, f round it, h toward the viewer. The iris is a shallow cone, deepest at the pupil."""
    return (S * math.cos(f) + U * math.sin(f)) * r + A * (h + 70 - 150 * ((r - 440) / 460) ** 0.8 if r > 440 else h + 70)


def round_(f):
    return S * math.cos(f) + U * math.sin(f)


def ridge(f):
    """The zigzag ridge where the two sets of fibres meet."""
    return 575 + 22 * math.sin(11 * f) + 13 * math.sin(17 * f + 1) + 9 * math.sin(5 * f + 2)


def iris(w):
    rng = np.random.default_rng(SEED)
    w.part = "fringe"
    n = 72
    for k in range(n):
        f = (k + 0.5) * math.tau / n
        end = ridge(f) - 14
        P = [disc(r, f + 0.018 * math.sin(r / 19 + k), 24 + 10 * math.sin(r / 24 + 2 * k)) for r in np.linspace(446, end, 9)]
        w.rod(P, 25, 13, 34, lambda i, m: W.BLUE if i == 0 else W.TEAMS[0], normal=A, taper=lambda t: 0.8 + 0.5 * t)
    w.part = "ridge"
    P = [disc(ridge(f), f, 50) for f in np.linspace(0, math.tau, 260, endpoint=False)]
    w.rod(P, 26, 24, 27, lambda i, m: W.BLUE if i % 5 == 4 else W.TEAMS[1], normal=A, closed=True)
    w.part = "strand"
    n = 66
    for level in (0, 1):
        for k in range(n):
            f = (k + 0.5 * level) * math.tau / n
            if level == 0 and math.sin(5 * f + 0.7) > 0.72:  # gaps between the front folds: the way through
                continue
            sway = 0.030 * (1 if level else -1)
            r1 = 905 if level else 880 - 60 * abs(math.sin(2.5 * f))
            r0 = ridge(f) + (20 if level == 0 else -30)
            P = [disc(r, f + sway * math.sin((r - r0) / 62 + 0.9 * k * (1 - level)), (20 + 17 * math.sin((r - r0) / 49 + k)) if level == 0 else -62) for r in np.linspace(r0, r1, 16)]
            w.rod(P, 34 if level == 0 else 27, 11, 39, lambda i, m, level=level: W.BLUE if i == m - 1 else W.TEAMS[1 if level == 0 else 2], normal=A, taper=lambda t: 0.75 + 0.55 * t)
    w.part = "furrow"                                        # the creases it folds along when it opens wide
    for q, r in enumerate((700, 800)):
        for i in range(40):
            f = i * math.tau / 40
            if math.sin(3 * f + q * 2) > -0.2:
                w.plate(disc(r + 9 * math.sin(4 * f), f, 56), A, np.cross(A, round_(f)), (15, 9, r * math.tau / 40 * 0.8), W.BLUE)
    w.part = "limbus"
    for m in range(3):
        n = 90
        for i in range(n):
            f = (i + 0.5 * (m % 2)) * math.tau / n
            w.plate(disc(936 + 13 * m, f, 4 - 34 * m), round_(f) + A * 0.7, np.cross(A, round_(f)), (37, 10, 940 * math.tau / n * 0.87), W.TEAMS[0] if m != 1 else W.BLUE)
    for i in range(16):
        f = i * math.tau / 16 + 0.1
        w.sow(disc(640 + 190 * (i % 2), f, 90), A, W.LEDGE)


def lid_at(s, top, lift=0.0):
    """A lid's rim, s from 0 (the inner corner) to 1, on the ball in front of the iris."""
    a = -1.12 + 2.24 * s
    rise = (0.62 if top else -0.46) * (1 - (2 * s - 1) ** 2) ** 0.8 + 0.05 * (1 - 2 * s)
    return W.unit(A * math.cos(a) * math.cos(rise) + S * math.sin(a) + U * math.sin(rise) * 0.95) * (1040 + lift)


def flat(p):
    """The lids lie close over the eye, not out on a ball."""
    return p - A * max(0.0, float(p @ A)) * 0.42


def lids(w):
    for top in (True, False):
        side = 1 if top else -1
        for row in range(5 if top else 3):
            w.part = "lid"
            n = 48
            for i in range(n):
                s = (i + 0.5 * (row % 2) + 0.25) / n
                p = lid_at(s, top)
                q = flat(lid_at(min(1, s + 0.01), top)) - flat(lid_at(max(0, s - 0.01), top))
                back = W.unit(U * side - W.unit(p) * (U @ W.unit(p)) * side)
                fold = 1 - abs(2 * s - 1) ** 3
                c = W.unit(p + back * (44 * row * fold)) * (1040 + 22 * math.sin(row * 1.25))
                w.plate(flat(c), W.unit(c) + back * 0.35 * math.cos(row * 1.25), q, (36 * (0.35 + 0.65 * fold), 13, np.linalg.norm(q) * 50 / n * 0.80),
                        W.BLUE if row == 0 else W.TEAMS[0 if top else 1])
        w.part = "lash"
        n = 31 if top else 23
        for i in range(n):
            s = (i + 0.7) / (n + 0.4)
            p = lid_at(s, top, 10)
            out = W.unit(p)
            fan = S * (2 * s - 1) * 0.75
            long = (185 if top else 105) * (0.6 + 0.4 * math.sin(math.pi * s)) * (1.12 if i % 3 == 0 else 0.9)
            # the lashes sweep down over the iris a little and curl away at the tip
            P = B.bezier([p, W.unit(p - U * side * long * 0.35 + fan * long * 0.3) * 1062, W.unit(p - U * side * long * 0.62 + fan * long * 0.7) * 1105, W.unit(p - U * side * long * 0.60 + fan * long * 1.0) * 1140], 9)
            w.rod([flat(q) for q in P], 15, 13, 26, W.TEAMS[1 if top else 0], normal=out, taper=lambda t: 1.25 - 0.85 * t)
        for s in np.linspace(0.15, 0.85, 5):
            w.sow(flat(lid_at(s, top)) - A * 46, -A, W.BASKET)


NERVE = W.unit(-A + S * 0.24)


def white(w):
    """Behind: the veins of the white fork away from the nerve and round to the rim of the iris."""
    rng = np.random.default_rng(SEED + 1)
    u, v = W.tangent_pair(NERVE)
    w.part = "vein"
    todo = [(W.unit(NERVE + (u * math.cos(a) + v * math.sin(a)) * 0.2), a, 23.0, k, 0.0) for k, a in enumerate(np.linspace(0, math.tau, 10)[:-1])]
    laid = np.zeros((0, 3))
    while todo:
        d, a, thick, k, turn = todo.pop(0)
        run = [d]
        for i in range(90):
            away = W.unit(d * (d @ NERVE) - NERVE + 1e-9)
            side = np.cross(d, away)
            d = W.unit(d + W.unit(away + side * (turn + 0.5 * math.sin(0.33 * i + 1.7 * k))) * 0.036)
            if d @ A > 0.02 or (i > 5 and len(laid) and (laid @ d).max() > math.cos(0.075)):
                break
            run.append(d)
            if thick > 9 and i in (9, 19, 28):
                m = 1 if (i + k) % 2 else -1
                todo.append((d, a, thick * 0.66, k, m * rng.uniform(0.7, 1.3)))
        if len(run) < 4:
            continue
        laid = np.vstack([laid, np.array(run[4:])]) if len(run) > 4 else laid
        w.rod([q * 880 for q in run], thick, thick * 0.8, 35, W.TEAMS[2 if thick > 14 else 0], normal=lambda p: p, taper=lambda t: 1.1 - 0.5 * t)
    w.part = "nerve"                                         # a rope of eleven cords, twisted, going out of the cell
    for k in range(11):
        P = []
        for t in np.linspace(0, 1, 16):
            f = k * math.tau / 11 + 1.3 * t
            r = 92 + 60 * (1 - t) ** 3
            P.append(NERVE * (860 + 290 * t) + (u * math.cos(f) + v * math.sin(f)) * r)
        w.rod(P, 34, 20, 38, lambda i, n, k=k: W.BLUE if i % 4 == 3 else W.TEAMS[1 if k % 3 else 2], normal=lambda p: p - NERVE * (p @ NERVE))
    w.sow(NERVE * 1010, NERVE, W.LEDGE)


def lens(w):
    """In front of the pupil, the lens: a wheel of fine threads holding a ring of clear panes."""
    w.part = "thread"
    for k in range(36):
        f = k * math.tau / 36
        w.rod([A * 520 + round_(f) * 262, A * 330 + round_(f + 0.05) * 420], 7, 7, 31, W.TEAMS[1] if k % 3 else W.BLUE, normal=A)
    w.part = "lens"
    for r, h, n in ((248, 540, 34), (206, 566, 28), (160, 588, 22)):
        for i in range(n):
            f = i * math.tau / n
            if (i // 2) % 4 == 3:
                continue
            w.plate(A * h + round_(f) * r, A * 1.6 + round_(f) * r / 260, np.cross(A, round_(f)), (36, 6, r * math.tau / n * 0.86), W.BLUE if r == 160 else W.TEAMS[0])


def ground(w):
    """The pupil's own floor, folded in rings round the line of sight like the still water it looks like."""
    w.part = "ring of dark"
    for q in range(1, 21):
        a = q * math.pi / 21
        n = max(6, int(math.tau * math.sin(a) * 434 / 40))
        for i in range(n):
            f = (i + 0.5 * (q % 2)) * math.tau / n
            if math.sin(3 * f + q * 0.9) > 0.45:
                continue
            d = A * math.cos(a) + round_(f) * math.sin(a)
            w.plate(d * 441, d + (d * (d @ A) - A) * 0.35, np.cross(A, d), (20, 9, 33), W.TEAMS[q // 3 % 3] if q % 3 else W.BLUE)
    for k, d in enumerate(D.scatter(np.random.default_rng(3), 46, 0.36)):
        w.sow(d * 424, d, (W.BED, W.CLIMB)[k % 2])


def tears(w):
    rng = np.random.default_rng(SEED + 4)
    rm = D.Room(w)
    w.part = "tear"
    n = 0
    for _ in range(6000):
        d = W.unit(rng.normal(size=3))
        p = d * rng.uniform(560, 1110)
        if not rm.free(p, 40, 28):
            continue
        z = W.unit(-U + d * 0.2)
        x, y = W.tangent_pair(z)
        t = W.TEAMS[n % 3]
        r = rng.uniform(11, 17)
        for i in range(5):
            f = i * math.tau / 5
            o = x * math.cos(f) + y * math.sin(f)
            w.plate(p + o * r + z * 6, o + z * 0.35, z - o * 0.35, (r * 1.05, 5, 21), t)
            w.plate(p + o * r * 0.55 - z * 17, o - z * 0.4, z + o * 0.45, (r * 0.62, 5, 23), W.BLUE if i == 0 else t)
        rm.see()
        n += 1
        if n >= 105:
            break


def build(w):
    iris(w)
    lids(w)
    lens(w)
    white(w)
    ground(w)
    tears(w)
    B.first(w, "lash", "tear", "lid")
    B.plots(w, W.WATER, 9, air=(620, 1090))
    room.open_starts(w)
    land.first(w, "lid")


SHOTS = {
    "whole": {"pos": (A * 1235 + S * 120 + U * 60).tolist(), "target": (A * 100).tolist(), "fov": 92},
    "folds": {"pos": disc(610, 0.5, 130).tolist(), "target": disc(800, 1.5, 10).tolist(), "fov": 90},
    "lashes": {"pos": (S * 900 + A * 560 + U * 120).tolist(), "target": (S * 100 + A * 330 + U * 480).tolist(), "fov": 88},
    "behind": {"pos": (W.unit(-A + S * 0.95 + U * 0.4) * 1220).tolist(), "target": (NERVE * 420).tolist(), "fov": 82},
}
FLORA = [
    {"species": "Coral", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.5},
    {"species": "Anemone", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.5},
    {"species": "GlowThreads", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.5},
    {"species": "VeilLantern", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.6},
    {"species": "Radiolarian", "element": "Mass", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Time"), ("Wisp", "Space"), ("Tadpole", "Mass"), ("Ray", "Charge"), ("Swift", "Time"), ("Spore", "Time"))]
HIVES = []
