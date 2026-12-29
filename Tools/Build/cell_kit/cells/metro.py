"""An underground station the size of a world: three lines looped round the core, and the last trains standing with their ends open."""
import math

import numpy as np

import quilt as Q
import detail
import world as W

KEY = "metro"
SEED = 211
NAME = "Last Train"
DESCRIPTION = "Three railway lines loop round one great tiled cavern, each crossing over the next, and the last trains have stopped with every door open. Fly in at the back of a carriage and out at the front, follow the rails through a tunnel, ride up beside an escalator, and mind the gap."
ORIGIN = {
    "maker": "built: people dug this one, tiled it, and laid a line in it for getting home by",
    "today": "a pilot already lays prisms in a line behind them; the world lays these lines, their trains and their stops",
    "needs": "a mover that runs a fixed loop and carries whoever is inside it, so that the trains can leave",
}
JADE, RUBY, GOLD = W.TEAMS
WALL = 1100.0
AXIS = W.unit(np.array([0.22, 0.95, 0.20]))
_x, _y = W.tangent_pair(AXIS)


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


# One line each: (the pole it runs round, how far out the rails lie, its colour).
LINES = [(at(1.05, 0.3), 548.0, W.TEAMS[0]), (at(0.35, 2.5), 716.0, W.TEAMS[1]), (at(0.20, 4.5), 884.0, W.TEAMS[2])]
CAR, WIDE, TALL = 215.0, 116.0, 112.0


def rail(k, a):
    """On line k at turn a: (place, forward, up, side). Up is away from the core."""
    n = LINES[k][0]
    u, v = W.tangent_pair(n)
    d = u * math.cos(a) + v * math.sin(a)
    go = -u * math.sin(a) + v * math.cos(a)
    return d * LINES[k][1], go, d, np.cross(d, go)


def stops():
    """Two stations a line, opposite each other, as far as they can be from where another line crosses."""
    out = []
    for k in range(3):
        cross = [W.unit(np.cross(LINES[k][0], LINES[j][0])) for j in range(3) if j != k]
        a = max(np.linspace(0, math.pi, 90), key=lambda a: min(min(angle(rail(k, a)[2], s * c) for s in (1, -1)) for c in cross))
        out += [(k, a), (k, a + math.pi)]
    return out


STOPS = stops()
MOUTHS = [(at(1.571, 0), 0.24), (at(-1.571, 0), 0.24), (LINES[1][0], 0.20), (-LINES[2][0], 0.20), (LINES[2][0], 0.20)]


def car(w, k, a, front):
    """One carriage, open at both ends: floor, sides with a band of window and two doorways, and a rounded roof."""
    p, go, up, r = rail(k, a)
    team = LINES[k][2]
    base = p + up * 20
    for i in range(4):
        z = (i - 1.5) * CAR / 4
        long = CAR / 4 * 0.95
        w.plate(base + go * z, up, go, (WIDE * 0.94, 8, long), W.BLUE)
        for s in (-1, 1):
            side = base + go * z + r * s * WIDE / 2
            if i in (1, 2):                                    # panels either side of the doors, and glass above them
                w.plate(side + up * 24, r, go, (38, 8, long), team)
                w.plate(side + up * 80, r, go, (16, 8, long), team)
                w.plate(side + up * 57, r, go, (24, 5, long * 0.86), W.BLUE)
            else:                                              # a doorway, its leaves slid back
                for e in (-1, 1):
                    w.plate(side + up * 46 + go * e * 23, r, up, (7, 10, 82), W.BLUE)
                w.plate(side + up * 90, r, go, (8, 10, long), team)
            w.plate(base + go * z + r * s * WIDE * 0.385 + up * (TALL - 7), W.unit(up + r * s * 0.95), go, (34, 8, long), team)
        w.plate(base + go * z + up * TALL, up, go, (WIDE * 0.50, 8, long), team)
    for e in (-1, 1):
        for s in (-1, 1):
            w.add(base + go * e * CAR * 0.30 + r * s * 34 - up * 10, W.frame(go, up), (12, 18, 40), W.BLUE)      # wheels
    if front:                                                  # lamps, and a board that says where it is going
        for s in (-1, 1):
            w.add(base + go * (CAR / 2 + 7) + r * s * 46 + up * 12, W.frame(go, up), (17, 17, 9), W.BLUE, W.SHIELDED)
        w.plate(base + go * (CAR / 2 + 4) + up * (TALL + 6), go, r, (18, 8, 62), W.BLUE)


