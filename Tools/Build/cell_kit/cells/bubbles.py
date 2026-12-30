"""Soap bubbles, some just let go of the wand and one just gone.

A film of soap is thinnest at the top, where the water has run down out of it, and its colour is only its thickness: so the colours lie in bands,
and the bands swirl wherever somebody has breathed. Each bubble here is drawn by its bands alone and there is nothing between them.
"""
import math

import numpy as np

import land
import world as W

KEY = "bubbles"
SEED = 1009
NAME = "Blow Gently"
DESCRIPTION = "Soap bubbles as big as ships, thin enough to fly straight through, drifting up from a sea of froth. Dive in at a window, roll along a band of colour on the inside, and go out through the wand before the next one is blown."
ORIGIN = {
    "maker": "a spitter that wraps a breath of its own air and lets it go",
    "today": "a shell here is always solid (the diatoms, ECOSYSTEM 18)",
    "needs": "a skin that is only its own colour",
}
H = W.frame([0.44, 0.60, 0.67], [0.8, -0.5, 0.2])
G0 = 456.0
V, F = land.ball(4)                                              # a coarse ball is enough for one bubble
WANDS = [W.unit(H @ np.array(d, float)) for d in ((0.9, 0.2, 0.38), (-0.62, 0.70, 0.35), (-0.2, -0.85, 0.48))]
rng = np.random.default_rng(SEED)


def pack():
    """Where the bubbles hang: the large first, each clear of every other and of the wands."""
    got = []
    keep = [(d * 800 + e, r) for d in WANDS for e, r in ((np.zeros(3), 290),)]
    for R, count, gap in ((165, 5, 40), (112, 8, 26), (72, 16, 18), (40, 30, 14), (22, 44, 10)):
        n = tries = 0
        while n < count and tries < 6000:
            tries += 1
            d = W.unit(rng.normal(size=3))
            c = d * rng.uniform(G0 + R + 60, 1150 - R)
            if all(np.linalg.norm(c - p) > R + r + gap for p, r in got + keep):
                got.append((c, R))
                n += 1
    return got


BUBBLES = pack()


def film(w, c, R, up, k, warp=1.5, where=None, stretch=None):
    """Bands of one bubble. `up` is where the film is thinnest; `stretch` moves a point of the ball to where the breath has pushed it."""
    f = land.noise(SEED + 7 * k, 2.2)
    twist = 1.1 * f(V)
    x, y = W.tangent_pair(up)
    level = (V @ up) * 3.0 + warp * 0.55 * np.sin(2.0 * np.arctan2(V @ y, V @ x) + 3.0 * (V @ up) + twist) * np.sqrt(np.clip(1 - (V @ up) ** 2, 0, 1)) + 0.35 * twist
    gap = 0.48 if R > 140 else 0.66 if R > 90 else 0.95
    steps = np.arange(level.min() + gap * 0.4, level.max(), gap)
    for i, at in enumerate(steps):
        for run in land.lines(np.asarray(level), at, where=where, turns=4):
            if land.span(run) * R < 60:
                continue
            p = np.array([c + (q * R if stretch is None else stretch(q)) for q in run])
            shade = i % 4
            wide = (16, 9, 13, 7)[shade] * (1.0 if R > 90 else 0.75)
            w.part = "film"
            w.rod(p, wide, 4, 31 if R > 140 else 27 if R > 90 else 22, W.BLUE if shade == 3 else W.TEAMS[(shade + k) % 3], normal=lambda q: q - c, fill=0.93)


def glint(w, c, R, up, k):
    """The window of the room it was blown in, twice: once on the near skin, once upside down on the far one."""
    x, y = W.tangent_pair(up)
    side = W.unit(x * math.cos(k) + y * math.sin(k))
    for z in (1, -1):
        n0 = W.unit(up * 0.75 * z + side * 0.8 * z)
        a, b = W.tangent_pair(n0)
        w.part = "glint"
        for i in (-1, 1):
            for j in (-1, 1):
                n = W.unit(n0 + (a * i + b * j) * 0.115)
                w.plate(c + n * (R + 7), n, a, (0.19 * R, 4, 0.19 * R), W.BLUE)


def small(w, c, R, k):
    team = W.TEAMS[k % 3]
    w.part = "bead"
    n = 14 if R > 30 else 8
    for i, d in enumerate(W.fibonacci(n)):
        w.plate(c + d * R, d, W.tangent_pair(d)[0], (R * 0.52, 4, R * 0.52), W.BLUE if i % 3 == 0 else team)


def wand(w, k):
    """A hoop on a ridged stick, the film still in it and pushed out into the next bubble."""
    d = WANDS[k]
    team, other = W.TEAMS[k], W.TEAMS[(k + 1) % 3]
    a, b = W.tangent_pair(d)
    n = W.unit(a * math.cos(1.3 * k) + b * math.sin(1.3 * k) + 0.25 * d)       # the way the breath goes
    v = W.unit(d - n * (d @ n))
    s = np.cross(n, v)
    c = d * 820
    R = 138.0
    w.part = "hoop"
    w.rod([c + (v * math.cos(e) + s * math.sin(e)) * R for e in np.linspace(0, math.tau, 90)], 22, 17, 27, team, normal=lambda q: q - c, fill=0.94)
    for i in range(36):                                          # ridges that hold the soap
        e = math.tau * (i + 0.5) / 36
        o = v * math.cos(e) + s * math.sin(e)
        w.plate(c + o * (R + 14), o, n, (7, 10, 30), W.BLUE)
    w.part = "stick"
    w.rod([c - v * (R + 146), c - v * (820 - G0 + 20)], 24, 24, 34, lambda i, m: other if i % 3 == 0 else team, normal=n, fill=0.93)
    for i in range(9):
        w.plate(c - v * (R + 26 + 13 * i), v, s, (38, 5, 38), W.BLUE)

    def out(q):                                                  # the ball drawn out of the hoop: a neck at the hoop, round in front
        z = q @ n
        side = q - n * z
        if z < -0.62:
            return n * 0 + side / max(np.linalg.norm(side), 1e-9) * (R - 12)
        f = (z + 0.62) / 1.62
        r = (R - 12) * (1 - 0.18 * math.sin(math.pi * min(1, f * 2.2))) if f < 0.45 else 0
        big = 150.0
        ahead = n * (30 + 285 * f)
        w0 = math.sqrt(max(0, 1 - (2 * f - 1) ** 2)) * big
        body = max(w0, r)
        return ahead - n * 30 + side / max(np.linalg.norm(side), 1e-9) * body
    film(w, c, 150, n, 40 + k, 1.2, where=V @ n > -0.62, stretch=out)


