"""A roost: giant bats asleep on the roof of a cave, wrapped in their own wings, and six that have woken and let go."""
import math

import numpy as np

import quilt as Q
import world as W

KEY = "roost"
SEED = 103
NAME = "The Roost"
DESCRIPTION = "The roof of this cave is asleep. Bats as tall as towers hang from it by their toes, shoulder to shoulder, wrapped in their own wings. Six have woken early and are already in the air. Fly between the sleepers, follow a wing from thumb to tail, and try not to be the one who wakes the rest."
ORIGIN = {
    "maker": "living fauna: bats come home to one roof for so many years that the rock is worn to their feet",
    "today": "Flittermouse flies the dark here; nothing in the game goes home to sleep, so the world lays the sleepers",
    "needs": "fauna that keep hours: out hunting while the cell is quiet, and back to one roost when it fills",
}
JADE, RUBY, GOLD = W.TEAMS
WALL = 1100.0
AXIS = W.unit(np.array([0.18, 0.93, 0.33]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


MOUTHS = [(at(1.15, 0.6), 0.26), (at(-1.15, 3.3), 0.26), (at(0.12, 2.1), 0.22), (at(-0.15, 4.2), 0.22), (at(0.05, 6.1), 0.2)]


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


def sleeper(w, foot, down, face, H, fur, skin):
    """One asleep, hung by its toes from `foot`: two wings crossed over the front, and an upside-down face looking out below."""
    f = W.unit(face - down * (face @ down))
    r = np.cross(down, f)
    for e in (-1, 1):                                          # feet
        w.rod([foot + r * e * 0.045 * H, foot + r * e * 0.05 * H + down * 0.12 * H], 0.028 * H, 0.028 * H, 0.055 * H, W.BLUE, normal=f)
        for k in (-1, 0, 1):
            w.plate(foot + r * e * 0.045 * H + r * k * 0.02 * H + down * 0.012 * H, r, f, (0.016 * H, 9, 0.05 * H), W.BLUE)
    shape = [(0.11, 0.045), (0.20, 0.100), (0.33, 0.140), (0.47, 0.160), (0.60, 0.158), (0.71, 0.128)]
    n = 9
    for a in range(len(shape) - 1):                            # wings wrapped round: ribs of finger show between the panes
        (h0, r0), (h1, r1) = shape[a], shape[a + 1]
        for b in range(n):
            t = math.tau * (b + 0.5) / n
            o = f * math.cos(t) + r * math.sin(t)
            q0, q1 = foot + down * h0 * H + o * r0 * H, foot + down * h1 * H + o * r1 * H
            go = W.unit(q1 - q0)
            w.plate((q0 + q1) / 2, W.unit(o - go * (o @ go)), go, (math.tau * (r0 + r1) / 2 * H / n * 0.92, 10, np.linalg.norm(q1 - q0) * 0.94), skin if b not in (0, 3, 6) else fur)
    for e, lean in ((-1, 0.10), (1, -0.06)):                   # the leading fingers, crossed on the breast
        P = [foot + down * (0.71 - 0.56 * t) * H + W.unit(f + r * (e * (1.05 - 1.35 * t) + lean)) * float(np.interp(0.71 - 0.56 * t, [s[0] for s in shape], [s[1] for s in shape])) * 1.12 * H for t in np.linspace(0, 1, 14)]
        w.rod(P, 0.026 * H, 0.030 * H, 0.062 * H, W.BLUE, normal=f, fill=0.94)
    head(w, foot + down * 0.85 * H, W.unit(f + down * 0.15), W.unit(down - f * 0.15), 0.64 * H, fur, skin)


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


FAMILIES = [at(la, lo) for la, lo in ((0.62, 1.35), (0.55, 3.1), (0.60, 4.9), (-0.55, 0.25), (-0.60, 1.9), (-0.50, 5.2), (0.0, 3.25), (-0.95, 5.0), (1.35, 3.6))]


def sleepers():
    """[(place on the roof, height, family)]: each family packed close round its oldest, the rest of the roof left bare."""
    out = []
    for k, c in enumerate(FAMILIES):
        u, v = W.tangent_pair(c)
        for j in range(7):
            f, t = j * W.GOLDEN + k, 0.200 * math.sqrt(j)
            d = W.unit(c * math.cos(t) + (u * math.cos(f) + v * math.sin(f)) * math.sin(t))
            H = 480.0 - 40 * math.sqrt(j) - 34 * (j % 3)
            if any(angle(d, m) < a + 0.11 for m, a in MOUTHS) or any(angle(d, q) < 0.205 for q, *_ in out):
                continue
            out.append((d, H, k))
    return out


SLEEPERS = sleepers()
_t = np.arange(6) / 6 * math.tau
AWAKE = [W.unit(np.array([math.cos(a), 0.55 * math.sin(2 * a + 0.5), math.sin(a)]) @ W.frame([0.3, 0.2, 0.9], [0.5, 0.8, -0.1]).T) for a in _t]


def build(w):
    w.part = "awake"                                           # one after another round the cave, each at another moment of the beat
    for k, d in enumerate(AWAKE):
        go = AWAKE[(k + 1) % 6] - AWAKE[k - 1]
        flier(w, d * 640, go - d * (go @ d) * 0.9, d, 390.0, W.TEAMS[(k + 1) % 3], W.TEAMS[k % 3], (0.8, 0.35, -0.3, -0.6, -0.1, 0.5)[k])
    w.part = "asleep"
    for k, (d, H, fam) in enumerate(SLEEPERS):
        u, v = W.tangent_pair(FAMILIES[fam])
        out = W.unit(d - FAMILIES[fam] + 0.02 * u)             # every face looks out from its family
        sleeper(w, d * 1082, -d, out, H, W.TEAMS[fam % 3], W.TEAMS[(fam + 1 + k % 2) % 3])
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
    w.part = "stump"                                           # stalagmites under the bare roof, ringed as they grew
    stumps = [d for d in W.fibonacci(34) if min(angle(d, a) for a in AWAKE) > 0.2][:13]
    for k, d in enumerate(stumps):
        tall = 120 + 45 * (k % 3)
        turned(w, d * 432, d, [(0, 62), (0.25 * tall, 40), (0.7 * tall, 24), (tall, 9)], lambda t, k=k: W.BLUE if int(t * 9) % 3 == 2 else W.TEAMS[k % 3], 30, 36)
    w.part = "floor"                                           # soft drifts under every family, in rings where they have settled
    for d in W.fibonacci(900):
        a = [angle(d, f) for f in FAMILIES]
        k = int(np.argmin(a))
        if min(angle(d, s) for s in stumps) < 0.17:
            continue
        rise = 34 * math.exp(-(a[k] / 0.26) ** 2)
        w.plate(d * (443 + rise), W.unit(d + 0.5 * (d - FAMILIES[k]) * rise / 34), W.unit(np.cross(FAMILIES[k], d)), (28, 6, 38), W.TEAMS[k % 3] if a[k] < 0.36 and int(a[k] / 0.075) % 2 == 0 else W.BLUE)
    clear = [d for d in W.fibonacci(240) if min(angle(d, s) for s in stumps) > 0.2]
    for k, j in enumerate(Q.spaced(np.array(clear) * 440, 110)):
        w.sow(clear[j] * 446, clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(260) if all(angle(x, s) > 0.2 for s, *_ in SLEEPERS) and all(angle(x, m) > a + 0.1 for m, a in MOUTHS)][:44]:
        w.sow(d * (WALL - 8), -d, W.WATER)
    Q.open_lane(w, STARTS, 100)


STARTS = ((9, 700, 0),)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


_f = FAMILIES[2]
_u, _v = W.tangent_pair(_f)
_a = AWAKE[1]
_g = W.unit(AWAKE[2] - AWAKE[0])
_s, _h, _k = max(SLEEPERS, key=lambda q: min(angle(q[0], a) for a in AWAKE) + q[1] / 900)
_o = W.unit(_s - FAMILIES[_k] + 0.02 * W.tangent_pair(FAMILIES[_k])[0])
_o = W.unit(_o - _s * (_o @ _s))
SHOTS = {
    "whole": {"azimuth": -5, "elevation": -28, "radius": 1010, "distance": 1.04, "centreOrigin": True, "fov": 48},
    "awake": eye(_a * 1000 - _g * 60, _a * 640 + _g * 20, _g, 92),
    "family": eye(_s * 700 + _o * 390, _s * 800, -_s, 84),
    "among": eye(W.unit(FAMILIES[0] - 0.7 * W.tangent_pair(FAMILIES[0])[1]) * 760, FAMILIES[0] * 840, -FAMILIES[0], 84),
}
PARTS = {"nucleus": "Rootball", "cytoplasm": ("Dust", "clumps"), "sky": "Abyss"}
FLORA = [
    {"species": "GlowThreads", "element": "Space", "count": 9, "cap": 12, "sites": W.WATER, "scale": 1.3},
    {"species": "GhostBells", "element": "Time", "count": 8, "cap": 10, "sites": W.BED, "scale": 1.3},
    {"species": "CaveFlower", "element": "Mass", "count": 8, "cap": 10, "sites": W.LEDGE, "scale": 1.6},
    {"species": "StarMoss", "element": "Charge", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 1.5},
]
FAUNA = [{"species": s, "element": e, "count": 5} for s, e in (
    ("Flittermouse", "Mass"), ("Flittermouse", "Charge"), ("Flittermouse", "Time"), ("Flittermouse", "Space"), ("Centipede", "Charge"), ("Firefly", "Time"))]
HIVES = []
