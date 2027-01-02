"""A cave for ripening cheese: wheels as big as houses on hanging boards, holes you can fly through, and the mice that found it."""
import math

import numpy as np

import quilt as Q
import world as W

KEY = "cheese"
SEED = 241
NAME = "Big Cheese"
DESCRIPTION = "Somebody left the cheeses in this cave to ripen, and ripen they did. Each wheel is as big as a house and full of holes, and every hole goes somewhere. Shoot through from top to bottom, take the long tunnel from side to side, swing through the gap where a slice is gone, and wave to the mice."
ORIGIN = {
    "maker": "living fauna: something too small to see blew every one of these bubbles, breathing out as it ate",
    "today": "the world lays the wheels already ripe, and the mice stand still",
    "needs": "fauna that eat from inside, so that a solid thing left alone long enough fills with rooms",
}
JADE, RUBY, GOLD = W.TEAMS
WALL = 1100.0
AXIS = W.unit(np.array([0.30, 0.90, -0.24]))
_x, _y = W.tangent_pair(AXIS)
ROUND, DEEP = 215.0, 142.0                                     # a wheel: how far out its rind is, and how thick it stands


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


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


MOUTHS = [(at(1.571, 0), 0.25), (at(-1.571, 0), 0.25), (at(0.0, 0.5), 0.22), (at(0.0, 2.6), 0.22), (at(0.0, 4.7), 0.22)]


def wheels():
    """[(middle, up, x, y, team, turn)]: eleven, spread evenly, each lying on its own board."""
    out = []
    for i, d in enumerate(W.fibonacci(11)):
        x, y = W.tangent_pair(d)
        f = i * W.GOLDEN
        x, y = x * math.cos(f) + y * math.sin(f), y * math.cos(f) - x * math.sin(f)
        out.append((d * (742 + 26 * (i % 3)), d, x, y, W.TEAMS[i % 3]))
    return out


WHEELS = wheels()
BORES = [((-112.0, 62.0), 52.0), ((38.0, -118.0), 56.0), ((-70.0, -92.0), 40.0), ((20.0, 98.0), 46.0)]      # from top to bottom: (place, radius)
TUNNEL = 47.0                                                  # and one from side to side, along y = -8
SLICE = 0.40                                                   # half the angle of the missing slice, round +x


