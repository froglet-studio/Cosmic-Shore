"""You put your feet in here, and you look in there.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "roomforhertoes"
SEED = 2928
NAME = "There Is Plenty of Room for Her Toes"
DESCRIPTION = "It was in the shoe shop, next to the counter, and it was made of wood like a wardrobe. You had your new shoes on. And you stood up on the step, and there was a slot at the bottom, and you put your feet in it. And there were three places to look in at the top. There was one for you and one for your mum, and there was one for the man. And he pressed the button, and it hummed. And there were your feet. They were green. You could see all of the bones, and you could see all the little nails in the shoe going round the edge, and you could make your toes go. I made mine go. The man had a little stick, and he pointed, and he said, there is plenty of room for her toes, madam, she will get another year out of those. And we would go in on the way home from school, when he was busy, and have another go. We went in every day. It was the best thing in the whole street. Nobody had thought about it. The man did it all day long. And then somebody did think, and one day we went in and there was only a square on the carpet where it had been. And it was all just the man with his thumb, after that."
SUBJECT = "Shoe-fitting fluoroscope, Pedoscope, X-ray machine in shoe shops 1920s to 1950s, foot bones in shoes, green fluorescent screen, radiation dose"
ORIGIN = {
    "maker": "a wooden box in the shoe shop, with a slot in it",
    "today": "she is making her toes go, and he is pointing with the stick",
    "needs": "you to stand on the step and keep still",
}
BONE, BOX, SHOE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])


def bone(w, p, q, r, dom=None, part="bone"):
    """Thin in the middle and thick at both ends, as they are."""
    d = q - p
    n = max(3, int(np.linalg.norm(d) / 30))
    for i in range(n):
        t = (i + 0.5) / n
        k = r * (0.62 + 0.75 * abs(2 * t - 1) ** 2)
        w.part = part
        for e in range(5):
            g = math.tau * e / 5
            a, b = W.tangent_pair(W.unit(d))
            o = a * math.cos(g) + b * math.sin(g)
            w.plate(p + d * t + o * k, o, d, (k * 1.2, 10, np.linalg.norm(d) / n * 0.92), BONE if dom is None else dom)


def foot(w, e, wiggle):
    """Looked down on. Up the picture is the way that the toes go."""
    at = lambda x, y, z=0.0: np.array([e * (300 + x), y, -560.0 - z])
    heel = at(10, -610)
    for q in W.fibonacci(46):
        p = heel + q * np.array([84.0, 118, 60])
        w.part = "bone"
        w.plate(p, q / np.array([84.0, 118, 60]), W.tangent_pair(q)[0], (44, 12, 44), BONE)
    for i, (x, y, r) in enumerate(((-58, -430, 50), (44, -440, 46), (-86, -325, 42), (-10, -318, 40), (62, -330, 42), (118, -345, 34))):
        for q in W.fibonacci(16):
            w.part = "bone"
            w.plate(at(x, y) + q * r, q, W.tangent_pair(q)[0], (r * 0.72, 11, r * 0.72), BONE)
    for i in range(5):
        x0, x1 = -98 + 50.0 * i, -150 + 76.0 * i
        far = 70 - 34.0 * abs(i - 0.7)
        bone(w, at(x0, -262), at(x1, far), 25 if i == 0 else 14)
        up = 34 * math.sin(i * 1.3 + wiggle)
        lens = (150, 118) if i == 0 else (96, 62, 48)
        y, z = far + 34, 0.0
        for k, long in enumerate(lens):
            bone(w, at(x1 - 5 * k, y, z), at(x1 - 5 * k - 5, y + long, z + up * 0.6), (23 if i == 0 else 13) - 2 * k)
            y, z = y + long + 26, z + up * 0.6


def build(w):
    foot(w, -1, 0.4)
    foot(w, 1, 2.2)
    for e in (-1, 1):                                                        # the shoe does not show, only the edge of it, and all of the nails
        for i in range(96):
            g = math.tau * i / 96
            wide = (228 + 26 * math.sin(g)) * (1 - 0.22 * math.cos(2 * g + 0.4))
            p = np.array([e * (300 - 10 + wide * math.cos(g)), -135 + 640 * math.sin(g), -545.0])
            if fits(p, 470, 1150):
                w.part = "sole"
                o = W.unit(np.array([math.cos(g) * e, 0.45 * math.sin(g), 0]))
                w.plate(p, o, np.cross(o, Z), (54, 17, 39), SHOE)
                if i % 2:
                    w.part = "nail"
                    w.plate(p - o * 40, Z, UP, (15, 15, 15), SHOE)
    for i in range(-13, 14):                                                 # the box: it is a wardrobe, really
        for y, z0 in ((800.0, 1), (-862.0, 1)):
            for j in range(-8, 9):
                p = np.array([62.0 * i, y, 62.0 * j])
                if fits(p, 470, 1150):
                    w.part = "box"
                    w.plate(p, UP, X, (57, 12, 57), BOX)
    for e in (-1, 1):
        for j in range(-9, 10):
            for m in range(-13, 13):
                p = np.array([e * 850.0, 30 + 62.0 * m, 62.0 * j])
                if fits(p, 470, 1150):
                    w.part = "box"
                    w.plate(p, X, UP, (57, 12, 57), BOX if m % 5 else SHOE)
    for i in range(-13, 14):
        for m in range(-13, 13):
            p = np.array([62.0 * i, 30 + 62.0 * m, 640.0])
            if fits(p, 470, 1150):
                w.part = "screen"
                w.plate(p, Z, UP, (57, 13, 57), BONE if (i + m) % 2 else W.BLUE)
    p, q = np.array([735.0, -560, -640]), np.array([395.0, 250, -690.0])     # that is his stick
    w.part = "stick"
    T.limb(w, [p, (p + q) / 2, q], 15, SHOE, 34)
    for x in (-430.0, 0.0, 430.0):                                           # three places to look: hers, and her mother's, and his
        for i in range(18):
            g = math.tau * i / 18
            o = np.array([math.cos(g), 0, math.sin(g) * 0.8])
            for m in range(2):
                p = np.array([x, 850.0 + 52 * m, -120.0]) + o * 112
                if fits(p, 470, 1165):
                    w.part = "eyepiece"
                    w.plate(p, o, UP, (36, 14, 47), SHOE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "stick", "bone", "nail", "sole", "eyepiece", "box", "screen")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, -40, -1175], [0, -60, 0], 112),
    "toes": eye([-60, 480, -1040], [-330, 60, -540], 86),
    "nails": eye([720, -760, -780], [300, -200, -540], 92),
    "slots": eye([-560, 960, -640], [150, 560, 0], 96),
}
PARTS = {"nucleus": "Shoehouse", "membrane": "Zellige", "cytoplasm": ("Sock", "even"), "sky": "Hearth"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Beetle", "Time", 3), ("Ant", "Mass", 3), ("Glasscud", "Time", 3), ("Silkmoth", "Space", 2))]
HIVES = []
