"""An endgame on a round board: two sides, tall as towers, and the pieces already taken drifting off above.

Every piece is turned on a lathe, ring on ring from a profile, except the knight, who is carved. They are hollow, open at the foot and
through the crown. The board is a ball cut into squares, and a line of light shows the move each side is thinking of.
"""
import math

import numpy as np

import detail
import setting
import world as W

KEY = "chess"
SEED = 389
NAME = "Endgame"
DESCRIPTION = "Chess pieces as tall as towers stand on a board that goes right round the world. Circle the queens, jump with the knights, and look for the pieces already taken."
ORIGIN = {
    "maker": "two colonies that build the same six shapes, and take each other's down one at a time",
    "today": "rival colonies fight over crystals and never copy a shape (ECOSYSTEM 41.3.3)",
    "needs": "a colony that builds to a pattern it has seen on the other side",
}
F = W.frame([0.38, 0.84, 0.39], [0.88, -0.27, -0.39])
SIDES = [(F[:, i] * s, F[:, (i + 1) % 3], F[:, (i + 2) % 3]) for i in range(3) for s in (1, -1)]
N = 4
#        height and half width, foot to crown, each as part of the piece's height
FOOT = [(0.0, 0.235), (0.055, 0.235), (0.075, 0.19), (0.12, 0.205), (0.17, 0.15)]
PROFILE = {
    "pawn": FOOT + [(0.30, 0.105), (0.52, 0.080), (0.60, 0.15), (0.65, 0.09), (0.74, 0.150), (0.85, 0.165), (0.95, 0.115), (1.0, 0.03)],
    "bishop": FOOT + [(0.30, 0.095), (0.55, 0.066), (0.61, 0.125), (0.65, 0.075), (0.74, 0.115), (0.83, 0.105), (0.93, 0.048), (0.95, 0.045), (1.0, 0.04)],
    "queen": FOOT + [(0.30, 0.095), (0.58, 0.060), (0.63, 0.115), (0.67, 0.075), (0.80, 0.105), (0.89, 0.150)],
    "king": FOOT + [(0.30, 0.100), (0.56, 0.066), (0.61, 0.125), (0.65, 0.080), (0.77, 0.112), (0.84, 0.125), (0.88, 0.050)],
    "rook": FOOT + [(0.34, 0.135), (0.66, 0.115), (0.72, 0.165), (0.86, 0.165)],
    "knight": FOOT + [(0.22, 0.13)],
}
TALL = {"pawn": 215, "bishop": 340, "queen": 430, "king": 465, "rook": 285, "knight": 310}
#        side of the ball, square, piece, which player
BOARD = [(0, 1, 2, "king", 0), (0, 3, 0, "pawn", 0), (0, 0, 0, "bishop", 0), (1, 2, 1, "king", 1), (1, 0, 2, "rook", 1), (1, 3, 3, "pawn", 1), (2, 1, 1, "queen", 0), (2, 3, 3, "pawn", 1),
         (2, 3, 0, "knight", 1), (3, 2, 2, "queen", 1), (3, 0, 0, "pawn", 0), (3, 0, 3, "rook", 0), (4, 1, 2, "knight", 0), (4, 3, 1, "bishop", 1), (4, 0, 0, "pawn", 1),
         (5, 2, 1, "rook", 0), (5, 0, 2, "knight", 1), (5, 3, 3, "bishop", 0), (5, 1, 0, "pawn", 1)]


def square(side, i, j):
    nn, aa, bb = SIDES[side]
    p, q = [math.tan(((x + 0.5) / N - 0.5) * math.pi / 2) for x in (i, j)]
    d = W.unit(nn + aa * p + bb * q)
    a = W.unit(aa - d * (aa @ d))
    return d, a, np.cross(d, a)


def turned(w, base, d, a, H, profile, team):
    """A profile spun round: each ring of panels follows the slope of the profile there."""
    b = np.cross(d, a)
    for (h0, r0), (h1, r1) in zip(profile, profile[1:]):
        run = math.hypot(h1 - h0, r1 - r0) * H
        if run < 5:
            continue
        m = max(6, min(14, round(math.tau * max(r0, r1) * H / 34)))
        rows = max(1, round(run / 58))
        for q in range(rows):
            f0, f1 = q / rows, (q + 1) / rows
            ha, hb = h0 + (h1 - h0) * f0, h0 + (h1 - h0) * f1
            ra, rb = r0 + (r1 - r0) * f0, r0 + (r1 - r0) * f1
            for k in range(m):
                g = math.tau * (k + 0.5) / m
                o = a * math.cos(g) + b * math.sin(g)
                t = b * math.cos(g) - a * math.sin(g)
                go = d * (hb - ha) + o * (rb - ra)
                w.plate(base + (d * (ha + hb) / 2 + o * (ra + rb) / 2) * H, np.cross(t, go), go, ((ra + rb) * H * math.tan(math.pi / m) * (0.94 if abs(rb - ra) < 0.04 else 0.80), 7, run / rows * 0.92), team)


