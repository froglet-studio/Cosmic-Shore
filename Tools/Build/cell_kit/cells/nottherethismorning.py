"""A planetarium, in the afternoon, with the doors shut."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "nottherethismorning"
SEED = 593
NAME = "Not There This Morning"
DESCRIPTION = "A planetarium, in the afternoon, with the doors shut. All of these stars are holes in a ball with a lamp in it, and the man with the pointer has put them in the same places four times a day for thirty years. The Kettle. The Long Fish. The Frog, who is always about to jump. He has just got to the end of the Frog when he stops, because it has jumped. Nobody in the seats has noticed yet. Most of them are asleep."
ORIGIN = {
    "maker": "paid for by a man who had made his money in buttons and wanted to be shown the sky",
    "today": "the sky of a cell is outside it and cannot be reached; this one was brought in and hung up low",
    "needs": "stars that a pilot can join up with their own trail, and a cell that remembers the shape",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.0, 1.0, 0.0]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)

def ball_of(w, c, r, up, colour, pane=30, thick=11, skip=None, tall=1.0):
    """A ball in level courses. `tall` stretches it along `up`."""
    u, v = W.tangent_pair(up)
    rows = max(4, int(round(math.pi * r * (0.5 + tall / 2) / pane)))
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * r / pane)))
        for b in range(n):
            f = math.tau * (b + 0.5 * (a % 2)) / n
            across = v * math.cos(f) - u * math.sin(f)
            side = u * math.cos(f) + v * math.sin(f)
            o = up * math.sin(la) + side * math.cos(la)
            if skip and skip(o):
                continue
            go = side * -math.sin(la) + up * math.cos(la) * tall
            w.plate(c + side * r * math.cos(la) + up * r * tall * math.sin(la), W.unit(np.cross(across, go)), across,
                    (math.pi * r / rows * np.linalg.norm(go) * 0.93, thick, math.tau * math.cos(la) * r / n * 0.93), colour(o) if callable(colour) else colour)


def limb(w, pts, r, colour, step=34):
    """A round arm or leg along a bent line."""
    p = np.array(pts, float)
    for a, b in zip(p, p[1:]):
        g, L = W.unit(b - a), np.linalg.norm(b - a)
        n = max(1, int(round(L / step)))
        for k in range(n):
            w.ring(a + g * L * (k + 0.5) / n, g, r, L / n * 0.92, 11, max(6, int(r / 4.4)), colour, fill=0.93)


SKY = 1048
# each figure is its stars, across and up, and the lines between them
FIGURES = {
    "frog": ([(1.15, 0.30), (0.98, 0.72), (0.62, 0.86), (0.36, 0.58), (-0.55, 0.30), (-0.30, -0.12), (0.55, -0.08), (-1.05, 0.62), (-1.35, -0.10), (-1.80, -0.02), (0.72, -0.60), (1.10, -0.72), (0.74, 0.56)],
             [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 0), (4, 7), (7, 8), (8, 9), (6, 10), (10, 11)]),
    "kettle": ([(-0.6, -0.6), (0.6, -0.6), (0.78, 0.1), (0.42, 0.5), (-0.42, 0.5), (-0.78, 0.1), (1.28, 0.52), (-0.42, 0.98), (0.42, 0.98), (0.0, 0.62)],
               [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0), (2, 6), (4, 7), (7, 8), (8, 3), (3, 9), (9, 4)]),
    "fish": ([(-1.35, 0.0), (-0.8, 0.42), (0.0, 0.5), (0.7, 0.2), (1.2, 0.5), (1.2, -0.4), (0.7, -0.1), (0.0, -0.42), (-0.8, -0.38), (-0.85, 0.08)],
             [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 0), (3, 6)]),
    "spoon": ([(-1.2, -0.7), (-0.5, -0.25), (0.1, 0.1), (0.4, 0.55), (0.92, 0.75), (1.2, 0.4), (0.92, -0.02), (0.45, -0.05)],
              [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 2)]),
    "crown": ([(-0.9, -0.5), (-1.0, 0.45), (-0.48, 0.0), (0.0, 0.72), (0.48, 0.0), (1.0, 0.45), (0.9, -0.5)],
              [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 0)]),
    "boat": ([(-1.0, -0.3), (-0.55, -0.72), (0.55, -0.72), (1.0, -0.3), (0.0, -0.3), (0.0, 0.95), (0.72, 0.0), (-0.52, 0.0)],
             [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (4, 5), (5, 6), (6, 7), (7, 5)]),
}
PLACE = {"frog": (at(0.36, 1.75), 370), "kettle": (at(0.42, 3.2), 380), "fish": (at(0.50, 4.6), 380), "spoon": (at(0.40, 0.2), 370), "crown": (at(-0.55, 2.5), 330), "boat": (at(-0.55, 5.6), 360)}


def star(w, c, r, tone=GOLD):
    """Five points, facing in."""
    d = W.unit(c)
    a = W.unit(AXIS - d * float(AXIS @ d))
    s = np.cross(a, d)
    w.part = "star"
    for k in range(5):
        g = math.tau * k / 5
        o = a * math.cos(g) + s * math.sin(g)
        w.rod([c + o * r * 0.30, c + o * r * 1.12], r * 0.62, 18, r * 0.86, tone, normal=d, taper=lambda t: 1 - 0.55 * t, fill=0.96)
    w.ring(c - d * 6, d, r * 0.2, r * 0.36, 16, 6, tone, face="axis", fill=0.95)


def figure(w, name):
    m, k = PLACE[name]
    a = W.unit(AXIS - m * float(AXIS @ m))
    s = np.cross(a, m)
    stars, lines = FIGURES[name]
    where = [W.unit(m * SKY + s * x * k + a * y * k) * SKY for x, y in stars]
    w.part = "join"
    for i, j in lines:
        g = where[j] - where[i]
        L = np.linalg.norm(g)
        g = g / L
        w.rod([where[i] + g * 44, where[j] - g * 44], 34, 18, 48, JADE, normal=m, fill=0.95)
    for i, q in enumerate(where):
        star(w, q, 34 if i % 3 else 44, RUBY if name == "frog" else GOLD)


def projector(w):
    """Two balls full of holes, and a lamp in each."""
    w.part = "projector"
    f = W.unit(_x + AXIS * 0.35)
    s = _y
    c = AXIS * 700
    for e in (-1, 1):
        q = c + f * e * 150
        ball_of(w, q, 96, f, JADE, 32, 13)
        for i in range(11):                                    # the holes, with a glass in each
            t = np.asarray(W.fibonacci(11)[i], float)
            if float(t @ f) * e > -0.5:
                w.ring(q + t * 104, t, 15, 24, 14, 7, GOLD, fill=0.95)
    for k in range(6):
        o = s * math.cos(math.tau * k / 6) + np.cross(f, s) * math.sin(math.tau * k / 6)
        w.rod([c - f * 74 + o * 54, c + f * 74 + o * 54], 18, 18, 48, RUBY, normal=o, fill=0.95)
    w.ring(c, f, 66, 28, 20, 15, GOLD, fill=0.95)
    for e in (-1, 1):                                          # the fork that it turns in
        w.rod([c + s * e * 92, c + s * e * 142 - AXIS * 40, AXIS * (FLOOR + 76) + s * e * 120, AXIS * (FLOOR + 40) + s * e * 30], 32, 32, 44, RUBY, normal=f, fill=0.95)
    turned(w, AXIS * (FLOOR + 6), AXIS, [(0, 176), (30, 150), (42, 96)], lambda t, g: GOLD, course=28, pane=44, thick=14)


def beam(w, name):
    """And the light, on its way."""
    m, k = PLACE[name]
    f = W.unit(_x + AXIS * 0.35)
    q = AXIS * 700 + f * (150 if float(m @ f) > 0 else -150)
    g = W.unit(m * SKY - q)
    if np.linalg.norm(np.cross(q, g)) < 470 and float(q @ g) < 0:
        return
    L = np.linalg.norm(m * SKY - q)
    e = W.unit(np.cross(g, AXIS))
    u = np.cross(e, g)
    w.part = "beam"
    for i in range(6):
        o = e * math.cos(math.tau * i / 6) + u * math.sin(math.tau * i / 6)
        w.rod([q + g * t * L + o * (30 + 190 * t) for t in np.linspace(0.20, 0.66, 7)], 9, 9, 62, GOLD, normal=o, fill=0.8)


def seat(w, d, f, i, who):
    """Tipped back, so that you look up. That is the trouble with them."""
    s = np.cross(d, f)
    p = lambda x, y, z=0.0: d * (FLOOR + 8 + y) + f * x + s * z
    w.part = "seat"
    back = W.unit(d * 0.72 - f * 0.70)
    for z in (-1, 0, 1):
        for k in range(2):
            w.plate(p(-16 + 48 * k, 46 + 6 * k, z * 41), W.unit(d - f * 0.12), s, (45, 15, 38), RUBY)
        for k in range(3):
            w.plate(p(-52, 60, z * 41) + back * (24 + 46 * k), W.unit(np.cross(back, s)), s, (43, 15, 38), RUBY)
    for z in (-1, 1):
        w.rod([p(-60, 78, z * 72), p(50, 78, z * 72)], 20, 17, 48, JADE, normal=d, fill=0.95)
        w.rod([p(0, 8, z * 66), p(0, 68, z * 72)], 18, 18, 34, JADE, normal=f, fill=0.95)
    if who:
        w.part = "sitter"
        tone = GOLD if who == 1 else JADE
        c = p(-26, 84)
        limb(w, [c, c + back * 56, c + back * 88], 34, tone, 30)
        h = c + back * 136 + s * (20 if who == 2 else 0)
        ball_of(w, h, 35, W.unit(back + s * (0.5 if who == 2 else 0)), GOLD if who == 2 else JADE, 23, 10)
        limb(w, [c + f * 20 + d * 4, c + f * 84 + d * 6, c + f * 108 - d * 50], 24, tone, 30)


def planet(w, lo, la, r, i):
    """On a wire. The paint is coming off one of them."""
    c = at(la, lo) * 820
    w.part = "planet"
    tone = (RUBY, JADE, GOLD, RUBY)[i % 4]
    lean = W.unit(AXIS + _x * 0.4)
    ball_of(w, c, r, lean, tone, 28, 12)
    if i == 2:
        for q in (1.55, 1.95):
            w.ring(c, lean, r * q, r * 0.32, 10, int(r * q / 5.5), JADE, face="axis", fill=0.93)


def pointer(w):
    """The arrow of light that he does it with. It is pointing at where the Frog was."""
    m = at(0.20, 1.08)
    a = W.unit(PLACE["frog"][0] - m * float(PLACE["frog"][0] @ m))
    w.part = "arrow"
    q = m * 985
    w.rod([q - a * 110, q + a * 70], 34, 18, 45, GOLD, normal=m, fill=0.95)
    for e in (-1, 1):
        w.rod([q + a * 128, q + a * 46 + np.cross(m, a) * e * 78], 32, 18, 44, GOLD, normal=m, fill=0.95)


RAKE = [(0.02, 10, 0.0), (-0.48, 9, 0.3), (-0.95, 6, 0.1)]


def cut(d, more=0.0):
    return angle(d, at(-1.45, 0.0)) < 0.24 + more


def build(w):
    projector(w)
    for name in FIGURES:
        figure(w, name)
    for name in ("frog", "kettle", "spoon", "fish"):
        beam(w, name)
    pointer(w)
    i = 0
    for la, n, off in RAKE:
        for k in range(n):
            d = at(la, math.tau * k / n + off)
            f = W.unit(AXIS - d * float(AXIS @ d))
            i += 1
            seat(w, d, f, i, (0, 1, 0, 2, 0, 0, 2)[i % 7])
    for i, (lo, la, r) in enumerate(((2.5, 0.12, 62), (3.95, 0.02, 84), (5.45, 0.18, 74), (1.0, -0.42, 56))):
        planet(w, lo, la, r, i)
    w.part = "rim"                                             # the painted roofs of the town, all the way round
    for k in range(40):
        lo = math.tau * k / 40
        d = at(-0.16, lo)
        tall = (70, 120, 90, 160, 60, 110, 82, 190)[(k * 5) % 8]
        w.plate(d * 1070 + AXIS * tall / 2, d, AXIS, (150, 16, tall), W.BLUE)
    w.part = "panel"
    rows = 24
    for r in range(rows):
        la = -math.pi / 2 + math.pi * (r + 0.5) / rows
        n = max(4, int(round(math.tau * math.cos(la) * WALL / 190)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (r % 2)) / n)
            if not cut(d, 0.05):
                w.plate(d * (WALL + 10), d, W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.95, 14, math.tau * math.cos(la) * WALL / n * 0.96), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if all(abs(math.asin(float(d @ AXIS)) - q[0]) > 0.16 for q in RAKE) and float(d @ AXIS) < 0.80]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.16) and all(rest(x, 0.36, [m]) for m, _ in PLACE.values())][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "star", "arrow", "join", "beam")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": eye(at(0.02, 4.5) * 930, at(0.42, 2.35) * 900, AXIS, 106),
    "frog": eye(at(0.10, 1.95) * 560 + AXIS * 60, PLACE["frog"][0] * 1048, AXIS, 88),
    "machine": eye(at(0.72, 0.95) * 960, AXIS * 700, AXIS, 88),
    "seats": eye(at(0.36, 5.05) * 840, at(-0.12, 4.35) * 540, AXIS, 94),
    "kettle": eye(at(0.02, 3.55) * 560, PLACE["kettle"][0] * 1048, AXIS, 92),
    "planets": eye(at(0.10, 3.05) * 860, at(0.05, 4.05) * 830, AXIS, 92),
}
PARTS = {"nucleus": "Windings", "cytoplasm": ("Dust", "clumps"), "sky": "Starfield"}
FLORA = [
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.2},
    {"species": "GhostBells", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "StickInsect", "element": "Mass", "count": 2},
    {"species": "Owl", "element": "Time", "count": 4},
    {"species": "Comet", "element": "Charge", "count": 4},
    {"species": "Swift", "element": "Space", "count": 4},
    {"species": "Crayfish", "element": "Mass", "count": 3},
]
HIVES = []
