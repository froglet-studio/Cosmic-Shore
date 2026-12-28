"""There is a town. There is another one on top of it, the wrong way up, and a third on top of that, too tall.

There is no water at all.
"""
import math

import numpy as np

import land
import world as W

KEY = "mirage"
SEED = 1663
NAME = "There Was Never Any Water"
DESCRIPTION = "In the heat of a flat desert six small things stand on the horizon, a town, a ship, palms, camels, a castle and a tower. Over each one the hot air has hung it again upside down, and again above that, the right way up and far too tall. Fly between the thing and its pictures, up through the slices, and down to a pool that is only the sky."
ORIGIN = {
    "maker": "cold air lying on hot, bending the light as a lens does",
    "today": "reflections here lie in still water (Mirror Flat)",
    "needs": "one thing seen three times, once the wrong way up",
}
H = W.frame([0.38, 0.79, 0.48], [0.90, -0.15, -0.42])
G0 = 456.0
N = 6
SPOTS = W.fibonacci(N) @ H.T


def _arc(cx, cy, rx, ry, a, b, n):
    return [(cx + rx * math.cos(a + (b - a) * i / n), cy + ry * math.sin(a + (b - a) * i / n)) for i in range(n + 1)]


def _town():
    tower = lambda x: [(x - 9, 0), (x - 9, 84), (x - 13, 84), (x - 13, 91), (x - 6, 91), (x, 108), (x + 6, 91), (x + 13, 91), (x + 13, 84), (x + 9, 84), (x + 9, 0)]
    return [tower(-118), tower(112), [(-100, 0), (-100, 44), (-52, 44), (-52, 0)], [(-48, 0), (-48, 52)] + _arc(-4, 52, 44, 42, math.pi, 0, 12) + [(40, 0)],
            [(44, 0), (44, 36), (96, 36), (96, 0)]]


def _ship():
    return [[(-120, 30), (-104, 6), (84, 0), (128, 46), (96, 38), (-88, 38)], [(-46, 40), (-46, 112), (-39, 112), (-39, 40)], [(32, 40), (32, 104), (39, 104), (39, 40)],
            [(-34, 50), (-34, 104), (22, 58)], [(44, 48), (44, 98), (104, 54)], [(-52, 50), (-52, 96), (-100, 56)]]


def _palms():
    out = []
    for x, h, z in ((-86, 88, 1), (-20, 106, -1), (38, 78, 1), (98, 96, -1)):
        out.append([(x - 6, 0), (x - 5 + 9 * z, h), (x + 5 + 9 * z, h), (x + 6, 0)])
        for y in (1, -1):
            c = x + 9 * z
            out.append([(c + 7 * y, h - 2), (c + 7 * y, h + 9), (c + 22 * y, h + 13), (c + 40 * y, h - 10), (c + 36 * y, h - 16), (c + 20 * y, h - 1)])
    return out


def _camels():
    out = []
    for x in (-88, 8, 104):
        out += [[(x - 30, 34), (x - 30, 60)] + _arc(x - 6, 60, 18, 24, math.pi, 0, 8) + [(x + 24, 58), (x + 24, 34)],
                [(x + 25, 48), (x + 25, 60), (x + 34, 84), (x + 34, 96), (x + 52, 92), (x + 52, 84), (x + 42, 83), (x + 38, 56)]]
        out += [[(x + q, 0), (x + q, 33), (x + q + 8, 33), (x + q + 8, 0)] for q in (-29, -15, 6, 16)]
    return out


def _castle():
    merlon = lambda a, b, h: [[(x, h + 1), (x, h + 11), (x + 9, h + 11), (x + 9, h + 1)] for x in np.arange(a, b - 8, 17)]
    return [[(-110, 0), (-110, 74), (-68, 74), (-68, 0)], [(66, 0), (66, 74), (108, 74), (108, 0)], [(-28, 0), (-28, 100), (26, 100), (26, 0)],
            [(-66, 0), (-66, 46), (-30, 46), (-30, 0)], [(28, 0), (28, 46), (64, 46), (64, 0)]] + merlon(-110, -68, 74) + merlon(66, 108, 74) + merlon(-28, 26, 100)


