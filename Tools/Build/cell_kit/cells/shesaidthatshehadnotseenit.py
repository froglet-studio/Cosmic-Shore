"""It is the sun and somebody has locked it in a hill.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shesaidthatshehadnotseenit"
SEED = 3439
NAME = "She Had Put Nine Locks on It and Kept Her Hand There"
DESCRIPTION = "There was a man who played so well that the moon came down to listen, and it sat in a birch tree. And the sun came down as well, and it sat in a pine. And there was an old lady from up north, and she had got no teeth, and she did not like him. And she just picked them up. And she took them home, one under each arm. And she put them in a hill, and it was made of copper. And she put nine locks on it. And it went dark. And the cows did not know what to do. And everybody had got candles, and then they ran out of candles. And they sent somebody to ask her, and she said that she had not seen it. And there was light coming out from under the door. So he went to the blacksmith, and he said, make me a lot of keys, and a big fork. And she turned into a bird, and she went and sat on the blacksmith's window. And she said, what are you making. And he said, it is a collar, for an old lady, and it goes on a chain, and the other end goes on a hill. And she went home. And she said, I have just remembered where I put it."
SUBJECT = "Louhi, the Mistress of the North, hides the sun and the moon in a copper mountain in the Kalevala: Vainamoinen the player of the kantele, Ilmarinen the smith forges keys and a collar, she lets them out as a dove."
ORIGIN = {
    "maker": "an old lady from up north, and she will tell you that she has not seen it",
    "today": "it has started coming out from under the door",
    "needs": "somebody to find the ninth key",
}
HILL, CROW, NORTH = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    def hr(y): return 560 + 470 * max(0.0, (440 - y) / 1300) ** 1.1 if y < 440 else 560 * math.sqrt(max(0.0, 1 - ((y - 440) / 440) ** 2))      # it was made of copper
    for h in range(26):
        y = -790 + 64 * h; R0 = hr(y); k = max(6, round(math.tau * R0 / 68))
        for i in range(k):
            a = math.tau * (i + 0.5 * (h % 2)) / k; R = R0 + 44 * math.sin(3 * a + 1) * math.sin(y * 0.006) + 26 * math.sin(7 * a + h); x, z = math.sin(a) * R, -math.cos(a) * R; p = P(x, y, z)
            if y > 860 or z < 0 and abs(x) < 470 and y < 470 - 0.0012 * x * x or not 452 < np.linalg.norm(p) < 1095: continue
            fill(w, p, P(math.sin(a), 0.5 if y < 440 else 0.5 + (y - 440) / 220, -math.cos(a)), P(-math.sin(a) * 0.1, 1, math.cos(a) * 0.4), (64, 7 + 3 * ((i + h) % 3), 61), W.BLUE if y > 720 or (i * 7 + h * 3) % 29 == 0 else HILL, "it was made of copper", 446, 1130)
    for i in range(27): t = i / 26; a = math.pi * t; x = math.cos(a) * 500; y = 60 + math.sin(a) * 400; fill(w, P(x, y, -500 - 0.0002 * (500 * 500 - x * x)), P(0, 0, -1), P(-math.sin(a), math.cos(a) * 0.8, 0), (92, 62, 60), W.BLUE if i % 3 == 0 else CROW, "she put them in a hill", 446, 1130)
    for g in (-1, 1): [fill(w, P(g * 500, 20 - 74 * m, -500), -Z, UP, (92, 62, 69), W.BLUE if m % 3 == 0 else CROW, "she put them in a hill", 446, 1130) for m in range(11)]
    dr = W.unit(P(0.62, 0, -0.78)); hg = P(486, 0, -560)                      # and the door had come open a bit
    for u in range(5): [fill(w, hg + dr * (42 + 82 * u) + UP * (-700 + 82 * m), np.cross(dr, UP), UP, (78, 15, 78), W.BLUE if m in (1, 9) else HILL if (u + m) % 5 else CROW, "she put nine locks on it", 446, 1130) for m in range(12) if m < 12 - 0.4 * (u - 2) ** 2 and np.linalg.norm(hg + dr * (42 + 82 * u) + UP * (-700 + 82 * m)) < 1085]
    for n in range(9): c = hg + dr * (170 + 130 * (n % 2)) + UP * (-640 + 92 * n) - np.cross(dr, UP) * -52; fill(w, c, np.cross(dr, UP), UP, (62, 34, 54), NORTH, "she put nine locks on it", 446, 1130) if np.linalg.norm(c) < 1080 else None; [fill(w, c + UP * (30 + 32 * math.sin(q)) + dr * 26 * math.cos(q), np.cross(dr, UP), P(0, math.cos(q), 0) - dr * math.sin(q), (12, 13, 24), W.BLUE, "she put nine locks on it", 446, 1130) for q in (0.2, 0.9, 1.57, 2.2, 2.9)]
    for n in range(15): a = math.radians(-68 + 136 * n / 14); d = W.unit(P(math.sin(a), -0.62 - 0.18 * math.cos(a * 3), -math.cos(a))); [fill(w, d * (560 + 86 * m), W.unit(P(0, 1, -0.6)), d, (15 + 7 * m, 10, 76), W.BLUE if n % 2 else NORTH, "there was light coming out from under the door", 446, 1130) for m in range(6) if 480 < np.linalg.norm(d * (560 + 86 * m)) < 1070]
    ld = P(-600, -900, -470); tube(w, [ld, ld + UP * 170, ld + UP * 330, ld + UP * 500 + P(30, 0, -10), ld + UP * 590 + P(60, 0, -20)], [190, 160, 120, 98, 60], CROW, "an old lady from up north", 17, 54, lambda t, k: W.BLUE if k % 5 == 4 else CROW, 18); hd = ld + P(100, 690, -30); ball(hd, (92, 104, 94), NORTH, "an old lady from up north", 33, 14); rod(hd + P(70, 0, -30), hd + P(170, -60, -40), 30, NORTH, "an old lady from up north", 40); rod(hd + P(50, -84, -50), hd + P(120, -96, -60), 26, NORTH, "an old lady from up north", 36); [fill(w, hd + P(math.cos(a) * 106 - 16, 34 + math.sin(a) * 96, 6), P(math.cos(a), math.sin(a), -0.6), P(-math.sin(a), math.cos(a), 0), (64, 22, 56), W.BLUE if i % 3 == 0 else CROW, "an old lady from up north", 446, 1130) for i, a in enumerate([math.radians(40 + 19 * z) for z in range(12)])]
    tube(w, [ld + P(90, 520, -70), ld + P(230, 480, -130), ld + P(330, 560, -160)], [54, 44, 32], CROW, "her hand on the lock", 9, 40, lambda t, k: NORTH if t > 0.85 else CROW)
    mo = ld + P(-150, 420, -130); [fill(w, mo + P(math.cos(a) * (120 - 22 * r), math.sin(a) * (120 - 22 * r), 0) + P(26 * r, 0, 0), -Z, P(-math.sin(a), math.cos(a), 0), (30, 24, 40), W.BLUE, "one under each arm", 446, 1130) for r in range(3) for a in [math.radians(60 + 240 * z / 13) for z in range(14)]]
    sm = P(150, -915, -590); man(w, sm, UP, W.unit(P(-1, 0, -0.2)), NORTH, 2.1, ((1.0, 2.2), (1.1, 0.9)), 0.4, hat=CROW, part="he went to the blacksmith"); rod(sm + P(-130, 400, -30), sm + P(-20, 440, -30), 26, W.BLUE, "he went to the blacksmith", 40); an = P(-120, -900, -620); [fill(w, an + P(38 * x, 50 * y, 0), -Z, UP, (36, 70 + 30 * (y == 2), 48), HILL if y == 2 else CROW, "a collar, for an old lady", 446, 1130) for x in range(-2, 3) for y in range(3) if abs(x) < 3 - (y < 2)]; [fill(w, an + P(math.cos(a) * 62, 176, math.sin(a) * 62), P(math.cos(a), 0, math.sin(a)), UP, (30, 13, 40), W.BLUE if i % 2 else NORTH, "a collar, for an old lady", 446, 1130) for i, a in enumerate([math.tau * z / 13 for z in range(13)])]; [fill(w, an + P(-90 - 50 * m, 130 - 70 * math.sin(m * 0.6), -20), P(0, 0, -1) if m % 2 else UP, X, (34, 13, 46), HILL if m % 2 else W.BLUE, "the other end goes on a hill", 446, 1130) for m in range(6)]
    for n in range(7): a = math.radians(20 + 23 * n); c = P(math.cos(a) * 1010, -330 - 60 * (n % 2), math.sin(a) * 200 - 330) if 0 else P((-1) ** n * (330 + 90 * n), -930, -520 + 120 * n); (rod(c, c + UP * 130, 26, NORTH, "everybody had got candles", 42), fill(w, c + UP * 160, Z, UP, (24, 20, 52), W.BLUE, "everybody had got candles", 446, 1130)) if np.linalg.norm(c) < 1080 else None
    br = P(330, 640, -560); ball(br, (52, 40, 40), CROW, "she turned into a bird", 20, 12); ball(br + P(-50, 34, -10), 26, CROW, "she turned into a bird", 16, 11, lambda q: W.BLUE if q[0] < -0.4 else CROW); [fill(w, br + P(20 + 50 * m, 50 + 34 * m, 40 * g), P(0.3, 1, 0), P(1, 0.4, g), (54 - 10 * m, 11, 60), W.BLUE if m == 2 else CROW, "she turned into a bird", 446, 1130) for g in (-1, 1) for m in range(3)]
    for x in range(-12, 13): [fill(w, P(x * 88, -965, z * 88), UP, X, (83, 22, 83), W.BLUE if (x + z * 2) % 5 == 0 else NORTH if (x + z) % 2 else CROW, "the cows did not know what to do", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 88, -965, z * 88)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "her hand on the lock", "she put nine locks on it", "an old lady from up north", "one under each arm", "he went to the blacksmith", "a collar, for an old lady", "she turned into a bird", "everybody had got candles", "she put them in a hill")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "door": eye([-140, -160, -1640], [60, -240, 0], 70),
    "lady": eye([-420, -160, -1640], [-300, -200, 0], 62),
    "hill": eye([1080, 480, -900], [0, 60, 0], 88),
}
PARTS = {"nucleus": "Sunheads", "membrane": "Icicles", "cytoplasm": ("Key", "even"), "sky": "Snowfirs"}
FLORA = [
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
    {"species": "SpiralAloe", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Baobab", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fox", "Time", 2), ("Llama", "Charge", 2), ("Warthog", "Space", 4), ("Lion", "Mass", 2), ("Tyrannosaurus", "Mass", 2))]
HIVES = []
