"""A pinball table bent right round a ball: bumpers in clusters, flippers either side of a drain, wire ramps overhead, and the balls in play.

A bumper is a post, a skirt and a wide cap. A ramp is two rails and a run of hoops on a closed line, high enough to pass over everything.
Each ball is a hollow shell, caught on its way with the places it has just been marked behind it.
"""
import math

import numpy as np

import detail
import world as W

KEY = "pinball"
SEED = 479
NAME = "Multiball"
DESCRIPTION = "A pinball table goes right round the world with every ball in play. Weave the bumpers, shoot the wire ramps from end to end, and mind the flippers."
ORIGIN = {
    "maker": "a reef that throws back whatever touches it, and grows where it is touched most",
    "today": "a prism that is struck breaks or is taken, and never pushes back (ECOSYSTEM 41.3.3)",
    "needs": "a tissue with a spring in it",
}
F = W.frame([0.24, 0.90, 0.36], [0.94, -0.13, -0.31])
CLUSTERS = [W.unit(d) for d in (F @ np.array(W.fibonacci(6)).T).T]


def ringed(w, d, a, r, R, m, wide, thick, team, tilt=0.0, k=0.94):
    b = np.cross(d, a)
    for i in range(m):
        e = math.tau * (i + 0.5) / m
        o = a * math.cos(e) + b * math.sin(e)
        w.plate(d * r + o * R, W.unit(o * math.cos(tilt) + d * math.sin(tilt)), np.cross(d, o), (wide, thick, 2 * R * math.tan(math.pi / m) * k), team(i) if callable(team) else team)


def bumper(w, d, S, team, trim, foot=452):
    a, b = W.tangent_pair(d)
    w.part = "bumper"
    ringed(w, d, a, foot + 10 * S, 66 * S, 14, 20 * S, 8, trim, 0.9)          # skirt
    for q in range(2):
        ringed(w, d, a, foot + (32 + 34 * q) * S, 42 * S, 10, 32 * S, 7, lambda i: W.BLUE if (i + q) % 2 else trim)
    w.part = "cap"
    ringed(w, d, a, foot + 92 * S, 86 * S, 16, 22 * S, 9, team, 0.0)
    ringed(w, d, a, foot + 107 * S, 70 * S, 14, 30 * S, 8, team, 1.25)
    ringed(w, d, a, foot + 114 * S, 41 * S, 10, 25 * S, 8, trim, 1.40)
    ringed(w, d, a, foot + 117 * S, 17 * S, 6, 20 * S, 8, team, 1.5)


def clusters(w):
    for k, c in enumerate(CLUSTERS):
        a, b = W.tangent_pair(c)
        team, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
        if k % 2 == 0:                                           # three bumpers, and one raised in the middle of them
            for i in range(3):
                e = math.tau * i / 3 + 0.4 * k
                d = W.unit(c * 452 + (a * math.cos(e) + b * math.sin(e)) * 158)
                bumper(w, d, 1.12, W.TEAMS[(k + i) % 3], W.TEAMS[(k + i + 1) % 3])
            bumper(w, c, 1.25, trim, team, 610)
            w.part = "post"
            for i in range(4):
                ringed(w, c, a, 470 + 38 * i, 22, 6, 34, 6, W.BLUE)
        else:                                                    # two flippers over a drain, slings either side, targets behind
            w.part = "flipper"
            for s in (-1, 1):
                piv = c * 500 + a * s * 232
                v = W.unit(-a * s - b * (0.55 if s > 0 else -0.35))
                x = W.unit(np.cross(c, v))
                for q in range(5):                               # broad at the pin and round at the tip
                    wide = 74 - 11 * q
                    p = piv + v * 43 * q
                    for h in (-1, 1):
                        w.plate(p + x * h * wide / 2, x, v, (56, 11, 42), team)
                    w.plate(p + c * 32, c, v, (wide * 0.92, 8, 41), trim)
                w.part = "pin"
                for i in range(8):
                    e = math.tau * i / 8
                    o = v * math.cos(e) + x * math.sin(e)
                    w.plate(piv - v * 6 + o * 48, o, c, (35, 9, 72), W.BLUE)
                w.part = "sling"
                q0, q1, q2 = c * 474 + a * s * 320 - b * 30, c * 474 + a * s * 236 + b * 130, c * 474 + a * s * 330 + b * 160
                for h in (0, 1, 2):
                    for p, q in ((q0, q1), (q1, q2), (q2, q0)):
                        up = c * 23 * h
                        n = 3
                        for j in range(n):
                            z = p + (q - p) * (j + 0.5) / n + up
                            w.plate(z, np.cross(q - p, c), q - p, (15, 9, np.linalg.norm(q - p) / n * 0.93), trim if h != 1 else team)
                w.part = "flipper"
            w.part = "target"
            for i in range(7):
                g = (i - 3) * 0.105
                d = W.unit(c + b * 0.62 + a * g * 1.4)
                back = W.unit(b - d * (b @ d))
                if i in (2, 5):                                  # already down
                    w.plate(d * 459, d, back, (50, 7, 60), W.BLUE)
                    continue
                w.plate(d * 488, back, d, (50, 10, 66), W.TEAMS[(k + i) % 3])
                w.plate(d * 497 - back * 9, back, d, (26, 6, 26), W.BLUE)
        w.sow(c * 458 + a * 60 + b * 210, c, W.BED)
        w.sow(c * 458 - a * 80 - b * 230, c, W.WATER)
        w.sow(c * 640 + b * 120, b, W.CLIMB)
        w.sow(W.unit(c * 452 + a * 250) * 640, a, W.LEDGE)


