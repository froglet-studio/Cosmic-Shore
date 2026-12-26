"""Somebody drew three lines in the sand and said, about there.

After that it was only a matter of blocks. There is one on its way up at this moment, there is always one on its way up, and the man at the back of the rope has
a grandson who will be at the back of the rope. It will be worth it, they say. You will be able to see it from the river.
"""
import math

import numpy as np

import land
import world as W

KEY = "pyramids"
SEED = 1487
NAME = "Twenty Years, Give or Take"
DESCRIPTION = "Pyramids are going up in the desert. One is finished with its point hanging just above it, one is half done with a ramp winding round the outside, and one is still only steps. Fly in at a doorway to the room in the middle, circle the great stone lion while its face is being carved, and follow the sledges home over the dunes."
ORIGIN = {
    "maker": "a builder that stacks the ground into a point and starts another",
    "today": "sand is only blown about here (Dunes, The Caravan Rests)",
    "needs": "square courses that stand on a round world",
}
H = W.frame([0.52, 0.63, 0.58], [0.82, -0.1, -0.56])
G0 = 456.0
SPOTS = [W.unit(H @ np.array(v, float)) for v in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0))]
UP = 34.0                                                        # how high a course is


def axes(k):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 0.35 + 0.9 * k
    f = a * math.cos(t) + b * math.sin(t)
    return d, f, np.cross(d, f)


def pyramid(w, k, half, inset, stop, smooth, ramp):
    """Courses of block, each one stepped back. `stop` is how much of it has been built, `smooth` how far down from the top the fine casing comes."""
    d, x, y = axes(k)
    c = d * (G0 - 78)
    rows = int(half / inset)
    built = round(rows * stop)
    hue, trim, cap = (W.TEAMS[(k + i) % 3] for i in range(3))
    slope = math.atan2(inset, UP)
    for j in range(built):
        r = half - inset * j
        h = UP * (j + 0.5)
        n = max(1, round(2 * r / 38))
        cased = j >= rows * (1 - smooth)
        for q in range(4):
            u, v = ((x, y), (y, -x), (-x, -y), (-y, x))[q]
            for i in range(n):
                z = -r + 2 * r * (i + 0.5) / n
                p = c + u * r + v * z + d * h
                if np.linalg.norm(p) < G0 - 6 or np.linalg.norm(p) > 1150:
                    continue
                if q == 0 and abs(z) < 38 and 3 <= j <= 5:       # the way in
                    continue
                w.part = "casing" if cased else "block"
                if cased:
                    m = W.unit(u * math.cos(slope) + d * math.sin(slope))
                    w.plate(p - u * inset / 2, m, v, (math.hypot(UP, inset) * 0.95, 6, 2 * (r - inset / 2) / n * 0.96), trim)
                else:
                    w.plate(p, u, v, (UP * 0.93, 9, 2 * r / n * 0.94), hue if (i * 3 + j * 5) % 11 else W.BLUE)
                    if inset > 16:
                        w.part = "tread"
                        w.plate(p + d * UP * 0.5 - u * inset * 0.52, d, v, (inset * 0.82, 5, 2 * r / n * 0.90), W.BLUE)
    r = half - inset * built
    if stop < 1:                                                 # the floor they are working on, with the next blocks waiting on it
        n = max(1, round(2 * r / 42))
        w.part = "tread"
        for i in range(n):
            for m in range(n):
                p = c + x * (-r + 2 * r * (i + 0.5) / n) + y * (-r + 2 * r * (m + 0.5) / n) + d * (UP * built + 3)
                if abs(i - (n - 1) / 2) < 0.9 and abs(m - (n - 1) / 2) < 0.9:
                    continue                                     # a shaft left down the middle
                w.plate(p, d, x, (2 * r / n * 0.93, 5, 2 * r / n * 0.93), W.BLUE)
                if (i * 5 + m * 3) % 7 == 0:
                    w.part = "load"
                    w.plate(p + d * 22, y, x, (30, 30, 34), cap)
                    w.part = "tread"
    else:                                                        # the point, still hanging from nothing
        top = c + d * (UP * built + 26)
        w.part = "point"
        for j in range(3):
            r = 34 - 11 * j
            for q in range(4):
                u, v = ((x, y), (y, -x), (-x, -y), (-y, x))[q]
                w.plate(top + u * r * 0.8 + d * (18 * j), W.unit(u + d * 0.6), v, (20, 6, 2 * r * 0.86), cap)
    w.part = "door"
    for s in (1, -1):
        w.plate(c + x * (half - 3.6 * inset + 10) + y * 46 * s + d * UP * 4.5, x, d, (13, 16, UP * 2.9), cap)
    w.plate(c + x * (half - 4 * inset + 14) + d * (UP * 6 + 9), x, y, (16, 18, 112), cap)
    if ramp:                                                     # it goes round the outside and always turns the same way
        w.part = "ramp"
        j = 0.0
        for q in range(9):
            u, v = ((x, y), (y, -x), (-x, -y), (-y, x))[q % 4]
            for i in range(12):
                r = half - inset * j / UP
                z = -r - 22 + (2 * r + 44) * (i + 0.5) / 12
                h = j + 6
                if h > UP * built + 4:
                    break
                p = c + u * (r + 24) + v * z + d * h
                if np.linalg.norm(p) > G0 + 2:
                    w.plate(p, d, v, (36, 6, (2 * r + 44) / 12 * 0.95), trim)
                    if i % 3 == 1:
                        w.plate(p + u * 19 + d * 9, u, v, (13, 5, 24), W.BLUE)
                    if (q * 12 + i) % 9 == 4:
                        sledge(w, p + d * 6, d, v, cap, 4)
                j += 3.7
    # the room in the middle, and what is in it
    w.part = "room"
    m = c + d * UP * 4.4
    for q in range(4):
        u, v = ((x, y), (y, -x), (-x, -y), (-y, x))[q]
        for s in (1, -1):
            w.plate(m + u * 62 + v * 62 * s, W.unit(u + v * s), d, (18, 18, 92), trim)
    w.plate(m - d * 28, d, x, (34, 26, 76), cap)


