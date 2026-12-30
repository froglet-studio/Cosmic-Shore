"""There are a hundred and seventy of them pulling, and one of them has got a jug.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "themanwiththejug"
SEED = 2893
NAME = "Somebody Has to Do the Pouring"
DESCRIPTION = "It is a king, sitting down, and he is as tall as four men standing on each other. He is made out of all one stone. And he has got to go across the sand to where he lives, and there are no wheels. So they have put him on a sledge, and there are four long ropes, and all those people. There is a man up on his knee, clapping, so that they pull all together. And there is a picture of it on a wall. And right on the front, standing on the king's toes, there is a man pouring out a jug. People looked at that for a hundred years. They said, that is to be polite. It is a holy thing, they said, you would not understand. And then somebody got a tray of sand and a little sledge, and tried it. If it is dry then the sand heaps up in front and you are stuck. If it is too wet, then it is mud. But if it is only just wet, like for a sandcastle, then it goes stiff, and it slides, and you only want half the people. So he is not being polite. He is doing as much as eighty-five of them. He has got the best job, and he has also got to go back for more water."
SUBJECT = "Moving the colossus of Djehutihotep, ancient Egyptian sledge on wet sand, friction, hauling a statue, tomb painting"
ORIGIN = {
    "maker": "a hundred and seventy people, four ropes and a jug",
    "today": "it is just wet enough",
    "needs": "somebody to go back for more water",
}
KING, SAND, ROPE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def man(w, c, u, f, dom, k=1.0, arms=((0.3, 0.2), (0.3, 0.2)), stride=0.0, hat=None, part="man"):
    """Somebody. c is where the feet are, u is up, f is the way they face; k is how big. An arm is (forward, up)."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    w.part = part
    T.limb(w, [h(0, 68), h(2, 102), h(0, 142)], 27 * k, dom, 20 * k)
    for q in W.fibonacci(18):
        w.plate(h(4, 182) + q * 28 * k, q, W.tangent_pair(q)[0], (20 * k, 10 * k, 20 * k), W.BLUE if q @ f > 0.15 else dom)
    for i, e in enumerate((-1, 1)):
        go = stride * e
        T.limb(w, [h(0, 58, 11 * e), h(16 * go + 6 * abs(go), 32, 12 * e), h(34 * go, 5 + 16 * max(0.0, -go), 12 * e)], 12 * k, W.BLUE, 18 * k)
        x, y = arms[i]
        T.limb(w, [h(0, 134, 30 * e), h(26 * x, 134 + 34 * y - 16, 42 * e), h(66 * x, 134 + 66 * y, 44 * e)], 10 * k, dom, 18 * k)
    if hat is not None:
        for m in range(3):
            w.plate(h(-2, 222 + 19 * m), f, u, ((34 - 11 * m) * k, (34 - 11 * m) * k, 17 * k), hat if m != 1 else W.BLUE)


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])

F = W.unit(np.array([0.10, 0.0, -1.0]))          # the way that he is going
S = np.cross(UP, F)


def block(w, c, size, dom, part, face=70.0, skip=(), edge=True):
    """A square-cut lump of stone, only the outside of it."""
    ax = (S, UP, F)
    for d in range(3):
        a, b = [i for i in range(3) if i != d]
        na, nb = max(1, round(size[a] / face)), max(1, round(size[b] / face))
        for e in (-1, 1):
            if (d, e) in skip:
                continue
            for i in range(na):
                for j in range(nb):
                    p = c + ax[d] * e * (size[d] / 2 - 9) + ax[a] * size[a] * ((i + 0.5) / na - 0.5) + ax[b] * size[b] * ((j + 0.5) / nb - 0.5)
                    rim = i in (0, na - 1) and na > 2 or j in (0, nb - 1) and nb > 2
                    if fits(p, 440, 1172):
                        w.part = part
                        w.plate(p, ax[d] * e, ax[a], (size[b] / nb * 0.92, 12, size[a] / na * 0.92), dom if rim and edge else W.BLUE)


