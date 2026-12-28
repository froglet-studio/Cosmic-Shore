"""It is a horse and it has got a peg in its head.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theydidnotlikehimtolook"
SEED = 3435
NAME = "He Said That He Could Feel the Wind on His Face"
DESCRIPTION = "Some rich people had got him staying, and they were laughing at him, and he did not know. And there were twelve ladies, and they had all got beards on. And they said that a giant had done it, and somebody had got to go and see him about it. And it was nine thousand miles. But they had got a horse for it, and it was made of wood, and you turned a peg in its head and it went. And he had to put a thing over his eyes, because it was so high up that you would be sick. And his friend had to get on the back. And his friend said that he did not have a beard and he did not see why. And they turned the peg. And everybody shouted, there you go, you are higher than the birds. And they had got some big bellows, and they blew them at him. And he said, this must be where they keep the wind. And then they held up something hot on a stick, and he said, we must be up by the sun. And his friend had a peep, and he said that he had seen the goats. And it had not moved. And then they lit its tail, and it was full of fireworks."
SUBJECT = "Clavileno, the wooden horse in Don Quixote part two by Cervantes: blindfolded with Sancho Panza in the Duke's garden, bellows and burning tow, the bearded duennas, the Countess Trifaldi, squibs in its belly."
ORIGIN = {
    "maker": "a wizard, or it might have been the man who does the fences",
    "today": "they have just lit its tail",
    "needs": "a pilot who can see",
}
HORSE, CROWD, FIRE = W.TEAMS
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
    def hull(x): t = (x + 40) / 660; return 1 - 0.30 * t * t                   # it was made of wood
    for i_ in range(-8, 9):
        x = i_ * 78; k = 34
        for n in range(k):
            a = math.tau * (n + 0.5 * (i_ % 2)) / k; R = 500 * hull(x); e = P(0, math.cos(a), -math.sin(a)); p = P(x, 0, 0) + P(0, math.cos(a) * R, -math.sin(a) * R * 0.95)
            if math.sin(a) > 0 and math.hypot(x / 430, math.cos(a) * R / 400) < 1: continue
            fill(w, p, e, X, (math.tau * R / k * 0.95, 17, 75), W.BLUE if (n * 5 + i_) % 19 == 0 else CROWD if i_ in (-6, 6) else HORSE, "it was made of wood", 446, 1130) if np.linalg.norm(p) > 440 else None
    for g in (-1, 1): [[fill(w, P(g * 662, math.cos(a) * R, -math.sin(a) * R), X * g, P(0, math.cos(a), -math.sin(a)), (math.tau * R / kk * 0.94, 20, 74), W.BLUE if r == 2 else HORSE, "it was made of wood", 446, 1130) for a in [math.tau * z / kk for z in range(kk)]] for r, (R, kk) in enumerate(((40, 5), (118, 10), (196, 16), (274, 22)))]
    for i in range(42): a = math.tau * i / 42; e = P(math.cos(a) * 452, math.sin(a) * 424, 0); fill(w, e - Z * (430 - 0.0001 * e[1] ** 2), W.unit(e / 440 * 0.4 - Z), P(-math.sin(a), math.cos(a), 0), (52, 30, 60), W.BLUE if i % 2 else FIRE, "it had not moved", 446, 1130)
    tube(w, [P(520, 300, -40), P(640, 470, -80), P(730, 640, -120), P(770, 770, -140)], [190, 150, 116, 92], HORSE, "it was made of wood", 14, 60, lambda t, k: W.BLUE if k % 5 == 4 else HORSE, 19); hd = P(790, 740, -150)
    tube(w, [hd + P(-60, 40, 0), hd + P(40, 0, -10), hd + P(130, -90, -30), hd + P(190, -190, -50)], [92, 88, 66, 56], HORSE, "you turned a peg in its head", 12, 46, lambda t, k: W.BLUE if t > 0.86 else CROWD if k == 3 else HORSE, 17)
    for g in (-1, 1): [fill(w, hd + P(-60 + 12 * m, 120 + 48 * m, 46 * g), P(0.2, 0, -1), UP, (54 - 20 * m, 20, 50), W.BLUE if m == 2 else HORSE, "you turned a peg in its head", 446, 1130) for m in range(3) if np.linalg.norm(hd + P(-60 + 12 * m, 120 + 48 * m, 46 * g)) < 1120]
    ball(hd + P(40, 34, -100), 24, W.BLUE, "you turned a peg in its head", 13, 12); [fill(w, P(440 + 60 * m, 470 + 82 * m, -70 - 14 * m), P(0, 0, -1), P(-0.8, 0.5, 0), (62, 30, 70), CROWD if m % 2 else W.BLUE, "it was made of wood", 446, 1130) for m in range(5)]
    pg = hd + P(-90, 60, -80); rod(pg, pg + P(-30, 40, -90), 26, FIRE, "you turned a peg in its head", 34); rod(pg + P(-90, 20, -100), pg + P(30, 60, -100), 32, FIRE, "you turned a peg in its head", 40)
    for x, z, sx in ((470, -330, 0.6), (470, 330, 0.6), (-490, -330, -0.6), (-490, 330, -0.6)): b = P(x, -330, z); tube(w, [b, b + P(120 * sx, -260, 0), b + P(230 * sx, -520, 0)], [76, 52, 46], HORSE, "it had not moved", 9, 56, lambda t, k: W.BLUE if k % 4 == 3 else HORSE, 18)
    for z in (-330, 330): [fill(w, P(x * 84, -905 + 0.00016 * (x * 84) ** 2, z), UP + P(-0.0003 * x * 84, 0, 0), X, (72, 36, 81), W.BLUE if x % 3 == 0 else CROWD, "it had not moved", 446, 1130) for x in range(-8, 9) if np.linalg.norm(P(x * 84, -905 + 0.00016 * (x * 84) ** 2, z)) < 1095]
    for n, (x, d_, h_, k) in enumerate(((130, CROWD, W.BLUE, 2.0), (-250, FIRE, CROWD, 1.65))): p = P(x, 520 - 14 * n, 0); sit(w, p, W.unit(P(1, 0, -0.25)), d_, k, ((1.3, 1.8 if n == 0 else 1.0), (0.9, 0.8)), "he had to put a thing over his eyes" if n == 0 else "his friend had to get on the back"); hh = p + UP * 128 * k; [fill(w, hh + P(math.cos(a) * 25 * k, 4, math.sin(a) * 25 * k), P(math.cos(a), 0, math.sin(a)), UP, (13 * k, 12, 12 * k), W.BLUE, "he had to put a thing over his eyes" if n == 0 else "his friend had to get on the back", 446, 1130) for a in [math.tau * z / 12 for z in range(12)]]
    rod(P(200, 640, -120), P(560, 860, -260), 15, FIRE, "he had to put a thing over his eyes", 46, 4)
    bl = P(760, -330, -480); bd = W.unit(P(-0.8, 0.5, -0.05))                 # they had got some big bellows
    for m in range(7): R = 120 * (1 - 0.03 * m); [fill(w, bl + P(60, -130, 40) + bd * 34 * m + (UP * math.cos(a) + Z * math.sin(a)) * (R + (16 if m % 2 else 0)), UP * math.cos(a) + Z * math.sin(a), bd, (math.tau * R / 12 * 0.93, 14, 30), W.BLUE if m % 2 else CROWD, "they had got some big bellows", 446, 1130) for a in [math.tau * z / 12 for z in range(12)]]
    tube(w, [bl + bd * 260 + P(60, -130, 40), bl + bd * 340 + P(60, -130, 40)], [40, 20], FIRE, "they had got some big bellows", 8, 36); man(w, P(650, -880, -330), UP, W.unit(P(-1, 0, -0.1)), CROWD, 1.7, ((1.2, 1.7), (1.3, 1.5)), 0.6, hat=FIRE, part="they were laughing at him"); [fill(w, P(560 - 60 * m, -150 + 60 * m + 40 * z, -560 + 6 * m), P(0, 0, -1), P(-0.8, 0.6 + 0.3 * z, 0), (11, 10, 58), W.BLUE, "this must be where they keep the wind", 446, 1130) for m in range(4) for z in (-1, 0, 1)]
    for n in range(7):                                                        # there were twelve ladies, and they had all got beards on
        p = P(-560 + 150 * n, -930, -540 - 90 * math.cos((n - 3) * 0.5)); 
        if n == 6: continue
        tube(w, [p, p + UP * 90, p + UP * 180, p + UP * 250], [94, 66, 44, 36], (CROWD, FIRE)[n % 2], "they had all got beards on", 12, 40, lambda t, k, n=n: W.BLUE if k == 0 else (CROWD, FIRE)[n % 2]); hh = p + UP * 296; ball(hh, 44, HORSE, "they had all got beards on", 21, 12); [fill(w, hh + P(z * 20, -34 - 34 * m, -40), P(0.2 * z, 0, -1), UP, (19 - 4 * m, 12, 34), W.BLUE if n % 2 else FIRE, "they had all got beards on", 446, 1130) for z in (-1, 0, 1) for m in range(2)]; [fill(w, hh + P(math.cos(a) * 46, 24, math.sin(a) * 46), P(math.cos(a), 0.3, math.sin(a)), UP, (24, 10, 54), (CROWD, FIRE)[n % 2], "they had all got beards on", 446, 1130) for a in [math.tau * z / 10 for z in range(10)]]
    to = P(-700, -300, -500); man(w, P(-700, -760, -430), UP, W.unit(P(1, 0, 0)), FIRE, 1.6, ((0.9, 2.0), (0.6, 0.4)), 0.3, hat=W.BLUE, part="something hot on a stick"); rod(P(-640, -480, -450), P(-480, 260, -470), 15, HORSE, "something hot on a stick", 48); [fill(w, P(-476 + 14 * math.sin(m * 2), 290 + 52 * m, -472) + X * g * 22 * (1 - 0.2 * m), P(0.3 * g, 0, -1), UP + X * 0.3 * math.sin(m), (48 - 10 * m, 15, 50), W.BLUE if m == 0 else FIRE, "something hot on a stick", 446, 1130) for m in range(4) for g in (-1, 1)]
    tl = P(-690, 160, 0)                                                      # it was full of fireworks
    tube(w, [tl, tl + P(-90, 90, 0), tl + P(-190, 110, 0)], [54, 42, 30], CROWD, "they lit its tail", 9, 40, lambda t, k: W.BLUE if k % 2 else CROWD)
    for n in range(11): a = math.radians(100 + 15 * n); c = tl + P(-190, 110, 0) ; d = P(math.cos(a), math.sin(a), 0.9 * math.sin(n * 2.1)); d = W.unit(d); [fill(w, c + d * (50 + 58 * m), P(-math.sin(a), math.cos(a), 0.2), d, (22 - 2 * m, 14, 50), W.BLUE if m == 4 or (m + n) % 4 == 0 else FIRE, "it was full of fireworks", 446, 1130) for m in range(6) if np.linalg.norm(c + d * (50 + 58 * m)) < 1095]
    for n, (x, y, z) in enumerate(((-560, 760, 330), (330, 930, 330), (-200, 960, -330), (640, 420, 640))): [[fill(w, P(x, y, z) + W.unit(P(math.cos(q), math.sin(q), 0.3 * math.sin(q * 3))) * (40 + 46 * m), Z, P(math.cos(q), math.sin(q), 0), (15, 12, 40), W.BLUE if m == 2 else (FIRE, CROWD)[n % 2], "it was full of fireworks", 446, 1130) for m in range(3) if np.linalg.norm(P(x, y, z) + P(math.cos(q), math.sin(q), 0) * (40 + 46 * m)) < 1095] for q in [math.tau * v / 11 for v in range(11)]]
    for x in range(-12, 13): [fill(w, P(x * 88, -985, z * 88), UP, X, (83, 14, 83), W.BLUE if (x + z * 2) % 5 == 0 else FIRE if (x + z) % 2 else CROWD, "some rich people had got him staying", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 88, -985, z * 88)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "you turned a peg in its head", "he had to put a thing over his eyes", "his friend had to get on the back", "something hot on a stick", "they had got some big bellows", "they had all got beards on", "they were laughing at him", "this must be where they keep the wind")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "riders": eye([-300, 720, -1440], [40, 280, 0], 74),
    "ladies": eye([-40, -520, -1680], [0, -620, 0], 62),
    "peg": eye([1020, 640, -1080], [260, 160, 0], 80),
}
PARTS = {"nucleus": "Biplanes", "membrane": "Dryingweather", "cytoplasm": ("Skyrocket", "streams"), "sky": "Skyrockets"}
FLORA = [
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Saguaro", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.6},
    {"species": "SpiralAloe", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Welwitschia", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Sidewinder", "Time", 3), ("Geococcyx", "Space", 4), ("Orycteropus", "Charge", 4), ("Gazelle", "Mass", 4), ("Myrmecocystus", "Charge", 4))]
HIVES = []
