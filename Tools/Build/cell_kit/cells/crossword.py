"""Four down, five letters, and it is on the tip of everybody's tongue.
"""
import math

import numpy as np

import land
import world as W

KEY = "crossword"
SEED = 1861
NAME = "Four Down, Five Letters"
DESCRIPTION = "This is a crossword that did not stop at the edge of the page. The words run across, and away from you, and down, and wherever two of them share a letter they go through each other. It has grown right out into the sky from the puzzle it started from, and the pencil and the rubber are still out. Fly along a word and spell it as you go, then turn at the letter where the next one crosses."
ORIGIN = {
    "maker": "somebody on a very long train journey",
    "today": "letters here are type, waiting to be pressed (Hold the Front Page, Carriage Return)",
    "needs": "a good memory for words, and a third direction to put them in",
}
H = W.frame([0.30, 0.90, 0.31], [0.95, -0.25, -0.19])
G0 = 456.0
STEP = 92.0
MOST = 46                                                        # words; more, and there is no room left to fly
WORDS = ("COMET NEBULA ORBIT GALAXY PLANET CRYSTAL PRISM VESSEL PILOT TRAIL SWIFT HORIZON ECLIPSE METEOR SATURN AURORA GRAVITY COSMOS ZENITH LUNAR "
         "SOLAR RADIUS SPIRAL TWILIGHT SHADOW EMBER FROST OCEAN RIVER STORM THUNDER LANTERN MIRROR FEATHER ANCHOR VOYAGE HARBOUR COMPASS SAILOR TEMPEST "
         "WHISPER ECHO MOON STAR NOVA DUSK DAWN TIDE WAVE GLOW DRIFT LOOP SPARK QUARTZ JADE RUBY OPAL AMBER CORAL PEARL IVORY EBONY MARBLE VELVET "
         "SILVER GARNET INDIGO VIOLET SCARLET").split()
# each letter in straight strokes, on a sheet four wide and six high
LETTERS = {
    "A": ((0, 0, 0, 4.4), (4, 0, 4, 4.4), (0, 5, 2, 6), (2, 6, 4, 5), (0.6, 2.6, 3.4, 2.6)), "B": ((0, 0, 0, 6), (0.6, 6, 3.4, 6), (0.6, 3, 3.4, 3), (0.6, 0, 3.4, 0), (4, 3.6, 4, 5.4), (4, 0.6, 4, 2.4)),
    "C": ((0, 0.6, 0, 5.4), (0.6, 6, 4, 6), (0.6, 0, 4, 0)), "D": ((0, 0, 0, 6), (0.6, 6, 3, 6), (0.6, 0, 3, 0), (4, 1.2, 4, 4.8), (3.2, 5.9, 4, 5), (3.2, 0.1, 4, 1)),
    "E": ((0, 0, 0, 6), (0.6, 6, 4, 6), (0.6, 3, 3.2, 3), (0.6, 0, 4, 0)), "F": ((0, 0, 0, 6), (0.6, 6, 4, 6), (0.6, 3, 3.2, 3)),
    "G": ((0, 0.6, 0, 5.4), (0.6, 6, 4, 6), (0.6, 0, 4, 0), (4, 0.6, 4, 2.6), (2.2, 2.9, 4, 2.9)), "H": ((0, 0, 0, 6), (4, 0, 4, 6), (0.6, 3, 3.4, 3)),
    "I": ((2, 0.6, 2, 5.4), (0.8, 6, 3.2, 6), (0.8, 0, 3.2, 0)), "J": ((4, 0.6, 4, 6), (0.4, 0, 3.6, 0), (0, 0.4, 0, 2)),
    "K": ((0, 0, 0, 6), (0.7, 3.2, 3.8, 6), (0.7, 2.8, 3.8, 0)), "L": ((0, 0, 0, 6), (0.6, 0, 4, 0)), "M": ((0, 0, 0, 6), (4, 0, 4, 6), (0.6, 5.6, 1.9, 3.2), (3.4, 5.6, 2.1, 3.2)),
    "N": ((0, 0, 0, 6), (4, 0, 4, 6), (0.7, 5.4, 3.3, 0.6)), "O": ((0, 0.6, 0, 5.4), (4, 0.6, 4, 5.4), (0.4, 6, 3.6, 6), (0.4, 0, 3.6, 0)),
    "P": ((0, 0, 0, 6), (0.6, 6, 3.6, 6), (0.6, 2.8, 3.6, 2.8), (4, 3.4, 4, 5.5)), "Q": ((0, 0.6, 0, 5.4), (4, 1.6, 4, 5.4), (0.4, 6, 3.6, 6), (0.4, 0, 2.6, 0), (2.6, 1.6, 4.4, -0.4)),
    "R": ((0, 0, 0, 6), (0.6, 6, 3.6, 6), (0.6, 3, 3.6, 3), (4, 3.6, 4, 5.5), (1.8, 2.5, 4, 0)), "S": ((0, 3.6, 0, 5.4), (0.4, 6, 4, 6), (0.4, 3, 3.6, 3), (4, 0.6, 4, 2.4), (0, 0, 3.6, 0)),
    "T": ((2, 0, 2, 5.4), (0, 6, 4, 6)), "U": ((0, 0.6, 0, 6), (4, 0.6, 4, 6), (0.4, 0, 3.6, 0)), "V": ((0, 6, 1.8, 0.2), (4, 6, 2.2, 0.2)),
    "W": ((0, 6, 0.8, 0.2), (4, 6, 3.2, 0.2), (1, 0.3, 1.9, 3.4), (3, 0.3, 2.1, 3.4)), "X": ((0, 0, 1.7, 2.7), (2.3, 3.3, 4, 6), (0, 6, 1.7, 3.3), (2.3, 2.7, 4, 0)),
    "Y": ((2, 0, 2, 2.7), (0, 6, 1.7, 3.2), (4, 6, 2.3, 3.2)), "Z": ((0, 6, 4, 6), (0, 0, 4, 0), (0.5, 0.6, 3.5, 5.4)),
}
WAYS = ((1, 0, 0), (0, 1, 0), (0, 0, -1))                        # across, away, down


