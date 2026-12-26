"""The inside of a snow house in a storm, with a bear in the doorway."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, choose, hull, line

KEY = "shutthedoor"
SEED = 503
NAME = "Shut the Door"
DESCRIPTION = "The inside of a snow house in a storm, with a bear in the doorway. It has its head and one arm in and the rest of it will not fit. It is not angry. It smelled fish. The dogs have decided to be asleep, the seal has come up to look, and the two people by the lamp are each waiting for the other one to get up and shut the door."
ORIGIN = {
    "maker": "cut out of one drift with one knife, in the hour before the weather came",
    "today": "a cell is a wall with life inside it; this is the same thing, built by hand, for one night",
    "needs": "a wall that keeps something in and something else out, and cannot quite do both",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.0, 1.0, -0.05]))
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


DOOR = at(-0.06, 0.4)
_du = W.unit(AXIS - DOOR * float(AXIS @ DOOR))
_ds = np.cross(_du, DOOR)


def bear(w):
    """As much of a bear as there is room for."""
    c, S = DOOR * 905 + _du * 40, 1.28
    f = -DOOR
    p = lambda x, y, z=0.0: c + (f * x + _du * y + _ds * z) * S
    w.part = "bear"
    hull(w, p(0, 0), f, _du, [(S * x, S * h, S * b, S * y) for x, h, b, y in ((-120, 170, 184, 0), (-60, 160, 172, 0), (20, 128, 136, 6), (90, 84, 86, -10), (150, 62, 62, -24), (196, 50, 52, -28), (208, 22, 26, -28))], JADE, pane=50, thick=13,
         skip=lambda q: float((q - c) @ f) > 148 and abs(float((q - c) @ _du) + 78) < 20)
    for e in (-1, 1):
        w.ring(p(-46, 158, 124 * e), W.unit(f + _du * 0.4), 52, 46, 26, 13, JADE, fill=0.95)
    limb(w, [p(-90, -70, 210), p(40, -130, 236), p(170, -190, 206)], 74, JADE, 44)
    w.part = "bear face"
    w.ring(p(214, -14), f, 34, 34, 30, 10, RUBY, fill=0.95)
    for e in (-1, 1):
        w.ring(p(66, 66, 76 * e), W.unit(f + _ds * e * 0.6 + _du * 0.3), 24, 24, 16, 10, RUBY, fill=0.95)
    w.rod([p(120, -62, -60), p(190, -66, 0), p(120, -62, 60)], 13, 12, 30, RUBY, normal=_du, fill=0.92)
    w.part = "claw"
    for k in range(5):
        q = p(196, -204, 206 + (k - 2) * 25)
        w.rod([q, q + f * 54 - _du * 20], 20, 17, 30, GOLD, normal=_ds, taper=lambda t: 1 - 0.5 * t, fill=0.95)


def person(w, d, f, S, tone, i):
    """In a coat with a fur hood, sat down, and not getting up."""
    s = np.cross(d, f)
    p = lambda x, y, z=0.0: d * (FLOOR + 6) + (f * x + d * y + s * z) * S
    w.part = "coat"
    ball_of(w, p(0, 62), 62 * S, d, tone, 28 * S, 12, tall=1.15)
    for e in (-1, 1):
        limb(w, [p(30, 24, 30 * e), p(104, 26, 40 * e)], 24 * S, tone, 32 * S)
        limb(w, [p(10, 104, 54 * e), p(56, 74, 62 * e), p(88, 86, 24 * e)], 18 * S, tone, 30 * S)
        w.ring(p(110, 28, 40 * e), d, 20 * S, 36 * S, 14, 8, GOLD, fill=0.95)
    h = p(4, 168)
    ball_of(w, h, 46 * S, d, tone, 24 * S, 11, skip=lambda o: angle(o, f) < 0.86)
    w.part = "hood"
    w.ring(h + f * 32 * S, f, 40 * S, 22, 24, 15, GOLD if tone != GOLD else RUBY, fill=0.95)
    w.part = "face"
    for e in (-1, 1):
        w.ring(h + f * 34 * S + s * 13 * e * S + d * 6, f, 6 * S, 10, 8, 6, JADE, fill=0.94)


def dog(w, d, a, S, tone):
    """Curled up nose to tail. One ear is up."""
    s = np.cross(d, a)
    c = d * (FLOOR + 6)
    R = 92 * S
    w.part = "dog"
    ring = lambda x, r=R, y=34: c + (a * math.cos(x) + s * math.sin(x)) * r + d * y * S
    n = 10
    for k in range(n):
        x = 0.75 + 4.2 * (k + 0.5) / n
        g = W.unit(-a * math.sin(x) + s * math.cos(x))
        w.ring(ring(x), g, (26 + 17 * math.sin(math.pi * (k + 1) / (n + 1))) * S, 4.2 * (R - 26 * S) / n * 0.9, 12, 10, tone, fill=0.94)
    h = ring(0.36, R * 0.92, 38)
    f = W.unit(a * math.sin(0.36) - s * math.cos(0.36))
    ball_of(w, h, 36 * S, d, tone, 21 * S, 10)
    w.ring(h + f * 44 * S - d * 8, f, 17 * S, 34 * S, 11, 8, tone, fill=0.95)
    w.part = "dog face"
    w.ring(h + f * 66 * S - d * 6, f, 8 * S, 14, 10, 6, RUBY if tone != RUBY else GOLD, fill=0.95)
    for e in (-1, 1):
        o = np.cross(d, f) * e
        w.rod([h + d * 32 * S + o * 20 * S, h + d * (74 if e > 0 else 44) * S + o * (28 if e > 0 else 52) * S], 25 * S, 11, 24 * S, tone, normal=f, taper=lambda t: 1 - 0.5 * t, fill=0.95)
    w.part = "tail"
    w.rod([ring(x, R * 1.22, 44) for x in np.linspace(5.05, 6.2, 7)], 34 * S, 30 * S, 28 * S, GOLD if tone != GOLD else JADE, normal=d, fill=0.94)


def fish(w, c, go, up, S, tone):
    w.part = "fish"
    hull(w, c, go, up, [(-60 * S, 9 * S, 7 * S, 0), (-20 * S, 26 * S, 15 * S, 0), (30 * S, 25 * S, 15 * S, 0), (62 * S, 9 * S, 8 * S, 0)], tone, pane=25 * S, thick=9)
    for e in (-1, 1):
        w.rod([c - go * 60 * S, c - go * 100 * S + up * e * 28 * S], 20 * S, 8, 22 * S, tone, normal=np.cross(go, up), fill=0.94)


def rack(w, d, a):
    """Supper, and several suppers after it."""
    s = np.cross(d, a)
    foot = d * FLOOR
    w.part = "rack"
    for e in (-1, 1):
        for g in (-1, 1):
            w.rod([foot - d * 14 + a * e * 190 + s * g * 60, foot + d * 262 + a * e * 178], 19, 19, 40, RUBY, normal=a, fill=0.93)
    for y in (264, 146):
        w.rod([foot + d * y - a * (170 if y > 200 else 158), foot + d * y + a * (170 if y > 200 else 158)], 17, 17, 40, RUBY, normal=d, fill=0.93)
    for k in range(4):
        fish(w, foot + d * 196 + a * (k - 1.5) * 84, -d, a, 0.86, GOLD)


def hole(w, d):
    """The hole in the ice, and who is in it."""
    a = W.unit(DOOR - d * float(DOOR @ d))
    w.part = "ice hole"
    w.ring(d * (FLOOR + 14), d, 142, 44, 24, 22, W.BLUE, face="axis", fill=0.94)
    w.ring(d * (FLOOR + 22), d, 112, 14, 30, 20, JADE, fill=0.95)
    c = d * (FLOOR + 10)
    w.part = "seal"
    ball_of(w, c + d * 60, 66, d, RUBY, 31, 12, tall=1.35)
    h = c + d * 164 + a * 10
    ball_of(w, h, 52, d, RUBY, 27, 11)
    w.ring(h + a * 52 - d * 8, a, 24, 26, 13, 8, RUBY, fill=0.95)
    w.part = "seal face"
    w.ring(h + a * 68 - d * 2, a, 9, 14, 11, 6, GOLD, fill=0.95)
    for e in (-1, 1):
        o = np.cross(d, a) * e
        w.ring(h + a * 44 + o * 26 + d * 22, W.unit(a + o * 0.5), 11, 14, 11, 7, GOLD, fill=0.95)
        for k in range(3):
            w.rod([h + a * 58 + o * 26 - d * (4 + 8 * k), h + a * 66 + o * 82 + d * (10 - 16 * k)], 7, 7, 28, W.BLUE, normal=d, fill=0.92)


def kayak(w, d, a):
    c = d * 905
    w.part = "kayak"
    hull(w, c, a, -d, [(-360, 8, 8, 26), (-220, 34, 46, 8), (0, 46, 66, 0), (220, 34, 46, 8), (360, 8, 8, 26)], RUBY, pane=50, thick=12, skip=lambda q: abs(float((q - c) @ a)) < 64 and float((q - c) @ d) < -20)
    w.ring(c - d * 46, d, 60, 22, 17, 14, GOLD, face="axis", fill=0.95)
    for e in (-1, 1):
        w.rod([c + a * e * 210 + d * 48, W.unit(c + a * e * 210) * 1090], 11, 11, 36, GOLD, normal=a, fill=0.9)


def lamp(w, d):
    w.part = "lamp"
    w.ring(d * (FLOOR + 22), d, 78, 44, 30, 15, JADE, face="axis", fill=0.95)
    w.part = "flame"
    for k in range(9):
        o = line(d, math.tau * k / 9) * (22 + 20 * (k % 2))
        w.rod([d * (FLOOR + 44) + o, d * (FLOOR + 110 + 26 * (k % 3)) + o * 0.6], 19, 15, 26, GOLD, normal=o, taper=lambda t: 1 - 0.7 * t, fill=0.94)


def sled(w, d, a):
    s = np.cross(d, a)
    p = lambda x, y, z: d * (FLOOR + y) + a * x + s * z
    w.part = "sled"
    for e in (-1, 1):
        w.rod([p(-190, 34, 62 * e), p(-90, 14, 62 * e), p(90, 14, 62 * e), p(180, 40, 62 * e), p(214, 104, 62 * e)], 22, 22, 40, GOLD, normal=s, fill=0.93)
    for k in range(6):
        w.rod([p(-160 + 60 * k, 56, -76), p(-160 + 60 * k, 56, 76)], 38, 14, 50, JADE, normal=d, fill=0.94)
    w.part = "fur"
    for x in range(4):
        for z in range(3):
            w.plate(p(-120 + 62 * x, 84 + 18 * math.sin(2.1 * x + z), (z - 1) * 50), W.unit(d + a * 0.2 * math.sin(3 * x)), a, (45, 24, 56), RUBY)


def shoe(w, m, i):
    """A snowshoe, hung up to dry."""
    up = W.unit(AXIS - m * float(AXIS @ m) + 1e-6)
    s = np.cross(up, m)
    c = m * (WALL - 36)
    w.part = "snowshoe"
    w.rod([c + s * 62 * math.sin(x) + up * (118 * math.cos(x) - 34 * (math.cos(x) < -0.6)) for x in np.linspace(0, math.tau, 26)[:-1]], 20, 16, 28, GOLD, normal=m, closed=True, fill=0.94)
    for y in range(-3, 4):
        w.rod([c + up * y * 28 - s * 44 * math.sqrt(1 - (y / 5) ** 2), c + up * y * 28 + s * 44 * math.sqrt(1 - (y / 5) ** 2)], 9, 9, 34, JADE, normal=m, fill=0.92)


LAMP = at(-0.30, 2.6)
PEOPLE = [W.unit(LAMP + line(LAMP, x) * 0.52) for x in (0.4, 2.7)]
HOLE = at(0.42, 1.15)
RACK = at(0.42, 4.6)
SLED = at(-0.75, 5.0)
KAYAK = at(0.95, 3.2)
DOGS = choose(4, 0.60, lambda d: rest(d, 0.56, PEOPLE, [HOLE, SLED]) and rest(d, 0.62, [RACK]) and rest(d, 0.40, [LAMP]) and rest(d, 0.72, [DOOR]), 1300)
SHOES = [at(0.30, 2.35), at(0.30, 2.62)]
TOP_ = at(1.35, 0.4)
WINDOW = at(0.45, 5.6)


def cut(d, more=0.0):
    z = float(d @ DOOR)
    if z > 0.5:
        x, y = float(d @ _ds) / z, float(d @ _du) / z
        if abs(x) < 0.33 + more and -0.36 - more < y < math.sqrt(max(0, 0.1156 - x * x)) + more:
            return True
    return angle(d, TOP_) < 0.11 + more or angle(d, WINDOW) < 0.17 + more


def build(w):
    bear(w)
    for i, d in enumerate(PEOPLE):
        f = DOOR - d * float(DOOR @ d) + 0.6 * W.unit(LAMP - d * float(LAMP @ d))
        person(w, d, W.unit(f - d * float(f @ d)), 1.42, (JADE, RUBY)[i], i)
    lamp(w, LAMP)
    for i, d in enumerate(DOGS):
        dog(w, d, line(d, 1.7 * i), 1.25, (GOLD, JADE, RUBY)[i % 3])
    hole(w, HOLE)
    rack(w, RACK, line(RACK, 0.4))
    sled(w, SLED, line(SLED, 0.8))
    kayak(w, KAYAK, line(KAYAK, 1.2))
    for i, m in enumerate(SHOES):
        shoe(w, m, i)
    w.part = "arch"                                            # the doorway, two courses thick
    for k, (r, y) in enumerate(((0.39, WALL - 26), (0.48, WALL - 78))):
        pts = [(-r, -0.38), (-r, -0.19)] + [(-r * math.cos(x), r * math.sin(x)) for x in np.linspace(0, math.pi, 15)] + [(r, -0.19), (r, -0.38)]
        w.rod([W.unit(DOOR + _ds * x + _du * z) * y for x, z in pts], 84 - 20 * k, 62, 86, GOLD if k else RUBY, normal=DOOR, fill=0.94)
    w.part = "window"                                          # a sheet of clear ice let into the wall
    w.ring(WINDOW * (WALL - 18), WINDOW, 214, 44, 34, 22, JADE, fill=0.95)
    for k in range(3):
        o = line(WINDOW, math.pi * k / 3)
        w.rod([WINDOW * (WALL - 16) - o * 180, WINDOW * (WALL - 16) + o * 180], 11, 11, 60, W.BLUE, normal=WINDOW, fill=0.94)
    w.part = "snow"                                            # what is coming in round the bear
    for k in range(40):
        t = (k + 0.5) / 40
        q = DOOR * (900 - 420 * t) + _ds * (300 * math.sin(5.1 * k) * (0.6 + t)) + _du * (260 + 90 * math.sin(3.3 * k) - 240 * t * t)
        if np.linalg.norm(q) > 480:
            for x in range(3):
                o = _du * math.cos(math.pi * x / 3 + k) + _ds * math.sin(math.pi * x / 3 + k)
                w.add(q + o * 17 * (x > 0), W.frame(o, DOOR), (8, 8, 26), W.BLUE)
    w.part = "snow block"                                      # one long spiral of blocks, cut with a knife
    rows = 17
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 205)))
        for b in range(n):
            x = math.tau * (b + 0.5 * (a % 2)) / n
            d = at(la + (x / math.tau - 0.5) * math.pi / rows * 0.6, x)
            if not cut(d, 0.05):
                w.plate(d * (WALL + 4), d, W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.93, 26, math.tau * math.cos(la) * WALL / n * 0.95), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.34, PEOPLE, DOGS) and rest(d, 0.40, [HOLE, SLED]) and rest(d, 0.48, [RACK]) and rest(d, 0.24, [LAMP])]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.14) and rest(x, 0.24, SHOES)][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "bear face", "claw", "seal face", "dog face", "face", "hood")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": eye(-DOOR * 60 + _du * 740 - _ds * 420, DOOR * 900, _du, 98),
    "bear": eye(DOOR * 480 + _du * 300 - _ds * 300, DOOR * 900 - _du * 20, _du, 92),
    "people": eye(LAMP * 640 + W.unit(DOOR - LAMP * float(DOOR @ LAMP)) * 620, LAMP * 580, LAMP, 92),
    "seal": eye(HOLE * 620 + W.unit(DOOR - HOLE * float(DOOR @ HOLE)) * 330, HOLE * 580, HOLE, 90),
    "dogs": front(DOGS[1], 0.6, 640, 330, 520, 0),
    "fish": front(RACK, 0.4 + math.pi / 2, 660, 420, 620, 0),
}
PARTS = {"nucleus": "Windings", "cytoplasm": ("Snowflake", "even"), "sky": "Starfield"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Hare", "element": "Mass", "count": 4},
    {"species": "Penguin", "element": "Time", "count": 3},
    {"species": "Jerboa", "element": "Charge", "count": 4},
    {"species": "Hopper", "element": "Space", "count": 4},
    {"species": "Fox", "element": "Mass", "count": 3},
]
HIVES = []
