"""A buried army: ranks of clay soldiers, each a giant, on the floor and all round the walls, with their horses between them."""
import math

import numpy as np

import quilt as Q
import world as W

KEY = "clayarmy"
SEED = 97
NAME = "The Clay Army"
DESCRIPTION = "Somebody was afraid to go into the dark alone, so they had an army made of clay and took it with them. Every soldier is as tall as a tower and stands exactly where it was put. Fly down the ranks at shoulder height, slip between the spears, and see whether one of them turns its head."
ORIGIN = {
    "maker": "made by hand, fired and buried: each soldier in seven pieces, and the pit roofed over",
    "today": "squad mates already fly in formation; nothing makes a likeness of them, so the world lays these",
    "needs": "a mould: fly it round your vessel once, and it leaves a statue of you in prisms where you were",
}
JADE, RUBY, GOLD = W.TEAMS
WALL = 1100.0
AXIS = W.unit(np.array([0.30, 0.90, -0.32]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


MOUTHS = [(at(1.571, 0), 0.30), (at(-1.571, 0), 0.30), (at(0.0, 0.52), 0.20), (at(0.0, 2.62), 0.20), (at(0.0, 4.71), 0.20)]


def angle(a, b):
    return math.acos(float(np.clip(a @ b, -1, 1)))


def turned(w, at, up, profile, colour, course=50, pane=52, thick=9):
    """A thing off a potter's wheel, in level courses. profile = [(height, radius)]; colour(t) for t up the profile, 0 to 1."""
    p = np.array(profile, float)
    walk = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    u, v = W.tangent_pair(up)
    n = max(2, int(round(walk[-1] / course)))
    for a in range(n):
        t = (a + 0.5) / n
        (h0, r0), (h1, r1), (h, r) = (tuple(np.interp(x * walk[-1], walk, p[:, j]) for j in (0, 1)) for x in (t - 0.5 / n, t + 0.5 / n, t))
        slant = math.hypot(h1 - h0, r1 - r0)
        many = max(6, int(round(math.tau * r / pane)))
        for b in range(many):
            f = math.tau * (b + 0.5 * (a % 2)) / many
            o = u * math.cos(f) + v * math.sin(f)
            go = W.unit(up * (h1 - h0) + o * (r1 - r0))
            out = W.unit(o * (h1 - h0) - up * (r1 - r0))
            w.plate(at + up * h + o * r, out, go, (math.tau * r / many * 0.92, thick, slant * 0.92), colour(t))


def tube(w, a, b, half, team, sides=6, thick=9, ends=None):
    """A limb: one course of panes round the line from a to b."""
    go = W.unit(b - a)
    u, v = W.tangent_pair(go)
    L = np.linalg.norm(b - a)
    for k in range(sides):
        f = math.tau * k / sides
        o = u * math.cos(f) + v * math.sin(f)
        w.plate((a + b) / 2 + o * half, o, go, (2 * half * math.tan(math.pi / sides) * 0.95, thick, L * 0.95), team)


def soldier(w, foot, up, face, H, coat, trim, arm):
    """One soldier of height H, looking along `face`. arm: "spear", "bow" or "general"."""
    f = W.unit(face - up * (face @ up))
    s = np.cross(up, f)
    p = lambda x, y, z: foot + (s * x + up * y + f * z) * H
    w.plate(p(0, 0.012, 0), up, f, (0.34 * H, 0.03 * H, 0.34 * H), W.BLUE)
    for e in (-1, 1):
        w.plate(p(e * 0.066, 0.045, 0.035), up, f, (0.075 * H, 0.035 * H, 0.15 * H), W.BLUE)
        tube(w, p(e * 0.066, 0.06, 0), p(e * 0.062, 0.30, 0), 0.044 * H, trim, 4)
    turned(w, foot, up, [(0.27 * H, 0.165 * H), (0.46 * H, 0.112 * H)], lambda t: coat, 0.10 * H, 0.098 * H)
    w.ring(p(0, 0.475, 0), up, 0.118 * H, 0.035 * H, 0.022 * H, 10, W.BLUE)
    for row in range(4):                                       # a coat of plates, laced: each row hangs over the next
        y, r = 0.515 + 0.066 * row, (0.118, 0.130, 0.137, 0.122)[row] * H
        for k in range(8):
            a = math.tau * (k + 0.5 * (row % 2)) / 8
            o = s * math.cos(a) * 1.12 + f * math.sin(a) * 0.88
            w.plate(p(0, y, 0) + o * r, W.unit(o - up * 0.16), up, (math.tau * r / 8 * 0.90, 11, 0.064 * H), trim if row == 1 else coat)
    for e in (-1, 1):
        w.plate(p(e * 0.150, 0.755, 0), W.unit(up + s * e * 0.7), f, (0.095 * H, 12, 0.13 * H), trim)
        w.plate(p(e * 0.178, 0.705, 0), W.unit(s * e + up * 0.25), f, (0.070 * H, 11, 0.12 * H), trim)
    grip = {"spear": (0.215, 0.555, 0.155), "bow": (0.10, 0.50, 0.17), "general": (0.03, 0.49, 0.18)}[arm]
    for e in (-1, 1):
        hand = p(e * grip[0], grip[1], grip[2]) if e > 0 or arm != "spear" else p(-0.195, 0.40, 0.03)
        elbow = p(e * 0.205, 0.575, -0.02)
        tube(w, p(e * 0.178, 0.70, 0), elbow, 0.034 * H, coat, 4)
        tube(w, elbow, hand, 0.028 * H, coat, 4)
        w.add(hand, W.frame(up, f), (0.05 * H, 0.05 * H, 0.05 * H), W.BLUE)
    if arm == "spear":
        w.rod([p(0.215, 0.03, 0.155), p(0.215, 1.16, 0.155)], 0.019 * H, 0.019 * H, 0.14 * H, W.BLUE, normal=f, fill=0.96)
        w.plate(p(0.215, 1.215, 0.155), f, up, (0.052 * H, 9, 0.12 * H), trim)
        w.plate(p(0.215, 1.295, 0.155), f, up, (0.026 * H, 9, 0.05 * H), trim)
    elif arm == "general":
        for k in range(5):
            w.plate(p(0.0, 0.44 - 0.085 * k, 0.185), f, up, (0.036 * H, 9, 0.08 * H), W.BLUE if k else trim)
        w.plate(p(0.0, 0.485, 0.185), f, s, (0.022 * H, 12, 0.12 * H), trim)
    turned(w, foot, up, [(0.785 * H, 0.046 * H), (0.815 * H, 0.050 * H)], lambda t: W.BLUE, 0.03 * H, 0.05 * H)
    turned(w, foot, up, [(0.820 * H, 0.050 * H), (0.870 * H, 0.074 * H), (0.930 * H, 0.076 * H), (0.975 * H, 0.048 * H)], lambda t: coat, 0.055 * H, 0.066 * H)
    w.plate(p(0, 0.893, 0.086), f, up, (0.020 * H, 0.030 * H, 0.050 * H), coat)
    for e in (-1, 1):
        w.plate(p(e * 0.034, 0.914, 0.080), f, s, (0.012 * H, 12, 0.036 * H), W.BLUE)
        w.plate(p(e * 0.022, 0.862, 0.080), f, W.unit(s + up * e * 0.25), (0.012 * H, 12, 0.036 * H), W.BLUE)
    if arm == "general":                                       # a hat with two tails
        for e in (-1, 1):
            w.plate(p(e * 0.045, 1.02, -0.02), W.unit(f + up * 0.3), W.unit(up + s * e * 0.5), (0.06 * H, 11, 0.11 * H), trim)
    else:                                                      # hair in a knot, to one side
        for k in range(2):
            w.plate(p(0.026, 1.0 + 0.035 * k, -0.012), up, f, ((0.062 - 0.018 * k) * H, 0.034 * H, (0.062 - 0.018 * k) * H), trim)


def horse(w, foot, up, face, H, coat, trim):
    """A stocky clay horse, H at the shoulder, standing square."""
    f = W.unit(face - up * (face @ up))
    s = np.cross(up, f)
    p = lambda x, y, z: foot + (s * x + up * y + f * z) * H
    w.plate(p(0, 0.012, 0), up, f, (0.62 * H, 0.03 * H, 1.35 * H), W.BLUE)
    for z in (-0.46, 0.40):
        for e in (-1, 1):
            tube(w, p(e * 0.16, 0.10, z), p(e * 0.16, 0.36, z), 0.050 * H, coat, 5)
            tube(w, p(e * 0.16, 0.36, z), p(e * 0.15, 0.58, z * 0.94), 0.078 * H, coat, 5)
            w.add(p(e * 0.16, 0.065, z + 0.01), W.frame(up, f), (0.12 * H, 0.12 * H, 0.07 * H), W.BLUE)
    body = [(-0.62, 0.10), (-0.52, 0.22), (-0.25, 0.225), (0.10, 0.215), (0.40, 0.23), (0.55, 0.13)]
    for k in range(5):
        (z0, r0), (z1, r1) = body[k], body[k + 1]
        for j in range(10):
            a = math.tau * (j + 0.5) / 10
            o = s * math.cos(a) + up * math.sin(a)
            r = (r0 + r1) / 2
            L = math.hypot(z1 - z0, r1 - r0)
            n = W.unit(o * (z1 - z0) - f * (r1 - r0))
            w.plate(p(0, 0.76, (z0 + z1) / 2) + o * r * H, n, np.cross(n, np.cross(o, f)), (math.tau * r * H / 10 * 0.92, 10, L * H * 0.92), W.BLUE if k == 2 and 0 < math.sin(a) else coat)
    for k in range(4):                                         # the neck, arched, and a mane cut short
        z, y, r = 0.50 + 0.075 * k, 0.88 + 0.125 * k, 0.155 - 0.020 * k
        tube(w, p(0, y - 0.05, z - 0.03), p(0, y + 0.075, z + 0.045), r * H * 0.86, coat, 7)
        w.plate(p(0, y + 0.085, z - 0.165 + 0.012 * k), s, W.unit(up + f * 0.6), (0.085 * H, 0.045 * H, 0.14 * H), trim)
    for k, (z, y, r) in enumerate(((0.80, 1.335, 0.098), (0.93, 1.27, 0.078), (1.04, 1.205, 0.062))):
        g = W.unit(f * 0.86 - up * 0.5)
        tube(w, p(0, y, z) - g * 0.065 * H, p(0, y, z) + g * 0.065 * H, r * H, coat if k < 2 else trim, 7)
    for e in (-1, 1):
        w.plate(p(e * 0.062, 1.475, 0.70), W.unit(f + s * e * 0.4), up, (0.055 * H, 10, 0.12 * H), trim)
        w.add(p(e * 0.10, 1.35, 0.83), W.frame(up, f), (0.035 * H, 0.045 * H, 0.035 * H), W.BLUE)
    w.rod([p(0, 0.88 - 0.09 * k, -0.63 - 0.055 * math.sin(k)) for k in range(5)], 0.075 * H, 0.055 * H, 0.1 * H, trim, normal=f, fill=0.94)


def ranks():
    """[(foot, up, facing, kind, regiment)]: five trenches round the wall, all marching one way, and a guard round the core."""
    out = []
    for t, lat in enumerate((0.98, 0.50, 0.0, -0.50, -0.98)):
        n = int(round(math.tau * math.cos(lat) * WALL / 490))
        for k in range(n):
            c = at(lat, math.tau * (k + 0.5 * (t % 2)) / n)
            if any(angle(c, m) < a + 0.13 for m, a in MOUTHS):
                continue
            kind = "horse" if t in (1, 3) and k % 4 == 2 else "general" if (k + t) % 7 == 4 else "spear"
            out.append((c * 1084, -c, np.cross(AXIS, c), kind, (0, 1, 2, 0, 1)[t]))        # a trench is one regiment, in one colour
    for k, c in enumerate(W.fibonacci(10) @ W.frame(AXIS, _x).T):
        out.append((c * 440, c, c * 0 + W.unit(np.cross(AXIS, c)) + 0.2 * AXIS, "general" if k % 5 == 2 else "spear", k % 3))
    return out


RANKS = ranks()


def build(w):
    w.part = "army"
    for foot, up, face, kind, d in RANKS:
        coat, trim = W.TEAMS[d], W.BLUE if d == 2 else GOLD
        if kind == "horse":
            horse(w, foot, up, face, 285.0, coat, trim)
        else:
            soldier(w, foot, up, face, (430.0 if kind == "general" else 400.0) * (0.70 if np.linalg.norm(foot) < 600 else 1.0), coat, trim, kind)
    w.part = "bank"                                            # rammed earth between the trenches
    for lat in (1.22, 0.74, 0.25, -0.25, -0.74, -1.22):
        n = int(round(math.tau * math.cos(lat) * WALL / 96))
        for k in range(n):
            c = at(lat, math.tau * k / n)
            if any(angle(c, m) < a + 0.06 for m, a in MOUTHS):
                continue
            for h in range(2 if abs(lat) < 1 else 1):
                w.plate(c * (1078 - 30 * h), c, np.cross(AXIS, c), (74 - 26 * h, 27, math.tau * math.cos(lat) * WALL / n * 0.92), W.BLUE)
    w.part = "mouth"
    for m, a in MOUTHS:
        u, v = W.tangent_pair(m)
        n = int(math.tau * math.sin(a) * WALL / 48)
        for k in range(n):
            f = math.tau * k / n
            d = W.unit(m * math.cos(a) + (u * math.cos(f) + v * math.sin(f)) * math.sin(a))
            w.plate(d * WALL, d, np.cross(d, m), (30, 32, 43), W.BLUE)
    w.part = "rock"                                            # plain dark courses, so that what stands before them shows
    rows = 44
    for a in range(rows):
        lat = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(lat) * WALL / 84)))
        for b in range(n):
            d = at(lat, math.tau * (b + 0.5 * (a % 2)) / n)
            if any(angle(d, m) < r + 0.05 for m, r in MOUTHS):
                continue
            w.plate(d * (WALL + 15), d, W.unit(np.cross(AXIS, d)), (71, 9, math.tau * math.cos(lat) * WALL / n * 0.94), W.BLUE)
    w.part = "floor"                                           # paving in rings round every guard, and the broken ones where they fell
    guard = np.array([up for foot, up, *_ in RANKS if np.linalg.norm(foot) < 600])
    for d in W.fibonacci(800):
        a = np.arccos(np.clip(guard @ d, -1, 1))
        k = int(np.argmin(a))
        if a[k] < 0.17:
            continue
        w.plate(d * 443, d, W.unit(np.cross(guard[k], d)), (30, 6, 41), W.TEAMS[k % 3] if int(a[k] / 0.078) % 3 == 0 else W.BLUE)
    for k, j in enumerate(Q.spaced(np.array([d for d in W.fibonacci(260) if (guard @ d).max() < math.cos(0.23)]) * 440, 105)):
        d = [d for d in W.fibonacci(260) if (guard @ d).max() < math.cos(0.23)][j]
        w.sow(d * 438, d, (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for lat in (0.74, 0.25, -0.25, -0.74):
        for k in range(12):
            c = at(lat, math.tau * (k + 0.3) / 12)
            if all(angle(c, m) > a + 0.1 for m, a in MOUTHS):
                w.sow(c * 1028, -c, W.WATER)
    Q.open_lane(w, STARTS, 100)


STARTS = ((9, 700, 0),)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


_k = min((r for r in RANKS if r[3] == "spear" and np.linalg.norm(r[0]) > 900), key=lambda r: abs(W.unit(r[0]) @ AXIS))
_h = [r for r in RANKS if r[3] == "horse"][1]
_g = RANKS[-6]


def before(r, ahead, high, aside=0.0, fov=80):
    f = W.unit(r[2] - r[1] * (r[2] @ r[1]))
    return eye(r[0] + r[1] * high + f * ahead + np.cross(r[1], f) * aside, r[0] + r[1] * 170, r[1], fov)


SHOTS = {
    "whole": {"azimuth": 133, "elevation": 57, "radius": 1010, "distance": 1.04, "centreOrigin": True, "fov": 48},
    "ranks": before(_k, 300, 300, 330, 84),
    "horse": before(_h, 250, 330, 380, 84),
    "guard": before(_g, 330, 250, -120, 84),
}
PARTS = {"membrane": "Crazing", "nucleus": "Armillary", "cytoplasm": ("Splinter", "clumps"), "sky": "Edge"}
FLORA = [
    {"species": "MapLichen", "element": "Space", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.5},
    {"species": "GlowThreads", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 1.2},
    {"species": "CaveFlower", "element": "Charge", "count": 8, "cap": 10, "sites": W.LEDGE, "scale": 1.7},
    {"species": "StarMoss", "element": "Mass", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 1.5},
    {"species": "RootCurtain", "element": "Charge", "count": 7, "cap": 9, "sites": W.WATER, "scale": 1.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Firefly", "Time"), ("Firefly", "Charge"), ("Flittermouse", "Mass"), ("WhipSpider", "Time"), ("Centipede", "Space"), ("Beetle", "Space"))]
HIVES = []
