"""It is a lady and she has got two cats and they pull her along.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theydidnotwantto"
SEED = 3322
NAME = "They Will Come When They Are Ready"
DESCRIPTION = "Everybody else has got horses. One of them has got two goats, and he eats them, and in the morning he has got them again. And she has got cats. They are big grey ones and they have got a harness on, and it took her a year to get it on. And the fisherman found them. They were in a basket on a rock, and there was a tom cat singing to them, and nobody knew whose they were. And he said, does anybody want some kittens, and he could not lift them up, and he is the strongest one there is. So she had them. And they do not do left. They do not do stop. And when she says go they sit down and they wash one leg. And if there is a bird then the whole thing goes after the bird, and she has to hold on to her hat. And she has got a cloak made out of falcon feathers and she could just fly there. And she lost her husband, and he went off on a long journey and he did not say, so she goes round and round the whole world looking for him, and when she cries it is gold. And it goes down into the rocks. And that is where that comes from. So the farmers put out a saucer of milk at the edge of the corn, for the cats. And if the cats have had a nice time then it will be a sunny day for the wedding. And if it rains, then somebody was not kind to a cat."
SUBJECT = "Freyja's chariot drawn by two big grey cats, Norse myth: the goddess of love with the falcon-feather cloak and the necklace Brisingamen, tears of red gold, saucers of milk in the corn"
ORIGIN = {
    "maker": "a wheelwright, and some cats",
    "today": "one of them has seen a bird",
    "needs": "a saucer of milk",
}
GOLD, CATS, CLOAK = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    for r, wd in ((560, 60), (626, 44)):                                      # round and round the whole world
        k = 44
        for i in range(k): a = math.tau * i / k; v = P(math.cos(a), math.sin(a), 0); [fill(w, v * r + P(0, 0, z), v, np.cross(Z, v), (54, wd * 0.43, math.tau * r / k * 0.92), W.BLUE if i % 4 == 0 and r > 600 else GOLD, "she goes round and round the whole world", 446, 1130) for z in (-58, 0, 58)]
    for i in range(12): a = math.tau * i / 12; v = P(math.cos(a), math.sin(a), 0); [fill(w, v * r - Z * 40, Z, v, (30, 30, 40), CLOAK, "she goes round and round the whole world", 446, 1130) for r in (480, 522)]; tube(w, [v * 90 - Z * 486, v * 300 - Z * 400, v * 455 - Z * 190, v * 520 - Z * 60], [17, 15, 15, 17], CLOAK, "she goes round and round the whole world", 5, 46, lambda t, k: CLOAK)
    disc(P(0, 0, -512), -Z, 96, GOLD, "she goes round and round the whole world", 32, 22, lambda t: W.BLUE if 0.3 < t < 0.7 else GOLD)
    fl = P(760, -210, -130)                                                   # she could just fly there
    [fill(w, fl + P(x, 0, z), UP, X, (68, 24, 68), W.BLUE if (x + z) % 3 == 0 else GOLD, "they pull her along", 446, 1130) for x in range(-140, 211, 72) for z in range(-144, 145, 72) if np.linalg.norm(fl + P(x, 0, z)) < 1000]
    for i in range(15): a = math.pi * (0.5 + i / 14); v = P(math.cos(a) * 190 - 30, 0, math.sin(a) * 170); [fill(w, fl + v + UP * (44 + 50 * m), P(math.cos(a), 0, math.sin(a)), UP, (36, 18, 47), W.BLUE if m == 3 else CLOAK if (i // 2 + m) % 3 == 0 else GOLD, "they pull her along", 446, 1130) for m in range(4)]
    c = fl + P(20, 14, 0); man(w, c, UP, P(-1, 0, -0.35), CATS, 1.95, ((1.4, 0.4), (1.3, 0.6)), part="she has to hold on to her hat"); hd = c + UP * 182 * 1.95
    for n in range(7): [fill(w, hd + P(40 + 34 * m, 30 - 14 * n + 16 * math.sin(m * 0.8 + n) - 9 * m, -40 + 14 * n), P(0, 0.4, -1), P(1, -0.3, 0), (13, 13, 33), GOLD, "when she cries it is gold", 446, 1130) for m in range(5) if np.linalg.norm(hd + P(40 + 34 * m, 0, 0)) < 1080]
    for q in range(12):                                                       # a cloak made out of falcon feathers
        a = -0.5 + 0.165 * q; L = 330 + 210 * math.sin(math.pi * q / 11); v = P(math.cos(a) * 0.62, math.sin(a), 0.62 * math.cos(a)); s = W.unit(np.cross(v, P(0.55, 0, -0.8))); rt = c + P(-10, 270, 60)
        for m in range(int(L / 52)):
            p = rt + v * (70 + 52 * m) + UP * 0.0006 * (52 * m) ** 2
            if np.linalg.norm(p) < 1105: [fill(w, p + s * e * 24, np.cross(s, v), v + s * e * 0.35, (40, 14, 50), W.BLUE if (m + q) % 4 == 0 else CLOAK, "made out of falcon feathers", 446, 1130) for e in (-1, 1)]
    def cat(c, k, f, pts, rad, head, tail, legs, part):
        f = W.unit(np.array(f, float)); s = np.cross(UP, f); h = lambda x, y, z=0.0: c + (f * x + UP * y + s * z) * k
        tube(w, [h(*q) for q in pts], [r * k for r in rad], CATS, part, 14, 40, lambda t, j: W.BLUE if j % 4 == 0 and t > 0.1 else CATS)
        for l in legs: tube(w, [h(*q) for q in l], [30 * k, 25 * k, 23 * k][:len(l)], CATS, part, 8, 36, lambda t, j: W.BLUE if j == 0 else CATS)
        tube(w, [h(*q) for q in tail], [24 * k] * len(tail), CATS, part, 8, 36, lambda t, j: W.BLUE if j % 3 == 0 else CATS)
        hd = h(*head); ball(hd, 84 * k, CATS, part, 34, 15)
        for e in (-1, 1):
            for m in range(4): [fill(w, hd + (s * (e * (50 + 4 * m) + 17 * (q - (3 - m) / 2)) + UP * (74 + 20 * m) + f * 8) * k, f, UP, (16 * k, 16, 19 * k), W.BLUE if 0 < q < 3 - m and m < 2 else CATS, part + " and ears", 446, 1130) for q in range(4 - m)]
            fill(w, hd + (f * 88 + s * 36 * e + UP * 20) * k, f + s * e * 0.4, UP, (30 * k, 18, 34 * k), GOLD, part + " and ears", 446, 1130); fill(w, hd + (f * 104 + s * 38 * e + UP * 20) * k, f + s * e * 0.4, UP, (10, 14, 30 * k), W.BLUE, part + " and ears", 446, 1130)
            [fill(w, hd + (f * 84 + s * e * (62 + 34 * m) + UP * (-22 + 14 * (q - 1) * (1 + 0.5 * m))) * k, f, s * e + UP * 0.2 * (q - 1), (11, 11, 32 * k), W.BLUE, part + " and ears", 446, 1130) for q in range(3) for m in range(2)]
        fill(w, hd + (f * 94 - UP * 14) * k, f, s, (18 * k, 16, 24 * k), CLOAK, part + " and ears", 446, 1130)
        [fill(w, h(*head) + (UP * -92 + (f * math.cos(a) + s * math.sin(a)) * 74) * k, f * math.cos(a) + s * math.sin(a), UP, (34 * k, 16, 30), GOLD, "they have got a harness on", 446, 1130) for a in [math.tau * i / 14 for i in range(14)]]
        return h(head[0], head[1] - 92, 0) - f * 74 * k
    A = cat(P(-560, -850, -330), 1.32, P(-0.25, 0, -1), [(-70, 60), (-40, 150), (0, 240), (30, 300)], [92, 108, 84, 60], (52, 372), [(-120, 40), (-150, 30, 120), (-60, 26, 190), (40, 26, 200)], [[(50, 200, 40), (66, 100, 42), (70, 20, 42)], [(50, 200, -40), (120, 190, -70), (150, 290, -40)]], "they sit down and they wash one leg")
    B = cat(P(360, -850, -480), 1.15, P(0.75, 0, -0.66), [(-190, 200), (-90, 210), (30, 150), (110, 110)], [70, 92, 84, 66], (190, 150), [(-210, 230), (-260, 330), (-230, 440), (-290, 520)], [[(-160, 170, 60), (-130, 90, 66), (-160, 20, 66)], [(-160, 170, -60), (-190, 90, -66), (-150, 20, -66)], [(120, 80, 50), (210, 40, 54), (270, 20, 54)], [(120, 80, -50), (190, 50, -54), (230, 20, -54)]], "the whole thing goes after the bird")
    for E0 in (A, B): d = P(0, 0, -530) + W.unit(E0) * P(110, 110, 0); tube(w, [E0, (E0 + d) / 2 - UP * 50 - Z * 60, d], [9, 9, 9], GOLD, "they have got a harness on", 4, 34, lambda t, k: GOLD)
    b = P(800, -560, -520); ball(b, (44, 30, 28), CLOAK, "if there is a bird", 20, 13); [fill(w, b + P(-10 - 10 * m, 34 + 26 * m, g * (20 + 24 * m)), P(1, 0.2, 0), P(-0.3, 1, g), (44 - 8 * m, 12, 36), W.BLUE if m else CLOAK, "if there is a bird", 446, 1130) for g in (-1, 1) for m in range(3)]
    for i in range(150):                                                      # the edge of the corn
        a = i * W.GOLDEN; r = 660 * math.sqrt((i + 0.5) / 150); p = P(math.cos(a) * r, -880, math.sin(a) * r)
        if np.linalg.norm(p) < 1110: fill(w, p, UP + P(math.sin(i), 0, math.cos(i)) * 0.12, X, (92, 24, 92), W.BLUE if i % 6 == 0 else CLOAK if i % 2 else GOLD, "at the edge of the corn", 446, 1130)
    for i in range(26): a = 0.35 + math.pi * 0.86 * i / 25; p = P(math.cos(a) * 720, -800, math.sin(a) * 560 + 60); [fill(w, p + UP * 46 * m + P(3 * m * math.sin(i), 0, 0), -Z, UP, (13 if m < 3 else 26, 13, 43), GOLD, "at the edge of the corn", 446, 1130) for m in range(6)]
    for x, z in ((-90, -690), (90, -640)): c = P(x, -846, z); disc(c, UP, 62, W.BLUE, "put out a saucer of milk", 24, 14, lambda t: W.BLUE if t < 0.7 else CLOAK)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and ears", "she has to hold on to her hat", "limb", "if there is a bird", "put out a saucer of milk", "they have got a harness on", "when she cries it is gold")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "washing": eye([-900, -200, -1240], [-420, -480, 0], 72),
    "bird": eye([760, -380, -1320], [420, -560, 0], 72),
    "her": eye([1160, 260, -900], [560, 0, 0], 76),
}
PARTS = {"nucleus": "Shields", "membrane": "Alleycats", "cytoplasm": ("Threshing", "even"), "sky": "Notrealatall"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Pollen", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Strawberry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cooksonia", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.48},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Zebra", "Mass", 2), ("Hobby", "Time", 3), ("Kestrel", "Charge", 2), ("Lion", "Mass", 1), ("Quetzalcoatlus", "Space", 2))]
HIVES = []
