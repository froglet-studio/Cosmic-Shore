"""It is a sheep and it is red and it is off home with the money.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyhadusedthemformarbles"
SEED = 3486
NAME = "They Had a Hundred of Them and Now They Have Got the One"
DESCRIPTION = "They had been all over the place, and everything had gone wrong, and his teacher had told him that it was all for the best. And they got in a boat with no oars, and it went down a river, and the river went in under a mountain. And they came out, and there was a town. And there were some children, and they were playing, and they were playing with rubies. And the teacher called them in, and they just left them there on the floor. So he picked them up, and he took them back. And everybody laughed. And they had their dinner in the pub, and they had four soups and a big bird. And they tried to pay with the gold. And the man said, oh, that is only off the road. And the king was nice, and nobody was in prison, and there was not even a prison. And they could have stopped there. And they stopped for a month. And then he thought, if we go home we will be richer than anybody. So the king said, well, it is your funeral, and he gave them a hundred sheep. And they were red, and they could go up a mountain, and they had all got jewels on their backs. And two went in a bog. And some fell off a cliff. And they got to the sea, and there were two."
SUBJECT = "Candide by Voltaire, 1759: Candide and Cacambo leave Eldorado with a hundred red sheep laden with gold, emeralds and diamonds, nearly all lost on the way to Surinam; Doctor Pangloss, the best of all possible worlds."
ORIGIN = {
    "maker": "the king of Eldorado, and he thinks they are mad",
    "today": "there were a hundred of them when it set off",
    "needs": "somebody to stop it eating the map",
}
SHEEP, GOLD, MEN = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    B = np.array([610, 520, 520]); C = P(0, 0, 0)                              # and they were red
    rows(C, B, 82, 14, "they were red", lambda q, m, i: W.BLUE if (m * 3 + i * 5) % 13 == 0 else SHEEP, lambda q: not (q[2] < 0 and math.hypot(q[0] * 610, q[1] * 520) < 440) and np.linalg.norm(q * B) > 462 and q[1] < 0.8)
    for n in range(64):                                                       # wool
        y = 1 - 2 * (n + 0.5) / 64; a = n * W.GOLDEN; q = P(math.cos(a) * math.sqrt(1 - y * y), y, math.sin(a) * math.sqrt(1 - y * y)); c = q * (B + 46)
        if (q[2] < 0 and math.hypot(c[0], c[1]) < 520) or abs(q[1]) > 0.86: continue
        ball(c, 92, SHEEP, "they were red", 44, 13, lambda e, n=n: W.BLUE if e[1] > 0.7 else SHEEP, lambda e, q=q: e @ q > -0.2)
    for i in range(23): a = math.tau * i / 23; ball(P(math.cos(a) * 500, math.sin(a) * 490, -390), 62, W.BLUE if i % 2 else SHEEP, "they were red", 32, 12, None, lambda e: e[2] < 0.4)
    hd = P(700, 420, -160); tube(w, [P(500, 300, -60), P(620, 380, -110)], [190, 150], SHEEP, "it was off home with the money", 15, 54); tube(w, [hd + P(-30, 70, 10), hd + P(60, 10, -50), hd + P(150, -90, -100), hd + P(180, -140, -116)], [120, 116, 80, 66], MEN, "it was off home with the money", 13, 46, lambda t, k: W.BLUE if t > 0.84 else MEN); [ball(hd + P(-50 + 60 * math.cos(q), 130, 10 + 60 * math.sin(q)), 52, SHEEP, "it was off home with the money", 27, 12) for q in (0, 1.57, 3.14, 4.71)]
    s_ = W.unit(P(0.5, 0, 0.87)); [ball(hd + P(70, 40, -56) + s_ * 104 * g, 28, W.BLUE, "it was off home with the money", 15, 13, lambda e, g=g: GOLD if e @ (s_ * g) > 0.7 else W.BLUE) for g in (-1, 1)]; [tube(w, [hd + s_ * 100 * g + UP * 50, hd + s_ * 180 * g + UP * 20, hd + s_ * 230 * g - UP * 40], [22, 30, 14], MEN, "it was off home with the money", 6, 38) for g in (-1, 1)]
    for x, z in ((-330, -230), (330, -230), (-330, 230), (330, 230)): tube(w, [P(x, -470, z), P(x * 1.04, -640, z), P(x * 1.04, -800, z)], [66, 52, 48], MEN, "they could go up a mountain", 9, 50, lambda t, k: W.BLUE if t > 0.8 else MEN); fill(w, P(x * 1.04, -850, z - 14), UP, Z, (100, 36, 120), W.BLUE, "they could go up a mountain", 446, 1130)
    [fill(w, P(math.cos(q) * 560 * 0.98, math.sin(q) * 560 + 20, z), P(math.cos(q), math.sin(q), 0), P(-math.sin(q), math.cos(q), 0), (56, 18, 76), W.BLUE if i % 4 == 0 else GOLD, "they had all got jewels on their backs", 446, 1130) for z in (30, 190) for i, q in enumerate([math.pi * z_ / 20 for z_ in range(21)])]
    for g in (-1, 1):                                                         # packs
        c = P(330 * g, 650, 90); [fill(w, c + P(74 * x, 74 * y, 74 * z), n, u, (70, 20, 70), W.BLUE if (x + y + z) % 3 == 0 else MEN, "they had all got jewels on their backs", 446, 1130) for x in (-1, 0, 1) for y in (-1, 0) for z in (-1, 0, 1) for n, u in ([(P(0, 0, -1), X)] if z == -1 else [(P(0, 0, 1), X)] if z == 1 else [(P(x, 0, 0), Z)] if x else [])]; [ball(c + P(130 * math.cos(q) * r, 40 + 90 * (1 - r), 130 * math.sin(q) * r), 46, GOLD if i % 3 else W.BLUE, "they had all got jewels on their backs", 25, 12) for r in (0.35, 0.9) for i, q in enumerate([math.tau * z / (4 if r < 0.5 else 8) for z in range(4 if r < 0.5 else 8)])]
    def gem(c, k, d, part): [fill(w, c + P(math.cos(q) * 30 * k, 18 * k * g, math.sin(q) * 30 * k), P(math.cos(q), 0.8 * g, math.sin(q)), P(-math.cos(q) * 0.8 * g, 1, -math.sin(q) * 0.8 * g), (30 * k, 11, 44 * k), W.BLUE if i == 0 else d, part, 446, 1130) for g in (-1, 1) for i, q in enumerate([math.tau * z / 6 for z in range(6)])]
    for n in range(24): a = n * W.GOLDEN; r = 240 + 560 * math.sqrt(n / 24); c = P(math.cos(a) * r, -905, math.sin(a) * r); gem(c, 1.0 + 0.6 * ((n * 0.7549) % 1), (GOLD, MEN, GOLD)[n % 3], "they just left them there on the floor") if np.linalg.norm(c) < 1080 else None
    def lamb(c, u, f, k, part): s2 = W.unit(np.cross(u, f)); ball(c, 62 * k, SHEEP, part, 30, 12, lambda e: W.BLUE if e @ u > 0.75 else SHEEP); ball(c + (f * 70 + u * 34) * k, 31 * k, MEN, part, 19, 11); [rod(c + (f * 34 * a - u * 48 + s2 * 26 * b) * k, c + (f * 36 * a - u * 104 + s2 * 28 * b) * k, 15 * k, MEN, part) for a in (-1, 1) for b in (-1, 1)]; fill(w, c + u * 74 * k, u, f, (60 * k, 28, 50 * k), GOLD, part, 446, 1130)
    [fill(w, P(-900 + 40 * v, -240 - 84 * h, 40 + 84 * z), P(1, 0.1, 0), UP, (78, 26, 80), W.BLUE if (h + z) % 4 == 0 else MEN, "some fell off a cliff", 446, 1130) for v in (0,) for h in range(7) for z in range(-3, 4) if np.linalg.norm(P(-900, -240 - 84 * h, 40 + 84 * z)) < 1090]
    lamb(P(-900, -90, -60), UP, W.unit(P(0.5, 0, -0.8)), 1.1, "some fell off a cliff"); lamb(P(-760, -250, -330), W.unit(P(0.7, -0.5, -0.2)), W.unit(P(0.2, -0.8, -0.5)), 1.1, "some fell off a cliff"); lamb(P(-680, -520, -440), W.unit(P(-0.3, -1, 0)), W.unit(P(1, -0.3, -0.3)), 1.1, "some fell off a cliff")
    cn = P(690, -880, -350); man(w, cn, UP, W.unit(P(-0.6, 0, -0.8)), MEN, 1.8, ((1.1, 1.0), (1.0, 2.1)), 0.4, hat=GOLD, part="his teacher had told him that it was all for the best"); man(w, P(470, -890, -560), UP, W.unit(P(0.5, 0, -0.8)), GOLD, 1.6, ((0.9, 1.0), (1.2, 1.3)), 0.4, hat=MEN, part="his teacher had told him that it was all for the best")
    for x in range(-12, 13): [fill(w, P(x * 88, -985, z * 88), UP, X, (83, 11, 83), W.BLUE if (x + z * 2) % 5 == 0 else GOLD if (x + z) % 2 else SHEEP, "that is only off the road", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 88, -985, z * 88)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was off home with the money", "they had all got jewels on their backs", "some fell off a cliff", "they just left them there on the floor", "his teacher had told him that it was all for the best")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "sheep": eye([160, 120, -1920], [40, 0, 0], 72),
    "cliff": eye([-1080, -260, -1280], [-240, -120, 0], 72),
    "packs": eye([520, 1040, -1180], [40, 260, 0], 74),
}
PARTS = {"nucleus": "Crowns", "membrane": "Palmgrove", "cytoplasm": ("Coin", "even"), "sky": "Sierra"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Bee", "Mass", 3), ("Swift", "Space", 3))]
HIVES = []
