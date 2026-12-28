"""It is a spoon with a net on the end and it is made of a whole tree.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwenttheotherway"
SEED = 3031
NAME = "They Did Not Have a Ball So They Used the Whole Village"
DESCRIPTION = "It is a stick with a bag on the end and you are not allowed to touch the ball, not ever. You have to rock it. You rock it like a baby while you run, and that is so that it stays in there, it is stuck to the back of the bag by going round a bit. It does not know that it is not down. And you throw it, and it is as if your arm has got twice as long. And the posts were a mile apart. And there were a thousand people on each side! There was not a line, there was only the river, and the woods, and it went on for three days. And if you had an argument with the next town then you did it like this. And some of the old ones do not call it a game at all. They say that it was somebody else's first. They say that the animals played it against the birds. And the bat came, and he was very little, and the animals would not have him. So he went and asked the birds. And they stitched him some wings. And he won it! He won it for them. He dodged. And so he is not one or the other, and nobody minds, and you make the stick out of a tree that is alive, and you ask it first."
SUBJECT = "lacrosse, a hickory stick with a netted pocket, cradling, Haudenosaunee creator's game, animals versus birds with the bat"
ORIGIN = {
    "maker": "a tree, and they asked it first",
    "today": "the bat has got wings on, and he is dodging",
    "needs": "to not touch it, not ever",
}
STICK, ANIMALS, BIRDS = W.TEAMS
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


def pic(w, rows, c, ax, ay, size, key, part, thick=22):
    """A flat cut-out, from a picture made of letters. key says what colour each letter is."""
    n = np.cross(ax, ay)
    for r, row in enumerate(rows):
        for k, ch in enumerate(row):
            if ch in key:
                q = c + ax * (k - (len(row) - 1) / 2) * size + ay * ((len(rows) - 1) / 2 - r) * size
                fill(w, q, n, ay, (size * 0.92, thick, size * 0.92), key[ch], part, 424, 1172)


BAT = ["b.....................b", "bb.......b...b.......bb", "bbbb.....bbbbb.....bbbb", "bbbbbb..bbeb" + "ebb..bbbbbb"[0:11], "bbbbbbbbbbbbbbbbbbbbbbb", ".bbbbbbbbbbbbbbbbbbbbb.", "..bb.bbb.bbbbb.bbb.bb..", "...b..bb..bbb..bb..b...", ".......b...b...b......."]
EAGLE = ["bbbb.............", "bbbbbb......www..", ".bbbbbbb...wwwyy.", "..bbbbbbbbbbww.y.", "w..bbbbbbbbbb....", "wwbbbbbbbbbb.....", "wwwbbbbbbb.......", "w...bbbbb........", "....bbb..........", "....bb..........."]
DEER = [".w.w...w.w.....", "..ww...ww......", "...w...w.......", "...aaaa........", ".aaaaaa........", "...aaaaa.......", "....aaaaaaaaa..", ".....aaaaaaaaa.", ".....aaaaaaaaaw", ".....aaaaaaaa..", ".....aa....aa..", ".....a......a..", "....aa.....aa..", "....a......a...", "....w......w..."]
BEAR = ["...a..a............", "..aaaaaa...........", ".aawaaaaaaaaaaaa...", "waaaaaaaaaaaaaaaa..", ".aaaaaaaaaaaaaaaaa.", "....aaaaaaaaaaaaaa.", "....aaaaaaaaaaaaaa.", "....aaaaaaaaaaaaaa.", "....aaa.aa..aa.aaa.", "....aaa.aa..aa.aa..", "...aaaa.aa..aa.aaa.", "...www..ww..ww.www."]
TURTLE = [".....aawaa......", "...aawaawaawa...", ".aaawaawaawaaaa.", "aaaaaaaaaaaaaawa", "aa.aaaaaaaaaaaaa", "...aa......aa...", "...ww......ww..."]

def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    d = W.unit(P(-0.62, 0.78, -0.02))                                        # a stick with a bag on the end
    s = W.unit(np.cross(d, Z))
    hoop = []
    for i in range(61):                                                      # they bent it round while it was still wet
        g = -2.35 + 4.55 * i / 60
        r = 505 + (46 if abs(g) < 1 else 0)
        hoop.append(d * math.cos(g) * r * 1.16 + s * math.sin(g) * r * 0.98)
    for a, b in zip(hoop, hoop[1:]):
        m, t = (a + b) / 2, b - a
        o = W.unit(np.cross(t, Z))
        for e in (-1, 1):
            fill(w, m + o * 23 * e + P(0, 0, -20), Z, t, (42, 62, np.linalg.norm(t) * 0.93), STICK if e > 0 or np.linalg.norm(m) % 90 > 20 else W.BLUE, "stick", 424, 1172)
    a0 = hoop[0]
    for i in range(24):
        q = a0 - d * (18 + 34 * i) + s * (-min(i, 5) * 9)
        for e in (-1, 1):
            for f in (-1, 1):
                fill(w, q + s * 22 * e + Z * 20 * f, Z * f, d, (40, 36, 32), W.BLUE if i in (9, 10, 15, 16) else STICK, "stick", 424, 1172)
    net = lambda u, v: d * u * 560 + s * v * 470 + Z * (40 + 440 * math.sqrt(max(0.0, 1 - 0.82 * (u * u + v * v))))
    for fam in range(2):                                                     # and a net on it, and it stays in there
        for k in range(-6, 7):
            c0 = k / 6.6
            for i in range(44):
                p0, p1 = -1 + 2 * i / 44, -1 + 2 * (i + 1) / 44
                f = lambda p: ((c0 + 0.0 + p) * 0.7071, (p - c0) * 0.7071) if fam == 0 else ((c0 - p) * 0.7071, (c0 + p) * 0.7071)
                (u0, v0), (u1, v1) = f(p0), f(p1)
                if (u0 * u0 + v0 * v0) > 1.0 or (u1 * u1 + v1 * v1) > 1.0:
                    continue
                a, b = net(u0, v0), net(u1, v1)
                m = (a + b) / 2
                fill(w, m, W.unit(m), b - a, (22, 20, np.linalg.norm(b - a) * 0.9), BIRDS if fam == 0 and k % 3 == 0 else W.BLUE, "net", 424, 1172)
    key = {"b": BIRDS, "w": W.BLUE, "y": W.BLUE, "a": ANIMALS, "e": W.BLUE}
    pic(w, BAT, P(300, 790, -470), W.unit(P(1, 0.18, 0.15)), W.unit(P(-0.18, 1, 0)), 33, key, "the bat", 26)          # and they stitched him some wings
    pic(w, EAGLE, P(690, 380, 480), W.unit(P(-0.8, 0.15, 0.5)), UP, 34, key, "birds", 26)
    pic(w, EAGLE, P(-760, 560, 330), W.unit(P(0.9, 0.12, 0.35)), UP, 32, key, "birds", 26)
    pic(w, EAGLE, P(120, 860, 520), W.unit(P(0.9, -0.1, 0.0)), UP, 30, key, "birds", 26)
    G = -790.0
    pic(w, BEAR, P(-560, G + 262, -500), W.unit(P(-0.92, 0, 0.38)), UP, 42, key, "the bear", 40)
    pic(w, DEER, P(690, G + 330, -330), W.unit(P(0.86, 0, 0.5)), UP, 42, key, "the deer", 40)
    pic(w, TURTLE, P(120, G + 160, -760), W.unit(P(-1, 0, 0.1)), UP, 36, key, "the turtle", 40)
    pic(w, DEER, P(-560, G + 300, 520), W.unit(P(-0.8, 0, -0.6)), UP, 38, key, "the deer", 40)
    pic(w, BEAR, P(400, G + 240, 660), W.unit(P(0.94, 0, 0.3)), UP, 38, key, "the bear", 40)
    for i in range(-14, 15):                                                 # there was not a line, there was only the river, and the woods
        for j in range(-14, 15):
            x, z = 60 * i, 60 * j
            if math.hypot(x, z) > 850:
                continue
            river = abs(z - 170 * math.sin(x / 230)) < 74
            fill(w, P(x, G - (34 if river else 0) + 12 * math.sin(i * 1.9 + j), z), UP, X, (56, 12, 56), W.BLUE if river else STICK, "the whole village", 424, 1172)
    for k in range(30):
        g = math.tau * k / 30 + 0.1
        r = 800 + 40 * (k % 2)
        x, z = r * math.cos(g), r * math.sin(g)
        if z < -480:
            continue
        for m in range(5):
            y = G + 30 + 46 * m
            for h in range(4):
                a = math.tau * h / 4 + m
                fill(w, P(x, y, z) + P(math.cos(a), 0, math.sin(a)) * (52 - 10 * m), P(math.cos(a), 0.8, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (40, 12, 70 - 13 * m), STICK if k % 3 else W.BLUE, "woods", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "stick", "the bat", "the turtle", "the bear", "the deer", "birds", "net", "woods", "the whole village")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 90, -1165], [0, 0, 0], 118),
    "bat": eye([120, 640, -1000], [220, 640, -300], 92),
    "behind": eye([-300, 260, 1080], [0, 0, 0], 108),
    "low": eye([900, -330, -720], [0, 60, 0], 108),
}
PARTS = {"nucleus": "Hecandoverbs", "membrane": "Pines", "cytoplasm": ("Secondserve", "streams"), "sky": "Woodland"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 5), ("Hare", "Time", 4), ("Ladybird", "Mass", 3))]
HIVES = []