def ramp(axis, lat, wob, r0, dr, phase):
    axis = W.unit(np.array(axis, float) @ F.T)
    u, v = W.tangent_pair(axis)
    P = []
    for t in np.linspace(0, math.tau, 900, endpoint=False):
        l = lat + wob * math.sin(2 * t + phase)
        P.append(((u * math.cos(t) + v * math.sin(t)) * math.cos(l) + axis * math.sin(l)) * (r0 + dr * math.sin(3 * t + phase)))
    return np.array(P)


RAMPS = [ramp((0.2, 1, 0.1), 0.15, 0.32, 760, 40, 0.4), ramp((1, 0.1, 0.3), -0.10, 0.30, 890, 40, 2.0), ramp((-0.2, 0.3, 1), 0.05, 0.34, 1020, 40, 4.0)]


def along(P):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[P, P[:1]], axis=0), axis=1))]

    def f(s):
        s = s % d[-1]
        Q = np.r_[P, P[:1]]
        p = np.array([np.interp(s, d, Q[:, i]) for i in range(3)])
        q = np.array([np.interp((s + 4) % d[-1], d, Q[:, i]) for i in range(3)])
        t = W.unit(q - p)
        up = W.unit(p - t * (p @ t))
        return p, t, up, np.cross(t, up)
    return f, d[-1]


def ramps(w):
    for k, P in enumerate(RAMPS):
        f, L = along(P)
        team = W.TEAMS[k]
        n = round(L / 44)
        w.part = "wire"
        for i in range(n):
            p, t, up, x = f(L * i / n)
            for e in (0.72, -0.72, 2.0, -2.0):                   # four wires: two to run on, two to hold the ball in
                o = -up * math.cos(e) + x * math.sin(e)
                w.plate(p + o * 50, o, t, (8, 8, L / n * 0.94), team if abs(e) < 1 else W.BLUE)
        n = round(L / 170)
        w.part = "hoop"
        for i in range(n):
            p, t, up, x = f(L * (i + 0.5) / n)
            for g in range(9):                                   # open at the top
                e = -2.35 + 4.7 * (g + 0.5) / 9
                o = -up * math.cos(e) + x * math.sin(e)
                w.plate(p + o * 61, o, np.cross(t, o), (13, 8, 61 * 4.7 / 9 * 0.94), team)


def ball(w, c, R, team, v, trail):
    w.part = "ball"
    n = 92
    for i, p in enumerate(W.fibonacci(n)):
        if p @ W.unit(v) < -0.90:
            continue                                             # a way in at the back
        a, _ = W.tangent_pair(p)
        s = R * math.sqrt(4 * math.pi / n) * 0.80
        w.plate(c + p * R, p, a, (s, 7, s), W.BLUE if p @ W.unit(c) > 0.35 else team)
    w.part = "trail"
    for q, (p, t) in enumerate(trail):
        a, b = W.tangent_pair(t)
        rr = R * (0.86 - 0.11 * q)
        m = max(6, round(math.tau * rr / 34))
        for i in range(m):
            if (i + q) % 3 == 0:
                continue
            e = math.tau * i / m
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(p + o * rr, o, t, (11, 5, 34 - 3 * q), team)


