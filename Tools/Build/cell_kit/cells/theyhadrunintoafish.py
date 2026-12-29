"""It is a fish and he has made a harp out of its face.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyhadrunintoafish"
SEED = 3446
NAME = "Everybody Had a Go and It Only Worked for Him"
DESCRIPTION = "They were in the boat, and it stopped. And they said, is it a rock. And somebody had a look over the side, and it was a fish. And they had run up on its back, and it was a pike, and it was as big as an island. And somebody hit it with a sword, and the sword broke. So he had a go, and he got it. And they had it for dinner, and a hundred people had some. And he was looking at what was left. And there was the jaw. And he said, you could make something out of that. And they said, no you could not, it is a fish. And he put the teeth in for the pegs, and he got some hair from a horse. And everybody had a go. And the young ones had a go, and the old ones had a go, and it sounded horrible. And there was somebody asleep on the stove, and he woke up and he said, stop it. And then he sat down on a rock and he did it himself. And the squirrels came along the branch. And the bear got up on the fence. And the lady who looks after the wood put her good shoes on. And all of the fish came up to the side and put their chins on it. And he was crying as well, and it ran right down into the sea."
SUBJECT = "Vainamoinen makes the first kantele from the jawbone of a giant pike in the Kalevala: the boat runs aground on the fish's shoulders, strings of the hair of Hiisi's horse, all the animals of the forest come to listen."
ORIGIN = {
    "maker": "an old man with a boat, and a pike, but mostly the pike",
    "today": "everybody else has had a go",
    "needs": "somebody asleep on the stove to change his mind",
}
JAW, BEAST, LAKE = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    lj = [P(-560, -640, -120), P(-690, -330, -90), P(-720, 60, -60), P(-620, 420, -40), P(-330, 690, -30), P(60, 790, -30), P(400, 720, -40), P(660, 560, -60)]      # there was the jaw
    tube(w, lj, [150, 130, 104, 94, 92, 86, 70, 34], JAW, "you could make something out of that", 14, 62, lambda t, k: W.BLUE if k % 8 == 7 else JAW, 10)
    uj = [P(-560, -640, -120), P(-330, -690, -160), P(0, -640, -190), P(330, -520, -190), P(600, -330, -170), P(770, -90, -140)]; tube(w, uj, [150, 130, 112, 94, 72, 34], JAW, "you could make something out of that", 14, 62, lambda t, k: W.BLUE if k % 8 == 7 else JAW, 10)
    def at(L, t): u = t * (len(L) - 1); i = min(len(L) - 2, int(u)); return L[i] + (L[i + 1] - L[i]) * (u - i)
    for n in range(17): t = 0.27 + 0.70 * n / 16; p = at(lj, t); d = W.unit(-p + P(120, -60, 0)); r = 94 - 40 * max(0, t - 0.6); h = 70 if n % 3 == 0 else 40; tube(w, [p + d * r * 0.95, p + d * (r + h * 0.6) + P(-20, 0, -10), p + d * (r + h * 1.1) + P(-34, 0, -10)], [26, 19, 7], BEAST, "he put the teeth in for the pegs", 6, 30, lambda t_, k: W.BLUE if t_ > 0.6 else BEAST) if np.linalg.norm(p + d * (r + h)) > 455 else None
    for n in range(13): t = 0.30 + 0.66 * n / 12; p = at(uj, t); tube(w, [p + UP * 80 + P(0, 0, -20), p + UP * 130 + P(-16, 0, -30), p + UP * 170 + P(-30, 0, -30)], [24, 17, 7], BEAST, "he put the teeth in for the pegs", 6, 30, lambda t_, k: W.BLUE if t_ > 0.6 else BEAST) if np.linalg.norm(p + UP * 150) > 470 else None
    for n in range(9): a = at(lj, 0.34 + 0.60 * n / 8) + P(0, 0, -130); b = at(uj, 0.14 + 0.80 * n / 8) + P(0, 0, -150); a = a * 0.93; b = b * 0.93; L = b - a; k = int(np.linalg.norm(L) / 66); [fill(w, a + L * (i + 0.5) / k + P(0, 0, -330 * math.sin(math.pi * (i + 0.5) / k)), P(0, 0, -1), L, (13, 13, 64), W.BLUE if n % 2 else LAKE, "he got some hair from a horse", 446, 1130) for i in range(k)]
    ey = P(-640, -560, -260); ball(ey, (74, 74, 40), W.BLUE, "it is a fish", 26, 14, lambda q: LAKE if math.hypot(q[0], q[1]) < 0.5 and q[2] < 0 else W.BLUE); [fill(w, P(-830 - 26 * m, -560 + 70 * (m - 1.5) , -60 + 20 * m), P(-0.6, 0, -1), UP, (120, 26, 66), JAW if m % 2 else BEAST, "it is a fish", 446, 1130) for m in range(4) if np.linalg.norm(P(-830 - 26 * m, -560 + 70 * (m - 1.5), -60)) < 1080]
    vn = P(330, -800, -600); ball(vn + UP * -80, (150, 60, 100), LAKE, "he sat down on a rock", 46, 16, lambda q: W.BLUE if q[1] > 0.7 else LAKE); sit(w, vn, W.unit(P(-1, 0, -0.35)), JAW, 2.9, ((1.0, 1.9), (0.9, 1.3)), "he did it himself"); hh = vn + UP * 354; [fill(w, hh + P(-70 - 6 * m, -40 - 50 * m, -34 + 22 * v), P(-1, 0, -0.4), UP, (24 - 2 * m, 13, 52), W.BLUE, "he was crying as well", 446, 1130) for m in range(4) for v in (-1, 0, 1)]
    br = [P(990, 330, -300), P(800, 430, -330), P(560, 500, -360), P(330, 520, -400)] if 0 else [P(1000, 300, -230), P(860, 360, -300), P(720, 330, -360)]; tube(w, br, [44, 34, 18], LAKE, "along the branch", 9, 48, lambda t, k: W.BLUE if k == 2 else LAKE)
    for n in range(3): c = at(br, 0.12 + 0.36 * n) + UP * 74; ball(c, (28, 36, 26), BEAST, "the squirrels came along the branch", 16, 11); ball(c + P(-24, 40, -6), 20, BEAST, "the squirrels came along the branch", 13, 10); tube(w, [c + P(24, -20, 0), c + P(56, 20, 0), c + P(52, 70, 0), c + P(24, 84, 0)], [15, 25, 24, 10], BEAST, "the squirrels came along the branch", 6, 26, lambda t, k: W.BLUE if t > 0.7 else BEAST)
    for n in range(6): c = P(-330 + 84 * n, -930, -700 + 14 * n) if 0 else P(720 + 50 * n, -760, -40 + 90 * n); rod(c, c + UP * 230, 28, LAKE, "the bear got up on the fence", 50) if np.linalg.norm(c) < 1080 else None; [fill(w, c + UP * (90 + 100 * v) + P(25, 0, 45), P(-1, 0, 0.5), P(0.5, 0, 0.9), (28, 18, 88), W.BLUE if v else LAKE, "the bear got up on the fence", 446, 1130) for v in (0, 1)] if np.linalg.norm(c) < 1040 else None
    bb = P(800, -430, 130); ball(bb, (120, 140, 120), BEAST, "the bear got up on the fence", 46, 15); ball(bb + P(-60, 180, -60), 82, BEAST, "the bear got up on the fence", 32, 13, lambda q: W.BLUE if q[0] < -0.6 and q[1] < 0 else BEAST); [ball(bb + P(-40 + 40 * g, 256, -50 + 50 * g), 26, BEAST, "the bear got up on the fence", 15, 11) for g in (-1, 1)]; [tube(w, [bb + P(-90, 40, -90 + 130 * g), bb + P(-150, -60, -110 + 120 * g)], [40, 34], BEAST, "the bear got up on the fence", 8, 36) for g in (0, 1)]
    for x in range(-13, 14):                                                  # and all of the fish came up to the side
        for z in range(-12, 13): h_ = math.sin(x * 0.5 - z * 0.6) + 0.4 * math.sin(z * 1.2 + x * 0.3); p = P(x * 84, -960 + 26 * h_, z * 84); fill(w, p, UP + P(-0.18 * math.cos(x * 0.5 - z * 0.6), 0, 0.2 * math.cos(x * 0.5 - z * 0.6)), X, (81, 18, 81), W.BLUE if h_ > 1.05 else LAKE, "it ran right down into the sea", 446, 1130) if np.linalg.norm(p) < 1110 else None
    for n in range(9): c = P(-420 + 88 * n, -880 + 8 * (n % 2), -560 - 40 * math.sin(n * 0.7)); (tube(w, [c + P(0, -30, -30), c + P(0, 40, 0), c + P(0, 92, 30)], [30, 34, 14], BEAST, "all of the fish came up to the side", 8, 32, lambda t, k: W.BLUE if k == 0 else BEAST), [ball(c + P(24 * g, 48, -20), 11, W.BLUE, "all of the fish came up to the side", 10, 9) for g in (-1, 1)]) if np.linalg.norm(c) < 1080 and n < 7 else None
    for n in range(9): a = math.radians(30 + 16 * n); c = P(math.cos(a) * 860, -760, math.sin(a) * 800); hgt = 4 + (n * 3) % 4; [[fill(w, c + UP * (70 * h) + P(math.cos(q), 0, math.sin(q)) * (120 - 100 * h / hgt), P(math.cos(q), 0.7, math.sin(q)), UP - P(math.cos(q), 0, math.sin(q)) * 0.4, (72 * (1 - 0.7 * h / hgt), 16, 82), W.BLUE if h == hgt - 1 else LAKE, "the lady who looks after the wood", 446, 1130) for q in [math.tau * z / 7 for z in range(7)]] for h in range(hgt) if np.linalg.norm(c + UP * 70 * h) < 1050]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he did it himself", "he was crying as well", "it is a fish", "he got some hair from a horse", "he put the teeth in for the pegs", "the squirrels came along the branch", "the bear got up on the fence", "all of the fish came up to the side", "he sat down on a rock")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "player": eye([260, -460, -1640], [100, -420, 0], 64),
    "bear": eye([1060, -60, -1100], [220, -100, 0], 82),
    "jaw": eye([-1040, 360, -1060], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Lowerthanthat", "membrane": "Thatoneplease", "cytoplasm": ("Fishbone", "streams"), "sky": "Thatisabigone"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 3), ("Crab", "Mass", 3))]
HIVES = []
