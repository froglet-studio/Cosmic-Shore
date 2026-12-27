"""One track for a rolling ball, let go at the wall and never stopped: helter-skelters, loops, funnels and see-saw ramps.

Six runs start at gates high up. Each is an open gutter that a pilot can skim or fly inside: it winds down round a post, throws itself
round loops, swirls into a funnel and drops out of the bottom, and ends in a long banked sweep over the ground. The balls are still on
their way, each a cage of rings.
"""
import math

import numpy as np

import setting
import world as W

KEY = "marblerun"
SEED = 281
NAME = "Marble Run"
DESCRIPTION = "Six long runs for a rolling ball. Drop in at a gate, wind down round the post, go over in the loops, circle the funnel and shoot out of the bottom."
ORIGIN = {
    "maker": "creatures that roll themselves up and let go, and wore every road they took into a gutter",
    "today": "a grazer that rolls leaves no track, and mass does not wear away (ECOSYSTEM 41.3.3)",
    "needs": "ground that takes the shape of what passes over it most",
}
TILT = W.frame([0.61, 0.5, 0.6], [-0.4, 0.75, 0.2])
STARTS_AT = [TILT @ W.unit(np.array(v, float)) for v in ((0.1, 0, 1), (1, 0.12, 0), (0, 1, 0.12), (-1, 0, 0.1), (0.1, -1, 0), (0, 0.1, -1))]


def track(k):
    """Points of run k with the side the ball presses on: (place, floor) pairs, in the flat of a tangent plane bent onto the ball."""
    d = STARTS_AT[k]
    u, v = W.tangent_pair(d)
    spin = 1 if k % 2 else -1
    P, F = [], []

    def put(x, y, h, fx, fy, fh):
        c = W.unit(d + (u * x + v * y) / 700)
        P.append(c * h)
        F.append(W.unit(u * fx + v * fy + c * fh))

    # 1. the helter-skelter: down round a post, the gutter leaning in
    for t in np.linspace(0, 1, 260):
        a = spin * math.tau * 3 * t
        R = 100 + 30 * t
        put(R * math.cos(a), R * math.sin(a), 1100 - 330 * t, math.cos(a) * 0.55, math.sin(a) * 0.55, -1)
    a = spin * math.tau * 3
    end = np.array([math.cos(a), math.sin(a)]) * 130
    go = np.array([-math.sin(a), math.cos(a)]) * spin
    out = np.array([math.cos(a), math.sin(a)])
    # 2. two loops, one after another along the way it was going, each a step to the side
    at, h0 = end.copy(), 770.0
    for loop in range(2):
        for t in np.linspace(0, 1, 40):
            q = at + go * 70 * t
            put(*q, h0 - 14 * t, *(out * 0.2 * (1 - t)), -1)
        at, h0 = at + go * 70, h0 - 14
        R = 84 - 14 * loop
        for t in np.linspace(0, 1, 120):
            b = math.tau * t
            q = at + go * (R * math.sin(b) + 30 * t) + out * 62 * t
            put(*q, h0 + R * (1 - math.cos(b)), *(go * math.sin(b)), -math.cos(b))
        at = at + go * 30 + out * 62
    # 3. the long banked sweep that brings it back over the ground
    turn = 262.0
    centre = at + out * turn
    b0 = math.atan2(*(at - centre)[::-1])
    way = np.sign((at - centre)[0] * go[1] - (at - centre)[1] * go[0])
    for t in np.linspace(0, 1, 260):
        b = b0 + way * 4.4 * t
        r = turn * (1 - 0.34 * t)
        e = np.array([math.cos(b), math.sin(b)])
        put(*(centre + e * r), h0 - (h0 - 560) * t ** 0.9 + 26 * math.sin(9 * t) * (1 - t), *(e * 0.9), -1)
    funnel = (centre, b0 + way * 4.4, way, turn * 0.66)
    # 4. round the funnel and down the hole
    for t in np.linspace(0, 1, 260):
        b = funnel[1] + way * math.tau * 3.2 * t
        r = funnel[3] * (1 - t) ** 0.8 + 26
        e = np.array([math.cos(b), math.sin(b)])
        put(*(centre + e * r), 560 - 92 * t ** 1.6, *(e * 0.8), -1)
    return np.array(P), np.array(F), (d, u, v, centre)


def along(P, F, gap):
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    s = np.arange(gap / 2, L[-1], gap)
    f = lambda A, s: np.stack([np.interp(s, L, A[:, i]) for i in range(3)], 1)
    G = f(P, s + 4) - f(P, s - 4)
    return f(P, s), f(F, s), G, s


