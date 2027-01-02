"""It is a frog and it is full.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hecouldnotseethatithadanypoints"
SEED = 3469
NAME = "He Did His Shoulders Like That but He Could Not Get Up"
DESCRIPTION = "There was a man, and he would bet on anything. If there were two birds on a fence he would bet you which one would fly first. And he caught a frog, and he took it home, and he stayed in for three months, and he taught it to jump. And he gave it a little push behind, and it went round in the air like a doughnut, and it came down flat on its feet. And it could get a fly off the counter. And it was very modest about it. And he took it about in a box. And there was a stranger, and he looked in the box, and he said, I do not see anything about that frog that is any better than any other frog. And he said, forty dollars. And the stranger said, well I have not got a frog. And he said, that is all right, you hold the box and I will go and get you one. And he went off to the swamp. And the stranger sat there. And he got the frog out, and he opened its mouth, and he got a teaspoon. And he filled it up with little lead balls, right up to its chin. And then it was one, two, three, go. And the new frog hopped off. And his frog went like that with its shoulders, like a Frenchman. And it was no good, it was like a church. And the man took the money. And he picked the frog up, and he said it weighs five pounds. And he turned it upside down."
SUBJECT = "The Celebrated Jumping Frog of Calaveras County by Mark Twain, 1865: Jim Smiley's frog Dan'l Webster is filled with quail shot by a stranger at Angels Camp and cannot jump."
ORIGIN = {
    "maker": "a man, he sat at home for three months teaching it",
    "today": "that was one, two, three, go",
    "needs": "it to be turned upside down",
}
FROG, SHOT, MAN = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None, th=16):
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, th, L[-1] / m * 0.88), dom if bands is None else bands(u / (len(P) - 1), e), part, 448.0, 1150.0)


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
    def rows(c, R, s, th, part, col, keep=lambda q: True, ax=UP, sx=X):         # a ball or an egg, laid in rows like bricks
        R = np.array(R, float); sz = np.cross(sx, ax); n = max(4, round(math.pi * R.mean() / s))
        for m in range(n):
            ph = math.pi * (m + 0.5) / n; k = max(4, round(math.tau * R.mean() * math.sin(ph) / s))
            for i in range(k):
                a = math.tau * (i + 0.5 * (m % 2)) / k; l = np.array([math.sin(ph) * math.sin(a), math.cos(ph), -math.sin(ph) * math.cos(a)])
                if not keep(l): continue
                g = lambda v: sx * v[0] + ax * v[1] + sz * v[2]
                e = np.array([math.cos(ph) * math.sin(a), -math.sin(ph), -math.cos(ph) * math.cos(a)]) * R; fill(w, c + g(l * R), W.unit(g(l / R)), W.unit(g(e)), (math.tau * R.mean() * math.sin(ph) / k * 0.95, th, math.pi * np.linalg.norm(e) / n * 0.96), col(l, m, i), part, 446, 1130)
    B = np.array([640, 560, 540]); C = P(0, -30, 20)                           # he filled it up with little lead balls
    rows(C, B, 78, 13, "his frog went like that with its shoulders", lambda q, m, i: W.BLUE if q[1] < -0.7 or (m * 5 + i * 3) % 23 == 0 else SHOT if min(np.linalg.norm(q - W.unit(P(*c))) for c in ((0.8, 0.5, -0.3), (-0.8, 0.4, -0.3), (0.9, -0.2, 0.3), (-0.9, -0.2, 0.4), (0.3, 0.6, 0.8), (-0.4, 0.4, 0.9), (0.1, 0.0, 1))) < 0.26 else FROG, lambda q: not (q[2] < 0 and math.hypot(q[0] * 640, q[1] * 560 - 30) < 440) and np.linalg.norm(C + q * B) > 460)
    for i in range(46): a = math.tau * i / 46; fill(w, P(math.cos(a) * 466, math.sin(a) * 460, -500 + 60 * abs(math.cos(a)) ** 2), -Z, P(-math.sin(a), math.cos(a), 0), (50, 34, 58), W.BLUE if i % 2 else SHOT, "right up to its chin", 446, 1130)
    hd = P(0, 640, -30); H = np.array([380, 190, 290]); rows(hd, H, 58, 17, "it was very modest about it", lambda q, m, i: W.BLUE if q[1] < -0.45 or (m * 3 + i) % 17 == 0 else FROG, lambda q: q[1] > -0.75 and not (q[2] < -0.3 and -0.34 < q[1] < 0.02))
    for i in range(19): a = math.pi + math.pi * i / 18; [fill(w, hd + P(math.cos(a) * 372, -4 - 62 * u, math.sin(a) * 284), P(math.cos(a), 0, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (28, 30, 62), W.BLUE if i % 2 else MAN, "it was very modest about it", 446, 1130) for u in (0, 1)]
    for g in (-1, 1): e = hd + P(210 * g, 190, -90); ball(e, (100, 100, 96), FROG, "it was very modest about it", 36, 15, lambda q: MAN if q[2] < -0.86 else W.BLUE if q[2] < -0.45 else FROG)
    for g in (-1, 1):                                                         # and he could not get up
        tube(w, [P(470 * g, -330, 200), P(760 * g, -260, 60), P(860 * g, -420, -60), P(700 * g, -640, 60), P(620 * g, -800, 120)], [170, 180, 150, 110, 80], FROG, "he could not get up", 16, 62, lambda t, k: SHOT if (k * 3 + int(t * 9) * 5) % 17 == 0 else W.BLUE if (k + int(t * 9)) % 13 == 0 else FROG)
        tube(w, [P(330 * g, -420, -330), P(400 * g, -620, -400), P(330 * g, -800, -420), P(300 * g, -870, -440)], [100, 74, 56, 60], FROG, "he could not get up", 10, 52, lambda t, k: W.BLUE if (k + int(t * 9)) % 11 == 0 else FROG)
        [tube(w, [P(300 * g, -885, -440), P((300 + 90 * v) * g, -900, -540 + 12 * abs(v) * 2), P((300 + 130 * v) * g, -904, -580 + 14 * abs(v) * 2)], [30, 22, 30], W.BLUE if v == 0 else FROG, "he could not get up", 6, 42) for v in (-1, 0, 1)]; [tube(w, [P(620 * g, -850, 60), P((640 + 80 * v) * g, -890, -110), P((640 + 130 * v) * g, -890, -200)], [40, 26, 34], W.BLUE if v == 0 else FROG, "he could not get up", 6, 48) for v in (-1, 0, 1)]
    for n in range(60): a = n * W.GOLDEN; r = 460 * math.sqrt((n + 0.5) / 60); p = P(math.cos(a) * r, -math.sqrt(max(0, 505 ** 2 - r * r)) * 0.98 + 0, math.sin(a) * r); ball(p, 34 + 9 * (n % 3), SHOT if n % 4 else W.BLUE, "little lead balls", 25, 11) if 455 < np.linalg.norm(p) and p[2] > -330 else None
    sp = P(120, 590, -520); [fill(w, sp + P(math.cos(q) * r, 0.0011 * r * r * 9, math.sin(q) * r * 0.8), P(-math.cos(q) * r / 90, 1, -math.sin(q) * r / 90), P(-math.sin(q), 0, math.cos(q)), (40, 12, 44), W.BLUE, "he got a teaspoon", 446, 1130) for r in (24, 66) for q in [math.tau * z / (4 if r < 30 else 9) for z in range(4 if r < 30 else 9)]]; tube(w, [sp + P(90, 60, 0), sp + P(250, 70, -20), sp + P(400, 20, 0)], [14, 13, 18], W.BLUE, "he got a teaspoon", 6, 44); [ball(sp + P(*d), 25, SHOT, "he got a teaspoon", 15, 11) for d in ((0, 50, 0), (44, 56, 10), (-40, 56, -6), (8, 92, 4))]
    mn = P(800, -560, -300); f = W.unit(P(-0.8, 0, -0.5)); man(w, mn, UP, f, MAN, 3.0, ((1.0, 2.9), (0.7, 0.8)), 0.2, hat=SHOT, part="there was a stranger")
    [fill(w, P(800 + 74 * x, -640 - 74 * y, -300 + 74 * z), UP if y == 0 else P(x, 0, z), X if y == 0 else UP, (70, 22, 70), W.BLUE if (x + z + y) % 3 == 0 else MAN, "he took it about in a box", 446, 1130) for x in (-1, 0, 1) for z in (-1, 0, 1) for y in range(4) if (y == 0 or x or z) and np.linalg.norm(P(800 + 74 * x, -640 - 74 * y, -300 + 74 * z)) < 1100]
    jf = P(-740, -300, -500); ball(jf, (110, 74, 80), MAN, "the new frog hopped off", 38, 14, lambda q: W.BLUE if q[1] < -0.5 else MAN); [ball(jf + P(-70, 66, 44 * g), 28, MAN, "the new frog hopped off", 17, 12, lambda q: W.BLUE if q[0] < -0.6 else MAN) for g in (-1, 1)]; [tube(w, [jf + P(80, -20, 50 * g), jf + P(190, -110, 80 * g), jf + P(130, -190, 90 * g), jf + P(270, -270, 100 * g)], [40, 30, 22, 26], MAN, "the new frog hopped off", 7, 46) for g in (-1, 1)]; [tube(w, [jf + P(-70, -30, 50 * g), jf + P(-150, -80, 70 * g), jf + P(-190, -60, 80 * g)], [24, 18, 22], MAN, "the new frog hopped off", 6, 40) for g in (-1, 1)]
    for n in range(4): q = n * 0.8; [fill(w, P(-640 + 130 * n + 30 * v, -905, -640 + 20 * n), UP, P(0.3 * v, 0, -1), (20, 10, 50), W.BLUE, "the new frog hopped off", 446, 1130) for v in (-1, 0, 1)]
    for x in range(-12, 13): [fill(w, P(x * 88, -965, z * 88), UP, X, (83, 12, 83), W.BLUE if (x + z * 2) % 5 == 0 else SHOT if (x + z) % 2 else MAN, "he would bet on anything", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 88, -965, z * 88)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he got a teaspoon", "it was very modest about it", "right up to its chin", "there was a stranger", "the new frog hopped off", "little lead balls")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "frog": eye([0, 160, -1880], [0, 0, 0], 66),
    "spoon": eye([620, 760, -1380], [60, 260, 0], 74),
    "hop": eye([-1040, -240, -1340], [-240, -160, 0], 72),
}
PARTS = {"nucleus": "Molecule", "membrane": "Bulrushes", "cytoplasm": ("Spoon", "even"), "sky": "Rushes"}
FLORA = [
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Pollen", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "QuakingGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tapejara", "Charge", 2), ("WaterBug", "Mass", 4), ("Yi", "Space", 4), ("Calopteryx", "Time", 4), ("Clawfish", "Space", 4))]
HIVES = []
