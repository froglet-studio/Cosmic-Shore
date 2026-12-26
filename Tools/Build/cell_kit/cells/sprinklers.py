"""It is on a timer. Nobody has ever worked out what the timer is set to.
"""
import math

import numpy as np

import land
import world as W

KEY = "sprinklers"
SEED = 1973
NAME = "It Got the Postman"
DESCRIPTION = "Eight sprinklers have come on at once all over a striped lawn, and their jets wind out into great spirals of drops that arch overhead and come down again. The postman is caught in the open. Somebody small is running through on purpose, for the ninth time. Chase a jet round its spiral, or count the gap and dash through between two of them."
ORIGIN = {
    "maker": "somebody who loves the lawn more than the visitors",
    "today": "water here falls, or stands, or goes up in one place (Geyser Field)",
    "needs": "a spring that turns while it runs, so that the water draws what the turning was",
}
G0 = 456.0
H = W.frame([0.28, 0.88, 0.38], [0.92, -0.26, 0.08])
SPOTS = [W.unit(H @ np.array(v, float)) for v in ((1, 1, 1.1), (-1, 1.1, 1), (1.1, -1, 1), (-1, -1, 1), (1, 1, -1), (-1.1, 1, -1), (1, -1.1, -1), (-1, -1, -1))]
#        jets, how many turns the water remembers, how fast it leaves, how steep
HEADS = ((3, 0.62, 1.00, 1.05), (4, -0.50, 0.90, 0.98), (2, 1.05, 1.04, 1.12), (5, 0.42, 0.86, 0.95), (3, -0.75, 1.02, 1.10), (4, 0.55, 0.92, 1.00), (2, -0.95, 1.00, 1.15), (3, 0.60, 0.95, 1.05))


def place(k):
    u = SPOTS[k]
    a, b = W.tangent_pair(u)
    f = a * math.cos(1.1 * k) + b * math.sin(1.1 * k)
    return u, f, np.cross(u, f)


def jet(k, j, t):
    """Where the water that left jet j a while ago is by now; t runs 0 at the nozzle to 1 at the grass."""
    u, f, s = place(k)
    n, turns, push, steep = HEADS[k]
    a = math.tau * (j / n - turns * t)
    o = f * math.cos(a) + s * math.sin(a)
    out, up = 335 * push * math.cos(steep) / math.cos(1.0), 1480 * push * push * math.sin(steep) / math.sin(1.0)
    return u * (G0 + 105) + o * (42 + out * t) + u * (up * t * (1 - t) - 62 * t)


def sprinklers(w):
    for k in range(8):
        u, f, s = place(k)
        n, turns, _, _ = HEADS[k]
        A, B, C = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
        w.part = "head"
        foot = u * (G0 - 4)
        for i in range(3):                                       # three legs, a post, a turning head
            a = math.tau * i / 3
            o = f * math.cos(a) + s * math.sin(a)
            for h in range(2):
                w.plate(foot + o * (58 - 26 * h) + u * (10 + 20 * h), np.cross(u, o), W.unit(o - u * 0.75), (12, 12, 31), B)
        for h in range(3):
            w.plate(foot + u * (46 + 21 * h), f, u, (19 - 2 * h, 19 - 2 * h, 20), W.BLUE if h == 1 else B)
        for i in range(10):
            a = math.tau * (i + 0.5) / 10
            o = f * math.cos(a) + s * math.sin(a)
            w.plate(foot + u * 109 + o * 21, o, np.cross(u, o), (22, 8, 12.6), C)
        w.plate(foot + u * 124, u, f, (26, 8, 26), B)
        for j in range(n):
            a = math.tau * j / n
            o = f * math.cos(a) + s * math.sin(a)
            v = W.unit(o + u * 0.45)
            w.plate(foot + u * 112 + o * 38, np.cross(v, np.cross(u, o)), v, (11, 11, 28), C)
        w.part = "jet"
        for j in range(n):
            pts = np.array([jet(k, j, t) for t in np.linspace(0.015, 1.12, 260)])
            keep = np.linalg.norm(pts, axis=1) > G0 + 2
            pts = pts[:int(np.argmin(keep)) if not keep.all() else len(pts)]
            L = W.resample(pts, 23)
            m = len(L) - 1
            for i in range(m):
                v = L[i + 1] - L[i]
                q = i / m
                p = (L[i] + L[i + 1]) / 2
                g = W.unit(np.cross(v, p))
                wide = 8 + 20 * q
                hue = A if q < 0.62 or i % 2 else W.BLUE          # whole at first, and then it breaks up
                w.plate(p, W.unit(np.cross(g, v)), v, (wide, 7, 21.5 - 6 * q), hue)
                if q > 0.28 and i % 2 == 0:
                    for z in (-1, 1):
                        e = 5.1 * i + 2 * z
                        c = p + g * z * (14 + 26 * q) + W.unit(np.cross(g, v)) * 11 * math.sin(e) - u * 9 * q
                        w.plate(c, g, W.unit(v), (6 + 4 * q, 6 + 4 * q, 13), W.BLUE if z > 0 else A)
                if q > 0.93:                                     # and lands
                    d = W.unit(p)
                    for z in range(4):
                        a = math.tau * z / 4 + i
                        o = W.tangent_pair(d)
                        o = o[0] * math.cos(a) + o[1] * math.sin(a)
                        w.plate(d * (G0 + 15) + o * 22, np.cross(d, o), W.unit(d + o * 0.6), (7, 5, 26), W.BLUE)


