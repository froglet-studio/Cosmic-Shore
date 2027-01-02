"""They have had to change that bit as well.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "everyplank"
SEED = 2832
NAME = "It Is the Same Boat and There Is None of It Left"
DESCRIPTION = "He came home in it, and they were so pleased that they kept it. It stood in the harbour. After a time one of the planks went soft, so they took it out, and put in a new one, just the same. You would not call that a different boat. Then there was another. It went on for hundreds of years, one plank and then one plank, and a mast, and there came a morning when somebody put in the last of the new ones, and there was not a splinter that he had ever stood on. And is it his? It has never been anything else. It has not moved. But there was a man who had been keeping the old bits. He had every one of them in a shed. He has just finished nailing them together, and he has opened the doors, and there is his boat, with the rot in it. So now there are two of them. They are looking at each other. You are much the same, you know. You were all somebody else's dinner seven years ago."
SUBJECT = "The ship of Theseus, paradox of identity, replacing every plank of a ship, Plutarch, Hobbes second ship rebuilt from the old planks, trireme in Athens harbour"
ORIGIN = {
    "maker": "a harbour that kept changing the planks, and a man who kept the planks",
    "today": "he has just opened the doors of his shed",
    "needs": "somebody to say which one is his",
}
NEW, OLD, SAIL = W.TEAMS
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


def ship(w, c, f, dom, old):
    """A long ship with an eye on it. f is the way it is looking."""
    rng = np.random.default_rng(7)                                           # the same planks, both times
    f = W.unit(f)
    s = np.cross(UP, f)
    L = 800.0
    wide = lambda t: 118 * max(0.0, math.sin(math.pi * min(1.0, max(0.0, t * 0.94 + 0.03)))) ** 0.55
    keel = lambda t: 150 * abs(2 * t - 1) ** 2.6
    n = 17
    for i in range(n):
        t = (i + 0.5) / n
        for j in range(-5, 6):
            a = j / 5 * 1.42
            x = L * (t - 0.5)
            p = c + f * x + s * wide(t) * math.sin(a) + UP * (keel(t) - 128 * math.cos(a) * (1 - 0.25 * abs(2 * t - 1)))
            nn = s * math.sin(a) * 1.0 - UP * math.cos(a)
            gone = rng.random() < 0.16
            turn = rng.normal() * 0.09
            if old and gone:
                continue
            if fits(p, 455, 1165):
                w.part = "hull"
                along = f + UP * (keel(min(1, t + 0.04)) - keel(max(0, t - 0.04))) / (0.08 * L)
                if old:
                    along = along + turn * np.cross(nn, f)
                    p = p + nn * rng.uniform(-7, 7)
                w.plate(p, nn, along, (40, 13, L / n * 0.95), dom if (j + 5) % 4 != 2 else W.BLUE)
    for e, m0 in ((1, 9), (-1, 9)):                                          # up at the front and curled at the back
        for m in range(m0):
            b = m * (0.24 if e < 0 else 0.10)
            p = c + f * e * (L * 0.5 + 22 * math.sin(b * 1.0) * (1 if e > 0 else -2.2) + 6) + UP * (118 + 34 * m * math.cos(b * 0.6))
            if fits(p, 455, 1165):
                w.part = "post"
                w.plate(p, f, UP + f * 0.3 * math.sin(b) * e, (34 - 2 * m, 24, 32), dom if m % 3 else W.BLUE)
    for e in (-1, 1):                                                        # its eyes
        o = c + f * L * 0.375 + s * (wide(0.88) + 14) * e + UP * 26
        for k in range(9):
            g = math.tau * k / 9
            w.part = "eye"
            w.plate(o + (f * math.cos(g) + UP * math.sin(g)) * 30, s, UP * math.cos(g) - f * math.sin(g), (12, 14, 19), W.BLUE)
        w.plate(o + s * 3 * e, s, UP, (24, 15, 24), SAIL)
        for i in range(9):                                                   # oars
            t = 0.2 + 0.066 * i
            if old and i % 3 == 1:
                continue
            a = c + f * L * (t - 0.5) + s * (wide(t) + 8) * e + UP * 6
            b = a + s * 150 * e - UP * (128 if not old else 60 + 22 * i) - f * 40
            for m in range(4):
                p = a + (b - a) * (m + 0.6) / 4
                if fits(p, 455, 1165):
                    w.part = "oar"
                    w.plate(p, f, b - a, (12 if m < 3 else 28, 10, 43), W.BLUE if m < 3 else dom)
    for m in range(13):                                                      # a mast, and a sail
        p = c + UP * (-60 + 47 * m)
        if fits(p, 455, 1165):
            w.part = "mast"
            w.plate(p, f, UP, (19, 19, 44), dom)
    for x in range(-4, 5):
        for y in range(6):
            q = (x / 4.4) ** 2
            p = c + s * 0 + X * 50 * x + UP * (212 + 50 * y) - np.array([0, 0, 1.0]) * (62 * (1 - q) * math.sin(math.pi * (y + 0.8) / 6.6) + 16)
            hole = old and ((x * 3 + y * 5) % 7 == 0 or (y == 0 and x % 2))
            if hole or not fits(p, 455, 1165):
                continue
            w.part = "sail"
            w.plate(p, Z + X * 0.24 * x / 4, UP, (47, 9, 47), SAIL if x % 3 else W.BLUE)


def build(w):
    y = -300.0
    ship(w, np.array([-545.0, y, -470.0]), np.array([1.0, 0, -0.42]), NEW, False)
    ship(w, np.array([545.0, y, -470.0]), np.array([-1.0, 0, -0.42]), OLD, True)
    for i in range(1500):                                                    # the harbour, with the light on it
        r = 1130 * math.sqrt((i + 0.5) / 1500)
        g = i * W.GOLDEN
        p = np.array([r * math.cos(g), y - 168 + 12 * math.sin(r / 40 + 2 * g), r * math.sin(g)])
        if i % 5 < 2 and fits(p, 470, 1150):
            w.part = "water"
            w.plate(p, UP, X, (13, 9, 66), W.BLUE)
    c = np.array([700.0, y - 150, 330.0])                                    # his shed, with the doors open
    f = np.array([0.0, 0, -1.0])
    for x in range(-4, 5):
        for m in range(7):
            for z, keep in ((190, True), (-60, abs(x) == 4)):
                p = c + X * 48 * x + UP * 48 * m + Z * z
                if keep and fits(p, 455, 1165):
                    w.part = "shed"
                    w.plate(p, Z, UP, (44, 12, 45), OLD if (x + 9) % 3 else W.BLUE)
        for m in range(4):
            for e in (-1, 1):
                p = c + X * 48 * x + UP * (345 + 34 * m) + Z * (65 + e * (150 - 48 * m))
                if fits(p, 455, 1165):
                    w.part = "shed"
                    w.plate(p, UP * 0.8 + Z * 0.58 * e, X, (54, 12, 45), SAIL if (x + m) % 3 else W.BLUE)
    man(w, np.array([120.0, y - 150, -700.0]), UP, np.array([-0.4, 0, -1.0]), OLD, 1.35, ((0.8, 0.9), (0.3, -0.6)), part="man")
    man(w, np.array([-130.0, y - 150, -690.0]), UP, np.array([0.5, 0, -1.0]), SAIL, 1.45, ((0.4, -0.5), (0.7, 0.6)), hat=NEW, part="man")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "man", "eye", "post", "hull", "mast", "sail", "oar", "shed", "water")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 160, -1165], [0, -20, 0], 118),
    "new": eye([-300, 60, -1120], [-560, -160, -400], 92),
    "old": eye([300, 60, -1120], [560, -160, -400], 92),
    "above": eye([0, 940, -690], [0, -200, -200], 108),
}
PARTS = {"nucleus": "Thereisonepieceover", "membrane": "Rigging", "cytoplasm": ("Carpentry", "rings"), "sky": "Blueprint"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
