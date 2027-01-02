"""On your marks. Is there any more of that orange juice?
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "hestoppedforajuiceandhefinishedwhenhewasold"
SEED = 4109
NAME = "It Took Fifty-Four Years and He Got Married on the Way"
DESCRIPTION = "It is a race and there is a little old man in a coat, and he is running, and everybody is cheering. And when he started he was twenty. And it was in Sweden and it was so hot, and he had come from Japan, it took him eighteen days, on a ship and on a train, and he ran up and down the platform at every station. And he had shoes made of cloth. And after a lot of miles there was a family having a party in their garden. And they said, would you like some juice? And he had some. And he sat down, only for a minute. And he went to sleep. And when he woke up it was the next day. And he was ever so embarrassed, and he went home and he did not tell anybody. And they looked for him, the Swedish ones, they looked for fifty years, there was a joke about it, they said that he was still running. And then somebody found him, and he was a teacher. And they said, would you like to finish? And he came back, he was seventy-five, and he ran through the ribbon. And they said the time and it was fifty-four years, and eight months, and six days. And he said, it was a long race, and I have got ten grandchildren."
SUBJECT = "Shizo Kanakuri, Stockholm 1912 marathon, finished in 1967, slowest marathon ever"
ORIGIN = {
    "maker": "the juice, it was orange, it was so nice",
    "today": "huff, puff, slurp, snore, fifty years, huff",
    "needs": "a shorter one, and a jug at every corner",
}
GLASS, RUNNER, CROWD = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # that is the glass, it is as big as a house, the core is the juice, and that is the straw
    PG = "that is the glass of juice and it was so nice"; FY = -800
    for r in range(12):
        y = -430 + 96 * r; R = 560 + 17 * r; k = round(math.tau * R / 112)
        for n in range(k):
            b = math.tau * (n + 0.5 * (r % 2)) / k; e_ = P(math.cos(b), 0, math.sin(b)); q = e_ * R + UP * y
            if e_[2] < -0.42 and 0 < r < 9 and abs(q[0]) < 440: continue
            if 508 < np.linalg.norm(q) < 1085 and ((n + r) % 3 or r in (0, 11)): fill(w, q, e_, UP, (math.tau * R / k * 0.88, 10, 88), W.BLUE if (n + r) % 3 == 1 and r > 6 else GLASS, PG, 446, 1130)
    tube(w, [P(-120, 300, 330), P(20, 560, 200), P(160, 800, 60), P(260, 930, -40), P(400, 960, -120)], [60, 60, 60, 58, 56], RUNNER, "and that is the straw and it is a bendy one", 8, 80, lambda t, k: W.BLUE if int(t * 14) % 3 == 0 else RUNNER, th=12)
    for g in range(16): a = math.tau * g / 16; o = P(-560, 700, -200); fill(w, o + P(math.cos(a), math.sin(a), 0) * 150, P(math.cos(a), math.sin(a), 0.1), P(-math.sin(a), math.cos(a), 0), (40, 30, 54), GLASS, "and that is a bit of orange on the edge", 446, 1130); fill(w, o + P(math.cos(a), math.sin(a), 0) * 92, -Z, P(math.cos(a), math.sin(a), 0), (26, 13, 78), W.BLUE if g % 2 else GLASS, "and that is a bit of orange on the edge", 446, 1130)
    # that is the road, it goes all the way round, there he is when he was twenty, there he is asleep, and there he is now, he is old
    PR = "that is him and he is seventy-five and he has nearly done it"; c = P(-60, FY + 20, -770); f = W.unit(P(0.7, 0, -0.6)); up = W.unit(UP + f * 0.16); man(w, c, up, f, RUNNER, 1.7, ((0.7, 2.7), (0.7, 2.7)), 0.7, part=PR); hd(c + up * 333, 47, f, W.BLUE, W.BLUE, PR, False)
    for m in range(6): fill(w, P(180 + 66 * m, FY + 240 - 14 * math.sin(m), -730 + 34 * m), W.unit(P(0.5, 0, -1)), W.unit(P(1, 0, 0.5)), (30, 11, 66), W.BLUE if m % 2 else GLASS, "that is the ribbon and they kept it for him", 446, 1130)
    for e in (0, 1): [fill(w, P(150 + 420 * e, FY + 50 + 72 * g, -750 + 220 * e), Z, UP, (26, 26, 68), CROWD if g % 2 else W.BLUE, "that is the ribbon and they kept it for him", 446, 1130) for g in range(4)]
    PS = "that is him when he was twenty and he has gone to sleep"; c = P(-560, FY + 70, -560); d = W.unit(P(0.8, 0.04, -0.6)); man(w, c, d, UP, RUNNER, 1.7, ((0.3, 1.9), (0.4, 0.3)), 0.3, part=PS); hd(c + d * 333, 47, W.unit(UP - Z * 0.5), W.BLUE, CROWD, PS, False); [fill(w, c + d * 350 + UP * (90 + 70 * g) + P(30 * g, 0, -10 * g), -Z, W.unit(P(1, 0 if k_ != 1 else 1, 0)), (12, 12, 40 + 6 * g), W.BLUE, "and that is him snoring", 446, 1130) for g in range(3) for k_ in (1,)]
    PF = "that is the family and they only asked him in for a drink"
    for (i, (x, z, k_)) in enumerate(((-760, -200, 1.7), (-780, 20, 1.6), (-730, 230, 1.1))): c = P(x, FY + 14, z); f = W.unit(P(0.8, 0, -0.4)); man(w, c, UP, f, CROWD if i % 2 else GLASS, k_, ((0.9, 1.4), (0.5, 0.6)), 0.0, part=PF); hd(c + UP * k_ * 196, 28 * k_, f, W.BLUE, RUNNER, PF, i != 1)

    for i in range(17):
        a = math.radians(-30 + (150 - (-30)) * i / max(1, 17 - 1)); c = P(math.cos(a) * 850, FY + 10, math.sin(a) * 850); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (CROWD, RUNNER, CROWD)[i % len((CROWD, RUNNER, CROWD))]
        if np.linalg.norm(c) < 1150: man(w, c, UP, f, C, 1.4, ((0.2, 0.3), (0.7, 1.9)), 0.15, part="and those are all the people and they waited fifty-four years"); hd(c + UP * 1.4 * 196, 27 * 1.4, W.unit(f + UP * 0.3), W.BLUE, (CROWD, RUNNER, CROWD)[(i + 1) % len((CROWD, RUNNER, CROWD))], "and those are all the people and they waited fifty-four years", i % 3 == 0)

    floors.lay(w, "bricks", FY - 6, "that is the road and it is twenty-six miles", CROWD, RUNNER)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is him and he is seventy-five and he has nearly done it", "that is him when he was twenty and he has gone to sleep", "that is the glass of juice and it was so nice")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "glass": eye([-60, 200, -1950], [0, 80, 0], 90),
    "runner": eye([100, -300, -1950], [60, -600, -740], 46),
    "asleep": eye([-550, -250, -1900], [-400, -660, -620], 42),
}
PARTS = {"nucleus": "Tumblers", "membrane": "Bunting", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "PassionFlower", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "BirdOfParadise", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Lion", "Mass", 1), ("Macaw", "Time", 3), ("Toucan", "Space", 4), ("ViolinBeetle", "Charge", 4), ("Chameleon", "Charge", 2))]
HIVES = []
