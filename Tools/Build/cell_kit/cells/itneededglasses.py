"""It is as big as a bus, and it can not see a thing.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itneededglasses"
SEED = 2918
NAME = "It Had to Have Glasses"
DESCRIPTION = "It took them twenty years, and it is as big as a bus, and it goes round the world above all the weather, so that nothing would ever be blurry again. And they pointed it at a star, and everybody stood round. And it was blurry. They thought that it must only want winding, so they wound it one way, and they wound it the other way. And then a man did some sums and he went very white. Somebody had rubbed the mirror wrong. They had rubbed it most beautifully, it was the smoothest thing that there has ever been. It was only that the machine that told them what shape to do had got a washer in the wrong place, and there was a bit of paint off. It was wrong by as much as a hair, if you cut the hair in fifty. They could not get it down. They could not send up another mirror. And a man was having a shower, in a hotel in Germany, and the shower was on one of those arms that slides up and down and folds out. And he looked at it. So seven of them went up, with a box, as big as a telephone box, and it had ten little mirrors in it, on arms like the shower, and every one of them was wrong as well, exactly the other way. And they put it in. It took five days. And it opened its eye. And there was somebody at the back of the room, late at night, who said, oh. There were galaxies all the way to the edge."
SUBJECT = "Hubble Space Telescope spherical aberration, COSTAR corrective optics, James Crocker, first servicing mission 1993, null corrector"
ORIGIN = {
    "maker": "a machine with a washer in the wrong place",
    "today": "everything is blurry",
    "needs": "a man who is having a shower",
}
FOIL, PEOPLE, SUN = W.TEAMS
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


def hoop(w, c, ax, r, n, size, part, dom, every=0, lean=0.0):
    a, b = W.tangent_pair(ax)
    for i in range(n):
        g = math.tau * i / n
        o = a * math.cos(g) + b * math.sin(g)
        p = c + o * r
        if fits(p, 440, 1168):
            w.part = part
            w.plate(p, o + ax * lean, np.cross(ax, o), (size[0], size[1], math.tau * r / n * 0.9), dom if not every or i % every == 0 else W.BLUE)


def build(w):
    for k in range(20):                                                      # it is as big as a bus
        z = -330.0 + 62 * k
        r = 520.0 if z < 420 else 610.0
        if math.hypot(r, z) > 1140:
            break
        hoop(w, Z * z, Z, r, round(math.tau * r / 58), (56, 14), "tube", FOIL if k in (0, 5, 12, 16) else W.BLUE, 0 if k in (0, 5, 12, 16) else 7)
    hoop(w, Z * 420, Z, 566, 60, (90, 14), "tube", FOIL, 0, 1.6)
    for i in range(220):
        g = i * W.GOLDEN
        r = 600 * math.sqrt((i + 0.5) / 220)
        p = np.array([r * math.cos(g), r * math.sin(g), 925.0])
        if fits(p, 480, 1160):
            w.part = "back"
            w.plate(p, Z, np.array([-math.sin(g), math.cos(g), 0]), (60, 14, 60), W.BLUE if i % 9 else FOIL)
    for k in range(9):                                                       # it has got a lid, and the lid is up
        for i in range(-5, 6):
            x = 88.0 * i
            y = 505 + 84.0 * k
            if (x / 500) ** 2 + ((y - 860) / 390.0) ** 2 < 1:
                p = np.array([x, y, -350 - 26.0 * k])
                if fits(p, 480, 1160):
                    w.part = "lid"
                    w.plate(p, Z + UP * 0.3, X, (78, 13, 82), FOIL if (i + k) % 6 == 0 else W.BLUE)
    for e in (-1, 1):                                                        # and two wings, that the sun goes in
        for i in range(5):
            for j in range(11):
                p = np.array([e * (600 + 76.0 * i), -330 + 66.0 * j, 160 - 26.0 * i])
                if fits(p, 480, 1160):
                    w.part = "sun wing"
                    w.plate(p, Z + X * e * 0.35, UP, (70, 11, 60), SUN if (i + j) % 2 == 0 else W.BLUE)
        for m in range(3):
            w.part = "arm"
            w.plate(np.array([e * (545 + 26.0 * m), 0, 178]), UP, X, (28, 28, 24), FOIL)
    for e in (-1, 1):                                                        # it had to have glasses
        c = np.array([e * 318.0, 10.0, -640.0])
        ax = W.unit(np.array([e * 0.16, 0, -1.0]))
        for k in range(3):
            hoop(w, c + ax * (22 - 22 * k), ax, 258 + 9 * (k == 1), 46, (34, 20), "glasses", PEOPLE)
        a, b = W.tangent_pair(ax)
        for i in range(16):                                                  # a shine on each of them
            t = -0.75 + 1.5 * i / 15
            p = c + X * (-88 + 60 * (i % 2)) * 1.0 + X * 150 * t + UP * 215 * t * (0.8 if i % 2 else 0.95)
            if math.hypot(*(p - c)[:2]) < 226 and fits(p, 440, 1168):
                w.part = "shine"
                w.plate(p, ax, X * 0.57 + UP * 0.82, (13, 7, 32), W.BLUE)
        for m in range(17):                                                  # they hook over the ears. It has not got any ears
            q = np.array([e * (590.0 + 10 * math.sin(m)*0), 60.0, -610 + 47.0 * m])
            if m > 13:
                q += UP * -26.0 * (m - 13) ** 1.6
            if fits(q, 440, 1168):
                w.part = "glasses"
                w.plate(q, X, Z if m < 14 else Z - UP * 0.9, (32, 18, 43), PEOPLE)
    for m in range(7):
        t = -1 + 2 * m / 6
        w.part = "glasses"
        w.plate(np.array([66.0 * t, 62 + 34 * (1 - t * t), -668.0]), Z, X - UP * 0.9 * t, (30, 24, 24), PEOPLE)
    box = np.array([-420.0, -560.0, -640.0])                                 # so seven of them went up, with a box
    d = W.unit(np.array([0.5, 0.35, 0.8]))
    s = W.unit(np.cross(UP, d))
    v = np.cross(d, s)
    for i in range(3):
        for j in range(2):
            for e in (-1, 1):
                w.part = "box"
                w.plate(box + d * (i - 1) * 62 + s * (j - 0.5) * 60 + v * 62 * e, v * e, d, (56, 12, 58), FOIL if i == 1 else W.BLUE)
                w.plate(box + d * (i - 1) * 62 + v * (j - 0.5) * 60 + s * 62 * e, s * e, d, (56, 12, 58), W.BLUE if i == 1 else FOIL)
    for k in range(10):                                                      # with ten little mirrors in it, on arms like the shower
        a = box + d * 105
        g = math.tau * k / 10
        o = s * math.cos(g) + v * math.sin(g)
        elbow = a + o * (62 + 16 * (k % 2)) + d * 22
        tip = a + o * (110 + 20 * (k % 2)) + d * 82
        w.part = "little arm"
        for p, q in ((a + o * 20, elbow), (elbow, tip)):
            w.plate((p + q) / 2, np.cross(q - p, X), q - p, (9, 9, np.linalg.norm(q - p) * 0.8), W.BLUE)
        w.plate(tip + d * 14, d - o * 0.4, o, (31, 9, 31), SUN)
    crew = ((-640, -470, -560, 0.3), (-300, -745, -600, -0.2), (330, -640, -560, 0.5), (700, -420, -480, -0.6), (560, 560, -560, 0.4), (-640, 520, -520, -0.4), (60, -800, -330, 0.1))
    for i, (x, y, z, r) in enumerate(crew):
        c = np.array([x, y, z], float)
        up = W.unit(np.array([math.sin(r), math.cos(r), 0.1 * (i % 3 - 1)]))
        man(w, c, up, box - c if i < 2 else -c, PEOPLE, 0.92, ((0.9, 0.5), (0.7, 0.2)), stride=0.4 * (i % 2), part="somebody")
        w.part = "pack"
        f = W.unit((box - c if i < 2 else -c) - up * ((box - c if i < 2 else -c) @ up))
        w.plate(c + up * 108 - f * 40, f, up, (56, 26, 74), SUN)
    for i, q in enumerate(W.fibonacci(90)):                                  # there were galaxies, all the way to the edge
        if q[2] < -0.15 or q[2] > 0.75 or abs(q[1]) < 0.35:
            continue
        a, b = W.tangent_pair(q)
        for m in range(9):
            g = 1.1 * m + i
            r = 7 + 5.2 * m
            p = q * 1120 + a * r * math.cos(g) + b * r * 0.55 * math.sin(g)
            if fits(p, 700, 1165):
                w.part = "galaxy"
                w.plate(p, q, a * -math.sin(g) + b * math.cos(g), (9, 6, 14), SUN if m < 3 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "glasses", "somebody", "pack", "box", "little arm", "tube", "lid", "arm", "sun wing", "back", "shine", "galaxy")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 40, -1178], [0, 0, 0], 122),
    "glasses": eye([-520, 340, -1040], [0, 0, -400], 100),
    "box": eye([-760, -760, -480], [-380, -540, -600], 84),
    "side": eye([1130, 330, -60], [0, 0, 200], 112),
}
PARTS = {"nucleus": "Iris", "membrane": "Thebottomline", "cytoplasm": ("Star", "even"), "sky": "Lastoneforthebus"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
