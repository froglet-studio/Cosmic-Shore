"""Purkinje cells in the little brain at the back of the head: three flat fan-shaped trees standing one behind another like pages, the core for the root of the middle one, with hundreds of straight wires threaded through all three.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "standononeleg"
SEED = 2393
NAME = "Now Shut Your Eyes"
DESCRIPTION = "Stand on one leg. Go on, nobody is looking. Something at the back of your head has just gone to a great deal of trouble. The core is at the bottom of a tree, and the tree is as flat as a leaf in a book, and behind it there is another, and in front of it there is another. Fly along the wires. They go straight through all of the trees, one after the other, and each one tells every tree the same small thing. The left ankle is going. It is all right. It is going the other way now. A vine has climbed up one of the trunks, and it hardly ever says anything, and when it does, it is because you got it wrong. That is how you learned to ride a bicycle. You are still on one leg, are you not. Good. Now shut your eyes."
ORIGIN = {
    "maker": "an animal that fell out of a tree, and then fell out of it slightly less",
    "today": "half past seven in a kitchen, putting on a sock without sitting down",
    "needs": "flat trees, straight wires, and somebody who says when it is wrong",
}
TREE, WIRE, VINE = (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1])
UP = np.array([0.0, 1.0, 0.0])
X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])


def ok(p, lo=446, hi=1155):
    return lo < np.linalg.norm(p) < hi


def grow(rng, root, z, far, near):
    """A tree in one flat page: it grows towards every empty place that it is told of, and stops at each when it gets there."""
    pull = []
    while len(pull) < 520:
        r, f = far * math.sqrt(rng.uniform(0, 1)), rng.uniform(-0.12, math.pi + 0.12)
        q = np.array([r * math.cos(f), r * math.sin(f)])
        if near < math.hypot(q[0], q[1]) and math.hypot(math.hypot(q[0], q[1]), z) < 1125:
            pull.append(q)
    pull = np.array(pull)
    pts, up = [np.asarray(p, float) for p in root], [-1] + list(range(len(root) - 1))
    live = np.ones(len(pull), bool)
    step = 30.0
    for _ in range(150):
        P = np.array(pts)
        if not live.any():
            break
        D = np.linalg.norm(pull[live][:, None] - P[None], axis=2)
        who = D.argmin(axis=1)
        new = []
        for i in np.unique(who):
            v = pull[live][who == i] - P[i]
            v = (v / np.linalg.norm(v, axis=1)[:, None]).sum(axis=0) + rng.normal(size=2) * 0.12
            n = np.linalg.norm(v)
            if n < 1e-3:
                continue
            q = P[i] + v / n * step
            if np.linalg.norm(P - q, axis=1).min() > step * 0.72 and math.hypot(q[0], q[1]) > near * 0.94:
                new.append((q, int(i)))
        if not new:
            break
        for q, i in new:
            pts.append(q)
            up.append(i)
        live &= np.linalg.norm(pull[:, None] - np.array(pts)[None], axis=2).min(axis=1) > 44
    load = np.ones(len(pts))
    for i in range(len(pts) - 1, 0, -1):
        load[up[i]] += load[i]
    return np.array(pts), up, load


def tree(w, rng, z, near, far, root, part, pale):
    pts, up, load = grow(rng, root, z, far, near)
    for i in range(1, len(pts)):
        a, b = pts[up[i]], pts[i]
        g = np.array([b[0] - a[0], b[1] - a[1], 0])
        L = np.linalg.norm(g)
        c = np.array([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z])
        thick = min(74, 9 + 3.4 * load[i] ** 0.52)
        if ok(c):
            w.part = part
            w.plate(c, Z, g, (thick, min(46, thick * 0.8), L * 1.0), W.BLUE if load[i] <= pale else TREE)
        if load[i] < 9 and i % 2 == 0:                                       # the little buds that the wires brush against
            s = np.cross(Z, W.unit(g)) * (1 if i % 4 else -1)
            q = c + s * (thick / 2 + 13)
            if ok(q):
                w.part = "bud"
                w.plate(q, Z, s, (11, 11, 15), WIRE if i % 3 else W.BLUE)
    return pts, up, load


def bodies(w):
    """The pear shaped body of each of the trees in front and behind, and the one long thread that goes down from every one."""
    for z in (-600, 600):
        c = np.array([0, -30, z * 1.08])
        for d in W.fibonacci(46):
            p = c + d * 104 * np.array([1, 1.25 if d[1] > 0 else 0.95, 1])
            w.part = "body"
            w.plate(p, d, W.tangent_pair(d)[0], (50, 12, 50), W.BLUE if d[1] > 0.72 else TREE)
    for z in (-600, 0, 600):
        pts = [np.array([26 * math.sin(t * 5 + z), y, z * (1.08 - 0.35 * t)]) for t, y in ((t, -480 - 620 * t if z == 0 else -160 - 780 * t) for t in np.linspace(0, 1, 20))]
        for i in range(len(pts) - 1):                                        # wrapped, with gaps
            g = pts[i + 1] - pts[i]
            o = W.unit(np.cross(g, Z + X * 0.01))
            b = np.cross(W.unit(g), o)
            c = (pts[i] + pts[i + 1]) / 2
            if i % 4 == 3:
                w.part = "thread"
                w.plate(c, o, g, (14, 14, np.linalg.norm(g)), TREE)
                continue
            for k in range(6):
                f = math.tau * k / 6
                e = o * math.cos(f) + b * math.sin(f)
                if ok(c + e * 26):
                    w.part = "thread"
                    w.plate(c + e * 26, e, g, (25, 8, np.linalg.norm(g) * 0.93), W.BLUE)


def basket(w, rng):
    """Fingers that come in from the side and hold the root of each tree."""
    for z in (-600, 0, 600):
        r0 = 490 if z == 0 else 150
        for k in range(9):
            f = math.tau * k / 9
            pts = []
            for t in np.linspace(0, 1, 14):
                a = f + 0.9 * t
                y = (-0.18 - 0.62 * t) * r0
                rr = math.sqrt(max(0, r0 * r0 - y * y))
                pts.append(np.array([rr * math.cos(a), y, z * 1.08 + rr * math.sin(a)]))
            w.part = "basket"
            w.rod([p for p in pts if ok(p)], 20, 14, 44, VINE)


def wires(w, rng):
    """The straight wires, through all three pages, with a bead wherever one passes a tree."""
    n = 0
    for f in np.linspace(0.06, math.pi - 0.06, 15):
        for r in (545, 660, 780, 900, 1010):
            if rng.uniform() < 0.32:
                continue
            x, y = r * math.cos(f + r * 0.0011), r * math.sin(f + r * 0.0011)
            far = math.sqrt(1140 ** 2 - min(1130, r) ** 2)
            far = min(far, 760)
            n += 1
            pts = [np.array([x, y, t]) for t in np.arange(-far, far + 1, 62)]
            w.part = "wire"
            w.rod(pts, 9, 9, 62, WIRE if n % 4 else W.BLUE)
            t0 = rng.uniform(-far, far)
            for k in range(3):                                               # one small thing being said, on its way
                p = np.array([x, y, t0 + 34 * k])
                if abs(p[2]) < far:
                    w.part = "word"
                    w.plate(p, X, Z, (26 - 5 * k, 26 - 5 * k, 24), WIRE)


def vine(w, trees):
    """The vine: it takes hold at the bottom of the middle tree and goes up two of its boughs, round and round."""
    pts, up, load = trees
    ends = sorted(range(len(pts)), key=lambda i: -math.hypot(*pts[i]))
    done = []
    for i in ends:
        a = math.atan2(pts[i][1], pts[i][0])
        if all(abs(a - q) > 0.62 for q in done) and 0.25 < a < 2.9:
            done.append(a)
            way = []
            while i != -1:
                way.append(i)
                i = up[i]
            way = way[::-1]
            for s in (0, 1):
                line = []
                for k, j in enumerate(way):
                    g = pts[way[min(k + 1, len(way) - 1)]] - pts[way[max(0, k - 1)]]
                    o = np.array([-g[1], g[0]]) / max(1e-6, np.linalg.norm(g))
                    rr = min(74, 9 + 3.4 * load[j] ** 0.52) * 0.62 + 15
                    f = k * 0.62 + s * math.pi
                    line.append(np.array([pts[j][0] + o[0] * rr * math.cos(f), pts[j][1] + o[1] * rr * math.cos(f), rr * math.sin(f)]))
                w.part = "vine"
                w.rod([p for p in line if ok(p, 462)], 15, 12, 28, VINE if s == 0 else W.BLUE)
        if len(done) == 3:
            break


def build(w):
    rng = np.random.default_rng(SEED)
    mid = tree(w, rng, 0, 470, 1110, [(-40, 462), (-46, 492), (-52, 522)], "tree", 1)
    for z in (-600, 600):
        tree(w, rng, z * 1.08, 120, 900, [(0, 110), (4, 140), (8, 170), (10, 200)], "page", 1)
    vine(w, mid)
    bodies(w)
    basket(w, rng)
    wires(w, rng)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "tree", "page", "body", "vine", "basket", "word", "bud", "thread", "wire")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([640, 330, 880], [-40, 210, 0], 112),
    "page": eye([60, 380, 560], [0, 420, 0], 116),
    "along": eye([1000, 420, 330], [-200, 330, -60], 104),
    "under": eye([-560, -640, 700], [0, 130, 0], 108),
}
PARTS = {"nucleus": "Wrongside", "membrane": "Planets", "cytoplasm": ("Solution", "layers"), "sky": "Peacocks"}
FLORA = [
    {"species": "Mistletoe", "element": "Time", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Banksia", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Gecko", "Time", 3), ("Firefly", "Charge", 5), ("Starling", "Space", 4), ("Penguin", "Mass", 2))]
HIVES = []
