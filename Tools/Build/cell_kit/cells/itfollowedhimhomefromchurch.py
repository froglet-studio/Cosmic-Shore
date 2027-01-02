"""It started off as a dog and look at it now.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itfollowedhimhomefromchurch"
SEED = 3271
NAME = "He Did Not Read the Bit at the Bottom"
DESCRIPTION = "He had read everything. He had done law and he had done medicine and he had done all of the others, and he still did not know anything, and he was ever so old. And he went out for a walk, and there was a black poodle, and it went round him in circles, and the circles got smaller. And it came home with him. And it lay down behind the stove, and it growled at the good bits in the book. And then it got bigger. And it was as big as a hippopotamus, and it had eyes like fire, and there was a lot of smoke, and out came a man in a red coat with a feather in his hat. And he had got a funny foot. And he said, I will do anything that you like, up here. And you can do the same for me, down there. And you have to sign it. Just a drop of blood will do. And the only thing is, if you ever say to a moment, stay a bit, you are so lovely, then I win. And he said, that will never happen. And they shook hands. And they went out of the window on a cloak."
SUBJECT = "Faust and Mephistopheles, Goethe: the black poodle swelling behind the stove into a devil in a red cloak and feathered hat, the old scholar in his gothic study with books, skull and magic circle pentagram, the contract signed in blood, flying off on a cloak"
ORIGIN = {
    "maker": "an old man who had run out of books",
    "today": "he still has not said stay a bit",
    "needs": "a lawyer, but he has done law",
}
POODLE, FIRE, STUDY = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    curl = lambda c, r, n, dm, part: [fill(w, c + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n) , 20, r * 3.0 / math.sqrt(n)), W.BLUE if j % 9 == 0 else dm, part, 446, 1130) for j, q in enumerate(W.fibonacci(n))]
    for j, q in enumerate(W.fibonacci(92)):                                  # and there was a black poodle
        if q[2] < -0.50 and math.hypot(q[0], q[1]) < 0.80: continue
        curl(q * P(540, 540, 520), 88, 24, POODLE, "it got bigger and it was as big as a hippopotamus")
    for i in range(34): a = math.tau * i / 34; v = P(math.cos(a), math.sin(a), 0); fill(w, v * 446 - Z * 330, -Z - v * 0.3, P(-v[1], v[0], 0), (54, 26, 76), W.BLUE if i % 4 == 0 else FIRE, "there was a lot of smoke", 446, 1130)
    h = P(-560, 640, -230); f = W.unit(P(-0.35, -0.1, -1)); s = np.cross(UP, f)      # it had eyes like fire
    ball(h, (130, 120, 130), POODLE, "it had eyes like fire", 46, 17, lambda q: W.BLUE if abs(q[1] + 0.6) < 0.05 else POODLE)
    for (dx, dy, r) in ((0, 170, 88), (-76, 130, 66), (76, 130, 66)): curl(h + s * dx + UP * dy, r, 26, POODLE, "it had eyes like fire")
    tube(w, [h + f * 110 - UP * 30, h + f * 200 - UP * 44, h + f * 280 - UP * 50], [66, 54, 46], POODLE, "it had eyes like fire", 10, 38, lambda t, g: W.BLUE if g % 5 == 0 else POODLE); ball(h + f * 306 - UP * 36, 30, FIRE, "it had eyes like fire", 18, 13)
    for g in (-1, 1): ball(h + f * 116 + s * 58 * g + UP * 34, 28, FIRE, "it had eyes like fire", 16, 13, lambda q: W.BLUE if q @ f > 0.8 else FIRE); [curl(h + s * g * (146 + 13 * m) - UP * (20 + 66 * m), 56 + 8 * m, 20, POODLE, "it had eyes like fire") for m in range(3)]
    for (x, z) in ((-330, -330), (330, -330), (-360, 260), (360, 260)):      # it came home with him
        tube(w, [P(x, -470, z), P(x * 1.05, -640, z * 1.05)], [50, 44], POODLE, "it came home with him", 9, 46); curl(P(x * 1.08, -730, z * 1.08), 100, 34, POODLE, "it came home with him"); [fill(w, P(x * 1.1 + 34 * k, -850, z * 1.1 - 50), UP, Z, (32, 34, 78), W.BLUE if k == 0 else POODLE, "it came home with him", 446, 1130) for k in (-1, 0, 1)]
    tube(w, [P(560, 200, 200), P(730, 380, 160), P(780, 540, 120)], [36, 32, 28], POODLE, "it came home with him", 8, 44); curl(P(790, 640, 110), 96, 32, POODLE, "it came home with him")
    mp = P(330, 520, -260); f = W.unit(P(-0.1, -0.05, -1)); s = np.cross(UP, f)      # out came a man in a red coat with a feather in his hat
    for m in range(8):
        r = 190 - 16 * m; n = round(math.tau * r / 52)
        for i in range(n): a = math.tau * (i + 0.5 * (m % 2)) / n; v = f * math.cos(a) + s * math.sin(a); p = mp + v * r + UP * (40 * m - 30); fill(w, p, v + UP * 0.25, UP, (math.tau * r / n * 0.97, 18, 44), W.BLUE if m == 7 or abs(math.cos(a)) > 0.96 and math.cos(a) > 0 else FIRE, "out came a man in a red coat with a feather in his hat", 446, 1130)
    hd = mp + UP * 350 + f * 10; ball(hd, (54, 70, 54), W.BLUE, "out came a man in a red coat with a feather in his hat", 28, 14); [fill(w, hd - UP * (70 + 26 * m) + f * (40 + 5 * m), f, UP, (26 - 9 * m, 18, 27), FIRE, "out came a man in a red coat with a feather in his hat", 446, 1130) for m in range(2)]
    for i in range(16): a = math.tau * i / 16; v = f * math.cos(a) + s * math.sin(a); fill(w, hd + v * 74 + UP * 50, UP, v, (28, 16, 50), STUDY, "out came a man in a red coat with a feather in his hat", 446, 1130); fill(w, hd + v * 46 + UP * 84, v, UP, (18, 14, 40), STUDY if i % 4 else W.BLUE, "out came a man in a red coat with a feather in his hat", 446, 1130)
    tube(w, [hd + s * 50 + UP * 100, hd + s * 150 + UP * 190 - f * 20, hd + s * 270 + UP * 160 - f * 30, hd + s * 330 + UP * 90 - f * 30], [18, 30, 26, 12], FIRE, "out came a man in a red coat with a feather in his hat", 6, 36, lambda t, g: W.BLUE if g % 3 == 0 else FIRE)
    for g in (-1, 1): fill(w, hd + s * 20 * g + UP * 13 + f * 54, f, s + UP * 0.4 * g, (13, 14, 26), FIRE, "out came a man in a red coat with a feather in his hat", 446, 1130)
    T.limb(w, [mp + UP * 220 - s * 100, mp + UP * 170 - s * 180 + f * 110, mp + UP * 90 - s * 150 + f * 240], 30, FIRE, 42); ct = mp + UP * 40 - s * 150 + f * 290      # and you have to sign it
    for m in range(5):
        for i in range(-1, 2): fill(w, ct + s * 50 * i - UP * 48 * m, f - UP * 0.1 * m, UP, (48, 13, 46), FIRE if m == 4 and i == 1 else STUDY if m in (1, 2) and i == 0 else W.BLUE, "you have to sign it", 446, 1130)
    fa = P(-110, -800, -640); man(w, fa, UP, W.unit(P(0.3, 0, -0.2)), STUDY, 1.6, ((0.9, 1.4), (0.5, 0.5)), 0.05, hat=W.BLUE, part="he had read everything"); [fill(w, fa + P(80 + 5 * m, 270 - 34 * m, -10), X, UP, (30 - 5 * m, 14, 32), W.BLUE, "he had read everything", 446, 1130) for m in range(3)]
    for r in range(3):                                                       # it went round him in circles and the circles got smaller
        R = 470 + 130 * r; n = round(math.tau * R / 66)
        for i in range(n): a = math.tau * i / n; fill(w, P(math.cos(a) * R, -872, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (50, 22, 62), W.BLUE if (i + r) % 6 == 0 else FIRE, "it went round him in circles and the circles got smaller", 446, 1130)
    for i in range(5):
        p0 = P(math.cos(math.tau * i / 5 - 1.57), 0, math.sin(math.tau * i / 5 - 1.57)) * 590; p1 = P(math.cos(math.tau * (i + 2) / 5 - 1.57), 0, math.sin(math.tau * (i + 2) / 5 - 1.57)) * 590; d = p1 - p0; [fill(w, p0 + d * (u + 0.5) / 17 - UP * 862, UP, d, (34, 20, 60), W.BLUE if u % 5 == 2 else FIRE, "it went round him in circles and the circles got smaller", 446, 1130) for u in range(17)]
    for i in range(-14, 15):
        for k in range(-14, 15):
            p = P(68 * i, -920, 68 * k)
            if np.linalg.norm(p) < 1112: fill(w, p, UP, X, (64, 20, 64), W.BLUE if (i + 2 * k) % 9 == 0 else STUDY, "he had done law and he had done medicine", 446, 1130)
    for n in range(11):                                                      # he had done all of the others
        a = math.pi * (0.02 + 0.96 * n / 10); v = P(math.cos(a), 0, math.sin(a)); t0 = P(-v[2], 0, v[0]); c = v * 830
        for m in range(4):
            [fill(w, c + t0 * 62 * k + UP * (-850 + 128 * m), UP, v, (58, 18, 92), STUDY, "he had done law and he had done medicine", 446, 1130) for k in (-1, 0, 1)]
            for j in range(5): hh = 74 + 13 * ((n + m * 3 + j * 5) % 4); fill(w, c + t0 * (34 * j - 72) + UP * (-838 + 128 * m + hh * 0.5), v, UP, (30, 62, hh), (STUDY, FIRE, W.BLUE, POODLE)[(n * 3 + m + j) % 4], "he had done law and he had done medicine", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "out came a man in a red coat with a feather in his hat", "you have to sign it", "he had read everything", "it had eyes like fire", "limb", "there was a lot of smoke", "it got bigger and it was as big as a hippopotamus", "it came home with him", "it went round him in circles and the circles got smaller", "he had done law and he had done medicine")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "devil": eye([460, 640, -1090], [220, 420, 0], 82),
    "dog": eye([-920, 520, -860], [-340, 340, 0], 84),
    "faust": eye([-260, -480, -1270], [-60, -560, -200], 82),
}
PARTS = {"nucleus": "Books", "membrane": "Script", "cytoplasm": ("Spark", "even"), "sky": "Vigil"}
FLORA = [
    {"species": "Peacock", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Aphrodita", "Charge", 4), ("Quetzal", "Mass", 4), ("Skunk", "Mass", 2), ("Pseudobiceros", "Space", 4), ("LaceBug", "Time", 4))]
HIVES = []
