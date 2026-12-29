"""A cavern crossed by crystals as big as trees, floor to roof and wall to wall, at every slant. None touches another, so
there is always a way between.
"""
import math

import numpy as np

import world as W

KEY = "giants"
SEED = 239
NAME = "Crystal Giants"
DESCRIPTION = "Crystals as long as the cavern is deep lean across it at every slant, floor to roof and wall to wall. There is always a way between two of them. Follow one from its foot to the roof, and roll round it as you climb."
ORIGIN = {
    "maker": "grown by the world itself, very slowly, in still warm water with nothing to disturb them",
    "today": "crystals are pickups the size of a vessel; the world cannot grow one longer",
    "needs": "a crystal that keeps growing for as long as nobody touches it",
}


def closest(p, q, a, b):
    """The least distance between two beams."""
    s = np.linspace(0, 1, 25)[:, None]
    A, B = p + (q - p) * s, a + (b - a) * s
    return np.linalg.norm(A[:, None] - B[None], axis=2).min()


def beams():
    rng = np.random.default_rng(SEED)
    out = []
    for want, r, tries in ((10, 66, 6000), (15, 46, 9000), (22, 28, 16000)):
        got = 0
        for _ in range(tries):
            d = W.unit(rng.normal(size=3))
            t = W.unit(np.cross(d, rng.normal(size=3)))
            if rng.random() < 0.55:                            # from the floor to the roof
                sep = rng.uniform(0.45, 0.98)
                p, q = d * (474 + r * 0.6), W.unit(d * math.cos(sep) + t * math.sin(sep)) * 1060
            else:                                              # or across, wall to wall
                sep = rng.uniform(0.9, 1.75)
                p, q = d * 1060, W.unit(d * math.cos(sep) + t * math.sin(sep)) * 1060
            s = np.linspace(0, 1, 40)[:, None]
            line = np.linalg.norm(p + (q - p) * s, axis=1)
            if line[10:].min() < 500 + r * 1.2 or line.min() < 470:
                continue
            if any(closest(p, q, a, b) < r + e + 62 for a, b, e in out):
                continue
            out.append((p, q, r))
            got += 1
            if got == want:
                break
    return out


BEAMS = beams()


def crystal(w, p, q, r, colour, spin=0.0, sides=6, mark=5):
    """One crystal: six long faces and a cut point at the far end."""
    d = W.unit(q - p)
    u, v = W.tangent_pair(d)
    long = np.linalg.norm(q - p)
    tip = r * 1.5
    n = max(1, round((long - tip) / 50))
    step = (long - tip) / n
    apothem = r * math.cos(math.pi / sides)
    for k in range(n):
        for s in range(sides):
            f = spin + math.tau * s / sides
            o = u * math.cos(f) + v * math.sin(f)
            w.plate(p + d * step * (k + 0.5) + o * apothem, o, d, (2 * r * math.sin(math.pi / sides) * 0.86, 10, step * 0.92),
                    W.BLUE if mark and k % mark == mark - 1 else colour)
    for s in range(sides):
        f = spin + math.tau * s / sides
        o = u * math.cos(f) + v * math.sin(f)
        run = W.unit(d * tip - o * apothem)
        w.plate(p + d * (long - tip * 0.52) + o * apothem * 0.55, W.unit(o * tip + d * apothem), run, (r * 0.62, 9, math.hypot(tip, apothem) * 0.8), W.BLUE)