def _tower():
    return [[(-30, 0), (-16, 70), (-9, 70), (-21, 0)], [(30, 0), (16, 70), (9, 70), (21, 0)], [(-4, 0), (-4, 70), (4, 70), (4, 0)], [(-36, 72), (-36, 102), (0, 118), (36, 102), (36, 72)],
            [(-118, 0), (-118, 28), (-84, 42), (-50, 28), (-50, 0)], [(56, 0), (56, 62), (61, 62), (61, 0)], [(63, 44), (63, 62), (112, 58), (112, 48)]]


THINGS = (_town, _ship, _palms, _camels, _castle, _tower)


def rows(shape, step):
    """The shape cut into level slices: [(height, left, right)]."""
    out = []
    for poly in shape:
        P = [(y, x) for x, y in poly]
        low, high = min(p[0] for p in P), max(p[0] for p in P)
        out += land.slices(P, max(1, round((high - low) / step)))[0]
    return out


def axes(k):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 0.8 + 1.35 * k
    f = a * math.cos(t) + b * math.sin(t)
    return d, f, np.cross(d, f)


def seen(w, k):
    d, f, s = axes(k)
    hue, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    shape = THINGS[k]()
    put = lambda x, h: (d * math.cos(x / G0) + s * math.sin(x / G0))

    def slab(x0, x1, h, off, tall, thick, team):
        n = max(1, round((x1 - x0) / 34))
        for i in range(n):
            x = x0 + (x1 - x0) * (i + 0.5) / n
            u = put(x, h)
            w.plate(u * (G0 + h) + f * off, f, np.cross(u, f), (tall, thick, (x1 - x0) / n * 0.95), team)

    w.part = "thing"                                             # the only one that is there
    for z, a, b in rows(shape, 9):
        for off in (-16, 16):
            slab(a * 1.35, b * 1.35, -8 + z * 1.35, off, 11.5, 30, hue if off > 0 else W.BLUE)
    w.part = "over"                                              # the wrong way up
    top = 180 + 118 * 1.25
    for z, a, b in rows(shape, 11):
        slab(a * 1.4, b * 1.4, top - z * 1.25, 0, 11.2, 12, hue)
    w.part = "tall"                                              # and the right way again, drawn out into slices that have slid
    for z, a, b in rows(shape, 8):
        x = (0, 5, 2, -4, -1, 4)[int(z // 21) % 6]
        slab(a * 1.45 + x, b * 1.45 + x, top + 26 + z * 2.2, 0, 14.6, 12, trim)
    w.part = "haze"                                              # the layers where the light turns round
    for h, reach in ((163, 235), (top + 12, 265)):
        for y in range(-2, 3):
            m = 11
            for i in range(m):
                x = reach * (2 * (i + 0.5) / m - 1)
                if (x / reach) ** 2 + (y / 2.9) ** 2 > 1:
                    continue
                u = put(x, h)
                if y == 0 and h > 200:
                    continue
                w.plate(u * (G0 + h + 7 * math.sin(0.03 * x + 1.3 * y)) + f * 27 * y, u, np.cross(u, f), (9, 4, 2 * reach / m * 0.93), W.BLUE)


def water(w, M):
    """Pools that are not there: the sky, seen in the ground."""
    n = 0
    for d in W.fibonacci(90) @ H.T:
        if np.max(SPOTS @ d) > math.cos(0.50) or any(d @ q > math.cos(0.42) for q in M) or n >= 9:
            continue
        M.append(d)
        a, b = W.tangent_pair(d)
        t = 1.1 * n
        f, s = a * math.cos(t) + b * math.sin(t), b * math.cos(t) - a * math.sin(t)
        w.part = "water"
        for i in range(-5, 6):                                   # long level streaks, longest in the middle
            half = 128 * math.sqrt(1 - (i / 5.7) ** 2) * (0.8 + 0.2 * math.sin(2.3 * i + n))
            m = max(1, round(half / 17))
            for j in range(m):
                x = half * (2 * (j + 0.5) / m - 1) + 14 * math.sin(1.7 * i + n)
                u = W.unit(d * G0 + s * x + f * 15.5 * i)
                w.plate(u * (G0 + 5), u, s, (9.5, 5, 2 * half / m * 0.95), W.TEAMS[n % 3] if i % 2 == 0 else W.BLUE)
        n += 1


def person(w, base, u, f, tall, hue, trim, stride=0.3, reach=(0.2, 0.2)):
    """Somebody, standing at base and facing f. `reach` is how far forward each arm is held, in radians from hanging down."""
    s = np.cross(u, f)
    q = tall / 100.0
    P = lambda x, y, z: base + (s * x + f * y + u * z) * q
    w.plate(P(0, 0, 60), f, u, (23 * q, 12 * q, 27 * q), hue)
    w.plate(P(0, 0, 88), f, u, (13 * q, 13 * q, 15 * q), trim)
    for x, sign in ((6.5, 1), (-6.5, -1)):
        a = stride * sign
        v = u * math.cos(a) - f * math.sin(a)
        w.plate(P(x, 0, 45) - v * 22 * q, np.cross(v, s), v, (10 * q, 10 * q, 42 * q), trim)
    for x, a in ((17, reach[0]), (-17, reach[1])):
        v = -u * math.cos(a) + f * math.sin(a)
        w.plate(P(x, 0, 73) + v * 17 * q, np.cross(v, s), v, (8 * q, 8 * q, 33 * q), hue)
    return P


def walkers(w, M):
    """All the way round after the next pool, with footprints behind them."""
    w.part = "walker"
    for k in range(5):
        d = M[k]
        a, b = W.tangent_pair(d)
        t = 1.1 * k
        f = a * math.cos(t) + b * math.sin(t)
        for i in range(2):
            e = -0.36 - 0.16 * i
            u, g = d * math.cos(e) + f * math.sin(e), f * math.cos(e) - d * math.sin(e)
            c = u * (G0 - 6) + np.cross(u, g) * (24 if i else -20)
            person(w, c, u, g, 74, W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 1) % 3], 0.4, (1.9, 0.3) if i else (0.2, 0.9))
            w.part = "print"
            for q in range(7):
                e2 = e - 0.05 * (q + 1)
                u2, g2 = d * math.cos(e2) + f * math.sin(e2), f * math.cos(e2) - d * math.sin(e2)
                r = np.cross(u2, g2)
                w.plate(u2 * (G0 - 8) + r * ((24 if i else -20) + (7 if q % 2 else -7)), u2, g2, (7, 4, 14), W.TEAMS[(k + 1) % 3])
            w.part = "walker"


