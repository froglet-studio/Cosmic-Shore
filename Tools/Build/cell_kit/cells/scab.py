"""A grazed knee, from inside, one minute after: a hole in the wall of a blood vessel with the core stuck in it, and everybody pulling.

First come small sticky things that burst into stars when they touch an edge. Then a net is let down that was in the blood all along, dissolved, like
sugar in tea. The round cells going by run into it and stay. When it dries it will itch.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "scab"
SEED = 1186
NAME = "Don't Pick at It"
DESCRIPTION = "Somebody has come off a bicycle. This is the hole in their knee, a minute later, from the inside. The wall is torn, the core is stuck in the gap, and a net is being thrown over it from every side by small spiky persons who live for this. Round cells that were only passing by have run into the net and will have to stay. Fly through the tear, under the net and out between two of the ropes. By Thursday it will itch."
ORIGIN = {
    "maker": "a crowd that carries a net dissolved in it, and lets it down wherever there is an edge",
    "today": "a wound in a creature stays a gap until the creature is gone (LIFEFORM DEATH LAW)",
    "needs": "menders: tiny swimmers that hurry to a broken prism, burst into stars and hold the place until it can be grown again",
}
NET, WALL, DISC = W.TEAMS
N = W.unit([0.30, 0.52, 0.80])                                               # out through the hole
X = W.unit(np.cross([0.2, 1.0, 0.0], N))                                     # along the vessel
Y = np.cross(N, X)
BEND = 1500.0                                                                # how round the vessel is


def on(u, v, h=0.0):
    """u along the vessel, v round it, h out of it."""
    a = v / BEND
    return X * u + (Y * math.sin(a) + N * math.cos(a)) * (BEND + h) - N * BEND


def out_of(v):
    return Y * math.sin(v / BEND) + N * math.cos(v / BEND)


def tear(f):
    """The edge of the hole: longer one way, and ragged."""
    return 560 + 70 * math.cos(2 * f + 0.4) + 34 * math.sin(5 * f + 1) + 22 * math.sin(11 * f)


def wall(w):
    """Three courses: long tiles lying the way the blood goes, a course of hoops round, and an outer jacket; all bent back at the tear."""
    for lay, (h, long, wide, thick, part, dom) in enumerate(((-34, 78, 40, 11, "tile", WALL), (10, 40, 70, 12, "hoop", W.BLUE), (52, 60, 46, 11, "jacket", WALL))):
        nu, nv = int(2300 / long), int(2300 / wide)
        for i in range(nu):
            for j in range(nv):
                u, v = -1150 + 2300 * (i + 0.5 * (j % 2 if lay != 1 else 0) + 0.25) / nu, -1150 + 2300 * ((j + 0.5 * (i % 2 if lay == 1 else 0) + 0.25)) / nv
                r, f = math.hypot(u, v), math.atan2(v, u)
                past = r - tear(f) - 26 * lay
                if past < 0 or r > 1155:
                    continue
                if lay == 2 and math.sin(u / 95 + 1) * math.sin(v / 80) > 0.55:
                    continue
                curl = 95 * math.exp(-past / 45)                             # the torn edge turns outward
                p = on(u, v, h + curl)
                away = W.unit(X * u + Y * v)
                o = out_of(v)
                n = W.unit(o + away * 0.021 * curl)
                g = X if lay != 1 else np.cross(o, X)
                w.part = part if past > 40 else "torn edge"
                w.plate(p, n, g, ((wide if lay != 1 else long) * 0.88, thick, (long if lay != 1 else wide) * 0.90), dom if past > 40 or lay == 1 else DISC if lay == 2 else dom)


def disc(w, c, n, R, turn, dom=DISC):
    """A blood cell: a round cushion with a dent on each side, big enough to dip into."""
    x, y = W.tangent_pair(n)
    for r, h, tilt, k in ((0.97, 0.0, None, 15), (0.80, 0.21, 0.55, 12), (0.52, 0.17, -0.42, 8), (0.22, 0.09, -0.15, 4)):
        for z in ((0,) if tilt is None else (-1, 1)):
            for j in range(k):
                f = math.tau * (j + 0.25 * z) / k + turn
                o = x * math.cos(f) + y * math.sin(f)
                nn = o if tilt is None else W.unit(n * z + o * tilt)
                w.plate(c + o * R * r + n * z * h * R, nn, np.cross(n, o), (R * (0.27 if tilt is None else 0.28), R * 0.085, math.tau * R * r / k * 0.87), dom if tilt is None or r > 0.6 else W.BLUE)


def star(w, c, n, R, arms, k):
    """A small sticky one that has gone off: a flat body, and arms thrown out in all directions, each with a pad on the end."""
    x, y = W.tangent_pair(n)
    w.part = "star"
    for j in range(7):
        f = math.tau * j / 7
        o = x * math.cos(f) + y * math.sin(f)
        w.plate(c + o * R * 0.24, W.unit(n + o * 0.4), o, (R * 0.22, R * 0.10, R * 0.28), WALL)
    for d in arms:
        d = W.unit(d)
        s = W.unit(np.cross(n, d)) if abs(n @ d) < 0.95 else x
        P = [c + d * R * (0.35 + 0.75 * t) + s * R * 0.13 * math.sin(3 * t + k) for t in np.linspace(0, 1, 7)]
        w.rod(np.array(P), R * 0.13, R * 0.10, R * 0.21, WALL, normal=n, taper=lambda t: 1.2 - 0.6 * t, fill=0.93)
        w.plate(P[-1] + d * R * 0.06, d, s, (R * 0.22, R * 0.07, R * 0.22), W.BLUE)


def ropes():
    """The net, as lines: from the torn edge, over or under the core, to the edge on the far side, no two alike."""
    out = []
    for k in range(34):
        f = math.tau * k / 34
        far = f + math.pi + 0.95 * math.sin(2.7 * k)
        side = 1 if k % 3 else -1
        A, B = tear(f) + 55, tear(far) + 55
        a = on(A * math.cos(f), A * math.sin(f), 40 * side)
        b = on(B * math.cos(far), B * math.sin(far), 40 * side)
        high = 482 + 38 * (k % 5)
        P = []
        for t in np.linspace(0, 1, 40):
            p = a * (1 - t) + b * t
            q = p + N * side * 330 * math.sin(math.pi * t)
            m = np.linalg.norm(q)
            want = max(m, high * min(1, 1.0))
            P.append(q / m * want if m > 1 else N * side * high)
        for _ in range(4):
            P[1:-1] = [(P[i - 1] + 2 * P[i] + P[i + 1]) / 4 for i in range(1, 39)]
        P = [p if np.linalg.norm(p) > 470 else W.unit(p) * 470 for p in P]
        out.append(np.array(P))
    return out


def net(w):
    R = ropes()
    for k, P in enumerate(R):
        w.part = "rope"
        L = W.resample(P, 9)
        for m in (0, math.pi):                                               # two strands to a rope
            Q = []
            for i in range(1, len(L) - 1):
                g = W.unit(L[i + 1] - L[i - 1])
                x = W.tangent_pair(g)[0]
                Q.append(L[i] + (x * math.cos(m + 0.16 * i) + np.cross(g, x) * math.sin(m + 0.16 * i)) * 13)
            w.rod(np.array(Q), 17, 14, 33, NET if m or k % 4 else W.BLUE, normal=W.unit, fill=0.94)
    w.part = "knot"
    for a in range(len(R)):                                                  # and a knot wherever two of them pass close
        for b in range(a):
            D = np.linalg.norm(R[a][4:-4, None] - R[b][None, 4:-4], axis=2)
            i, j = np.unravel_index(D.argmin(), D.shape)
            if D[i, j] < 46:
                c = (R[a][i + 4] + R[b][j + 4]) / 2
                d = W.unit(c)
                w.plate(c + d * 27, d, W.tangent_pair(d)[0], (34, 14, 34), NET)
    # loose ends, still being let down
    w.part = "thread"
    for k in range(26):
        f = math.tau * k / 26 + 0.1
        r = tear(f) + 40
        p, d = on(r * math.cos(f), r * math.sin(f), 90), W.unit(N + 0.5 * (X * math.cos(f) + Y * math.sin(f)))
        P = []
        for i in range(20 + k % 9):
            P.append(p)
            d = W.unit(d + 0.30 * np.array([math.sin(0.5 * i + k), math.cos(0.4 * i + 2 * k), math.sin(0.6 * i + 3 * k)]) + 0.05 * N)
            p = p + d * 22
        w.rod(np.array(P), 15, 12, 29, NET, normal=W.unit, taper=lambda t: 1.1 - 0.5 * t, fill=0.94)
    return R


def caught(w, R):
    """The ones who were only passing: some in the net already, the rest coming along the pipe with no idea."""
    laid = []
    for k in range(17):
        P = R[(5 * k) % len(R)]
        i = 9 + (7 * k) % 22
        d = W.unit(P[i])
        c = P[i] + d * 118
        if np.linalg.norm(c) > 1050 or any(np.linalg.norm(c - q) < 190 for q in laid):
            continue
        laid.append(c)
        w.part = "caught"
        disc(w, c, W.unit(d + 0.7 * W.tangent_pair(d)[k % 2]), 96, k)
    e = setting.Empty(w)
    for k, p in enumerate(e.places(27, 128, 262, where=lambda p: p @ N < -160)):
        w.part = "passing"
        flow = W.unit(X + 0.25 * np.array([math.sin(k), math.cos(2 * k), math.sin(3 * k)]))
        disc(w, p, W.unit(np.cross(flow, W.unit(p)) + 0.8 * W.unit(p) * math.sin(2 * k)), 104, k)


def menders(w):
    for k in range(19):                                                      # on the torn edge, holding on to it and to each other
        f = math.tau * k / 19
        r = tear(f) + 30
        c = on(r * math.cos(f), r * math.sin(f), 150 if k % 2 else -110)
        n = W.unit(out_of(r * math.sin(f)))
        t = -X * math.sin(f) + Y * math.cos(f)
        i = -(X * math.cos(f) + Y * math.sin(f))
        star(w, c, n, 92, [t + 0.2 * i, -t + 0.2 * i, i + 0.4 * n, -i, 0.6 * t + i, -0.6 * t + i], k)
    e = setting.Empty(w)
    for k, p in enumerate(e.places(26, 110, 235)):                           # and more on the way, with their arms still coming out
        n = W.unit(np.array([math.sin(1.9 * k), math.cos(2.7 * k), math.sin(0.8 * k + 1)]))
        x, y = W.tangent_pair(n)
        star(w, p, n, 88, [x * math.cos(a) + y * math.sin(a) + n * 0.5 * math.sin(3 * a + k) for a in np.linspace(0, math.tau, 8)[:-1]], k)


def build(w):
    R = net(w)
    caught(w, R)
    menders(w)
    wall(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (430 if i % 2 else 760), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "rope", "star", "caught", "passing", "thread", "torn edge")
    room.open_starts(w)


def eye(p, q, fov=92, up=Y):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(N * 1080 + Y * 330 + X * 140, N * 20, 106),
    "pipe": eye(-N * 700 - X * 780, -N * 240 + X * 100, 100, N),
    "edge": eye(on(720, 260, 330), on(420, -260, 60), 94, N),
    "net": eye(W.unit(N + X * 0.9 + Y * 0.3) * 800, W.unit(N * 0.8 - X * 0.4) * 480, 96),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Livingcell", "cytoplasm": ("Rod", "streams"), "sky": "Hush"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.3},
    {"species": "Hibiscus", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.35},
    {"species": "Diatom", "element": "Charge", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Weaver", "Charge"), ("Horsefly", "Mass"), ("Phage", "Space"), ("Vorticella", "Time"))]
HIVES = []
