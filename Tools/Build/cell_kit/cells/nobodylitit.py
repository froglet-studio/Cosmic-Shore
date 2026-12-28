"""It was lit before there was anybody, and it went out by itself.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "nobodylitit"
SEED = 2885
NAME = "Somebody Had Been Burning Something"
DESCRIPTION = "They dig up a special sort of rock, in a hot country, and they send it off to be weighed. And it is always the same. It is the same everywhere, it is the same on the Moon. And one day a man weighed some and it was a very little bit short. So he weighed it again. And they thought that somebody must have pinched it. They were very worried. You could make a bomb. So they went to look down the hole, and it was all black and glassy down there, and it was like the inside of a stove. There had been a fire. It was the sort that they have in power stations. It had been going for hundreds of thousands of years, and it was all by itself, and that was before there were any animals. The rain came down through the cracks, and that is what set it off. And it got so hot that it boiled all the rain away. So it stopped. So it cooled down. So the rain came in. Half an hour on, and two and a half hours off, as good as gold. Then it had used itself up. It never hurt anyone, there was only slime. And it has kept all of its rubbish in the same place since, very tidily, which is more than we can."
SUBJECT = "Oklo natural nuclear fission reactor, Gabon, uranium 235 depletion, Francis Perrin 1972, groundwater moderator, two billion years ago, self regulating cycle"
ORIGIN = {
    "maker": "some rock, and the rain",
    "today": "it is half an hour on, and it has nearly boiled itself dry",
    "needs": "the rain to come back in",
}
FIRE, RAIN, SLIME = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])

N = W.unit(np.array([-0.52, 0.84, 0.12]))        # the rock was laid down flat, and it has been tipped up since
A = W.unit(np.cross(N, Z))
B = np.cross(A, N)


def bed(a, b):
    """No bed of rock is quite flat."""
    return 20 * math.sin(a / 210 + 0.6) + 16 * math.cos(b / 160 + a / 300)


def build(w):
    for k in range(-11, 9):                                                  # one bed on another
        for i in range(-15, 16):
            for j in range(-15, 16):
                a, b = 76.0 * (i + 0.5 * (j % 2)), 72.0 * j
                p = A * a + B * b + N * (92.0 * k + bed(a, b))
                r = np.linalg.norm(p)
                if not fits(p, 485, 1140):
                    continue
                out = p[2] < 110 + 0.45 * abs(p[0]) - 0.75 * max(0, -p[1] - 420) - 0.5 * r * (p[1] < -520)      # they have dug it away at the front
                if out:
                    continue
                face = not fits(p + np.array([0, 0, -90.0]), 485, 1140) or p[2] - 95 < 110 + 0.45 * abs(p[0]) - 0.75 * max(0, -p[1] - 420) - 0.5 * r * (p[1] < -520)
                if not face and k not in (-11, 8):
                    continue
                ore = k in (-2, 1) and r < 1020
                w.part = "seam" if ore else "rock"
                w.plate(p, N, A, (72, 30 if ore else 52, 68), FIRE if ore and (i + j) % 2 else W.BLUE)
    for i, q in enumerate(W.fibonacci(330)):                                 # it is black and glassy down there, like the inside of a stove
        flat = q @ N
        p = q * (520 - 62 * abs(flat) + 24 * math.sin(7 * q[0] + 5 * q[1]))
        if q[2] < -0.30 and abs(flat) < 0.75 or not fits(p, 425, 1165) or (i % 5 == 0):
            continue
        w.part = "glow"
        w.plate(p, q, W.tangent_pair(q)[0], (46, 18, 46), FIRE if i % 3 else W.BLUE)
    for c, (x, z, sx) in enumerate(((-330.0, 210.0, 0.5), (60.0, 330.0, -0.3), (430.0, 190.0, -0.7), (-90.0, -160.0, 0.9), (250.0, -120.0, 0.2))):       # the rain comes down through the cracks
        last = None
        for m in range(34):
            y = 1010 - 30 * m
            p = np.array([x * (0.6 + 0.4 * y / 1010) + 40 * math.sin(m * 0.55 + c), y, z + 30 * math.sin(m * 0.8 + 2 * c)])
            if last is not None and fits(p, 455, 1150):
                w.part = "rain"
                w.plate((p + last) / 2, Z, p - last, (25 if m % 3 else 38, 17, 29), RAIN if m % 4 else W.BLUE)
            last = p
        for i in range(16):
            g = i * W.GOLDEN
            p = np.array([x * 0.95, 0, z]) + np.array([math.cos(g) * 110, 840 + 190 * ((i * 0.7549) % 1), math.sin(g) * 110])
            if fits(p, 700, 1165):
                w.part = "drop"
                w.plate(p, Z, UP, (12, 12, 38), RAIN)
    for c in range(5):                                                       # and it boils it all away
        g0 = -0.95 + 0.48 * c
        for m in range(30):
            t = m / 29
            r = 500 + 520 * t
            g = g0 + 0.34 * math.sin(5 * t + c) * (0.3 + t)
            p = np.array([math.sin(g) * r * 0.9, -60 + 560 * t + 40 * math.sin(9 * t + c), -math.cos(g) * r * 0.86])
            for e in (-1, 1):
                q = p + np.array([math.cos(g), 0, math.sin(g)]) * e * (14 + 46 * t) * math.cos(6 * t + c)
                if fits(q, 440, 1165):
                    w.part = "steam"
                    w.plate(q, [math.sin(g), 0, -math.cos(g)], np.array([math.cos(g) * math.cos(5 * t + c), 1.0, 0]), (13 + 17 * t, 11, 32), W.BLUE if m % 3 else RAIN)
    for i in range(330):                                                     # there was only slime
        g = i * W.GOLDEN
        r = 960 * math.sqrt((i + 0.5) / 330)
        x, z = r * math.sin(g), r * math.cos(g)
        y = -720 + 0.60 * x * 0.18 + 26 * math.sin(x / 80) * math.cos(z / 95)
        p = np.array([x, y, z])
        if z > 120 or not fits(p, 480, 1160):
            continue
        n = W.unit(np.array([0.24 * math.sin(i), 1, 0.24 * math.cos(2.3 * i)]))
        w.part = "slime"
        w.plate(p, n, [math.cos(g), 0, -math.sin(g)], (58, 15, 50), SLIME if i % 2 else W.BLUE)
        if i % 7 == 0:                                                       # it stands up in little cushions
            for m in range(5):
                k = 34 - 6 * m
                for j in range(6):
                    a = math.tau * j / 6 + m
                    o = np.array([math.cos(a), 0, math.sin(a)])
                    q = p + UP * (18 + 21 * m) + o * k
                    if fits(q, 440, 1165):
                        w.part = "cushion"
                        w.plate(q, o + UP * 0.5, np.cross(UP, o), (20, 11, k * 0.95), SLIME if m % 2 == 0 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "glow", "seam", "cushion", "rain", "steam", "slime", "drop", "rock")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1172], [0, -60, 0], 120),
    "seam": eye([-820, 260, -720], [120, 60, 200], 104),
    "slime": eye([260, -420, -1040], [0, -640, -300], 92),
    "above": eye([300, 1040, -460], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Swordinstone", "membrane": "Fangs", "cytoplasm": ("Bubbles", "streams"), "sky": "Nearlycalm"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
