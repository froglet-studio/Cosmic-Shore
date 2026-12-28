"""They have got the sun on a lot of bits of string.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itisawalkingsticknow"
SEED = 3384
NAME = "He Said That It Could Go Slower Than That"
DESCRIPTION = "The days were no good. The sun came up, and it had a look, and it went straight across and down the other side, and nobody had finished their dinner. And his mum used to hang the washing out and it never got dry. So he said to his brothers, get some rope. And they said, what for. And he said, we are going to catch the sun. And they thought that was very funny. But they did a lot of rope, and they went at night, so that it would not see them, and it was a long way, and they got to the edge. And there was a big hole there, and that is where it lives. So they built a wall and they got down behind it. And they put a loop round the hole. And he said, do not pull until I say. And it got a bit light. And its head came up, and it was very hot, and his brothers all wanted to go home. And he said, not yet. And its shoulders came up. And he said, now. And they pulled, and it went tight, and it was round its neck and it was round both of its arms. And the sun was not used to that. And he jumped over the wall with his gran's jaw bone, and he hit it. And it said, what are you doing, I am the sun. And he said, you are going too fast. And they had a talk about it. And it goes slowly now, and it has got a bit of a limp. And in the evening, if there is some cloud, you can see that nobody ever took the ropes off."
SUBJECT = "Maui snares the sun, Polynesian and Maori story: brothers plait flax ropes and noose the sun at its pit, beaten with the jawbone of his grandmother, long days, Haleakala."
ORIGIN = {
    "maker": "four brothers and a lot of rope",
    "today": "it has only just got light",
    "needs": "to let go of this rope",
}
SUN, ROPE, LADS = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    for n in range(20):                                                       # its head came up, and it was very hot
        a = math.tau * n / 20; e = P(math.cos(a), math.sin(a), 0); s = P(-e[1], e[0], 0); L = (390, 250)[n % 2]
        if e[1] < -0.72: continue
        for m in range(5): t = m / 5; wd = 112 * (1 - t) + 10; p = e * (470 + L * (m + 0.5) / 5 * 1.15) + s * 26 * math.sin(m * 1.2) * (n % 2 * 2 - 1); [fill(w, p + Z * g * 34 * (1 - t), Z * g + e * 0.2, e, (wd, 18, L / 5 * 1.08), W.BLUE if m == 0 else SUN, "I am the sun", 446, 1130) for g in (-1, 1)]
    for i in range(34): a = math.tau * i / 34; e = P(math.cos(a), math.sin(a), 0); fill(w, e * 462, e, Z, (80, 26, 150), W.BLUE if i % 4 == 0 else SUN, "I am the sun", 446, 1130)
    for g in (-1, 1):                                                         # it was round both of its arms
        pts = [P(g * 480, 60, 40), P(g * 700, 40, -40), P(g * 820, 230, -100), P(g * 790, 470, -150)]; tube(w, pts, [92, 78, 66, 56], SUN, "it was round both of its arms", 12, 48, lambda t, k: SUN); hh = pts[-1]; ball(hh + UP * 50, 66, SUN, "it was round both of its arms", 30, 13); [rod(hh + UP * 70 + X * 30 * q, hh + UP * 176 + X * 60 * q, 25, SUN, "it was round both of its arms", 38) for q in (-1.4, -0.5, 0.5, 1.4)]
        ax = W.unit(pts[2] - pts[1]); e1, e2 = W.tangent_pair(ax); [fill(w, (pts[1] + pts[2]) / 2 + ax * 27 * j + (e1 * math.cos(q) + e2 * math.sin(q)) * 100, e1 * math.cos(q) + e2 * math.sin(q), -e1 * math.sin(q) + e2 * math.cos(q), (22, 26, 46), W.BLUE if j == 0 else ROPE, "they put a loop round", 446, 1130) for j in (-1, 0, 1) for q in [math.tau * z / 13 for z in range(13)]]
    for j, (tl, y0) in enumerate(((0.35, -60), (-0.3, 70), (0.05, -190), (0.6, 150))):      # and they pulled, and it went tight
        ax = W.unit(P(tl, 1, 0.12 * j)); e1, e2 = W.tangent_pair(ax); r = math.sqrt(588 ** 2 - y0 ** 2)
        for i in range(44):
            q = math.tau * i / 44; p = ax * y0 + (e1 * math.cos(q) + e2 * math.sin(q)) * r; fill(w, p, p, -e1 * math.sin(q) + e2 * math.cos(q), (34, 26, math.tau * r / 44 * 0.92), W.BLUE if i % 3 == 0 else ROPE, "they put a loop round", 446, 1130)
    lads = [P(-790, -640, -330), P(-430, -850, -560), P(420, -860, -560), P(800, -630, -330), P(-660, -760, 380), P(660, -760, 380)]
    for n, c in enumerate(lads):
        o = W.unit(P(c[0], 0, c[2])); man(w, c, W.unit(UP + o * 0.55), -o, (LADS, ROPE)[n % 2], 1.55, ((1.35, 0.5), (1.2, 0.3)), 0.7, part="nobody had finished their dinner"); h = c + UP * 190 - o * 60; t0 = W.unit(P(c[0], c[1] * 0.62, c[2])) * 612
        L = np.linalg.norm(t0 - h); d = (t0 - h) / L; m = max(2, round(L / 48)); [fill(w, h + d * L * (z + 0.5) / m, W.tangent_pair(d)[0], d, (26, 26, L / m * 0.94), W.BLUE if z % 3 == 0 else ROPE, "they did a lot of rope", 446, 1130) for z in range(m)]
        [fill(w, h - UP * 20 * z + o * (60 + 40 * z), W.tangent_pair(d)[0], o - UP * 0.5, (24, 24, 40), ROPE, "they did a lot of rope", 446, 1130) for z in range(5)]
    mc = P(300, 640, -450); man(w, mc, W.unit(P(-0.45, 1, -0.1)), P(-1, -0.3, 0.2), LADS, 1.75, ((0.6, 1.5), (0.8, 0.9)), 1.0, part="he jumped over the wall"); jb = mc + P(-190, 300, -20); [fill(w, jb + P(-120 * math.sin(q), 90 * math.cos(q) - 60, 0), -Z, P(-math.cos(q), -math.sin(q), 0), (30, 22, 38), W.BLUE, "his gran's jaw bone", 446, 1130) for q in [0.24 * z for z in range(9)] if np.linalg.norm(jb + P(-120 * math.sin(q), 90 * math.cos(q) - 60, 0)) < 1120]
    for h in range(4):                                                        # so they built a wall
        for i in range(40): a = math.tau * (i + 0.5 * (h % 2)) / 40; R = 640; p = P(math.cos(a) * R, -850 + 62 * h, math.sin(a) * R); fill(w, p, P(math.cos(a), 0, math.sin(a)), UP, (math.tau * R / 40 * 0.93, 40 + 14 * math.sin(i * 3 + h), 57), W.BLUE if (i * 3 + h * 5) % 9 == 0 else LADS, "they built a wall", 446, 1130) if not (h == 3 and i % 3 == 0) else None
    for i in range(210): a = i * W.GOLDEN; r = 330 + 560 * math.sqrt((i + 0.5) / 210); p = P(math.cos(a) * r, -930, math.sin(a) * r); fill(w, p, UP + P(0.2 * math.sin(i * 3), 0, 0.2 * math.cos(i * 2)), P(math.cos(i), 0, math.sin(i)), (74, 18, 74), W.BLUE if i % 4 == 0 else LADS if i % 3 else ROPE, "there was a big hole there", 446, 1130) if np.linalg.norm(p) < 1108 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he jumped over the wall", "his gran's jaw bone", "nobody had finished their dinner", "limb", "it was round both of its arms", "I am the sun", "they put a loop round", "they did a lot of rope")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "lads": eye([-60, -460, -1600], [0, -700, 0], 64),
    "jump": eye([760, 640, -1220], [120, 260, 0], 80),
    "side": eye([-1180, 120, -860], [0, -60, 0], 86),
}
PARTS = {"nucleus": "Thismaytakesometime", "membrane": "Palmgrove", "cytoplasm": ("Fishhook", "even"), "sky": "Sunburst"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 5), ("Crab", "Mass", 3))]
HIVES = []
