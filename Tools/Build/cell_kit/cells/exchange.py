"""Every one of these cords is two people.

One of them is laughing. One of them has not said anything for a while and neither has the other, and that is costing them money. Pull any plug and somewhere
two strangers will say hello, hello, are you there.
"""
import math

import numpy as np

import land
import world as W

KEY = "exchange"
SEED = 1453
NAME = "Hold the Line, Please"
DESCRIPTION = "The whole world is a telephone switchboard, row on row of round sockets, and long cords leap from one side of it to the other with a plug at each end. Four great telephones with dials stand among them, their handsets off the hook. Ride a cord right over the top to see who is on the other end."
ORIGIN = {
    "maker": "a listener that joins any two places that call",
    "today": "wires here run from pole to pole beside each other (The Main Line)",
    "needs": "a line that leaves the ground at one spot and comes down at any other",
}
H = W.frame([0.48, 0.60, 0.64], [0.85, 0.0, -0.55])
G0 = 456.0
UP = H[:, 1]
PHONES = [W.unit(H @ np.array(v, float)) for v in ((1, 0.55, 0.5), (-0.9, 0.5, 0.75), (0.15, -0.6, 1.0), (0.1, 0.35, -1))]
ROWS = [math.radians(-72 + 12.0 * i) for i in range(13)]


def jack(row, col):
    q = ROWS[row]
    n = max(1, round(math.tau * G0 * math.cos(q) / 96))
    e = math.tau * (col + 0.5 * (row % 2)) / n
    d = UP * math.sin(q) + (H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)) * math.cos(q)
    return d, n


JACKS = []
for _r in range(13):
    for _c in range(jack(_r, 0)[1]):
        _d = jack(_r, _c)[0]
        if max(_d @ p for p in PHONES) < math.cos(228 / G0):
            JACKS.append((_d, _r))


def strand(w, P, team, wide, thick, size, up=None):
    P = W.resample(np.array(P), size)
    for i in range(len(P) - 1):
        g = P[i + 1] - P[i]
        L = np.linalg.norm(g)
        g = g / L
        m = (P[i] + P[i + 1]) / 2
        n = W.unit(m) if up is None else up
        n = W.unit(n - g * (n @ g))
        w.plate(m, n, g, (wide, thick, L * 0.94), team(i) if callable(team) else team)


def pairs():
    """Which two sockets each cord joins: far apart, and no socket twice."""
    rng = np.random.default_rng(SEED)
    left = list(range(len(JACKS)))
    out = []
    for want in (2.6, 1.9, 2.3, 1.5, 2.0, 1.3, 2.5, 1.7, 1.1, 2.2, 1.4, 1.8, 1.2, 1.6):
        best = None
        for _ in range(500):
            i, j = rng.choice(left, 2, replace=False)
            a, b = JACKS[i][0], JACKS[j][0]
            ang = math.acos(max(-1, min(1, a @ b)))
            crowd = max((max(a @ JACKS[u][0], a @ JACKS[v][0], b @ JACKS[u][0], b @ JACKS[v][0]) for u, v in out), default=0)
            s = abs(ang - want) + max(0, crowd - 0.86) * 12
            if best is None or s < best[0]:
                best = (s, i, j)
        out.append(best[1:])
        left = [x for x in left if x not in best[1:]]
    return out


CORDS = pairs()


def cord_path(k):
    i, j = CORDS[k]
    a, b = JACKS[i][0], JACKS[j][0]
    ang = math.acos(max(-1, min(1, a @ b)))
    high = 150 + 185 * ang + 24 * (k % 5)
    P = [a * (G0 + h) for h in np.linspace(96, 150, 4)]
    side = W.unit(np.cross(a, b))
    for t in np.linspace(0, 1, 120):
        q = (a * math.sin((1 - t) * ang) + b * math.sin(t * ang)) / math.sin(ang)
        q = W.unit(q + side * 0.16 * math.sin(math.tau * t) * (1 if k % 2 else -1))
        P.append(q * (G0 + 158 + (min(high, 660) - 158) * math.sin(math.pi * t) ** 0.62))
    P += [b * (G0 + h) for h in np.linspace(150, 96, 4)]
    return P


def cords(w):
    for k in range(len(CORDS)):
        hue = W.TEAMS[k % 3]
        w.part = "cord"
        P = W.resample(np.array(cord_path(k)), 24)
        for i in range(len(P) - 1):                              # four strips round a square, a quarter turned as they go, like plaited cloth
            g = P[i + 1] - P[i]
            L = np.linalg.norm(g)
            g = g / L
            m = (P[i] + P[i + 1]) / 2
            x = W.unit(np.cross(g, H[:, 0] if abs(g @ H[:, 0]) < 0.8 else H[:, 2]))
            y = np.cross(g, x)
            e = 0.38 * i
            u = x * math.cos(e) + y * math.sin(e)
            w.plate(m, u, g, (17, 11, L * 0.93), W.BLUE if i % 6 == 5 else hue)
        for q in CORDS[k]:
            plug(w, JACKS[q][0], W.TEAMS[(k + 1) % 3], hue)


