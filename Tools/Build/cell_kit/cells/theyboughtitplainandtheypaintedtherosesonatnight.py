"""Is that paint or is it paper? Do not lean on it to see.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "theyboughtitplainandtheypaintedtherosesonatnight"
SEED = 4144
NAME = "They Had to Do the Same Rose Four Thousand Times"
DESCRIPTION = "It is a room and the walls have got roses on them, and they are still wet, and there is a man up a ladder and he keeps looking at the door. And there was a queen and she wanted some money, and she put a tax on wallpaper, if it had a pattern on it, a penny for a square yard. And if it was plain it was nothing. And so everybody bought it plain. And they put it on the wall, and they shut the curtains. And then somebody came, in the night, with a cut-out of a rose, and some pink. And they went dab, dab, dab, all the way up to the ceiling. And the tax man came, and he said, that is patterned. And they said, no, it is a plain one with some paint on it. And he looked at it for a long time. And there was a stamp on the back of the proper sort, and if you made a pretend stamp, you were in very big trouble, they could hang you for it. And so it was better to do roses. And there was one that was upside down, and it was behind the cupboard. And it was a hundred and twenty-four years before they stopped. And there is a house, and they peeled it, and under the paper there was another one, and another one, and at the bottom there was a rose. And it was only a bit wonky."
SUBJECT = "English wallpaper tax 1712, stencilling plain paper to avoid excise duty"
ORIGIN = {
    "maker": "the lamp, they have turned it down low",
    "today": "dab, dab, sssh, dab, creak, dab dab",
    "needs": "roses for the ceiling as well",
}
WALL, ROSE, NIGHT = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # that is the room, it is round, and the roses are on it, they are as big as a door, and the core is the lamp
    FY = -800; PW = "that is the wall and it was a plain one"; PR = "and those are the roses and they are still wet"; roses = []
    for r in range(5):
        for i in range(11):
            a = math.radians(-22 + 202 * (i + 0.5 * (r % 2)) / 10.5); y = 560 - 250 * r + 20
            if a > math.radians(204) or y < -640: continue
            R = 860 - 0.0 * r; q = P(math.cos(a) * R, y, math.sin(a) * R); roses.append(q)
            if np.linalg.norm(q) > 1040: continue
            n = W.unit(P(-math.cos(a), 0, -math.sin(a))); u = P(-math.sin(a), 0, math.cos(a)); flip = -1 if (r, i) == (2, 7) else 1
            fill(w, q + n * 34, n, UP, (54, 26, 54), W.BLUE, PR, 446, 1130)
            [fill(w, q + n * 26 + (u * math.cos(b) + UP * math.sin(b)) * 62, n, u * math.cos(b) + UP * math.sin(b), (62, 20, 56), ROSE, PR, 446, 1130) for m in range(5) for b in [math.tau * m / 5 + 0.3 * r]]
            [fill(w, q + n * 22 - UP * flip * 112 + u * e * 48, n, W.unit(u * e + UP * flip * 0.5), (34, 16, 76), NIGHT, "and those are the leaves", 446, 1130) for e in (-1, 1)]
    for r in range(15):
        for i in range(34):
            a = math.radians(-24 + 228 * i / 33); y = 640 - 92 * r; R = 900; q = P(math.cos(a) * R, y, math.sin(a) * R)
            if np.linalg.norm(q) > 1098 or i % 2: continue
            fill(w, q, P(-math.cos(a), 0, -math.sin(a)), UP, (R * math.radians(228 / 33) * 1.86, 12, 86), W.BLUE if (i // 2 + r) % 9 == 0 else WALL, PW, 446, 1130)
    # that is the man up the ladder, that is the one with the pink, that is the one at the door, and that is the tax man
    PL = "that is the ladder and that is the man up it"
    for g in range(17): y = FY + 40 + 66 * g; z = 560 - 0 * g; [fill(w, P(e * 60 + 520, y, z - 150 + 9 * g), Z, UP, (20, 20, 62), W.BLUE, PL, 446, 1130) for e in (-1, 1)]; fill(w, P(520, y, z - 150 + 9 * g), Z, X, (18, 18, 96), NIGHT, PL, 446, 1130)
    c = P(520, -330, 340); f = W.unit(P(0.2, 0, 1)); man(w, c, UP, f, NIGHT, 1.7, ((0.9, 2.4), (0.8, 1.2)), 0.2, part=PL); hd(c + UP * 333, 48, f, W.BLUE, WALL, PL, False)
    PS = "that is the one with the pink and she has got it on her nose"; c = P(-300, FY + 14, -690); f = W.unit(P(0.6, 0, -0.6)); [fill(w, c + UP * y + P(math.cos(b), 0, math.sin(b)) * R, W.unit(P(math.cos(b), 0.5, math.sin(b))), UP, (R * 0.72, 12, 92), W.BLUE if n % 4 == 0 else NIGHT, PS, 446, 1130) for (y, R) in ((48, 150), (136, 106)) for n in range(8) for b in [math.tau * n / 8]]; man(w, c + UP * 80, UP, f, NIGHT, 1.7, ((0.8, 1.6), (0.7, 1.2)), 0.0, part=PS); hd(c + UP * 413, 48, f, W.BLUE, WALL, PS, True); [fill(w, c + f * 170 + UP * (190 + 26 * g) + P(math.cos(b), 0, math.sin(b)) * 44, P(math.cos(b), 0, math.sin(b)), UP, (38, 12, 25), ROSE if g else W.BLUE, "that is the pot of pink", 446, 1130) for g in range(3) for n in range(7) for b in [math.tau * n / 7]]
    PT2 = "that is the tax man and he looked at it for a long time"; c = P(280, FY + 14, -750); f = W.unit(P(-0.5, 0, 0.9)); man(w, c, UP, f, ROSE, 1.9, ((0.9, 1.3), (0.8, 1.9)), 0.0, part=PT2); hd(c + UP * 372, 52, f, W.BLUE, WALL, PT2, False); [fill(w, c + UP * 426 + P(math.cos(b), 0, math.sin(b)) * 58, UP, P(-math.sin(b), 0, math.cos(b)), (56, 18, 66), ROSE, PT2, 446, 1130) for n in range(6) for b in [math.tau * n / 6]]; fill(w, c + UP * 448, UP, f, (74, 30, 74), ROSE, PT2, 446, 1130)
    for (i, (x, z)) in enumerate(((-640, -420), (-740, -160), (700, -330))): c = P(x, FY + 14, z); f = W.unit(P(-x, 0, 300)); man(w, c, UP, f, WALL if i % 2 else NIGHT, 1.5, ((0.9, 2.1), (0.5, 0.6)), 0.0, part="and those are the ones with the cut-out"); hd(c + UP * 294, 43, f, W.BLUE, ROSE, "and those are the ones with the cut-out", i == 0); o = c + f * 130 + UP * 250; s_ = np.cross(UP, f); [fill(w, o + s_ * dx + UP * dy, f, UP, (52, 11, 52), W.BLUE, "and those are the ones with the cut-out", 446, 1130) for dx in (-56, 0, 56) for dy in (-56, 0, 56) if dx or dy]

    floors.lay(w, "stones", FY - 6, "that is the floor and there are some drips", NIGHT, ROSE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and those are the roses and they are still wet", "that is the ladder and that is the man up it", "that is the one with the pink and she has got it on her nose")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "room": eye([-60, 160, -1950], [0, 60, 0], 92),
    "roses": eye([-200, 200, -700], [300, 100, 860], 70),
    "tax man": eye([-60, -300, -1950], [0, -600, -720], 48),
}
PARTS = {"nucleus": "Candles", "membrane": "Tracery", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Ginkgo", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fox", "Time", 2), ("Caligo", "Space", 4), ("Comet", "Time", 4), ("Deinopis", "Charge", 4), ("Corgi", "Mass", 4))]
HIVES = []
