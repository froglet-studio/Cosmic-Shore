"""He is painting it backwards, on the inside.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "backwardsontheinside"
SEED = 3009
NAME = "He Starts With the Last One"
DESCRIPTION = "He is doing the name on the shop. And he is inside, so that the rain does not get it, and so he has to do it backwards. He does it out of his head! He has got a stick with a ball on the end, and he leans his hand on that so that it does not wobble, and a brush with only about ten hairs and they are as long as my finger. And he does the thin bits first, and they are gold. It is real gold. It comes in a little book, and it is so thin that you are not allowed to breathe. He rubs the brush on his face and then the gold jumps on to it. And if you are out here then it is the right way round. He can see me and I can see him, and he put his tongue out. He told my dad that every S in the world is falling over backwards, a tiny bit, or else it looks as if it is falling on its nose. He did it wrong, once. It said FISH AND CHPIS for a year, and everybody went there to look at it."
SUBJECT = "a sign writer painting gold leaf lettering in reverse on the inside of a shop window, mahlstick, long brush"
ORIGIN = {
    "maker": "a man with a brush with ten hairs",
    "today": "he is doing the last S, and that is his first one",
    "needs": "you to not tell him until it is dry",
}
SHOP, HIM, GOLD_ = W.TEAMS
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


def fill(w, p, n, al, size, dom, part, near=455.0, far=1155.0):
    if fits(p, near, far):
        w.part = part
        w.plate(p, n, al, size, dom)


def ring(w, c, ax, r, n, size, dom, part, tilt=0.0, skip=None):
    """A ring of plates that look outwards. size is (how thick, how tall)."""
    x, y = W.tangent_pair(ax)
    for i in range(n):
        g = math.tau * (i + 0.5) / n
        if skip is not None and skip(g):
            continue
        o = x * math.cos(g) + y * math.sin(g)
        fill(w, c + o * r, o + ax * tilt, ax - o * tilt, (math.tau * r / n * 0.88, size[0], size[1]), dom[i % len(dom)] if isinstance(dom, tuple) else dom, part)


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None):
    """A thick thing with a bend in it. bands says what colour it is, by how far along."""
    P = [np.array(p, float) for p in pts]
    q = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for t in np.linspace(0, 1, 12, endpoint=False):
            q.append((0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3), i + t))
    q.append((P[-1], len(P) - 1.0))
    L = [0.0]
    for (a, _), (b, _) in zip(q, q[1:]):
        L.append(L[-1] + np.linalg.norm(b - a))
    m = max(1, round(L[-1] / step))
    for k in range(m):
        s = L[-1] * (k + 0.5) / m
        i = min(len(q) - 2, int(np.searchsorted(L, s)) - 1)
        i = max(0, i)
        f = (s - L[i]) / max(1e-6, L[i + 1] - L[i])
        p = q[i][0] * (1 - f) + q[i + 1][0] * f
        u = q[i][1] * (1 - f) + q[i + 1][1] * f
        ax = W.unit(q[i + 1][0] - q[i][0])
        r = float(np.interp(u, range(len(radii)), radii))
        x = W.unit(np.cross(ax, np.array([0.35, 0.1, -0.93])))
        y = np.cross(ax, x)
        for e in range(n):
            g = math.tau * (e + 0.5 * (k % 2)) / n
            o = x * math.cos(g) + y * math.sin(g)
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, g), part, 448.0, 1150.0)

FONT = {"F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."), "I": ("###", ".#.", ".#.", ".#.", ".#.", ".#.", "###"), "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
        "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"), "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"), "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
        "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"), "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"), "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####.")}

def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    ZW = -500.0
    def say(word, x0, y0, d, z):
        x = x0
        for n, ch in enumerate(word):
            for r, row in enumerate(FONT[ch]):
                for q, dot in enumerate(row):
                    if dot != "#":
                        continue
                    wet = word == "CHPIS" and n == 0 and r > 3               # he has not done that bit yet
                    c = P(x + d * q, y0 - d * r, z)
                    if not wet:
                        fill(w, c, Z, UP, (d * 0.95, 26, d * 0.95), GOLD_, "gold", 424, 1172)
                    fill(w, c + P(d * 0.16, -d * 0.16, 30), Z, UP, (d * 0.95, 11, d * 0.95), W.BLUE, "thin bits", 424, 1172)
            x += d * (len(FONT[ch][0]) + 1)
        return x
    say("FISH", -520, 770, 50, ZW)
    say("AND", 470, 120, 22, ZW)
    say("CHPIS", -640, -440, 48, ZW)
    for e in (-1, 1):                                                        # that is the window, and he is on the other side of it
        for m in range(33):
            y = -800 + 50 * m
            for j in range(3):
                q = P(e * (800 + 0 * j), y, ZW + 6 + 50 * j)
                fill(w, q, X * e, UP, (47, 26, 47), W.BLUE if m % 8 == 0 else SHOP, "window", 424, 1172)
    for i in range(-15, 16):
        for j in range(3):
            fill(w, P(51 * i, -840, ZW + 6 + 50 * j), UP, X, (47, 26, 48), SHOP, "window", 424, 1172)
            fill(w, P(51 * i, 836, ZW + 6 + 50 * j), UP, X, (47, 26, 48), SHOP, "window", 424, 1172)
    for i in range(-14, 15):                                                 # it is stripy, for the rain
        for j in range(5):
            fill(w, P(51 * i, 872 - 28 * j, ZW - 40 - 44 * j), P(0, 0.84, -0.54), X, (47, 13, 48), SHOP if (i // 2) % 2 else W.BLUE, "awning", 424, 1172)
    # he leans his hand on a stick with a ball on
    f = P(-560, -640, 40)
    hip, sh = P(-640, -240, -60), P(-620, 130, -110)
    tube(w, [hip, P(-650, -40, -60), sh], [104, 118, 92], HIM, "him", 13, 42, lambda u, g: W.BLUE if 0.9 < u < 1.1 else HIM)
    hd = P(-585, 292, -190)
    for q in W.fibonacci(84):
        fill(w, hd + q * 96, q, W.tangent_pair(q)[0], (32, 16, 32), W.BLUE if q @ W.unit(P(0.3, -0.05, -1)) > 0.12 else HIM, "head", 424, 1172)
    for e in (-1, 1):
        for q in W.fibonacci(10):
            fill(w, hd + P(26 + 36 * e, 20, -90) + q * 16, q, W.tangent_pair(q)[0], (12, 9, 12), SHOP, "eyes", 424, 1172)
    for i in range(3):                                                       # and he put his tongue out
        fill(w, hd + P(30, -46 - 15 * i, -92 - 9 * i), P(0, 0.5, -0.8), UP, (30, 11, 20), GOLD_, "tongue", 424, 1172)
    for e in (-1, 1):
        tube(w, [hip + P(52 * e, -40, 0), hip + P(70 * e, -260, -20), hip + P(80 * e, -500, 40)], [62, 50, 38], W.BLUE, "legs", 9, 42, lambda u, g: HIM if u < 1.6 else SHOP)
    hand = P(-470, -330, -424)
    tube(w, [sh + P(-80, -20, -10), P(-760, -120, -220), hand + P(-50, -20, 24)], [50, 42, 28], HIM, "arms", 9, 36)
    tube(w, [sh + P(90, -20, -20), P(-460, -60, -330), P(-420, -230, -420)], [50, 40, 28], HIM, "arms", 9, 36)
    for i in range(12):
        fill(w, P(-420, -230, -432) + P(0.55, -0.84, 0) * (34 * i - 60) * 1.0 + Z * 0, Z, P(0.55, -0.84, 0), (12, 12, 31), W.BLUE, "stick", 424, 1172)
    for q in W.fibonacci(14):
        fill(w, P(-210, -550, -432) + q * 27, q, W.tangent_pair(q)[0], (22, 11, 22), W.BLUE, "stick", 424, 1172)
    for i in range(9):                                                       # a brush with only about ten hairs
        d = P(-0.5, -0.86, -0.1)
        fill(w, hand + d * (30 * i - 40), Z, d, ((17, 26)[i == 6] if i < 7 else 9, 14, 27), SHOP if i < 6 else GOLD_, "brush", 424, 1172)
    for k in range(5):                                                       # it comes in a little book
        q = P(180 + 34 * k, -470 - 18 * k, 330 - 20 * k)
        fill(w, P(560, -560 + 16 * k, -160 + 8 * k), P(0.12 * k, 1, 0), X, (120, 9, 150), GOLD_ if k % 2 else W.BLUE, "the little book", 424, 1172)
    for i in range(-14, 15):                                                 # the shop, with a frier in
        for j in range(17):
            z = ZW + 180 + 56 * j
            fill(w, P(53 * i, -806, z), UP, X, (49, 12, 50), SHOP if (i + j) % 2 else W.BLUE, "floor", 424, 1172)
    for i in range(-10, 11):
        for j in range(6):
            fill(w, P(56 * i, -770 + 52 * j, 520), Z, UP, (51, 16, 48), W.BLUE if j == 5 else SHOP, "counter", 424, 1172)
    for k in range(3):
        c = P(-380 + 380 * k, -440, 600)
        for m in range(3):
            ring(w, c + UP * 34 * m, UP, 130 + 8 * m, 18, (14, 31), HIM, "frier")
        for i in range(24):
            fill(w, c + P(100 * math.cos(2.4 * i) * ((i * 0.618) % 1), 100 + 30 * ((i * 0.7549) % 1), 100 * math.sin(2.4 * i) * ((i * 0.618) % 1)), P(math.cos(i), 0.5, math.sin(i)), P(-math.sin(i), 0.4, math.cos(i)), (16, 16, 74), GOLD_, "chips", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "tongue", "eyes", "gold", "brush", "stick", "thin bits", "head", "him", "arms", "legs", "awning", "window", "the little book", "chips", "frier", "counter", "floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, -20, -1165], [0, 0, 0], 114),
    "him": eye([-120, 60, -1010], [-520, 60, -200], 92),
    "inside": eye([420, 260, 1000], [-60, -60, -200], 108),
    "low": eye([420, -560, -960], [-60, 40, -200], 108),
}
PARTS = {"nucleus": "Halfway", "membrane": "Musicfestival", "cytoplasm": ("Fishbone", "even"), "sky": "Harbour"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "WaterHyacinth", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 4), ("Kitten", "Mass", 2), ("Beetle", "Time", 3))]
HIVES = []
