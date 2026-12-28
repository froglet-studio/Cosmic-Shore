"""It is only about the tax on a temple, and it is the best thing that anybody ever found.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "saysitthreetimes"
SEED = 2848
NAME = "It Says the Same Thing Three Times"
DESCRIPTION = "Some soldiers were mending a wall, and there was a black stone in it with writing on. It had been broken, and it had been built in upside down for all that anybody knew. There was writing at the bottom that people could read. And there was writing at the top that nobody could, it was all birds and feet and little baskets, and nobody had been able to say one word of it for fourteen hundred years. And in the middle there was something else. It says the same thing three times. So then you have got it, you would think. It took them twenty years. There were some birds with a line drawn round them, and that had to be a name, because a king has got the same name whatever you talk. And there was a lion in it, and the lion was an L. He ran all the way down the street to tell his brother, and he said I have got it, and he fell flat on the floor. It says that the priests need not pay for the wine."
SUBJECT = "The Rosetta Stone, Champollion deciphering Egyptian hieroglyphs, Demotic and Greek, cartouche of Ptolemy, Thomas Young, trilingual decree, basalt stele"
ORIGIN = {
    "maker": "some priests, a stone, and a wall that needed mending",
    "today": "somebody has just seen that there is a lion in it",
    "needs": "a brother, at the other end of the street",
}
BIRDS, TALK, GREEK = W.TEAMS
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

R = 730.0
PX = 0.0305
PICTURES = (
    (".##..", "####.", ".###.", ".####", ".#.#."), ("..#..", ".###.", "#.#.#", ".###.", "..#.."), ("##...", "##...", "#####", "####.", "#..#."),
    (".....", "#.#.#", ".#.#.", "#.#.#", "....."), ("#....", "#....", "#....", "####.", "####."), (".###.", "#.#.#", "#####", ".#...", "##..."),
    ("..#..", "..##.", "..##.", "..#..", "..#.."), (".....", "#####", "#####", ".###.", "....."), ("#.#.#", "#.#.#", "#####", ".###.", ".###."),
)
LION = (".##..", "####.", ".####", ".####", ".#.#.")
LETTERS = ("###|#..|#..|#..", "###|#.#|#.#|###", "#.#|#.#|###|#.#", "###|.#.|.#.|.#.", ".#.|#.#|###|#.#", "#..|#..|#..|###", "###|#..|##.|###", "#.#|##.|##.|#.#", "###|#.#|###|#..")


def on(a, b, r=R):
    o = np.array([math.sin(a) * math.cos(b), math.sin(b), -math.cos(a) * math.cos(b)])
    return o * r, o


def dot(w, x, y, part, dom, r=R, wide=0.92, tall=0.92, spin=0.0):
    p, o = on(x * PX, y * PX, r)
    up = W.unit(UP - o * (UP @ o))
    s = np.cross(up, o)
    w.part = part
    w.plate(p, o, up * math.cos(spin) + s * math.sin(spin), (r * PX * wide * math.cos(y * PX), 16, r * PX * tall), dom)


def edge(y):
    """How far the stone goes to each side at this height. The top left corner has gone, and so has some of the right."""
    left = -21.5 + max(0.0, y - 11) * 1.15 + 0.7 * math.sin(y * 1.3)
    right = 21.5 - max(0.0, y - 15) * 1.6 - max(0.0, -14 - y) * 1.1 + 0.7 * math.sin(y * 1.9)
    return left, right


def build(w):
    pick = 0
    for line, y0 in enumerate((21.5, 15.0, 8.5)):                            # birds and feet and little baskets
        x = -19.0
        while x < 19:
            left, right = edge(y0 - 2)
            g = LION if line == 2 and -4 < x < 1 else PICTURES[pick % len(PICTURES)]
            pick += 1
            if x - 1 > left and x + 5 < right:
                for m, row in enumerate(g):
                    for n, c in enumerate(row):
                        if c == "#":
                            dot(w, x + n, y0 - m, "bird", BIRDS)
            x += 6.3
    for i in range(46):                                                      # and a line drawn round some of them, so that it is a name
        g = math.tau * i / 46
        x, y = 2.0 + 10.8 * math.copysign(abs(math.cos(g)) ** 0.5, math.cos(g)), 6.5 + 3.6 * math.copysign(abs(math.sin(g)) ** 0.7, math.sin(g))
        dot(w, x, y, "name", GREEK, R + 26, 0.8, 0.8)
    for line in range(4):                                                    # the way that people really wrote
        y0 = 0.4 - 2.6 * line
        left, right = edge(y0)
        n = 40
        for i in range(n):
            x = left + 1.2 + (right - left - 2.4) * (i + 0.5) / n
            if (i * 7 + line * 5) % 11 == 0:
                continue
            y = y0 + 0.75 * math.sin(i * 1.9 + line * 2) + 0.3 * math.sin(i * 0.7)
            dot(w, x, y, "talk", TALK, R, 0.55, 1.35, 0.9 * math.sin(i * 2.3 + line))
    for line in range(3):                                                    # and the way that anybody could read
        y0 = -11.0 - 4.8 * line
        left, right = edge(y0 - 2)
        x, k = left + 1.4, line * 4
        while x + 3 < right:
            for m, row in enumerate(LETTERS[(k * 5 + line) % len(LETTERS)].split("|")):
                for n, c in enumerate(row):
                    if c == "#":
                        dot(w, x + n, y0 - m, "greek", GREEK)
            k += 1
            x += 4.3 if k % 6 else 6.2
    for i in range(100):                                                     # the edge of the stone, where it was broken
        y = -25 + 50 * (i % 50) / 49
        left, right = edge(y)
        x = left if i < 50 else right
        if right - left > 6:
            for r in (R - 12, R + 24):
                dot(w, x, y, "stone", W.BLUE, r, 1.0, 1.02)
    for y in (24.3, -25.3):
        left, right = edge(y)
        for i in range(int(right - left)):
            dot(w, left + 0.5 + i, y, "stone", W.BLUE, R + 6, 0.95, 1.6)
    for k, (g, dom) in enumerate(((2.1, BIRDS), (2.62, TALK), (3.14, GREEK), (3.66, TALK), (4.18, BIRDS))):      # everybody who had a go at it
        c = np.array([820 * math.sin(g), -470.0, -820 * math.cos(g)])
        f = W.unit(c * np.array([1, 0, 1]))
        man(w, c, UP, f, dom, (1.5, 1.3, 1.6, 1.4, 1.5)[k], ((0.75, 0.1), (0.75, 0.1)) if k != 2 else ((0.3, 1.15), (0.3, 1.15)), stride=0.95 if k == 2 else 0.0, hat=GREEK if k in (1, 3) else None, part="man")
        s = np.cross(UP, f)
        if k != 2:
            for e in (-1, 1):
                w.part = "book"
                for m in range(3):
                    w.plate(c + (f * (76 + 6 * m) + UP * (142 + 21 * (m - 1)) + s * 21 * e) * 1.45, f * 0.8 + UP * 0.5 + s * 0.3 * e, UP * 0.8 - f * 0.5, (52, 11, 27), W.BLUE if m != 1 else dom)
    for i in range(14):                                                      # and the wine that they need not pay for
        g = 1.72 + (math.tau - 3.44) * (i + 0.5) / 14
        c = np.array([1000 * math.sin(g), -460.0, -1000 * math.cos(g)])
        for m in range(5):
            r = (17, 34, 41, 30, 16)[m]
            for j in range(7):
                b = math.tau * j / 7
                o = np.array([math.cos(b), 0, math.sin(b)])
                w.part = "wine"
                w.plate(c + o * r + UP * 34 * m, o, UP, (r * 0.86 + 3, 11, 31), W.BLUE if m == 3 else (GREEK, BIRDS, TALK)[i % 3])
    for i in range(300):                                                     # the street that he ran down
        g = 1.62 + (math.tau - 3.24) * ((i * W.GOLDEN / math.tau) % 1)
        r = 600 + 470 * ((i * 0.7549) % 1)
        w.part = "street"
        w.plate(np.array([r * math.sin(g), -488.0, -r * math.cos(g)]), UP, [math.sin(g), 0, -math.cos(g)], (46, 11, 34), W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "name", "bird", "greek", "talk", "stone", "man", "book", "wine", "street")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 0, -1172], [0, 0, 0], 122),
    "name": eye([330, 330, -1060], [20, 120, -600], 88),
    "street": eye([-620, -160, 960], [160, -300, 500], 104),
    "side": eye([-1060, 300, -380], [-200, 0, -400], 104),
}
PARTS = {"nucleus": "Whichofus", "membrane": "Chariots", "cytoplasm": ("Sherd", "even"), "sky": "Trilithons"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
