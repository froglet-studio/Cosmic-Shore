"""It is in here somewhere. No, that is a sandwich.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "hekeptitallinhishatanditfelloverinthewind"
SEED = 4031
NAME = "He Did Not Have a Desk and So He Had a Tall Hat"
DESCRIPTION = "It is a hat and it is as tall as a chimney, and it is full of paper. And he was a lawyer, that was before, and he did not have a bag. And he was tall already and he wore a tall hat as well. And when he got a letter he put it in his hat. And when he had a good idea he wrote it on a bit of paper and he put it in his hat. And there was a bank book in it and his handkerchief. And when somebody asked him a question he took off his hat and he looked in it. And some boys put a string across the path, up high, so that it would only get the hat. And it all came down, all the letters, all over the road, and he bent down to get them and they all jumped on his back. And he laughed. And he bought a new hat once, and he forgot that there was a letter in the old one, and he had to write and say sorry."
SUBJECT = "Abraham Lincoln keeps his letters in his stovepipe hat, office in his hat"
ORIGIN = {
    "maker": "two boys, they have got a piece of string",
    "today": "mind the letters, he said, never mind my knee",
    "needs": "a desk, he has been asked, he says no thank you",
}
HAT, PAPER, COAT = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # that is the hat, it is as tall as a chimney, and he has taken it off, and the core is in it, it is all letters
    PH = "it was as tall as a chimney and it was full of paper"; FY = -800; ax = W.unit(P(0.34, 0.62, -0.70)); a_, b_ = W.tangent_pair(ax)
    for m in range(13):
        t = -640 + 88 * m; r = 520 + 16 * abs(m - 6) / 3; k = round(math.tau * r / 86)
        for n in range(k):
            b = math.tau * (n + 0.5 * (m % 2)) / k; d = a_ * math.cos(b) + b_ * math.sin(b); q = ax * t + d * r
            if t > 240: continue
            fill(w, q, d, ax, (math.tau * r / k * 0.9, 14, 83), W.BLUE if m == 9 or (m == 8 and n % 2) else COAT if m == 8 else HAT, PH, 446, 1130) if 500 < np.linalg.norm(q) < 1085 else None
    for g in range(4): r = 560 + 86 * g; k = round(math.tau * r / 88); [fill(w, q, W.unit(ax + d * 0.25 * (g - 1) * math.cos(2 * b)), d, (math.tau * r / k * 0.9, 15, 82), W.BLUE if g == 3 and n % 3 == 0 else HAT, PH, 446, 1130) for n in range(k) for b in [math.tau * (n + 0.5 * (g % 2)) / k] for d in [a_ * math.cos(b) + b_ * math.sin(b)] for q in [ax * (240 + 60 * (g / 3) ** 2 * abs(math.cos(b))) + d * r] if 500 < np.linalg.norm(q) < 1085 and q[1] > FY + 30]
    for r in range(5): R = 60 + 92 * r; k = max(5, round(math.tau * R / 86)); [fill(w, q, ax, d, (math.tau * R / k * 0.9, 14, 86), W.BLUE if (n + r) % 7 == 0 else HAT, PH, 446, 1130) for n in range(k) for b in [math.tau * n / k] for d in [a_ * math.cos(b) + b_ * math.sin(b)] for q in [ax * -690 + d * R] if np.linalg.norm(q) < 1085]
    # and those are the letters, they are all coming out, and that is his hankie, and that is a sandwich
    PL = "when he had a good idea he put it in his hat"
    for i in range(130):
        b = i * W.GOLDEN; r = 120 + 420 * math.sqrt((i * 0.7549) % 1); t = 470 + 460 * ((i * 0.5698) % 1); q = ax * t * (0.8 + 0.3 * r / 540) + (a_ * math.cos(b) + b_ * math.sin(b)) * r - UP * (r * 0.5 + 0.0009 * t * t * 0.5); n_ = W.unit(P(math.sin(1.7 * i), 0.8, math.cos(2.3 * i) - 0.6)); tt = W.unit(np.cross(n_, P(math.cos(i), 0.2, math.sin(i))))
        if 520 < np.linalg.norm(q) < 1085 and math.hypot(q[0], q[1]) > 330: fill(w, q, n_, tt, (62, 11, 92), W.BLUE if i % 4 == 0 else PAPER, PL, 446, 1130)
    # that is him, he is ever so tall, and he is bending down, and those are the boys, they have got a bit of string
    PM = "he bent down to get them and they all jumped on his back"; c = P(250, FY + 14, -690); f = W.unit(P(-0.85, 0, -0.35)); man(w, c, W.unit(UP * 0.72 + f * 0.70), f, COAT, 2.05, ((0.8, -0.5), (0.9, -0.3)), 0.2, part=PM); h = c + W.unit(UP * 0.72 + f * 0.70) * 402; hd(h, 54, W.unit(f - UP * 0.5), W.BLUE, HAT, PM, False); [fill(w, h + f * (26 - 20 * g) - UP * 58, W.unit(f - UP), UP, (36, 24, 34), HAT, PM, 446, 1130) for g in range(2)]
    bk = c + W.unit(UP * 0.72 + f * 0.70) * 230 - f * 70 + UP * 40; [(man(w, bk + UP * (90 * g) + P(30 * g, 0, 20 * g), W.unit(UP + f * 0.3), f, (PAPER, HAT)[g], 1.0, ((0.9, 1.6), (0.9, 1.9)), 0.5, part=PM), hd(bk + UP * (90 * g + 192) + P(30 * g, 0, 20 * g) + f * 50, 32, f, W.BLUE, (HAT, PAPER)[g], PM, False)) for g in range(2)]
    PS = "some boys put a string across the path and it only got the hat"
    for (x, z, C) in ((-560, -590, PAPER), (690, -330, HAT)): c = P(x, FY + 14, z); f = W.unit(P(-x, 0, -z * 0.2 - 200)); man(w, c, UP, f, C, 1.35, ((0.5, 1.9), (0.5, 1.9)), 0.2, part=PS); hd(c + UP * 265, 38, f, W.BLUE, COAT, PS, False)
    a0, b0 = P(-520, FY + 280, -600), P(660, FY + 280, -360); [fill(w, a0 + (b0 - a0) * (i + 0.5) / 15 - UP * 26 * math.sin(math.pi * (i + 0.5) / 15), UP, W.unit(b0 - a0), (12, 12, 72), W.BLUE if i % 2 else PAPER, PS, 446, 1130) for i in range(15) if np.linalg.norm(a0 + (b0 - a0) * (i + 0.5) / 15) > 505]
    # and that is the town, it is all planks, and it is Springfield
    PT_ = "that is the town and it is all made out of planks"
    for i in range(9):
        a = math.radians(6 + 21 * i); C = (COAT, PAPER, HAT)[i % 3]; d = P(math.cos(a), 0, math.sin(a)); t = P(-d[2], 0, d[0]); hgt = 4 + (i * 2) % 3
        for m in range(hgt + 3): wd = 3 if m < hgt else 3 - (m - hgt + 1); [fill(w, q, -d, t, (84, 13, 82), W.BLUE if m < hgt and m % 2 and g == 1 else C if m < hgt else HAT, PT_, 446, 1130) for g in range(max(0, wd)) for q in [d * 900 + t * (g - (wd - 1) / 2) * 86 + UP * (FY + 50 + 88 * m)] if np.linalg.norm(q) < 1085]
    floors.lay(w, "herringbone", FY - 6, "planks", COAT, PAPER)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he bent down to get them and they all jumped on his back", "when he had a good idea he put it in his hat", "some boys put a string across the path and it only got the hat")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hat": eye([-60, 160, -1950], [0, 30, 0], 84),
    "boys": eye([-250, -250, -1950], [120, -520, -620], 46),
    "side": eye([1500, 300, -1000], [0, 0, 0], 60),
}
PARTS = {"nucleus": "Druse", "membrane": "Gaslights", "cytoplasm": ("Feather", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Peacock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "Frond", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Casuarius", "Charge", 2), ("Sloth", "Mass", 2), ("Lampris", "Space", 4), ("PeacockSpider", "Time", 4), ("Caprella", "Mass", 4))]
HIVES = []
