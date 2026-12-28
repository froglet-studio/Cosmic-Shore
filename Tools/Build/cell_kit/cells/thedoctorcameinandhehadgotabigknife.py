"""He is a prince and he is on his hands and knees and he is saying moo.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thedoctorcameinandhehadgotabigknife"
SEED = 3779
NAME = "He Said He Was a Cow and Could Somebody Make Him Into Stew"
DESCRIPTION = "There was a prince, and he was not well. And he thought that he was a cow. And he went about on his hands and knees, and he mooed. And he said, somebody has got to make me into stew. And he would not eat anything, and he had got very thin. And they had all the doctors, and he mooed at them. And there was one doctor who was the best that there has ever been, and he was busy, he was running the country and he was writing a book as well. And he said, tell him that the butcher is coming. And the prince was very pleased. And the doctor came in, and he had an apron on, and he had a big knife. And he said, where is this cow. And the prince went moo, so that he would know. And he said, lay it down, and tie its feet. And they did. And the prince lay there on the floor and he waited. And the doctor put his hand on his ribs, like you do. And he pressed. And he stood up, and he put the knife away. And he said, oh no. This one is much too thin. I can not do anything with this. You will have to fatten it up. And the prince looked at him. And they untied his feet and they brought him some bread and some soup. And he ate it, so that he would be a better cow. And there was a bit of medicine in it. And he had some more. And after a month he was sitting up. And one morning they came in with a bucket. And he said, whatever is that for."
SUBJECT = "Avicenna, Ibn Sina, curing a melancholy prince who believed that he was a cow, a story told by Nizami Aruzi and by Rumi."
ORIGIN = {
    "maker": "a doctor who was running the country and writing a book",
    "today": "moo",
    "needs": "a bucket, and somebody to hold the lamp",
}
DOCTOR, COURT, PRINCE = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # he thought that he was a cow, and this is what he thought
    c = P(20, 700, 260); u = UP; f = P(-1, 0, 0); beast(w, c + UP * -40, UP, W.unit(P(-1, 0, -0.18)), PRINCE, 2.1, neck=(66, 34), ears=30, nose=46, part="he thought that he was a cow")
    hh = c + UP * -40 + 2.1 * (W.unit(P(-1, 0, -0.18)) * 138 + UP * 152); [tube(w, [hh + Z * 40 * e + UP * 40, hh + Z * 96 * e + UP * 70, hh + Z * 110 * e + UP * 130], [16, 13, 7], W.BLUE, "he thought that he was a cow", 6, 32) for e in (-1, 1)]
    for i in range(5): q = P(-330 - 36 * i, 430 - 130 * i, -60 - 90 * i); (ball(q, 58 - 8 * i, W.BLUE if i % 2 else PRINCE, "he thought that he was a cow", 26 - 3 * i, 9) if np.linalg.norm(q) > 500 else None)
    # he went about on his hands and knees, and he mooed
    b = P(-330, -590, -620); f = W.unit(P(0.9, 0.08, -0.35)); s_ = W.unit(np.cross(UP, f)); tube(w, [b - f * 130, b - f * 40, b + f * 70, b + f * 130], [66, 58, 66, 50], PRINCE, "on his hands and knees and he mooed", 12, 40, lambda t, k: W.BLUE if k % 4 == 2 else PRINCE)
    for e in (-1, 1): tube(w, [b + f * 100 + s_ * 48 * e - UP * 20, b + f * 120 + s_ * 56 * e - UP * 190], [26, 20], PRINCE, "on his hands and knees and he mooed", 7, 38); tube(w, [b - f * 116 + s_ * 40 * e - UP * 20, b - f * 96 + s_ * 46 * e - UP * 180, b - f * 230 + s_ * 46 * e - UP * 186], [36, 28, 20], PRINCE, "on his hands and knees and he mooed", 8, 40)
    h = b + f * 198 + UP * 62; hd(h, 58, W.unit(f + UP * 0.5 - Z * 0.4), W.BLUE, COURT, "on his hands and knees and he mooed"); [fill(w, h + UP * 54 + P(math.cos(v), 0, math.sin(v)) * 44, P(math.cos(v), 0, math.sin(v)), UP, (24, 11, 34 if i % 2 else 52), DOCTOR, "on his hands and knees and he mooed", 446, 1130) for i, v in enumerate(np.linspace(0, math.tau, 9, endpoint=False))]
    # the doctor came in, and he had an apron on, and he had a big knife
    b = P(430, -800, -560); g = W.unit(P(-0.75, 0, -0.6)); man(w, b, UP, g, DOCTOR, 1.95, ((0.9, 2.5), (0.7, 0.9)), 0.4, part="he had an apron on and he had a big knife"); h = b + UP * 382; hd(h, 64, g, W.BLUE, W.BLUE, "he had an apron on and he had a big knife", True)
    for m in range(4): R = (74, 82, 74, 52)[m]; [fill(w, h + UP * (44 + 27 * m) + P(math.cos(v), 0, math.sin(v)) * R, W.unit(P(math.cos(v), 0.2 * m, math.sin(v))), P(-math.sin(v), 0.25, math.cos(v)), (25, 14, math.tau * R / 10 * 0.88), COURT if (m + i) % 3 == 0 else W.BLUE, "he had an apron on and he had a big knife", 446, 1130) for i, v in enumerate(np.linspace(0, math.tau, 10, endpoint=False))]
    [fill(w, b + g * (84 + 5 * m) + UP * (260 - 44 * m), g, UP, (100 + 9 * m, 11, 41), W.BLUE, "he had an apron on and he had a big knife", 446, 1130) for m in range(5)]
    s_ = np.cross(UP, g); k0 = b + UP * 420 - s_ * 100 + g * 96; k0 = b + UP * 440 + s_ * 96 + g * 90; rod(k0 - UP * 40, k0 + UP * 40, 20, COURT, "he had an apron on and he had a big knife", 38); [fill(w, k0 + UP * (74 + 50 * m) + W.unit(P(-1, 0, -0.2)) * (14 if m < 3 else 4), -Z, UP, (78 - 4 * m if m < 3 else 40, 13, 47), W.BLUE if m % 2 == 0 else DOCTOR, "he had an apron on and he had a big knife", 446, 1130) for m in range(4)]
    # they had all the doctors, and he mooed at them, and they are all round, and there is the bed
    for r in range(4): R = 430 + 116 * r; k = round(math.tau * R / 112); [fill(w, P(math.cos(a) * R, -815, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (106, 11, math.tau * R / k * 0.92), W.BLUE if (n + r) % 4 == 0 else PRINCE if r == 2 and n % 2 else COURT, "there was a prince and he was not well", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if math.hypot(R, 815) < 1112]
    for n in range(9):
        a = math.radians(-24 + 28.5 * n); o = P(math.cos(a), 0, math.sin(a)); cl = o * 830; [fill(w, cl + P(math.cos(v), 0, math.sin(v)) * 34 + UP * (-740 + 92 * m), P(math.cos(v), 0, math.sin(v)), UP, (36, 11, 87), W.BLUE if m in (0, 11) or (m + i) % 5 == 0 else COURT, "there was a prince and he was not well", 446, 1130) for m in range(13) for i, v in enumerate(np.linspace(0, math.tau, 5, endpoint=False)) if np.linalg.norm(cl + UP * (-740 + 92 * m)) < 1070]
        if n < 8:
            a2 = a + math.radians(14.25); 
            for v in np.linspace(0.2, math.pi - 0.2, 8): aa = a2 + math.radians(12) * math.cos(v); q = P(math.cos(aa) * 830, 250 + 170 * math.sin(v), math.sin(aa) * 830); fill(w, q, W.unit(P(-math.cos(aa), -0.3, -math.sin(aa))), W.unit(P(math.sin(aa) * math.sin(v), 0.9 * math.cos(v), -math.cos(aa) * math.sin(v))), (46, 13, 66), DOCTOR if n % 2 else W.BLUE, "there was a prince and he was not well", 446, 1130) if np.linalg.norm(q) < 1080 else None
    for n in range(7): a = math.radians(-14 + 34 * n); o = P(math.cos(a), 0, math.sin(a)); b = o * 640 - UP * 800; g = -o; C_ = (DOCTOR, COURT)[n % 2]; tube(w, [b, b + UP * 120, b + UP * 236], [66, 48, 56], C_, "they had all the doctors and he mooed at them", 9, 44, lambda t, k: W.BLUE if k == 2 else C_); h = b + UP * 288; hd(h, 40, g, W.BLUE, W.BLUE, "they had all the doctors and he mooed at them", True); [fill(w, h + UP * (30 + 22 * m) + P(math.cos(v), 0, math.sin(v)) * (44 - 8 * m), P(math.cos(v), 0.2, math.sin(v)), P(-math.sin(v), 0, math.cos(v)), (21, 11, 32), PRINCE if m % 2 else W.BLUE, "they had all the doctors and he mooed at them", 446, 1130) for m in range(3) for v in np.linspace(0, math.tau, 7, endpoint=False)]
    # and they brought him some bread and some soup
    c = P(60, -760, -760); disc(c, UP, 104, DOCTOR, "they brought him some bread and some soup", 36, 11); tube(w, [c + UP * 12 - X * 34, c + UP * 44 - X * 34], [28, 44], W.BLUE, "they brought him some bread and some soup", 9, 28); ball(c + UP * 28 + X * 46, P(40, 24, 28), PRINCE, "they brought him some bread and some soup", 16, 9)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "on his hands and knees and he mooed", "he had an apron on and he had a big knife", "he thought that he was a cow", "they had all the doctors and he mooed at them")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "moo": eye([-200, -350, -1700], [-250, -600, -600], 44),
    "knife": eye([200, -200, -1700], [400, -420, -560], 46),
    "cow": eye([-300, 600, -1800], [-50, 700, 200], 50),
}
PARTS = {"nucleus": "Cauldron", "membrane": "Tracery", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hops", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Colinus", "Time", 4), ("Triturus", "Space", 4), ("Micromys", "Charge", 4), ("Platypus", "Mass", 1), ("Meleagris", "Space", 4))]
HIVES = []