def _fits(c):
    r = math.sqrt(sum(x * x for x in c)) * STEP
    return 545 < r < 1065


def puzzle():
    """The finished grid: {cell: letter}, and the words as (word, first cell, way)."""
    grid, laid, where = {}, [], {}
    near = [(i, j, k) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1) if abs(i) + abs(j) + abs(k) == 1]

    def allowed(word, s, way):
        d = WAYS[way]
        cells = [tuple(s[a] + d[a] * n for a in range(3)) for n in range(len(word))]
        if any(not _fits(c) for c in cells):
            return None
        if tuple(s[a] - d[a] for a in range(3)) in grid or tuple(s[a] + d[a] * len(word) for a in range(3)) in grid:
            return None
        shared = 0
        for c, ch in zip(cells, word):
            if c in grid:
                if grid[c] != ch or way in where[c]:
                    return None
                shared += 1
                continue
            for q in near:                                       # nothing may lie alongside
                if q != d and q != tuple(-x for x in d) and tuple(c[a] + q[a] for a in range(3)) in grid:
                    return None
        return cells, shared

    def lay(word, cells, way):
        laid.append((word, cells, way))
        for c, ch in zip(cells, word):
            grid[c] = ch
            where.setdefault(c, []).append(way)

    lay("HORIZON", [(n - 3, -7, 1) for n in range(7)], 0)
    todo = [x for x in WORDS if x != "HORIZON"]
    rng = np.random.default_rng(SEED)
    for _ in range(4):
        rng.shuffle(todo)
        for word in list(todo):
            if len(laid) == MOST:
                break
            best = None
            centres = np.array([np.mean(c, axis=0) for _w, c, _d in laid])
            for c, ch in list(grid.items()):
                for n, x in enumerate(word):
                    if x != ch:
                        continue
                    for way in range(3):
                        d = WAYS[way]
                        got = allowed(word, tuple(c[a] - d[a] * n for a in range(3)), way)
                        if not got:
                            continue
                        m = np.mean(got[0], axis=0)
                        apart = np.sort(np.linalg.norm(centres - m, axis=1))[:3].mean()
                        score = min(apart, 5.5) + 1.6 * (got[1] - 1) + 0.6 * (way == 2)
                        if best is None or score > best[0]:
                            best = (score, got[0], way)
            if best:
                lay(word, best[1], best[2])
                todo.remove(word)
    return grid, laid, where