def cheese(w, c, up, x, y, team, whole):
    """One wheel: two faces and a rind of big panes, holes lined in blue, and a slice cut out of all but the whole ones."""
    P = lambda a, b, h: c + x * a + y * b + up * h
    gone = lambda a, b: not whole and abs(math.atan2(b, a)) < SLICE
    holed = lambda a, b, m=0.0: any(math.hypot(a - q[0], b - q[1]) < r + m for q, r in BORES)
    for s in (-1, 1):                                          # the two faces, in rings
        for j in range(5):
            r = 22 + 43 * j
            n = max(4, int(round(math.tau * r / 46)))
            for k in range(n):
                f = math.tau * (k + 0.5 * (j % 2)) / n
                a, b = r * math.cos(f), r * math.sin(f)
                if holed(a, b, 13) or gone(a, b):
                    continue
                w.plate(P(a, b, s * DEEP / 2), up, -x * math.sin(f) + y * math.cos(f), (40, 10, math.tau * r / n * 0.92), team)
    n = 30
    for j in range(3):                                         # the rind
        h = (j - 1) * DEEP / 3
        for k in range(n):
            f = math.tau * (k + 0.5 * (j % 2)) / n
            a, b = ROUND * math.cos(f), ROUND * math.sin(f)
            if gone(a, b) or (j == 1 and abs(b + 8) < TUNNEL + 6):
                continue
            o = x * math.cos(f) + y * math.sin(f)
            w.plate(P(a, b, h), o, up, (math.tau * ROUND / n * 0.92, 11, DEEP / 3 * 0.92), team)
    for (a0, b0), r in BORES:                                  # every hole has a rim and a lining
        m = max(7, int(round(math.tau * r / 38)))
        for j in range(3):
            for k in range(m):
                f = math.tau * (k + 0.5 * (j % 2)) / m
                a, b = a0 + r * math.cos(f), b0 + r * math.sin(f)
                if gone(a, b) or (j == 1 and abs(b + 8) < TUNNEL + 4):
                    continue
                w.plate(P(a, b, (j - 1) * DEEP / 3), x * math.cos(f) + y * math.sin(f), up, (math.tau * r / m * 0.9, 8, DEEP / 3 * 0.92), W.BLUE)
    m = 8
    for a in np.arange(-ROUND + 20, ROUND, 42.0):              # the long tunnel
        for k in range(m):
            f = math.tau * (k + 0.5) / m
            b, h = -8 + TUNNEL * math.cos(f), TUNNEL * math.sin(f)
            if gone(a, b) or holed(a, b, 4):
                continue
            w.plate(P(a, b, h), y * math.cos(f) + up * math.sin(f), x, (math.tau * TUNNEL / m * 0.88, 8, 38), W.BLUE)
    if not whole:                                              # where the knife went in
        for s in (-1, 1):
            g = x * math.cos(SLICE) + y * s * math.sin(SLICE)
            side = np.cross(g, up)
            for i in range(4):
                for j in range(3):
                    r = 44 + 46 * i
                    if holed(r * math.cos(SLICE), s * r * math.sin(SLICE), 8) or (j == 1 and abs(s * r * math.sin(SLICE) + 8) < TUNNEL):
                        continue
                    w.plate(c + g * r + up * (j - 1) * DEEP / 3, side, g, (DEEP / 3 * 0.9, 9, 42), team if (i + j) % 2 else W.BLUE)


def slice_(w, c, up, g, team):
    """The missing slice, lying where the mice have dragged it."""
    side = np.cross(up, g)
    for s in (-1, 1):
        for i in range(4):
            r = 26 + 46 * i
            half = r * math.tan(SLICE * 0.9)
            for q in range(max(1, int(round(2 * half / 44)))):
                m = max(1, int(round(2 * half / 44)))
                w.plate(c + g * (r - 95) + side * (-half + 2 * half * (q + 0.5) / m) + up * s * 46, up, g, (2 * half / m * 0.9, 9, 42), team)
        e = g * math.cos(SLICE * 0.9) + side * s * math.sin(SLICE * 0.9)
        for i in range(4):
            for h in (-23, 23):
                w.plate(c - g * 95 + e * (24 + 47 * i) + up * h, np.cross(e, up), e, (42, 9, 42), team if (i + (h > 0)) % 2 else W.BLUE)
    for q in (-1, 0, 1):
        o = g * math.cos(q * 0.24) + side * math.sin(q * 0.24)
        for h in (-23, 23):
            w.plate(c - g * 95 + o * 208 + up * h, o, up, (48, 11, 42), team)