def crown(w, base, d, a, H, kind, team, second):
    b = np.cross(d, a)
    if kind == "king":
        top = base + d * H * 0.90
        w.rod([top, top + d * H * 0.15], 13, 13, 60, second)
        w.rod([top + d * H * 0.095 - a * H * 0.055, top + d * H * 0.095 + a * H * 0.055], 13, 13, 60, second)
    elif kind == "queen":
        for k in range(8):
            g = math.tau * k / 8
            o = a * math.cos(g) + b * math.sin(g)
            w.plate(base + d * H * 0.94 + o * H * 0.168, W.unit(o - d * 0.3), d + 0.3 * o, (H * 0.055, 7, H * 0.10), second)
        for k in range(6):
            g = math.tau * k / 6
            o = a * math.cos(g) + b * math.sin(g)
            w.plate(base + d * H * 0.955 + o * H * 0.036, o, d, (H * 0.040, 6, H * 0.065), W.BLUE)
    elif kind == "rook":
        for k in range(6):
            g = math.tau * (k + 0.5) / 6
            o = a * math.cos(g) + b * math.sin(g)
            w.plate(base + d * H * 0.915 + o * H * 0.165, o, d, (H * 0.115, 12, H * 0.10), second)
    elif kind == "bishop":
        w.plate(base + d * H * 0.84 + a * H * 0.118, W.unit(a + d * 0.5), W.unit(d - a * 0.5) * 0.7 + b * 0.7, (9, 7, H * 0.15), W.BLUE)
    elif kind == "knight":
        # the neck and head: slabs along a bent spine, two cheeks, a mane, ears
        spine = [(0.22, 0.02, 0.150), (0.34, 0.045, 0.135), (0.47, 0.05, 0.118), (0.59, 0.03, 0.108), (0.70, -0.01, 0.105), (0.79, -0.05, 0.10)]
        for (h0, x0, r0), (h1, x1, r1) in zip(spine, spine[1:]):
            go = d * (h1 - h0) + a * (x1 - x0)
            c = base + (d * (h0 + h1) / 2 + a * (x0 + x1) / 2) * H
            L = np.linalg.norm(go) * H * 0.95
            r = (r0 + r1) / 2 * H
            ff = W.unit(np.cross(b, go))
            for s in (-1, 1):
                w.plate(c + b * s * r * 0.62, b, go, (r * 1.75, 8, L), team)
                w.plate(c + ff * s * r * 0.92, ff, go, (r * 1.05, 8, L), team)
            back = -ff if ff @ a < 0 else ff
            w.plate(c + back * (r * 0.92 + 17), b, go, (26, 9, L * 1.02), second)
        head = base + d * H * 0.80 - a * H * 0.05
        nose = W.unit(-a * 0.86 - d * 0.52)
        up = W.unit(np.cross(nose, b))
        up = up if up @ d > 0 else -up
        for k in range(4):
            r = H * (0.092 - 0.013 * k)
            c = head + nose * H * (0.02 + 0.068 * k)
            for s in (-1, 1):
                w.plate(c + b * s * r * 0.70, b, nose, (r * 1.7, 8, H * 0.064), team)
                w.plate(c + up * s * r * 0.95, up, nose, (r * 1.15, 8, H * 0.064), team)
        for s in (-1, 1):
            w.rod([head + up * H * 0.08 + b * s * H * 0.045, head + up * H * 0.17 + b * s * H * 0.055 - nose * H * 0.02], 15, 9, 50, second)
            w.plate(head + nose * H * 0.07 + b * s * H * 0.075 + up * H * 0.03, b, nose, (13, 5, 17), W.BLUE)


def piece(w, base, d, a, kind, H, side):
    team = W.TEAMS[0 if side == 0 else 1]                       # one colour to a side, as on any board; only its crown is pale
    w.part = kind
    turned(w, base, d, a, H, PROFILE[kind], team)
    crown(w, base, d, a, H, kind, team, W.BLUE if kind in ("king", "queen") else team)


