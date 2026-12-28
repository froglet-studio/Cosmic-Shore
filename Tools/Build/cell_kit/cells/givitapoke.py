"""A catherine wheel nailed to a fence post, going at last: the core for its hub, a coil of fat paper tube round it, three great curls of sparks, and three people in bobble hats standing not quite far enough back.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "givitapoke"
SEED = 2447
NAME = "Somebody Give It a Poke"
DESCRIPTION = "It did nothing for a long time. It fizzed on its nail and it went brown and somebody said it was damp. Uncle Ray said you never go back to a firework once it is lit, and then he went back to it, with a rake. And look. The core is the middle of it, and round that there is a coil of paper tube with the fire going along inside, and the fire comes out of the three ends, and it is trying so hard to leave that it has made the whole thing spin. Go with the sparks. They are straight, every one, and it is the wheel that bends them. Keep your hat on. In that corner there is soup. It has left a ring on the fence that will be there until somebody paints it, and nobody will paint it, because of the ring. It is slowing down. It has stopped. Has it stopped. Somebody give it a poke."
ORIGIN = {
    "maker": "a saint, a nail, and a man with a rake",
    "today": "a back garden in November, with soup",
    "needs": "a coil with three ends, one nail that is not quite tight enough, and damp grass",
}
FIRE, COIL, FOLK = (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0])
UP = np.array([0.0, 1.0, 0.0])
N = np.array([0.0, 0.0, 1.0])
S = np.array([1.0, 0.0, 0.0])


def ok(p, lo=446, hi=1165):
    return lo < np.linalg.norm(p) < hi


def on(f):
    return S * math.cos(f) + UP * math.sin(f), -S * math.sin(f) + UP * math.cos(f)


def coil(w):
    """Three tubes wound side by side, so that there are three mouths."""
    for k in range(3):
        for i in range(50):
            t = i / 49
            f = math.tau / 3 * k + 2.05 * math.pi * t
            r = 494 + 132 * t
            e, g = on(f)
            c = e * r
            L = r * 2.05 * math.pi / 49
            for j in range(6):
                a = math.tau * j / 6
                d = e * math.cos(a) + N * math.sin(a)
                p = c + d * 33
                if ok(p):
                    w.part = "coil"
                    w.plate(p, d, g, (36, 11, L * 0.94), W.BLUE if (i // 3) % 3 == 0 else COIL)
        e, g = on(math.tau / 3 * k + 2.05 * math.pi)
        for j in range(8):                                                   # the mouth, white hot
            a = math.tau * j / 8
            d = e * math.cos(a) + N * math.sin(a)
            w.part = "mouth"
            w.plate(e * 632 + g * 34 + d * 44, d + g * 0.5, g, (33, 12, 42), W.BLUE)
    for i in range(4):                                                       # the cross of card that holds the coil
        e, g = on(math.pi / 4 + math.pi / 2 * i)
        for z in (-1, 1):
            w.part = "card"
            w.rod([e * r + N * z * math.sqrt(max(0, 478 ** 2 - r * r) + 1600) for r in (130, 230, 330, 420, 520, 640)], 52, 12, 88, COIL if z > 0 else W.BLUE)


def sparks(w):
    rng = np.random.default_rng(SEED)
    for k in range(3):
        f0 = math.tau / 3 * k + 2.05 * math.pi
        for s in range(15):
            spread = (s - 7) / 7
            keep = rng.uniform(0.62, 1.0)
            pts = []
            for t in np.linspace(0, 1, 84) * keep:
                back = f0 - 3.3 * t                                          # where the mouth was when this one left it
                e, g = on(back)
                v = W.unit(g * 0.72 + e * (0.40 + 0.26 * spread) + N * 0.34 * math.sin(s * 2.4))
                p = e * 650 + v * (60 + 700 * t) - UP * 70 * t * t
                pts.append(p)
            pts = [p for p in pts if ok(p, 560, 1160)]
            n = len(pts)
            if n < 8:
                continue
            cut = int(n * 0.45)
            if abs(spread) < 0.75:
                w.part = "fire"
                w.rod(pts[:cut], 20, 15, 44, W.BLUE if s % 5 == 2 else FIRE)
            for i in range(cut if abs(spread) < 0.75 else 4, n - 1, 2):      # then stars
                z = rng.uniform(17, 34)
                q = pts[i] + rng.normal(size=3) * (8 + 26 * i / n)
                g = pts[i + 1] - pts[i]
                if ok(q, 500):
                    w.part = "spark"
                    w.plate(q, N + rng.normal(size=3) * 0.3, g, (z * 0.55, z * 0.55, z * 2), W.BLUE if i % 5 == 0 else FIRE)


def fence(w):
    """The fence behind, with a ring burnt on it, and the post with the nail."""
    z = -640
    for i in range(-9, 10):
        x = i * 101.0
        for j in range(8):
            y = -760 + 128 * j
            p = np.array([x, y, z - 14 * (i % 2)])
            burnt = abs(math.hypot(x, y) - 660) < 62
            if ok(p + [50 * np.sign(x), 64 * np.sign(y), 0], 600, 1172):
                w.part = "burnt" if burnt else "fence"
                w.plate(p, N, UP, (92, 9, 122), FIRE if burnt and (i + j) % 2 else W.BLUE if burnt else COIL)
    w.part = "nail"
    w.rod([N * q for q in (-480, -540, -600)], 34, 34, 56, W.BLUE)


def person(w, x, z, tall, col, k):
    """Somebody in a coat, a scarf and a hat with a bobble, lit from the front."""
    c = np.array([x, -905.0, z])
    look = W.unit(-c * [1, 0, 1])
    side = np.cross(UP, look)
    for i in range(5):
        y = 40 + tall * 0.13 * i
        r = tall * (0.23 - 0.022 * i)
        for j in range(8):
            f = math.tau * (j + 0.5) / 8
            d = look * math.cos(f) + side * math.sin(f)
            p = c + UP * y + d * r
            if ok(p):
                w.part = "coat"
                w.plate(p, d + UP * 0.12, UP, (r * 0.77, 13, tall * 0.122), W.BLUE if j in (0, 7) and i % 2 else col)
    h = c + UP * (40 + tall * 0.81) + look * 8
    r = tall * 0.15
    for d in W.fibonacci(26):
        if ok(h + d * r):
            w.part = "hat" if d[1] > 0.12 else "face"
            w.plate(h + d * r * (1.1 if d[1] > 0.12 else 1), d, W.tangent_pair(d)[0], (r * 0.62, 12, r * 0.62), (col if d[1] < 0.6 else W.BLUE) if d[1] > 0.12 else FIRE)
    for d in W.fibonacci(10):
        w.part = "hat"
        w.plate(h + UP * (r * 1.1 + 30) + d * 28, d, W.tangent_pair(d)[0], (26, 11, 26), W.BLUE if k else FIRE)
    for j in range(10):
        f = math.tau * j / 10
        d = look * math.cos(f) + side * math.sin(f)
        w.part = "scarf"
        w.plate(h - UP * (r + 12) + d * r * 0.92, d, UP, (r * 0.54, 20, 34), W.BLUE if j % 2 else COIL)
    return c, look, side


def folk(w):
    person(w, -390, 560, 400, FOLK, 1)
    person(w, -170, 640, 270, FOLK, 0)
    c, look, side = person(w, 420, 520, 440, FOLK, 1)                        # Ray, with the rake
    a, b = c + UP * 230 + look * 110 + side * -30, np.array([330.0, -560, 330])
    way = [a + (b - a) * t for t in np.linspace(-0.35, 1, 9)]
    w.part = "rake"
    w.rod([p for p in way if ok(p)], 22, 22, 56, COIL)
    g = W.unit(b - a)
    x = W.unit(np.cross(g, UP))
    w.rod([b + x * t for t in np.linspace(-95, 95, 4)], 24, 24, 56, W.BLUE)
    for i in range(-3, 4):
        w.plate(b + x * i * 30 + np.cross(x, g) * 36, x, np.cross(x, g), (12, 11, 48), COIL)
    w.part = "coat"
    for s in (-1, 1):
        sh = c + UP * 300 + side * 88 * s + look * 10
        q = a + g * (60 if s > 0 else -30)
        w.rod([sh, (sh + q) / 2 - UP * 32 + side * 20 * s, q], 50, 46, 60, FOLK)
    for i in range(-7, 8):                                                   # the grass, wet
        for j in range(-2, 9):
            p = np.array([i * 112.0 + 50 * (j % 2), -960 + 8 * math.sin(i * 2.1 + j), j * 88.0])
            if ok(p):
                w.part = "grass"
                w.plate(p, UP, S, (80, 14, 102), W.BLUE if (i * 3 + j) % 5 == 0 else FOLK)


def build(w):
    coil(w)
    sparks(w)
    fence(w)
    folk(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "mouth", "coil", "face", "hat", "scarf", "rake", "coat", "fire", "card", "nail", "burnt", "fence", "spark", "grass")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([140, 130, 1130], [0, -40, 0], 116),
    "side": eye([900, 60, 560], [0, -20, 0], 110),
    "folk": eye([-80, -420, 1000], [0, -220, 0], 104),
    "spark": eye([-760, 640, 420], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Hereisyourtrouble", "membrane": "Bigcoaster", "cytoplasm": ("Cinders", "layers"), "sky": "Skyrockets"}
FLORA = [
    {"species": "Banksia", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Mistletoe", "element": "Time", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hedgehog", "Mass", 3), ("Moth", "Space", 4), ("Firefly", "Charge", 5), ("Raccoon", "Time", 2))]
HIVES = []
