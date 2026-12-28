"""Do not let go of the tail until I am behind the van.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "heswungthefishroundandroundandletgo"
SEED = 4123
NAME = "It Used to Be a Real One but It Fell to Bits"
DESCRIPTION = "It is a fish and it is as big as a boy, and it is flying, and it has got a rope on its tail. And there is a town by the sea and they catch them there, and they are so heavy, and they have to throw them from the boat up onto the lorry. And if you wanted a job, the man said, throw that. And so everybody practised. And now it is a party. And you hold the rope, and you go round, and round, and round, and you go red, and then you let go. And it is best if you know which way you are pointing. And there was a man who was in the Olympics, he did the hammer, and he came, and he had a go, and he threw it further than anybody ever did. And that was a long time ago and nobody has beaten it. And one time it went into the people and it sat down next to somebody. And it was a real fish, and it had been in the freezer, and after ten throws the end came off. And so now it is a rubber one until the last bit. And a pelican goes every year. And he sits on the lamp. And he is hoping."
SUBJECT = "Tunarama tuna tossing, Port Lincoln South Australia, record by a hammer thrower"
ORIGIN = {
    "maker": "the fish, it is rubber now, it does not mind",
    "today": "round, and round, and round, HUP, thud",
    "needs": "a real one, says the pelican",
}
TUNA, SEA, TOWN = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # that is the fish, it is bent right round because of the swinging, the core is in the bend, and that is the rope
    PF = "that is the fish and it is as big as a boy"; FY = -800; pts = []; rad = []
    for i in range(23): t = i / 22; a = math.radians(-24 + 236 * t); pts.append(P(math.cos(a) * 780, math.sin(a) * 780 + 50, -30)); rad.append(26 + 178 * math.sin(math.pi * min(1, t * 0.98 + 0.02)) ** 0.8)
    for i in range(22):
        d = W.unit(pts[i + 1] - pts[i]); o = (pts[i] + pts[i + 1]) / 2; n1 = W.unit(P(o[0], o[1] - 50, 0)); R = (rad[i] + rad[i + 1]) / 2; k = max(5, round(math.tau * R / 84))
        for n in range(k):
            b = math.tau * n / k; e_ = n1 * math.cos(b) + Z * math.sin(b); q = o + e_ * P(1, 1, 1) * R * (1 if abs(math.cos(b)) > 0.5 else 0.86)
            fill(w, q, e_, d, (math.tau * R / k * 0.86, 13, 132 * (780 + R * math.cos(b)) / 780), W.BLUE if math.cos(b) < -0.45 else SEA if math.cos(b) > 0.86 and i % 2 else TUNA, PF, 446, 1130) if 508 < np.linalg.norm(q) < 1095 else None
    h = pts[20]; [fill(w, pts[20] + W.unit(P(pts[20][0], pts[20][1] - 50, 0)) * 46 + P(0, 0, -128), -Z, X, (62, 14, 62), W.BLUE, "that is its eye and it is a bit surprised", 446, 1130)]; fill(w, pts[20] + W.unit(P(pts[20][0], pts[20][1] - 50, 0)) * 46 + P(0, 0, -148), -Z, X, (26, 14, 26), TOWN, "that is its eye and it is a bit surprised", 446, 1130)
    for i in range(4, 19, 2): n1 = W.unit(P(pts[i][0], pts[i][1] - 50, 0)); q = pts[i] + n1 * (rad[i] + 44); fill(w, q, Z, n1, (40, 14, 70 if i in (10, 12) else 44), W.BLUE if i % 4 == 0 else TUNA, "and those are its fins and they are yellow", 446, 1130) if np.linalg.norm(q) < 1090 else None
    d0 = W.unit(pts[0] - pts[1]); n0 = W.unit(P(pts[0][0], pts[0][1] - 50, 0)); [fill(w, pts[0] + d0 * (30 + 50 * g) + n0 * e * (46 + 58 * g), Z, W.unit(d0 + n0 * e * 1.1), (60 - 8 * g, 16, 76), W.BLUE if g == 2 else TUNA, "and that is its tail and that is the bit you hold", 446, 1130) for e in (-1, 1) for g in range(3)]
    # that is the man, he has let go, he does the hammer, and that is the pelican, he is hoping
    PM = "that is the man and he did the hammer in the Olympics"; c = P(330, FY + 14, -690); f = W.unit(P(0.6, 0, -0.75)); up = W.unit(UP - P(0.8, 0, 0) * 0.24); man(w, c, up, f, SEA, 2.0, ((0.9, 1.9), (0.9, 2.1)), 0.7, part=PM); hd(c + up * 392, 54, W.unit(f + UP * 0.3), W.BLUE, TOWN, PM, False); [fill(w, c + UP * 330 + f * 120 + P(48 * g, 34 * g - 3 * g * g, 8 * g), -Z, W.unit(P(1, 0.6, 0)), (14, 14, 52), W.BLUE if g % 2 else TOWN, "and that is the rope and he has let go of it", 446, 1130) for g in range(6) if np.linalg.norm(c + UP * 330 + f * 120 + P(48 * g, 34 * g, 8 * g)) < 1100]
    PP = "that is the pelican and he is hoping"; c = P(-420, FY + 14, -620); [fill(w, c + UP * (40 + 76 * g), Z, UP, (26, 26, 72), W.BLUE if g % 2 else TOWN, PP, 446, 1130) for g in range(4)]; fill(w, c + UP * 330, UP, X, (92, 26, 92), TOWN, PP, 446, 1130); o = c + UP * 440; ball(o, P(92, 72, 66), W.BLUE, PP, 28, 13); tube(w, [o + P(60, 40, 0), o + P(96, 110, 0), o + P(84, 176, 0)], [28, 25, 25], TOWN, PP, 6, 44, lambda t, k: TOWN, th=11); ball(o + P(92, 212, 0), P(40, 36, 34), TOWN, PP, 17, 12); [fill(w, o + P(152 + 58 * g, 196 - 10 * g, 0), W.unit(P(0.1, 1, 0)), X, (36 - 10 * g, 14, 56), TUNA, PP, 446, 1130) for g in range(3)]; [fill(w, o + P(160 + 40 * g, 158 + 6 * g, 0), Z, X, (44 - 12 * g, 30, 40), W.BLUE, PP, 446, 1130) for g in range(2)]
    PC = "and that is the one it sat down next to"; c = P(-110, FY + 60, -690); f = W.unit(P(-0.3, 0, -1)); sit(w, c, f, TOWN, 1.9, ((0.8, 2.2), (0.6, 0.8)), PC); hd(c + UP * 232, 51, f, W.BLUE, SEA, PC, True); ball(c + P(170, 40, 10), P(84, 34, 34), TUNA, PC, 22, 12); [fill(w, c + P(276, 40 + e * 26, 10), Z, W.unit(P(1, e, 0)), (22, 13, 44), TUNA, PC, 446, 1130) for e in (-1, 1)]

    for i in range(15):
        a = math.radians(-10 + (166 - (-10)) * i / max(1, 15 - 1)); c = P(math.cos(a) * 850, FY + 10, math.sin(a) * 850); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (TOWN, SEA, TOWN)[i % len((TOWN, SEA, TOWN))]
        if np.linalg.norm(c) < 1150: man(w, c, UP, f, C, 1.35, ((0.6, 2.9), (0.6, 2.8)), 0.15, part="and those are all the people and they have ducked"); hd(c + UP * 1.35 * 196, 27 * 1.35, W.unit(f + UP * 0.3), W.BLUE, (TOWN, SEA, TOWN)[(i + 1) % len((TOWN, SEA, TOWN))], "and those are all the people and they have ducked", i % 3 == 0)

    for i in range(23):
        for j_ in range(23):
            x, z = (i - 11) * 90, (j_ - 11) * 90; q = P(x, FY - 6, z); r_ = math.hypot(x, z)
            if np.linalg.norm(q) < 1102: fill(w, q, UP, Z, (85, 13, 85), W.BLUE if abs(z - 160 - 40 * math.sin(x / 110)) < 45 else SEA if z > 160 + 40 * math.sin(x / 110) else TOWN if (i + j_) % 5 else SEA, "that is the beach and that is the sea", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the pelican and he is hoping", "that is the man and he did the hammer in the Olympics", "and that is the one it sat down next to")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "fish": eye([-60, 160, -1950], [0, 90, 0], 92),
    "thrower": eye([200, -260, -1950], [200, -560, -720], 48),
    "pelican": eye([-500, -150, -1850], [-380, -390, -600], 40),
}
PARTS = {"nucleus": "Waterwheel", "membrane": "Buoys", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Swift", "Space", 2))]
HIVES = []
