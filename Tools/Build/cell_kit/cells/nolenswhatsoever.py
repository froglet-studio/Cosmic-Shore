"""It is a hole in a tin, and there is a whole street in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "nolenswhatsoever"
SEED = 3028
NAME = "It Is Only a Hole"
DESCRIPTION = "It is a biscuit tin, and it is black inside, and there is a hole in it made with a pin. And that is all there is. There is no glass, and there is no battery, and there is not even a button. And you put it on a wall, and you take the tape off, and you go and have a sandwich. And there is the whole street in there! It is on the back of the tin, and it is very small, and it is upside down. The church is standing on its head. And I said, how did it know? And she says, light only goes straight. So the light off the top of the church can only go through the hole and down, and the light off the bottom can only go up. They all have to cross over, in the hole, everybody, all at once, and nobody bumps. And if you make the hole bigger then you get more, but it is all mush. And everything is sharp. The wall next to it, and the moon. But there was nobody in the street. And there was! It was market day. There were hundreds. They did not stand still for long enough, that is all, so it did not believe in them. There was only one man. He was having his boots cleaned."
SUBJECT = "a pinhole camera obscura, light rays crossing at a pinhole, inverted image, Daguerre's boulevard with the bootblack"
ORIGIN = {
    "maker": "my auntie, with a biscuit tin and a pin",
    "today": "the whole street is in there, and it is standing on its head",
    "needs": "to leave it alone until after the sandwich",
}
TIN, TOWN, LIGHT = W.TEAMS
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


STREET = [
    "......................a.......................",
    "......................a.......................",
    ".....................aaa......................",
    ".....................aaa......................",
    "....................aaaaa.....................",
    "....................aaaaa.....................",
    "...................aaaaaaa....................",
    "...................aabbbaa....................",
    "..b................aabbbaa....................",
    "..aaa..............aaaaaaa.............b......",
    ".aaaaa......b......aaabaaa....b......aaaaa....",
    "aaaaaaa...aaaaa....aaabaaa..aaaaa...aaaaaaa...",
    "aaaaaaa..aaaaaaa...aaabaaa.aaaaaaa.aaaaaaaaa..",
    "abababa..ababaaa.aaaaabaaaaabaabaa.aababaabaa.",
    "aaaaaaa..aaaaaaaaaaaaaaaaaaaaaaaaa.aaaaaaaaaa.",
    "abababa..ababaaaabaabaaabaaabaabaa.aababaabaa.",
    "aaaaaaa..aaaaaaaaaaaaabaaaaaaaaaaa.aaaaaaaaaa.",
    "aabbaaa..aabbaaaaaaaabbbaaaaaabbaa.aaabbaaaaa.",
    "aabbaaa..aabbaaaaaaaabbbaaaaaabbaa.aaabbaaaaa.",
]

def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    hole = P(0, 0, 0)                                                        # it is only a hole
    cols, rows = 46, 19
    def town(z, size, flip, dom, tag, thick):
        for r in range(rows):
            for c in range(cols):
                ch = STREET[r][c]
                if ch == ".":
                    continue
                x = (c - (cols - 1) / 2) * size * flip
                y = ((rows - 1) / 2 - r) * size * flip
                fill(w, P(x, y, z), Z, UP, (size * 0.92, thick, size * 0.92), W.BLUE if ch == "b" else dom, tag, 424, 1172)
    town(690, 38, 1, TOWN, "the street", 34)                                 # there is the whole street
    town(-560, 26, -1, TOWN, "the street, upside down", 14)                  # and it is standing on its head
    for i in range(-24, 25):                                                 # a road for it to stand on
        for j in range(4):
            fill(w, P(36 * i, -372, 610 + 60 * j), UP, X, (56, 14, 34), W.BLUE if j == 1 and i % 3 == 0 else TIN, "road", 424, 1172)
    man(w, P(-250, -365, 560), UP, X, LIGHT, 1.0, ((0.9, 0.2), (0.9, 0.2)), 0.6, hat=True, part="having his boots cleaned")
    for i in range(3):                                                       # there was only one man
        fill(w, P(-214 + 16 * i, -350, 560), UP, X, (34, 24, 15), W.BLUE, "having his boots cleaned", 424, 1172)
    # they all have to cross over, in the hole, everybody, all at once
    ends = [(22, 0), (4, 9), (41, 10), (0, 18), (45, 18), (22, 18), (12, 11), (31, 11), (19, 7), (25, 7)]
    for (c, r) in ends:
        a = P((c - 22.5) * 38, (9 - r) * 38, 660)
        b = -P((c - 22.5) * 26, (9 - r) * 26, 535)
        for s, e in ((a, hole), (hole, b)):
            L = np.linalg.norm(e - s)
            k = round(L / 27)
            for i in range(k):
                q = s + (e - s) * (i + 0.5) / k
                if np.linalg.norm(q) < 440:
                    continue
                fill(w, q, W.unit(q), e - s, (17, 17, 24), LIGHT, "light", 424, 1172)
    W2, H2 = 720, 470
    for k in range(15):                                                      # a biscuit tin, and it is black inside
        z = -640 + 46 * k
        for i in range(27):
            x = -W2 + 2 * W2 * (i + 0.5) / 27
            for e in (-1, 1):
                if e > 0 and abs(x) < 540 and k > 1:
                    continue                                                 # with a piece out, so that you can look
                fill(w, P(x, H2 * e, z), UP, Z, (2 * W2 / 27 * 0.93, 5.5, 43), W.BLUE if (i + k) % 6 == 0 or k in (0, 14) else TIN, "tin", 424, 1172)
        for j in range(18):
            y = -H2 + 2 * H2 * (j + 0.5) / 18
            for e in (-1, 1):
                fill(w, P(W2 * e, y, z), X, Z, (2 * H2 / 18 * 0.93, 5.5, 43), W.BLUE if (j + k) % 6 == 0 or k in (0, 14) else TIN, "tin", 424, 1172)
    for i in range(29):                                                      # and this is the wall with the hole in
        for j in range(19):
            x, y = (i - 14) * 50, (j - 9) * 50
            r = math.hypot(x, y)
            if r < 452:
                continue
            fill(w, P(x, y, 30), Z, UP, (46, 5.5, 46), W.BLUE if r < 500 else TIN, "front", 424, 1172)
    for m in range(3):
        ring(w, P(0, 0, 10 + 18 * m), Z, 446 + 3 * m, 58, (13, 22), LIGHT if m == 1 else W.BLUE, "the hole")
    for i in range(7):                                                       # the tape, off
        t = i / 6
        fill(w, P(560 + 40 * math.sin(3 * t), 420 + 250 * t, 90 + 170 * t * t), P(0.3 * math.cos(3 * t), -0.6 * t, 1), UP, (120, 12, 44), LIGHT, "tape", 424, 1172)
    c0 = P(-120, 860, 540)                                                   # the light only goes straight
    for q in W.fibonacci(120):
        fill(w, c0 + q * 132, q, W.tangent_pair(q)[0], (39, 15, 39), LIGHT, "sun", 424, 1172)
    for k in range(22):
        g = math.tau * k / 22
        o = P(math.cos(g), math.sin(g), 0)
        for m in range(2 + k % 2):
            fill(w, c0 + o * (182 + 46 * m), Z, o, (18, 14, 38), LIGHT if m else W.BLUE, "sun", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "having his boots cleaned", "light", "the hole", "the street, upside down", "the street", "tape", "sun", "tin", "front", "road")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-260, 380, -1080], [0, 0, 0], 118),
    "film": eye([60, 420, -170], [0, -60, -560], 108),
    "street": eye([260, 330, 200], [-40, 0, 700], 108),
    "side": eye([330, 1080, 60], [0, 0, 0], 112),
}
PARTS = {"nucleus": "Pincushion", "membrane": "CityLights", "cytoplasm": ("Spark", "rays"), "sky": "Callboxes"}
FLORA = [
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Fig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Raccoon", "Space", 3), ("Eunice", "Charge", 4), ("FeatherStar", "Time", 4), ("Osprey", "Charge", 3), ("Squirrel", "Mass", 3))]
HIVES = []
