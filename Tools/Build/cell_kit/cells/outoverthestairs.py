"""None of the top one is over the table at all.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "outoverthestairs"
SEED = 2830
NAME = "How Far Out Can You Get Before It Goes"
DESCRIPTION = "You put a book on the edge of the table and push it out until it is just about to go, and it is half way. Everybody knows that. Now put one under it. Push the two of them out together until they are just about to go. That is another quarter. Put one under that, and it is a sixth, and then it is an eighth. It gets to be a very small push. But they do add up. With four of them the top one is right out past the edge, with nothing under it but the floor. With thirty-one it is out by two whole books. And there is no end to it. You could get right out over the garden and past the gate, if you had the books, and the last one would go so slowly that you would want a ruler. It would take more books than there are. It is all exactly balanced and there is no glue. There is a cat, and it is thinking of jumping up."
SUBJECT = "The book stacking problem, block stacking overhang, leaning tower of Lire, harmonic series diverges, centre of mass, dominoes stacked over a table edge"
ORIGIN = {
    "maker": "somebody with thirty-one books, and nobody to tell them not to",
    "today": "the top one is out past the edge by two whole books and a bit",
    "needs": "no glue, and for the cat not to jump",
}
RED, GREEN, WOOD = W.TEAMS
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


def beast(w, c, u, f, dom, k=1.0, legs=84, neck=(62, 74), ears=34, nose=40, tail=((-20, -10), (-26, -58)), horns=None, trim=None, part="beast", head_turn=0.0):
    """Something on four legs. c is the ground under its middle; neck is how far on and how far up its head is from its shoulders."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    trim = W.BLUE if trim is None else trim
    top = legs + 34
    w.part = part
    T.limb(w, [h(-84, top), h(-30, top - 6), h(26, top - 4), h(72, top + 6)], 36 * k, dom, 23 * k)
    a = (72 + neck[0], top + neck[1])
    T.limb(w, [h(76, top + 14), h((76 + a[0]) / 2 + 4, (top + a[1]) / 2 + 6), h(a[0] - 8, a[1] - 14)], 23 * k, dom, 20 * k)
    g = W.unit(f * math.cos(head_turn) + s * math.sin(head_turn))
    t = np.cross(u, g)
    o = h(*a)
    for q in W.fibonacci(30):
        w.plate(o + (g * (q @ X) * 38 + u * (q @ UP) * 31 + t * (q @ Z) * 28) * k, g * (q @ X) + u * (q @ UP) + t * (q @ Z), W.tangent_pair(g * (q @ X) + u * (q @ UP) + t * (q @ Z))[0], (18 * k, 10 * k, 18 * k), dom)
    T.limb(w, [o + (g * 30 - u * 7) * k, o + (g * (30 + nose * 0.6) - u * 15) * k, o + (g * (30 + nose) - u * 20) * k], 17 * k, trim, 17 * k)
    for e in (-1, 1):
        w.plate(o + (g * 26 + t * 25 * e + u * 10) * k, g * 0.5 + t * e, u, (11 * k, 11 * k, 11 * k), trim)
        m = max(1, round(ears / 22))
        for i in range(m):
            w.plate(o + (-g * 10 + t * (17 + 5 * i) * e + u * (34 + 22 * i)) * k, g, u + 0.25 * t * e, ((19 - 6 * i / m) * k, 10 * k, 21 * k), dom if i < m - 1 or m == 1 else trim)
        if horns is not None:
            for i in range(5):
                b = 0.45 * i
                w.plate(o + (-g * (6 + 44 * math.sin(b)) + t * 12 * e + u * (34 + 40 * (1 - math.cos(b)) + 22 * math.sin(b))) * k, t, u * math.cos(b) - g * math.sin(b), ((14 - 2 * i) * k, 12 * k, 19 * k), horns)
        for x, bend in ((-74, -13), (62, 5)):
            T.limb(w, [h(x, legs + 14, 21 * e), h(x + bend, legs * 0.5, 23 * e), h(x, 5, 23 * e)], 11 * k, dom, 18 * k)
            w.plate(h(x + 4, 1, 23 * e), u, f, (17 * k, 10 * k, 24 * k), trim)
    b = (-96, top + 6)
    p = [h(*b)] + [h(b[0] + x, b[1] + y) for x, y in tail]
    T.limb(w, p, 9 * k, dom, 17 * k)


LONG = 372.0                                    # a book, along
THICK = 40.0
COUNT = 31
EDGE = np.array([-560.0, -610.0, -150.0])       # the edge of the table, under the bottom one


