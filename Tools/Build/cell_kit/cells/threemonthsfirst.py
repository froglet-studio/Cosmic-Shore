"""It goes in at the top and it can't find the way out again, and that is what you have paid for.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "threemonthsfirst"
SEED = 2774
NAME = "He Looked at It for Three Months First"
DESCRIPTION = "It looked like a bit of an old bottle. It had been down there for a thousand million years, and then it was in a box on his table, and he looked at it for three months. If you hit it in the right place it comes in two as clean as anything. If you hit it in the wrong place it comes in a hundred. They say that he fainted. After that it is only rubbing, with a wheel and its own dust, because nothing else will touch it. There are fifty-seven sides. They are not for looking pretty. The light comes in at the top, and it hits the bottom at a slant and it can't get through, so it goes across and hits the other side, and it comes back out of the top with its colours undone."
SUBJECT = "A cut diamond, a brilliant with fifty-seven facets, light going in at the table, total internal reflection, colours split by dispersion."
ORIGIN = {
    "maker": "a very long time, a very long way down, and then a man with a wheel",
    "today": "it is on somebody's finger, at the opera",
    "needs": "a light to be under",
}
COLD, DEEP, FIRE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
RT, YT = 560.0, 440.0                                                         # the table
RG, YG = 1010.0, 90.0                                                        # the widest part
YC = -1010.0                                                                 # the point at the bottom
O8 = [np.array([math.cos(math.tau * i / 16), 0, math.sin(math.tau * i / 16)]) for i in range(16)]


def corners():
    """The corners of a brilliant: the table, the kites below it, the girdle, and the point."""
    T8 = [O8[2 * i] * RT + UP * YT for i in range(8)]                        # table
    K8 = [O8[(2 * i + 1) % 16] * (RT * 0.52 + RG * 0.47) + UP * (YT * 0.55 + YG * 0.45) for i in range(8)]       # where the stars end
    G16 = [O8[i] * RG + UP * YG for i in range(16)]
    P8 = [O8[2 * i] * RG * 0.32 + UP * (YC + (YG - YC) * 0.30) for i in range(8)]
    return T8, K8, G16, P8


def facet(w, ring, dom, part, thick=12, gap=20, pane=62, keep=None):
    """One flat side: panes laid in rows inside its edges."""
    ring = [np.asarray(p, float) for p in ring]
    c = sum(ring) / len(ring)
    n = W.unit(np.cross(ring[1] - ring[0], ring[2] - ring[0]))
    n = n if n @ c > 0 else -n
    a = W.unit(ring[1] - ring[0])
    b = np.cross(n, a)
    q = [((p - c) @ a, (p - c) @ b) for p in ring]
    lo, hi = np.min(q, axis=0), np.max(q, axis=0)

    def inside(x, y):
        s = []
        for (x0, y0), (x1, y1) in zip(q, q[1:] + q[:1]):
            long = math.hypot(x1 - x0, y1 - y0)
            s.append(((x1 - x0) * (y - y0) - (y1 - y0) * (x - x0)) / long)
        return min(min(s), 1e9) if s[0] > 0 else min(-v for v in s)
    nx, ny = max(1, round((hi[0] - lo[0]) / pane)), max(1, round((hi[1] - lo[1]) / pane))
    px, py = (hi[0] - lo[0]) / nx, (hi[1] - lo[1]) / ny
    for i in range(nx):
        for j in range(ny):
            x, y = lo[0] + (i + 0.5) * px, lo[1] + (j + 0.5) * py
            if inside(x, y) < gap:
                continue
            if keep and not keep(i, j):
                continue
            w.part = part
            w.plate(c + a * x + b * y, n, a, (py - 5, thick, px - 5), dom)


def edge(w, a, b, wide=26):
    n = max(1, round(np.linalg.norm(b - a) / 62))
    for i in range(n):
        p = a + (b - a) * (i + 0.5) / n
        w.part = "edge"
        w.plate(p, p, b - a, (wide * 0.8, 18, np.linalg.norm(b - a) / n - 2), W.BLUE)


def stone(w):
    T8, K8, G16, P8 = corners()
    C = UP * YC
    see = lambda *p: sum(p)[2] / len(p) < -180                               # the side that you come in by is left as edges
    for i in range(8):
        j, h = (i + 1) % 8, (i - 1) % 8
        g0, g1, g2 = G16[2 * i], G16[2 * i + 1], G16[(2 * i + 2) % 16]
        edge(w, T8[i], T8[j], 32)
        edge(w, T8[i], K8[i])
        edge(w, K8[i], T8[j])
        edge(w, K8[i], g0)
        edge(w, K8[i], g2)
        edge(w, K8[i], g1)
        edge(w, P8[i], g1, 22)
        edge(w, P8[j], g1, 22)
        edge(w, P8[i], C, 22)
        edge(w, g0, g1, 34)
        edge(w, g1, g2, 34)
        if not see(T8[i], T8[j], K8[i]):
            facet(w, (T8[i], T8[j], K8[i]), COLD, "star")
        if not see(T8[i], K8[i], g0, K8[h]):
            facet(w, (T8[i], K8[i], g0, K8[h]), W.BLUE, "kite", keep=lambda a, b: (a + b) % 2 == 0)
        for a, b in ((g0, g1), (g1, g2)):
            if not see(K8[i], a, b):
                facet(w, (K8[i], a, b), DEEP, "half")
            m = P8[i] if a is g0 else P8[j]
            if not see(a, b, m):
                facet(w, (a, b, m), COLD if a is g0 else DEEP, "low half")
        if not see(P8[i], G16[2 * i - 1], G16[2 * i + 1]):
            facet(w, (P8[i], g1, g0 * 0.9 + P8[i] * 0.1, G16[2 * i - 1]), W.BLUE, "low main", keep=lambda a, b: (a + b) % 3 == 0)


def ray(w, pts, dom, wide=34, part="light"):
    for a, b in zip(pts, pts[1:]):
        a, b = np.asarray(a, float), np.asarray(b, float)
        n = max(1, round(np.linalg.norm(b - a) / 44))
        for i in range(n):
            p = a + (b - a) * (i + 0.5) / n
            if fits(p, 455, 1165):
                w.part = part
                w.plate(p, W.unit(np.cross(b - a, [0.2, 0.1, 1.0])), b - a, (wide, 17, np.linalg.norm(b - a) / n - 9), dom)


def light(w):
    """Four of them, coming in at the top, going across, and coming out undone."""
    for i, f in enumerate((0.35, 1.75, 3.0, 4.9)):
        o = np.array([math.cos(f), 0, math.sin(f)])
        s = np.cross(UP, o)
        top = o * 430 + UP * 1040
        hit = o * 640 + UP * -270
        two = -o * 0 + W.unit(-o + 0.0 * s) * 600 + UP * -330
        up = -o * 520 + UP * 420
        ray(w, (top, o * 480 + UP * 450, hit), FIRE if i % 2 == 0 else FIRE, 44)
        ray(w, (hit, o * 330 - UP * 520, -o * 330 - UP * 520, two), FIRE, 36)
        ray(w, (two, up), FIRE, 36)
        for k, dom in enumerate((FIRE, W.BLUE, COLD, DEEP)):                 # with its colours undone
            q = up + UP * 620 - o * (60 + 0 * k) + s * (k - 1.5) * 176
            ray(w, (up + s * (k - 1.5) * 34 + UP * 34, q), dom, 28, "fire")


def build(w):
    light(w)
    stone(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "fire", "light", "edge", "star", "half", "low half", "kite", "low main")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 260, -1165], [0, -60, 0], 114),
    "above": eye([-260, 1080, -360], [0, 0, 0], 108),
    "side": eye([-1080, 120, -480], [0, -160, 0], 112),
    "point": eye([300, -900, -800], [0, -200, 0], 110),
}
PARTS = {"nucleus": "Shattered", "membrane": "Contours", "cytoplasm": ("Snowflake", "layers"), "sky": "Coal"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
