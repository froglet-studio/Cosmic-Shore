"""It is a lady and she is breathing on somebody.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "youdidpromise"
SEED = 3330
NAME = "It Was Only Him That Was Asleep"
DESCRIPTION = "There was a boy and an old man, and they cut wood, and there was a river, and the man with the boat had gone home. And it was snowing. So they got in his hut. And it had not even got a window. And the old man went straight to sleep, and the boy did not, because of the noise. And then he had. And then there was snow on his face, and the door was open, and there was a lady in the hut, and she was all white. And she was leaning over the old man and she was blowing on him, and it was like smoke. And then she came and she leaned over him. And she had a very nice face, and her eyes made him frightened. And she looked at him for a long time. And she said, I was going to do you as well, but you are only young. So I am not going to. But if you ever tell anybody, even your mum, I will know. And then I will. And he never did. And the next year he met a girl on the road, and she was called Snow, and they got married, and they had ten children. And everybody else got old and she did not. And one night she was sewing by the lamp, and he said, you know, you look just like somebody. And he told her. And she put her sewing down. And she said, that was me. And she looked at the children. And she said, you had better be good to them. And she went very thin, and she went up the hole where the smoke goes."
SUBJECT = "Yuki-onna, the snow woman of Japanese ghost stories by Lafcadio Hearn: she breathes frost on the old woodcutter Mosaku in the ferryman's hut in a blizzard and spares Minokichi if he never tells"
ORIGIN = {
    "maker": "the winter",
    "today": "she has not finished",
    "needs": "a promise",
}
HAIR, ROBE, LAMP = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def man(w, c, u, f, dom, k=1.0, arms=((0.3, 0.2), (0.3, 0.2)), stride=0.0, hat=None, part="man"):
    """Somebody. c is where the feet are, u is up, f is the way they face; k is how big. An arm is (forward, up)."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    w.part = part
    T.limb(w, [h(0, 68), h(2, 102), h(0, 142)], 27 * k, dom, 20 * k)
    for q in W.fibonacci(18):
        w.plate(h(4, 182) + q * 28 * k, q, W.tangent_pair(q)[0], (20 * k, 10 * k, 20 * k), W.BLUE if q @ f > 0.15 else dom)
    for i, e in enumerate((-1, 1)):
        go = stride * e
        T.limb(w, [h(0, 58, 11 * e), h(16 * go + 6 * abs(go), 32, 12 * e), h(34 * go, 5 + 16 * max(0.0, -go), 12 * e)], 12 * k, W.BLUE, 18 * k)
        x, y = arms[i]
        T.limb(w, [h(0, 134, 30 * e), h(26 * x, 134 + 34 * y - 16, 42 * e), h(66 * x, 134 + 66 * y, 44 * e)], 10 * k, dom, 18 * k)
    if hat is not None:
        for m in range(3):
            w.plate(h(-2, 222 + 19 * m), f, u, ((34 - 11 * m) * k, (34 - 11 * m) * k, 17 * k), hat if m != 1 else W.BLUE)