def sledge(w, p, d, g, hue, crew):
    """A block, two runners, and a rope with people at every knot."""
    s = np.cross(d, g)
    was = w.part
    w.part = "load"
    w.plate(p + d * 19, s, g, (21, 22, 30), hue)
    for z in (1, -1):
        w.plate(p + s * z * 10 + d * 4, s, g, (6, 5, 40), W.BLUE)
    w.plate(p + g * (34 + 7 * crew) + d * 14, d, g, (3.5, 3.5, 14 * crew), W.BLUE)
    for i in range(crew):
        q = p + g * (40 + 15 * i) + s * (6 if i % 2 else -6)
        w.plate(q + d * 11, s, W.unit(d + g * 0.4), (6, 6, 19), hue)
    w.part = was


def loft(w, rows, hue):
    n = len(rows[0])
    for i in range(len(rows) - 1):
        for j in range(n):
            a, b, c, d = rows[i][j], rows[i][(j + 1) % n], rows[i + 1][j], rows[i + 1][(j + 1) % n]
            along, across = (c + d - a - b) / 2, (b + d - a - c) / 2
            L, B = np.linalg.norm(along), np.linalg.norm(across)
            p = (a + b + c + d) / 4
            if L < 5 or B < 4 or np.linalg.norm(p) < G0 - 14:
                continue
            w.plate(p, W.unit(np.cross(across, along)), along / L, (B * 0.92, 6, L * 0.93), hue(i, j))