def station(w, k, a):
    """Platforms both sides of the line, tiled arches over it, and a clock where everyone can see it."""
    R, team = LINES[k][1], LINES[k][2]
    turn = lambda s: a + s / R
    for s in np.arange(-300, 301, 60.0):
        p, go, up, r = rail(k, turn(s))
        for e in (-1, 1):
            w.plate(p + up * 14 + r * e * 80, up, go, (20, 9, 54), team)                                          # the line you stand behind
            w.plate(p + up * 14 + r * e * 118, up, go, (52, 9, 54), W.BLUE)
    for j, s in enumerate((-280, 0, 280)):
        p, go, up, r = rail(k, turn(s))
        n = 13
        for b in range(n):                                     # an arch, from one platform over to the other
            f = math.pi * (b + 0.5) / n
            o = r * math.cos(f) + up * math.sin(f)
            w.plate(p + up * 22 + o * 152, o, np.cross(go, o), (40, 12, math.pi * 152 / n * 0.93), team if b % 2 == 0 else W.BLUE)
    for s in (-202, -68, 68, 202):                             # benches, and a lamp over each
        p, go, up, r = rail(k, turn(s))
        for e in (-1, 1):
            w.plate(p + up * 32 + r * e * 128, up, go, (20, 6, 58), team)
            w.add(p + up * 40 + r * e * 146, W.frame(go, up), (7, 34, 58), team)
    for e in (-1, 1):                                          # a clock at each end, stopped at the same minute
        p, go, up, r = rail(k, turn(e * 345))
        c = p + up * 158
        w.ring(c, go, 46, 15, 17, 14, team)
        w.plate(c, go, up, (15, 9, 15), W.BLUE)
        w.plate(c + up * 20, go, up, (6, 9, 25), W.BLUE)
        w.plate(c + (r * 0.87 - up * 0.5) * 17, go, r * 0.87 - up * 0.5, (7, 9, 19), W.BLUE)


def tunnel(w, k, a, courses=9):
    """A round tiled bore over the line, with a band of the line's colour every third course."""
    R, team = LINES[k][1], LINES[k][2]
    for j in range(courses):
        p, go, up, r = rail(k, a + (j - courses / 2 + 0.5) * 62 / R)
        n = 14
        for b in range(n):
            f = math.tau * (b + 0.5 * (j % 2)) / n
            o = r * math.cos(f) + up * math.sin(f)
            if math.sin(f) < -0.45:
                continue                                       # the track bed is the floor of it
            w.plate(p + up * 66 + o * 106, o, go, (math.tau * 106 / n * 0.92, 11, 58), team if j % 3 == 1 else W.BLUE)


def escalator(w, d, along, team):
    """A moving stair from the floor of the hall to near the roof: steps between two long rails."""
    up = d
    go = W.unit(along - d * (along @ d))
    r = np.cross(up, go)
    lo, hi = d * 452 - go * 250, d * 905 + go * 330
    lo = W.unit(lo) * 452
    run = hi - lo
    n = int(np.linalg.norm(run) / 34)
    f = W.unit(run)
    q = W.unit(np.cross(r, f)) * (1 if np.cross(r, f) @ up > 0 else -1)
    for i in range(n):
        c = lo + run * (i + 0.5) / n
        w.plate(c, up, r, (26, 9, 66), team if i % 6 else W.BLUE)
    for e in (-1, 1):
        w.rod([lo + r * e * 44 + q * 4, hi + r * e * 44 + q * 4], 9, 40, 52, W.BLUE, normal=q, fill=0.95)
        w.rod([lo + r * e * 44 + q * 34, hi + r * e * 44 + q * 34], 13, 9, 66, team, normal=q, fill=0.94)


def stairs():
    """Where three pairs of stairs fit: clear of every line, station and way in."""
    line = np.array([rail(k, a)[0] for k in range(3) for a in np.linspace(0, math.tau, 160)])
    out = []
    for d in W.fibonacci(260):
        for f in np.linspace(0, math.pi, 9)[:-1]:
            u, v = W.tangent_pair(d)
            go = u * math.cos(f) + v * math.sin(f)
            P = np.array([d * (452 + 453 * t) + go * (-250 + 580 * t) for t in np.linspace(0, 1, 16)])
            room = np.linalg.norm(P[:, None] - line[None], axis=2).min()
            out.append((room, d, go))
    out.sort(key=lambda q: -q[0])
    got = []
    for room, d, go in out:
        if room > 125 and all(angle(d, g[0]) > 0.75 for g in got) and len(got) < 6:
            got.append((d, go))
    return got


STAIRS = stairs()


