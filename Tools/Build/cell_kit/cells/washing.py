"""There is a wind that is only good for this.

Too soft and it hangs there sulking all day. Too hard and next door has your vests. But now and then, about ten in the morning, it gets hold of a whole street
of shirts by the shoulders and every one of them remembers having arms.
"""
import math

import numpy as np

import land
import world as W

KEY = "washing"
SEED = 1481
NAME = "Good Drying Day"
DESCRIPTION = "Washing lines run from pole to pole right across the sky, two storeys of them, and the wind has got into everything. Shirts wave their arms, trousers run on the spot, sheets belly out like sails, and one sock has lost its other sock. Dodge along a line between the pegs, or go straight through a gap in the sheets."
ORIGIN = {
    "maker": "a spinner that hangs its old skins out in the wind",
    "today": "cloth here is torn by the wind or cut on a table (Torn Banners, Behind the Coats)",
    "needs": "a line with weight on it, and one wind for the whole sky",
}
H = W.frame([0.58, 0.60, 0.55], [0.75, -0.05, -0.7])
G0 = 456.0
AXIS = H[:, 1]
POSTS = [W.unit(H @ np.array(v, float)) for v in ((1, 1, 1), (1, 1, -1), (1, -1, 1), (1, -1, -1), (-1, 1, 1), (-1, 1, -1), (-1, -1, 1), (-1, -1, -1))]
EDGES = [(i, j) for i in range(8) for j in range(i + 1, 8) if POSTS[i] @ POSTS[j] > 0.2]


def wind(p):
    """It goes round the world one way, like the weather does."""
    v = np.cross(AXIS, p)
    return W.unit(v + 0.3 * AXIS * np.linalg.norm(v))


def shape(kind):
    """Rows from the line down: how far down, and the stretches of cloth across."""
    if kind == "shirt":
        out = []
        for i in range(9):
            y = 9 + 18 * i
            if i == 0:
                out.append((y, [(-48, -17), (17, 48)]))
            elif i < 3:
                out.append((y, [(-84 - 6 * i, -58), (-52, 52), (58, 84 + 6 * i)]))
            elif i < 5:
                out.append((y, [(-108 - 3 * (i - 3), -78), (-50, 50), (78, 108 + 3 * (i - 3))]))
            else:
                out.append((y, [(-50, 50)]))
        return out
    if kind == "trousers":
        return [(9 + 18 * i, [(-42, 42)] if i < 3 else [(-46 - i, -7 - 1.5 * i), (7 + 1.5 * i, 46 + i)]) for i in range(11)]
    if kind == "sheet":
        return [(9 + 18 * i, [(-118, 118)]) for i in range(11)]
    if kind == "towel":
        return [(9 + 18 * i, [(-42, 42)]) for i in range(8)]
    if kind == "dress":
        return [(9 + 18 * i, [(-34, -14), (14, 34)] if i == 0 else [(-36 + 2 * i, 36 - 2 * i)] if i < 4 else [(-30 - 8.5 * (i - 4), 30 + 8.5 * (i - 4))]) for i in range(11)]
    if kind == "sock":
        return [(9 + 17 * i, [(-15, 15)] if i < 5 else [(-15, 46)] if i < 7 else [(-6, 40)]) for i in range(8)]
    return [(9 + 18 * i, [(-36, 36)] if i < 2 else [(-36 + 9 * (i - 1), 36 - 9 * (i - 1))]) for i in range(5)]     # a handkerchief, hung by its middle


WIDE = {"shirt": 214, "trousers": 122, "sheet": 262, "towel": 108, "dress": 178, "sock": 76, "hankie": 92}