def lion(w, k):
    """Paws out in front, a king's face, a striped cloth over his ears, and scaffolding, because they have only got as far as the nose."""
    d, f, s = axes(k)
    c = d * (G0 - 10)
    at = lambda x, y, h: c + f * x + s * y + d * h
    hide, cloth, trim = (W.TEAMS[(k + i) % 3] for i in range(3))
    w.part = "lion"

    def tube(sections, n, hue, y0=0.0):
        rows = []
        for x, h, wide, tall in sections:
            row = []
            for j in range(n):
                e = math.tau * j / n
                u, v = math.cos(e), math.sin(e)
                row.append(at(x, y0 + wide * math.copysign(abs(u) ** 0.7, u), h + tall * math.copysign(abs(v) ** 0.7, v)))
            rows.append(row)
        loft(w, rows, hue)
    tube(((-206, 52, 34, 30), (-196, 60, 66, 58), (-160, 66, 82, 70), (-110, 62, 74, 64), (-55, 66, 70, 66), (0, 78, 74, 80), (42, 90, 72, 92), (76, 92, 58, 80)), 20,
         lambda i, j: W.BLUE if (j in (4, 5)) else hide)
    for z in (1, -1):
        tube(((52, 20, 24, 20), (96, 20, 25, 20), (140, 19, 25, 19), (184, 19, 26, 19), (214, 18, 29, 21), (238, 15, 25, 16)), 10, lambda i, j: trim if i == 4 else hide, 47 * z)
        tube(((-190, 26, 22, 24), (-150, 30, 30, 30), (-104, 24, 26, 24), (-62, 16, 22, 16)), 10, lambda i, j: hide, 86 * z)
    P = [at(-204 + 60 * math.sin(t), 40 + 78 * math.sin(0.62 * t), 40 + 14 * t) for t in np.linspace(0, 3.6, 40)]
    P = W.resample(np.array(P), 22)
    for i in range(len(P) - 1):
        w.plate((P[i] + P[i + 1]) / 2, d, W.unit(P[i + 1] - P[i]), (13, 13, 20), trim if i > len(P) - 4 else hide)
    head = at(70, 0, 224)
    for n in W.fibonacci(120):
        q = W.unit(f * n[0] + s * n[2] + d * n[1])
        if q @ f < -0.15:
            continue
        w.plate(head + f * 48 * (q @ f) + s * 44 * (q @ s) + d * 56 * (q @ d), q, W.tangent_pair(q)[0], (18, 6, 18.5), hide)
    w.part = "face"
    for z in (1, -1):
        w.plate(head + W.unit(f + s * 0.42 * z + d * 0.14) * 54, W.unit(f + s * 0.42 * z), W.unit(s * z - d * 0.12), (9, 6, 25), W.BLUE)
        w.plate(head + W.unit(f + s * 0.42 * z + d * 0.40) * 57, W.unit(f + s * 0.42 * z + d * 0.3), W.unit(s * z - d * 0.2), (5, 5, 29), trim)
    for i in range(3):
        w.plate(head + f * (53 + 3 * i) + d * (10 - 11 * i), s, d, (9 + 3 * i, 8 + 2 * i, 10), hide)
    w.plate(head + f * 50 - d * 31, f, s, (7, 7, 29), trim)
    for i in range(4):
        w.plate(head + f * 47 - d * (66 + 15 * i), f, d, (15 - 2 * i, 13, 14), trim)
    w.part = "cloth"                                             # stripes, out past the ears and down on to the chest
    for i in range(15):
        e = math.pi * (i / 14)
        o = s * math.cos(e) + d * math.sin(e)
        for j in range(3):
            w.plate(head - f * (6 + 26 * j) + o * (63 + 2 * j) + d * 6, o, f, (14, 6, 24.5), cloth if i % 2 else W.BLUE)
    for z in (1, -1):
        for i in range(7):
            for j in range(3):
                w.plate(head + s * z * (62 + 13 * j - 4.5 * i * (j == 2)) + f * 4 - d * (6 + 15 * i), W.unit(f + s * 0.35 * z), s, (13.5, 7, 12.2), cloth if i % 2 else W.BLUE)
    w.part = "scaffold"
    for z in (1, -1):
        for x in (130, 176):
            for h in range(6):
                w.plate(at(x, 100 * z, 26 + 50 * h), f, d, (6, 6, 47), W.BLUE)
        for h in (118, 218, 268):
            w.plate(at(153, 100 * z, h), d, f, (6, 6, 42), trim)
    for h in (118,):
        for i in range(4):
            w.plate(at(153, -75 + 50 * i, h + 5), d, s, (42, 5, 47), trim)


def obelisk(w, d, k, tall, lean=0.0):
    a, b = W.tangent_pair(d)
    t = 0.8 * k
    x = a * math.cos(t) + b * math.sin(t)
    y = np.cross(d, x)
    u = W.unit(d * math.cos(lean) + x * math.sin(lean))
    x = np.cross(y, u)
    c = d * (G0 - 6)
    hue, trim, cap = (W.TEAMS[(k + i) % 3] for i in range(3))
    w.part = "obelisk"
    for i, (r, h) in enumerate(((44, 8), (35, 24))):
        for q in range(4):
            p, v = ((x, y), (y, -x), (-x, -y), (-y, x))[q]
            if not lean:
                w.plate(c + p * r + d * h, p, v, (15, 8, 2 * r * 0.92), trim)
    n = round(tall / 38)
    for i in range(n):
        r = 25 - 9.5 * i / n
        for q in range(4):
            p, v = ((x, y), (y, -x), (-x, -y), (-y, x))[q]
            w.plate(c + u * (34 + tall * (i + 0.5) / n) + p * r, p, u, (2 * r * 0.88, 6, tall / n * 0.95), hue)
            if i % 2 == 0 and q % 2 == 0:                        # a sign cut in every other stone
                m = c + u * (34 + tall * (i + 0.5) / n) + p * (r + 5)
                w.plate(m + u * 6, p, W.unit(v + u * (0.5 if i % 4 else 0)), (5, 4, 17), W.BLUE)
                w.plate(m - u * 7, p, u, (5, 4, 13), W.BLUE)
    top = c + u * (34 + tall)
    for q in range(4):
        p, v = ((x, y), (y, -x), (-x, -y), (-y, x))[q]
        w.plate(top + p * 8 + u * 14, W.unit(p + u * 0.55), u, (20, 5, 30), cap)
    if lean:                                                     # four ropes and a great many people
        w.part = "rope"
        for i in range(4):
            e = -0.6 + 0.4 * i
            o = W.unit(-x * math.cos(e) + y * math.sin(e))
            o = W.unit(o - d * (o @ d))
            g = W.unit(d * math.cos(0.62) + o * math.sin(0.62)) * (G0 + 14)
            p0 = c + u * (tall * 0.86)
            m = round(np.linalg.norm(g - p0) / 36)
            for j in range(m):
                t = (j + 0.5) / m
                w.plate(p0 + (g - p0) * t - d * 30 * math.sin(math.pi * t), y, W.unit(g - p0), (4, 4, 33), W.BLUE)
                if t > 0.72:
                    w.plate(p0 + (g - p0) * t - d * 30 * math.sin(math.pi * t) - d * 9, y, d, (8, 8, 20), trim)


