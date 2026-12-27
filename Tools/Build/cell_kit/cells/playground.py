"""A playground on a world small enough to swing right round: swings caught at every height, helter slides, roundabouts, seesaws, climbing domes.

Everything here goes and comes back. A swing's chain is always the same length, so the seats on one frame are one circle drawn at three moments.
"""
import math

import numpy as np

import land
import world as W

KEY = "playground"
SEED = 911
NAME = "Playtime"
DESCRIPTION = "Swings, helter-skelter slides, seesaws and climbing domes, on a world small enough to swing right over the top of. Spin down a slide, thread a dome, and duck under the swings before they come back."
ORIGIN = {
    "maker": "young creatures of every kind, who wear their paths into whatever they climb",
    "today": "creatures move for food and for safety, never for fun (ECOSYSTEM 20)",
    "needs": "a mood called play",
}
H = W.frame([0.35, 0.5, 0.79], [0.9, -0.3, 0.0])
G0 = 462.0
SPOTS = [W.unit(H @ d) for d in W.fibonacci(14)]
KIND = ["slide", "swing", "dome", "seesaw", "slide", "round", "swing", "dome", "slide", "swing", "seesaw", "slide", "round", "swing"]


def post(w, p, q, wide, team, out, step=60):
    w.rod([np.asarray(p), np.asarray(q)], wide, wide, step, team, normal=lambda _c: out, fill=0.97)


def swing(w, d, k):
    a, b = W.tangent_pair(d)
    e = 1.1 * k
    a, b = a * math.cos(e) + b * math.sin(e), b * math.cos(e) - a * math.sin(e)
    team, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    tall, wide = 330.0, 190.0
    top = d * (G0 + tall)
    w.part = "frame"
    w.rod([top - a * (wide + 14), top + a * (wide + 14)], 18, 18, 58, team, normal=lambda _c: d, fill=0.98)
    for g in (-1, 1):
        for h in (-1, 1):
            foot = W.unit(d * G0 + a * g * (wide + 30) + b * h * 125) * (G0 + 2)
            post(w, top + a * g * wide - d * 14 + b * h * 9, foot, 17, team, a)
        p = d * (G0 + 0.46 * tall) + a * g * (wide + 16)
        w.rod([p - b * 62, p + b * 62], 11, 11, 50, trim, normal=lambda _c: d, fill=0.95)
    for i, at in enumerate((-118, 0, 118)):
        th = (1.12, -0.35, -1.25)[(i + k) % 3]
        L = 215.0
        hang = -d * math.cos(th) + b * math.sin(th)
        seat = top + a * at + hang * L
        w.part = "chain"
        for g in (-1, 1):
            for s in range(9):                                   # a chain: each link turned a quarter from the last
                q = 14 + (L - 18) * (s + 0.5) / 9
                w.plate(top + a * (at + g * 27) + hang * q, a if s % 2 else np.cross(a, hang), hang, (8, 4, 20), W.BLUE)
        w.part = "seat"
        w.plate(seat, hang, a, (34, 9, 74), trim)
        w.plate(seat + np.cross(a, hang) * 20 - hang * 5, W.unit(hang + 0.6 * np.cross(a, hang)), a, (10, 6, 66), team)