def pop(w):
    """One that is gone: half the skin still there, the rest a ring of drops flying off."""
    c, R = BUBBLES[4]
    n0 = W.unit(-c + 220 * H[:, 0])
    film(w, c, R, W.unit(c), 4, 1.5, where=V @ n0 < 0.10)
    a, b = W.tangent_pair(n0)
    for i in range(54):
        e = math.tau * i / 54
        o = W.unit(a * math.cos(e) + b * math.sin(e) + n0 * (0.12 + 0.10 * math.sin(5 * e)))
        for j in range(3):
            q = R * (1.02 + 0.17 * j + 0.05 * math.sin(3.1 * i + j))
            w.part = "drop"
            w.plate(c + o * q, W.tangent_pair(o)[0], o, (8 - 2 * j, 6 - j, 21 - 5 * j), W.TEAMS[(i // 6 + j) % 3])


def froth(w):
    """The sea they come from: domes packed until each has five or six neighbours, a ridge of soap where two meet."""
    from scipy.spatial import SphericalVoronoi
    P = W.fibonacci(128) @ H.T
    P = W.unit(P + 0.055 * np.random.default_rng(SEED).normal(size=P.shape))
    sv = SphericalVoronoi(P, 1.0, np.zeros(3))
    sv.sort_vertices_of_regions()
    done = set()
    for k, reg in enumerate(sv.regions):
        u = P[k]
        tall = 26 + 30 * abs(math.sin(1.7 * k))
        team = W.TEAMS[k % 3]
        ring = sv.vertices[reg]
        for i in range(len(ring)):
            key = tuple(sorted((reg[i], reg[(i + 1) % len(ring)])))
            if key not in done:
                done.add(key)
                w.part = "ridge"
                if np.linalg.norm(ring[i] - ring[(i + 1) % len(ring)]) * G0 > 16:
                    w.rod([ring[i] * (G0 + 4), ring[(i + 1) % len(ring)] * (G0 + 4)], 8, 15, 30, W.BLUE, normal=lambda q: q, fill=0.93)
        w.part = "dome"
        for t, colour in ((0.30, W.BLUE), (0.66, team if k % 2 else W.BLUE)):
            for i in range(len(ring)):
                p0, p1 = ring[i], ring[(i + 1) % len(ring)]
                q = W.unit(u * t + (p0 + p1) / 2 * (1 - t))
                h = tall * math.sin(math.pi / 2 * min(1, t * 1.35))
                wide = np.linalg.norm(p1 - p0) * G0 * (1 - t)
                o = W.unit((p0 + p1) / 2 - u)
                if wide > 9:
                    w.plate(q * (G0 + h), W.unit(q + o * (1.0 - 0.9 * t)), np.cross(q, o), (24 if t < 0.5 else 17, 5, wide * 0.85), colour)
        if k % 5 == 0:
            w.sow(u * (G0 + tall + 6), u, (W.BED, W.WATER, W.CLIMB)[(k // 5) % 3])


def build(w):
    for k in range(3):
        wand(w, k)
    big = 0
    for k, (c, R) in enumerate(BUBBLES):
        if k == 4:
            pop(w)
        elif R > 60:
            glint(w, c, R, W.unit(c), k)
            film(w, c, R, W.unit(W.unit(c) + 0.35 * H[:, k % 3]), k)
        else:
            small(w, c, R, k)
    froth(w)
    land.first(w, "hoop", "stick", "glint", "film", "drop", "bead", "ridge")


def by(c, out, side, up, fov=88):
    c = np.asarray(c, float)
    u = W.unit(c)
    a, b = W.tangent_pair(u)
    return {"pos": (c + a * out + b * side + u * up).tolist(), "target": c.tolist(), "fov": fov, "up": u.tolist()}


SHOTS = {
    "whole": {"azimuth": 38, "elevation": 22, "radius": 940, "distance": 0.95, "centreOrigin": True, "fov": 56},
    "wand": by(WANDS[0] * 790, 330, 210, 60),
    "bubble": by(BUBBLES[0][0], 270, 130, 40),
    "inside": by(BUBBLES[1][0], 95, 0, 10, 100),
    "pop": by(BUBBLES[4][0], -250, 190, 50),
}
PARTS = {"nucleus": "Bathtime", "membrane": "Hewashesyoudry", "cytoplasm": ("Washday", "even"), "sky": "Well"}
FLORA = [
    {"species": "Lotus", "element": "Mass", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Calla", "element": "Time", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dragonfly", "Time", 7), ("Hummingbird", "Space", 5), ("Firefly", "Charge", 6), ("Beetle", "Mass", 4))]
HIVES = []
