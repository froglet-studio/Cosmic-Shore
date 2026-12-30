"""A rosette of choanoflagellates: a ball of round cells holding on to each other in the middle, each with a collar of fine rods and one long whip.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "holdinghands"
SEED = 2081
NAME = "Nobody Remembers Who Suggested It"
DESCRIPTION = "They used to do everything on their own. Each of them has a collar, for catching its dinner in, and one long whip, for getting about, and that is all anybody needs. Then one of them divided in two, and did not let go. The core is what they are all holding on to. Look at them now, all facing out, all rowing, and going round and round and not really anywhere. It was six hundred million years ago. It was only a small thing. But if you hold on like that for long enough somebody has to be the skin, and somebody has to be the stomach, and then it is Tuesday and there is you. Fly out through a collar. Mind the oar. Nobody is in charge yet."
ORIGIN = {
    "maker": "one cell that did not let go",
    "today": "there is a taste in the water that seems to make them do it",
    "needs": "twelve towers with a net round the top and a road up the middle of each",
}
BODY, COLLAR, WHIP = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def ok(p, lo=446, hi=1150):
    return lo < np.linalg.norm(p) < hi


def one(w, d, k, rng):
    """One cell: a round body tapering in to the middle, a tall collar of rods with hoops, and the whip out of the centre of it."""
    e1, e2 = W.tangent_pair(d)
    R = 118.0
    c = d * 592
    for i, n in enumerate(W.fibonacci(62)):
        up = float(n @ d)
        p = c + n * R + d * 26 * up
        if up > 0.72:                                                       # open at the top, into the collar
            continue
        if ok(p):
            w.part = "body"
            w.plate(p, n, W.tangent_pair(n)[0], (47, 15, 47), W.BLUE if i % 8 == 3 else BODY)
    for i in range(18):
        f = math.tau * i / 18
        o = e1 * math.cos(f) + e2 * math.sin(f)
        a, b = c + d * 118 + o * 74, c + d * 360 + o * 158
        for j in range(3):
            q0, q1 = a + (b - a) * j / 3, a + (b - a) * (j + 1) / 3
            p = (q0 + q1) / 2
            if ok(p):
                w.part = "collar"
                w.plate(p, o, b - a, (17, 13, np.linalg.norm(q1 - q0) * 0.93), COLLAR)
    for j, t in enumerate((0.33, 0.67, 1.0)):
        r = 74 + 84 * t
        for i in range(18):
            f = math.tau * (i + 0.5) / 18
            o = e1 * math.cos(f) + e2 * math.sin(f)
            p = c + d * (118 + 242 * t + 4) + o * r
            if ok(p):
                w.part = "hoop"
                w.plate(p, o, np.cross(d, o), (13, 13, math.tau * r / 18 * 0.72), W.BLUE if j < 2 else COLLAR)
    last = None
    side = e1 * math.cos(k * 2.0) + e2 * math.sin(k * 2.0)
    for i in range(17):
        s = i / 16
        p = c + d * (85 + 470 * s) + side * 105 * s ** 0.8 * math.sin(s * 9.0 + k * 0.9)
        if last is not None:
            m, g = (p + last) / 2, p - last
            if ok(m):
                z = 34 - 16 * s
                w.part = "whip"
                w.plate(m, np.cross(g, side), g, (z, z, np.linalg.norm(g) * 0.93), WHIP)
        last = p
    for i in range(3):                                                      # what it has caught, stuck on the outside of the net
        f = rng.uniform(0, math.tau)
        o = e1 * math.cos(f) + e2 * math.sin(f)
        q = c + d * (190 + 60 * i) + o * (130 + 20 * i)
        g = W.unit(rng.normal(size=3))
        for j in range(3):
            p = q + g * (j - 1) * 34
            if ok(p):
                w.part = "dinner"
                w.plate(p, W.tangent_pair(g)[0], g, (31, 28, 31), WHIP)


def build(w):
    rng = np.random.default_rng(SEED)
    G = (1 + math.sqrt(5)) / 2
    turn = W.unit([0.3, 1.0, 0.2])
    u, v = W.tangent_pair(turn)
    k = 0
    for a in (-1, 1):
        for b in (-G, G):
            for x, y, z in ((0, a, b), (a, b, 0), (b, 0, a)):
                d = W.unit(u * x + turn * y + v * z)
                one(w, d, k, rng)
                k += 1
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "whip", "body", "dinner", "collar", "hoop")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([120, 160, 1130], [0, 0, 0], 114),
    "between": eye([-560, 620, 660], [40, -40, 0], 104),
    "collar": eye([760, 260, 760], [200, 330, 0], 100),
    "under": eye([240, -1080, 200], [0, 0, 0], 110),
}
PARTS = {"nucleus": "Clawmachine", "membrane": "Hands", "cytoplasm": ("Solution", "globes"), "sky": "Bounceandagain"}
FLORA = [
    {"species": "Banksia", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Hibiscus", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Copepod", "Time", 5), ("Krill", "Charge", 4), ("Tardigrade", "Mass", 3), ("Ray", "Space", 2))]
HIVES = []