def book(w, c, a, b, n, long, wide, thick, dom, page=7):
    """A book lying down: two boards, a back, and the pages in between."""
    m, j = max(2, round(long / 62)), max(2, round(wide / 62))
    for e in (-1, 1):
        for x in range(m):
            for y in range(j):
                if 0 < x < m - 1 and 0 < y < j - 1:
                    continue
                p = c + a * long * ((x + 0.5) / m - 0.5) + b * wide * ((y + 0.5) / j - 0.5) + n * (thick / 2 - 5) * e
                if fits(p, 455, 1165):
                    w.part = "board"
                    w.plate(p, n, a, (wide / j * 0.95, page, long / m * 0.95), dom)
    for e in (-1, 1):
        for x in range(m):
            p = c + a * long * ((x + 0.5) / m - 0.5) + b * (wide / 2 - 13) * e
            if fits(p, 455, 1165):
                w.part = "pages"
                w.plate(p, b, a, (thick - 19, 8, long / m * 0.93), W.BLUE if e < 0 else dom)
    for e in (-1, 1):
        for y in range(j):
            p = c + b * wide * ((y + 0.5) / j - 0.5) + a * (long / 2 - 13) * e
            if fits(p, 455, 1165):
                w.part = "pages"
                w.plate(p, a, b, (thick - 19, 8, wide / j * 0.86), W.BLUE)


def build(w):
    push = [LONG / (2 * n) for n in range(1, COUNT + 1)]                     # the top one is half way out, and the next is a quarter
    assert sum(push) > 2 * LONG                                              # two whole books, and it does not fall down
    at = [sum(push[i:]) for i in range(COUNT)]
    for i in range(COUNT):                                                   # the weight of all of those above is never past the edge of this
        above = at[:i + 1]
        edge = at[i + 1] if i + 1 < COUNT else 0.0
        assert sum(above) / len(above) - LONG / 2 <= edge - LONG / 2 + LONG / 2 + 1e-6
    for i in range(COUNT):
        y = EDGE[1] + THICK * (COUNT - 1 - i + 0.5) + 2.0 * (COUNT - 1 - i)
        book(w, EDGE + X * (at[i] - LONG / 2) + UP * (y - EDGE[1]), X, Z, UP, LONG, 236, THICK, (RED, GREEN, RED, GREEN, WOOD)[i % 5])
    for x in range(9):                                                       # the table
        for z in range(-4, 5):
            p = EDGE + X * (-48 * x - 24) + Z * 48 * z - UP * 14
            if fits(p, 455, 1168):
                w.part = "table"
                w.plate(p, UP, X, (45, 14, 45), WOOD if x else W.BLUE)
    for z in (-1, 1):
        for m in range(6):
            p = EDGE + X * -60 + Z * 170 * z - UP * (44 + 46 * m)
            if fits(p, 455, 1168):
                w.part = "table"
                w.plate(p, X, UP, (32, 32, 43), WOOD)
    t = EDGE + X * at[0] + UP * THICK * COUNT                                # how far out it has got: a plumb line, right down to the floor
    for m in range(40):
        p = t + UP * (34 - 40 * m)
        if m % 2 == 0 and fits(p, 455, 1160):
            w.part = "line"
            w.plate(p, Z, UP, (12, 12, 30), WOOD)
    c = np.array([300.0, -905.0, -420.0])                                    # the one who is doing it, with the next one ready
    f = W.unit(np.array([-0.85, 0, -0.5]))
    man(w, c, UP, f, GREEN, 1.6, ((1.0, 0.25), (1.0, 0.25)), part="man")
    book(w, c + (f * 92 + UP * 146) * 1.6, np.cross(UP, f), f, UP, 200, 140, 40, WOOD, 8)
    s = np.array([720.0, -640.0, -240.0])                                    # the cat, on a pile of its own
    for i in range(5):
        g = 0.4 * math.sin(i * 2.1) + 0.3
        book(w, s + UP * (42 * i - 90), np.array([math.cos(g), 0, math.sin(g)]), np.array([-math.sin(g), 0, math.cos(g)]), UP, 290, 210, 40, (GREEN, RED, WOOD)[i % 3])
    beast(w, s + UP * 104, UP, np.array([-1.0, 0, -0.35]), RED, 1.25, legs=42, neck=(24, 40), ears=22, nose=10, tail=((-26, 26), (-24, 76), (-4, 112)), part="cat")
    for i, q in enumerate(((560, 640, 300), (-300, 930, 200), (840, 330, 420), (-880, 300, 480), (200, 560, 850), (-240, -260, 940), (620, -300, 760))):   # and the ones that did not stay up
        c = np.array(q, dtype=float)
        a = W.unit(np.array([math.cos(i * 2.4), 0.5 * math.sin(i), math.sin(i * 2.4)]))
        n = W.unit(np.cross(a, [0.2, 1, 0.3]))
        for e in (-1, 1):                                                    # open, and flapping
            v = W.unit(np.cross(n, a) * e + n * 0.55)
            for x in range(4):
                for y in range(3):
                    p = c + a * 52 * (x - 1.5) + v * (30 + 52 * y)
                    if fits(p, 455, 1165):
                        w.part = "loose"
                        w.plate(p, np.cross(a, v), a, (48, 11, 48), W.BLUE if y < 2 and 0 < x < 3 else (RED, GREEN, WOOD)[i % 3])
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "man", "cat", "board", "pages", "table", "loose", "line")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 40, -1172], [0, 0, 0], 118),
    "stack": eye([-120, -260, -1130], [-420, 140, -150], 100),
    "cat": eye([420, -240, -1050], [640, -430, -240], 88),
    "above": eye([260, 1040, -480], [-140, 300, -100], 104),
}
PARTS = {"nucleus": "Roundtable", "membrane": "Chaseindoors", "cytoplasm": ("Shaving", "even"), "sky": "Hush"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
