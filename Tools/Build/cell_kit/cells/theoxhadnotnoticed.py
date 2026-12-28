"""It is a frog and he is asking if he is big enough yet.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theoxhadnotnoticed"
SEED = 3402
NAME = "He Said to Tell Him When to Stop"
DESCRIPTION = "The little ones had been down to the end of the pond and they came back shouting. And they said, dad, we have seen a monster. And it was as big as a hill, and it had horns, and its tail had a brush on it, and it had got two bits to each foot. And he said, that is only an ox. That is not so big. I could be that big. And he took a breath. And he went up a bit. And he said, was he as big as this. And they said, oh, much bigger. So he took another one, and all of his spots got further apart. And he said, now. And they said, dad, it is not even near. And there was an old frog on a lily, and he said, I should leave it there if I were you. And he took another one. And he was so tight that you could see the sun through him. And his feet had come up off the mud. And his arms would not go down. And his eyes had gone a long way away from each other. And he said, and he could only say it very small, how about that. And they looked at the ox. It was over by the gate, and it was having some grass. And they looked at him. And the littlest one said, if you did that until you went bang, you would still not be as big as his nose. And everybody went very quiet. And he looked at them. And there was a bit of room left, just behind the ears. And the ox lifted its head up. And it had a look round, because it had thought that it heard something."
SUBJECT = "The Frog and the Ox, Aesop and La Fontaine: a frog puffs itself up to be as big as an ox until it bursts."
ORIGIN = {
    "maker": "an ox, but it did not know",
    "today": "there is a bit of room left behind the ears",
    "needs": "to breathe out",
}
SPOT, FROG, OX = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    BC = P(0, 20, 30); sp = [W.unit(P(*v)) for v in ((-0.75, 0.5, -0.35), (0.7, 0.55, -0.4), (0.95, -0.05, -0.1), (-0.95, -0.1, -0.1), (0.2, 0.85, 0.5), (-0.4, 0.6, 0.75), (0.6, 0.3, 0.8), (-0.8, 0.1, 0.65), (0.1, 0.1, 1), (0.6, -0.4, 0.75), (-0.5, -0.4, 0.8), (0.15, 0.97, -0.2))]
    def sk(q, m, i):
        u = W.unit(q); d = min(math.acos(min(1, max(-1, u @ v))) for v in sp)
        return SPOT if d < 0.20 else W.BLUE if d < 0.29 else FROG
    rows(BC, (740, 700, 680), 82, 11, "he was so tight that you could see the sun through him", sk, lambda q: not (q[2] < 0 and math.hypot(q[0], q[1] + 0.16) < 0.66))
    for r in range(5): R = 480 - 0 * r; [fill(w, BC + P(math.cos(a) * (500 - 6 * r), -110 + math.sin(a) * (470 - 6 * r), -470 + 24 * r), W.unit(P(math.cos(a) * 0.4, math.sin(a) * 0.4, -1)), P(-math.sin(a), math.cos(a), 0), (30, 24, 72), W.BLUE if (i + r) % 6 == 0 else SPOT if r == 0 else FROG, "he was so tight that you could see the sun through him", 446, 1130) for i, a in enumerate([math.tau * z / 40 for z in range(40)])] if r == 0 else None
    for y in (-0.42, -0.62, -0.2, 0.05): 
        n = 17; [fill(w, BC + P(x, y * 640 - 60, -math.sqrt(max(0, 1 - (x / 740) ** 2 - ((y * 640 - 60) / 700) ** 2)) * 680 - 12), W.unit(P(x / 740, y, -0.8)), X, (15, 14, 48), W.BLUE, "his spots got further apart", 446, 1130) for x in [(q - 8) * 52 for q in range(n)] if math.hypot(x / 740, (y * 640 - 60) / 700 + 0.16) < 0.64 and np.linalg.norm(BC + P(x, y * 640 - 60, -math.sqrt(max(0, 1 - (x / 740) ** 2 - ((y * 640 - 60) / 700) ** 2)) * 680 - 12)) > 470]
    for i in range(23): t = (i / 22 - 0.5) * 2; x = t * 440; y = 420 + 60 * t * t - 40; fill(w, P(x, y, -520 + 130 * t * t), W.unit(P(t * 0.5, 0.3, -1)), P(1, 0.25 * t, 0.5 * t), (40, 30, 42), OX if abs(t) < 0.94 else W.BLUE, "he could only say it very small", 446, 1130)
    for g in (-1, 1):
        e = P(g * 400, 690, -260); rows(e, (150, 146, 140), 42, 16, "his eyes had gone a long way away from each other", lambda q, m, i: OX if q[2] < -0.86 and abs(q[1]) < 0.35 else W.BLUE if q[2] < -0.62 else SPOT if q[2] < -0.40 else FROG)
        a0 = [P(g * 700, 70, -150), P(g * 830, 130, -230), P(g * 930, 220, -260)]; tube(w, a0, [70, 52, 40], FROG, "his arms would not go down", 10, 44, lambda t, k: W.BLUE if k == 2 else FROG); [tube(w, [a0[-1], a0[-1] + P(g * 40, 40 + 34 * (z - 1), -40 * (z - 1)), a0[-1] + P(g * 70, 80 + 60 * (z - 1), -70 * (z - 1))], [17, 14, 20], FROG, "his arms would not go down", 6, 32, lambda t, k: SPOT if t > 0.8 else FROG) for z in range(3)]
        lg = [P(g * 420, -560, -80), P(g * 600, -640, -300), P(g * 420, -740, -460), P(g * 470, -830, -540)]; tube(w, lg, [120, 88, 54, 42], FROG, "his feet had come up off the mud", 12, 48, lambda t, k: SPOT if k in (3, 4) else W.BLUE if k == 7 else FROG); [[fill(w, lg[-1] + W.unit(P((z - 1.5) * 0.42 + g * 0.15, -0.35, -1)) * (30 + 40 * q), P(0, 1, -0.4), W.unit(P((z - 1.5) * 0.42 + g * 0.15, -0.35, -1)), (26 + 8 * q, 13, 38), SPOT if q == 3 else FROG, "his feet had come up off the mud", 446, 1130) for q in range(4)] for z in range(4)]
    for n in range(9):                                                        # the little ones had been down to the end of the pond
        a = math.radians(212 + 14.5 * n); r = 800 + 60 * (n % 2); c = P(math.cos(a) * r, -880 + 26 * (n % 2), math.sin(a) * r * 0.86 - 20); k = 0.8 + 0.12 * (n % 3); f = W.unit(P(-c[0], 0, -c[2])); s = np.cross(UP, f)
        if np.linalg.norm(c) > 1080: c = c * 1070 / np.linalg.norm(c)
        ball(c + UP * 34 * k, (50 * k, 42 * k, 50 * k), (FROG, SPOT)[n % 4 == 1], "dad we have seen a monster", 23, 12); [ball(c + UP * 74 * k + s * g * 26 * k + f * 20 * k, 16 * k, W.BLUE, "dad we have seen a monster", 13, 10) for g in (-1, 1)]; [fill(w, c + s * g * 54 * k + UP * 10, UP, f + s * g * 0.6, (30 * k, 13, 62 * k), FROG, "dad we have seen a monster", 446, 1130) for g in (-1, 1)]; disc(c - UP * 14, UP, 92, OX if n % 3 else FROG, "dad we have seen a monster", 42, 12, lambda t, n=n: W.BLUE if t > 0.9 and n % 2 else OX)
    beast(w, P(730, -720, 330), UP, W.unit(P(-0.9, 0, -0.3)), OX, 1.7, horns=W.BLUE, trim=SPOT, part="it was having some grass")
    for x in range(5): [fill(w, P(560 + 90 * x, -790 + 70 * h, -60 - 60 * x), W.unit(P(0.5, 0, -1)), X, (28, 16, 86), W.BLUE if x % 2 else OX, "over by the gate", 446, 1130) for h in range(4) if np.linalg.norm(P(560 + 90 * x, -790 + 70 * h, -60 - 60 * x)) < 1095]
    for i in range(210): a = i * W.GOLDEN; r = 980 * math.sqrt((i + 0.5) / 210); p = P(math.cos(a) * r, -930 + 12 * math.sin(r * 0.03), math.sin(a) * r); fill(w, p, UP + P(math.cos(a), 0, math.sin(a)) * 0.16 * math.cos(r * 0.03), P(-math.sin(a), 0, math.cos(a)), (84, 16, 92), W.BLUE if int(r / 90) % 3 == 0 else OX if i % 3 else SPOT, "at the end of the pond", 446, 1130) if np.linalg.norm(p) < 1105 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "his eyes had gone a long way away from each other", "it was having some grass", "dad we have seen a monster", "he could only say it very small", "his arms would not go down", "his feet had come up off the mud", "over by the gate", "he was so tight that you could see the sun through him")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "little": eye([-200, -620, -1660], [0, -640, 0], 64),
    "side": eye([1060, 420, -980], [0, 0, 0], 88),
    "ox": eye([1160, -300, 160], [300, -400, 100], 80),
}
PARTS = {"nucleus": "Orderinthecourt", "membrane": "Lilypads", "cytoplasm": ("Fly", "streams"), "sky": "Rushes"}
FLORA = [
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hogweed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Porcupine", "Time", 1), ("Grasshopper", "Space", 3), ("Elephant", "Mass", 1), ("Kangaroo", "Charge", 2), ("Giraffe", "Mass", 1))]
HIVES = []
