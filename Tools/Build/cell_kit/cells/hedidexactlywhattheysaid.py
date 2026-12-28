"""He has got an owl and a mirror and he is laughing at you.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hedidexactlywhattheysaid"
SEED = 3259
NAME = "He Did Exactly What They Told Him To"
DESCRIPTION = "He never did anything wrong. He just did what they said. He worked for a baker, and he said, what shall I bake, and the baker was cross, and he said, what do you think, owls and monkeys. So he baked owls and monkeys. It was all night, and it was the whole of the dough. And the baker threw him out, and he sold them all by lunch time. And a tailor told him to throw the sleeves on to the coat, and he stood there all night throwing sleeves at it. And he said to a town that he was going to fly off the roof of the town hall, and everybody came. And he stood up there and he flapped. And then he said, I thought that I was the only fool in the world, and here is a whole town of them. You believed me, he said, and I have not got any feathers. And he taught a donkey to read. And he walked on a rope, and they cut it. And he has got a hat with bells on. And he has always got his owl, and he has got a mirror, and he holds it up, and he says, go on then, have a look."
SUBJECT = "Till Eulenspiegel the German trickster: the jester with an owl and a round mirror held up to the viewer, baking owls and monkeys, walking the tightrope, teaching a donkey to read, and the town hall roof he promised to fly from"
ORIGIN = {
    "maker": "a boy who always did what he was told",
    "today": "he has told them that he is only being helpful",
    "needs": "some feathers",
}
BREAD, MOTLEY, TOWN = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u / (len(P) - 1), e), part, 448.0, 1150.0)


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
    for i in range(44):                                                      # he has got a mirror and he holds it up
        a = math.tau * i / 44; v = P(math.cos(a), math.sin(a), 0); t0 = P(-v[1], v[0], 0)
        for (R, z, o) in ((478, -60, v - Z * 0.6), (528, -84, -Z), (576, -60, v - Z * 0.5), (540, 40, v + Z)): fill(w, v * R + Z * z, o, t0, (56, 24, math.tau * R / 44 * 0.95), W.BLUE if i % 4 == 0 and z == -84 else BREAD, "he has got a mirror and he holds it up", 446, 1130)
        if i % 4 == 2: ball(v * 540 - Z * 108, 24, W.BLUE, "he has got a mirror and he holds it up", 13, 13)
    for q in W.fibonacci(230):
        if q[2] > 0.12: fill(w, q * P(500, 500, 470), q, W.tangent_pair(q)[0], (66, 18, 66), W.BLUE if q[2] > 0.96 else TOWN if int(6 * math.atan2(q[1], q[0]) / math.pi) % 2 else MOTLEY, "he has got a mirror and he holds it up", 446, 1130)
    for m in range(8): [fill(w, P(math.cos(b) * 50, -600 - 48 * m, math.sin(b) * 50 - 30), P(math.cos(b), 0, math.sin(b)), UP, (32, 18, 45), W.BLUE if m == 0 else BREAD, "he has got a mirror and he holds it up", 446, 1130) for b in [math.tau * j / 8 for j in range(8)]]
    h = P(400, 600, -60); f = W.unit(P(-0.22, -0.2, -1)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); tl = 0.30; s, u = s * math.cos(tl) + u * math.sin(tl), u * math.cos(tl) - s * math.sin(tl)      # he is laughing at you
    for q in W.fibonacci(180): p = h + (s * q[0] * 150 + u * q[1] * 172 + f * q[2] * 142); fill(w, p, s * q[0] + u * q[1] + f * q[2], W.unit(np.cross(s * q[0] + u * q[1] + f * q[2], s) + 0.01), (46, 17, 46), W.BLUE if q[2] > 0.1 and q[1] < 0.42 else MOTLEY if q[0] > 0 else TOWN, "he is laughing at you", 446, 1130)
    for g in (-1, 1):
        for i in range(5): b = math.pi * (0.15 + 0.7 * i / 4); fill(w, h + f * 142 + s * (62 * g + 30 * math.cos(b)) + u * (30 + 26 * math.sin(b)), f, s * math.sin(b) - u * math.cos(b), (15, 24, 24), TOWN, "he is laughing at you", 446, 1130)
        tube(w, [h + s * g * 90 + u * 130, h + s * g * 190 + u * 230 - f * 20, h + s * g * 290 + u * 190 - f * 10], [82, 56, 22], MOTLEY if g > 0 else TOWN, "he has got a hat with bells on", 11, 44, lambda t, k: W.BLUE if k % 5 == 0 else MOTLEY if g > 0 else TOWN); ball(h + s * g * 306 + u * 150 - f * 10, 32, BREAD, "he has got a hat with bells on", 17, 13)
    tube(w, [h + u * 130, h + u * 240 - f * 20, h + u * 300 + f * 90], [80, 52, 20], BREAD, "he has got a hat with bells on", 11, 44, lambda t, k: W.BLUE if k % 5 == 0 else BREAD); ball(h + u * 280 + f * 124, 30, W.BLUE, "he has got a hat with bells on", 17, 13)
    for i in range(11): b = -math.pi * (0.08 + 0.84 * i / 10); fill(w, h + f * 140 + s * 84 * math.cos(b) + u * (-22 + 62 * math.sin(b)), f, -s * math.sin(b) + u * math.cos(b), (17, 26, 25), MOTLEY, "he is laughing at you", 446, 1130)
    fill(w, h + f * 166 - u * 4, f, u, (32, 40, 54), W.BLUE, "he is laughing at you", 446, 1130)
    tube(w, [h - u * 170, P(560, 330, 120), P(700, 40, 120), P(690, -330, 80), P(520, -760, 60)], [96, 150, 150, 130, 110], MOTLEY, "he just did what they said", 14, 56, lambda t, k: TOWN if (int(t * 16) + k) % 2 else W.BLUE if k % 7 == 0 else MOTLEY)
    tube(w, [P(690, 60, -20), P(560, -460, -330), P(110, -700, -170)], [66, 58, 44], TOWN, "he just did what they said", 10, 46, lambda t, k: W.BLUE if t > 0.86 else MOTLEY if int(t * 14) % 3 == 0 else TOWN); ball(P(40, -712, -120), (74, 56, 60), W.BLUE, "he just did what they said", 32, 14)
    tube(w, [P(300, 520, 300), P(-60, 690, 280), P(-420, 620, 120), P(-600, 480, -60)], [70, 66, 58, 46], MOTLEY, "he just did what they said", 11, 46, lambda t, k: W.BLUE if t > 0.92 else TOWN if int(t * 18) % 3 == 0 else MOTLEY)
    ow = P(-640, 650, -140); of = W.unit(P(0.3, -0.2, -1)); os = np.cross(UP, of)      # he has always got his owl
    for q in W.fibonacci(110): p = ow + os * q[0] * 104 + UP * q[1] * 146 + of * q[2] * 96; fill(w, p, q, W.tangent_pair(q)[0], (44, 16, 44), W.BLUE if q @ of > 0.5 and q[1] < 0.2 and int(q[1] * 8) % 2 else TOWN, "he has always got his owl", 446, 1130)
    for g in (-1, 1):
        for i in range(9): b = math.tau * i / 9; fill(w, ow + UP * 64 + of * 96 + os * (44 * g + 32 * math.cos(b)) + UP * 32 * math.sin(b), of, os * math.sin(b) - UP * math.cos(b), (14, 17, 22), BREAD, "he has always got his owl", 446, 1130)
        fill(w, ow + UP * 64 + of * 104 + os * 44 * g, of, UP, (22, 18, 22), MOTLEY, "he has always got his owl", 446, 1130); [fill(w, ow + UP * (128 + 26 * m) + os * g * (62 + 10 * m), of, UP + os * g * 0.4, (36 - 13 * m, 16, 34), TOWN, "he has always got his owl", 446, 1130) for m in range(3)]
        for m in range(5): fill(w, ow + os * g * (108 + 7 * m) - UP * (20 + 32 * m - 40), os * g, UP, (62 - 6 * m, 14, 44), W.BLUE if m % 2 else TOWN, "he has always got his owl", 446, 1130)
    fill(w, ow + UP * 34 + of * 112, of, UP, (18, 26, 30), BREAD, "he has always got his owl", 446, 1130)
    for n in range(12):                                                      # so he baked owls and monkeys, all night
        a = math.pi * (1.06 + 0.88 * n / 11); c = P(math.cos(a) * 800, -560 + 24 * (n % 3) + 200 * math.sin(a) * 0.6, -330 + 130 * math.sin(a) * -1); c = P(-760 + 118 * n, -760 + 44 * (n % 2), -430 - 9 * (6 - abs(n - 5.5)) * 3); c = c * min(1, 1010 / np.linalg.norm(c))
        if 5 < n < 8: continue
        for q in W.fibonacci(22): fill(w, c + q * P(44, 54, 30), q, W.tangent_pair(q)[0], (30, 13, 30), W.BLUE if q[2] < -0.75 else BREAD, "so he baked owls and monkeys", 446, 1130)
        for g in (-1, 1): fill(w, c + P(24 * g, 62, 0) if n % 2 else c + P(56 * g, 18, 0), -Z, UP + X * 0.4 * g, (26, 18, 30), BREAD, "so he baked owls and monkeys", 446, 1130); fill(w, c + P(16 * g, 16, -36), -Z, UP, (13, 13, 13), MOTLEY, "so he baked owls and monkeys", 446, 1130)
    for i in range(-13, 14):
        for k in range(3): p = P(62 * i, -850 - 4 * k, -500 + 60 * k); fill(w, p, UP, X, (58, 20, 58), W.BLUE if (i + k) % 5 == 0 else TOWN, "it was the whole of the dough", 446, 1130) if np.linalg.norm(p) < 1112 else None
    dk = P(-560, -520, -330); beast(w, dk, UP, W.unit(P(0.8, 0, -0.5)), TOWN, 1.5, legs=58, neck=(34, 56), ears=44, nose=40, tail=((-24, -10), (-34, -44)), horns=None, trim=W.BLUE, part="he taught a donkey to read", head_turn=0.0)      # and he taught a donkey to read
    for i in range(4):
        for k in range(3): fill(w, dk + P(64 * i - 90, -118, 62 * k - 60), UP, X, (60, 22, 58), MOTLEY if (i + k) % 2 else W.BLUE, "he taught a donkey to read", 446, 1130)
    bk = dk + P(200, 26, -130); [fill(w, bk + P(33 * g, 0, 0), P(g * 0.35, 0.7, 0.6), UP - Z, (62, 14, 84), W.BLUE, "he taught a donkey to read", 446, 1130) for g in (-1, 1)]; fill(w, bk - UP * 22, UP, X, (110, 13, 80), BREAD, "he taught a donkey to read", 446, 1130)
    for i in range(11):                                                      # and he said that he was going to fly off the roof of the town hall
        a = math.pi * (0.06 + 0.88 * i / 10); c = P(math.cos(a) * 860, 0, math.sin(a) * 780); v = W.unit(-c); t0 = np.cross(UP, v); hh = 4 + (i * 3) % 3 + (3 if i == 5 else 0)
        for m in range(hh):
            for k in (-1, 0, 1): fill(w, c + t0 * 62 * k + UP * (-820 + 64 * m), v, UP, (60, 26, 61), BREAD if k == 0 and m % 2 else W.BLUE if (m + k + i) % 6 == 0 else TOWN if i % 2 else MOTLEY, "here is a whole town of them", 446, 1130)
        for m in range(4):
            for g in (-1, 1): fill(w, c + UP * (-820 + 64 * hh + 44 * m) + t0 * g * (76 - 24 * m), UP * 0.6 + t0 * g, UP - t0 * g * 0.6, (70, 18, 52), W.BLUE if m == 3 else BREAD if i % 3 == 0 else MOTLEY if i % 2 else TOWN, "here is a whole town of them", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he is laughing at you", "he has always got his owl", "he has got a hat with bells on", "so he baked owls and monkeys", "he taught a donkey to read", "he has got a mirror and he holds it up", "limb", "he just did what they said", "it was the whole of the dough", "here is a whole town of them")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "face": eye([560, 700, -1010], [240, 380, 0], 80),
    "owl": eye([-1010, 700, -640], [-300, 420, 0], 84),
    "donkey": eye([-360, -440, -1260], [-260, -520, -200], 82),
}
PARTS = {"nucleus": "Mermaidrock", "membrane": "Zellige", "cytoplasm": ("Gingerbread", "even"), "sky": "Rooftops"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cyclamen", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Poodle", "Space", 4), ("Harvestman", "Charge", 4), ("Dachshund", "Mass", 4), ("Buceros", "Time", 4), ("Quetzal", "Charge", 4))]
HIVES = []