def plug(w, d, hue, tail):
    a, b = W.tangent_pair(d)
    w.part = "plug"
    for h0, h1, r, n, c in ((4, 34, 11, 6, W.BLUE), (38, 48, 23, 9, tail), (52, 92, 18, 8, hue)):
        for i in range(n):
            e = math.tau * i / n
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(d * (G0 + (h0 + h1) / 2) + o * r, o, d, (math.tau * r / n * 0.92, 5, (h1 - h0) * 0.95), c)


def loft(w, rows, hue):
    n = len(rows[0])
    for i in range(len(rows) - 1):
        for j in range(n):
            a, b, c, d = rows[i][j], rows[i][(j + 1) % n], rows[i + 1][j], rows[i + 1][(j + 1) % n]
            along, across = (c + d - a - b) / 2, (b + d - a - c) / 2
            L, B = np.linalg.norm(along), np.linalg.norm(across)
            if L < 5 or B < 3:
                continue
            w.plate((a + b + c + d) / 4, W.unit(np.cross(across, along)), along / L, (B * 0.93, 5, L * 0.93), hue(i, j))


def phone(w, k):
    d = PHONES[k]
    a, b = W.tangent_pair(d)
    t = 0.9 + 1.5 * k
    f = a * math.cos(t) + b * math.sin(t)                        # the way it faces
    s = np.cross(d, f)
    c = d * (G0 - 4)
    team = [W.TEAMS[(k + i) % 3] for i in range(3)]
    at = lambda x, y, h: c + f * x + s * y + d * h
    w.part = "dial"
    face = W.unit(f * 0.80 + d * 0.60)
    m = at(118, 0, 98)
    u, v = s, np.cross(face, s)
    for i in range(24):                                          # the plate behind the holes
        e = math.tau * i / 24
        o = u * math.cos(e) + v * math.sin(e)
        w.plate(m + o * 88, face, o, (22, 9, 16), team[1])
    for i in range(10):                                          # ten holes, and the gap where the finger stop is
        e = -0.55 + (math.tau - 1.15) * i / 10
        o = u * math.cos(e) + v * math.sin(e)
        for j in range(8):
            q = math.tau * j / 8
            z = u * math.cos(q) + v * math.sin(q)
            w.plate(m + o * 59 + z * 14 + face * 6, z, np.cross(face, z), (9, 4, 10.5), team[2])
    w.plate(m + W.unit(u * math.cos(-1.0) + v * math.sin(-1.0)) * 64 + face * 12, face, W.unit(u * math.cos(-1.0) + v * math.sin(-1.0)), (9, 5, 44), W.BLUE)
    for i in range(12):
        e = math.tau * i / 12
        o = u * math.cos(e) + v * math.sin(e)
        w.plate(m + o * 24 + face * 5, face, o, (11.5, 6, 26), W.BLUE)
    w.part = "phone"
    rows = []
    for h, rx, ry, x0 in ((0, 150, 142, 0), (22, 150, 142, 0), (44, 134, 128, -6), (80, 104, 112, -22), (118, 78, 96, -36), (150, 60, 86, -44), (176, 54, 80, -46)):
        row = []
        for j in range(28):
            e = math.tau * j / 28
            x, y = math.cos(e), math.sin(e)
            row.append(at(x0 + rx * math.copysign(abs(x) ** 0.62, x), ry * math.copysign(abs(y) ** 0.62, y), h))
        rows.append(row)
    loft(w, rows, lambda i, j: team[1] if i == 0 else team[0])
    for i in range(-1, 2):
        w.plate(at(-46, 48 * i, 178), d, s, (92, 6, 45), team[0])
    w.part = "cradle"
    for y in (1, -1):
        for x in (1, -1):
            w.plate(at(-46 + 30 * x, 66 * y, 204), s, W.unit(d + f * 0.25 * x), (15, 12, 48), team[1])
            w.plate(at(-46 + 40 * x, 66 * y, 236), s, W.unit(d + f * 0.7 * x), (13, 11, 22), team[1])
    # the handset has been lifted off and is hanging over it
    w.part = "handset"
    hc = at(-60, -10, 372)
    ax = W.unit(s + d * (0.42 if k % 2 else -0.42) + f * 0.2)
    dn = W.unit(-d - ax * (-d @ ax))
    sd = np.cross(ax, dn)
    pts = [hc + ax * x - dn * (46 * (1 - (x / 150) ** 2)) for x in np.linspace(-138, 138, 50)]
    P = W.resample(np.array(pts), 24)
    for i in range(len(P) - 1):
        g = W.unit(P[i + 1] - P[i])
        n = W.unit(np.cross(sd, g))
        for z in range(6):
            e = math.tau * z / 6
            o = sd * math.cos(e) + n * math.sin(e)
            w.plate((P[i] + P[i + 1]) / 2 + o * 17, o, g, (18.5, 5, 22.5), team[2])
    for z in (1, -1):
        e0 = hc + ax * 140 * z
        for r, h in ((36, 2), (40, 24), (40, 44)):
            for i in range(12):
                e = math.tau * i / 12
                o = ax * math.cos(e) + sd * math.sin(e)
                w.plate(e0 + dn * h + o * r, o, dn, (math.tau * r / 12 * 0.92, 5, 19), team[1] if h == 44 else team[2])
        for i in range(6):
            e = math.tau * i / 6
            o = ax * math.cos(e) + sd * math.sin(e)
            w.plate(e0 + dn * 48 + o * 18, dn, o, (13, 4, 28), W.BLUE)
            w.plate(e0 - dn * 9 + o * 17, dn, o, (17, 5, 30), team[2])
    # a curly cord back to the box
    w.part = "curl"
    p0, p1 = hc + ax * 186 + dn * 20, at(-150, 118, 30)
    line = [p0 * (1 - t) + p1 * t + ax * 120 * math.sin(math.pi * t) - d * 60 * math.sin(math.pi * t) for t in np.linspace(0, 1, 900)]
    curl = []
    for i in range(1, 899):
        g = W.unit(line[i + 1] - line[i - 1])
        x = W.unit(np.cross(g, f))
        y = np.cross(g, x)
        e = math.tau * 11 * i / 900
        curl.append(line[i] + (x * math.cos(e) + y * math.sin(e)) * 27)
    strand(w, curl, lambda i: team[0], 8, 8, 17, up=f)


