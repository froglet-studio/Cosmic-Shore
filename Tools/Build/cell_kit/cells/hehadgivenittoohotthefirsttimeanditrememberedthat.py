"""It is a cat and it will not have any milk.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadgivenittoohotthefirsttimeanditrememberedthat"
SEED = 3645
NAME = "Everybody Else Had a Fat One and They Got Told Off"
DESCRIPTION = "There were too many mice, and so the king gave everybody a cat. And he gave them all a cow as well, and it was so that the cat could have milk. And they all went home, and they gave the cat the milk, and they did not have any themselves, because they were frightened of the king. And there was one man and he was a joker. And he thought, I like milk. And the first day he made it very, very hot. And he put it down. And the cat put its face in. And it jumped up in the air and it went round the room. And after that if it saw a bowl it ran away. And so he had all the milk, and he had it with sugar. And then it was the day that the king was going to look at the cats. And they were all as fat as cushions, and there was his. And you could see its bones. And the king said, what have you done to it. And he said, it does not like milk. And the king said, do not be silly. And they brought some. And the cat saw it. And it went out of the window. And the king laughed. And all the fat ones were asleep, and there were mice walking over them."
SUBJECT = "Tenali Raman, the jester of King Krishnadevaraya of Vijayanagara, and the cat that was afraid of milk because the first bowl was scalding, a South Indian folk tale."
ORIGIN = {
    "maker": "everybody else, who had done what they were told",
    "today": "it has seen the bowl",
    "needs": "the window to be open",
}
CAT, FAT, MILK = W.TEAMS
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
    for r in range(9):                                                        # and he put it down, and it was very very hot: the core is in the bowl
        th = math.radians(-84 + 13.5 * r); R = 640 * math.cos(th) ; y = -60 + 640 * math.sin(th) * 0.98; k = max(8, round(math.tau * R / 98)); [fill(w, P(math.cos(a) * R, y, math.sin(a) * R), P(math.cos(a) * math.cos(th), math.sin(th), math.sin(a) * math.cos(th)), P(-math.sin(a), 0, math.cos(a)), (142, 14, math.tau * R / k * 0.93), W.BLUE if r == 4 or (r == 6 and j % 3 == 0) else MILK, "the first day he made it very very hot", 446, 1130) for j in range(k) for a in [math.tau * (j + 0.5 * (r % 2)) / k]]
    for j in range(46): a = math.tau * j / 46; fill(w, P(math.cos(a) * 668, -4, math.sin(a) * 668), UP + P(math.cos(a), 0, math.sin(a)) * 0.3, P(-math.sin(a), 0, math.cos(a)), (74, 32, 84), W.BLUE if j % 2 else MILK, "he put it down", 446, 1130)
    for n in range(5): a = math.radians(20 + 74 * n); x0, z0 = math.cos(a) * 300, math.sin(a) * 240; [fill(w, P(x0 * (1 + 0.03 * m) + 74 * math.sin(m * 0.8 + n), 470 + 56 * m, z0), W.unit(P(0.3, 0, -1)), W.unit(P(0.8 * math.cos(m * 0.8 + n), 1, 0)), (58 - 5 * m, 12, 60), W.BLUE if m % 3 == 1 else MILK, "the first day he made it very very hot", 446, 1130) for m in range(7) if 500 < np.linalg.norm(P(x0 + 74 * math.sin(m * 0.8 + n), 470 + 56 * m, z0)) < 1080]
    # and it jumped up in the air: the thin one, backwards, with its back in a hoop and every hair standing up
    sp = [P(-300, 380, -640), P(-420, 640, -500), P(-590, 740, -340), P(-760, 610, -260), P(-840, 330, -260)]; tube(w, sp, [48, 54, 52, 56, 52], CAT, "the cat saw it and it went", 11, 52, lambda t, k: W.BLUE if k % 5 == 2 else CAT)
    for n in range(15): t = n / 14; i_ = min(3, int(t * 4)); c = sp[i_] + (sp[i_ + 1] - sp[i_]) * (t * 4 - i_); o = W.unit(c / np.linalg.norm(c) + UP * 0.5); (fill(w, c + o * 92, W.unit(np.cross(o, X)), o, (20, 13, 74), CAT if n % 2 else W.BLUE, "the cat saw it and it went", 446, 1130) if np.linalg.norm(c + o * 130) < 1110 else None)
    h = P(-250, 330, -730); f = W.unit(P(0.75, -0.5, -0.45)); sd = W.unit(np.cross(UP, f)); hd_c = CAT; ball(h, 104, CAT, "it jumped up in the air and it went round the room", 48, 16, lambda q: W.BLUE if q[1] < -0.55 else CAT)
    for e in (-1, 1): fill(w, h + sd * 66 * e + UP * 122, W.unit(f + sd * 0.4 * e), UP + sd * 0.3 * e, (62, 18, 96), CAT, "it jumped up in the air and it went round the room", 446, 1130); ball(h + f * 84 + sd * 52 * e + UP * 26, 34, FAT, "it jumped up in the air and it went round the room", 15, 13); [fill(w, h + f * 108 + sd * e * (76 + 20 * abs(v)) - UP * (24 + 22 * v), f, sd * e - UP * 0.2 * v, (9, 9, 96), W.BLUE, "it jumped up in the air and it went round the room", 446, 1130) for v in (-1, 0, 1)]
    fill(w, h + f * 122 - UP * 18, f, sd, (24, 18, 32), FAT, "it jumped up in the air and it went round the room", 446, 1130)
    for (a, b, c) in ((P(-350, 330, -640), P(-330, 60, -760), P(-210, -80, -830)), (P(-430, 400, -580), P(-520, 120, -640), P(-480, -110, -700)), (P(-850, 300, -240), P(-960, 60, -240), P(-930, -190, -270)), (P(-800, 300, -300), P(-770, 40, -420), P(-790, -200, -400))): tube(w, [a, b, c], [36, 27, 23], CAT, "the cat saw it and it went", 7, 48, lambda t, k: W.BLUE if t > 0.86 else CAT)
    tl = [P(-860, 370, -220), P(-960, 490, -60), P(-880, 640, 40), P(-740, 790, 60)]; tube(w, tl, [40, 60, 66, 34], CAT, "the cat saw it and it went", 8, 50, lambda t, k: W.BLUE if k % 4 == 0 else CAT)
    for n, a in enumerate((-20, -52, -84, 20, 58, 96, 134)):                   # and they were all as fat as cushions, and there were mice walking over them
        t = math.radians(a); c = P(math.cos(t) * 830, -560 + 30 * (n % 2) - 40 * (abs(a + 84) < 5), math.sin(t) * 830); g = W.unit(P(-math.cos(t) * 0.3 + 0.2, 0.15, -1)); s2 = W.unit(np.cross(UP, g))
        ball(c, (168, 112, 140), FAT, "they were all as fat as cushions", 50, 18, lambda q: W.BLUE if q[1] < -0.35 else FAT); hh = c + g * 128 + UP * 76; ball(hh, 74, FAT, "they were all as fat as cushions", 30, 15); [fill(w, hh + s2 * 40 * e + UP * 78, g, UP + s2 * 0.3 * e, (40, 14, 54), FAT, "they were all as fat as cushions", 446, 1130) for e in (-1, 1)]; [fill(w, hh + g * 72 + s2 * 28 * e + UP * 12, g, s2, (9, 13, 36), W.BLUE, "they were all as fat as cushions", 446, 1130) for e in (-1, 1)]
        q = c + UP * 142 - g * 20; (ball(q, (26, 22, 40), CAT if n % 2 else MILK, "there were mice walking over them", 13, 11), [fill(w, q - Z * -1 * 40 + UP * 6 + X * 0, UP, Z, (9, 9, 62), CAT if n % 2 else MILK, "there were mice walking over them", 446, 1130)])
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it jumped up in the air and it went round the room", "there were mice walking over them", "the cat saw it and it went", "he put it down")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bowl": eye([0, 220, -2050], [-40, 0, 0], 86),
    "cat": eye([-260, 560, -1700], [-420, 280, -300], 66),
    "fat": eye([840, -120, -1550], [300, -400, -200], 64),
}
PARTS = {"nucleus": "Suds", "membrane": "Pawprints", "cytoplasm": ("Drop", "even"), "sky": "Domes"}
FLORA = [
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "QuiverTree", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Stapelia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Saguaro", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("AntLion", "Space", 4), ("Ostrich", "Charge", 2), ("Chlamyphorus", "Time", 4), ("Heloderma", "Mass", 4), ("Bactrianus", "Time", 2))]
HIVES = []