GRID, LAID, WHERE = puzzle()
HUE = {0: W.TEAMS[2], 1: W.TEAMS[0], 2: W.TEAMS[1]}


def spot(c, x=0.0, y=0.0, z=0.0):
    return H @ (np.array([c[0] + x, c[1] + y, c[2] + z], float) * STEP)


def letters(w):
    """Each on the face of its box that you read it from, and on two faces where two words that lie flat share it."""
    w.part = "letter"
    for c, ch in GRID.items():
        faces = set()
        for way in WHERE[c]:
            faces.add(1 if way == 1 else 0)
        for face in faces:
            n, right = (np.array([0, 1.0, 0]), np.array([1.0, 0, 0])) if face == 0 else (np.array([-1.0, 0, 0]), np.array([0, 1.0, 0]))
            up = np.array([0, 0, 1.0])
            own = [x for x in WHERE[c] if (x == 1) == (face == 1)]
            hue = HUE[own[0]]
            for x0, y0, x1, y1 in LETTERS[ch]:
                f = lambda x, y: spot(c) + H @ (n * 33 + right * (x - 2) * 12.5 + up * (y - 3) * 10.6)
                a, b = f(x0, y0), f(x1, y1)
                v = b - a
                w.plate((a + b) / 2, H @ n, v, (11, 10, np.linalg.norm(v) + 5), hue)


def boxes(w):
    """The squares, which are cubes now. A wall between two of them is drawn once."""
    w.part = "box"
    done = set()
    for c in sorted(GRID):
        for axis in range(3):
            o = [a for a in range(3) if a != axis]
            for i in (-1, 1):
                for j in (-1, 1):
                    m = [2 * v for v in c]
                    m[o[0]] += i
                    m[o[1]] += j
                    if tuple(m) in done:
                        continue
                    done.add(tuple(m))
                    v = np.zeros(3)
                    v[axis] = 1
                    n = np.zeros(3)
                    n[o[0]] = 1
                    w.plate(H @ (np.array(m, float) / 2 * STEP), H @ n, H @ v, (5, 5, STEP * 0.90), W.BLUE)


