"""Dusk at a bat cave: the whole colony lets go at once and winds up round the core, out through one hole in the roof."""
import math

import numpy as np

import quilt as Q
import world as W

KEY = "exodus"
SEED = 167
NAME = "Evening Flight"
DESCRIPTION = "Dusk, and the whole cave lets go at once. A river of giant bats winds twice round the core and pours out through the one great hole in the roof. Slip into the stream, fly wing to wing with it, weave from one bat to the next, and let it carry you out."
ORIGIN = {
    "maker": "living fauna: a colony that hunts by night leaves by one hole at one hour, and the line it flies becomes a road",
    "today": "Flittermouse flies the dark here, each on its own; nothing in the game leaves together, so the world lays the stream",
    "needs": "fauna that keep hours: one signal, and a whole colony in one river from the roof to the way out",
}
JADE, RUBY, GOLD = W.TEAMS
WALL = 1100.0
AXIS = W.unit(np.array([0.18, 0.93, 0.33]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


DOOR = at(1.02, 0.9)
MOUTHS = [(DOOR, 0.40), (at(-1.2, 3.3), 0.20), (at(-0.25, 2.3), 0.18), (at(-0.1, 5.0), 0.18)]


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


def sheet(w, a, b, c, d, nu, nv, colour, thick=9, sag=0.0):
    """Skin stretched between four corners, a to b along one bone and d to c along the next, hollow in the middle by `sag`."""
    n = W.unit(np.cross(b - a, d - a) + np.cross(c - b, d - c) * 0.5)
    p = lambda s, t: (a * (1 - s) + b * s) * (1 - t) + (d * (1 - s) + c * s) * t - n * sag * math.sin(math.pi * t) * math.sin(math.pi * min(1, s + 0.15))
    for i in range(nu):
        for j in range(nv):
            s0, s1, t0, t1 = i / nu, (i + 1) / nu, j / nv, (j + 1) / nv
            q = [p(s0, t0), p(s1, t0), p(s1, t1), p(s0, t1)]
            go = (q[1] + q[2] - q[0] - q[3]) / 2
            over = (q[2] + q[3] - q[0] - q[1]) / 2
            m = np.cross(go, over)
            if np.linalg.norm(m) < 1:
                continue
            g = W.unit(go)
            w.plate(sum(q) / 4, W.unit(m), g, (np.linalg.norm(over - g * (over @ g)) * 0.92, thick, np.linalg.norm(go) * 0.92), colour)


def head(w, c, look, up, s, fur, trim):
    """A bat's head: a round skull laid in big level courses, a short pale snout, two tall ears and eyes that catch the light."""
    r = np.cross(up, look)
    for h, wide in ((-0.105, 0.15), (0.0, 0.19), (0.105, 0.15)):   # three courses of skull, open in front for the face
        for t in np.arange(-2, 3) * math.tau / 7 + math.pi:
            o = look * math.cos(t) + r * math.sin(t)
            w.plate(c + up * h * s + o * wide * s, W.unit(o + up * h * 3), up, (wide * 0.84 * s, 0.05 * s, 0.10 * s), fur)
    w.plate(c + up * 0.175 * s, up, look, (0.17 * s, 0.05 * s, 0.19 * s), fur)
    w.plate(c + look * 0.17 * s + up * 0.105 * s, W.unit(look + up * 0.3), up, (0.24 * s, 0.05 * s, 0.10 * s), fur)
    w.add(c + look * 0.23 * s - up * 0.055 * s, W.frame(look, up), (0.15 * s, 0.13 * s, 0.17 * s), trim)
    w.plate(c + look * 0.33 * s - up * 0.02 * s, look, up, (0.085 * s, 0.03 * s, 0.05 * s), W.BLUE)
    for e in (-1, 1):
        w.add(c + look * 0.185 * s + r * e * 0.135 * s + up * 0.02 * s, W.frame(look, up), (0.075 * s, 0.075 * s, 0.06 * s), W.BLUE)
        lean = W.unit(up + r * e * 0.30)
        for k, wide in enumerate((0.17, 0.20, 0.11)):          # an ear: broad in the middle, a point at the top
            w.plate(c + r * e * 0.115 * s + lean * (0.27 + 0.155 * k) * s, W.unit(look + r * e * 0.35), lean, (wide * s, 0.04 * s, 0.145 * s), trim if k < 2 else fur)


def flier(w, c, go, up, S, fur, skin, beat):
    """One awake. S is the length of one wing; `beat` lifts the wings (1) or drives them down (-1)."""
    go = W.unit(go)
    up = W.unit(up - go * (up @ go))
    r = np.cross(up, go)
    turned(w, c - go * 0.26 * S, go, [(0, 0.03 * S), (0.10 * S, 0.075 * S), (0.24 * S, 0.095 * S), (0.36 * S, 0.075 * S)], lambda t: fur, 0.075 * S, 0.075 * S)
    head(w, c + go * 0.215 * S, go, up, 0.44 * S, fur, skin)
    for e in (-1, 1):
        def p(x, z, y=0.0):
            return c + r * e * x * S * math.cos(0.42 * beat * x) + up * (math.sin(0.62 * beat) * x * (1 - 0.35 * x) + y) * S + go * z * S
        shoulder, elbow, wrist = p(0.07, 0.08), p(0.27, -0.02), p(0.48, 0.20)
        tips = [p(1.02, 0.02), p(0.86, -0.26), p(0.62, -0.38), p(0.36, -0.37)]
        hip, tail = p(0.05, -0.20), p(0.0, -0.40)
        for a, b, k in ((shoulder, elbow, 0.036), (elbow, wrist, 0.032)):
            w.rod([a, b], k * S, k * S, 0.075 * S, W.BLUE, normal=up, fill=0.95)
        for i, t in enumerate(tips):                           # long fingers, bent a little
            m = (wrist + t) / 2 + up * 0.035 * S + r * e * (0.03 if i < 2 else -0.01) * S
            w.rod([wrist, m, t], (0.024 - 0.002 * i) * S, 0.024 * S, 0.080 * S, W.BLUE, normal=up, taper=lambda q: 1.1 - 0.5 * q, fill=0.94)
        w.plate(wrist + go * 0.055 * S, up, W.unit(go + r * e * 0.4), (0.022 * S, 0.02 * S, 0.075 * S), fur)
        for i in range(3):
            sheet(w, wrist, tips[i], tips[i + 1], wrist + (tips[i + 1] - wrist) * 0.04, 5, 2, skin, sag=0.05 * S)
        sheet(w, elbow, tips[3], hip, shoulder, 4, 3, skin, sag=0.04 * S)
        sheet(w, wrist, tips[3], elbow + (tips[3] - elbow) * 0.95, elbow, 4, 2, skin, sag=0.02 * S)
        sheet(w, hip, tips[3] * 0.45 + tail * 0.55, tail, c - go * 0.24 * S, 3, 2, fur, sag=0.0)


def road(t):
    """The way they fly, t from 0 (low, by the floor on the far side) to 1 (out through the great hole): two turns round the core, widening."""
    lat = -0.95 + 1.97 * t ** 1.05
    d = at(lat, 0.9 - 4.0 * math.pi * (1 - t) ** 0.92)
    return d * (690 + 100 * t + 225 * max(0.0, (t - 0.80) / 0.20) ** 1.5)


def flock():
    """[(place, heading, up, wing length, team, beat)] along the road, spaced by their own wings, each a little off the line."""
    T = np.linspace(0, 1, 1600)
    P = np.array([road(t) for t in T])
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    out, s, k = [], 60.0, 0
    while s < far[-1] - 30:
        i = int(np.searchsorted(far, s))
        go = W.unit(P[min(i + 12, 1599)] - P[max(i - 12, 0)])
        d = W.unit(P[i])
        side = np.cross(d, go)
        S = (345, 250, 300, 225)[k % 4]
        c = P[i] + side * (80, -100, 30, -30)[k % 4] + d * (-30, 70, -50, 90)[k % 4]
        up = W.unit(d + side * -0.45)                          # they lean into the turn
        out.append((c, go, up, S, k % 3, math.sin(k * 1.15)))
        s += S * 0.92
        k += 1
    return out


FLOCK = flock()


def build(w):
    w.part = "bats"                                            # one river, each bat all one colour so its outline carries
    for c, go, up, S, team, beat in FLOCK:
        flier(w, c, go, up, S, W.TEAMS[team], W.TEAMS[team], beat)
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
    w.part = "stump"                                           # stalagmites, ringed as they grew
    line = np.array([road(t) for t in np.linspace(0, 1, 200)])
    stumps = [d for d in W.fibonacci(40) if np.linalg.norm(line - d * 520, axis=1).min() > 175][:16]
    for k, d in enumerate(stumps):
        tall = 120 + 45 * (k % 3)
        turned(w, d * 432, d, [(0, 62), (0.25 * tall, 40), (0.7 * tall, 24), (tall, 9)], lambda t, k=k: W.BLUE if int(t * 9) % 3 == 2 else W.TEAMS[k % 3], 30, 36)
    w.part = "teeth"                                           # and what drips to make them, straight overhead
    for k, d in enumerate(stumps):
        long = 210 + 60 * (k % 3)
        turned(w, d * 1092, -d, [(0, 78), (0.25 * long, 48), (0.7 * long, 26), (long, 9)], lambda t, k=k: W.BLUE if int(t * 9) % 3 == 2 else W.TEAMS[k % 3], 46, 44)
    w.part = "floor"
    for d in W.fibonacci(900):
        if min(angle(d, s) for s in stumps) < 0.17:
            continue
        a = min(angle(d, s) for s in stumps)
        k = int(np.argmin([angle(d, s) for s in stumps]))
        w.plate(d * 444, d, W.unit(np.cross(stumps[k], d)), (28, 6, 38), W.TEAMS[k % 3] if 0.24 < a < 0.31 else W.BLUE)
    clear = [d for d in W.fibonacci(240) if min(angle(d, s) for s in stumps) > 0.2]
    for k, j in enumerate(Q.spaced(np.array(clear) * 440, 110)):
        w.sow(clear[j] * 446, clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(260) if all(angle(x, s) > 0.18 for s in stumps) and all(angle(x, m) > a + 0.1 for m, a in MOUTHS)][:44]:
        w.sow(d * (WALL - 8), -d, W.WATER)
    Q.open_lane(w, STARTS, 100)


STARTS = ((9, 700, 0),)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


_r = lambda t: road(t)
_n = W.unit(_r(0.62))
SHOTS = {
    "whole": {"azimuth": -104, "elevation": -57, "radius": 1010, "distance": 1.04, "centreOrigin": True, "fov": 48},
    "stream": eye(_r(0.40) + W.unit(_r(0.40)) * 210, _r(0.54), W.unit(_r(0.5)), 92),
    "beside": eye(_n * 960 - 330 * W.unit(_r(0.66) - _r(0.60)), _n * 640, W.unit(_r(0.66) - _r(0.60)), 92),
    "out": eye(_r(0.74) - W.unit(_r(0.74)) * 170, _r(0.97), W.unit(_r(0.8)), 96),
}
PARTS = {"nucleus": "Broomsticks", "cytoplasm": ("Roost", "funnel"), "sky": "Cavemouth"}
FLORA = [
    {"species": "GlowThreads", "element": "Space", "count": 6, "cap": 9, "sites": W.WATER, "scale": 1.3},
    {"species": "GhostBells", "element": "Time", "count": 8, "cap": 10, "sites": W.BED, "scale": 1.3},
    {"species": "CaveFlower", "element": "Mass", "count": 8, "cap": 10, "sites": W.LEDGE, "scale": 1.6},
    {"species": "StarMoss", "element": "Charge", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 1.5},
    {"species": "FallFern", "element": "Charge", "count": 7, "cap": 9, "sites": W.WATER, "scale": 1.6},
]
FAUNA = [{"species": s, "element": e, "count": 5} for s, e in (
    ("Flittermouse", "Mass"), ("Flittermouse", "Charge"), ("Flittermouse", "Time"), ("Flittermouse", "Space"), ("Centipede", "Charge"), ("Firefly", "Time"))]
HIVES = []