def build(w):
    rng = w.rng
    for i, (p, q, r) in enumerate(BEAMS):
        colour = W.TEAMS[i % 3]
        w.part = "giant"
        crystal(w, p, q, r, colour, spin=i * 0.7)
        d = W.unit(q - p)
        for end, way in ((p, 1), (q, -1)):
            high = np.linalg.norm(end) > 700
            n = -W.unit(end) if high else W.unit(end)          # out of the roof, or out of the floor
            u, v = W.tangent_pair(n)
            w.part = "druse"                                   # a skirt of small ones round each foot
            for m in range(7 if r < 30 else 11):
                f = math.tau * m / (7 if r < 30 else 11) + i
                o = u * math.cos(f) + v * math.sin(f)
                base = end + o * (r + 42) + n * 12
                base = W.unit(base) * (np.linalg.norm(end) + (-14 if high else 14))
                tall = rng.uniform(46, 112)
                lean = W.unit(n + o * 0.55)                    # solid: panes this small would only clip each other away
                thick, hue = 17 + 7 * (m % 3), W.TEAMS[(i + 1 + m % 2) % 3]
                w.add(base + lean * tall * 0.42, W.frame(lean, o), (thick, thick, tall * 0.80), hue)
                w.add(base + lean * tall * 0.93, W.frame(lean, o), (thick * 0.55, thick * 0.55, tall * 0.20), hue)
            if high:
                w.part = "roof"
                for m, (a, b) in enumerate(W.sunflower(26, 17.5) if hasattr(W, "sunflower") else [(17.5 * math.sqrt(k + 0.5) * math.cos(2.39996 * k), 17.5 * math.sqrt(k + 0.5) * math.sin(2.39996 * k)) for k in range(26)]):
                    a, b = a * 1.75, b * 1.75
                    x = W.unit(end + u * a + v * b)
                    w.plate(x * (1102 + 7 * (m % 3)), -x, u, (45, 12, 45), W.TEAMS[(i + 2) % 3] if m % 5 else W.BLUE)
            t = u * math.cos(i) + v * math.sin(i)
            seat = W.unit(end + t * (r + 74)) * (np.linalg.norm(end) + (-4 if high else 4))
            w.sow(seat, n, W.WATER if high else (W.BED, W.LEDGE)[i % 2])
        if i % 2 == 0:
            side = W.tangent_pair(d)[0]
            w.sow(p + (q - p) * 0.55 + side * (r + 4), side, W.CLIMB)
    w.part = "floor"                                           # broken crystal underfoot: plates tipped every way, in drifts of one colour
    for x in W.fibonacci(1150):
        s = math.sin(4 * x[0] + 2 * x[1]) + math.sin(5 * x[1] - 3 * x[2]) + math.sin(4 * x[2] + 3 * x[0])
        t = W.tangent_pair(x)[0]
        tip = W.unit(x + 0.30 * W.unit(rng.normal(size=3)))
        w.plate(x * (466 + 7 * (s % 1)), tip, t, (41, 12, 41), W.BLUE if abs(s) < 0.12 else W.TEAMS[0 if s > 0.75 else 1 if s < -0.75 else 2])


def eye(at, to, fov=84):
    return {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}


def beside(i, along, off, ahead):
    p, q, r = BEAMS[i]
    d = W.unit(q - p)
    m = p + (q - p) * along
    out = W.unit(m)
    s = W.unit(out - d * (out @ d))
    return eye(m + s * off, m + d * ahead + s * off * 0.1, 94)


def clearing():
    """The most open place near the roof, for the picture of the whole."""
    s = np.linspace(0, 1, 40)[:, None]
    line = np.concatenate([p + (q - p) * s for p, q, _ in BEAMS])
    X = W.fibonacci(500) * 1090
    return max(X, key=lambda x: np.linalg.norm(line - x, axis=1).min())


SHOTS = {
    "whole": eye(clearing(), [0, 0, 0], 100),
    "climb": beside(0, 0.15, 130, 520),
    "between": beside(3, 0.4, 150, 420),
    "low": beside(6, 0.3, 120, 600),
}
PARTS = {"nucleus": "Minehead", "cytoplasm": ("Splinter", "pillars"), "sky": "Redwoods"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 9, "cap": 12, "sites": W.WATER, "scale": 1.2},
    {"species": "CaveFlower", "element": "Space", "count": 9, "cap": 12, "sites": W.CLIMB, "scale": 0.7},
    {"species": "TubeWorm", "element": "Time", "count": 9, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "StarMoss", "element": "Mass", "count": 9, "cap": 12, "sites": W.LEDGE, "scale": 1.1},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Flittermouse", "Space"), ("WhipSpider", "Mass"), ("Harvestman", "Time"), ("Wisp", "Charge"), ("StarMole", "Mass"))]
HIVES = []