def build(w):
    for i in range(15):                                                      # the cloth that he has got on his head
        for j in range(26):
            g = (j + 0.5) / 26 * 1.36 * math.pi - 0.18 * math.pi             # it goes over the top, from one shoulder to the other
            y = 545 * math.sin(g)
            x = 520 * math.cos(g) * (1 + 0.24 * max(0, -math.sin(g + 0.0)) + 0.10 * (1 - abs(math.cos(g))))
            z = -190 + 44.0 * i
            p = S * x + UP * y - F * z
            o = W.unit(S * math.cos(g) + UP * math.sin(g))
            if fits(p, 490, 1165):
                w.part = "cloth"
                w.plate(p, o, np.cross(F, o), (39, 11, 79), KING if i % 2 == 0 else W.BLUE)
    for m in range(7):                                                       # the snake on the front
        a = 0.45 * m
        p = UP * (598 + 26 * m) + F * (240 + 40 * math.sin(a))
        w.part = "snake"
        w.plate(p, F, UP + F * 0.4 * math.cos(a), (30 if m < 4 else 62 - 9 * abs(m - 5) * 2, 22, 27), ROPE if m % 2 else KING)
    for m in range(6):                                                       # and his beard
        w.part = "beard"
        w.plate(UP * (-505 - 39 * m) + F * (235 + 9 * m), F, UP, (92 - 3 * m, 60, 35), KING if m % 2 else W.BLUE)
    block(w, UP * -690 + F * -60, (620.0, 250.0, 300.0), KING, "chest")
    for e in (-1, 1):
        block(w, UP * -640 + S * e * 385 + F * -30, (120.0, 330.0, 150.0), KING, "arm", 60)
        block(w, UP * -800 + S * e * 300 + F * 180, (110.0, 90.0, 390.0), KING, "arm", 55)
        block(w, UP * -875 + S * e * 150 + F * 240, (180.0, 110.0, 380.0), KING, "leg", 62)
        block(w, UP * -985 + S * e * 150 + F * 420, (170.0, 150.0, 90.0), KING, "leg", 58)
    block(w, UP * -905 - F * 170, (640.0, 160.0, 280.0), KING, "seat")
    for e in (-1, 1):                                                        # they have put him on a sledge
        for m in range(-6, 9):
            up = 5.0 * max(0, m - 5) ** 2
            p = S * e * 250 + F * 62 * m + UP * (-1010 + up)
            if fits(p, 440, 1172):
                w.part = "sledge"
                w.plate(p, UP, F, (62, 38, 58), ROPE if m % 2 else W.BLUE)
    man(w, UP * -808 + S * 150 + F * 330, UP, F - S * 0.4, ROPE, 0.95, ((0.9, 0.35), (0.9, 0.3)), part="man")      # clapping
    c = UP * -930 + S * -40 + F * 500
    man(w, c, UP, F, SAND, 1.15, ((0.9, 0.2), (0.9, 0.1)), part="man")       # and there he is
    for m in range(5):
        r = (15, 25, 28, 21, 13)[m]
        for i in range(6):
            g = math.tau * i / 6
            o = np.array([math.cos(g), 0, math.sin(g)])
            w.part = "jug"
            w.plate(c + F * 66 + UP * (74 + 15 * m) + o * r, o, UP, (r * 1.0, 8, 14), ROPE)
    for m in range(9):
        t = m / 8
        for x in (-1, 0, 1):
            p = c + F * (100 + 80 * t) + UP * (90 + 26 * t - 175 * t * t) + S * x * (14 + 24 * t)
            if fits(p, 440, 1174):
                w.part = "water"
                w.plate(p, S, F * 0.6 - UP * (0.2 + t), (11, 11, 24), SAND if x else W.BLUE)
    floor = lambda x, z: -905.0 + 0.00010 * x * x + 13 * math.sin(z / 43.0 + 0.9 * math.sin(x / 170.0)) + (60 if z < -560 else 0) * 0
    for k in range(4):                                                       # four long ropes, and all those people
        x0 = (-285.0, -95.0, 95.0, 285.0)[k]
        a = S * x0 * 0.5 + F * 500 + UP * -930
        last = None
        for m in range(14):
            t = m / 13
            g = 0.50 + 0.86 * t                                              # round they go, up the side of the world
            rr = 1010.0 - 6 * abs(k - 1.5)
            dirn = np.array([x0 * (1 + 0.7 * math.sin(math.pi * min(1, t * 1.2))) / 1.0, 0, 0])
            p = np.array([dirn[0], -math.cos(g) * rr, -math.sin(g) * rr])
            p = W.unit(p) * rr if np.linalg.norm(p) > 1 else p
            if last is not None and fits(p, 440, 1160):
                up = W.unit(-p)
                d = p - last
                if m > 1 and fits(p, 850, 1130):
                    w.part = "rope"
                    q = (p + last) / 2 + up * 64
                    w.plate(q, up, d, (15, 15, np.linalg.norm(d) * 0.9), ROPE)
                    for e in (-1, 1):
                        if (m + e) % 2 or m % 3:
                            man(w, p + S * e * 34 + up * 16 + d * 0.25 * e, up, d, SAND if (m + k) % 3 else ROPE, 0.72, ((0.6, 0.35), (0.2, 0.3)), stride=0.8, part="crowd")
            last = p
    for i in range(21):                                                      # the sand, with the wind marks on
        for j in range(17):
            g = -0.75 + 2.35 * (i + 0.5 * (j % 2)) / 21
            h = (j - 8) * 74.0
            rr = 1085.0 + 13 * math.sin(3.0 * i * 0.9 + 0.8 * math.sin(h / 160))
            p = np.array([h, -math.cos(g) * math.sqrt(rr ** 2 - h * h), -math.sin(g) * math.sqrt(rr ** 2 - h * h)])
            if fits(p, 700, 1168):
                w.part = "sand"
                wet = abs(h) < 190 and g < 1.0
                w.plate(p, -p, X, (54, 14, 70), SAND if i % 3 == 0 and not wet else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "jug", "man", "water", "snake", "beard", "cloth", "sledge", "leg", "arm", "chest", "seat", "crowd", "rope", "sand")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 160, -1160], [0, -160, 0], 126),
    "jug": eye([-330, -480, -760], [30, -850, -480], 88),
    "side": eye([-1010, 260, -520], [0, -300, 0], 108),
    "ropes": eye([420, 420, -560], [0, -520, -900], 104),
}
PARTS = {"nucleus": "Stonehead", "membrane": "Shallibemother", "cytoplasm": ("Dart", "streams"), "sky": "Horizon"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
