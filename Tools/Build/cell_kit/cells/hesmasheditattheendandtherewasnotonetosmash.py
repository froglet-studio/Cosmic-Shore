"""That was brilliant. What was it? It was nothing. EXACTLY.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "hesmasheditattheendandtherewasnotonetosmash"
SEED = 4071
NAME = "If Everybody Had One Then Nobody Would Hold Anything Else"
DESCRIPTION = "It is a man and he is up in the air, and he has got his legs apart, and he is playing the guitar, and he has not got a guitar. And there are ten thousand people. And it is in Finland, and it is the whole world. And you get one minute. And there are judges and they hold up numbers, and it is like for skating, and a six is the best. And you get marks for if your fingers are right, and you get marks for if you look like you mean it, and you get marks for something that is called airness, and nobody can say what it is, but you know it when you see it. And you can not have a real one, and you can not have an air drummer, but you may have somebody to carry it for you. And one man tuned his for ages. And one put his down very carefully at the side, on a stand. And they said that if everybody in the world was holding an air guitar then nobody could be holding a gun, and there would not be any wars, and it would be sunny. And at the end they all play together. And it is ever so loud."
SUBJECT = "Air Guitar World Championships, Oulu Finland, airness, make air not war"
ORIGIN = {
    "maker": "the drummer, there is not a drummer",
    "today": "diddly diddly, no, listen, it is this one, diddly DEE",
    "needs": "somebody to carry it, it is ever so heavy",
}
STAR, LIGHTS, FANS = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # that is him, he is in the air, he is as big as a house, and the core is just where the guitar would be
    PS = "that is him and he has jumped"; FY = -800
    H = P(-60, 760, -60); hd(H, 118, W.unit(P(0.15, 0.25, -1)), W.BLUE, STAR, PS, True)
    for i in range(11): b = math.radians(-20 + 20 * i); tube(w, [H + P(math.cos(b) * 110, math.sin(b) * 100, 30), H + P(math.cos(b) * 190, math.sin(b) * 170 + 40, 70), H + P(math.cos(b) * 240 + 20, math.sin(b) * 190 - 10, 120)], [17, 14, 9], STAR, "and that is his hair and it is all going", 4, 62, lambda t, k: W.BLUE if k == 2 else STAR, th=10)
    for m in range(4): R = 250 - 0 * m; [fill(w, q, W.unit(P(math.cos(b), 0.6, math.sin(b))), P(-math.sin(b), 0, math.cos(b)), (92, 14, math.tau * (270 + 74 * m) / 20 * 0.88), W.BLUE if (n + 2 * m) % 9 == 0 else STAR, PS, 446, 1130) for n in range(20) for b in [math.tau * (n + 0.5 * (m % 2)) / 20] for q in [P(math.cos(b) * (270 + 74 * m), 600 - 66 * m, math.sin(b) * (250 + 60 * m))] if 508 < np.linalg.norm(q)]
    tube(w, [P(-440, 440, -60), P(-680, 330, -160), P(-800, 180, -330), P(-700, 60, -470), P(-560, 90, -540)], [92, 80, 66, 56, 50], STAR, "that is the hand that does the notes", 9, 78, lambda t, k: W.BLUE if t > 0.88 or k % 9 == 0 else STAR, th=14); [fill(w, P(-520 + 0 * g, 150 - 44 * g, -590 - 12 * (g % 2)), -Z, W.unit(P(1, 0.1 * (g - 1.5), 0)), (32, 24, 96), W.BLUE, "that is the hand that does the notes", 446, 1130) for g in range(4)]
    tube(w, [P(440, 440, -40), P(720, 520, -40), P(880, 380, -200), P(800, 120, -400), P(600, -130, -510)], [92, 80, 66, 56, 50], STAR, "and that is the hand that goes round and round", 9, 78, lambda t, k: W.BLUE if t > 0.88 or k % 9 == 0 else STAR, th=14)
    for (s_, pts) in ((-1, [P(-190, -510, 40), P(-450, -500, -60), P(-700, -430, -90), P(-900, -330, -60)]), (1, [P(190, -510, 40), P(420, -600, 60), P(560, -640, 260), P(700, -470, 420)])): tube(w, pts, [110, 98, 80, 66], LIGHTS, "those are his legs and they are in the splits", 9, 80, lambda t, k: W.BLUE if k % 9 == 0 else LIGHTS, th=14); ball(pts[-1] + P(s_ * 40, 30, -20), P(96, 62, 78), STAR, "those are his legs and they are in the splits", 26, 14)
    # those are the lights, they come down from the corners, and those are the judges with their numbers
    PL = "those are the lights and they are all on him"
    for (x, z) in ((-700, 520), (700, 520), (-330, 700), (330, 700)):
        a_ = P(x, 560, z); b_ = P(x * 1.02, -720, z * 0.72); d = W.unit(b_ - a_); o1, o2 = W.tangent_pair(d); ball(a_, P(56, 60, 56), W.BLUE, PL, 20, 13); [fill(w, a_ + (b_ - a_) * t + (o1 * math.cos(b) + o2 * math.sin(b)) * (50 + 86 * t), o1 * math.cos(b) + o2 * math.sin(b), d, (20, 9, 170), W.BLUE if n % 3 == 0 else LIGHTS, PL, 446, 1130) for g in range(6) for t in [(g + 0.7) / 6.4] for n in range(6) for b in [math.tau * n / 6] if np.linalg.norm(a_ + (b_ - a_) * t) < 1050]
    PJ = "those are the judges and a six is the best"
    for i in range(3):
        c = P((i - 1) * 270, FY + 14, -720 - 30 * (i == 1)); f = P(0, 0, 1); man(w, c, UP, f, FANS, 1.5, ((0.4, 2.0), (0.4, 2.0)), 0.0, part=PJ); hd(c + UP * 294, 41, f, W.BLUE, (LIGHTS, STAR, LIGHTS)[i], PJ, i == 1); o = c + UP * 440; [fill(w, o + P((gx - 1) * 54, (gy - 1) * 50, 0), -Z, UP, (50, 14, 46), W.BLUE if (gx, gy) != (1, 1) else (LIGHTS, STAR, LIGHTS)[i], "that says six, well it says it on the front", 446, 1130) for gx in range(3) for gy in range(3)]

    for i in range(13):
        a = math.radians(16 + (164 - (16)) * i / max(1, 13 - 1)); c = P(math.cos(a) * 860, FY + 10, math.sin(a) * 860); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (FANS, LIGHTS)[i % len((FANS, LIGHTS))]
        if np.linalg.norm(c) < 1150: man(w, c, UP, f, C, 1.4, ((0.2, 0.3), (0.7, 1.9)), 0.15, part="there are ten thousand and they are all doing it too"); hd(c + UP * 1.4 * 196, 27 * 1.4, W.unit(f + UP * 0.3), W.BLUE, (FANS, LIGHTS)[(i + 1) % len((FANS, LIGHTS))], "there are ten thousand and they are all doing it too", i % 3 == 0)

    for i in range(5):
        a = math.radians(-62 + (-10 - (-62)) * i / max(1, 5 - 1)); c = P(math.cos(a) * 850, FY + 10, math.sin(a) * 850); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (FANS, STAR)[i % len((FANS, STAR))]
        if np.linalg.norm(c) < 1150: man(w, c, UP, f, C, 1.4, ((0.2, 0.3), (0.7, 1.9)), 0.15, part="there are ten thousand and they are all doing it too"); hd(c + UP * 1.4 * 196, 27 * 1.4, W.unit(f + UP * 0.3), W.BLUE, (FANS, STAR)[(i + 1) % len((FANS, STAR))], "there are ten thousand and they are all doing it too", i % 3 == 0)

    floors.lay(w, "rays", FY - 6, "that is the stage and there is nothing on it at all", LIGHTS, FANS)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is him and he has jumped", "and that is the hand that goes round and round", "those are the judges and a six is the best")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "star": eye([-60, 60, -1950], [0, 60, 0], 88),
    "hair": eye([-450, 1050, -1500], [-50, 740, -40], 46),
    "judges": eye([200, -350, -1950], [0, -560, -720], 44),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Signals", "cytoplasm": ("Note", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "DragonTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "TorchLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Saguaro", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Elephant", "Mass", 1), ("Lion", "Mass", 1), ("Kangaroo", "Time", 2), ("Corythosaurus", "Space", 2), ("Orycteropus", "Charge", 4))]
HIVES = []