def page(w):
    """The puzzle it started from: the same squares, flat, with the black ones where they always are, the same upside down as the right way up."""
    m = 34
    A = H[:, 2]
    for j in range(m):
        q = math.pi * (j + 0.5) / m
        r = G0 * math.sin(q)
        n = 4 * max(1, round(math.tau * r / 44 / 4))
        for i in range(n):
            e = math.tau * (i + 0.5) / n
            o = H[:, 0] * math.cos(e) + H[:, 1] * math.sin(e)
            d = A * math.cos(q) + o * math.sin(q)
            k = min(j, m - 1 - j)
            black = (k % 2 == 1 and (i * 4 % n) // 4 % 2 == 1) or (k % 6 == 2 and i % 7 == 3)
            w.part = "black" if black else "white"
            w.plate(d * (G0 - (12 if black else 19)), d, np.cross(A, o), (36, 12 if black else 5, math.tau * r / n * 0.91), W.TEAMS[2 * ((i + j) % 2)] if black else W.BLUE)
            if (i + 3 * j) % 5 == 0:
                w.sow(d * (G0 - 5), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def free(d, r, need):
    p = d * r
    return min(np.linalg.norm(p - spot(c)) for c in GRID) > need


def pencils(w):
    """Two pencils and two rubbers, put down wherever there was room."""
    room = [d for d in W.fibonacci(400) if free(d, 830, 190)]
    room.sort(key=lambda d: -min(np.linalg.norm(d * 830 - spot(c)) for c in GRID))
    put = []
    for d in room:
        if len(put) == 4:
            break
        if any(d @ q > 0.35 for q in put):
            continue
        put.append(d)
        s, t = W.tangent_pair(d)
        best = max((s * math.cos(a) + t * math.sin(a) for a in np.linspace(0, math.pi, 13)), key=lambda v: min(np.linalg.norm(d * 830 + v * x - spot(c)) for c in GRID for x in (-150, 150)))
        v, c = best, d * 830
        x, y = d, np.cross(d, v)
        hue = W.TEAMS[len(put) % 3]
        if len(put) % 2:
            w.part = "pencil"
            for i in range(6):
                a = math.tau * (i + 0.5) / 6
                o = x * math.cos(a) + y * math.sin(a)
                g = -x * math.sin(a) + y * math.cos(a)
                for h in range(5):
                    w.plate(c + v * (-150 + 47 * h) + o * 26, o, v, (28, 6, 45), hue if i % 2 else W.TEAMS[(len(put) + 1) % 3])
                w.plate(c + v * 104 + o * 21, W.unit(o + v * 0.4), W.unit(v - o * 0.4), (17, 5, 40), W.BLUE)
                w.plate(c + v * -190 + o * 27, o, v, (29, 7, 24), W.BLUE)
                w.plate(c + v * -216 + o * 19, o, v, (19, 12, 24), W.TEAMS[1])
            for h, r in ((131, 16), (149, 9), (164, 4)):
                w.plate(c + v * h, x, v, (r, r, 17), hue)
        else:
            w.part = "rubber"
            for i in range(4):
                for h in range(3):
                    lean = 9 * (h - 1)
                    w.plate(c + v * (i - 1.5) * 44 + x * 20 * (h - 1) + v * lean, x, y, (42, 18, 66), hue if i < 2 else W.BLUE)
            for i in range(9):                                   # and what it leaves behind
                q = 1.9 * i
                w.plate(c + v * (130 + 7 * i) + y * 30 * math.sin(q) + x * 16 * math.cos(2 * q), x, W.unit(v * math.cos(q) + y * math.sin(q)), (6, 5, 20), hue)


def build(w):
    letters(w)
    pencils(w)
    boxes(w)
    page(w)
    land.first(w, "letter", "pencil", "rubber", "box", "black", "white")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}

def read(way, nth, fov=84):
    """Stand in front of the word of this way with the clearest view of it, or the next clearest, and read it."""
    cells_at = np.array(sorted(GRID), float) * STEP
    out = []
    for word, cells, d in LAID:
        if d != way or len(word) < 5:
            continue
        mine = np.array(cells, float) * STEP
        m = mine.mean(axis=0)
        others = np.array([c for c in cells_at if np.min(np.linalg.norm(mine - c, axis=1)) > 1])
        n, right = (np.array((0, 1.0, 0)), np.array((1.0, 0, 0))) if way != 1 else (np.array((-1.0, 0, 0)), np.array((0, 1.0, 0)))
        for back in (300, 380, 460):
            for side in (-200, -90, 90, 200):
                for high in (-110, 40, 150):
                    p = m + n * back + right * side + np.array((0, 0, 1.0)) * high
                    if not 520 < np.linalg.norm(p) < 1090:
                        continue
                    room = min(np.min(np.linalg.norm(others - (p + (c - p) * f), axis=1)) for c in (mine[0], m, mine[-1]) for f in (0, 0.25, 0.5, 0.75))
                    out.append((round(min(room, 150)), word, p.tolist(), m.tolist()))
    out.sort(key=lambda x: (-x[0], x[1], x[2]))
    seen = []
    for _r, word, p, m in out:
        if word not in seen:
            seen.append(word)
        if len(seen) == nth + 1:
            return look(H @ np.array(p), H @ np.array(m), fov, H[:, 2])


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 30, "radius": 1080, "distance": 0.95, "centreOrigin": True, "fov": 62},
    "across": read(0, 0),
    "away": read(1, 0),
    "down": read(2, 0),
    "again": read(0, 1),
    "over": look(H @ np.array([-520.0, -300.0, 930.0]), H @ np.array([80.0, 60.0, 560.0]), 90, H[:, 2]),
}
PARTS = {"nucleus": "Meander", "membrane": "Bookstacks", "cytoplasm": ("Schoolroom", "streams"), "sky": "Parting"}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Allium", "element": "Mass", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 6), ("Silkmoth", "Space", 5), ("Beetle", "Mass", 5), ("Swallow", "Time", 4))]
HIVES = []
