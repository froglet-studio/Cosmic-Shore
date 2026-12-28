"""The ice writes down everything you do.

It writes the edge you were on and the one you should have been on. Go round a circle twice and it will show you, to the width of a blade, that you are not as
good as you thought. Then somebody comes out with a brush and it forgives the lot.
"""
import math

import numpy as np

import land
import world as W

KEY = "rink"
SEED = 1451
NAME = "Lean and Hold It"
DESCRIPTION = "Skates as big as houses are cutting figures into a world of ice, each one leaning into its curve and throwing up a fan of shavings. Two have jumped, and the turns they made in the air are still hanging there to fly through. Strings of lanterns run from pole to pole overhead."
ORIGIN = {
    "maker": "a drifter with one sharp edge that never lifts it",
    "today": "ice stands still here and is only walked round (Icefall, Icebergs)",
    "needs": "a line cut in the ground that belongs to the thing at the end of it",
}
H = W.frame([0.55, 0.62, 0.56], [0.8, -0.1, -0.6])
G0 = 456.0
SPOTS = [W.unit(H @ np.array(v, float)) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
# how high, how far to the toe, how far to the heel, how wide: the outline of a boot
BOOT = ((56, 128, -84, 34), (76, 140, -88, 42), (98, 134, -86, 45), (117, 112, -82, 45), (131, 86, -79, 43), (146, 62, -77, 41),
        (168, 44, -75, 38), (195, 35, -76, 38), (224, 34, -81, 41), (252, 40, -88, 46), (276, 46, -94, 50))


def loft(w, rows, hue):
    """Skin over a stack of closed outlines."""
    n = len(rows[0])
    for i in range(len(rows) - 1):
        for j in range(n):
            a, b, c, d = rows[i][j], rows[i][(j + 1) % n], rows[i + 1][j], rows[i + 1][(j + 1) % n]
            along, across = (c + d - a - b) / 2, (b + d - a - c) / 2
            L, B = np.linalg.norm(along), np.linalg.norm(across)
            if L < 7 or B < 3:
                continue
            w.plate((a + b + c + d) / 4, W.unit(np.cross(across, along)), along / L, (B * 0.93, 5, L * 0.93), hue(i, j))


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
    return P


def on_ice(k, u, v):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    r = math.hypot(u, v)
    o = (a * u + b * v) / max(r, 1e-9)
    return d * math.cos(r / G0) + o * math.sin(r / G0)


def figure(k, t):
    """Three set figures: a figure of eight, a ring of loops, and a rose."""
    kind = k % 3
    if kind == 0:
        s = 1 if t < 0.5 else -1
        e = math.tau * 2 * t
        return s * 118 * (1 - math.cos(e)), 118 * math.sin(e)
    if kind == 1:
        e = math.tau * t
        return 178 * math.cos(e) + 66 * math.cos(6 * e), 178 * math.sin(e) - 66 * math.sin(6 * e)
    e = math.tau * t
    r = 236 * abs(math.cos(2.5 * e)) + 10
    return r * math.cos(e), r * math.sin(e)


def skate(w, c, up, g, lean, team, size=1.0, shavings=True):
    """Boot, laces, and a blade with a curl at the toe and teeth under it. `lean` tips it over sideways."""
    s = np.cross(up, g)
    d = W.unit(up * math.cos(lean) + s * math.sin(lean))
    s = np.cross(d, g)
    at = lambda h, x, y: c + (d * h + g * x + s * y) * size
    n = 22
    rows = []
    for h, front, back, half in BOOT:
        mid, reach = (front + back) / 2, (front - back) / 2
        row = []
        for j in range(n):
            e = math.tau * j / n
            x, y = math.cos(e), math.sin(e)
            row.append(at(h, mid + reach * math.copysign(abs(x) ** 0.8, x), half * math.copysign(abs(y) ** 0.8, y)))
        rows.append(row)
    w.part = "lace"
    for i in range(6):                                           # crossed over up the front
        h = 122 + 24 * i
        x = float(np.interp(h, [r[0] for r in BOOT], [r[1] for r in BOOT])) + 12
        for z in (1, -1):
            a, b = at(h, x, -21 * z), at(h + 22, x - (16 if i < 2 else 3), 21 * z)
            w.plate((a + b) / 2 + (g * (3 * z)) * size, g, W.unit(b - a), (7 * size, 4, np.linalg.norm(b - a) * 0.94), team[2])
    for z in (1, -1):                                            # and a bow
        for f in (0.35, -0.5):
            q = W.unit(s * z + d * f)
            w.plate(at(262, 62, 0) + q * 28 * size, g, q, (11 * size, 5, 40 * size), team[2])
    w.part = "blade"
    for i in range(9):
        w.plate(at(9, -104 + 27 * i, 0), s, g, (17 * size, 5 * size, 26 * size), W.BLUE)
    for i in range(6):                                           # the curl
        e = -math.pi / 2 + 0.42 * i
        o = g * math.cos(e) + d * math.sin(e)
        w.plate(at(34, 130, 0) + o * 26 * size, s, W.unit(np.cross(s, o)), (13 * size, 5 * size, 11 * size), W.BLUE)
    for x, wide in ((-66, 40), (8, 26), (84, 44)):
        for z in (1, -1):
            w.plate(at(36, x + z * wide * 0.32, 0), s, W.unit(d + g * (0.35 * z)), (11 * size, 7 * size, 33 * size), team[1])
    w.part = "boot"
    loft(w, rows, lambda i, j: team[1] if i in (0, 9) else team[0])
    if shavings:
        w.part = "shavings"
        for i in range(9):                                       # thrown up behind and to the outside
            f = i / 8
            q = W.unit(-g * (1.0 - 0.5 * f) - s * math.copysign(0.25 + 1.0 * f, lean))
            pts = [c - g * (92 * size) + q * (18 + 190 * t) + up * (6 + 245 * t - 210 * t * t) for t in np.linspace(0, 1, 16)]
            strand(w, pts, W.BLUE if i % 2 else team[2], 11 - 0.4 * i, 4, 25, up=W.unit(np.cross(q, up) + up * 0.4))


def skaters(w):
    for k in range(6):
        team = [W.TEAMS[(k + i) % 3] for i in range(3)]
        w.part = "cut"
        stop = (0.93, 0.965, 0.955)[k % 3]
        pts = [on_ice(k, *figure(k, t)) * (G0 + 3) for t in np.linspace(0, stop, 420)]
        strand(w, pts, team[0], 13, 6, 25)
        for z in (1, -1):                                        # the lip the blade pushed up
            lip = []
            for i in range(0, len(pts) - 1, 2):
                g = W.unit(pts[i + 1] - pts[i])
                lip.append(pts[i] + np.cross(W.unit(pts[i]), g) * z * 14)
            strand(w, lip, W.BLUE, 5, 9, 25)
        g = W.unit(pts[-1] - pts[-3])
        up = W.unit(pts[-1])
        g = W.unit(g - up * (g @ up))
        turn = W.unit(pts[-1] - pts[-9]) - W.unit(pts[-30] - pts[-38])
        lean = math.copysign(0.34, turn @ np.cross(up, g))
        skate(w, pts[-1] + g * 60 + up * 2, up, g, lean, team, 1.12)


JUMPS = []
for _k, _v in enumerate(((1, 1, 0.9), (-1, -0.8, 1))):
    _d = W.unit(H @ np.array(_v, float))
    _a, _b = W.tangent_pair(_d)
    JUMPS.append((_d, _a * math.cos(0.6 + _k) + _b * math.sin(0.6 + _k)))


def jumps(w):
    """Up, round, round, and down: the ribbon is where the toe went."""
    for k, (d, a) in enumerate(JUMPS):
        team = [W.TEAMS[(2 * k + 1 + i) % 3] for i in range(3)]
        s = np.cross(d, a)
        mid = lambda t: W.unit(d * math.cos(0.62 * (2 * t - 1)) + a * math.sin(0.62 * (2 * t - 1))) * (G0 + 36 + 4 * 395 * t * (1 - t))
        w.part = "turn"
        for j in range(3):
            pts = []
            for t in np.linspace(0.06, 0.94, 260):
                p = mid(t)
                g = W.unit(mid(t + 0.01) - mid(t - 0.01))
                e = math.tau * (2.0 * t) + math.tau * j / 3
                r = 138 * math.sin(math.pi * t) ** 0.7
                pts.append(p + (np.cross(s, g) * math.cos(e) + s * math.sin(e)) * r)
            strand(w, pts, team[j], 21, 5, 25)
        p = mid(0.5)
        skate(w, p - d * 96, W.unit(d + 0.25 * a), W.unit(a - d * (a @ d) - 0.25 * d), 0.2 if k else -0.2, team, 0.62, shavings=False)


POLES = [W.unit(H @ np.array(v, float)) for v in ((1, 1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1))]


def lanterns(w):
    tall = 330
    for k, d in enumerate(POLES):
        a, b = W.tangent_pair(d)
        team = W.TEAMS[k % 3]
        w.part = "pole"
        for i in range(8):
            w.plate(d * (G0 + tall * (i + 0.5) / 8), a, d, (13, 13, tall / 8 * 0.94), W.BLUE if i % 2 else team)
        for i in range(8):
            e = math.tau * i / 8
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(d * (G0 + 8) + o * 24, W.unit(d + o), W.unit(o - d), (17, 6, 30), W.TEAMS[(k + 1) % 3])
            w.plate(d * (G0 + tall + 22) + o * 15, o, d, (10, 4, 28), team)
        p0, p1 = d * (G0 + tall - 6), POLES[(k + 1) % 6] * (G0 + tall - 6)
        ang = math.acos(d @ POLES[(k + 1) % 6])
        n = int(ang * (G0 + tall) / 74)
        P = []
        for i in range(n + 1):
            t = i / n
            q = (d * math.sin((1 - t) * ang) + POLES[(k + 1) % 6] * math.sin(t * ang)) / math.sin(ang)
            P.append(q * (G0 + tall - 6 + 52 * math.sin(math.pi * t) * 1.6 - 30 * abs(math.sin(2 * math.pi * t))))
        w.part = "wire"
        strand(w, P, W.BLUE, 4, 4, 34)
        w.part = "lantern"
        for i in range(1, n):
            u = W.unit(P[i])
            x, y = W.tangent_pair(u)
            for j in range(6):
                e = math.tau * j / 6
                o = x * math.cos(e) + y * math.sin(e)
                w.plate(P[i] - u * 34 + o * 14, o, u, (14.5, 4, 30), W.TEAMS[(i + (j % 2)) % 3] if i % 2 else W.TEAMS[i % 3])


def ground(w):
    """Ice, in broad smooth sheets, with a few cracks and the snow swept to the edges."""
    crack = [W.unit(np.random.default_rng(SEED + i).normal(size=3)) for i in range(9)]
    for i, d in enumerate(W.fibonacci(1500) @ H.T):
        k = int(np.argmax([s @ d for s in SPOTS]))
        q = math.acos(min(1, SPOTS[k] @ d)) * G0
        t = np.cross(SPOTS[k], d)
        t = W.unit(t) if np.linalg.norm(t) > 1e-6 else W.tangent_pair(d)[0]
        cracked = min(abs(c @ d - 0.35) for c in crack) < 0.008
        snow = q > 338 + 12 * math.sin(9 * math.atan2(d @ H[:, 0], d @ H[:, 1]))
        w.part = "snow" if snow else "ice"
        w.plate(d * (G0 - (6 if snow else 14)), d, t, (32, 10 if snow else 5, 34), W.TEAMS[(k + 2) % 3] if snow else W.TEAMS[(k + 1) % 3] if cracked else W.BLUE)
        if i % 29 == 0:
            w.sow(d * (G0 - 4), d, (W.BED, W.CLIMB, W.LEDGE)[(i // 29) % 3])


def build(w):
    skaters(w)
    jumps(w)
    lanterns(w)
    ground(w)
    land.first(w, "lace", "blade", "boot", "turn", "lantern", "wire", "pole", "shavings", "cut", "snow", "ice")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else up).tolist()}


def by(k, u, v, h, tu, tv, th, fov=82):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    return look(d * (G0 + h) + a * u + b * v, d * (G0 + th) + a * tu + b * tv, fov, d)


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "eight": by(0, 430, 260, 400, 0, 60, 20),
    "skate": by(1, 330, -330, 190, 150, 30, 120),
    "above": by(2, 60, 40, 620, 0, 0, 0, 84),
    "jump": look(JUMPS[0][0] * 900 + np.cross(JUMPS[0][0], JUMPS[0][1]) * 480, JUMPS[0][0] * 760, 86),
    "lanterns": look(POLES[0] * 880 + H[:, 1] * 90, POLES[1] * 700, 88),
}
PARTS = {"nucleus": "Druse", "membrane": "Crazing", "cytoplasm": ("Snowday", "disc"), "sky": "Lanternroom"}
FLORA = [
    {"species": "Blowball", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Allium", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hare", "Time", 4), ("Crane", "Space", 5), ("Firefly", "Charge", 7), ("Ram", "Mass", 3))]
HIVES = []
