"""It was twelve seconds, and he was lying on his front.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwastwelveseconds"
SEED = 2875
NAME = "He Had to Lie Down to Do It"
DESCRIPTION = "They had a shop for bicycles. They were brothers and they always argued, and half way through they would change over and each of them argued for the other one. They had thought about it more than anybody. Everybody else was making something that would go up. They said, going up is easy, what do you do when you want to go round a corner? So they watched some buzzards. And they made it so that you could twist the wings, with a wire, and you did it with your hips. They made a box with a fan in it to try things in. They had to make the engine as well, nobody would sell them one. Then they went where it was windy and there was nothing to bump into, only sand. They tossed a penny. And he lay down in it, on his front, next to the engine, and it ran along a plank and off the end. It was not as far as from one end of a jumbo jet to the other. It was twelve seconds. Five people saw it, and one was a boy. They did three more. Then the wind got under it and rolled it over and over, and it never flew again. They had their dinner and they sent their father a telegram."
SUBJECT = "Wright brothers first powered flight, Kitty Hawk 1903, Wright Flyer biplane, wing warping, launching rail, Kill Devil Hills, bicycle makers, wind tunnel, Orville prone"
ORIGIN = {
    "maker": "two brothers with a shop for bicycles",
    "today": "it has been up for eleven seconds",
    "needs": "somebody to lie down in it",
}
CLOTH, WIRE, SAND = W.TEAMS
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

F = W.unit(np.array([-0.16, 0.10, -1.0]))        # the way that it is going
R = W.unit(np.cross(UP, F))                      # along the wing
V = np.cross(F, R)
C = np.array([0.0, 560.0, -40.0])


def on(x, y, z):
    """A place on it: x along the wing, y up, z forwards. The ends of the wings are twisted, with a wire, and he does it with his hips."""
    tw = 0.24 * (x / 800.0) ** 3 if abs(x) > 1 else 0.0
    y = y - 26 * (x / 800.0) ** 2 + z * tw
    return C + R * x + V * y + F * z


def stick(w, a, b, dom, part, wide=12, step=48):
    d = b - a
    L = np.linalg.norm(d)
    n = max(1, round(L / step))
    e = W.tangent_pair(d / L)[0]
    for m in range(n):
        p = a + d * (m + 0.5) / n
        if fits(p, 425, 1172):
            w.part = part
            w.plate(p, e, d, (wide, wide, L / n * 0.92), dom)


def build(w):
    for up in (-60.0, 200.0):                                                # two wings. They were a brother each
        for i in range(-15, 16):
            x = 54.0 * i
            for j in range(4):
                z = 84 - 52 * j
                camber = 17 * math.sin(math.pi * (j + 0.5) / 4)
                p = on(x, up + camber, z)
                p2 = on(x, up + 17 * math.sin(math.pi * (j + 0.9) / 4), z - 20)
                if up < 0 and i in (0, 1) and j < 3:
                    continue
                if fits(p, 425, 1174):
                    w.part = "wing"
                    w.plate(p, np.cross(R, p2 - p) * (1 if np.cross(R, p2 - p) @ V > 0 else -1), R, (48, 11, 50), CLOTH if i % 3 == 0 or j == 0 else W.BLUE)
    for i in range(-4, 5):                                                   # sticks in between, and wires
        x = 196.0 * i
        for z in (74, -62):
            stick(w, on(x, -46, z), on(x, 196, z), WIRE, "strut", 14)
        if i < 4:
            for a, b in ((-46, 190), (190, -46)):
                stick(w, on(x + 14, a, 78), on(x + 182, b, 78), W.BLUE, "wire", 7, 42)
    for e in (-1, 1):                                                        # a little pair of wings in front, for up and down
        stick(w, on(70 * e, -50, 80), on(56 * e, 20, 430), WIRE, "strut", 13)
        stick(w, on(70 * e, 150, 80), on(56 * e, 90, 430), WIRE, "strut", 13)
        stick(w, on(60 * e, -50, -110), on(40 * e, 30, -430), WIRE, "strut", 13)
        stick(w, on(60 * e, 180, -110), on(40 * e, 130, -430), WIRE, "strut", 13)
    for y in (10, 104):
        for i in range(-3, 4):
            for j in range(2):
                p = on(54.0 * i, y, 470 - 50 * j)
                if fits(p, 425, 1174):
                    w.part = "front"
                    w.plate(p, V, R, (46, 11, 50), CLOTH if j == 0 else W.BLUE)
    for e in (-1, 1):                                                        # and a tail, for left and right
        for y in range(4):
            for j in range(2):
                p = on(38 * e, -20 + 52 * y, -440 - 48 * j)
                if fits(p, 425, 1174):
                    w.part = "front"
                    w.plate(p, R, V, (44, 11, 48), CLOTH if j else W.BLUE)
    for e in (-1, 1):                                                        # two propellers, that they made out of a plank
        c = on(230 * e, 66, -150)
        g0 = 0.7 * e
        for m in range(-5, 6):
            if m:
                q = R * math.cos(g0) + V * math.sin(g0)
                w.part = "prop"
                w.plate(c + q * 29 * m, F + np.cross(F, q) * 0.7 * np.sign(m), q, (34 + 3 * abs(m), 12, 27), WIRE)
        for i in range(8):
            g = math.tau * i / 8
            w.plate(c + (R * math.cos(g) + V * math.sin(g)) * 22 + F * 18, R * math.cos(g) + V * math.sin(g), F, (15, 10, 34), W.BLUE)
    p = on(-50, -30, 40)                                                     # there he is, lying on his front
    T.limb(w, [on(-58, -14, 96), on(-58, -10, 30), on(-58, -14, -60)], 25, SAND, 22)
    for q in W.fibonacci(16):
        w.part = "him"
        w.plate(on(-58, 4, 140) + q * 26, q, W.tangent_pair(q)[0], (20, 11, 20), SAND if q @ F < 0.2 else W.BLUE)
    for e in (-1, 1):
        w.part = "him"
        T.limb(w, [on(-58 + 14 * e, -18, -70), on(-58 + 17 * e, -20, -170)], 11, W.BLUE, 20)
        T.limb(w, [on(-58 + 28 * e, -10, 90), on(-58 + 34 * e, -16, 160)], 9, SAND, 20)
    for i in range(5):                                                       # and there is the engine. Nobody would sell them one
        for y in range(3):
            w.part = "engine"
            w.plate(on(50 + 24 * (y - 1), -14 + 25 * (y % 2), 78 - 33 * i), V, F, (22, 40, 29), WIRE if i % 2 else W.BLUE)
    low = -640.0
    for i in range(1500):                                                    # sand, and nothing to bump into
        g = i * W.GOLDEN
        r = 1010 * math.sqrt((i + 0.5) / 1500)
        x, z = r * math.sin(g), -r * math.cos(g)
        h = 74 * math.sin(x / 260 + 0.7 + 0.8 * math.sin(z / 330)) + 16 * math.sin((x * 0.35 + z) / 34)
        hx = 74 / 260 * math.cos(x / 260 + 0.7 + 0.8 * math.sin(z / 330))
        p = np.array([x, low + h, z])
        if fits(p, 470, 1168):
            w.part = "sand"
            crest = math.sin((x * 0.35 + z) / 34) > 0.62
            w.plate(p, [-hx, 1, -0.4 * math.cos((x * 0.35 + z) / 34)], [1, hx, -0.35], (30, 12, 66), SAND if crest else W.BLUE)
    for i in range(18):                                                      # it ran along a plank, and off the end
        p = np.array([70.0 - 6 * i, low + 118, 640.0 - 40 * i])
        if fits(p, 440, 1165):
            w.part = "rail"
            w.plate(p, UP, F, (34, 17, 37), WIRE)
            if i % 3 == 0:
                for m in range(2):
                    w.plate(p - UP * (28 + 34 * m), X, UP, (15, 15, 30), W.BLUE)
    for i, (x, z, k, a) in enumerate(((-330.0, -560.0, 1.6, ((0.6, 1.0), (0.3, 0.5))), (380.0, -470.0, 1.3, ((0.4, 1.0), (0.4, 1.0))), (520.0, -330.0, 1.35, ((0.3, 0.2), (0.6, 0.7))), (640.0, -180.0, 1.3, ((0.2, -0.3), (0.5, 0.8))), (250.0, -640.0, 0.85, ((0.5, 1.2), (0.5, 1.2))))):
        h = 74 * math.sin(x / 260 + 0.7 + 0.8 * math.sin(z / 330)) + 12      # five people saw it, and one was a boy
        man(w, np.array([x, low + h, z]), UP, np.array([-0.3 * np.sign(x), 0, -0.6]), CLOTH if i else WIRE, k, a, stride=0.9 if i == 0 else 0.0, part="man")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "him", "engine", "prop", "strut", "wing", "front", "wire", "man", "rail", "sand")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, -120, -1172], [0, 60, 0], 122),
    "him": eye([-260, 720, -900], [-40, 540, -60], 88),
    "under": eye([620, -280, -940], [0, 330, -60], 104),
    "behind": eye([-300, 180, 1130], [0, 200, 0], 108),
}
PARTS = {"nucleus": "Anyminutenow", "membrane": "Geese", "cytoplasm": ("Repairs", "streams"), "sky": "Blueprint"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
