"""The trees here are as high as your ankle. They are doing their best.
"""
import math

import numpy as np

import land
import world as W

KEY = "tundra"
SEED = 1777
NAME = "Nothing Taller Than Your Boot"
DESCRIPTION = "Frost has cracked the ground into six-sided and five-sided plots, each with a raised rim and a pool in the middle, and here and there it has pushed up a round hill with a split top and blue ice inside. A river of reindeer winds the whole way round the world between the hills, and the geese go over in long arrows. Follow the herd, or look down into a hill."
ORIGIN = {
    "maker": "ten thousand winters, each of which made every crack a hair wider",
    "today": "ice here floats, falls or was carved by the sun (Pack Ice, Icefall, Penitentes)",
    "needs": "ground that never thaws below the first yard, and somebody passing through",
}
H = W.frame([0.34, 0.80, 0.49], [0.88, -0.44, 0.10])
G0 = 456.0


def _path():
    """Where the herd is going: round the world, wandering."""
    n = 900
    out = []
    for i in range(n):
        e = math.tau * i / n
        lat = 0.42 * math.sin(2 * e) + 0.16 * math.sin(5 * e + 1.0)
        out.append(H @ np.array([math.cos(e) * math.cos(lat), math.sin(lat), math.sin(e) * math.cos(lat)]))
    return np.array(out)


PATH = _path()


def _hills():
    out = []
    for d in W.fibonacci(160) @ H.T:
        x = float(np.max(PATH @ d))
        if math.cos(0.62) < x < math.cos(0.41) and all(d @ q < math.cos(0.72) for q in out):
            out.append(d)
    return out[:7]


HILLS = _hills()
SIZE = [0.29 + 0.05 * (k % 3 == 0) for k in range(len(HILLS))]


def rise(d):
    """How far the ground stands up at d, and which hill does it."""
    best, who = 0.0, -1
    for k, c in enumerate(HILLS):
        x = math.acos(np.clip(d @ c, -1, 1)) / SIZE[k]
        if x < 1:
            h = (150 + 30 * (k % 3)) * (0.5 + 0.5 * math.cos(math.pi * x)) ** 1.15
            if h > best:
                best, who = h, k
    return best, who


def plots():
    """Seeds of the plots, pushed apart until they are nearly even."""
    P = W.unit(W.fibonacci(78) + np.random.default_rng(SEED).normal(size=(78, 3)) * 0.075)
    return P @ H.T


PLOTS = plots()


def on_hill(d, f=0.97):
    h, who = rise(d)
    return who >= 0 and math.acos(np.clip(d @ HILLS[who], -1, 1)) < SIZE[who] * f


def ground(w):
    """A rim along each side of every crack, and a pool in each plot."""
    for i, a in enumerate(PLOTS):
        order = np.argsort(-(PLOTS @ a))[1:10]
        for j in order:
            b = PLOTS[j]
            n = W.unit(a - b)
            mid = W.unit(a + b)
            t = np.cross(n, mid)
            run = [mid * math.cos(x) + t * math.sin(x) for x in np.linspace(-0.42, 0.42, 161)]
            run = [d for d in run if d @ a > np.max(np.delete(PLOTS, (i, j), 0) @ d) - 1e-9]
            if len(run) < 9:
                continue
            m = max(1, round(np.linalg.norm(run[-1] - run[0]) * G0 / 30))
            e = np.linspace(4, len(run) - 5, m + 1)
            for q in range(m):
                u, v = run[int(e[q])], run[int(e[q + 1])]
                d = W.unit(u + v)
                if on_hill(d) or np.linalg.norm(u - v) < 1e-6:
                    continue
                trod = float(np.max(PATH @ d)) > math.cos(0.060)
                long = np.linalg.norm(u - v) * G0
                if not trod:
                    w.part = "rim"
                    w.plate(d * (G0 - 11) + n * 12, W.unit(d + n * 0.25), v - u, (14, 15, long * 0.95), W.TEAMS[2] if i % 2 else W.TEAMS[0])
                    if (q + i) % 6 == 0:
                        w.sow(d * (G0 - 4) + n * 12, d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])
                if i < j:
                    w.part = "wedge"
                    w.plate(d * (G0 - 25), d, v - u, (11, 4, long * 0.95), W.BLUE)
        s, t = W.tangent_pair(a)
        for r, n in ((0, 1), (27, 6), (54, 12), (81, 18), (108, 25), (135, 31)):
            for q in range(n):
                e = math.tau * q / n
                o = s * math.cos(e) + t * math.sin(e)
                d = W.unit(a * G0 + o * r)
                rest = np.sort(PLOTS @ d)[-2]
                if on_hill(d) or (d @ a - rest) * G0 < 9:
                    continue
                w.part = "pool"
                w.plate(d * (G0 - 20), d, np.cross(d, o) if n > 1 else s, (24, 5, 25), W.TEAMS[1] if r < 60 and i % 3 == 1 else W.BLUE)