def mouse(w, foot, up, go, s, team, sit=False):
    """A mouse, nose to tail-tip about four times `s`: a pear of a body, two round ears, whiskers and a long bare tail."""
    go = W.unit(go - up * (go @ up))
    r = np.cross(up, go)
    lean = W.unit(go * 0.45 + up) if sit else W.unit(go + up * 0.12)
    back = W.unit(up - lean * (up @ lean)) if not sit else W.unit(go - lean * (go @ lean)) * -1
    base = foot + up * (0.34 if sit else 0.52) * s
    for z, rad in ((0.0, 0.42), (0.36, 0.56), (0.74, 0.50), (1.08, 0.36)):
        n = 8
        for k in range(n):
            f = math.tau * (k + 0.5) / n
            o = r * math.cos(f) + back * math.sin(f)
            w.plate(base + lean * z * s + o * rad * s, o, lean, (math.tau * rad * s / n * 0.93, 0.10 * s, 0.36 * s), team)
    w.plate(base - lean * 0.20 * s, lean, r, (0.6 * s, 0.1 * s, 0.6 * s), team)
    head = base + lean * 1.38 * s + (go * 0.12 * s if sit else up * 0.06 * s)
    w.add(head, W.frame(go, up), (0.62 * s, 0.56 * s, 0.50 * s), team)
    w.add(head + go * 0.40 * s - up * 0.07 * s, W.frame(go, up), (0.36 * s, 0.32 * s, 0.32 * s), team)
    w.add(head + go * 0.60 * s - up * 0.04 * s, W.frame(go, up), (0.13 * s, 0.13 * s, 0.10 * s), W.BLUE)
    for e in (-1, 1):
        w.add(head + go * 0.27 * s + r * e * 0.25 * s + up * 0.17 * s, W.frame(go, up), (0.13 * s, 0.13 * s, 0.10 * s), W.BLUE, W.SHIELDED)
        c = head - go * 0.12 * s + r * e * 0.40 * s + up * 0.46 * s
        w.ring(c, W.unit(go + r * e * 0.25), 0.27 * s, 0.10 * s, 0.13 * s, 9, team)
        w.plate(c, W.unit(go + r * e * 0.25), up, (0.36 * s, 0.05 * s, 0.36 * s), W.BLUE)
        w.rod([head + go * 0.44 * s + r * e * 0.18 * s, head + go * 0.50 * s + r * e * 0.75 * s + up * 0.08 * s], 0.03 * s, 0.03 * s, 0.26 * s, W.BLUE)
        w.add(foot + go * (0.30 if sit else 1.0) * s + r * e * 0.34 * s + up * 0.07 * s, W.frame(go, up), (0.18 * s, 0.13 * s, 0.40 * s), W.BLUE)
        if sit:                                                # paws held up, with a crumb in them
            w.rod([base + lean * 0.85 * s + go * 0.42 * s + r * e * 0.30 * s, base + lean * 0.92 * s + go * 0.74 * s + r * e * 0.10 * s], 0.12 * s, 0.12 * s, 0.2 * s, team)
    T = [base - go * 0.42 * s - up * 0.22 * s + W.unit(-go) * t * 1.9 * s + r * math.sin(t * 5) * 0.32 * s + up * 0.30 * s * math.sin(t * 3) for t in np.linspace(0, 1, 12)]
    w.rod(T, 0.11 * s, 0.11 * s, 0.24 * s, W.BLUE, normal=up, taper=lambda t: 1.15 - 0.7 * t, fill=0.93)