def person(w, base, u, f, tall, hue, trim, stride=0.3, reach=(0.2, 0.2)):
    """Somebody, standing at base and facing f. `reach` is how far forward each arm is held, in radians from hanging down."""
    s = np.cross(u, f)
    q = tall / 100.0
    P = lambda x, y, z: base + (s * x + f * y + u * z) * q
    w.plate(P(0, 0, 60), f, u, (23 * q, 12 * q, 27 * q), hue)
    w.plate(P(0, 0, 88), f, u, (13 * q, 13 * q, 15 * q), trim)
    for x, sign in ((6.5, 1), (-6.5, -1)):
        a = stride * sign
        v = u * math.cos(a) - f * math.sin(a)
        w.plate(P(x, 0, 45) - v * 22 * q, np.cross(v, s), v, (10 * q, 10 * q, 42 * q), trim)
    for x, a in ((17, reach[0]), (-17, reach[1])):
        v = -u * math.cos(a) + f * math.sin(a)
        w.plate(P(x, 0, 73) + v * 17 * q, np.cross(v, s), v, (8 * q, 8 * q, 33 * q), hue)
    return P


def people(w):
    faces = [W.unit(H @ np.array(v, float)) for v in ((1, 0, 0), (0, 0, 1), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, -1))]
    for k, u in enumerate(faces):
        a, b = W.tangent_pair(u)
        f = W.unit(a * math.cos(2.2 * k) + b * math.sin(2.2 * k))
        s = np.cross(u, f)
        base = u * (G0 - 5)
        A, B, C = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
        w.part = "person"
        if k == 0:                                               # the postman, with a bag held over his head and the post going everywhere
            lean = W.unit(u + f * 0.28)
            g = W.unit(f - lean * (f @ lean))
            P = person(w, base, lean, g, 205, W.TEAMS[2], W.TEAMS[1], 0.75, (2.6, 2.6))
            w.plate(P(0, 12, 120), lean, g, (62, 26, 50), W.TEAMS[1])
            w.plate(P(0, 0, 99), lean, g, (32, 9, 34), W.TEAMS[1])
            w.part = "post"
            for i in range(26):
                e = 2.4 * i
                r = 40 + 7.5 * i
                c = u * (G0 + 40 + 11 * i + 26 * math.sin(1.9 * i)) - f * (50 + 3 * i) + (f * math.cos(e) + s * math.sin(e)) * r * 0.75
                n = W.unit(u + (f * math.sin(e) + s * math.cos(2 * e)) * 0.8)
                t = W.tangent_pair(n)[0]
                w.plate(c, n, t, (24, 4, 36), W.BLUE if i % 3 else B)
                w.plate(c + n * 5 + t * 11, n, t, (7, 3, 7), W.TEAMS[2])
        elif k in (1, 3):                                        # small ones, on purpose
            for i in range(3):
                q = base + (f * (i - 1) * 95 + s * 34 * math.sin(2.0 * i)) + u * (-8 + 42 * (i % 2))
                g = W.unit(f + s * 0.3 * math.cos(2 * i))
                person(w, q, u, W.unit(g - u * (g @ u)), 108 - 10 * i, (A, B, C)[i], (C, A, B)[i], 0.9, (2.7, 2.5) if i != 1 else (1.3, 2.9))
        elif k == 2:                                             # a deckchair, abandoned, and its owner, not fast enough
            w.part = "person"
            for z in (-1, 1):
                for x, lean in ((-1, 0.62), (1, -0.62)):
                    v = W.unit(u + f * lean)
                    for h in range(2):
                        w.plate(base + s * 36 * z + v * (25 + 48 * h) - f * lean * 40, s, v, (8, 8, 46), W.TEAMS[1])
            for i in range(6):
                q = i / 5
                w.plate(base + f * (-62 + 104 * q) + u * (92 - 118 * q + 88 * q * q), W.unit(u + f * (0.9 - 1.2 * q)), s, (22, 5, 64), W.TEAMS[2] if i % 2 else W.BLUE)
            person(w, base + f * 135, W.unit(u + f * 0.35), W.unit(f - u * 0.35), 175, B, A, 0.95, (1.2, -0.9))
        elif k == 4:                                             # the cat, flat out
            c = base + u * 34
            for i in range(5):
                w.plate(c + f * (i - 2) * 25 + u * 9 * math.sin(math.pi * i / 4), W.unit(u + f * 0.3 * (2 - i) / 2), f, (29, 27 - 3 * abs(i - 2), 24), W.TEAMS[2] if i % 2 else W.TEAMS[1])
            h = c + f * 82 + u * 13
            w.plate(h, u, f, (28, 25, 27), W.TEAMS[2])
            for z in (-1, 1):
                w.plate(h + u * 18 + s * 9 * z, f, W.unit(u + s * 0.3 * z), (9, 5, 13), W.TEAMS[1])
                for x, lean in ((52, 1.5), (-50, -1.5)):
                    v = W.unit(-u + f * lean)
                    w.plate(c + f * x + s * 11 * z + v * 24, s, v, (9, 9, 40), W.TEAMS[2])
            for i in range(5):
                w.plate(c - f * (72 + 17 * i) + u * (10 + 15 * i), s, W.unit(f - u * 0.8), (17, 17, 21), W.TEAMS[1] if i % 2 else W.TEAMS[2])
        else:                                                    # the tap, and somebody who has decided it is not worth getting wet for
            w.part = "tap"
            for h in range(4):
                w.plate(base + u * (16 + 31 * h), f, u, (15, 15, 29), W.TEAMS[1])
            w.plate(base + u * 122 + f * 20, u, f, (17, 17, 44), W.TEAMS[1])
            w.plate(base + u * 102 + f * 42, f, u, (17, 17, 24), W.TEAMS[2])
            for i in range(4):
                e = math.tau * i / 4 + 0.4
                o = f * math.cos(e) + s * math.sin(e)
                w.plate(base + u * 146 + o * 14, u, o, (12, 9, 25), W.TEAMS[2])
            w.part = "person"
            person(w, base - f * 95 + s * 45, u, f, 185, A, C, 0.05, (0.9, 0.9))


