"""There are eight of them, and not one of them can see another.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "nobodyslooking"
SEED = 2819
NAME = "Eight Queens and Nobody Is Speaking"
DESCRIPTION = "They had better not see each other. A queen can go as far as she likes, straight along or up or down, or cornerways, and if there is another queen at the end of it then there will be trouble. There are eight of them, and there is one board. So you put one there, and one there, and it goes very nicely until you get to the last one, and there is nowhere. You take back the one before. It is nearly always the one before that. There are more than four thousand million ways of putting them down, and only ninety-two of them will do. This is one. They are all standing quite still and looking straight in front of them. You can fly down any of the lines and you will not meet two. They have been like this since 1848, and one of them would very much like to sit down."
SUBJECT = "The eight queens puzzle, eight queens on a chessboard none attacking another, backtracking search, ninety-two solutions, Max Bezzel, constraint satisfaction, rows columns and diagonals"
ORIGIN = {
    "maker": "a man in 1848 who ought to have been playing",
    "today": "nobody can see anybody, and one of them would like to sit down",
    "needs": "everybody to look straight in front of them",
}
GREEN, PLUM, GOLD = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
SIDE = 198.0


def ways():
    """Every way there is of doing it. There are ninety-two."""
    out = []

    def put(row, cols):
        if row == 8:
            out.append(cols)
            return
        for c in range(8):
            if all(c != k and abs(c - k) != row - r for r, k in enumerate(cols)):
                put(row + 1, cols + (c,))
    put(0, ())
    assert len(out) == 92
    return out


def place(row, col, y=0.0):
    return np.array([(col - 3.5) * SIDE, y, (row - 3.5) * SIDE])


def is_board(row, col):
    """The middle has been let out, for the core."""
    return np.hypot(row - 3.5, col - 3.5) * SIDE > 455


def queen(w, c, dom, trim, turn):
    """One of them, with her eyes front."""
    f = np.array([math.cos(turn), 0, math.sin(turn)])
    s = np.cross(UP, f)
    #         height, radius
    line = [(12, 82), (38, 82), (62, 66), (96, 50), (136, 41), (178, 35), (220, 33), (258, 38), (288, 56), (312, 44), (344, 52), (378, 62)]
    for m, (y, r) in enumerate(line):
        n = max(9, int(r / 5.2))
        for k in range(n):
            g = math.tau * (k + 0.5 * (m % 2)) / n
            o = f * math.cos(g) + s * math.sin(g)
            slope = (line[min(m + 1, len(line) - 1)][1] - line[max(m - 1, 0)][1]) / (line[min(m + 1, len(line) - 1)][0] - line[max(m - 1, 0)][0])
            p = c + UP * y + o * r
            if fits(p, 455, 1165):
                w.part = "queen"
                w.plate(p, W.unit(o - UP * slope), UP + o * slope, (math.tau * r / n * 0.92, 13, 30 if m not in (0, 1, 8) else 23), trim if m in (1, 8) else W.BLUE if m == 10 else dom)
    for k in range(9):                                                       # the crown
        g = math.tau * k / 9
        o = f * math.cos(g) + s * math.sin(g)
        p = c + UP * 412 + o * 70
        if fits(p, 455, 1165):
            w.part = "queen"
            w.plate(p, o, UP + 0.25 * o, (22, 13, 36), trim)
    for q in W.fibonacci(14):
        p = c + UP * 424 + q * 25
        if fits(p, 455, 1165):
            w.part = "queen"
            w.plate(p, q, W.tangent_pair(q)[0], (18, 10, 18), trim)
    for e in (-1, 1):                                                        # eyes, looking straight in front
        p = c + UP * 336 + f * 62 + s * 21 * e
        w.part = "face"
        w.plate(p, f, UP, (17, 13, 11), trim)
    w.part = "face"
    w.plate(c + UP * 306 + f * 60, f, s, (9, 13, 25), trim)


def build(w):
    y = -170.0
    good = [q for q in ways() if all(is_board(r, c) and np.hypot(r - 3.5, c - 3.5) * SIDE < 985 for r, c in enumerate(q))]
    way = min(good, key=lambda q: sum(np.hypot(r - 3.5, c - 3.5) for r, c in enumerate(q)))
    for r, c in enumerate(way):
        at = place(r, c, y)
        queen(w, at, GOLD if r % 2 else PLUM, PLUM if r % 2 else GOLD, math.atan2(at[2], at[0]) if r % 3 else -math.pi / 2)
    for r in range(8):
        for c in range(8):
            if not is_board(r, c):
                continue
            dark = (r + c) % 2
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    p = place(r, c, y - 14) + np.array([64.0 * a, 0, 64.0 * b])
                    if fits(p, 470, 1150):
                        w.part = "board"
                        w.plate(p, UP, [1, 0, 0], (61, 12, 61), GREEN if dark else W.BLUE)
            if dark:
                for a in (-1, 1):                                            # the board has an underneath as well
                    p = place(r, c, y - 52) + np.array([48.0 * a, 0, 0])
                    if fits(p, 470, 1150):
                        w.part = "under"
                        w.plate(p, UP, [0, 0, 1], (24, 38, 150), GREEN)
    for r, c in enumerate(way):                                              # how far she could go, if she wanted to
        for dr, dc in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            for m in range(2, 16):
                p = place(r + dr * m * 0.5, c + dc * m * 0.5, y + 3)
                if m % 2 == 0 and 0 <= r + dr * m / 2 <= 7 and 0 <= c + dc * m / 2 <= 7 and fits(p, 480, 1130) and r % 2 == 0:
                    w.part = "way"
                    w.plate(p + UP * 5, UP, [dc, 0, dr], (13, 12, 52), GOLD if r % 4 else PLUM)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "face", "queen", "way", "board", "under")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 330, -1120], [0, -40, 0], 114),
    "queen": eye([-180, 160, -1130], [220, 60, -600], 88),
    "low": eye([-1000, -20, -520], [0, 60, 0], 108),
    "above": eye([160, 1110, -340], [0, -100, 0], 108),
}
PARTS = {"nucleus": "Liontamer", "membrane": "Hivehall", "cytoplasm": ("Spark", "clumps"), "sky": "Well"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
