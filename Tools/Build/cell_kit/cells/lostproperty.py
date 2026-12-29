"""The lost property office: everything anybody ever left on a train, as big as houses, with a pigeonhole for each."""
import math

import numpy as np

import quilt as Q
import room
import world as W

KEY = "lostproperty"
SEED = 239
NAME = "Lost Property"
DESCRIPTION = "Where everything goes that was left on a train. Bicycles stand about on the floor with suitcases lying open between them, alarm clocks have all stopped at different times, and overhead hang a hundred years of keys. Fly through one side of somebody's spectacles and back by the other."
ORIGIN = {
    "maker": "left behind: nobody made this place, it is what is over when everybody has gone home",
    "today": "a crystal that nobody takes stays where it is; so does everything here",
    "needs": "a thing that remembers who dropped it, and drifts towards them when they come by again",
}
JADE, RUBY, GOLD = W.TEAMS
WALL = 1118.0
AXIS = W.unit(np.array([0.21, 0.95, 0.22]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


def angle(a, b):
    return math.acos(float(np.clip(a @ b, -1, 1)))


def turned(w, foot, up, profile, colour, course=46, pane=52, thick=10, skip=None):
    """A thing off a wheel, in courses. profile = [(height, radius)]; colour(t, f) for t up the profile and f round it; skip(p) leaves a hole."""
    p = np.array(profile, float)
    walk = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    u, v = W.tangent_pair(up)
    n = max(2, int(round(walk[-1] / course)))
    for a in range(n):
        t = (a + 0.5) / n
        (h0, r0), (h1, r1), (h, r) = (tuple(np.interp(x * walk[-1], walk, p[:, j]) for j in (0, 1)) for x in (t - 0.5 / n, t + 0.5 / n, t))
        many = max(6, int(round(math.tau * r / pane)))
        for b in range(many):
            f = math.tau * (b + 0.5 * (a % 2)) / many
            o = u * math.cos(f) + v * math.sin(f)
            c = foot + up * h + o * r
            if skip and skip(c):
                continue
            go = W.unit(up * (h1 - h0) + o * (r1 - r0))
            w.plate(c, W.unit(o * (h1 - h0) - up * (r1 - r0)), go, (math.tau * r / many * 0.92, thick, math.hypot(h1 - h0, r1 - r0) * 0.93), colour(t, f))


def bicycle(w, d, face, team):
    """A bicycle, seen square on from `face`: two spoked wheels, a diamond frame, a saddle and bent handlebars."""
    go = np.cross(d, face)
    p = lambda x, y, z=0.0: d * (452 + 1.25 * y) + go * 1.25 * x + face * z
    R = 116
    back, front, crank, seat, head = (-128, 104), (134, 104), (-22, 92), (-66, 232), (92, 238)
    for x, y in (back, front):
        w.part = "wheel"
        w.ring(p(x, y), face, R, 24, 25, 20, team, fill=0.94)
        w.ring(p(x, y), face, R - 20, 8, 10, 18, W.BLUE, fill=0.93)
        w.ring(p(x, y), face, 14, 14, 22, 6, W.BLUE)
        for k in range(9):
            f = math.tau * k / 9
            o = go * math.cos(f) + d * math.sin(f)
            w.rod([p(x, y) + o * 25, p(x, y) + o * (R - 28)], 6, 6, 32, W.BLUE, normal=face, fill=0.96)
    w.part = "bicycle"
    for a, b, thick in ((crank, head, 27), (seat, head, 25), (crank, seat, 25), (head, front, 23), (seat, back, 19), (crank, back, 19)):
        A, B = p(*a), p(*b)
        e = W.unit(B - A)
        w.rod([A + e * 20, B - e * 22], thick, thick, 44, team, normal=face, fill=0.94)
    w.rod([p(-72, 250), p(-78, 276)], 14, 14, 26, W.BLUE, normal=face)
    w.plate(p(-92, 288), d, go, (46, 13, 40), team)
    w.plate(p(-52, 288), d, go, (24, 11, 38), team)
    w.rod([p(94, 254), p(104, 294)], 14, 14, 40, W.BLUE, normal=face)
    for e in (-1, 1):
        w.rod([p(104, 300, e * 4), p(110, 303, e * 44), p(92, 300, e * 74), p(56, 290, e * 80)], 13, 13, 36, W.BLUE, normal=d, fill=0.92)
        c = p(crank[0] + e * 28, crank[1] - e * 24, e * 24)
        w.rod([p(crank[0], crank[1], e * 24), c], 10, 9, 38, W.BLUE, normal=face)
        w.plate(c + face * e * 20, d, face, (20, 9, 32), W.BLUE)


def spectacles(w, c, face, up, team):
    """A pair of spectacles with their arms open and no glass in them. Each side is a gate."""
    side = np.cross(up, face)
    for e in (-1, 1):
        w.ring(c + side * e * 112, face, 88, 24, 20, 16, team, fill=0.94)
        w.plate(c + side * e * 216 + up * 26, face, side, (24, 18, 26), W.BLUE)
        arm = [c + side * e * 226 + up * 26 - face * z - up * max(0.0, z - 210) * 0.7 for z in (14, 80, 160, 220, 270, 300)]
        w.rod(arm, 19, 12, 44, team, normal=side, fill=0.94)
        w.plate(c + side * e * 26 - up * 34 - face * 16, W.unit(side * e + face * 0.4), up, (15, 8, 30), W.BLUE)
    w.rod([c + side * x + up * (12 + 10 * math.cos(x / 14)) for x in np.linspace(-20, 20, 9)], 19, 17, 19, team, normal=face, fill=0.92)


def key(w, d, r, face, team, kind):
    """A key on a string: a bow with one hole or three, a long stem, and a bit cut two ways."""
    side = np.cross(d, face)
    c = d * r
    w.part = "key"
    if kind:                                                   # a clover of three rings
        top = 0
        for f in (math.pi / 2, math.pi / 2 + 2.1, math.pi / 2 - 2.1):
            q = c + (side * math.cos(f) + d * math.sin(f)) * 50
            w.ring(q, face, 38, 21, 17, 9, team, fill=0.92)
        stem = c - d * 72
        top = 104
    else:
        w.ring(c, face, 78, 27, 19, 16, team, fill=0.94)
        stem = c - d * 96
        top = 94
    w.rod([stem, stem - d * 212], 25, 25, 42, team, normal=face, fill=0.94)
    w.ring(stem - d * 14, d, 22, 12, 15, 7, W.BLUE)
    for j, long in enumerate(((60, 34, 60), (44, 66, 30))[kind]):
        w.plate(stem - d * (150 + 25 * j) + side * (15 + long / 2), face, side, (20, 16, long), team)
    w.rod([c + d * top, d * (WALL - 10)], 7, 7, 40, W.BLUE, normal=face, fill=0.95)


def suitcase(w, d, face, team):
    """A suitcase lying open, its lid leaning back, with straps across and a handle in front."""
    side = np.cross(d, face)
    L, D, H = 236, 160, 62
    foot = d * 462

    def tray(c, up, out, floor):
        """One half: a panel, and four sides standing on it."""
        for x in range(5):
            for y in range(4):
                if floor:
                    w.plate(c + side * (x - 2) * L / 5 + out * (y - 1.5) * D / 4, up, side, (D / 4 * 0.92, 9, L / 5 * 0.93), W.BLUE if x in (1, 3) else team)
        for e in (-1, 1):
            for x in range(5):
                w.plate(c + side * (x - 2) * L / 5 + out * e * (D / 2 + 5) + up * (H / 2 + 6), out, side, (H, 9, L / 5 * 0.93), W.BLUE if x in (1, 3) else team)
            for y in range(4):
                w.plate(c + side * e * (L / 2 + 5) + out * (y - 1.5) * D / 4 + up * (H / 2 + 6), side, out, (H, 9, D / 4 * 0.92), team)
            for g in (-1, 1):                                  # a metal corner
                w.add(c + side * e * (L / 2 + 8) + out * g * (D / 2 + 8) + up * (H / 2 + 6), W.frame(up, out), (15, 15, H * 0.94), W.BLUE, W.SHIELDED)

    w.part = "suitcase"
    tray(foot, d, face, True)
    lean = 0.30
    up2 = W.unit(face * math.cos(lean) + d * math.sin(lean))
    out2 = W.unit(d * math.cos(lean) - face * math.sin(lean))
    tray(foot - face * (D / 2 + 34) + d * (H + 22) + out2 * (D / 2 + 12) - up2 * 12, up2, out2, True)
    f = foot + face * (D / 2 + 14) + d * 40
    w.rod([f - side * 34, f - side * 30 + face * 26, f + side * 30 + face * 26, f + side * 34], 14, 14, 30, W.BLUE, normal=d, fill=0.9)


def clock(w, d, face, team, hour, minute):
    """An alarm clock with no glass and no back, so that a pilot can go in past the hands. Two bells and a hammer on top."""
    side = np.cross(d, face)
    R = 108
    c = d * (470 + R + 30)
    w.part = "clock"
    for z in (-22, 22):
        w.ring(c + face * z, face, R, 40, 13, 17, team, fill=0.93)
    w.ring(c + face * 48, face, R - 10, 14, 26, 18, W.BLUE, fill=0.93)
    for k in range(12):                                        # the hours stand round the rim, the quarters longer
        f = math.tau * k / 12
        o = d * math.cos(f) + side * math.sin(f)
        long = 24 if k % 3 == 0 else 13
        w.plate(c + face * 36 + o * (R - 22 - long / 2), face, o, (9, 9, long), W.BLUE)
    for turn, long, wide in ((hour / 12, 44, 13), (minute / 60, 68, 10)):
        o = d * math.cos(math.tau * turn) + side * math.sin(math.tau * turn)
        w.plate(c + face * 24 + o * long * 0.56, face, o, (wide, 9, long), team)
    w.add(c + face * 24, W.frame(face, d), (15, 15, 14), W.BLUE, W.SHIELDED)
    for e in (-1, 1):
        o = W.unit(d + side * e * 0.72)
        turned(w, c + o * (R + 26), o, [(0, 50), (24, 42), (44, 14)], lambda t, f: team, course=22, pane=30)
        w.rod([c + o * (R + 8), c + o * (R + 26)], 12, 12, 17, W.BLUE, normal=face)
        q = W.unit(-d + side * e * 0.62)
        w.rod([c + q * (R + 10), c + q * (R + 40)], 17, 17, 30, W.BLUE, normal=face)
    w.rod([c + d * (R + 10), c + d * (R + 62)], 10, 10, 26, W.BLUE, normal=face)
    w.add(c + d * (R + 72), W.frame(side, d), (18, 18, 40), W.BLUE)


def choose(want, gap, ok, seed=700):
    """`want` directions at least `gap` apart that pass ok(d)."""
    got = []
    for d in W.fibonacci(seed):
        if ok(d) and all(angle(d, g) > gap for g in got):
            got.append(d)
            if len(got) == want:
                break
    return got


def line(d, f):
    u, v = W.tangent_pair(d)
    return u * math.cos(f) + v * math.sin(f)


BIKES = choose(6, 0.98, lambda d: True, 300)
CLOCKS = choose(6, 0.60, lambda d: all(angle(d, g) > 0.60 for g in BIKES), 900)
CASES = choose(8, 0.52, lambda d: all(angle(d, g) > 0.56 for g in BIKES) and all(angle(d, g) > 0.50 for g in CLOCKS), 1500)
MOUTHS = [(d, 0.21) for d in choose(5, 0.95, lambda d: abs(d @ AXIS) < 0.8, 500)]
off = lambda d, a: all(angle(d, m) > r + a for m, r in MOUTHS)
PAIRS = choose(8, 0.62, lambda d: off(d, 0.10) and all(angle(d, g) > 0.24 for g in BIKES), 900)
KEYS = choose(20, 0.34, lambda d: off(d, 0.07) and all(angle(d, g) > 0.36 for g in PAIRS), 1800)


def build(w):
    for i, d in enumerate(BIKES):
        bicycle(w, d, line(d, i * 2.2), RUBY)
    for i, d in enumerate(CLOCKS):
        clock(w, d, line(d, i * 1.4 + 0.5), GOLD, 1.7 + 2.9 * i, (42 + 17 * i) % 60)
    for i, d in enumerate(CASES):
        suitcase(w, d, line(d, i * 1.9), JADE)
    w.part = "spectacles"
    for i, d in enumerate(PAIRS):
        spectacles(w, d * 890, line(d, i * 1.3), d, JADE)
    for i, d in enumerate(KEYS):
        key(w, d, 960 - 40 * (i % 3), line(d, i * 2.4), GOLD, i % 2)
    w.part = "mouth"
    for m, a in MOUTHS:
        n = int(math.tau * math.sin(a) * WALL / 58)
        for k in range(n):
            d = W.unit(m * math.cos(a) + line(m, math.tau * k / n) * math.sin(a))
            w.plate(d * (WALL - 22), d, d - m * math.cos(a), (51, 60, 56), W.BLUE)
    w.part = "pigeonholes"                                     # backs, and the boards between them
    rows = 22
    for a in range(rows):
        l0, l1 = (-math.pi / 2 + math.pi * (a + k) / rows for k in (0, 1))
        la = (l0 + l1) / 2
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 160)))
        for b in range(n):
            for k in range(4):                                 # four panes to a back
                d = at(la + (k // 2 - 0.5) * (l1 - l0) / 2, math.tau * (b + 0.5 * (a % 2) + (k % 2 - 0.5) * 0.5) / n)
                if off(d, 0.07):
                    w.plate(d * (WALL + 30), d, W.unit(np.cross(AXIS, d)), (74, 10, math.tau * math.cos(la) * WALL / n * 0.46), W.BLUE)
            d = at(la, math.tau * (b + 0.5 * (a % 2) + 0.5) / n)
            if off(d, 0.09) and n > 5:
                e = W.unit(np.cross(AXIS, d))
                w.plate(d * (WALL - 6), e, np.cross(e, d), (50, 9, 142), W.BLUE)
            d = at(l1, math.tau * (b + 0.5 * (a % 2)) / n)
            if off(d, 0.09) and a < rows - 1 and n > 5:
                e = W.unit(np.cross(AXIS, d))
                w.plate(d * (WALL - 6), np.cross(e, d), e, (50, 9, math.tau * math.cos(l1) * WALL / n * 0.9), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.125):
        n = max(3, int(round(math.tau * math.cos(la) * 440 / 56)))
        for b in range(n):
            d = at(la, math.tau * b / n)
            w.plate(d * 435, d, W.unit(np.cross(AXIS, d)), (49, 8, 49), W.BLUE)
    clear = [d for d in W.fibonacci(300) if min(angle(d, f) for f in BIKES + CLOCKS + CASES) > 0.33]
    for k, j in enumerate(Q.spaced(np.array(clear) * 440, 80)):
        w.sow(clear[j] * 441, clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(260) if off(x, 0.1) and all(angle(x, p) > 0.13 for p in KEYS)][:44]:
        w.sow(d * (WALL + 14), -d, W.WATER)
    Q.first(w, "bicycle")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


_b, _bf = BIKES[4], line(BIKES[4], 8.8)
_s, _sf = PAIRS[2], line(PAIRS[2], 2.6)
_c, _cf = CLOCKS[1], line(CLOCKS[1], 1.9)
_e, _ef = CASES[3], line(CASES[3], 5.7)
SHOTS = {
    "whole": eye(_c * 760 + _cf * 520 - np.cross(_c, _cf) * 60, _c * 610, _c, 96),
    "bicycle": eye(_b * 640 + _bf * 380 + np.cross(_b, _bf) * 60, _b * 610, _b, 84),
    "spectacles": eye(_s * 860 + _sf * 400 + np.cross(_s, _sf) * 100, _s * 880, _s, 84),
    "clock": eye(_c * 620 + _cf * 300 - np.cross(_c, _cf) * 60, _c * 610, _c, 84),
    "suitcase": eye(_e * 700 + _ef * 330 + np.cross(_e, _ef) * 130, _e * 520, _e, 82),
}
PARTS = {"nucleus": "Luggage", "cytoplasm": ("Laundry", "clumps"), "sky": "Office"}
FLORA = [
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.2},
    {"species": "GhostBells", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Crayfish", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Kitten", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
    {"species": "Hedgehog", "element": "Mass", "count": 3},
]
HIVES = []