def beast(w, c, u, f, dom, k=1.0, legs=84, neck=(62, 74), ears=34, nose=40, tail=((-20, -10), (-26, -58)), horns=None, trim=None, part="beast", head_turn=0.0):
    """Something on four legs. c is the ground under its middle; neck is how far on and how far up its head is from its shoulders."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    trim = W.BLUE if trim is None else trim
    top = legs + 34
    w.part = part
    T.limb(w, [h(-84, top), h(-30, top - 6), h(26, top - 4), h(72, top + 6)], 36 * k, dom, 23 * k)
    a = (72 + neck[0], top + neck[1])
    T.limb(w, [h(76, top + 14), h((76 + a[0]) / 2 + 4, (top + a[1]) / 2 + 6), h(a[0] - 8, a[1] - 14)], 23 * k, dom, 20 * k)
    g = W.unit(f * math.cos(head_turn) + s * math.sin(head_turn))
    t = np.cross(u, g)
    o = h(*a)
    for q in W.fibonacci(30):
        w.plate(o + (g * (q @ X) * 38 + u * (q @ UP) * 31 + t * (q @ Z) * 28) * k, g * (q @ X) + u * (q @ UP) + t * (q @ Z), W.tangent_pair(g * (q @ X) + u * (q @ UP) + t * (q @ Z))[0], (18 * k, 10 * k, 18 * k), dom)
    T.limb(w, [o + (g * 30 - u * 7) * k, o + (g * (30 + nose * 0.6) - u * 15) * k, o + (g * (30 + nose) - u * 20) * k], 17 * k, trim, 17 * k)
    for e in (-1, 1):
        w.plate(o + (g * 26 + t * 25 * e + u * 10) * k, g * 0.5 + t * e, u, (11 * k, 11 * k, 11 * k), trim)
        m = max(1, round(ears / 22))
        for i in range(m):
            w.plate(o + (-g * 10 + t * (17 + 5 * i) * e + u * (34 + 22 * i)) * k, g, u + 0.25 * t * e, ((19 - 6 * i / m) * k, 10 * k, 21 * k), dom if i < m - 1 or m == 1 else trim)
        if horns is not None:
            for i in range(5):
                b = 0.45 * i
                w.plate(o + (-g * (6 + 44 * math.sin(b)) + t * 12 * e + u * (34 + 40 * (1 - math.cos(b)) + 22 * math.sin(b))) * k, t, u * math.cos(b) - g * math.sin(b), ((14 - 2 * i) * k, 12 * k, 19 * k), horns)
        for x, bend in ((-74, -13), (62, 5)):
            T.limb(w, [h(x, legs + 14, 21 * e), h(x + bend, legs * 0.5, 23 * e), h(x, 5, 23 * e)], 11 * k, dom, 18 * k)
            w.plate(h(x + 4, 1, 23 * e), u, f, (17 * k, 10 * k, 24 * k), trim)
    b = (-96, top + 6)
    p = [h(*b)] + [h(b[0] + x, b[1] + y) for x, y in tail]
    T.limb(w, p, 9 * k, dom, 17 * k)


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])


def fill(w, p, n, al, size, dom, part, near=455.0, far=1155.0):
    if fits(p, near, far):
        w.part = part
        w.plate(p, n, al, size, dom)


def ring(w, c, ax, r, n, size, dom, part, tilt=0.0, skip=None):
    """A ring of plates that look outwards. size is (how thick, how tall)."""
    x, y = W.tangent_pair(ax)
    for i in range(n):
        g = math.tau * (i + 0.5) / n
        if skip is not None and skip(g):
            continue
        o = x * math.cos(g) + y * math.sin(g)
        fill(w, c + o * r, o + ax * tilt, ax - o * tilt, (math.tau * r / n * 0.88, size[0], size[1]), dom[i % len(dom)] if isinstance(dom, tuple) else dom, part)


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None):
    """A thick thing with a bend in it. bands says what colour it is, by how far along and which plate round."""
    P = [np.array(p, float) for p in pts]
    q = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for t in np.linspace(0, 1, 12, endpoint=False):
            q.append((0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3), i + t))
    q.append((P[-1], len(P) - 1.0))
    L = [0.0]
    for (a, _), (b, _) in zip(q, q[1:]):
        L.append(L[-1] + np.linalg.norm(b - a))
    m = max(1, round(L[-1] / step))
    for k in range(m):
        s = L[-1] * (k + 0.5) / m
        i = min(len(q) - 2, int(np.searchsorted(L, s)) - 1)
        i = max(0, i)
        f = (s - L[i]) / max(1e-6, L[i + 1] - L[i])
        p = q[i][0] * (1 - f) + q[i + 1][0] * f
        u = q[i][1] * (1 - f) + q[i + 1][1] * f
        ax = W.unit(q[i + 1][0] - q[i][0])
        r = float(np.interp(u, range(len(radii)), radii))
        x = W.unit(np.cross(ax, np.array([0.35, 0.1, -0.93])))
        y = np.cross(ax, x)
        for e in range(n):
            g = math.tau * (e + 0.5 * (k % 2)) / n
            o = x * math.cos(g) + y * math.sin(g)
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, e), part, 448.0, 1150.0)


def sit(w, c, f, dom, k, arms, part, face=True):
    """Somebody sitting down, legs over the edge. c is the seat."""
    f = W.unit(np.array(f, float))
    s = np.cross(UP, f)
    w.part = part
    T.limb(w, [c + UP * 12 * k, c + UP * 46 * k, c + UP * 84 * k], 27 * k, dom, 20 * k)
    for j, e in enumerate((-1, 1)):
        T.limb(w, [c + s * 15 * k * e + UP * 12 * k, c + (s * 17 * e + f * 58) * k + UP * 12 * k, c + (s * 18 * e + f * 66) * k - UP * 52 * k], 13 * k, dom, 19 * k)
        x, y = arms[j]
        T.limb(w, [c + (s * 30 * e + UP * 78) * k, c + (s * 44 * e + f * 26 * x + UP * (62 + 34 * y)) * k, c + (s * 44 * e + f * 66 * x + UP * (76 + 66 * y)) * k], 10 * k, dom, 18 * k)
    hd = c + UP * 124 * k + f * 3 * k
    for q in W.fibonacci(34):
        w.plate(hd + q * 29 * k, q, W.tangent_pair(q)[0], (17 * k, 11, 17 * k), W.BLUE if q @ f > 0.2 else dom)
    for e in (-1, 1):
        w.plate(hd + (f * 31 + s * 11 * e + UP * 5) * k + f * 6, f, s, (9 * k, 11, 9 * k), dom)
    return hd


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)

    def ball(c, R, dom, part, s=42, th=13, col=None, keep=None):
        R = np.array(R if hasattr(R, "__len__") else (R, R, R), float)
        for q in W.fibonacci(max(8, int(12.6 * (R.mean() / s) ** 2))):
            if keep is None or keep(q):
                fill(w, c + q * R, q / R, W.tangent_pair(W.unit(q / R))[0], (s * 0.94, th, s * 0.94), col(q) if col else dom, part, 446, 1130)

    def rod(a, b, size, dom, part, step=44, band=0):
        a, b = np.array(a, float), np.array(b, float)
        L = np.linalg.norm(b - a)
        d = (b - a) / L
        k = max(1, round(L / step))
        n = Z if abs(d[2]) < 0.8 else UP
        for i in range(k):
            fill(w, a + d * L * (i + 0.5) / k, n, d, (size, size, L / k * 0.92), W.BLUE if band and i % band == band - 1 else dom, part, 446, 1130)

    def disc(c, n, R, dom, part, s=46, th=11, col=None):
        n = W.unit(np.array(n, float))
        a, b = W.tangent_pair(n)
        m = max(1, round(R / s))
        for h in range(m + 1):
            rr = R * h / m
            k = max(1, round(math.tau * rr / s))
            for i in range(k):
                v = a * math.cos(math.tau * i / k) + b * math.sin(math.tau * i / k)
                fill(w, c + v * rr, n, np.cross(n, v) if h else a, (s * 0.92, th, math.tau * rr / k * 0.92 if h else s), col(h / m) if col else dom, part, 446, 1130)
    on = lambda x, y, r=486: P(x, y, -math.sqrt(max(0.0, r * r - x * x - y * y)))      # she had a very nice face
    for g in (-1, 1):
        for m in range(9): t = m / 8; p = on(g * (80 + 200 * t), 62 - 44 * math.sin(math.pi * t) + 30 * t, 490); fill(w, p, p, P(g, 0.15 - 0.6 * math.cos(math.pi * t) * 0.6, 0), (26, 18, 28), HAIR, "her eyes made him frightened", 446, 1130)
        for m in range(4): p = on(g * (130 + 34 * m), 70 + 6 * m, 490); fill(w, p, p, X, (24, 18, 31), LAMP if m in (1, 2) else W.BLUE, "her eyes made him frightened", 446, 1130)
        for m in range(4): p = on(g * (120 + 46 * m), 190 + 14 * m, 490); fill(w, p, p, P(g, 0.4, 0), (22, 16, 44), HAIR, "her eyes made him frightened", 446, 1130)
    for i in range(9): b = math.tau * i / 9; p = on(-20 + 44 * math.cos(b), -190 + 34 * math.sin(b), 492); fill(w, p, p, P(-math.sin(b) * 44, math.cos(b) * 34, 0), (20, 20, 27), LAMP, "she was blowing on him", 446, 1130)
    for i in range(46):                                                       # it was black and it came down to the floor
        a = math.radians(-128 + 256 * i / 45); top = P(math.sin(a) * 90, 512, -60 + 40 * math.cos(a)); sd = P(math.sin(a), 0, -math.cos(a) * 1.0)
        if abs(a) < 0.86: continue
        q0 = W.unit(P(math.sin(a) * 0.75, 0.66, -math.cos(a) * 0.7)) * 512; q1 = W.unit(P(math.sin(a), 0.1, -math.cos(a))) * 535; q2 = P(math.sin(a) * 590, -330, -math.cos(a) * 590 + 40); q3 = P(math.sin(a) * 610 + 170, -600 + 30 * math.sin(i), -math.cos(a) * 520 + 100); q4 = P(math.sin(a) * 520 + 440, -700 + 90 * math.sin(i * 1.7), -math.cos(a) * 420 + 160)
        tube(w, [top, q0, q1, q2, q3, q4], [16, 21, 24, 25, 22, 12], HAIR, "she was all white and her hair was not", 5, 62, lambda t, k, i=i: W.BLUE if (i + k) % 7 == 0 else HAIR)
    for h in range(5):
        R = 500 + 74 * h; y = -500 - 78 * h; k = round(math.tau * R / 84)
        for i in range(k):
            a = math.tau * (i + 0.5 * (h % 2)) / k; v = P(math.cos(a), 0, math.sin(a)); p = P(120, 0, 60) + v * R * 0.86 + UP * y
            if np.linalg.norm(p) < 1115 and not (p[0] < -240 and p[2] < 60): fill(w, p, v + UP * 0.8, UP - v * 0.8, (70, 22, 96), W.BLUE if (i * 2 + h) % 7 == 0 else ROBE, "there was a lady in the hut", 446, 1130)
    m0 = on(-20, -190, 520); ho = P(-590, -690, -380)                         # and it was like smoke
    pth = [m0, m0 + P(-90, -60, -130), P(-300, -330, -720), P(-520, -480, -620), P(-640, -560, -470)]
    for j in range(8):
        cu = lambda t: sum((q * b for q, b in zip(pth, (math.comb(4, n) * t ** n * (1 - t) ** (4 - n) for n in range(5)))), P(0, 0, 0)) + P(math.sin(j * 0.785 + 5 * t), math.cos(j * 0.785 + 5 * t), 0.6 * math.sin(j + 3 * t)) * (22 + 170 * math.sin(math.pi * t * 0.9) * (1 if j % 2 else 0.5))
        for m in range(20): a, b = cu(m / 20), cu((m + 1) / 20); fill(w, (a + b) / 2, P(0, 0.3, -1), b - a, (15 + 5 * math.sin(m), 12, np.linalg.norm(b - a) * 0.86), ROBE if j % 4 == 1 else W.BLUE, "and it was like smoke", 446, 1130)
    for n in range(14): t = 0.25 + 0.05 * n; q = P(-150 - 420 * t, -260 - 280 * t, -790 + 220 * t) + P(math.sin(n * 2.4), math.cos(n * 1.7), 0) * 120; [fill(w, q + P(math.cos(b), math.sin(b), 0) * 24, -Z, P(math.cos(b), math.sin(b), 0), (12, 12, 34), W.BLUE, "and it was like smoke", 446, 1130) for b in [math.tau * z / 6 for z in range(6)]]
    for x in range(-4, 5):                                                    # so they got in his hut
        [fill(w, ho + P(x * 66, -126, z * 66), UP, X, (62, 22, 62), LAMP if (x + z) % 2 else W.BLUE, "so they got in his hut", 446, 1130) for z in range(-3, 4) if np.linalg.norm(ho + P(x * 66, -126, z * 66)) < 1120]
        [fill(w, ho + P(x * 66, -90 + 62 * r, 220), -Z, UP, (61, 22, 58), W.BLUE if (x + r) % 4 == 0 else LAMP, "so they got in his hut", 446, 1130) for r in range(4) if np.linalg.norm(ho + P(x * 66, -90 + 62 * r, 220)) < 1100]
        [fill(w, ho + P(x * 72, 150 + 44 * r, 235 - 70 * r), P(0, 0.8, 0.5 if r < 3 else -0.5), X, (80, 34, 67), W.BLUE if r > 1 else LAMP, "and it was snowing", 446, 1130) for r in range(4) if np.linalg.norm(ho + P(x * 72, 150 + 44 * r, 235 - 70 * r)) < 1100]
    for g in (-1, 1): [fill(w, ho + P(g * 292, -90 + 62 * r, z * 66 + 30), X, UP, (62, 20, 58), W.BLUE if r == 3 else LAMP, "so they got in his hut", 446, 1130) for r in range(4) for z in range(-1, 3) if np.linalg.norm(ho + P(g * 292, -90 + 62 * r, z * 66 + 30)) < 1110 and not (g > 0 and z < 2)]
    for n, (x, z) in enumerate(((-90, -110), (90, -10))): c = ho + P(x, -96, z); tube(w, [c + P(-120, 24, 0), c + P(-30, 34, 0), c + P(80, 30, 0), c + P(130, 24, 0)], [30, 44, 40, 24], HAIR if n else ROBE, "it was only him that was asleep", 10, 34, lambda t, k: W.BLUE if k % 4 == 0 else HAIR if n else ROBE); ball(c + P(-164, 34, 0), 32, W.BLUE if n == 0 else LAMP, "it was only him that was asleep", 20, 12)
    for n in range(4): c = P(620 + 90 * n * 0.6, -790 + 10 * n, -470 + 130 * n); man(w, c, UP, P(-0.8, 0, -0.5), LAMP, 0.62 + 0.1 * n, ((0.2, 0.2), (0.3, 0.1)), part="they had ten children")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "her eyes made him frightened", "she was blowing on him", "limb", "it was only him that was asleep", "they had ten children")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "breath": eye([-760, -80, -1360], [-280, -300, 0], 70),
    "hut": eye([-700, -300, -1260], [-560, -620, -300], 56),
    "hair": eye([1120, 100, -1000], [160, -140, 0], 84),
}
PARTS = {"nucleus": "Shelovesme", "membrane": "Pines", "cytoplasm": ("Snowflake", "even"), "sky": "Snowfirs"}
FLORA = [
    {"species": "Muguet", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Earthstar", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.6},
    {"species": "GlacierMouse", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "WaterNet", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Goose", "Mass", 3), ("Seal", "Mass", 2), ("Aix", "Charge", 4), ("Shoebill", "Space", 4), ("Wolf", "Time", 2))]
HIVES = []