def balls(w):
    for k, (r, s, back) in enumerate(((0, 0.18, 0), (1, 0.55, 0), (2, 0.85, 0), (2, 0.35, 0))):
        f, L = along(RAMPS[r])
        p, t, up, x = f(L * s)
        ball(w, p, 41, W.TEAMS[(r + 1) % 3], t, [(f(L * s - 74 - 52 * q)[0], f(L * s - 74 - 52 * q)[1]) for q in range(5)])
    for k in range(4):                                           # and four that are off the table, bouncing
        c0, c1 = CLUSTERS[k], CLUSTERS[(k + 2) % 6]
        g = math.acos(np.clip(c0 @ c1, -1, 1))
        side = W.unit(np.cross(c0, c1) + 1e-6)

        def on(u):
            return W.unit((c0 * math.sin((1 - u) * g) + c1 * math.sin(u * g)) / math.sin(g) + side * 0.12) * (560 + 330 * math.sin(math.pi * u))
        u = 0.46 + 0.06 * k
        ball(w, on(u), 112, W.TEAMS[k % 3], on(u + 0.02) - on(u), [(on(u - 0.16 - 0.055 * q), W.unit(on(u - 0.14 - 0.055 * q) - on(u - 0.17 - 0.055 * q))) for q in range(4)])


def table(w):
    """The playfield: arrows and lanes laid toward the nearest cluster, with lamps let into it."""
    room = detail.Room(w)
    C = np.array(CLUSTERS)
    w.part = "field"
    for k, c in enumerate(CLUSTERS):
        a, b = W.tangent_pair(c)
        for lane in range(9):
            e = math.tau * lane / 9 + 0.2 * k
            o = a * math.cos(e) + b * math.sin(e)
            for q in range(6):
                g = 0.22 + 0.088 * q
                d = c * math.cos(g) + o * math.sin(g)
                if np.argmax(C @ d) != k:
                    break
                t = np.cross(d, o)
                go = W.unit(o - d * (o @ d))
                if not room.free(d * 447, 13, 1):
                    continue
                for s in (-1, 1):                                # an arrow: two slabs that meet at the point
                    w.plate(d * 447 + t * s * (10 + 2.2 * q), d, W.unit(go * -1 + t * s * 0.75), (13, 5, 27 + 4 * q), W.TEAMS[(k + lane) % 3])


def build(w):
    clusters(w)
    ramps(w)
    balls(w)
    table(w)
    cap, bat, rail = W.TEAMS
    detail.paint(w, cap=cap, bumper=cap, flipper=bat, sling=bat, target=bat, field=bat, trail=rail, wire=rail, hoop=rail, ball=rail)


def ride(k, s, up0, side, ahead, fov=90, back=0):
    f, L = along(RAMPS[k])
    p, t, up, x = f(L * s)
    return {"pos": (p + up * up0 + x * side - t * back).tolist(), "target": f(L * s + ahead)[0].tolist(), "fov": fov, "up": up.tolist()}


def table_shot(k, u, v, r, fov=88):
    c = CLUSTERS[k]
    a, b = W.tangent_pair(c)
    return {"pos": (c * r + a * u + b * v).tolist(), "target": (c * 520).tolist(), "fov": fov, "up": c.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "bumpers": table_shot(0, 330, 260, 640),
    "flippers": table_shot(1, 30, -380, 700),
    "ramp": ride(1, 0.30, 10, 0, 150, 98),
    "ball": ride(2, 0.80, 130, 170, 120, 84),
}
PARTS = {"nucleus": "Anddonotbreathein", "membrane": "Marblerun", "cytoplasm": ("Pirouette", "layers"), "sky": "Rightthroughthemiddle"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "RockJasmine", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Fiddlehead", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Beetle", "Mass", 5), ("Swift", "Charge", 5), ("Ladybird", "Mass", 4), ("Grasshopper", "Time", 5))]
HIVES = []
