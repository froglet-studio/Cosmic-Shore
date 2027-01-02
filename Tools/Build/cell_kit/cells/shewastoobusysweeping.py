"""She has got a sack and she is going down every one of the chimneys.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shewastoobusysweeping"
SEED = 3288
NAME = "They Did Ask Her to Come With Them"
DESCRIPTION = "Three kings knocked on her door, and they had got camels. And they said, we are looking for a baby, do you know the way. And she said, no, but come in and have some soup. And she had the cleanest house in the whole village. And in the morning they said, why do you not come with us. And she looked at the floor. And she said, I have got all this to do. And off they went. And she swept. And about teatime she thought, oh. So she got her basket and she put some cakes in it and a few toys, and she got her broom, and she ran. And she could see the star but she could not see them. And she never caught them up. So now she goes to every house, just in case it is that one. And she comes down the chimney, and she fills up all of the socks, and if you have been bad it is coal. But it is only sugar really, it is black sugar. And before she goes she sweeps your floor. And you have to leave her a glass of wine and a bit of sausage. And she has got soot all over her. And she has got a hole in her shoe."
SUBJECT = "La Befana, the Italian old woman on a broomstick who fills stockings on the eve of Epiphany, sweeping instead of following the three kings, sack of sweets and black sugar coal over the rooftops"
ORIGIN = {
    "maker": "an old lady, who stayed in to do the floor",
    "today": "she has done nine hundred so far",
    "needs": "somebody to say it is that one",
}
NIGHT, SACK, STRAW = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None):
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, e), part, 448.0, 1150.0)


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
    ax = W.unit(P(0.93, 0.30, -0.20)); u = W.unit(np.cross(np.cross(ax, UP), ax)); s = np.cross(ax, u); o = P(0, 610, -60)      # she got her broom and she ran
    for m in range(-10, 14): fill(w, o + ax * 48 * m - u * 10, u, ax, (40, 40, 45), W.BLUE if m % 5 == 0 else STRAW, "she got her broom", 446, 1130)
    for i in range(54):
        a = i * W.GOLDEN; r = math.sqrt((i + 0.5) / 54); v = u * math.cos(a) + s * math.sin(a)
        for m in range(6): fill(w, o - ax * (500 + 62 * m) + v * r * (44 + 32 * m), v + ax * 0.2, -ax + v * r * 0.5, (23, 18, 58), NIGHT if m == 0 else W.BLUE if m == 5 and i % 3 == 0 else STRAW, "and she swept", 446, 1130)
    c = o + u * 20 - ax * 20; f = W.unit(P(0.8, 0, -0.6))
    for m in range(9):                                                        # and she has got soot all over her
        r = 210 - 20 * m; k = max(7, round(math.tau * r / 52)); [fill(w, c - ax * (120 - 13 * m) + (u * math.cos(b) + s * math.sin(b)) * r * P(1, 0.62, 1)[0] * (0.66 if abs(math.cos(b)) > 0.7 else 0.95) + UP * 30 * m, u * math.cos(b) + s * math.sin(b) + UP * 0.3, UP - (u * math.cos(b) + s * math.sin(b)) * 0.4, (48, 18, 38), W.BLUE if (j + m) % 6 == 0 else NIGHT, "she has got soot all over her", 446, 1130) for j, b in enumerate([math.tau * q / k for q in range(k)])]
    h = c + UP * 330 + f * 30; ball(h, (78, 88, 78), W.BLUE, "she could see the star", 28, 14, lambda q: SACK if q[1] > 0.25 or q @ f < -0.2 else W.BLUE)
    [fill(w, h + f * (76 + 22 * m) - UP * (8 + 9 * m * m), UP, f, (28 - 7 * m, 26 - 6 * m, 26), STRAW, "she could see the star", 446, 1130) for m in range(3)]; [fill(w, h + f * 72 + np.cross(UP, f) * 30 * g + UP * 20, f, UP, (15, 15, 13), NIGHT, "she could see the star", 446, 1130) for g in (-1, 1)]; [fill(w, h - UP * (76 + 20 * m) + f * (30 + 12 * m), f, UP, (70 - 12 * m, 24, 24), SACK, "she could see the star", 446, 1130) for m in range(3)]
    tube(w, [c + UP * 230 + f * 40, c + UP * 150 + f * 170, o + ax * 270 + u * 30], [38, 32, 26], NIGHT, "she got her broom", 8, 34); [tube(w, [c + s * 50 * g, c + s * 90 * g + ax * 170 - u * 30, c + s * 90 * g + ax * 190 - u * 200], [44, 36, 30], SACK, "she has got a hole in her shoe", 8, 36, lambda t, k: W.BLUE if k % 2 else SACK) for g in (-1, 1)]; [fill(w, c + s * 90 * g + ax * (190 + 32 * m) - u * 225, u, ax, (50, 34, 34), NIGHT, "she has got a hole in her shoe", 446, 1130) for g in (-1, 1) for m in range(3)]
    for i in range(300):                                                      # and she had got a great big sack
        v = W.fibonacci(300)[i]; q = P(v[0] * (500 + 40 * math.sin(v[1] * 9)), v[1] * 520 - 40, v[2] * 500)
        if v[2] < -0.18 and math.hypot(v[0], v[1]) < 0.86 or v[1] > 0.93 or np.linalg.norm(q) < 452: continue
        fill(w, q, v, W.unit(np.cross(v, UP + X * 0.01)), (80, 22, 80), STRAW if abs(v[1] - 0.2) < 0.05 else W.BLUE if i % 9 == 0 else SACK, "a great big sack", 446, 1130)
    for i in range(40): a = math.tau * i / 40; p = P(math.cos(a) * 470, math.sin(a) * 470 - 30, -170 + 22 * math.sin(a * 7)); fill(w, p, -Z, P(-math.sin(a), math.cos(a), 0), (52, 44, 68), STRAW if i % 2 else W.BLUE, "a great big sack", 446, 1130)
    for n in range(17):                                                       # and she comes down the chimney
        a = n * W.GOLDEN + 0.4; r = 300 + 580 * math.sqrt((n + 0.5) / 17); x, z = math.cos(a) * r, math.sin(a) * r; y = -790 + 0.12 * (r - 300) + 40 * (n % 3); dm = (NIGHT, SACK, STRAW)[n % 3]; e = P(math.cos(n), 0, math.sin(n)); q = P(-e[2], 0, e[0])
        for g in (-1, 1): [fill(w, P(x, y, z) + q * g * (30 + 44 * m) - UP * 40 * m + e * 58 * k, UP * 0.75 + q * g, UP - q * g * 0.8, (55, 18, 56), W.BLUE if m == 0 else dm, "she goes to every house", 446, 1130) for m in range(3) for k in (-1, 0, 1)]
        [fill(w, P(x, y - 130 - 50 * j, z) + q * g * 104 + e * 58 * k, q * g, UP, (54, 18, 46), STRAW if j == 0 and k == 0 else dm, "she goes to every house", 446, 1130) for g in (-1, 1) for k in (-1, 0, 1) for j in range(2)]
        [fill(w, P(x, y + 46 * j + 10, z) + e * 50 + P(math.cos(b), 0, math.sin(b)) * 26, P(math.cos(b), 0, math.sin(b)), UP, (36, 14, 43), W.BLUE if j == 2 else dm, "and she comes down the chimney", 446, 1130) for j in range(3) for b in [math.tau * t / 4 for t in range(4)]]
    for n in range(3): beast(w, P(330 + 210 * n, 170 + 40 * n, 600 - 40 * n), UP, W.unit(P(1, 0, 0.3)), (SACK, STRAW, NIGHT)[n], 0.85, neck=(80, 120), trim=W.BLUE, part="and they had got camels")
    st = P(-700, 600, 330); [fill(w, st + P(math.cos(b), math.sin(b), 0) * (30 + 44 * m), -Z, P(math.cos(b), math.sin(b), 0), ((40 - 10 * m) * (1 if j % 2 == 0 else 0.7), 20, 43), STRAW if m % 2 == 0 else W.BLUE, "she could see the star but she could not see them", 446, 1130) for j, b in enumerate([math.tau * k / 8 for k in range(8)]) for m in range(4 if j % 2 == 0 else 2)]; [fill(w, st + P(60 + 58 * m, 60 + 34 * m, 40), -Z, P(0.86, 0.5, 0), (40 - 4 * m, 14, 52), W.BLUE, "she could see the star but she could not see them", 446, 1130) for m in range(6)]
    for n in range(12): a = -math.pi * (0.1 + 0.8 * n / 11); p = P(math.cos(a) * 640, -470 + 160 * math.sin(a) * 0.4, math.sin(a) * 560); [fill(w, p + P(0, 34 - 30 * m, 0) - (P(-math.sin(a), 0, math.cos(a)) * 22 * max(0, m - 2)), P(math.cos(a), 0, math.sin(a)), UP, (32, 28, 28), (STRAW, W.BLUE, NIGHT, NIGHT)[m] if n % 2 else (W.BLUE, SACK, STRAW, STRAW)[m], "she fills up all of the socks", 446, 1130) for m in range(4)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she could see the star", "she got her broom", "and she swept", "she has got soot all over her", "she has got a hole in her shoe", "she could see the star but she could not see them", "and they had got camels", "she fills up all of the socks", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "her": eye([520, 700, -1080], [0, 560, 0], 84),
    "roofs": eye([-560, -330, -980], [0, -520, 0], 90),
    "camels": eye([900, 420, 720], [300, 200, 300], 88),
}
PARTS = {"nucleus": "Marquees", "membrane": "Gables", "cytoplasm": ("Candle", "even"), "sky": "Soot"}
FLORA = [
    {"species": "QuiverTree", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Saguaro", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Monitor", "Mass", 4), ("Litocranius", "Charge", 4), ("Raccoon", "Time", 2), ("Heloderma", "Space", 4), ("Chameleon", "Time", 3))]
HIVES = []