def hills(w):
    """Water got in underneath, froze, and had nowhere to go but up."""
    for k, c in enumerate(HILLS):
        a, b = W.tangent_pair(c)
        hue, trim = W.TEAMS[1], W.TEAMS[0]
        rows = 8
        for j in range(rows):
            x = SIZE[k] * (1 - (j + 0.5) / rows * 0.80)
            n = max(6, round(math.tau * G0 * math.sin(x) / 30))
            for i in range(n):
                e = math.tau * (i + 0.5 * (j % 2)) / n
                split = min(abs((e - k - t + math.pi) % math.tau - math.pi) for t in (0.0, 2.2, 4.1))
                if split < 0.10 + 0.05 * j and j > 2:            # the cracks run down from the top
                    continue
                o = a * math.cos(e) + b * math.sin(e)
                d = c * math.cos(x) + o * math.sin(x)
                h, _ = rise(d)
                d2 = c * math.cos(x - 0.02) + o * math.sin(x - 0.02)
                h2 = rise(d2)[0]
                slope = W.unit(d2 * (G0 + h2) - d * (G0 + h))
                t = np.cross(c, o)
                nrm = np.cross(t, slope)
                nrm = nrm if nrm @ d > 0 else -nrm
                w.part = "hill"
                w.plate(d * (G0 - 14 + h), nrm, W.unit(t), (SIZE[k] * G0 * 0.80 / rows * 1.24, 9, math.tau * G0 * math.sin(x) / n * 0.93), hue if j % 3 != 1 else W.TEAMS[2])
        top = G0 + rise(c)[0]
        w.part = "ice"                                           # and the ice, showing
        for i in range(7):
            e = math.tau * i / 7 + k
            o = a * math.cos(e) + b * math.sin(e)
            for q in range(2):
                v = W.unit(c + o * (0.16 + 0.42 * q))
                w.plate(c * (top - 58 - 16 * q) + o * (14 + 21 * q), W.unit(np.cross(v, np.cross(c, o))), v, (14, 9, 66 - 24 * q + 13 * (i % 3)), trim)


def deer(w, d, f, tall, hue, trim, step, bull):
    s = np.cross(d, f)
    q = tall / 100.0
    p = d * (G0 - 14)
    P = lambda x, y, z: p + (s * x + f * y + d * z) * q
    w.part = "deer"
    w.plate(P(0, 0, 62), d, f, (24 * q, 25 * q, 60 * q), hue)
    v = W.unit(f * 0.85 + d * 0.5)
    w.plate(P(0, 42, 74), s, v, (17 * q, 13 * q, 34 * q), W.BLUE)
    w.plate(P(0, 66, 82), d, W.unit(f - d * 0.35), (12 * q, 13 * q, 28 * q), hue)
    for i, (x, y) in enumerate(((8, 22), (-8, 22), (8, -23), (-8, -23))):
        t = 0.38 * math.sin(step + (0, math.pi, math.pi * 0.8, -0.3)[i])
        v = W.unit(d * math.cos(t) + f * math.sin(t))
        w.plate(P(x, y, 48) - v * 23 * q, s, v, (7 * q, 7 * q, 45 * q), W.BLUE if i % 2 else hue)
    w.part = "antler"
    for z in (-1, 1):
        r = P(5 * z, 57, 92)
        v1 = W.unit(d * 0.8 - f * 0.65 + s * z * 0.45)
        w.plate(r + v1 * 13 * q, s, v1, (4 * q, 4 * q, 26 * q), trim)
        if bull:
            m = r + v1 * 27 * q
            v2 = W.unit(d * 0.9 + f * 0.6 + s * z * 0.25)
            w.plate(m + v2 * 14 * q, s, v2, (4 * q, 4 * q, 28 * q), trim)
            v3 = W.unit(f + d * 0.35 + s * z * 0.2)
            w.plate(r + v1 * 7 * q + v3 * 11 * q, s, v3, (3.5 * q, 3.5 * q, 19 * q), trim)