def board(w):
    w.part = "board"
    for f, side in enumerate(SIDES):
        for i in range(N):
            for j in range(N):
                for x in (-0.25, 0.25):
                    for y in (-0.25, 0.25):
                        d, a, b = square(f, i + x, j + y)
                        w.plate(d * 474, d, b, (78, 7, 78), W.TEAMS[2] if (i + j) % 2 else W.BLUE)
                if not any(p[:3] == (f, i, j) for p in BOARD):
                    d, a, b = square(f, i, j)
                    w.sow(d * 480, d, (W.BED, W.WATER, W.LEDGE, W.CLIMB)[(i + 2 * j + f) % 4])


def think(w):
    """The moves in mind: a hoop to fly through over every square on the way."""
    w.part = "move"
    paths = [((2, 1, 1), (1, 0), 6, 0), ((3, 2, 2), (0, 1), 6, 1), ((1, 0, 2), (0, 1), 5, 1), ((4, 3, 1), (-1, 1), 4, 1), ((5, 2, 1), (1, 0), 4, 0), ((0, 0, 0), (1, 1), 4, 0)]
    for (f, i, j), (u, v), n, side in paths:
        d0, a0, b0 = square(f, i, j)
        way = W.unit(a0 * u + b0 * v)
        for k in range(1, n * 2 + 1):
            g = 0.215 * k * (1.3 if u and v else 1.0)
            d = d0 * math.cos(g) + way * math.sin(g)
            go = way * math.cos(g) - d0 * math.sin(g)
            x = np.cross(d, go)
            c = d * (600 + 110 * math.sin(math.pi * k / (n * 2 + 1)))
            for q in range(10):
                e = math.tau * (q + 0.5) / 10
                o = d * math.cos(e) + x * math.sin(e)
                w.plate(c + o * 44, o, x * math.cos(e) - d * math.sin(e), (11, 6, 25), W.TEAMS[side] if k % 2 else W.BLUE)


def taken(w):
    """The ones already lost, let go of the board and turning over slowly."""
    rng = np.random.default_rng(SEED)
    room = detail.Room(w)
    laid = 0
    kinds = ("pawn", "pawn", "knight", "pawn", "bishop", "pawn", "rook", "pawn", "pawn", "knight", "pawn", "rook", "pawn")
    for _ in range(5000):
        if laid == len(kinds):
            break
        kind = kinds[laid]
        H = TALL[kind] * 0.72
        d = W.unit(rng.normal(size=3))
        mid = d * rng.uniform(830, 1060)
        if np.linalg.norm(mid) + H * 0.55 > 1165 or not room.free(mid, H * 0.56, 12):
            continue
        ax = W.unit(rng.normal(size=3))
        piece(w, mid - ax * H / 2, ax, W.unit(np.cross(ax, rng.normal(size=3))), kind, H, laid % 2)
        w.sow(mid + ax * H * 0.62, ax, W.BASKET)
        room.see()
        laid += 1


def around(w):
    """And nobody is watching the clock. Everybody's has stopped at a different time."""
    e = setting.Empty(w)
    for k, p in enumerate(e.places(26, 150, 290)):
        f = np.array([math.sin(1.7 * k), math.cos(2.9 * k), math.sin(0.9 * k + 2)])
        setting.clock(w, p, f, W.unit(p) + 0.3 * f[::-1], 92 + 20 * ((k * 0.618) % 1), W.TEAMS[k % 2], W.TEAMS[2], seed=k)


def build(w):
    for n, (f, i, j, kind, side) in enumerate(BOARD):
        d, a, b = square(f, i, j)
        g = 0.8 * n
        piece(w, d * 482, d, a * math.cos(g) + b * math.sin(g), kind, TALL[kind] * 1.22, side)
    board(w)
    think(w)
    taken(w)
    around(w)


def by(n, x, y, z, tz, fov=86):
    f, i, j, _kind, _side = BOARD[n]
    d, a, b = square(f, i, j)
    return {"pos": (d * z + a * x + b * y).tolist(), "target": (d * tz).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "king": by(0, 330, 210, 680, 720),
    "queen": by(6, -170, 340, 640, 730),
    "knight": by(12, -210, -230, 760, 690),
    "board": by(8, 330, -260, 600, 640, 92),
}
PARTS = {"nucleus": "Chromatin", "membrane": "Castlecut", "cytoplasm": ("Wager", "streams"), "sky": "Domes"}
FLORA = [
    {"species": "RockJasmine", "element": "Time", "count": 9, "cap": 13, "sites": W.BED, "scale": 1.8},
    {"species": "Marram", "element": "Time", "count": 7, "cap": 10, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Fiddlehead", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Cattail", "element": "Space", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.5},
    {"species": "Radiolarian", "element": "Space", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Scarab", "Mass", 5), ("Swift", "Charge", 5), ("Silkmoth", "Time", 4), ("Dragonfly", "Space", 4), ("FrilledLizard", "Charge", 3))]
HIVES = []