def slide(w, d, k):
    """A helter-skelter: a striped tower with a chute wound down the outside of it."""
    a, b = W.tangent_pair(d)
    team, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    tall, turns, R = 400.0, 2.6, 112.0
    w.part = "tower"
    n = 10
    for j in range(9):
        q = j / 9
        r = 58 - 16 * q
        for i in range(n):
            if (i + j) % 5 == 4:
                continue
            e = math.tau * i / n
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(d * (G0 + tall * (q + 0.055)) + o * r, o, d, (math.tau * r / n * 0.9, 7, tall / 9 * 0.92), team if (i + j) % 5 < 2 else W.BLUE)
    w.part = "chute"
    m = 62
    for s in range(m):
        q = (s + 0.5) / m
        e = math.tau * turns * q + k
        o = a * math.cos(e) + b * math.sin(e)
        t = b * math.cos(e) - a * math.sin(e)
        rr = R + 14 * q
        go = W.unit(t * math.tau * turns * rr - d * (tall * 0.93))
        up = W.unit(np.cross(go, o) if np.cross(go, o) @ d > 0 else np.cross(o, go))
        c = d * (G0 + 12 + tall * 0.93 * (1 - q)) + o * rr
        long = math.hypot(math.tau * turns * rr, tall * 0.93) / m
        w.plate(c, up, go, (44, 7, long * 0.97), trim)
        for g in (-1, 1):
            w.plate(c + o * g * 31 + up * 13, W.unit(o * g - up * 0.6), go, (30, 6, long * 0.97), trim if s % 6 else W.BLUE)
    w.part = "roof"                                              # a pointed roof on four posts, and a flag
    crown = d * (G0 + tall + 74)
    for i in range(4):
        e = math.tau * (i + 0.5) / 4
        o = a * math.cos(e) + b * math.sin(e)
        post(w, d * (G0 + tall + 4) + o * 44, crown + o * 44, 9, W.BLUE, o)
    for i in range(12):
        e = math.tau * i / 12
        o = a * math.cos(e) + b * math.sin(e)
        p, q = crown + o * 88 + d * 4, crown + o * 9 + d * 92
        for f in (0.27, 0.74):
            w.plate(p + (q - p) * f, np.cross(q - p, np.cross(d, o)), q - p, (math.tau * (88 - 79 * f) / 12 * 0.88, 7, 54), team if i % 2 else trim)
    post(w, crown + d * 96, crown + d * 150, 8, W.BLUE, a, 40)
    w.plate(crown + d * 134 + a * 34, b, a, (30, 6, 56), team)
    w.sow(crown + d * 96 + b * 14, d, W.BASKET)


def dome(w, d, k):
    a, b = W.tangent_pair(d)
    F = np.array([a, b, d]).T
    V, T = land.ball(1)
    team, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    R = 188.0
    c = d * (G0 - 22)
    seen = {}
    for t in T:
        for i, j in ((0, 1), (1, 2), (2, 0)):
            seen[tuple(sorted((int(t[i]), int(t[j]))))] = 1
    w.part = "dome"
    for i, j in seen:
        p, q = F @ V[i], F @ V[j]
        if min(V[i][2], V[j][2]) < 0.02:
            continue
        p, q = c + p * R, c + q * R
        go = W.unit(q - p)
        w.rod([p + go * 13, q - go * 13], 13, 13, 50, team if (V[i][2] + V[j][2]) / 2 > 0.55 else trim, normal=lambda x: x - c, fill=0.97)
    w.part = "knot"
    for v in V:
        if v[2] >= 0.02:
            o = F @ v
            w.plate(c + o * R, o, W.tangent_pair(o)[0], (24, 15, 24), W.BLUE)
    w.part = "net"                                               # a rope net hung inside the dome, spun like a web
    for r in (45, 85, 125):
        w.rod([c + d * (62 + 0.25 * r) + (a * math.cos(e) + b * math.sin(e)) * r for e in np.linspace(0, math.tau, 25)], 6, 6, 26, W.BLUE, normal=lambda _c: d, closed=True, fill=0.85)