def hang(w, m, g, kind, k, gust):
    """One thing on the line at `m`. It swings out with the wind, more the lower it goes, and has a wave running down it."""
    up = W.unit(m)
    g = W.unit(g - up * (g @ up))
    out = np.cross(g, up)
    v = wind(m)
    push = v @ out
    push = math.copysign(0.35 + 0.65 * abs(push), push) * gust
    slide = 0.30 * (v @ g) * gust
    hue, second = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    rows = shape(kind)
    phase = 1.7 * k

    def cloth(x, y):
        t = y / 190
        lift = 0.95 * push * t                                   # how far round toward flat it has blown
        down = y * math.cos(min(1.15, abs(lift)))
        away = y * math.sin(max(-1.15, min(1.15, lift)))
        ripple = 17 * t * math.sin(x / 34 + phase) + 11 * t * math.sin(y / 23 - phase)
        return m + g * (x + slide * y) - up * down + out * (away + ripple)
    w.part = kind if kind in ("shirt", "sheet") else "cloth"
    for r, (y, runs) in enumerate(rows):
        for x0, x1 in runs:
            n = max(1, round((x1 - x0) / 34))
            for i in range(n):
                x = x0 + (x1 - x0) * (i + 0.5) / n
                dx = (x1 - x0) / n
                p = cloth(x, y)
                e = W.unit(cloth(x + 6, y) - cloth(x - 6, y))
                f = W.unit(cloth(x, y + 5) - cloth(x, y - 5))
                nrm = W.unit(np.cross(e, f))
                if kind == "shirt":
                    c = W.BLUE if abs(x) < 9 and r else second if r == 0 or (r == 4 and abs(x) > 60) else hue
                elif kind == "sheet":
                    c = second if r in (0, 10) else hue if (i // 2) % 2 == k % 2 else W.BLUE
                elif kind == "towel":
                    c = second if r in (1, 6) else hue
                elif kind == "dress":
                    c = second if r in (3, 10) else hue
                elif kind == "sock":
                    c = second if r % 2 else hue
                elif kind == "trousers":
                    c = second if r == 0 else hue
                else:
                    c = hue if (i + r) % 2 else second
                w.plate(p, nrm, e, (17.0, 4, dx * 0.94), c)
    w.part = "peg"
    xs = {"shirt": (-34, 34), "sheet": (-105, 0, 105), "trousers": (-32, 32), "dress": (-24, 24), "towel": (-32, 32), "sock": (0,), "hankie": (0,)}[kind]
    for x in xs:
        for z in (1, -1):
            w.plate(m + g * x + out * z * 6 + up * 3, out, W.unit(up + out * 0.14 * z), (7, 5, 30), W.TEAMS[(k + 2) % 3])


BASKET = [["sheet", "shirt", "sock", "sheet"], ["trousers", "dress", "hankie", "shirt", "towel"], ["towel", "towel", "sheet", "sock"],
          ["shirt", "trousers", "shirt", "sock"], ["dress", "sheet", "hankie", "trousers"], ["sock", "shirt", "towel", "dress"]]


def lines(w):
    k = 0
    for n, (i, j) in enumerate(EDGES):
        for level, (high, sag) in enumerate(((1112.0, 78.0), (748.0, 46.0))):
            a, b = POSTS[i], POSTS[j]
            ang = math.acos(a @ b)
            path = lambda t: (a * math.sin((1 - t) * ang) + b * math.sin(t * ang)) / math.sin(ang) * (high - sag * 4 * t * (1 - t))
            P = W.resample(np.array([path(t) for t in np.linspace(0.02, 0.98, 90)]), 36)
            w.part = "line"
            for q in range(len(P) - 1):
                g = W.unit(P[q + 1] - P[q])
                w.plate((P[q] + P[q + 1]) / 2, W.unit(P[q]), g, (4, 4, 34), W.BLUE)
            length = ang * high
            things = list(BASKET[(n + 3 * level) % 6])
            if level == 0:
                things += BASKET[(n + 2) % 6][:3]
            while sum(WIDE[t] for t in things) > length * 0.86:
                things.pop()
            space = (length * 0.92 - sum(WIDE[t] for t in things)) / len(things)
            x = length * 0.04
            for t in things:
                x += space / 2 + WIDE[t] / 2
                f = x / length
                hang(w, path(f) - W.unit(path(f)) * 5, path(f + 0.01) - path(f - 0.01), t, k, 0.85 + 0.35 * math.sin(2.1 * k))
                x += space / 2 + WIDE[t] / 2
                k += 1


def posts(w):
    for k, d in enumerate(POSTS):
        a, b = W.tangent_pair(d)
        w.part = "post"
        for i in range(17):
            h = G0 - 4 + 40 * (i + 0.5)
            w.plate(d * h, a, d, (19, 19, 38), W.TEAMS[k % 3] if i % 4 else W.BLUE)
        for h in (748, 1112):                                    # crosspieces, one for each pair of lines
            for z in (a, b):
                for s in (1, -1):
                    w.plate(d * (h + 7) + z * s * 32, d, z, (12, 10, 42), W.TEAMS[(k + 1) % 3])
        for i in range(8):                                       # props at the foot
            e = math.tau * i / 8
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(d * (G0 + 4) + o * 26, W.unit(d + o), W.unit(o - d), (18, 6, 34), W.TEAMS[(k + 2) % 3])


def baskets(w):
    """Wicker, heaped, with a trail of pegs to it."""
    for k, u in enumerate(((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))):
        d = W.unit(H @ np.array(u, float))
        a, b = W.tangent_pair(d)
        w.part = "basket"
        for j in range(5):
            r = 74 + 7 * j
            n = round(math.tau * r / 27)
            for i in range(n):
                e = math.tau * (i + 0.5 * (j % 2)) / n
                o = a * math.cos(e) * 1.25 + b * math.sin(e)
                t = W.unit(-a * math.sin(e) * 1.25 + b * math.cos(e))
                w.plate(d * (G0 + 2 + 18 * j) + o * (r + (4 if i % 2 else -3)), W.unit(np.cross(t, d)), t, (16, 6, 25), W.TEAMS[k % 3] if j == 4 or i % 2 else W.BLUE)
        for s in (1, -1):
            for i in range(7):
                e = math.pi * (i + 0.5) / 7
                g = -b * math.sin(e) + d * math.cos(e)
                w.plate(d * (G0 + 80) + a * s * 136 + b * 30 * math.cos(e) + d * 30 * math.sin(e), W.unit(np.cross(g, a)), W.unit(g), (11, 7, 13), W.TEAMS[(k + 1) % 3])
        w.part = "heap"
        for i in range(34):
            q = math.acos(1 - 0.75 * (i + 0.5) / 34)
            e = 2.39996 * i
            o = a * math.cos(e) * 1.25 + b * math.sin(e)
            n = W.unit(o * math.sin(q) + d * math.cos(q))
            w.plate(d * (G0 + 38 + 62 * math.cos(q)) + o * 82 * math.sin(q), n, W.unit(np.cross(n, a + 0.3 * b)), (24, 6, 34), W.TEAMS[(k + 1 + i // 5) % 3])


def ground(w):
    """A lawn mown in stripes, with daisies where the mower was steered round them."""
    daisies = W.fibonacci(46) @ H.T
    keep = [d for d in daisies if max(d @ p for p in POSTS) < 0.985 and max(abs(d @ H[:, i]) for i in range(3)) < 0.93]
    w.part = "daisy"
    for n, d in enumerate(keep):
        a, b = W.tangent_pair(d)
        for i in range(9):
            e = math.tau * i / 9
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(d * (G0 + 17) + o * 22, W.unit(d - o * 0.35), W.unit(o + d * 0.35), (11, 4, 24), W.BLUE)
        w.plate(d * (G0 + 14), d, a, (15, 7, 15), W.TEAMS[n % 3])
        w.plate(d * (G0 + 1), a, d, (5, 5, 18), W.TEAMS[(n + 1) % 3])
    w.part = "lawn"
    for i, d in enumerate(W.fibonacci(2100) @ H.T):
        t = np.cross(AXIS, d)
        t = W.unit(t) if np.linalg.norm(t) > 1e-6 else H[:, 0]
        s = math.asin(max(-1, min(1, d @ AXIS))) * G0 / 62
        w.plate(d * (G0 - 14), d, t, (26, 5, 30), W.TEAMS[1] if int(math.floor(s)) % 2 else W.BLUE)
        if i % 43 == 0:
            w.sow(d * (G0 - 8), d, (W.BED, W.CLIMB, W.LEDGE)[(i // 43) % 3])


def build(w):
    lines(w)
    posts(w)
    baskets(w)
    ground(w)
    land.first(w, "peg", "daisy", "shirt", "cloth", "sheet", "post", "line", "basket", "heap", "lawn")


def look(p, t, fov=82):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": W.unit(p).tolist()}


def mid(n, t, r):
    a, b = POSTS[EDGES[n][0]], POSTS[EDGES[n][1]]
    return W.unit(a * (1 - t) + b * t) * r


def side(n):
    return W.unit(np.cross(POSTS[EDGES[n][0]], POSTS[EDGES[n][1]]))


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "line": look(mid(0, 0.5, 990) + side(0) * 430, mid(0, 0.5, 970), 86),
    "along": look(mid(3, 0.08, 1010) + side(3) * 190, mid(3, 0.75, 1000), 90),
    "below": look(mid(5, 0.5, 560) + side(5) * 260, mid(5, 0.45, 860), 92),
    "basket": look(H[:, 0] * 640 + H[:, 1] * 260 + H[:, 2] * 60, H[:, 0] * 500, 84),
    "street": look(mid(8, 0.5, 700) - side(8) * 380, mid(8, 0.5, 690), 88),
}
PARTS = {"nucleus": "Washingline", "membrane": "Thelastcleanone", "cytoplasm": ("Linen", "streams"), "sky": "Allofithis"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Foxglove", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Blowball", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Time", 7), ("Hare", "Mass", 4), ("Silkmoth", "Space", 4), ("Firefly", "Charge", 4))]
HIVES = []