def herd(w):
    rng = np.random.default_rng(SEED + 1)
    put = []
    n = len(PATH)
    for i in range(330):
        x = int(n * i / 330)
        c = PATH[x]
        f = W.unit(PATH[(x + 4) % n] - PATH[(x - 4) % n])
        s = np.cross(c, f)
        wide = 0.052 * (1.1 + math.sin(3 * math.tau * i / 330))
        d = W.unit(c + s * rng.uniform(-wide, wide))
        if any(d @ q > math.cos(0.105) for q in put[-26:]) or any(d @ q > math.cos(0.105) for q in put[:12]):
            continue
        put.append(d)
        f = W.unit(f - d * (f @ d))
        calf = rng.uniform() < 0.2
        k = len(put)
        deer(w, d, f, 46 if calf else rng.uniform(72, 92), W.TEAMS[2], W.TEAMS[1], 1.9 * k, not calf and k % 3 != 0)


def geese(w):
    """The skeins, each behind whoever feels strongest."""
    for k in range(6):
        c = W.fibonacci(6)[k] @ H.T
        near = PATH[int(np.argmax(PATH @ c))]
        a = W.unit(near + c * 0.8)
        f = W.unit(np.cross(a, H[:, 1] + 0.3 * c))
        s = np.cross(a, f)
        high = 700 + 55 * (k % 3)
        hue = W.TEAMS[k % 2]
        for i in range(-5, 6):
            p = W.unit(a * high - f * 56 * abs(i) + s * 64 * i) * (high + 9 * math.sin(2 * i + k))
            u = W.unit(p)
            g = W.unit(f - u * (f @ u))
            r = np.cross(u, g)
            w.part = "goose"
            w.plate(p, u, g, (18, 16, 52), hue)
            w.plate(p + g * 42, u, g, (8, 8, 34), W.BLUE)
            t = 0.55 * math.sin(1.7 * i + k)
            for z in (-1, 1):
                v = W.unit(r * z * math.cos(t) + u * math.sin(t))
                w.plate(p + v * 28, np.cross(g, v), v, (24, 5, 38), hue)
                v2 = W.unit(r * z * math.cos(t * 0.3) + u * math.sin(t * 0.3) - g * 0.4)
                w.plate(p + v * 48 + v2 * 18, np.cross(g, v2), v2, (16, 5, 35), W.TEAMS[2])


def stones(w):
    """Left here by a glacier that said it would be back for them."""
    n = 0
    for d in W.fibonacci(210) @ H.T:
        h, who = rise(d)
        if who >= 0 or float(np.max(PATH @ d)) > math.cos(0.17) or n > 26:
            continue
        n += 1
        if n % 2:
            continue
        w.part = "stone"
        R = 17 + 7 * (n % 3)
        t = np.linalg.qr(np.random.default_rng(n).normal(size=(3, 3)))[0]
        for v in W.fibonacci(12):
            v = t @ v
            s, _ = W.tangent_pair(v)
            w.plate(d * (G0 + R * 0.55) + v * R * (1 + 0.15 * math.sin(5 * v[0] + n)), v, s, (R * 0.98, 7, R * 0.98), W.TEAMS[n % 3] if v @ d > 0.4 else W.BLUE)


def build(w):
    herd(w)
    hills(w)
    geese(w)
    stones(w)
    ground(w)
    land.first(w, "antler", "deer", "goose", "ice", "hill", "stone", "rim", "wedge", "pool")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}

def trail(i, h, side, ahead, th=20, fov=84):
    n = len(PATH)
    c, t = PATH[i % n], PATH[(i + ahead) % n]
    f = W.unit(PATH[(i + 5) % n] - c)
    return look(c * (G0 + h) + np.cross(c, f) * side, t * (G0 + th), fov, c)


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 34, "radius": 800, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "herd": trail(700, 150, 120, 75, 20),
    "low": trail(420, 52, -95, 45, 40),
    "hill": look(HILLS[1] * 730 + W.tangent_pair(HILLS[1])[0] * 190, HILLS[1] * 560, 82, HILLS[1]),
    "geese": trail(250, 330, -140, 80, 40, 88),
    "above": trail(300, 300, 60, 60, 0, 88),
}
PARTS = {"nucleus": "Shattered", "membrane": "Tussock", "cytoplasm": ("Snowflake", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.4},
    {"species": "Lupin", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Allium", "element": "Mass", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hare", "Space", 6), ("Crane", "Time", 4), ("Ram", "Mass", 4), ("Firefly", "Charge", 4))]
HIVES = []