def desert(w, M):
    A = H[:, 1]
    m = 46
    T = np.array(SPOTS)
    B = np.array(M)
    for j in range(m):
        q = math.pi * (j + 0.5) / m
        r = G0 * math.sin(q)
        n = max(4, round(math.tau * r / 39))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
            d = A * math.cos(q) + o * math.sin(q)
            wave = 5 * math.sin(26 * q + 1.6 * math.sin(3 * e))
            k = int(np.argmax(T @ d))
            near = math.acos(np.clip(T[k] @ d, -1, 1)) * G0
            w.part = "sand"
            w.plate(d * (G0 - 22 + wave), d, np.cross(A, o), (28.5, 6, math.tau * r / n * 0.95), W.TEAMS[(k + 1) % 3] if wave > 3.4 and near < 215 else W.BLUE)
            if near > 190 and np.max(B @ d) < math.cos(0.36) and (i + 5 * j) % 7 == 0:
                w.sow(d * (G0 - 14 + wave), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    M = []
    for k in range(N):
        seen(w, k)
    water(w, M)
    walkers(w, M)
    desert(w, M)
    land.first(w, "thing", "over", "tall", "walker", "haze", "water", "print", "sand")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else up).tolist()}


def face(k, far, h, th, on=0.0, fov=80):
    d, f, s = axes(k)
    return look(d * (G0 + h) + f * far + s * on, d * (G0 + th), fov, d)


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "town": face(0, 640, 330, 330),
    "ship": face(1, 610, 320, 320, 150),
    "camels": face(3, 520, 150, 330, -150, 92),
    "castle": face(4, 620, 340, 330, -110),
    "through": face(2, 270, 255, 250, 240, 96),
}
PARTS = {"nucleus": "DesertRose", "membrane": "Tussock", "cytoplasm": ("Drought", "layers"), "sky": "Nodangeratall"}
FLORA = [
    {"species": "AirPlant", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Allium", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Jerboa", "Time", 6), ("Beetle", "Mass", 5), ("Hare", "Space", 4), ("Firefly", "Charge", 4))]
HIVES = []
