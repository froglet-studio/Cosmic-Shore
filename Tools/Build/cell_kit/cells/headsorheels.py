"""A lasso in the air: a rope coming up from below in a rising wave, opening into a great flat loop that turns round the core, a second loop inside it, the sliding knot, and dust and horseshoe prints on the ground.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "headsorheels"
SEED = 2309
NAME = "She Has Seen the Rope"
DESCRIPTION = "It does not look like a rope, it looks like something that lives in the sea. The core has a loop going round it, wide and flat and quite unhurried, and the loop is held up by nothing except that it is still going. The knot runs round and round with it, whistling. Down there is a wrist, it is only making a small circle, no bigger than a plate, and by the time it gets up here it is as wide as a barn. Ride on the top of it. Do not lean in. A calf has got its ears up. She has seen the rope before and she knows which way he always throws. Now look at the loop, it is starting to tip. In about a second it is going to be a long way over there, and there will either be a calf in it, or a fence post. She has seen the rope."
ORIGIN = {
    "maker": "forty feet of wet grass fibre, stretched between two trees until it stopped arguing",
    "today": "the last day of the show, dust up to the hats",
    "needs": "one line with an eye in its end, and a wrist that never quite stops",
}
ROPE, DUST, KNOT = (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1])
UP = np.array([0.0, 1.0, 0.0])
N = W.unit([0.24, 0.93, 0.28])                                               # the loop lies nearly flat, dipped to the pilot
U, V = W.tangent_pair(N)


def ok(p, lo=446, hi=1155):
    return lo < np.linalg.norm(p) < hi


def rope(w, pts, r, part, twist=0.5):
    """A real rope: three strands laid round one another, all one colour but for the pale one."""
    P = np.array(pts, float)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    n = max(2, int(L[-1] / 40))
    s = np.linspace(0, L[-1], n)
    Q = np.stack([np.interp(s, L, P[:, k]) for k in range(3)], axis=1)
    a = None
    for i in range(n - 1):
        g = W.unit(Q[i + 1] - Q[i])
        a = W.tangent_pair(g)[0] if a is None else W.unit(a - g * float(a @ g))
        b = np.cross(g, a)
        for k in range(3):
            f = math.tau * k / 3 + i * twist
            d = a * math.cos(f) + b * math.sin(f)
            t = np.cross(g, d)
            p = Q[i] + d * r
            if ok(p):
                w.part = part
                w.plate(p, d, g + t * r * twist / 40, (r * 1.45, r * 0.9, 45), W.BLUE if k == 0 else ROPE)


def build(w):
    rng = np.random.default_rng(SEED)

    def ring(f, r, lift):
        return (U * math.cos(f) + V * math.sin(f)) * (r + 30 * math.sin(3 * f)) + N * (lift + 52 * math.sin(2 * f + 0.6))
    big = [ring(f, 860, 60) for f in np.linspace(0.15, 0.15 + math.tau, 120)]
    rope(w, big, 34, "loop")
    f0 = 0.15                                                                # the knot, a fat eye that the rope runs through, whipped with cord
    c, g = big[0], W.unit(big[1] - big[0])
    a, b = W.tangent_pair(g)
    for i in range(9):
        for j in range(8):
            h = math.tau * j / 8
            r = 84 + 18 * math.sin(math.pi * i / 8)
            p = c + g * (i - 4) * 34 + (a * math.cos(h) + b * math.sin(h)) * r
            if ok(p, 446, 1165):
                w.part = "knot"
                w.plate(p, a * math.cos(h) + b * math.sin(h), g, (r * 0.72, 22, 30), W.BLUE if i in (0, 8) else KNOT)
    # the rope from the knot down to the hand: in, under the loop, round once more, and down in a wave
    down = []
    for t in np.linspace(0, 1, 190):
        f = f0 - 0.1 - 8.2 * t
        r = 850 - 330 * min(1, t * 1.6) - 200 * max(0, t - 0.6)
        y = 60 - 130 * math.sin(math.pi * min(1, t * 1.2)) - 870 * max(0, t - 0.30) ** 1.05 / 0.70
        p = (U * math.cos(f) + V * math.sin(f)) * r + N * y
        m = np.linalg.norm(p)
        down.append(p * (520 / m) if m < 520 else p)
    rope(w, down, 30, "tail")
    for k in range(4):                                                       # the coils that are still in the other hand
        q = np.array([330.0 + 24 * k, -790.0 + 26 * k, 330.0 - 30 * k])
        n = W.unit([0.5, 0.25 + 0.05 * k, 0.8])
        u, v = W.tangent_pair(n)
        rope(w, [q + (u * math.cos(f) + v * math.sin(f) * 1.15) * (190 + 7 * k) for f in np.linspace(0, math.tau, 30)], 22, "coil")
    for k in range(1):                                                       # what the loop leaves behind it in the air
        for i in range(64):
            f = math.tau * i / 64
            if (i // 4) % 4 == k:
                continue
            p = ring(f, 930 + 52 * k, 60 + 70 * (k + 1))
            q = ring(f + 0.05, 930 + 52 * k, 60 + 70 * (k + 1))
            if ok(p, 446, 1165):
                w.part = "wind"
                w.plate(p, N, q - p, (17 - 3 * k, 11, 70), KNOT)
    for i in range(-11, 12):                                                 # the ground, trodden, in ridges like a ploughed ring
        for j in range(-11, 12):
            x, z = i * 86.0, j * 86.0
            r = math.hypot(x, z)
            y = -905 + 22 * math.sin(r / 40) + 0.00010 * r * r
            p = np.array([x, y, z])
            if ok(p, 700):
                w.part = "ground"
                w.plate(p, UP + p * [1, 0, 1] / (r + 1) * -0.45 * math.cos(r / 40), p * [1, 0, 1] + [1, 0, 0], (80, 13, 80), W.BLUE if int(r / 126) % 2 else DUST)
    for k in range(11):                                                      # the prints of a pony going round
        f = 0.55 * k
        q = np.array([math.cos(f) * 520, -850, math.sin(f) * 520])
        t = np.array([-math.sin(f), 0, math.cos(f)])
        s = np.cross(UP, t)
        for j in range(8):
            h = -0.35 + (math.pi + 0.70) * j / 7
            p = q + (s * math.cos(h) + t * math.sin(h)) * 62 + s * (46 if k % 2 else -46)
            if ok(p, 700):
                w.part = "print"
                w.plate(p, UP, t * math.cos(h) - s * math.sin(h), (24, 24, 29), KNOT)
    for k in range(150):                                                     # dust, going round too
        f, r = rng.uniform(0, math.tau), rng.uniform(560, 960)
        y = -800 + 480 * rng.uniform(0, 1) ** 2
        p = np.array([r * math.cos(f) * 0.8, y, r * math.sin(f) * 0.8])
        if ok(p, 640):
            z = rng.uniform(16, 34)
            w.part = "dust"
            w.plate(p, rng.normal(size=3), [-math.sin(f), 0.3, math.cos(f)], (z, z * 0.6, z * 1.8), DUST if k % 3 else W.BLUE)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "knot", "loop", "tail", "coil", "print", "ground", "wind", "dust")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([120, 210, 1090], [0, -60, 0], 116),
    "ride": eye([-640, 520, -700], [60, 40, 60], 108),
    "above": eye([200, 1070, 160], [0, -60, 0], 112),
    "under": eye([460, -640, 800], [0, 40, 0], 112),
}
PARTS = {"nucleus": "Derby", "membrane": "Impossiblestairs", "cytoplasm": ("Teatime", "knot"), "sky": "Rightoverleft"}
FLORA = [
    {"species": "PricklyPear", "element": "Mass", "count": 5, "cap": 6, "sites": W.BED, "scale": 0.35},
    {"species": "Banksia", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hare", "Time", 4), ("Gecko", "Charge", 3), ("Tern", "Space", 3), ("Hippo", "Mass", 1))]
HIVES = []
