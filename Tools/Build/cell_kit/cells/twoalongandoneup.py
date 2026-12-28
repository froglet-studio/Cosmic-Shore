"""He has got to go everywhere once, and he can only go round corners.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "twoalongandoneup"
SEED = 2858
NAME = "He Has Been to Every Square but One"
DESCRIPTION = "He is a horse, and he goes two along and one up. Or he goes one along and two up. He cannot do anything else, and he has never been able to say why. And he has got to go on every square there is, once, and not on any of them twice. There are sixty-four. It sounds like nothing. You set off, and it goes beautifully, and there he is on fifty-nine and there is nowhere left to go, and there are five of them over in the corners, all by themselves, looking at you. They have been trying since the year eight hundred and something, and one of them made a poem of it, so that you could read it straight, or you could read it as the horse goes, and it was a poem both ways. There are twenty-six million million ways to come home. And most people have not found one. This is the trick. Always go to the one with the fewest ways out of it. Go and see the lonely ones first. It is nearly always all right, and that is how he has done it."
SUBJECT = "The knight's tour, chess knight visits every square of the chessboard once, Warnsdorff's rule, Hamiltonian path, Euler, Rudrata Sanskrit poem, closed tour"
ORIGIN = {
    "maker": "a horse who can only go two along and one up",
    "today": "he is on the sixty-third",
    "needs": "to go and see the lonely ones first",
}
HORSE, ROAD, BOARD = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
TILT = W.unit(np.array([0.0, 0.86, -0.51]))      # the board is tipped up, so that you can see the far side
A = X
B = W.unit(np.cross(A, TILT))
S = 164.0
DEEP = -470.0


def tour():
    """Always go to the one with the fewest ways out of it."""
    jumps = [(1, 2), (2, 1), (2, -1), (1, -2), (-1, -2), (-2, -1), (-2, 1), (-1, 2)]
    for start in range(64):
        at = (start % 8, start // 8)
        road, been = [at], {at}
        ways = lambda c: [(c[0] + i, c[1] + j) for i, j in jumps if 0 <= c[0] + i < 8 and 0 <= c[1] + j < 8 and (c[0] + i, c[1] + j) not in been]
        while ways(at):
            at = min(ways(at), key=lambda c: (len(ways(c)), -math.hypot(c[0] - 3.5, c[1] - 3.5)))
            road.append(at)
            been.add(at)
        if len(road) == 64 and road[62][1] == 0:
            return road
    return road


def spot(c, up=0.0):
    return A * S * (c[0] - 3.5) + B * S * (c[1] - 3.5) + TILT * (DEEP + up)


def horse(w, c, k, f, dom):
    """The one off a chess board, on his round foot."""
    f = W.unit(f - TILT * (f @ TILT))
    s = np.cross(TILT, f)
    h = lambda x, y, z=0.0: c + (f * x + TILT * y + s * z) * k
    w.part = "horse"
    for m, r in enumerate((58, 50, 38, 34)):
        n = max(9, round(r / 4))
        for i in range(n):
            g = math.tau * i / n
            o = f * math.cos(g) + s * math.sin(g)
            w.plate(h(0, 14 + 25 * m) + o * r * k, o, TILT, (math.tau * r / n * 0.92 * k, 12 * k, 23 * k), dom if m != 1 else W.BLUE)
    T.limb(w, [h(-4, 104), h(-22, 160), h(-10, 214), h(14, 246)], 36 * k, dom, 21 * k)
    T.limb(w, [h(22, 246), h(58, 226), h(90, 200)], 25 * k, dom, 19 * k)
    for q in W.fibonacci(12):
        w.plate(h(104, 190) + (f * q[0] + TILT * q[1] + s * q[2]) * 18 * k, f * q[0] + TILT * q[1] + s * q[2], W.tangent_pair(f * q[0] + TILT * q[1] + s * q[2])[0], (15 * k, 9 * k, 15 * k), W.BLUE)
    for e in (-1, 1):
        for m in range(2):
            w.plate(h(2 - 5 * m, 282 + 20 * m, 17 * e), f, TILT, ((19 - 7 * m) * k, 13 * k, 21 * k), dom)
        w.plate(h(42, 250, 27 * e), s, f, (13 * k, 12 * k, 13 * k), W.BLUE)
    for m in range(8):                                                       # his mane
        b = m / 7
        w.plate(h(-46 - 16 * math.sin(math.pi * b) + 34 * b * b, 122 + 148 * b), s, TILT - f * 0.4, (28 * k, 12 * k, 17 * k), ROAD if m % 2 else W.BLUE)


def build(w):
    road = tour()
    order = {c: i for i, c in enumerate(road)}
    for c, i in order.items():
        dark = (c[0] + c[1]) % 2
        last = i == 63
        for x in range(3):
            for y in range(3):
                p = spot(c) + (A * (x - 1) + B * (y - 1)) * 51
                if last and (x, y) == (1, 1):
                    continue                                                 # nobody has been here
                w.part = "last" if last else "board"
                w.plate(p, TILT, A, (48, 14, 48), ROAD if last else W.BLUE)
        if dark and not last:
            w.part = "dark"
            w.plate(spot(c, 14), TILT, A, (112, 8, 112), BOARD)
        if not last and i != 62:                                             # where he has put his foot
            for k in range(6):
                g = math.tau * k / 6 + 0.5
                o = A * math.cos(g) + B * math.sin(g)
                if k != 4:
                    w.part = "foot"
                    w.plate(spot(c, 30) + o * 24, TILT, np.cross(TILT, o), (13, 13, 22), HORSE)
    for i in range(62):                                                      # every jump that he made
        a, b = spot(road[i], 34), spot(road[i + 1], 34)
        n = 9
        old = None
        for m in range(n + 1):
            t = m / n
            p = a + (b - a) * t + TILT * (4 * t * (1 - t)) * (92 + 26 * math.sin(i * 1.7))
            if old is not None and fits((p + old) / 2, 440, 1165):
                w.part = "road"
                w.plate((p + old) / 2, np.cross(p - old, TILT), p - old, (17, 17, np.linalg.norm(p - old) * 0.9), ROAD if m % 3 else W.BLUE)
            old = p
    horse(w, spot(road[62], 22), 1.45, spot(road[63]) - spot(road[62]), HORSE)
    for i in range(150):                                                     # the edge of the board
        t = (i % 38 + 0.5) / 37.5 * 2 - 1
        e = i // 38
        if abs(t) > 1:
            continue
        u = 4.28 * S
        p = [A * u * t + B * u, A * u * t - B * u, B * u * t + A * u, B * u * t - A * u][e] + TILT * (DEEP + 8)
        if fits(p, 440, 1165):
            w.part = "edge"
            w.plate(p, TILT, A if e < 2 else B, (46, 40, 36), W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "horse", "last", "road", "foot", "dark", "board", "edge")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 220, -1140], [0, -120, 0], 118),
    "horse": eye([-300, -60, -1100], [0, -380, -500], 104),
    "far": eye([600, 520, 820], [0, -160, 0], 108),
    "above": eye([0, 1090, -280], [0, -200, 0], 112),
}
PARTS = {"nucleus": "Satonawall", "membrane": "Labyrinths", "cytoplasm": ("Dart", "even"), "sky": "Dawn"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