def gutter(w, k):
    P, F, (d, u, v, centre) = track(k)
    own = W.TEAMS[k % 3]                          # one run, one colour; its lips and posts are pale
    gap = 37.0
    Q, D, G, S = along(P, F, gap)
    for i, (q, f, g) in enumerate(zip(Q, D, G)):
        g = W.unit(g)
        f = W.unit(f - g * (f @ g))
        side = np.cross(g, f)
        R = 31
        for m, a in enumerate((-1.25, -0.42, 0.42, 1.25)):      # a gutter of four staves and two pale lips
            n = f * math.cos(a) + side * math.sin(a)
            w.part = "gutter"
            w.plate(q + n * R, n, g, (24, 6, gap * 0.93), own)
        for sgn in (-1, 1):
            w.part = "lip"
            n = f * math.cos(1.9) + side * sgn * math.sin(1.9)
            w.plate(q + n * (R + 3), n, g, (10, 10, gap * 0.95), W.BLUE if i % 6 else own)
        if i % 11 == 4:                                           # a strap round the outside
            w.part = "strap"
            for a in np.linspace(-1.5, 1.5, 7):
                n = f * math.cos(a) + side * math.sin(a)
                w.plate(q + n * (R + 9), n, np.cross(g, n), (12, 5, 15), W.TEAMS[(k + 2) % 3])
        if i % 26 == 13:
            w.sow(q + f * (R + 16), f, W.BASKET)
        if i % 31 == 7:                                          # a ball on its way
            w.part = "ball"
            c = q - f * 2
            for axis, n in ((g, 10), (side, 10)):
                w.ring(c, axis, 17, 7, 5, n, W.TEAMS[(k + 2) % 3])
    post(w, k, d, own)


def post(w, k, d, own):
    """What the first part winds round: a braided post with a gate at the top."""
    w.part = "post"
    u, v = W.tangent_pair(d)
    for s in range(3):
        pts = [d * h + (u * math.cos(h / 60 + math.tau * s / 3) + v * math.sin(h / 60 + math.tau * s / 3)) * (22 + 26 * math.exp(-((h - 455) / 60) ** 2)) for h in np.linspace(452, 1128, 60)]
        w.rod(pts, 13, 9, 34, (own, own, W.BLUE)[s], normal=lambda q, d=d: q - d * (q @ d))
    w.part = "gate"
    for r, n in ((70, 14), (118, 22)):
        w.ring(d * 1140, d, r, 14, 10, n, own)
    for i in range(6):
        a = math.tau * i / 6
        g = u * math.cos(a) + v * math.sin(a)
        w.plate(d * 1140 + g * 94, d, g, (10, 7, 34), W.BLUE)
    w.sow(d * 1120, d, W.LEDGE)


def ground(w):
    """Under the runs: rings of a target round every hole, and lanes that lead from one hole to the next."""
    w.part = "ground"
    H = np.array([W.unit(STARTS_AT[k] + (track(k)[2][1] * track(k)[2][3][0] + track(k)[2][2] * track(k)[2][3][1]) / 700) for k in range(6)])
    for i, d in enumerate(W.fibonacci(1500)):
        near = np.arccos(np.clip(H @ d, -1, 1))
        k = int(near.argmin())
        a = near[k]
        ring = int(a / 0.088)
        if ring == 0:
            continue
        g = W.unit(H[k] - d * (H[k] @ d))
        w.plate(d * 440, d, np.cross(d, g) if ring % 2 else g, (15, 6, 34), W.BLUE if ring % 2 == 0 else W.TEAMS[k % 3])
        if i % 27 == 0:
            w.sow(d * 448, d, W.BED if i % 2 else W.CLIMB)


def spare(w):
    """The rest of the bag, tipped out: glass marbles with a twist in each, some big enough to go through."""
    e = setting.Empty(w, W.unit(np.array([math.cos(math.radians(26)) * 0.5, math.sin(math.radians(26)), math.cos(math.radians(26)) * 0.866])), 330)
    w.part = "marble"
    for k, p in enumerate(e.places(23, 115, 330)):
        q = W.unit(p)
        n = W.unit(q * math.cos(2.2 * k) + W.tangent_pair(q)[k % 2] * math.sin(2.2 * k))
        setting.marble(w, p, n, min(108, 0.80 * float(e.clear(p)[0])), W.TEAMS[k % 3])


def build(w):
    for k in range(6):
        gutter(w, k)
    spare(w)
    ground(w)


def near(k, i, off, j, fov=86):
    P, F, _ = track(k)
    g = W.unit(P[i + 2] - P[i])
    p = P[i] - F[i] * off + np.cross(g, F[i]) * off * 0.5
    return {"pos": p.tolist(), "target": P[j].tolist(), "fov": fov, "up": (-F[i]).tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "skelter": near(0, 40, 90, 190),
    "loops": near(1, 300, 290, 400),
    "gutter": near(2, 640, 60, 700, 92),
    "funnel": near(3, 860, 190, 1000),
}
PARTS = {"nucleus": "Carousel", "membrane": "Marblerun", "cytoplasm": ("Spore", "even"), "sky": "Switchback"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.0},
    {"species": "Fiddlehead", "element": "Time", "count": 7, "cap": 10, "sites": W.CLIMB, "scale": 0.5},
    {"species": "BeardLichen", "element": "Time", "count": 7, "cap": 10, "sites": W.BASKET, "scale": 0.5},
    {"species": "Thistledown", "element": "Time", "count": 4, "cap": 5, "sites": W.LEDGE, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Armadillo", "Mass"), ("Beetle", "Mass"), ("Swift", "Charge"), ("Dragonfly", "Time"), ("Silkmoth", "Space"), ("StarMole", "Time"))]
HIVES = []