def lost(w):
    """Things people said, on their way: dot and dash, running along above the cords."""
    for k in range(0, len(CORDS), 2):
        P = W.resample(np.array(cord_path(k)), 30)
        i = 9 + k
        w.part = "word"
        while i < len(P) - 9:
            g = W.unit(P[i + 1] - P[i])
            u = W.unit(P[i])
            u = W.unit(u - g * (u @ g))
            long = (i * 7 + k) % 3 == 0
            w.plate(P[i] + u * 46, u, g, (13, 13, 44 if long else 13), W.TEAMS[(k + 2) % 3])
            i += 2 if long else 1


def ground(w):
    tree = np.array([d for d, _ in JACKS])
    w.part = "socket"
    used = {q for pair in CORDS for q in pair}
    for n, (d, r) in enumerate(JACKS):
        a, b = W.tangent_pair(d)
        for i in range(10):
            e = math.tau * i / 10
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(d * (G0 - 5) + o * 29, W.unit(o * 0.6 + d), np.cross(d, o), (9, 6, 17), W.TEAMS[(r // 2) % 3] if n not in used else W.BLUE)
    w.part = "board"
    for i, d in enumerate(W.fibonacci(2100) @ H.T):
        near = math.acos(min(1, float(np.max(tree @ d)))) * G0
        t = np.cross(UP, d)
        t = W.unit(t) if np.linalg.norm(t) > 1e-6 else H[:, 0]
        if near < 38 and near > 16:
            continue
        w.plate(d * (G0 - (26 if near <= 16 else 15)), d, t, (26, 5, 29), W.BLUE if near > 16 else W.TEAMS[1])
        if i % 41 == 0 and near > 44:
            w.sow(d * (G0 - 10), d, (W.CLIMB, W.LEDGE, W.BED)[(i // 41) % 3])


def build(w):
    cords(w)
    for k in range(4):
        phone(w, k)
    lost(w)
    ground(w)
    land.first(w, "dial", "handset", "cradle", "plug", "curl", "phone", "cord", "word", "socket", "board")


def look(p, t, fov=82):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": W.unit(p).tolist()}


def by(k, x, y, h, tx=0, ty=0, th=170, fov=82):
    d = PHONES[k]
    a, b = W.tangent_pair(d)
    t = 0.9 + 1.5 * k
    f = a * math.cos(t) + b * math.sin(t)
    s = np.cross(d, f)
    c = d * G0
    return look(c + f * x + s * y + d * h, c + f * tx + s * ty + d * th, fov)


_p = cord_path(0)
SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "phone": by(0, 430, 200, 330),
    "other": by(1, 400, -230, 260),
    "ride": look(_p[45] + W.unit(_p[45]) * 40, _p[75], 90),
    "plugs": look(JACKS[CORDS[2][0]][0] * 640 + UP * 150 + H[:, 2] * 60, JACKS[CORDS[2][0]][0] * 540, 88),
    "handset": by(2, 200, 330, 470, -60, -10, 330),
}
PARTS = {"nucleus": "Bronchi", "membrane": "Tendrils", "cytoplasm": ("Splinter", "streams"), "sky": "Circuitboard"}
FLORA = [
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Time", 6), ("Firefly", "Charge", 6), ("Hummingbird", "Space", 4), ("Beetle", "Mass", 4))]
HIVES = []