CORNERS = [W.unit(H @ np.array(v, float)) for v in ((1, 1, 1), (1, 1, -1), (1, -1, 1), (1, -1, -1), (-1, 1, 1), (-1, 1, -1), (-1, -1, 1), (-1, -1, -1))]


def ground(w):
    """Dunes with one long wind over them, and a hard road from quarry to quarry."""
    A = H[:, 1]
    roads = [(SPOTS[0], SPOTS[2]), (SPOTS[2], SPOTS[1]), (SPOTS[1], SPOTS[3]), (SPOTS[3], SPOTS[0])]
    for i, d in enumerate(W.fibonacci(2100) @ H.T):
        lat = math.asin(max(-1, min(1, d @ A)))
        e = math.atan2(d @ H[:, 2], d @ H[:, 0])
        t = np.cross(A, d)
        t = W.unit(t) if np.linalg.norm(t) > 1e-6 else H[:, 0]
        n = np.cross(d, t)
        wave = lat * 15 + 0.9 * math.sin(3 * e) + 0.4 * math.sin(7 * e + 1)
        crest = math.sin(wave)
        road = abs(lat) * G0 < 24
        w.part = "road" if road else "dune"
        if road:
            w.plate(d * (G0 - 12), d, t, (25, 5, 30), W.BLUE)
        else:
            w.plate(d * (G0 - 14 + 9 * crest), W.unit(d - n * 0.36 * math.cos(wave)), t, (26, 5, 30), W.TEAMS[2] if crest > 0.72 else W.BLUE)
        if i % 41 == 0 and not road:
            w.sow(d * (G0 - 4), d, (W.BED, W.CLIMB, W.LEDGE)[(i // 41) % 3])
    w.part = "road"
    for q, (a, b) in enumerate(roads):
        for j in (0.44, 0.56) if q % 2 else (0.5,):
            d = W.unit(a * (1 - j) + b * j)
            sledge(w, d * (G0 - 4), d, W.unit(b - a), W.TEAMS[q % 3], 6)


def build(w):
    pyramid(w, 0, 236, 22.0, 1.0, 0.45, False)
    pyramid(w, 1, 240, 20.0, 0.55, 0.0, True)
    pyramid(w, 2, 216, 27.0, 1.0, 0.0, False)
    pyramid(w, 3, 222, 23.0, 0.30, 0.0, True)
    lion(w, 4)
    obelisk(w, SPOTS[5], 5, 440, 0.62)
    for k, d in enumerate(CORNERS):
        obelisk(w, d, k, 300 + 36 * (k % 3))
    ground(w)
    land.first(w, "face", "point", "cloth", "load", "door", "casing", "ramp", "scaffold", "lion", "obelisk", "rope", "block", "tread", "room", "road", "dune")


def by(k, u, v, h, tu=0, tv=0, th=160, fov=82):
    d, x, y = axes(k)
    c = d * G0
    return {"pos": (c + x * u + y * v + d * h).tolist(), "target": (c + x * tu + y * tv + d * th).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "finished": by(0, 470, 260, 260),
    "ramp": by(1, 380, 330, 330, 0, 0, 90),
    "lion": by(4, 470, 170, 270, 40, 0, 150, 78),
    "raise": by(5, -330, 420, 330, 60, 0, 170),
    "steps": by(2, 330, -360, 330, 0, 0, 120),
}
PARTS = {"nucleus": "DesertRose", "membrane": "Contours", "cytoplasm": ("Grain", "streams"), "sky": "Pencil"}
FLORA = [
    {"species": "Allium", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "AirPlant", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Jerboa", "Time", 5), ("Beetle", "Mass", 5), ("Ram", "Charge", 3), ("Crane", "Space", 4))]
HIVES = []
