"""He has got his hand on the tap, and he is looking at you.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "handonthetap"
SEED = 2915
NAME = "He Has Not Made Up His Mind"
DESCRIPTION = "It is a glass bowl, and there is a white bird in it, and there is a pump underneath with two handles, and the pump takes all the air out. A man used to come round to people's houses and do it after supper. There is only one candle, and it is behind something, so that everybody has got half a face. One man has got his watch out. There are two who are not looking at the bird at all, because they are in love. The little girl is looking, and the big girl can not look, and her father has got his arm round her and he is telling her something. And the bird is at the bottom of the bowl, with one wing out. And it is the man who does the pump that I do not like. He is not looking at the bird. He has got his hand up on top, on the tap, and if he turns it then the air goes back in and the bird gets up. And if he does not, it does not. And he is looking straight out of the picture. He is looking at you. I think that he is asking. There is a boy by the window with the cage on a string, and nobody can tell if he is putting it away, or if he is getting it down again. I have looked and looked. I say that he is getting it down."
SUBJECT = "An Experiment on a Bird in the Air Pump 1768, Joseph Wright of Derby, vacuum, Robert Boyle, white cockatoo, candlelight painting"
ORIGIN = {
    "maker": "a man who goes round to people's houses after supper",
    "today": "one candle, one bird, and nobody has said anything",
    "needs": "him to turn the tap back",
}
COAT, CLOTH, CANDLE = W.TEAMS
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


def hoop(w, c, ax, r, n, size, part, dom, every=0):
    a, b = W.tangent_pair(ax)
    for i in range(n):
        g = math.tau * i / n
        o = a * math.cos(g) + b * math.sin(g)
        p = c + o * r
        if fits(p, 440, 1168):
            w.part = part
            w.plate(p, o, np.cross(ax, o), (size[0], size[1], math.tau * r / n * 0.9), dom if not every or i % every == 0 else W.BLUE)


def build(w):
    R = 560.0
    for k in range(9):                                                       # it is a glass bowl. You can only see it where it shines
        a = 0.36 + 0.262 * k
        r, y = R * math.sin(a), R * math.cos(a)
        n = round(math.tau * r / 46)
        for i in range(n):
            g = math.tau * i / n
            o = np.array([math.sin(g) * math.sin(a), math.cos(a), -math.cos(g) * math.sin(a)])
            if k in (0, 8) or (g > 3.7 and g < 4.9 and k in (2, 3, 4)) or k == 5:
                w.part = "glass"
                w.plate(o * R, o, np.cross(UP, o), (17 if k in (0, 8, 5) else 40, 9, math.tau * r / n * 0.88), W.BLUE)
    for i in range(12):
        g = math.tau * i / 12 + 0.2
        for m in range(17):
            a = 0.42 + 0.115 * m
            o = np.array([math.sin(g) * math.sin(a), math.cos(a), -math.cos(g) * math.sin(a)])
            w.part = "glass"
            w.plate(o * R, o, np.array([math.sin(g) * math.cos(a), -math.sin(a), -math.cos(g) * math.cos(a)]), (10, 8, 56), W.BLUE)
    for r, y, n in ((205, 560, 20), (118, 610, 14), (62, 648, 9), (62, 690, 9)):      # the lid
        hoop(w, UP * y, UP, r, n, (44, 26), "lid", COAT if y != 610 else W.BLUE)
    for m in range(5):                                                       # and this is the tap
        w.part = "tap"
        w.plate(X * (-62 + 31 * m) + UP * 742, UP, X, (31, 31, 28), CANDLE)
    hand = np.array([26.0, 776.0, 0.0])                                      # and he has got his hand on it
    for q in W.fibonacci(46):
        w.part = "hand"
        p = hand + np.array([72.0, 34, 24]) + q * np.array([74, 36, 62])
        if q[1] > -0.75:
            w.plate(p, q / np.array([74, 36, 62]), W.tangent_pair(q)[0], (28, 13, 28), W.BLUE)
    for f in range(4):
        z = -48 + 32.0 * f
        T.limb(w, [hand + np.array([20.0, 40, z]), hand + np.array([-46.0, 38 - 5 * abs(f - 1), z]), hand + np.array([-88.0, -4, z]), hand + np.array([-84.0, -44, z])], 14, W.BLUE, 19)
    T.limb(w, [hand + np.array([70.0, 20, -66]), hand + np.array([10.0, 0, -88]), hand + np.array([-34.0, -26, -74])], 15, W.BLUE, 19)
    for k in range(4):
        hoop(w, hand + np.array([150 + 13.0 * k, 38, 4]), W.unit(X + UP * 0.1 - Z * 0), 58 + 9 * (k % 2), 12, (16, 13), "cuff", CANDLE)
    T.limb(w, [hand + np.array([205.0, 36, 6]), hand + np.array([330.0, 0, 60]), hand + np.array([470.0, -120, 160]), hand + np.array([560.0, -330, 260])], 76, COAT, 38)
    c = np.array([-30.0, -520.0, -300.0])                                    # and the bird is at the bottom, with one wing out
    c = np.array([-20.0, -455.0, -170.0])
    for q in W.fibonacci(60):
        p = c + q * np.array([104.0, 40, 54])
        w.part = "bird"
        w.plate(p, q / np.array([104.0, 40, 54]), W.tangent_pair(q)[0], (28, 11, 28), CLOTH if q[1] > 0.55 else W.BLUE)
    for q in W.fibonacci(26):
        w.part = "bird"
        w.plate(c + np.array([-124.0, 6, -14]) + q * 31, q, W.tangent_pair(q)[0], (21, 10, 21), W.BLUE)
    w.plate(c + np.array([-166.0, 0, -18]), UP, X, (15, 13, 26), CANDLE)
    for m in range(9):
        t = m / 8
        w.part = "wing"
        a = c + np.array([-50 + 130 * t, 8, -46.0])
        d = W.unit(np.array([-0.55 + 1.4 * t, 0.10, -1.0]))
        long = 150 - 40 * abs(t - 0.35)
        for e in (0.27, 0.75):
            p = a + d * long * e
            if fits(p, 440, 1168):
                w.plate(p, UP, d, (19, 8, long * 0.44), W.BLUE if m % 3 else CLOTH)
    for m in range(8):                                                       # it stands on a pump, with two handles
        hoop(w, UP * (-600 - 34 * m), UP, (150, 92, 66, 66, 66, 92, 150, 190)[m], (22, 15, 11, 11, 11, 15, 22, 26)[m], (30, 24), "pump", CANDLE if m in (0, 7) else W.BLUE)
    for e in (-1, 1):
        for m in range(7):
            p = np.array([e * (128.0), -640 - 24.0 * m, 0])
            w.part = "pump"
            w.plate(p, X, UP, (26, 26, 21), COAT if m % 2 else W.BLUE)
        w.plate(np.array([e * 128.0, -622.0, 0]), UP, Z, (22, 22, 110), CANDLE)
    for i in range(330):                                                     # a table
        g = i * W.GOLDEN
        r = 640 * math.sqrt((i + 0.5) / 330)
        p = np.array([r * math.sin(g), -868.0, -r * math.cos(g)])
        if fits(p, 480, 1160):
            w.part = "table"
            w.plate(p, UP, np.array([math.cos(g), 0, math.sin(g)]), (56, 16, 56), W.BLUE)
    hoop(w, UP * -868, UP, 668, 78, (28, 30), "table", COAT)
    flame = np.array([250.0, -770.0, -380.0])                                # there is only one candle
    for m in range(3):
        w.part = "candle"
        w.plate(flame + UP * (-66 + 26 * m), X, UP, (28, 28, 24), W.BLUE)
    for m in range(5):
        w.part = "candle"
        w.plate(flame + UP * (22 + 15 * m) + X * 3 * math.sin(2.0 * m), Z, UP, (26 - 5 * m, 26 - 5 * m, 14), CANDLE)
    for q in W.fibonacci(60):
        p = flame + UP * 40 + q * 122
        if fits(p, 440, 1165):
            w.part = "light"
            w.plate(p, W.tangent_pair(q)[0], q, (6, 6, 40), CANDLE)
    people = ((-2.45, 0.92, COAT, (0.2, 0.3)), (-1.95, 1.25, CLOTH, (0.7, 0.3)), (-1.45, 1.2, COAT, (0.4, 0.8)), (-0.98, 0.9, CLOTH, (0.9, 0.2)),
              (1.02, 1.2, COAT, (0.3, 0.2)), (1.42, 0.8, CLOTH, (0.2, 0.9)), (1.66, 1.02, CLOTH, (0.2, 1.1)), (2.05, 1.28, COAT, (0.8, 0.1)), (2.6, 1.1, CLOTH, (0.2, 0.2)))
    for g, k, dom, arm in people:                                            # and everybody has come in to look
        o = np.array([math.sin(g), 0, -math.cos(g)])
        base = o * 800 + UP * -770
        man(w, base, UP, -o if (g, k) != (1.66, 1.02) else np.cross(UP, o), dom, 1.42 * k, (arm, (0.3, 0.1)), part="somebody")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "hand", "tap", "bird", "candle", "somebody", "lid", "cuff", "pump", "wing", "glass", "table", "light")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1175], [0, -60, 0], 122),
    "bird": eye([-180, -330, -900], [0, -480, -150], 88),
    "tap": eye([300, 960, -640], [80, 720, 0], 88),
    "faces": eye([1010, -420, -420], [-260, -620, 0], 100),
}
PARTS = {"nucleus": "Thereisonepieceover", "membrane": "Hands", "cytoplasm": ("Feather", "even"), "sky": "Attheplugend"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
