"""It is a lady and she used to do an act with a goose.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "therewasalwaysabitofbarleyleft"
SEED = 3553
NAME = "She Said That Purple Would Do Nicely to Be Buried In"
DESCRIPTION = "Her dad looked after the bears. And then he died, and the bears went to somebody else, and there were three little girls and they had not got anything. So her mum put flowers on their heads, and she put them out in the middle of the racetrack, in front of everybody. And it was the greens who had the bears, and the greens laughed. And the blues said, all right then, we will have you. And she never forgot that. And she went on the stage. And she could not sing, and she could not dance, and she was very funny. And she did a thing where she lay down, and somebody put barley on her, and some geese came and had it off. And it was not a very respectable thing. And then she met a man, and he was going to be the emperor, and it was against the law to marry anybody who had been in a show. So he got them to change the law. And then there was a riot. And the city was on fire, and he had packed, and the boat was ready. And she had not packed. And she said, you go if you want to, there is the sea. And he sat down again."
SUBJECT = "The Empress Theodora, daughter of Acacius the bear keeper of the Greens at the Hippodrome of Constantinople, actress whose act with geese Procopius describes, wife of Justinian; the Nika riot of 532 and royalty is a fine burial shroud."
ORIGIN = {
    "maker": "her mum, who had run out of ideas",
    "today": "the greens are laughing and the blues are thinking about it",
    "needs": "somebody to change the law",
}
LADY, GREEN, GOOSE = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    for r in range(5):                                                        # and it was in the middle of the racetrack
        for j in range(44):
            a = math.tau * (j + 0.5 * (r % 2)) / 44; R = 700 + 66 * r; p = P(math.cos(a) * R, -470 + 84 * r + 40 * math.sin(a), math.sin(a) * R * 0.98)
            if math.sin(a) < -0.55 or not 480 < np.linalg.norm(p) < 1110: continue
            fill(w, p, P(-math.cos(a) * 0.4, 1, -math.sin(a) * 0.4), P(-math.sin(a), 0, math.cos(a)), (86, 24, 2 * math.pi * R / 44 * 0.92), W.BLUE if j % 11 == 0 else GREEN if (j // 6) % 2 else LADY, "it was in front of everybody", 446, 1130)
            (ball(p + P(0, 62, 0), 27, GREEN if (j // 6) % 2 else LADY, "the greens laughed", 19, 11, lambda q: W.BLUE if q[1] > 0.5 else GREEN if (j // 6) % 2 else LADY) if (j + r) % 2 == 0 and np.linalg.norm(p + UP * 90) < 1120 else None)
    for i in range(22): a = math.radians(-52 + 284 * i / 21); [fill(w, P(math.cos(a) * (520 + 76 * v), math.sin(a) * (520 + 76 * v) + 60, -90 + 30 * v), P(math.cos(a) * 0.5, math.sin(a) * 0.5, -1), P(-math.sin(a), math.cos(a), 0), (68, 30, 128 + 14 * v), W.BLUE if (i + v) % 3 == 0 else GOOSE if v == 0 else LADY, "she had not packed", 446, 1130) for v in (0, 1)]   # her crown goes round the core
    for i in range(9): a = math.radians(18 + 18 * i); q = P(math.cos(a), math.sin(a), 0); b_ = q * 690 + P(0, 60, -60); tube(w, [b_, b_ + q * 70, b_ + q * 150], [40, 54, 10], GOOSE, "she had not packed", 8, 40, lambda t, k: W.BLUE if t > 0.75 else GOOSE); ball(q * (875 if i % 2 else 915) + P(0, 60, -60), 28, LADY, "she had not packed", 17, 12, lambda q_: W.BLUE if q_[2] < -0.6 else LADY)
    for e in (-1, 1): [[ball(P(e * (560 + 56 * j), -150 - 62 * m, -250 + 20 * j), 23, W.BLUE if (m + j) % 2 else GOOSE, "she had not packed", 16, 11) for m in range(5 + j % 2)] for j in range(3)]
    ly = P(-250, -600, -520)                                                  # and somebody put barley on her, and she lay down
    tube(w, [ly + P(-230, 0, 0), ly + P(-60, 24, 0), ly + P(150, 14, 0), ly + P(330, -10, -10), ly + P(470, -20, -10)], [66, 88, 80, 58, 40], LADY, "she lay down", 13, 48, lambda t, k: W.BLUE if (k + int(t * 16)) % 7 == 0 else LADY); hd(ly + P(-330, 40, -10), 88, P(-0.1, 0.35, -1), LADY, GOOSE, "she lay down"); tube(w, [ly + P(-200, 40, -60), ly + P(-250, 150, -90), ly + P(-330, 200, -60)], [30, 27, 20], LADY, "she lay down", 7, 36, lambda t, k: W.BLUE if t > 0.85 else LADY)
    for n in range(30): p = ly + P(-150 + 580 * ((n * 0.618) % 1), 112 + 10 * (n % 3) - 60 * ((n * 0.618) % 1), -60 + 110 * ((n * 0.7549) % 1)); fill(w, p, P(0.3 * math.sin(n), 1, 0), P(math.cos(n), 0, math.sin(n)), (15, 13, 36), W.BLUE if n % 2 else GOOSE, "somebody put barley on her", 446, 1130)
    for n, (x, z, g) in enumerate(((-60, -640, 1), (190, -560, -1), (420, -500, -1), (640, -420, -1), (-690, -470, 1))):   # and some geese came
        c = P(x, -520 if 0 < n < 3 else -680, z) + P(0, 40 if n == 0 else 0, 0); c = c if n else P(-80, -790, -690)
        ball(c, (104, 66, 60), GOOSE, "some geese came", 32, 13, lambda q: W.BLUE if q[1] > 0.55 else GOOSE); tube(w, [c + P(82 * g, 20, 0), c + P(136 * g, 90, 0), c + P(120 * g, 190, 0), c + P(150 * g, 226, 0)], [36, 27, 24, 32], W.BLUE if n % 2 else GOOSE, "some geese came", 8, 34); tube(w, [c + P(170 * g, 226, 0), c + P(226 * g, 210, 0)], [17, 7], LADY, "some geese came", 6, 26); [fill(w, c + P(-(96 + 30 * j) * g, 16 + 26 * j, 0), P(0, 1, -0.6), X, (52 - 12 * j, 12, 48), W.BLUE if j == 1 else GOOSE, "some geese came", 446, 1130) for j in range(3)]; [rod(c + P(20 * e, -62, 12 * e), c + P(24 * e, -118, 12 * e), 14, LADY, "some geese came", 28) for e in (-1, 1)]
    br = P(750, -640, -160); ball(br, (120, 140, 110), LADY, "her dad looked after the bears", 42, 14, lambda q: W.BLUE if q[2] < -0.5 and abs(q[0]) < 0.35 else LADY); ball(br + P(-20, 190, -30), 82, LADY, "her dad looked after the bears", 32, 13); [ball(br + P(-20 + 66 * e, 262, -20), 27, LADY, "her dad looked after the bears", 18, 12) for e in (-1, 1)]; ball(br + P(-34, 172, -110), (34, 26, 28), W.BLUE, "her dad looked after the bears", 20, 12); [tube(w, [br + P(100 * e, 70, -50), br + P(170 * e, 130, -110), br + P(150 * e, 230, -130)], [36, 33, 26], LADY, "her dad looked after the bears", 8, 40, lambda t, k: W.BLUE if t > 0.88 else LADY) for e in (-1, 1)]
    for x in range(-12, 13): [fill(w, P(x * 92, -850, z * 92), UP, X, (87, 14, 87), W.BLUE if (x + z * 2) % 5 == 0 else GREEN if (x + z) % 2 else GOOSE, "it was in the middle of the racetrack", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 92, -850, z * 92)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "somebody put barley on her", "some geese came", "she lay down", "her dad looked after the bears", "she had not packed", "the greens laughed")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "crown": eye([0, 140, -2050], [0, 20, 0], 78),
    "geese": eye([-420, -260, -1550], [-40, -240, -60], 68),
    "bear": eye([780, -160, -1500], [200, -140, 0], 72),
}
PARTS = {"nucleus": "Crowns", "membrane": "Beads", "cytoplasm": ("Feather", "even"), "sky": "Domes"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Kitten", "Mass", 3), ("Hare", "Time", 2))]
HIVES = []
