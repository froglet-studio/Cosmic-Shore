"""It is a beard and it is done up with string.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itcameoffatbedtime"
SEED = 3564
NAME = "She Said That She Was the King and She Had Got the Beard"
DESCRIPTION = "Her husband had died, and there was a little boy, and he was going to be the king, but he was only two. So she said, I will mind it for him. And she did that for a bit. And she was good at it. And then she thought, well, I am doing it anyway. So she got the hat, and she got the kilt, and she got the beard. And it was a proper one, it was long and it was plaited, and it had got a strap that went behind her ears. And nobody said anything. And she built the biggest pointed stones that there had ever been, and she put gold on the top of them, and one of them is still up. And she did not have a war. She sent five boats a very long way instead, to where the nice smells come from. And they came back, and they had got monkeys running up the ropes. And they had got thirty one trees, and the trees had still got their roots on, and they were in baskets, and nobody had ever moved a tree. And she had them planted outside her front door. And it was twenty years. And when that little boy got his go he was quite old, and he had her face chiselled off everything. And he missed a few."
SUBJECT = "Hatshepsut, woman pharaoh of Egypt's Eighteenth Dynasty, about 1479 to 1458 BC, shown with the false beard; the expedition to Punt with myrrh trees in baskets, the Karnak obelisks, Deir el-Bahri, and Thutmose III's chiselling."
ORIGIN = {
    "maker": "a hat, a kilt and a bit of string",
    "today": "she is doing the face",
    "needs": "somebody to miss a few",
}
GOLD, BOAT, TREE = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    def hd(c, R, f, skin, hair, part, long=0.0):
        c = np.array(c, float); f = W.unit(np.array(f, float)); s_ = W.unit(np.cross(UP, f)); u_ = np.cross(f, s_)
        ball(c, R, skin, part, max(26, R * 0.36), 12, lambda q: hair if q @ u_ > 0.45 or q @ f < -0.05 else skin)
        [ball(c + f * R * 0.95 + s_ * R * 0.36 * e + u_ * R * 0.14, R * 0.15, W.BLUE, part, 14, 11) for e in (-1, 1)]
        [fill(w, c + f * R * (1.04 - 0.06 * abs(e)) + s_ * R * 0.17 * e - u_ * R * (0.4 - 0.07 * abs(e)), f, s_, (R * 0.12, 12, R * 0.17), W.BLUE, part, 446, 1130) for e in (-1, 0, 1)]
        if long: [tube(w, [c + s_ * e * R * 0.95 + u_ * R * 0.3, c + s_ * e * R * 1.15 - u_ * R * long * 0.5, c + s_ * e * R * (1.0 + 0.3 * long) - u_ * R * long], [R * 0.24, R * 0.28, R * 0.1], hair, part, 7, 40) for e in (-1, 1)]
    for r in range(10):                                                       # and she got the hat, and the core is her face
        ph = math.radians(4 + 9.2 * r); k = max(5, round(math.tau * 590 * math.cos(ph) / 86))
        for j in range(k):
            a = math.tau * (j + 0.5 * (r % 2)) / k; q = P(math.sin(a) * math.cos(ph), math.sin(ph), -math.cos(a) * math.cos(ph)); p = P(0, 430, 30) + q * P(620, 440, 520)
            if 480 < np.linalg.norm(p) < 1100: fill(w, p, q, P(math.cos(a), 0, math.sin(a)), (68, 20, 82), W.BLUE if r % 2 else GOLD, "she got the hat", 446, 1130)
    for j in range(-6, 7): fill(w, P(82 * j, 400 - 0.0001 * (82 * j) ** 2, -540 + 0.0012 * (82 * j) ** 2), P(0.0016 * j * 82, 0.1, -1), X, (72, 34, 78), BOAT if j % 2 else GOLD, "she got the hat", 446, 1130)
    for e in (-1, 1):
        for m in range(15):                                                   # and it came down both sides
            y = 400 - 74 * m; wd = 3 if m < 9 else 4; [fill(w, P(e * (560 + 78 * i + 7 * m * (m < 8) + (56 if m > 7 else 0) - 14 * max(0, m - 8)), y, -60 - 24 * m + 30 * i), P(e * 0.35, 0.1, -1), P(1, 0, 0), (66, 24, 74), W.BLUE if m % 2 else GOLD, "she got the hat", 446, 1130) for i in range(wd) if 480 < np.linalg.norm(P(e * (560 + 78 * i), y, -60 - 24 * m)) < 1100]
        [fill(w, P(e * (470 - 56 * m), -40 - 82 * m + 16 * m * m * 0.4, -360 - 26 * m), P(e * 0.5, 0, -1), P(-e * 0.6, -1, 0), (24, 18, 88), W.BLUE if m % 2 else BOAT, "it had got a strap that went behind her ears", 446, 1130) for m in range(6)]
    cb = [P(0, 470, -600), P(0, 540, -640), P(0, 640, -600), P(0, 700, -640)]; tube(w, cb, [34, 32, 50, 40], BOAT, "she said that she was the king", 9, 36, lambda t, k: W.BLUE if k % 3 == 0 else BOAT); ball(P(0, 730, -660), (40, 32, 48), GOLD, "she said that she was the king", 20, 12); [fill(w, P(e * 58, 630, -620), P(0, 0, -1), UP, (54, 16, 120), W.BLUE if e > 0 else GOLD, "she said that she was the king", 446, 1130) for e in (-1, 1)]
    for m in range(13):                                                       # and she had got the beard, and it was plaited
        R = 86 - 3.0 * m + (18 if m == 0 else 0) + (20 if m == 12 else 0); c = P(0, -440 - 36 * m, -330 - 26 * m - (m > 8) * 14 * (m - 8)); [fill(w, c + P(math.cos(q) * R, 0, math.sin(q) * R * 0.8), P(math.cos(q), 0, math.sin(q)), P(math.sin(q) * 0.6 * (-1) ** m, 1, -math.cos(q) * 0.6 * (-1) ** m), (R * 0.70, 20, 36), W.BLUE if m % 3 == 0 else BOAT if m in (1, 2) else GOLD, "she had got the beard and it was plaited", 446, 1130) for z in range(9) for q in [math.tau * z / 9]]
    for v in range(5):                                                        # her collar
        R = 480 + 74 * v; k = 26 + 3 * v; [fill(w, P(math.sin(a) * R, -500 - 26 * v + 0.0004 * (math.sin(a) * R) ** 2 * 0.4, -math.cos(a) * R * 0.76), P(math.sin(a) * 0.4, 1, -math.cos(a) * 0.4), P(math.sin(a), 0, -math.cos(a)), (92, 18, 66), W.BLUE if j % 3 == 0 else (TREE, GOLD, BOAT, TREE, GOLD)[v], "it was a proper one", 446, 1130) for j in range(k) for a in [-1.7 + 3.4 * j / (k - 1)] if abs(math.sin(a) * R) > 130 or v > 9]
    for e in (-1, 1):                                                         # and she built the biggest pointed stones
        b = P(e * 860, -560, 200)
        for m in range(15): s_ = 74 - 2.6 * m; [fill(w, b + P(d1 * s_, 72 * m, d2 * s_), P(d1, 0.03, d2), UP, (2 * s_ * 0.93, 18, 68), GOLD if m > 12 else W.BLUE if (m * 3 + d1 + 2 * d2) % 5 == 0 else BOAT, "she built the biggest pointed stones", 446, 1130) for d1, d2 in ((1, 0), (-1, 0), (0, 1), (0, -1)) if np.linalg.norm(b + P(d1 * s_, 72 * m, d2 * s_)) < 1105]
    for n, (x, z) in enumerate(((-560, -540), (-330, -700), (560, -540), (330, -700))):   # and the trees had still got their roots on
        c = P(x, -800, z); tube(w, [c, c + UP * 50, c + UP * 110], [56, 74, 82], BOAT, "they were in baskets", 11, 38, lambda t, k: W.BLUE if (k + int(t * 5)) % 2 else BOAT); tube(w, [c + UP * 110, c + UP * 210], [20, 15], GOLD, "they were in baskets", 6, 36); ball(c + UP * 262, (96, 72, 84), TREE, "nobody had ever moved a tree", 34, 12, lambda q: W.BLUE if q[1] > 0.7 else TREE)
    for n, (x, y, z, g) in enumerate(((-740, 170, -420, 1), (720, -60, -460, -1), (-640, -330, -560, 1))): c = P(x, y, z); ball(c, (38, 50, 36), TREE, "they had got monkeys", 20, 11); ball(c + P(14 * g, 74, -14), 34, TREE, "they had got monkeys", 17, 11, lambda q: W.BLUE if q[2] < -0.7 else TREE); tube(w, [c + P(-30 * g, -30, 0), c + P(-100 * g, -50, 0), c + P(-120 * g, 40, 0), c + P(-80 * g, 70, 0)], [12, 12, 11, 8], TREE, "they had got monkeys", 6, 30); [tube(w, [c + P(30 * g, 30, -20), c + P((80 + 20 * a) * g, 70 + 40 * a, -30)], [14, 11], TREE, "they had got monkeys", 6, 28) for a in (0, 1)]
    ch = P(-800, -560, -180); man(w, ch, UP, W.unit(P(0.9, 0, -0.45)), TREE, 1.9, ((1.3, 1.9), (1.2, 1.4)), 0.3, part="he had her face chiselled off everything"); rod(ch + P(120, 300, -80), ch + P(200, 330, -110), 18, W.BLUE, "he had her face chiselled off everything", 34)
    for x in range(-12, 13): [fill(w, P(x * 92, -880, z * 92), UP, X, (87, 13, 87), W.BLUE if (x + z * 2) % 5 == 0 else TREE if (x + z) % 2 else GOLD, "it was her front garden", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 92, -880, z * 92)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she had got the beard and it was plaited", "she said that she was the king", "they had got monkeys", "he had her face chiselled off everything", "it had got a strap that went behind her ears", "nobody had ever moved a tree", "they were in baskets", "she got the hat")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "queen": eye([0, 100, -2050], [0, 0, 0], 78),
    "beard": eye([-360, -420, -1550], [0, -200, 0], 68),
    "stone": eye([760, 160, -1500], [200, -20, 0], 74),
}
PARTS = {"nucleus": "Allthebettertohear", "membrane": "Glyphs", "cytoplasm": ("Barley", "crown"), "sky": "Pyramids"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Beetle", "Time", 3), ("Swift", "Space", 2))]
HIVES = []
