"""Any two of them would have been perfectly happy.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "twoisfine"
SEED = 2797
NAME = "Two Is Fine"
DESCRIPTION = "If there are two then it is easy. They go round each other for ever, and you can say where they will be on any Thursday that you like. So put in one more. It is only one more. They all pull on each other, all of the time, and there are no other rules, and nobody can tell you what happens. You can start them off again from the same place, and one of them is a hair to the left, and by the afternoon it is a different story. Somebody goes in close and gets thrown right out past everybody, and comes back later as if nothing had been said. A king gave a prize for it, and the man who won it had got it wrong, and what he found when he went to put it right was much worse. There is somebody living on that small one there. They have three shadows. They never know when to have breakfast."
SUBJECT = "The three body problem, three suns pulling each other round by gravity, chaos, Poincare, nobody can say where they will be, chaotic orbits."
ORIGIN = {
    "maker": "one rule, and one more than two",
    "today": "somebody has been thrown out, and will be back as if nothing had been said",
    "needs": "two of them to stop looking at the third",
}
SUNS = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
STEPS = 5200
MASS = (1.15, 1.0, 0.85)


def dance():
    """Three weights and one rule, worked out a very small step at a time. Nothing here was drawn by hand."""
    rng = np.random.default_rng(104)                                         # the start that goes everywhere; most of them do not
    p = rng.normal(size=(3, 3)) * 0.6
    v = rng.normal(size=(3, 3)) * 0.42
    m = np.array(MASS)
    v -= (m[:, None] * v).sum(0) / m.sum()
    p -= (m[:, None] * p).sum(0) / m.sum()

    def pull(p):
        out = np.zeros_like(p)
        for i in range(3):
            for j in range(3):
                if i != j:
                    d = p[j] - p[i]
                    out[i] += m[j] * d / (d @ d + 0.03) ** 1.5
        return out
    h, road, a = 0.0028, [], pull(p)
    for _ in range(STEPS):
        v = v + a * h / 2
        p = p + v * h
        a = pull(p)
        v = v + a * h / 2
        road.append(p.copy())
    return np.array(road)


def lay(q, far):
    """Room for the core in the middle: everything is pushed out by the same amount, and nothing is turned."""
    r = np.linalg.norm(q)
    return q / max(r, 1e-6) * (505 + 545 * min(1.0, r / far) ** 0.85)


def sun(w, c, size, dom):
    for q in W.fibonacci(int(size * size / 95)):
        w.part = "sun"
        w.plate(c + q * size, q, W.tangent_pair(q)[0], (34, 14, 34), dom)
    for i, q in enumerate(W.fibonacci(34)):                                  # and its fire
        for k in range(2 + i % 2):
            p = c + q * (size + 26 + 30 * k)
            if fits(p, 440, 1168):
                w.part = "fire"
                w.plate(p, W.tangent_pair(q)[0], q, (16 - 5 * k, 11, 27), dom if k else W.BLUE)


def planet(w, c, suns):
    """Whoever lives on the small one, with three shadows, and no idea about breakfast."""
    up = W.unit(c)
    for q in W.fibonacci(70):
        w.part = "planet"
        w.plate(c + q * 66, q, W.tangent_pair(q)[0], (28, 12, 28), W.BLUE if q @ up < 0.2 else SUNS[1])
    a, b = W.tangent_pair(up)
    h = c + up * 72
    for m in range(3):
        for i in range(4):
            g = math.tau * i / 4
            d = a * math.cos(g) + b * math.sin(g)
            w.part = "house"
            w.plate(h + d * 25 + up * (14 + 22 * m), d, up, (46, 10, 20), W.BLUE if (m, i) != (1, 0) else SUNS[2])
    for i in (-1, 1):
        w.part = "house"
        w.plate(h + a * 19 * i + up * 86, up + 0.8 * a * i, b, (47, 10, 62), SUNS[0])
    for k, s in enumerate(suns):                                             # one shadow for each
        d = -(s - c)
        d = W.unit(d - up * (d @ up))
        for m in range(4):
            q = W.unit(up * 1.0 + d * (0.62 + 0.26 * m))
            w.part = "shadow"
            w.plate(c + q * 74, q, d - q * (d @ q), (23, 9, 17), SUNS[k])


def build(w):
    road = dance()
    far = np.quantile(np.linalg.norm(road, axis=2), 0.985)
    ends = []
    for k in range(3):
        last, gone, bead = None, 0.0, 0
        for t in range(STEPS):
            p = lay(road[t, k], far)
            if last is None:
                last = p
                continue
            if np.linalg.norm(p - last) < 44 and t < STEPS - 1:
                continue
            d = p - last
            long = np.linalg.norm(d)
            age = t / STEPS
            mid = (p + last) / 2
            if fits(mid, 455, 1150) and long < 130:
                o = W.unit(mid)
                f = W.unit(d)
                s = W.unit(np.cross(o, f)) if np.linalg.norm(np.cross(o, f)) > 1e-3 else W.tangent_pair(f)[0]
                wide = 12 + 34 * age
                w.part = "road"
                w.plate(mid, np.cross(f, s), f, (wide, 11, long - 3), SUNS[k])
                if bead % 5 == 0:                                            # a mark for every so many hours
                    w.part = "hour"
                    for e in (-1, 1):
                        w.plate(mid + s * e * (wide * 0.5 + 15), np.cross(f, s), s, (9, 9, 19), W.BLUE)
            bead += 1
            last = p
        ends.append(lay(road[-1, k], far))
    for k, c in enumerate(ends):
        c = W.unit(c) * min(1020, max(590, np.linalg.norm(c)))
        ends[k] = c
        sun(w, c, (104, 92, 80)[k], SUNS[k])
    planet(w, np.array([250.0, -520.0, -700.0]), ends)
    rng = np.random.default_rng(3)
    for _ in range(90):                                                      # stones that have been let go of
        p = W.unit(rng.normal(size=3)) * rng.uniform(900, 1130)
        n = W.unit(rng.normal(size=3))
        w.part = "stone"
        w.plate(p, n, W.tangent_pair(n)[0], (rng.uniform(12, 26), 10, rng.uniform(14, 30)), W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "house", "shadow", "planet", "sun", "fire", "road", "hour", "stone")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1174], [0, 0, 0], 118),
    "home": eye([420, -340, -1040], [220, -480, -640], 84),
    "side": eye([1120, 200, 160], [0, 0, 0], 112),
    "above": eye([-160, 1130, -240], [0, 0, 0], 112),
}
PARTS = {"nucleus": "Strongman", "membrane": "Tendrils", "cytoplasm": ("Snowflake", "layers"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
