"""A skate park with no way out of it: one half pipe right round the world, a bowl at each end, and tubes between them.

Every surface is the same curve, a quarter of a circle, because that is the one that turns speed along the ground into speed straight up and
gives it all back. Six boards are in the air at the top of it.
"""
import math

import numpy as np

import land
import world as W

KEY = "dropin"
SEED = 863
NAME = "Drop In"
DESCRIPTION = "A half pipe that runs right round the world, with a deep bowl at either end of it. Swing from wall to wall, launch off the lip past boards as big as boats, and shoot the tubes."
ORIGIN = {
    "maker": "a colony that builds the curve its members like to swing on",
    "today": "nothing here is ever built for play (ECOSYSTEM 41.3)",
    "needs": "a creature that goes round again for no reason",
}
H = W.frame([0.42, 0.28, 0.86], [0.85, 0.2, -0.5])
Z = H[:, 2]
G0 = 455.0
FLAT, T = 62.0, 176.0                                            # half the floor of the pipe, and the radius of its walls


def spot(e, y, h):
    """Round the world by e, across the pipe by y along the ground, and up by h."""
    la = y / G0
    d = H @ np.array([math.cos(la) * math.cos(e), math.cos(la) * math.sin(e), math.sin(la)])
    return d * (G0 + h)


def profile():
    """Across the pipe from its middle to the back of the deck: (distance, height) at each seam, and what each strip is."""
    out = [(0.0, 0.0, "floor"), (FLAT * 0.5, 0.0, "floor"), (FLAT, 0.0, "wall")]
    n = 6
    for i in range(1, n + 1):
        a = 1.36 * i / n
        out.append((FLAT + T * math.sin(a), T * (1 - math.cos(a)), "wall" if i < n else "coping"))
    y, h, _ = out[-1]
    out += [(y + 15, h + 5, "deck"), (y + 58, h + 5, "deck"), (y + 100, h + 5, "end")]
    return out


SECTION = profile()
TOP = SECTION[-1]


def strip(w, at, sides, n, colour):
    """Lays the section round a closed run of n steps. at(i, y, h) is a place on it."""
    for g in sides:
        for j in range(len(SECTION) - 1):
            (y0, h0, kind), (y1, h1, _k) = SECTION[j], SECTION[j + 1]
            for i in range(n):
                a, b, c, d = at(i, g * y0, h0), at(i + 1, g * y0, h0), at(i + 1, g * y1, h1), at(i, g * y1, h1)
                m = (a + b + c + d) / 4
                run, over = (b + c - a - d) / 2, (c + d - a - b) / 2
                L = np.linalg.norm(run)
                if L < 9:
                    continue
                w.part = kind
                nrm = np.cross(run, over)
                nrm = nrm if nrm @ m > 0 else -nrm
                w.plate(m, nrm, run, (np.linalg.norm(over) * 0.93, 13 if kind == "coping" else 7, L * 0.93), colour(kind, i, j))