def hose(w):
    """One hose to all of them, lying where it was dragged."""
    order = [0, 1, 3, 2, 6, 7, 5, 4]
    path = []
    for i, k in enumerate(order[:-1]):
        a, b = SPOTS[k], SPOTS[order[i + 1]]
        for t in np.linspace(0, 1, 40, endpoint=False):
            d = W.unit(a * (1 - t) + b * t)
            side = W.unit(np.cross(a, b))
            path.append(W.unit(d + side * 0.16 * math.sin(math.tau * 1.5 * t) * math.sin(math.pi * t)) * (G0 - 1))
    L = W.resample(np.array(path), 26)
    w.part = "hose"
    for i, (p, q) in enumerate(zip(L[:-1], L[1:])):
        w.plate((p + q) / 2, W.unit(p), q - p, (14, 11, 24.6), W.TEAMS[2] if i % 6 < 5 else W.TEAMS[1])


def ground(w):
    """Cut on Saturday, one way and then the other."""
    m = 40
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = max(3, round(math.tau * r / 46))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
            d = H[:, 1] * math.sin(lat) + o * math.cos(lat)
            g = H[:, 2] * math.cos(e) - H[:, 0] * math.sin(e)
            k = H[:, 1] * math.cos(lat) - o * math.sin(lat)
            stripe = (j // 4) % 2
            w.part = "grass"
            w.plate(d * (G0 - 18), W.unit(d + g * (0.17 if stripe else -0.17)), g, (33, 7, math.tau * r / n * 0.93), W.TEAMS[0] if stripe and (i + j) % 2 else W.BLUE)
            if (3 * i + 5 * j) % 31 == 0:
                w.sow(d * (G0 - 12), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    sprinklers(w)
    people(w)
    hose(w)
    ground(w)
    land.first(w, "head", "person", "post", "tap", "jet", "hose", "grass")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}


def by(d, away, turn, h, th, fov=82):
    a, b = W.tangent_pair(d)
    return look(d * (G0 + h) + (a * math.cos(turn) + b * math.sin(turn)) * away, d * (G0 + th), fov, d)


SHOTS = {
    "whole": {"azimuth": 32, "elevation": 26, "radius": 1000, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "spiral": by(SPOTS[2], 520, 1.0, 330, 190),
    "above": by(SPOTS[3], 150, 2.0, 600, 60, 88),
    "postman": by(W.unit(H[:, 0]), 330, 2.2, 190, 110),
    "through": by(SPOTS[0], 330, 4.0, 110, 230, 90),
    "splash": by(W.unit(H[:, 2]), 340, 0.6, 170, 90),
}
PARTS = {"nucleus": "Turbine", "membrane": "Veins", "cytoplasm": ("Rain", "streams"), "sky": "Barometer"}
FLORA = [
    {"species": "Foxglove", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.45},
    {"species": "Rose", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Time", 6), ("Dragonfly", "Charge", 5), ("Hare", "Mass", 3), ("Hummingbird", "Space", 5))]
HIVES = []