def seesaw(w, d, k):
    a, b = W.tangent_pair(d)
    team, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    for i, (at, tip) in enumerate(((-92, 0.30), (0, -0.30), (92, 0.12))):
        hub = d * (G0 + 84) + b * at
        x = a * math.cos(tip) + d * math.sin(tip)
        u = np.cross(b, x)
        u = u if u @ d > 0 else -u
        w.part = "plank"
        for s in range(-4, 5):
            if s:
                w.plate(hub + u * 14 + x * (s - 0.5 * np.sign(s)) * 57, u, x, (38, 10, 54), team if abs(s) < 3 else trim)
        w.part = "handle"
        for g in (-1, 1):
            p = hub + x * g * 166 + u * 20
            w.rod([p - b * 14, p - b * 14 + u * 34, p + b * 14 + u * 34, p + b * 14], 7, 7, 26, W.BLUE, normal=lambda _c, x=x: x, fill=0.92)
            tyre = W.unit(hub + x * g * 200 - d * 60) * (G0 + 2)  # half a tyre in the ground under each end
            o = W.unit(tyre)
            w.rod([tyre + (x * math.cos(e) + o * math.sin(e)) * 24 for e in np.linspace(0, math.pi, 9)], 22, 10, 18, trim, normal=lambda q, t=tyre: q - t, fill=0.9)
        w.part = "frame"
        for g in (-1, 1):
            for h in (-1, 1):
                post(w, hub + b * g * 25, d * (G0 + 2) + b * (at + g * 25) + a * h * 46, 12, W.BLUE, b, 50)


def roundabout(w, d, k):
    a, b = W.tangent_pair(d)
    team, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    u = W.unit(d + 0.10 * a)
    x, y = W.tangent_pair(u)
    c = d * (G0 + 48)
    R = 165.0
    w.part = "deck"
    for j, (r0, r1, n) in enumerate(((24, 72, 8), (76, 120, 16), (124, 165, 16))):
        for i in range(n):
            e = math.tau * (i + 0.5) / n
            o = x * math.cos(e) + y * math.sin(e)
            w.plate(c + o * (r0 + r1) / 2, u, o, (math.tau * (r0 + r1) / 2 / n * 0.88, 9, r1 - r0), (team, trim)[int(e / math.tau * 8) % 2])
    w.part = "frame"
    post(w, d * G0, c + u * 128, 22, W.BLUE, x)
    w.part = "rail"
    for i in range(8):                                           # hoops to hang on to, from the hub over to the rim
        e = math.tau * i / 8
        o = x * math.cos(e) + y * math.sin(e)
        t = np.cross(u, o)
        w.rod([c + u * 120 + o * 14, c + u * 122 + o * 90, c + u * 96 + o * 140, c + u * 10 + o * 156], 11, 11, 40, trim if i % 2 else team, normal=lambda _q, t=t: t, fill=0.95)
    w.rod([c + u * 98 + (x * math.cos(e) + y * math.sin(e)) * 152 for e in np.linspace(0, math.tau, 41)], 11, 11, 44, W.BLUE, normal=lambda _c: u, closed=True, fill=0.9)


