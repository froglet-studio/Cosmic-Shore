"""There was one that got as far as the second act.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "mostlytheletters"
SEED = 2808
NAME = "They Have Had the Whole of For Ever"
DESCRIPTION = "Somebody said that if you gave a lot of monkeys a typewriter each, and you waited for ever, then one of them would write out all of Shakespeare. It is quite true. It is only hitting the right key, and then hitting the right key again. So here they are. There is paper everywhere. One of them has done nothing but the letter S. One of them is sitting on hers. They gave some real ones a computer in a zoo once, for a month, and they got five pages, and it was mostly S, and then they did something on the keyboard that I shall not tell you about. But that is not for ever. It has been a very long time now, and over there by the window there is one with his tongue out who has got To be or not to be, that is the gazunkle."
SUBJECT = "The infinite monkey theorem, monkeys with typewriters typing Shakespeare, Hamlet, random letters, probability, eternity, Emile Borel"
ORIGIN = {
    "maker": "a man who said for ever, and somebody who took him at his word",
    "today": "To be or not to be, that is the gazunkle",
    "needs": "a little bit longer",
}
A, B, C = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
CROWD = 8


def monkey(w, c, u, f, dom, k, mood):
    """One of them, sitting down to it, or not."""
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    w.part = "monkey"
    T.limb(w, [h(-30, 28), h(-22, 78), h(-4, 128)], 38 * k, dom, 25 * k)
    head = h(16, 182 - 14 * (mood == 1))
    for q in W.fibonacci(26):
        w.plate(head + q * 39 * k, q, W.tangent_pair(q)[0], (24 * k, 11 * k, 24 * k), W.BLUE if q @ f > 0.55 else dom)
    w.part = "face"
    for z in (-15, 0, 15):
        w.plate(head + (f * 54 - u * 15 + s * z) * k, f, s, (26 * k, 17 * k, 14 * k), dom)
    for e in (-1, 1):
        w.plate(head + (f * 44 + u * 13 + s * 14 * e) * k, f, u, (13 * k, 12 * k, 15 * k), dom)
        for q in range(6):
            g = math.tau * q / 6
            d = u * math.cos(g) + f * math.sin(g) * 0.5
            w.part = "ear"
            w.plate(head + (s * e * 61 + d * 17) * k, s, d, (17 * k, 11 * k, 20 * k), W.BLUE if q % 2 else dom)
        up = 1.0 if mood == 2 and e == 1 else 0.0
        w.part = "monkey"
        T.limb(w, [h(-2, 118, 42 * e), h(24, 82 + 66 * up, 68 * e), h(84 - 40 * up, 84 + 130 * up, 34 * e)], 12 * k, dom, 22 * k)
        T.limb(w, [h(-24, 24, 26 * e), h(32, 40, 58 * e), h(52, 4, 50 * e)], 14 * k, dom, 22 * k)
    pts = [h(-60, 20), h(-116, 22), h(-150, 66), h(-140, 124), h(-104, 142), h(-90, 112)]
    T.limb(w, pts, 9 * k, dom, 22 * k)


def typewriter(w, c, u, f, dom, k, page):
    """f is the way it faces, which is at the monkey. The paper comes up at the back."""
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    for m in range(4):                                                       # four rows of keys, going up like stairs
        for i in range(-3, 4):
            w.part = "key"
            w.plate(h(44 - 22 * m, 20 + 13 * m, 21 * i + 6 * (m % 2)), u, f, (15 * k, 11 * k, 15 * k), dom if (i + m) % 3 else W.BLUE)
    for i in range(-3, 4):
        for m in range(2):
            w.part = "case"
            w.plate(h(-52, 24 + 36 * m, 25 * i), f, s, (33 * k, 26 * k, 23 * k), W.BLUE)
        w.part = "case"
        w.plate(h(-52, 86, 27 * i), u, s, (30 * k, 24 * k, 24 * k), W.BLUE)
    for e in (-1, 1):
        w.plate(h(-52, 86, 112 * e), s, u, (36 * k, 15 * k, 36 * k), dom)
        w.plate(h(4, 22, 88 * e), s, f, (36 * k, 13 * k, 88 * k), W.BLUE)
    for m in range(page):                                                    # what it has written so far
        p = h(-58 - 0.55 * m * m, 116 + 25 * m)
        t = W.unit(u * 25 - f * 1.1 * m)
        for i in range(-2, 3):
            w.part = "page"
            w.plate(p + s * 29 * i * k, np.cross(s, t), t, (27 * k, 8 * k, 22 * k), W.BLUE if m % 2 == 0 or (i * 7 + m * 3) % 5 == 0 else W.BLUE)


def build(w):
    turn = np.array([[0.94, 0.0, 0.34], [0.12, 0.94, -0.33], [-0.32, 0.35, 0.88]])
    seats = np.array([[a, b, c] for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], float) @ turn.T
    seats /= np.linalg.norm(seats, axis=1)[:, None]
    for i, u in enumerate(seats):
        side = np.array([1.0, 0, 0]) * (1 if i % 2 else -1) + np.array([0, 0, -0.55])
        f = W.unit(side - u * (side @ u))
        s = np.cross(u, f)
        dom = W.TEAMS[i % 3]
        k = 1.72
        c = u * 580 - f * 115
        for a in range(-3, 4):                                               # the desk, and the floor it stands on
            for b in range(-1, 2):
                p = u * 558 + f * 56 * a + s * 56 * b
                if fits(p, 470, 1160):
                    w.part = "floor"
                    w.plate(p, u, f, (52, 12, 52), W.BLUE)
        monkey(w, c, u, f, dom, k, (0, 1, 2)[(i * 5) % 3])
        if i % 4 != 3:
            typewriter(w, u * 582 + f * 125, u, -f, W.TEAMS[(i + 1) % 3], 1.62, 5 + i % 4)
        else:                                                                # and one who is sitting on it
            typewriter(w, u * 582 + f * 125, u, -f, W.TEAMS[(i + 1) % 3], 1.62, 2)
    rng = np.random.default_rng(12)
    down = []
    for _ in range(4000):                                                    # paper, all over the place
        if len(down) >= 26:
            break
        p = W.unit(rng.normal(size=3)) * rng.uniform(820, 1100)
        if any(np.linalg.norm(p - q) < 150 for q in down) or min(np.linalg.norm(p - u * 760) for u in seats) < 330 or p[2] < -500:
            continue
        down.append(p)
        n = W.unit(rng.normal(size=3))
        a, b = W.tangent_pair(n)
        dom = W.TEAMS[len(down) % 3]
        for m in range(4):
            for i in range(-1, 2):
                q = p + b * 25 * (m - 1.5) + a * 32 * i + n * 5 * (m - 1.5) ** 2
                w.part = "sheet"
                w.plate(q, n, b, (30, 9, 22), W.BLUE if m % 2 == 0 or rng.random() < 0.4 else dom)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "face", "ear", "monkey", "key", "case", "page", "floor", "sheet")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1174], [0, 0, 0], 118),
    "one": eye([-420, 380, -980], [-60, 200, -500], 88),
    "side": eye([1130, 160, 200], [0, 0, 0], 112),
    "above": eye([200, 1120, -260], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Tumblers", "membrane": "Script", "cytoplasm": ("Ash", "even"), "sky": "Vigil"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
