"""It is a hotel and it is made out of what was in the harbour.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "therewasarathoweverandthatwasbig"
SEED = 3565
NAME = "They Would Not Have Her So She Paid for It Herself"
DESCRIPTION = "There was a war, and it was cold, and they all had bad tummies. And she knew about tummies. She had done it in Jamaica, and she had done it in Panama, and she had had it herself. So she went to London, and she had got her letters with her, and she said, I am a nurse, and I will go. And they said, no thank you. And she tried another door. And they said, no thank you. And she stood in the street and she cried. And then she thought, right. And she bought a ticket. And she got off the boat, and there was wood floating about in the harbour, and there were old doors, and there were boxes, and there was some iron. And she picked it all up. And she built a hotel out of it, two miles from the fighting. And there was a flag on the top. And you could get a hot dinner, and you could get a boot, and on some days there was rice pudding. And she had a yellow dress on, and blue ribbons, so that they could see her coming. And she had a mule, and she went right out where the bangs were, with a bag, and she did not mind which side you were on. And they all called her mother. And when it stopped nobody was hungry any more, and she had got four hundred cheeses."
SUBJECT = "Mary Seacole, Jamaican nurse, and the British Hotel she built in 1855 at Spring Hill near Balaclava from driftwood, packing cases and iron sheets in the Crimean War; bright dress, mule, rice pudding; bankrupt in 1856."
ORIGIN = {
    "maker": "what had fallen in the harbour",
    "today": "there is rice pudding",
    "needs": "somebody to buy four hundred cheeses",
}
WOOD, SOLDIER, MOTHER = W.TEAMS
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
    for e in (-1, 1):                                                         # and she built a hotel out of it
        for r in range(15):
            for i in range(5):
                x = e * (520 + 84 * i); y = -700 + 78 * r; tl = 0.10 * math.sin(r * 2.3 + i * 1.7); p = P(x, y, -160 + 14 * math.sin(i * 2.0 + r))
                if y > 330 - 0.0 * i + 60 * (4 - i) * 0.6 or not 490 < np.linalg.norm(p) < 1095: continue
                win = i in (2, 3) and r in (8, 9, 10); fill(w, p, P(0.05 * math.sin(i + r), 0, -1), P(tl, 1, 0) if i % 2 else P(1, tl, 0), (74, 10, 74), MOTHER if win and (r + i) % 2 else W.BLUE if win or (i * 5 + r * 3) % 11 == 0 else SOLDIER if (i + r * 2) % 7 == 0 else WOOD, "there was wood floating about in the harbour", 446, 1130)
        for k in range(6): [fill(w, P(e * 890, -700 + 80 * r, -90 + 84 * k), P(e, 0, 0), P(0, 1, 0.1 * math.sin(r + k)), (78, 9, 76), W.BLUE if (r * 3 + k) % 8 == 0 else WOOD, "there was wood floating about in the harbour", 446, 1130) for r in range(13) if np.linalg.norm(P(e * 890, -700 + 80 * r, -90 + 84 * k)) < 1095]
    for i in range(24): a = math.radians(-24 + 228 * i / 23); [fill(w, P(math.cos(a) * (490 + 76 * v), math.sin(a) * (490 + 76 * v) - 20, -200 + 20 * v), P(0, 0, -1), P(-math.sin(a) + 0.1 * math.sin(i * 3), math.cos(a), 0), (70, 30, 104 + 12 * v), W.BLUE if (i + v) % 4 == 0 else SOLDIER if v and i % 3 == 0 else WOOD if v else MOTHER, "there were old doors", 446, 1130) for v in (0, 1)]
    for i in range(-11, 12):                                                  # and there was some iron
        for m in range(7): p = P(i * 84, 860 - 0.00052 * (i * 84) ** 2 + 10 * (i % 2), -270 + 92 * m); (fill(w, p, P(0.0011 * i * 84, 1, 0), Z, (80, 13, 88), W.BLUE if i % 4 == 0 else SOLDIER if (i + m) % 2 else WOOD, "there was some iron", 446, 1130) if 480 < np.linalg.norm(p) < 1105 else None)
    ch = P(520, 720, -60); tube(w, [ch, ch + P(0, 110, 0), ch + P(30, 190, 0)], [56, 50, 58], SOLDIER, "you could get a hot dinner", 9, 44, lambda t, k: W.BLUE if t > 0.75 else SOLDIER); [ball(P(420 - 90 * m, 960 + 14 * (m % 2), -130 - 20 * m), (66, 40, 52), W.BLUE, "you could get a hot dinner", 32, 12, lambda q: MOTHER if q[1] < -0.4 else W.BLUE) for m in range(3)]
    fl = P(-420, 730, -200); rod(fl, fl + UP * 260, 22, W.BLUE, "there was a flag on the top", 46); [fill(w, fl + P(44 + 52 * i, 226 - 48 * j + 12 * math.sin(i * 1.3), -10), P(0.3 * math.cos(i * 1.3), 0, -1), X, (44, 11, 49), W.BLUE if i == j or i == 4 - j else SOLDIER if j == 1 or i == 2 else MOTHER, "there was a flag on the top", 446, 1130) for i in range(5) for j in range(3)]
    ms = P(-330, -800, -620)                                                  # and they all called her mother
    for h in range(7): R = 236 - 25 * h; k = round(math.tau * R / 60); [fill(w, ms + P(math.cos(a) * R, 56 * h, math.sin(a) * R * 0.7), P(math.cos(a), 0.42, math.sin(a)), P(-math.cos(a) * 0.42, 1, -math.sin(a) * 0.42), (57, 15, 60), W.BLUE if i % 6 == 0 or h == 1 else MOTHER, "they all called her mother", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)]) if np.linalg.norm(ms + P(math.cos(a) * R, 56 * h, math.sin(a) * R * 0.7)) < 1112]
    tube(w, [ms + UP * 380, ms + UP * 470], [84, 88], MOTHER, "they all called her mother", 11, 42); hd(ms + UP * 560, 86, P(0.15, 0.05, -1), SOLDIER, W.BLUE, "they all called her mother"); disc(ms + UP * 634, UP, 112, MOTHER, "they all called her mother", 34, 14, lambda t: W.BLUE if 0.4 < t < 0.7 else MOTHER); [tube(w, [ms + P(e * 40, 640, 40), ms + P(e * 110, 560, 80), ms + P(e * 130, 440, 90)], [20, 22, 13], W.BLUE, "they all called her mother", 6, 36) for e in (-1, 1)]
    [tube(w, [ms + P(82 * e, 450, 0), ms + P(170 * e, 390, -70), ms + P(150 * e, 400, -170)], [36, 32, 24], MOTHER, "there was rice pudding", 8, 38, lambda t, k: SOLDIER if t > 0.8 else MOTHER) for e in (-1, 1)]; bw = ms + P(0, 400, -196); tube(w, [bw, bw + UP * 40, bw + UP * 76], [62, 104, 124], WOOD, "there was rice pudding", 13, 34, lambda t, k: W.BLUE if t > 0.7 else WOOD); [ball(bw + P(math.cos(2.4 * n) * 15 * n ** 0.7, 98 + 14 * (n % 2), math.sin(2.4 * n) * 15 * n ** 0.7), 25, W.BLUE, "there was rice pudding", 15, 12) for n in range(11)]
    mu = P(560, -760, -480); beast(w, mu, UP, P(-1, 0, -0.25), SOLDIER, 2.3, part="she had a mule", trim=W.BLUE); [ball(mu + P(10, 190, 86 * e), (80, 66, 40), MOTHER, "she had a mule", 28, 12, lambda q: W.BLUE if q[1] > 0.5 else MOTHER) for e in (-1, 1)]
    for n in range(14): c = P(180 + 92 * (n % 5) + 40 * ((n // 5) % 2), -856 + 62 * (n // 5), -700 + 26 * (n % 5) + 30 * (n // 5)); (tube(w, [c, c + UP * 52], [44, 44], MOTHER if n % 3 else WOOD, "she had got four hundred cheeses", 9, 26, lambda t, k, n=n: W.BLUE if k == n % 9 else MOTHER if n % 3 else WOOD) if np.linalg.norm(c) < 1080 else None)
    for n, (x, z) in enumerate(((-760, -400), (-650, -520), (820, -330))): man(w, P(x, -800, z), UP, W.unit(P(-0.7 * x / abs(x), 0.2, -0.6)), SOLDIER, 1.75, (((0.8, 1.6), (0.6, 0.8)), ((1.2, 1.3), (1.3, 1.5)), ((0.7, 0.6), (1.0, 2.3)))[n], 0.1, hat=(WOOD, MOTHER, W.BLUE)[n], part="they all had bad tummies")
    for x in range(-12, 13): [fill(w, P(x * 92, -875, z * 92), UP, X, (87, 13, 87), W.BLUE if (x + z * 2) % 5 == 0 else WOOD if (x + z) % 2 else SOLDIER, "it was two miles from the fighting", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 92, -875, z * 92)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was a flag on the top", "there was rice pudding", "they all called her mother", "she had a mule", "they all had bad tummies", "she had got four hundred cheeses", "you could get a hot dinner", "there were old doors")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hotel": eye([0, 140, -2050], [0, 20, 0], 78),
    "mother": eye([-560, -120, -1550], [-200, -140, -40], 66),
    "mule": eye([640, -240, -1550], [200, -200, -40], 70),
}
PARTS = {"nucleus": "Luggage", "membrane": "Buoys", "cytoplasm": ("Spoon", "even"), "sky": "Harbour"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Kitten", "Mass", 3), ("Hare", "Time", 2))]
HIVES = []