def pipe(w):
    n = 60

    def at(i, y, h):
        return spot(math.tau * i / n, y, h)

    def colour(kind, i, j):
        if kind == "coping":
            return W.TEAMS[1]
        if kind == "deck":
            return W.TEAMS[(i // 10) % 3] if j % 2 else W.BLUE
        if kind == "wall" and (i // 5) % 4 == 0:                 # painted bays, with a sweep to them
            return W.TEAMS[(i // 20 + (j + i) % 2) % 3]
        return W.BLUE
    strip(w, at, (1, -1), n, colour)


def bowl(w, s):
    """The same curve, turned about the pole."""
    n = 26
    back = TOP[0] + 95                                           # from the pole to the back of its deck

    def at(i, y, h):
        e = math.tau * i / n
        lobe = 1 + 0.10 * math.cos(3 * e)
        la = math.pi / 2 - (abs(y) + 40) / G0 * (lobe if y else 1)
        return H @ np.array([math.cos(la) * math.cos(e), math.cos(la) * math.sin(e), s * math.sin(la)]) * (G0 + h)
    strip(w, at, (1,), n, lambda kind, i, j: W.TEAMS[2 if s > 0 else 0] if kind == "coping" else W.TEAMS[(j // 2) % 3] if kind == "wall" and j % 3 == 1 else W.BLUE)
    w.part = "drain"
    for i in range(6):
        e = math.tau * (i + 0.5) / 6
        d = H @ np.array([math.cos(e) * 0.05, math.sin(e) * 0.05, s])
        w.plate(W.unit(d) * G0, d, np.cross(Z, d), (24, 9, 20), W.TEAMS[1])
    return back


def tubes(w):
    """From over each bowl's lip, up across the decks and down over the wall of the pipe."""
    for k in range(8):
        s = 1 if k % 2 else -1
        e = math.tau * k / 8
        pts = []
        for q in np.linspace(0, 1, 40):
            y = s * (175 + 430 * (1 - q))
            pts.append(spot(e + 0.9 * (q - 0.5) * s, y, 300 + 150 * math.sin(math.pi * q)))
        w.part = "tube"
        team, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
        land.tube(w, np.array(pts), lambda _f: 60, 10, 44, lambda j, i, n: trim if j in (0, n - 1) else None if (i in (0, 5) and j % 2) else team if (i + j) % 5 == 0 else W.BLUE)
        mid = pts[20]
        d = W.unit(mid)
        w.part = "leg"
        for g in (-1, 1):
            t = W.unit(np.cross(d, pts[24] - pts[16]))
            w.rod([W.unit(mid + t * g * 52) * (G0 + TOP[1] + 16), mid + t * g * 66 - d * 10], 13, 13, 46, trim)
        w.sow(mid + d * 74, d, W.BASKET)


def board(w, c, along, up, team, trim, long=330.0):
    """A deck that turns up at both ends, two trucks and four wheels you can see through."""
    along = W.unit(along)
    up = W.unit(up - along * (up @ along))
    s = np.cross(up, along)
    n = 11
    w.part = "board"
    for i in range(n):
        u = (i + 0.5) / n * 2 - 1
        kick = max(0.0, abs(u) - 0.66) / 0.34
        slope = math.copysign(0.75 * kick, u)
        wide = 92 * math.sqrt(max(0.12, 1 - max(0.0, abs(u) - 0.70) ** 2 / 0.115))
        for j in (-1, 0, 1):
            w.plate(c + along * long / 2 * u + s * j * wide / 3 + up * (34 * kick ** 1.5 + 5 * abs(j)), W.unit(up - along * slope + s * j * -0.12), along + up * slope, (wide / 3 * 0.92, 8, long / n * 0.92),
                    trim if j == 0 and 2 < i < 8 else team)
    for g in (-1, 1):
        t = c + along * g * long * 0.27 - up * 29
        w.part = "truck"
        w.plate(t + up * 11, s, up, (24, 22, 22), W.BLUE)
        w.rod([t - up * 5 - s * 36, t - up * 5 + s * 36], 10, 10, 36, W.BLUE)
        w.part = "roller"
        for q in (-1, 1):
            h = t - up * 5 + s * q * 52
            for i in range(8):
                e = math.tau * (i + 0.5) / 8
                o = along * math.cos(e) + up * math.sin(e)
                w.plate(h + o * 23, o, s, (17, 7, 25), trim)


def air(w):
    """Six boards off the lip, each a little further into the same trick, with the way it has come drawn behind it."""
    for k in range(6):
        s = 1 if k % 2 else -1
        e = math.tau * (k + 0.5) / 6 + 0.12
        q = 0.22 + 0.11 * k
        lip = FLAT + T * 0.98

        def fly(u, e=e, s=s):
            return spot(e + 0.62 * (u - 0.5), s * (lip - 46 - 150 * u * u), TOP[1] + 20 + 1240 * u * (1 - u))
        c = fly(q)
        v = W.unit(fly(q + 0.02) - fly(q - 0.02))
        d = W.unit(c)
        roll = 1.2 * k
        side = W.unit(np.cross(v, d))
        up = np.cross(side, v) * math.cos(roll) + side * math.sin(roll)
        a = 0.9 * math.sin(1.7 * k)
        board(w, c, v * math.cos(a) + np.cross(up, v) * math.sin(a), up, W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3])
        w.part = "line"
        for g in (-1, 1):
            pts = [fly(u) + side * g * 30 for u in np.linspace(0.0, max(0.02, q - 0.16), 30)]
            w.rod(np.array(pts), 9, 6, 34, W.TEAMS[(k + 2) % 3], normal=lambda _c, z=side: z, fill=0.7)


def furniture(w):
    """Rails and boxes along the decks, and beds where the planting is."""
    y = (SECTION[-3][0] + TOP[0]) / 2
    for i in range(24):
        for s in (-1, 1):
            e = math.tau * (i + 0.25 * s) / 24
            c = spot(e, s * (y + 8), TOP[1])
            d = W.unit(c)
            if i % 3 == 0:
                w.sow(c + d * 6, d, (W.BED, W.CLIMB, W.LEDGE, W.WATER)[(i // 3 + (s > 0)) % 4])
            elif i % 3 == 1:
                f = W.unit(np.cross(Z, d))
                w.part = "rail"
                w.rod([c + d * 38 - f * 66, c + d * 38 + f * 66], 10, 10, 44, W.TEAMS[(i // 3) % 3])
                for g in (-1, 1):
                    w.plate(c + f * g * 46 + d * 19, f, d, (8, 8, 26), W.BLUE)


def build(w):
    pipe(w)
    for s in (-1, 1):
        bowl(w, s)
    tubes(w)
    air(w)
    furniture(w)
    land.first(w, "roller", "truck", "board", "coping", "tube", "wall")


def by(e, y, h, e2, y2, h2, fov=94):
    p = spot(e, y, h)
    return {"pos": p.tolist(), "target": spot(e2, y2, h2).tolist(), "fov": fov, "up": W.unit(p).tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 52},
    "pipe": by(0.0, -40, 95, 0.75, 30, 150),
    "lip": by(0.25, 150, 330, 0.8, -60, 300),
    "tube": by(1.0, -330, 420, 1.55, -420, 330),
    "bowl": {"pos": (H @ np.array([0.62, 0.1, 0.78]) * 800).tolist(), "target": (Z * 470).tolist(), "fov": 90, "up": Z.tolist()},
}
PARTS = {"nucleus": "Knot", "membrane": "Penguins", "cytoplasm": ("Kerbside", "streams"), "sky": "Leavingtown"}
FLORA = [
    {"species": "Lupin", "element": "Time", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.5},
    {"species": "Allium", "element": "Charge", "count": 3, "cap": 5, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hare", "Time", 5), ("Jerboa", "Time", 5), ("Swallow", "Space", 6), ("Hummingbird", "Charge", 5), ("Beetle", "Mass", 4), ("Firefly", "Charge", 4))]
HIVES = []