def build(w):
    w.part = "train"
    for k, a in STOPS:                                         # one standing at every platform, four carriages long
        for j in range(4):
            car(w, k, a + (j - 1.5) * (CAR + 16) / LINES[k][1], j == 3)
    for k, a in STOPS:                                         # and two out on the open line, on their way in; the inner line is too short for them
        if k == 0:
            continue
        for b in (math.pi * 0.27, math.pi * 0.73):
            for j in range(3):
                car(w, k, a + b + (j - 1) * (CAR + 16) / LINES[k][1], j == 2)
    w.part = "rail"
    for k, (n, R, team) in enumerate(LINES):
        for e in (-1, 1):
            w.rod([rail(k, a)[0] + rail(k, a)[3] * e * 34 - rail(k, a)[2] * 4 for a in np.linspace(0, math.tau, 121)[:-1]], 11, 12, 62, team, closed=True, normal=W.unit, fill=0.95)
        many = int(math.tau * R / 52)
        for a in np.arange(many) * math.tau / many:
            p, go, up, r = rail(k, a)
            w.plate(p - up * 17, up, r, (22, 9, 104), W.BLUE)
    w.part = "station"
    for k, a in STOPS:
        station(w, k, a)
    w.part = "tunnel"
    for k, a in STOPS:
        tunnel(w, k, a + math.pi / 2, 7)
    w.part = "stair"
    for i, (d, go) in enumerate(STAIRS):
        escalator(w, d, go, JADE if i % 3 != 2 else RUBY)      # the inner line is short, so its colour gets the stairs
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
    w.part = "floor"                                           # the ticket hall: a chequered floor laid round the core
    for lat in np.arange(-1.5, 1.51, 0.1):
        n = max(3, int(round(math.tau * math.cos(lat) * 444 / 44)))
        for b in range(n):
            d = at(lat, math.tau * b / n)
            i = int(round(lat / 0.1)) + b
            w.plate(d * 444, d, W.unit(np.cross(AXIS, d)), (38, 6, 38), W.BLUE if i % 2 else W.TEAMS[(i // 2 + int(b * 6 / n)) % 3])
    feet = [W.unit(d * 452 - go * 250) for d, go in STAIRS]
    clear = [d for d in W.fibonacci(260) if min(angle(d, f) for f in feet) > 0.2 and min(abs(d @ LINES[0][0]), 1) > 0.16]
    for k, j in enumerate(Q.spaced(np.array(clear) * 440, 110)):
        w.sow(clear[j] * 448, clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(260) if abs(x @ LINES[2][0]) > 0.24 and all(angle(x, m) > a + 0.1 for m, a in MOUTHS)][:44]:
        w.sow(d * (WALL - 8), -d, W.WATER)
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, train=W.TEAMS[2], floor=W.TEAMS[1], station=W.TEAMS[1], stair=W.TEAMS[1], rail=W.TEAMS[0], tunnel=W.TEAMS[0])


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


_p, _go, _up, _r = rail(*STOPS[2])
_q = rail(1, STOPS[2][1] + math.pi * 0.27)
_t = rail(*STOPS[4])
_c = rail(1, STOPS[2][1] - 1.5 * (CAR + 16) / LINES[1][1])      # the last carriage
SHOTS = {
    "whole": {"azimuth": 39, "elevation": -11, "radius": 1010, "distance": 1.04, "centreOrigin": True, "fov": 48},
    "inside": eye(_c[0] - _c[1] * 118 + _c[2] * 72, _c[0] + _c[1] * 120 + _c[2] * 62, _c[2], 96),
    "passing": eye(_q[0] + _q[3] * 330 + _q[2] * 120 + _q[1] * 190, _q[0] + _q[2] * 40 + _q[1] * 30, _q[2], 84),
    "platform": eye(_t[0] - _t[1] * 470 + _t[3] * 175 + _t[2] * 60, _t[0] - _t[3] * 20 + _t[2] * 30, _t[2], 88),
}
PARTS = {"membrane": "Gaslights", "nucleus": "Rootball", "cytoplasm": ("Tracks", "streams"), "sky": "Galleries"}
FLORA = [
    {"species": "StarMoss", "element": "Mass", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 1.5},
    {"species": "LanternCap", "element": "Time", "count": 8, "cap": 10, "sites": W.LEDGE, "scale": 1.4},
    {"species": "GhostBells", "element": "Charge", "count": 8, "cap": 10, "sites": W.BED, "scale": 1.3},
    {"species": "MossBeard", "element": "Time", "count": 7, "cap": 9, "sites": W.WATER, "scale": 1.5},
    {"species": "RootCurtain", "element": "Charge", "count": 6, "cap": 8, "sites": W.WATER, "scale": 1.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Centipede", "Time"), ("Centipede", "Charge"), ("Flittermouse", "Mass"), ("Firefly", "Space"), ("Silkmoth", "Charge"), ("Isopod", "Mass"))]
HIVES = []