def ground(w):
    """Soft matting in rounds of colour under each thing to play on, with hopscotch and chalk between."""
    S = np.array(SPOTS)
    for i, p in enumerate(W.fibonacci(1150)):
        dots = S @ p
        k = int(dots.argmax())
        t = math.acos(min(1, dots[k])) * G0
        g = W.unit(np.cross(S[k], p) + 1e-6)
        w.part = "mat"
        ring = int(t // 52)
        w.plate(p * (G0 - 7), p, g, (31, 6, 37), W.TEAMS[(k + 2) % 3] if ring == 3 else W.TEAMS[(k + 1) % 3] if ring == 1 and k % 2 else W.BLUE)
        if t > 178 and i % 11 == 0:
            w.sow(p * (G0 - 2), p, (W.BED, W.CLIMB, W.WATER)[i // 11 % 3])


def tunnels(w):
    """Play tubes, wide enough to fly: each comes up out of the matting, climbs over its neighbours, and goes down again a third of the world away."""
    for k in (1, 3):
        p, q = W.unit(SPOTS[k] + SPOTS[k + 3]), W.unit(SPOTS[k + 6] + SPOTS[(k + 9) % 14])
        side = W.unit(np.cross(p, q))
        pts = []
        for x in np.linspace(0, 1, 60):
            d = W.unit(p * math.sin((1 - x) * 1.2) + q * math.sin(x * 1.2) + side * 0.30 * math.sin(math.tau * x))
            for _ in range(6):                                   # it goes round whatever stands in its way
                for s in SPOTS:
                    t = math.acos(max(-1, min(1, float(d @ s))))
                    if t < 0.44:
                        d = W.unit(d + W.unit(d - s * (d @ s)) * (0.44 - t))
            pts.append(d * (G0 + 40 + 190 * math.sin(math.pi * x) ** 0.8))
        for _ in range(4):
            pts[1:-1] = [(pts[i - 1] + pts[i] * 2 + pts[i + 1]) / 4 for i in range(1, len(pts) - 1)]
        w.part = "tube"
        land.tube(w, pts, lambda f: 42, 9, 40, lambda j, i, n, k=k: None if (i + j // 2) % 5 == 0 and j % 4 > 1 else W.TEAMS[k % 3] if j % 4 < 2 else W.BLUE, 7, 0.93, 0.92)


def ropes(w):
    """Two skipping ropes turning right round the world, one up and one down, strung with beads."""
    for k in range(2):
        x, y = (H[:, 0], H[:, 1]) if k == 0 else (H[:, 1], H[:, 2])
        n = np.cross(x, y)
        run = [W.unit(x * math.cos(e) + y * math.sin(e) + n * 0.22 * math.sin(3 * e)) * (1030 + 40 * math.cos(3 * e)) for e in np.linspace(0, math.tau, 181)]
        w.part = "rope"
        p = W.resample(np.array(run), 46)
        for i, (a, b) in enumerate(zip(p[:-1], p[1:])):
            fat = i % 4 == 0
            w.plate((a + b) / 2, a, b - a, (26 if fat else 13, 26 if fat else 13, 41), W.TEAMS[(k + i // 4) % 3] if fat else W.BLUE)


def balls(w):
    """Balls somebody has kicked too high. Each is panels round an open middle."""
    for k in range(9):
        d = W.unit(H @ W.fibonacci(9)[k] + 0.35 * np.array([math.sin(3 * k), math.cos(2 * k), 0.2]))
        c, R = d * (960 + 70 * math.sin(2.2 * k)), 54 + 14 * (k % 3)
        w.part = "ball"
        for j, o in enumerate(W.fibonacci(38)):
            band = int((math.atan2(o[1], o[0]) / math.tau + 0.5) * 6) % 6
            w.plate(c + o * R, o, W.unit(np.array([0, 0, 1.0]) - o * o[2]), (R * 0.46, 7, R * 0.46), (W.TEAMS[k % 3], W.BLUE)[band % 2])


def build(w):
    make = {"slide": slide, "swing": swing, "dome": dome, "seesaw": seesaw, "round": roundabout}
    for k, kind in enumerate(KIND):
        make[kind](w, SPOTS[k], k)
    tunnels(w)
    ropes(w)
    balls(w)
    ground(w)
    land.first(w, "seat", "chute", "plank", "roof", "deck", "frame", "handle", "rail", "chain", "tower", "dome", "tube", "rope", "ball")


def by(k, p, q, r, tr, fov=88):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    return {"pos": (d * r + a * p + b * q).tolist(), "target": (d * tr).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 24, "radius": 900, "distance": 0.95, "centreOrigin": True, "fov": 52},
    "swing": by(1, 330, 300, 690, 660, 84),
    "slide": by(4, 300, 190, 830, 720, 86),
    "round": by(5, -270, 200, 680, 540, 84),
    "dome": by(7, 260, 260, 640, 540, 84),
}
PARTS = {"nucleus": "Icecreamvan", "membrane": "Bigdipper", "cytoplasm": ("Parade", "streams"), "sky": "Bigwheel"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Blowball", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Lupin", "element": "Charge", "count": 4, "cap": 7, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hare", "Time", 6), ("Jerboa", "Charge", 5), ("Swallow", "Space", 6), ("Beetle", "Mass", 5), ("Hummingbird", "Charge", 4))]
HIVES = []
