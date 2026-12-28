"""It is a fish and look what it has had for its tea.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadthrownitawayonpurpose"
SEED = 3468
NAME = "It Was in the Fish and He Had Only Got Rid of It on Monday"
DESCRIPTION = "He was the luckiest man in the world. He had got an island, and a hundred ships, and whenever he had a war he won it. And he had a friend who was a king too, and he wrote him a letter. And he said, I do not like it. Nobody is that lucky. You want something to go wrong, a little one, or there will be a big one. So think of the thing that you would mind most, and go and throw it away. And he thought about it. And he had got a ring, and it was gold, and it had a big green stone in it. So he went out in a boat, a long way out, with everybody on it. And he took it off, and he threw it in the sea. And he went home and he was very upset. And that was all right then. And five or six days later there was a fisherman. And he had caught a fish, and it was so big and so beautiful that he thought it was wrong to sell it. So he took it to the king. And the king was very pleased and he asked him to stay for his dinner. And they cut it open in the kitchen. And they all came running up the stairs, and they were so happy. And his friend heard about it. And he wrote and he said that he was not his friend any more."
SUBJECT = "The ring of Polycrates, tyrant of Samos, from Herodotus: warned by Pharaoh Amasis of Egypt he throws his emerald signet by Theodorus into the sea, and it comes back in the belly of a fish; Schiller's ballad."
ORIGIN = {
    "maker": "a king, and he had thrown it off a boat",
    "today": "somebody in the kitchen has just screamed",
    "needs": "him to put it back on and say nothing",
}
FISH, PEOPLE, RING = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    B = np.array([820, 540, 450])                                              # it was so big and so beautiful
    rows(P(-40, 0, 0), B, 72, 16, "it was so big and so beautiful", lambda q, m, i: W.BLUE if q[1] < -0.62 or (m + i) % 7 == 0 else PEOPLE if (m * 2 + i * 3) % 13 == 0 else FISH, lambda q: not (q[2] < 0 and math.hypot(q[0] * 820 - 40, q[1] * 540) < 545) and abs(q[0]) < 0.93 and np.linalg.norm(P(-40, 0, 0) + q * B) > 460)
    for i in range(54): a = math.tau * i / 54; [fill(w, P(math.cos(a) * r, math.sin(a) * r, z), P(math.cos(a), math.sin(a), nz), P(-math.sin(a), math.cos(a), 0), (60, 26, r * math.tau / 54 * 0.94), W.BLUE if i % 9 == 0 else RING, "he had got a ring, and it was gold", 446, 1130) for r, z, nz in ((462, -190, 0.2), (512, -240, -0.9), (548, -190, -0.2)) if np.linalg.norm(P(r, 0, z)) > 455]
    st = P(0, 640, -200)                                                      # and it had a big green stone in it
    for h, r in ((0, 150), (1, 176), (2, 130)): k = 14; [fill(w, st + P(math.cos(q) * r, 62 * h - 30, math.sin(q) * r), P(math.cos(q), 0.5 * (h - 0.6), math.sin(q)), UP, (r * math.tau / k * 0.94, 18, 60), W.BLUE if (i + h) % 4 == 0 else PEOPLE if h else RING, "it had a big green stone in it", 446, 1130) for i, q in enumerate([math.tau * z / k for z in range(k)])]
    disc(st + UP * 134, UP, 116, PEOPLE, "it had a big green stone in it", 46, 16, lambda t: W.BLUE if t < 0.3 else PEOPLE); [rod(st + P(math.cos(q) * 176, -60, math.sin(q) * 176), st + P(math.cos(q) * 150, 130, math.sin(q) * 150), 24, RING, "it had a big green stone in it") for q in [math.pi / 4 + math.pi / 2 * z for z in range(4)]]
    tube(w, [P(-740, 0, 0), P(-880, 10, 0), P(-960, 20, 0)], [190, 110, 60], FISH, "it was so big and so beautiful", 16, 50, lambda t, k: W.BLUE if t > 0.9 else FISH); [ball(P(-770, 90, 215 * g), (62, 62, 30), W.BLUE, "it was so big and so beautiful", 20, 14, lambda q: RING if abs(q[2]) > 0.7 else W.BLUE) for g in (-1, 1)]; [fill(w, P(-950 + 14 * abs(v), 20 + 30 * v, 0), P(-1, 0, 0), Z, (24, 20, 90), RING, "it was so big and so beautiful", 446, 1130) for v in (-1, 1)]
    for g in (-1, 1): [fill(w, P(800 + 50 * m, g * (50 + 100 * m) + 0 * v, 30 * v - 60), Z, P(1, 1.3 * g, 0), (100, 14, 116), W.BLUE if m == 2 else FISH, "it was so big and so beautiful", 446, 1130) for m in range(4) for v in (-1, 1) if np.linalg.norm(P(800 + 50 * m, 40 + 74 * m, 0)) < 1080]
    [fill(w, P(-420 + 92 * m, -560 - 40 * math.sin(m * 0.5), 0), Z, P(0.3, -1, 0), (80, 14, 110), W.BLUE if m % 3 == 0 else FISH, "it was so big and so beautiful", 446, 1130) for m in range(3)]; [fill(w, P(260 + 84 * m, 560 - 40 * m, 60), Z, P(0.5, 1, 0), (74, 14, 120 - 20 * m), W.BLUE if m % 2 else FISH, "it was so big and so beautiful", 446, 1130) for m in range(4)]
    ck = P(560, -880, -470); f = W.unit(P(-0.8, 0, -0.5)); man(w, ck, UP, f, PEOPLE, 2.4, ((1.0, 2.3), (1.0, 2.2)), 0.4, part="they cut it open in the kitchen"); [fill(w, ck + UP * (510 + 40 * h) + P(math.cos(q) * (56 + 14 * h), 0, math.sin(q) * (56 + 14 * h)), P(math.cos(q), 0, math.sin(q)), UP, (44, 13, 38), W.BLUE, "they cut it open in the kitchen", 446, 1130) for h in range(2) for q in [math.tau * z / 9 for z in range(9)]]; kn = P(230, -640, -520); [fill(w, kn + P(-52 * m, 18 * m, 0), Z, X, (62 - 8 * m, 12, 50), W.BLUE, "they cut it open in the kitchen", 446, 1130) for m in range(5)]; rod(kn + P(30, -10, 0), kn + P(150, -50, 0), 34, RING, "they cut it open in the kitchen")
    kg = P(-600, -880, -430); man(w, kg, UP, W.unit(P(0.8, 0, -0.5)), FISH, 2.5, ((1.1, 1.0), (1.3, 1.6)), 0.1, part="he was the luckiest man in the world"); [fill(w, kg + UP * 505 + P(math.cos(q) * 52, 14 * (i % 2), math.sin(q) * 52), P(math.cos(q), 0, math.sin(q)), UP, (26, 13, 48 + 22 * (i % 2)), RING, "he was the luckiest man in the world", 446, 1130) for i, q in enumerate([math.tau * z / 10 for z in range(10)])]
    for n in range(4): p = P(-330 + 170 * n, -900, -560 - 60 * (n % 2)); man(w, p, UP, W.unit(P(-0.8, 0.0, -0.3)), PEOPLE if n % 2 else RING, 1.3, ((0.8, 2.2), (0.9, 2.1)), 0.9, hat=W.BLUE, part="they all came running up the stairs")
    for n in range(10): a = math.radians(8 + 18 * n); c = P(math.cos(a) * 960, -640 + 30 * math.sin(n * 2), math.sin(a) * 760); [fill(w, c + P(46 * x * -math.sin(a), 26 * (1 - abs(x) / 2) * -1 + 0, 46 * x * math.cos(a)), UP + P(0, 0, 0.1), P(-math.sin(a), 0.25 * x, math.cos(a)), (60, 22, 44), W.BLUE if x == 0 else RING, "he had got a hundred ships", 446, 1130) for x in (-2, -1, 0, 1, 2) if np.linalg.norm(c) < 1160 / 1.12]; fill(w, c + UP * 74, P(math.cos(a), 0, math.sin(a)), UP, (84, 10, 92), PEOPLE if n % 2 else W.BLUE, "he had got a hundred ships", 446, 1130) if np.linalg.norm(c) < 1035 else None
    for x in range(-12, 13): [fill(w, P(x * 88, -965, z * 88), UP, X, (83, 12, 83), W.BLUE if (x + z * 2) % 5 == 0 else RING if (x + z) % 2 else PEOPLE, "they asked him to stay for his dinner", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 88, -965, z * 88)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it had a big green stone in it", "he had got a ring, and it was gold", "they cut it open in the kitchen", "he was the luckiest man in the world", "they all came running up the stairs")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "fish": eye([-160, 100, -1840], [-60, 0, 0], 68),
    "stone": eye([520, 860, -1300], [0, 260, 0], 74),
    "kitchen": eye([60, -520, -1660], [0, -340, 0], 68),
}
PARTS = {"nucleus": "Koi", "membrane": "Othersideoftheglass", "cytoplasm": ("Fishhook", "even"), "sky": "Seaside"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Crab", "Mass", 3), ("Swift", "Space", 2))]
HIVES = []