def build(w):
    w.part = "cheese"
    for i, (c, up, x, y, team) in enumerate(WHEELS):
        cheese(w, c, up, x, y, team, i % 4 == 3)
    w.part = "slice"
    for i in (1, 4, 8):
        c, up, x, y, team = WHEELS[i]
        slice_(w, c + x * 400 + up * 8, up, x, team)
    w.part = "mouse"                                           # on the wheels, by the slices, and on the floor looking up
    for i, (c, up, x, y, team) in enumerate(WHEELS):
        if i % 2 == 0:
            mouse(w, c + up * (DEEP / 2 + 7) - x * 25 + y * 8, up, y if i % 4 else x, 78, W.TEAMS[(i + 1) % 3], sit=i % 4 == 0)
    ground = [d for d in W.fibonacci(90) if min(angle(d, q[1]) for q in WHEELS) > 0.40]
    seats = [ground[j] for j in Q.spaced(np.array(ground) * 440, 330)][:7]
    for k, d in enumerate(seats):
        near = max(WHEELS, key=lambda q: q[1] @ d)[1]
        mouse(w, d * 450, d, near - d * (near @ d), 84, W.TEAMS[k % 3], sit=k % 2 == 0)
    w.part = "board"                                           # what the wheels lie on: five planks, and ropes to the roof
    for c, up, x, y, team in WHEELS:
        for k in (-2, 2):
            for j in range(5):
                w.plate(c - up * (DEEP / 2 + 16) + x * k * 72 + y * (j - 2) * 88, up, y, (46, 11, 82), W.BLUE)
        for a in (-1, 1):
            for b in (-1, 1):
                p = c - up * (DEEP / 2 + 12) + x * a * 172 + y * b * 196
                top = W.unit(p + up * 200) * 1082
                w.rod([p, top], 9, 9, 62, W.BLUE, normal=x)
    w.part = "round"                                           # small ones ripening in rows along the wall, in coloured wax
    for row, lat in enumerate((-0.98, -0.62, -0.34, 0.34, 0.62, 0.98)):
        n = int(math.tau * math.cos(lat) * 1050 / 178)
        for k in range(n):
            d = at(lat, math.tau * k / n + row * 0.2)
            if any(angle(d, m) < a + 0.09 for m, a in MOUTHS):
                continue
            along = W.unit(np.cross(AXIS, d))
            lift = np.cross(d, along)
            c = d * 1056
            w.ring(c, d, 44, 40, 17, 9, W.TEAMS[(row + k // 4) % 3])
            w.plate(c - d * 16, d, along, (50, 9, 50), W.BLUE if k % 5 else W.TEAMS[(row + k // 4) % 3])
            w.plate(c - lift * 66, lift, along, (62, 8, 160), W.BLUE)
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
    w.part = "floor"                                           # flagstones, with straw blown into lanes between them
    for d in W.fibonacci(900):
        lane = math.sin(d @ _x * 7 + 2 * math.sin(d @ AXIS * 4))
        w.plate(d * 442, d, W.unit(np.cross(AXIS + 0.4 * _x, d)), (36, 6, 36) if lane < 0.72 else (13, 6, 46), W.BLUE if lane < 0.72 else W.TEAMS[int((d @ _y + 1) * 1.5) % 3])
    clear = [d for d in W.fibonacci(240) if min(angle(d, s) for s in seats) > 0.24]
    for k, j in enumerate(Q.spaced(np.array(clear) * 440, 110)):
        w.sow(clear[j] * 447, clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(300) if abs(x @ AXIS) < 0.20 and all(angle(x, m) > a + 0.1 for m, a in MOUTHS)]:
        w.sow(d * (WALL - 8), -d, W.WATER)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


_c, _up, _hx, _hy, _t = WHEELS[4]
_c2, _u2, _x2, _y2, _t2 = WHEELS[1]
SHOTS = {
    "whole": {"azimuth": 9, "elevation": 12, "radius": 1010, "distance": 1.04, "centreOrigin": True, "fov": 48},
    "wheel": eye(_c + _hx * 330 + _hy * 260 + _up * 170, _c, _up, 84),
    "tunnel": eye(_c2 + _x2 * 300 - _y2 * 8, _c2 - _y2 * 8, _u2, 84),
    "mice": eye(WHEELS[0][0] + WHEELS[0][1] * 190 + WHEELS[0][2] * 290 + WHEELS[0][3] * 90, WHEELS[0][0] + WHEELS[0][1] * 110, WHEELS[0][1], 84),
}
PARTS = {"nucleus": "Cheeseboard", "cytoplasm": ("Slicing", "clumps"), "sky": "Catwatch"}
FLORA = [
    {"species": "Morel", "element": "Time", "count": 8, "cap": 10, "sites": W.BED, "scale": 1.6},
    {"species": "LanternCap", "element": "Charge", "count": 8, "cap": 10, "sites": W.LEDGE, "scale": 1.4},
    {"species": "StarMoss", "element": "Mass", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 1.5},
    {"species": "RootCurtain", "element": "Charge", "count": 6, "cap": 8, "sites": W.WATER, "scale": 1.5},
    {"species": "MossBeard", "element": "Time", "count": 6, "cap": 8, "sites": W.WATER, "scale": 1.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Isopod", "Time"), ("Isopod", "Charge"), ("Beetle", "Space"), ("Firefly", "Mass"), ("Flittermouse", "Mass"), ("Harvestman", "Time"))]
HIVES = []
