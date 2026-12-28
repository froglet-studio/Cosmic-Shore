"""The inside of a den made of blankets."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, hull, line, turned

KEY = "password"
SEED = 599
NAME = "What Is the Password"
DESCRIPTION = "The inside of a den made of blankets, behind the settee. There are four chairs, a broom and every cushion in the house, and it will stand for a thousand years or until somebody wants to sit down. The rules are on the door. The telephone is two tins and a string and it works. The dog did not know the password, and has been let in, because it is the dog, and is now asleep on the only map."
ORIGIN = {
    "maker": "put up in an afternoon by two people with four chairs, who were in charge of all of it",
    "today": "a wall in a cell is strong; this one is only strong because everybody has agreed that it is",
    "needs": "a wall of cloth, that swings when somebody flies close to it and is never in any danger",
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


CHAIRS = [math.tau * (k + 0.5) / 4 for k in range(4)]
FLAP = at(-0.02, 0.0)


def sag(d):
    """The blankets go down between the things that hold them up."""
    lo = math.atan2(float(d @ _y), float(d @ _x))
    dip = 1 - abs(math.cos(2 * lo - math.pi / 2)) ** 0.7
    return 1122 - 130 * dip * float(1 - (d @ AXIS) ** 2) ** 0.5


def chair(w, lo, i):
    """Its back to you, and its legs in the air, holding the roof up."""
    d = at(0.0, lo)
    s = W.unit(np.cross(AXIS, d))
    p = lambda out, y, z: d * out + AXIS * y + s * z
    w.part = "chair"
    for z in (-1, 1):
        w.rod([p(862, -560, z * 150), p(884, 20, z * 150), p(934, 470, z * 150)], 44, 44, 60, GOLD, normal=d, fill=0.95)
        w.rod([p(1000, -430, z * 142), p(1000, 0, z * 142)], 40, 40, 60, GOLD, normal=d, fill=0.95)
        w.rod([p(876, -260, z * 146), p(996, -260, z * 142)], 30, 30, 50, GOLD, normal=AXIS, fill=0.95)
        ball_of(w, p(940, 500, z * 150), 33, AXIS, RUBY, 24, 10)
    for y in (160, 280, 400):
        w.rod([p(900 + 0.08 * y, y, z) for z in np.linspace(-124, 124, 6)], 58, 20, 46, GOLD, normal=d, fill=0.95)
    for x in range(3):
        for z in range(-2, 3):
            w.plate(p(884 + 46 * x, 34, z * 58), AXIS, s, (43, 24, 54), JADE)


def torch(w, d):
    """Stood on its end, and pointing at the roof."""
    w.part = "torch"
    turned(w, d * (FLOOR + 8), d, [(0, 54), (150, 50), (190, 84), (236, 88)], lambda t, g: RUBY if t < 0.62 else GOLD, course=36, pane=36, thick=13)
    w.ring(d * (FLOOR + 212), d, 34, 46, 13, 8, JADE, face="axis", fill=0.95)
    w.rod([d * (FLOOR + 92) + line(d, 1.0) * 60, d * (FLOOR + 130) + line(d, 1.0) * 60], 26, 15, 34, GOLD, normal=line(d, 1.0), fill=0.95)
    w.part = "beam"
    for k in range(10):
        o = line(d, math.tau * k / 10)
        w.rod([d * (FLOOR + 270 + 290 * t) + o * (92 + 170 * t) for t in np.linspace(0, 1, 6)], 10, 9, 56, GOLD, normal=o, fill=0.8)


def cushion(w, c, n, a, tone, i, big=1.0):
    """Fat in the middle, and four corners."""
    s = np.cross(n, a)
    w.part = "cushion"
    N = 5
    for e in (-1, 1):
        for x in range(N):
            for z in range(N):
                u, v = (x - 2) / 2.5, (z - 2) / 2.5
                h = 44 * (1 - u * u) * (1 - v * v) + 6
                m = W.unit(n * e + a * u * 0.55 + s * v * 0.55)
                w.plate(c + (a * u * 105 + s * v * 105 + n * e * h) * big, m, a, (38 * big, 13, 38 * big), tone)
    for u in (-1, 1):
        for v in (-1, 1):
            w.rod([c + (a * u * 96 + s * v * 96) * big, c + (a * u * 122 + s * v * 122) * big], 17, 17, 28, GOLD if tone != GOLD else RUBY, normal=n, fill=0.95)


def tin(w, c, g, tone):
    w.part = "tin"
    turned(w, c - g * 58, g, [(0, 58), (112, 58)], lambda t, f: tone, course=36, pane=33, thick=11)
    for r in (40, 14):
        w.ring(c - g * 56, g, r, 25, 11, max(6, int(r / 4)), GOLD, face="axis", fill=0.95)


def telephone(w):
    """It works."""
    a, b = at(0.32, 1.95) * 830, at(0.18, 4.35) * 860
    for q, o, tone in ((a, b, JADE), (b, a, RUBY)):
        g = W.unit(q - o + AXIS * 120)
        tin(w, q, g, tone)
    w.part = "string"
    mid = W.unit(a / 830 + b / 860) * 905 + AXIS * 60
    pts = [a * (1 - t) ** 2 + 2 * t * (1 - t) * mid * 1.45 + b * t * t for t in np.linspace(0.04, 0.96, 26)]
    w.rod(pts, 14, 13, 44, GOLD, normal=lambda q: q, fill=0.93)


def dog(w, d, a):
    """The only one of them who does not know the password."""
    s = np.cross(d, a)
    p = lambda x, y, z=0.0: d * (FLOOR + 8 + y) + a * x + s * z
    w.part = "dog"
    # asleep in a round, nose to tail
    R = 128
    for k in range(10):
        f = 0.52 * k
        t = k / 9
        r = 50 + 28 * math.sin(math.pi * min(1.0, t * 1.15))
        c = p(R * math.cos(f), r, R * math.sin(f))
        g = W.unit(a * -math.sin(f) + s * math.cos(f))
        w.ring(c, g, r, 62, 14, max(8, int(r / 5.2)), JADE if k not in (3, 4) else GOLD, fill=0.94)
    f = 0.52 * 9.0
    h = p(R * 0.98 * math.cos(f + 0.55), 66, R * 0.98 * math.sin(f + 0.55))
    g = W.unit(a * -math.sin(f + 0.8) + s * math.cos(f + 0.8))
    o = np.cross(d, g)
    ball_of(w, h, 58, g, JADE, 26, 12)
    turned(w, h + g * 44 - d * 14, g, [(0, 35), (52, 27)], lambda t, q: GOLD, course=26, pane=24, thick=11)
    ball_of(w, h + g * 106 - d * 6, 16, g, RUBY, 14, 9)
    for e in (-1, 1):
        w.rod([h + o * e * 40 + d * 34, h + o * e * 74 + d * 8 - g * 6, h + o * e * 80 - d * 36], 42, 13, 34, GOLD, normal=o, taper=lambda t: 1 - 0.25 * t, fill=0.95)
        w.rod([h + g * 34 + o * e * 26 + d * 38, h + g * 48 + o * e * 24 + d * 30], 20, 9, 17, RUBY, normal=d, fill=0.95)   # shut
    w.rod([p(R * math.cos(x) * 1.62, 40, R * math.sin(x) * 1.62) for x in np.linspace(-0.05, -1.3, 8)], 26, 26, 36, JADE, normal=d, taper=lambda t: 1 - 0.4 * t, fill=0.94)
    w.part = "map"
    for x in range(-3, 4):
        for z in range(-3, 4):
            if x * x + z * z > 8:
                w.plate(p(x * 78, 2 + 7 * (x % 2), z * 78), W.unit(d + a * (0.13 if x % 2 else -0.13)), a, (73, 9, 73), RUBY if (x, z) in ((3, 2), (-3, 0)) else W.BLUE)


def book(w, c, d, a):
    """Read by torchlight, at the good bit."""
    s = np.cross(d, a)
    w.part = "book"
    for e in (-1, 1):
        g = W.unit(s * e + d * 0.36)
        n = W.unit(np.cross(a, g)) * (1 if float(np.cross(a, g) @ d) > 0 else -1)
        for x in range(4):
            for k in range(3):
                w.plate(c + g * (26 + 46 * k) + a * (x - 1.5) * 46 + n * 14, n, a, (43, 13, 43), W.BLUE if k else JADE)
                w.plate(c + g * (28 + 48 * k) + a * (x - 1.5) * 49 - n * 8, n, a, (46, 11, 47), RUBY)


def lights(w):
    """Off the tree. Nobody was asked."""
    for i, lo in enumerate(CHAIRS):
        for j, (y0, y1, dip) in enumerate(((470, 470, 190), (120, -40, 150))):
            a = at(0, lo) * 890 + AXIS * y0
            b = at(0, lo + math.pi / 2) * 890 + AXIS * y1
            if i == 3 and j:                                   # not across the way in
                continue
            pts = []
            for t in np.linspace(0.06, 0.94, 23):
                q = a * (1 - t) + b * t
                flat = q - AXIS * float(q @ AXIS)
                pts.append(W.unit(flat) * (890 - 150 * math.sin(math.pi * t)) + AXIS * (float(q @ AXIS) - dip * math.sin(math.pi * t)))
            w.part = "wire"
            w.rod(pts, 11, 11, 50, JADE, normal=lambda q: q, fill=0.9)
            for k in range(1, 22, 2):
                w.part = "bulb"
                turned(w, pts[k] - AXIS * 52, AXIS, [(0, 9), (20, 21), (42, 13)], lambda t, g, k=k: (GOLD, RUBY, JADE)[(k // 2) % 3], course=21, pane=17, thick=9)


def biscuit(w, d, i):
    w.part = "plate"
    w.ring(d * (FLOOR + 14), d, 112, 44, 11, 18, JADE, face="axis", fill=0.95)
    w.part = "biscuit"
    for k in range(4):
        c = d * (FLOOR + 38 + 25 * k) + line(d, 2.1 * k) * 17
        w.ring(c, d, 58, 21, 16, 12, GOLD, fill=0.95)
        w.ring(c, d, 35, 32, 15, 8, GOLD, face="axis", fill=0.95)
        if k == 3:
            for j in range(5):
                w.ring(c + d * 13 + line(d, 1.257 * j) * 34, d, 7, 12, 10, 6, RUBY, fill=0.95)


TORCH = at(0.62, 5.3)
DOG = at(-0.75, 1.15)
PLATE = at(-0.42, 3.25)
BOOK = at(0.30, 3.05)
PILE = [(at(-0.45, 5.0), JADE), (at(-0.90, 4.5), RUBY), (at(0.85, 2.0), RUBY), (at(0.05, 4.75), RUBY), (at(-1.3, 2.8), JADE), (at(0.32, 1.25), JADE)]
KEEP = [TORCH, DOG, PLATE, BOOK] + [q[0] for q in PILE]


def cut(d, more=0.0):
    z = float(d @ FLAP)
    if z < 0.5:
        return False
    x, y = abs(float(d @ _y)) / z, float(d @ AXIS) / z
    return -0.46 - more < y < 0.62 + more and x < (0.62 + more - y) * 0.42 + more


def build(w):
    for i, lo in enumerate(CHAIRS):
        chair(w, lo, i)
    torch(w, TORCH)
    dog(w, DOG, line(DOG, 0.4))
    biscuit(w, PLATE, 0)
    book(w, BOOK * (FLOOR + 40), BOOK, line(BOOK, 0.7))
    telephone(w)
    for i, (d, tone) in enumerate(PILE):
        a = line(d, 0.8 * i)
        cushion(w, d * (FLOOR + 62), d, a, tone, i, 1.25)
        if i % 2 == 0:
            n = W.unit(d * 0.75 + a * 0.65)
            cushion(w, d * (FLOOR + 190) + a * 60, n, W.unit(np.cross(n, np.cross(d, a))), GOLD if tone == RUBY else RUBY, i, 1.1)
    lights(w)
    w.part = "broom"                                           # the ridge of it
    w.rod([AXIS * 1010 + _y * x for x in np.linspace(-430, 330, 14)], 34, 34, 60, GOLD, normal=AXIS, fill=0.95)
    for k in range(13):
        w.rod([AXIS * 1010 + _y * 340 + _x * (k - 6) * 9, AXIS * (1002 - 3 * abs(k - 6)) + _y * 470 + _x * (k - 6) * 19], 15, 26, 44, RUBY, normal=AXIS, fill=0.95)
    w.part = "peg"
    for lo in (0.30, -0.30, 0.0):
        q = W.unit(FLAP + AXIS * (0.70 if lo == 0 else 0.1) + _y * lo * 0.95)
        for e in (-1, 1):
            w.rod([q * 1060 + AXIS * 60 + _y * e * 14, q * 1060 - AXIS * 50 + _y * e * 22], 20, 26, 40, RUBY, normal=q, fill=0.95)
    ROW, COL = 27, 54                                          # patchwork, three panes to the side of a patch
    for r in range(ROW):
        la = -1.45 + 2.90 * (r + 0.5) / ROW
        step = 1 if math.cos(la) > 0.62 else 3 if math.cos(la) > 0.22 else 9
        for b in range(0, COL, step):
            lo = math.tau * (b + step / 2) / COL
            d = at(la, lo)
            if cut(d, 0.04):
                continue
            R = sag(d)
            # the cloth's own slope, so that the panes hang with it
            u = at(la + 0.03, lo) * sag(at(la + 0.03, lo)) - at(la - 0.03, lo) * sag(at(la - 0.03, lo))
            v = at(la, lo + 0.03) * sag(at(la, lo + 0.03)) - at(la, lo - 0.03) * sag(at(la, lo - 0.03))
            n = W.unit(np.cross(v, u))
            pr, pb = r // 3, b // 3
            mid = r % 3 == 1 and (b % 3 == 1 or step > 1)
            kind = (pr * 5 + pb * 3) % 7
            tone = W.BLUE
            if kind in (0, 1) and (mid or step == 1 and (r % 3 == 1 or b % 3 == 1)) or kind == 3 and (r + b) % 2 == 0 and step == 1:
                tone = (RUBY, JADE, GOLD)[(pr * 2 + pb) % 3 if kind == 3 else (pr + pb) % 2]
            w.part = "patch" if tone != W.BLUE else "blanket"
            w.plate(d * R, n, W.unit(v), (np.linalg.norm(u) / 0.06 * 2.90 / ROW * 0.94, 14, np.linalg.norm(v) / 0.06 * math.tau / COL * step * 0.95), tone)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.40, KEEP)]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.16)][:36]:
        w.sow(d * (sag(d) - 12), -d, W.WATER)
    Q.first(w, "string", "peg", "beam", "biscuit", "bulb")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


_a = line(DOG, 0.4)
SHOTS = {
    "whole": eye(at(-0.05, 1.75) * 880, at(0.10, 0.55) * 800, AXIS, 106),
    "dog": eye(DOG * 830 + _a * 300 + np.cross(DOG, _a) * 60, DOG * 520, DOG, 76),
    "torch": eye(at(0.45, 4.62) * 960, TORCH * 720, AXIS, 92),
    "phone": eye(at(0.42, 3.55) * 760, at(0.30, 4.45) * 850, AXIS, 92),
    "biscuits": eye(at(-0.16, 3.72) * 760, PLATE * 520, AXIS, 84),
    "flap": eye(at(0.05, 0.85) * 640, FLAP * 1100, AXIS, 98),
}
PARTS = {"membrane": "Paperdolls", "nucleus": "Kusudama", "cytoplasm": ("Wager", "clumps"), "sky": "Leadlight"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Squirrel", "element": "Charge", "count": 4},
    {"species": "Hedgehog", "element": "Space", "count": 4},
    {"species": "Flittermouse", "element": "Mass", "count": 3},
]
HIVES = []
