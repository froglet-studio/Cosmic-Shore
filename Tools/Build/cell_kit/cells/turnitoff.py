"""The inside of a light bulb that is still on, while somebody changes it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "turnitoff"
SEED = 631
NAME = "Try Turning It Off First"
DESCRIPTION = "The inside of a light bulb that is still on, while somebody changes it. They have the right number of people for the job, and it is one, and that person has just found out how hot it is. There is a moth at the window who has been coming here for years and has never been let in. There is also a fly on the inside. Nobody can explain the fly."
ORIGIN = {
    "maker": "made by the thousand, by somebody who wanted there to be more evening",
    "today": "a cell is lit from outside, by a sky; this one is the light, and the dark is what is outside it",
    "needs": "a wire so thin that it shines when it is asked to carry too much, and nothing at all around it to burn",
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


MID, BULB = 110.0, 850.0                                        # where the round of the glass is, and how big
LOW = -870.0


def glass(z):
    """How far out the glass is, at a height."""
    t = z - MID
    ball = math.sqrt(max(0.0, BULB * BULB - t * t))
    if t > -470:
        return ball
    s = min(1.0, (-470 - t) / 510)                              # and down into the neck
    return 708 + (330 - 708) * (s * s * (3 - 2 * s) * 0.55 + s * 0.45)


def face(d, up=0.0):
    """The point on the glass in a direction from the middle of the round, and the way out there."""
    return AXIS * MID + d * (BULB + up)


def envelope(w):
    w.part = "glass"
    prof = [(BULB * math.cos(a), MID + BULB * math.sin(a)) for a in np.linspace(1.42, -0.58, 32)]
    z1 = prof[-1][1]
    prof += [(glass(z), z) for z in np.linspace(z1, LOW, 10)[1:]]
    for k, ((r0, z0), (r1, z1)) in enumerate(zip(prof, prof[1:])):
        r, z, L = (r0 + r1) / 2, (z0 + z1) / 2, math.hypot(r1 - r0, z1 - z0)
        n = max(8, int(round(math.tau * r / 96)))
        for j in range(n):
            f = math.tau * (j + 0.5 * (k % 2)) / n
            shine = math.sin(2 * f + z / 380) + 0.7 * math.sin(3 * f - z / 260 + 1.0)
            if shine < -0.05:
                continue
            o = _x * math.cos(f) + _y * math.sin(f)
            d = W.unit(o * r + AXIS * (z - MID))
            if angle(d, MOTH) < 0.72 or any(angle(d, x) < 0.34 for x, _, _ in SMALL) or (z < -430 and k % 3):      # they are in the way of the light
                continue
            t = -_x * math.sin(f) + _y * math.cos(f)
            m = W.unit(o * (z0 - z1) + AXIS * (r1 - r0))
            w.plate(o * (r + 8) + AXIS * z, m, t, (L * min(0.94, 0.55 + shine * 0.35), 11, math.tau * r / n * 0.94), W.BLUE)


def filament(w):
    """A coil you could drive a train down."""
    w.part = "filament"
    R, a_, turns = 655.0, 88.0, 46
    n = turns * 10
    for k in range(n):
        u0, u1 = k / n, (k + 0.92) / n
        q = []
        for u in (u0, u1):
            f = 0.42 + (math.tau - 0.84) * u
            g = math.tau * turns * u
            o = _x * math.cos(f) + _y * math.sin(f)
            q.append(o * (R + a_ * math.cos(g)) + AXIS * (60 + 26 * math.sin(3 * f) + a_ * math.sin(g)))
        c = (q[0] + q[1]) / 2
        go = W.unit(q[1] - q[0])
        mid = W.unit(c - AXIS * float(c @ AXIS)) * R + AXIS * 60
        out = W.unit(c - mid - go * float((c - mid) @ go))
        w.plate(c, out, go, (19, 15, np.linalg.norm(q[1] - q[0])), GOLD)


def holder(w):
    """The glass stalk, the two wires that carry it, and five that only hold it up."""
    w.part = "stalk"
    turned(w, AXIS * LOW, AXIS, [(0, 190), (90, 120), (260, 66), (380, 60)], lambda t, g: JADE, course=30, pane=32, thick=12)
    for e in (-1, 1):
        f = 0.42 * e
        o = _x * math.cos(f) + _y * math.sin(f)
        s = _x * 0.3 + _y * e
        s = W.unit(s)
        w.part = "wire"
        w.rod([AXIS * -500 + s * 50, o * 330 + AXIS * -440, o * 560 + AXIS * -230, o * 660 + AXIS * 40], 26, 26, 50, RUBY, normal=np.cross(AXIS, o), fill=0.94)
    for k in range(5):
        f = 0.42 + (math.tau - 0.84) * (k + 0.75) / 5.5
        o = _x * math.cos(f) + _y * math.sin(f)
        w.rod([AXIS * -510 + o * 60, o * 350 + AXIS * -420, o * 540 + AXIS * -210, o * 640 + AXIS * -40], 13, 13, 52, JADE, normal=np.cross(AXIS, o), fill=0.92)


def fitting(w):
    """The end that goes in the socket. It is a screw, which is why there is a joke about it."""
    w.part = "screw"
    n = 190
    for k in range(n):
        t = (k + 0.5) / n
        f = math.tau * 5 * t
        o = _x * math.cos(f) + _y * math.sin(f)
        g = -_x * math.sin(f) + _y * math.cos(f)
        for r, up, tone in ((322, 0, RUBY), (296, 19, JADE)):
            w.plate(o * r + AXIS * (LOW - 12 - 172 * t - up), o, W.unit(g - AXIS * 0.017), (20, 14, math.tau * r * 5 / n * 0.94), tone)
    turned(w, AXIS * -1090, AXIS, [(0, 90), (30, 170)], lambda t, g: GOLD, course=26, pane=40, thick=13)


def hand(w):
    """Whoever drew the short straw."""
    f0 = 2.2
    spot = lambda f, z, up: (_x * math.cos(f) + _y * math.sin(f)) * (glass(z) + up) + AXIS * z
    w.part = "hand"
    for k, z in enumerate((-500, -588, -676, -760)):            # four fingers one way
        long = (2.0, 2.25, 2.2, 1.9)[k]
        pts = [spot(f0 + 0.42 + long * t, z + 26 * math.sin(math.pi * t) * (1 - k * 0.5), 50) for t in np.linspace(0, 1, 9)]
        limb(w, pts, 39, GOLD, 40)
        w.part = "nail"
        o = W.unit(pts[-1] - AXIS * float(pts[-1] @ AXIS))
        w.plate(pts[-1] + o * 40 - W.unit(pts[-1] - pts[-2]) * 20, o, AXIS, (52, 13, 54), RUBY)
        w.part = "hand"
    limb(w, [spot(f0 - 0.42 - 1.15 * t, -610 + 150 * t, 52) for t in np.linspace(0, 1, 6)], 45, GOLD, 40)     # and a thumb the other
    for i in range(-3, 4):                                      # the back of it
        for j in range(5):
            z = -480 - 72 * j
            q = spot(f0 + i * 0.135, z, 76 - 5 * i * i * 0.6)
            o = W.unit(q - AXIS * z)
            w.plate(q, o, AXIS, (glass(z) * 0.135 * 0.96, 15, 66), GOLD)
    w.part = "cuff"
    o = _x * math.cos(f0) + _y * math.sin(f0)
    a_, b_ = o * 640 + AXIS * -800, o * 700 + AXIS * -890
    for k in range(3):
        w.ring(a_ + (b_ - a_) * k / 2, W.unit(b_ - a_), 150, 40, 16, 22, JADE if k == 0 else RUBY, fill=0.94)


FORE = [(20, 60), (90, 200), (250, 330), (470, 400), (560, 370), (520, 230), (440, 110), (300, 20), (120, -20), (20, -10)]
HIND = [(20, -20), (130, -40), (290, -20), (390, -90), (400, -210), (320, -320), (200, -370), (110, -300), (50, -170), (20, -90)]


def inside(p, poly):
    x, y = p
    hit = False
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            hit = not hit
    return hit


def moth(w, d, k, tilt, up=26):
    """Flat to the glass, with every hope."""
    u = W.unit(AXIS - d * float(AXIS @ d))
    s = np.cross(u, d)
    u, s = u * math.cos(tilt) + s * math.sin(tilt), s * math.cos(tilt) - u * math.sin(tilt)
    q = lambda x, y, h=0.0: face(W.unit(d * BULB + s * x * k + u * y * k), up + h * k)
    big = k > 0.7
    pane = 47 if big else 62
    for name, poly in (("wing", FORE), ("tail", HIND)):
        w.part = "wing"
        eye = (330, 235) if name == "wing" else (255, -190)
        for e in (-1, 1):
            x0, x1 = min(p[0] for p in poly), max(p[0] for p in poly)
            y0, y1 = min(p[1] for p in poly), max(p[1] for p in poly)
            for i in range(int((x1 - x0) / pane) + 1):
                for j in range(int((y1 - y0) / pane) + 1):
                    x, y = x0 + (i + 0.5) * pane, y0 + (j + 0.5) * pane
                    if not inside((x, y), poly):
                        continue
                    edge = not all(inside((x + a, y + b), poly) for a, b in ((pane, 0), (-pane * 0.2, 0), (0, pane), (0, -pane)))
                    spot = math.hypot(x - eye[0], y - eye[1]) < pane * 1.05
                    c = q(e * x, y)
                    m = W.unit(c - AXIS * MID)
                    w.plate(c, m, W.unit(q(e * x, y + 10) - q(e * x, y - 10)), (pane * k * 0.94, 13, pane * k * 0.94), GOLD if spot else RUBY if edge else JADE)
    w.part = "moth"
    if not big:
        limb(w, [q(0, -120, 20), q(0, 110, 20)], 30 * k + 6, RUBY, 34)
        return
    limb(w, [q(0, -250, 34), q(0, -120, 44), q(0, 40, 48), q(0, 120, 46)], 52 * k, RUBY, 34)
    ball_of(w, q(0, 172, 44), 50 * k, u, RUBY, 25, 11)
    for e in (-1, 1):
        ball_of(w, q(e * 40, 190, 26), 24 * k, u, GOLD, 17, 10)
        line_ = [q(e * 24, 214, 24), q(e * 80, 320, 14), q(e * 170, 410, 10), q(e * 270, 450, 8)]
        w.rod(line_, 15, 12, 36, GOLD, normal=d, fill=0.94)
        for t in range(1, 7):                                   # combs
            c = q(e * (24 + 38 * t), 214 + 78 * t - 6.4 * t * t, 10)
            w.rod([c, c + (u * 0.8 + s * e * 0.1) * 56 * k], 11, 10, 28, GOLD, normal=d, fill=0.95)
            w.rod([c, c + (s * e * 0.75 - u * 0.4) * 56 * k], 11, 10, 28, GOLD, normal=d, fill=0.95)


def fly(w):
    """Nobody can explain him."""
    d = at(-0.12, 5.35)
    u = W.unit(AXIS - d * float(AXIS @ d))
    s = np.cross(u, d)
    p = lambda x, y, z: face(d, -74) + s * x + u * y - d * z
    w.part = "fly"
    ball_of(w, p(0, -66, 0), 50, u, JADE, 25, 11, tall=1.35)
    ball_of(w, p(0, 26, 4), 42, u, RUBY, 24, 11)
    ball_of(w, p(0, 88, 6), 30, u, JADE, 20, 10)
    for e in (-1, 1):
        ball_of(w, p(e * 27, 100, 14), 21, u, RUBY, 16, 9)
        for a, y in ((1.0, 46), (0.0, 20), (-1.0, -10)):
            w.rod([p(e * 34, y, 0), p(e * 92, y + 44 * a, 24), p(e * 122, y + 78 * a, -60)], 11, 11, 32, GOLD, normal=u, fill=0.94)
        for i in range(4):
            for j in range(2):
                w.plate(p(e * (30 + 26 * j + 13 * i), 0 - 40 * i, 52), -d, W.unit(u - s * e * 0.3), (25, 9, 37), W.BLUE if (i + j) % 2 else JADE)


def chain(w):
    """The other way of doing it, all along."""
    w.part = "chain"
    f = 4.0
    o = _x * math.cos(f) + _y * math.sin(f)
    for k in range(15):
        z = 560 - 78 * k
        ball_of(w, o * 962 + AXIS * z, 24, AXIS, GOLD if k % 5 else RUBY, 19, 10)
    turned(w, o * 962 + AXIS * -650, AXIS, [(0, 44), (40, 50), (104, 18)], lambda t, g: RUBY if t < 0.5 else JADE, course=27, pane=26, thick=11)


MOTH = at(0.30, 0.55)
SMALL = [(at(0.95, 2.4), 0.36, 0.6), (at(0.10, 3.1), 0.42, -0.5), (at(0.42, 4.75), 0.34, 0.9), (at(-0.30, 1.35), 0.38, 0.3)]


def cut(d, more=0.0):
    return False


def build(w):
    moth(w, MOTH, 0.94, 0.12)
    for d, k, tilt in SMALL:
        moth(w, d, k, tilt)
    fly(w)
    hand(w)
    filament(w)
    holder(w)
    fitting(w)
    chain(w)
    envelope(w)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if True]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for i in range(36):                                        # the wall is not a ball here, so they hang on the glass itself
        z = -330 + 1100 * (i + 0.5) / 36
        o = _x * math.cos(2.4 * i) + _y * math.sin(2.4 * i)
        w.sow(o * (glass(z) - 6) + AXIS * z, -o, W.WATER)
    Q.first(w, "fly", "moth", "nail", "wire")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": eye(AXIS * 560 - _x * 560 - _y * 330, face(MOTH) * 0.92, AXIS, 100),
    "moth": eye(MOTH * 330 + AXIS * 330, face(MOTH), AXIS, 100),
    "filament": eye(AXIS * 520 + at(0.0, 3.0) * 560, at(0.0, 3.9) * 640 + AXIS * 20, AXIS, 92),
    "hand": eye(at(0.0, 2.3) * 1130 + AXIS * -120, at(0.0, 2.5) * 430 + AXIS * -640, AXIS, 92),
    "fly": eye(at(0.0, 5.0) * 830 + AXIS * 190, face(at(-0.12, 5.35), -70), AXIS, 84),
    "coil": eye(at(0.0, 1.6) * 655 + AXIS * 34, at(0.0, 2.0) * 655 + AXIS * 45, AXIS, 92),
    "stalk": eye(at(0.0, 0.0) * 520 + AXIS * -330, AXIS * -650, AXIS, 92),
}
PARTS = {"nucleus": "Windings", "cytoplasm": ("Lamplight", "even"), "sky": "Harbour"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "GhostBells", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [
    {"species": "Chameleon", "element": "Mass", "count": 4},
    {"species": "Midge", "element": "Time", "count": 2},
    {"species": "Draco", "element": "Charge", "count": 2},
    {"species": "Silkmoth", "element": "Space", "count": 4},
    {"species": "Beetle", "element": "Mass", "count": 3},
]
HIVES = []
