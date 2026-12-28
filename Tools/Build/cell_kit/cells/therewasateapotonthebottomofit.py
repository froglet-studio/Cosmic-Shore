"""It is a bed and it has got a lid.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "therewasateapotonthebottomofit"
SEED = 3586
NAME = "She Learned Her Words in It and Then She Had a Nap"
DESCRIPTION = "She was an actress, and she was the most famous one that there was. And when she was fifteen the doctor had said to her mum, she is not going to be here very long. And she thought, well then I would like to see it. And she asked her mum for one, and it was rosewood, and it had got white satin in it, and it was comfy. And her sister was poorly and she had her bed. So she slept in it. And she learned all her words in it, and she had the lamp on the edge. And there was a lady who came to do her nails, and she got the lid open and there she was, and the lady went straight out of the window. And there was a photograph, and you could buy it, and everybody did. And she had her tea on it, and people came, and there was a cloth. And she took it with her on the train. And she had got a cheetah, and she had got a parrot, and she had got an alligator, and he was called Ali Gaga, and she gave him champagne and that was a mistake. And she went up in a balloon, and she had oysters. And she did it all on one leg at the end, and she played Hamlet, and somebody carried her on in a chair. And she was seventy eight. And there were half a million people in the street. And she did go in it, and it had been about, that box, it had been to America. And it only got used properly the once."
SUBJECT = "Sarah Bernhardt, 1844 to 1923, the French actress photographed sleeping in her satin-lined rosewood coffin in 1876; her menagerie with the alligator Ali-Gaga, the balloon trip of 1878, and her last roles after losing a leg."
ORIGIN = {
    "maker": "a doctor who was wrong",
    "today": "she has got to the second act",
    "needs": "a cup of tea on it",
}
WOOD, SATIN, PET = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    out = [(0, 800), (300, 760), (520, 330), (470, -100), (300, -800), (0, -830)]   # and it was rosewood: the core is in it
    def edge(s):
        L = [math.dist(a, b) for a, b in zip(out, out[1:])]; d = s * sum(L)
        for a, b, l in zip(out, out[1:], L):
            if d <= l: return a[0] + (b[0] - a[0]) * d / l, a[1] + (b[1] - a[1]) * d / l, (b[0] - a[0]) / l, (b[1] - a[1]) / l
            d -= l
        return out[-1][0], out[-1][1], (out[-1][0] - out[-2][0]) / L[-1], (out[-1][1] - out[-2][1]) / L[-1]
    for e in (-1, 1):
        for i in range(24):
            x, y, tx, ty = edge((i + 0.5) / 24); f = 1.14; t = P(e * tx, ty, 0); n = P(-ty * e, tx, 0) * (1 if True else 1); n = n if n @ P(e * x, y, 0) > 0 else -n
            for m in range(5): z = -190 + 96 * m; p = P(e * x * f, y * f * 0.98 + 0, z) + n * 40; (fill(w, p, n, t, (90, 17, 82), W.BLUE if m == 0 or i % 8 == 3 else WOOD, "it was rosewood", 446, 1130) if 485 < np.linalg.norm(p) < 1107 else None)
            for m in range(3): z = -150 + 120 * m; p = P(e * x * f, y * f * 0.98, z) - n * 26; (ball(p, (46, 46, 46), SATIN, "it had got white satin in it and it was comfy", 26, 13, lambda q, m=m, i=i: W.BLUE if (m + i) % 2 else SATIN) if 485 < np.linalg.norm(p) < 1085 else None)
            if i % 6 == 4: b = P(e * x * f, y * f * 0.98, 0) + n * 100; [fill(w, b + Z * (60 * math.cos(q)) + n * 40 * math.sin(q), t, Z * -math.sin(q) + n * math.cos(q), (20, 20, 40), SATIN, "it was rosewood", 446, 1130) for q in (0.2, 0.9, 1.6, 2.3, 2.9) if np.linalg.norm(b + n * 50) < 1100]
    for r in range(17):                                                       # and there was a lid, and there she was
        y = 740 - 94 * r; hw = np.interp(y, [-800, -100, 330, 760], [300, 470, 520, 300])
        for i in range(-3, 4):
            if abs(i) * 120 > hw * 0.9: continue
            u = i * 118; p = P(-820 + 0.42 * u, y * 0.86, 170 - 0.86 * u - 160) + P(-60, 0, 0); (fill(w, p, P(0.86, 0, 0.42), UP, (112, 13, 76), W.BLUE if i == 0 and r != 5 or (r == 5 and abs(i) < 2) else WOOD, "it had got a lid", 446, 1130) if 485 < np.linalg.norm(p) < 1107 else None)
    pl = P(0, -560, -420); [fill(w, pl + P(80 * i, 14 - 6 * i * i, 66 * j), P(0.14 * i, 1, 0.1 * j), X, (62, 40, 76), W.BLUE if (i + j) % 2 else SATIN, "she had her tea on it", 446, 1130) for i in range(-3, 4) for j in range(-1, 2) if np.linalg.norm(pl + P(80 * i, 14 - 6 * i * i, 66 * j)) > 485]
    tp = pl + P(-90, 100, -30); ball(tp, (66, 54, 62), PET, "she had her tea on it", 27, 13, lambda q: W.BLUE if abs(q[1]) < 0.2 else PET) if np.linalg.norm(tp) > 560 else None; tube(w, [tp + P(62, -4, 0), tp + P(108, 30, 0), tp + P(126, 64, 0)], [19, 14, 11], PET, "she had her tea on it", 6, 28); [(tube(w, [c, c + UP * 34, c + UP * 56], [24, 42, 46], W.BLUE, "she had her tea on it", 9, 25)) for c in (pl + P(110, 50, -50), pl + P(210, 36, -20))]
    al = P(-560, -800, -470); tube(w, [al + P(-190, 0, 100), al, al + P(210, 10, -80)], [58, 92, 70], PET, "she had got an alligator", 13, 50, lambda t, k: W.BLUE if k % 13 in (0, 1, 2, 10, 11, 12) and False or (k + int(t * 15)) % 5 == 0 else PET)   # and she gave him champagne
    for e in (-1, 1): [fill(w, al + P(270 + 52 * m, 34 + e * (18 + 13 * m), -96 - 16 * m), P(0, e, 0), X, (92 - 10 * m, 24, 56), PET if e > 0 or m % 2 else W.BLUE, "she had got an alligator", 446, 1130) for m in range(4)]; ball(al + P(230, 96, -84 + 44 * e), 22, W.BLUE, "she had got an alligator", 15, 13)
    [fill(w, al + P(270 + 48 * m, 20 + 10 * (m % 2), -150 - 14 * m), P(0, 0, -1), UP, (15, 15, 30), W.BLUE, "she had got an alligator", 446, 1130) for m in range(5)]; bt = al + P(440, 130, -190); tube(w, [bt, bt + P(40, 60, 0), bt + P(76, 116, 0), bt + P(120, 180, 0)], [40, 40, 18, 16], SATIN, "it was champagne and that was a mistake", 8, 34, lambda t, k: W.BLUE if t > 0.85 or 0.2 < t < 0.4 else SATIN) if np.linalg.norm(bt) < 1080 else None
    ld = P(640, -640, -420); man(w, ld, UP, W.unit(P(0.8, 0.2, -0.5)), SATIN, 2.0, ((1.6, 2.3), (1.6, 2.2)), 0.8, part="the lady went straight out of the window"); hd(ld + UP * 384, 62, P(0.8, 0.2, -0.5), SATIN, WOOD, "the lady went straight out of the window", 1.3)
    wn = P(850, -420, -260); [fill(w, wn + P(-46 * i * 0.5, 104 * r, 104 * i * 0.6), P(0.85, 0, 0.45), UP, (40, 34, 98), W.BLUE if r % 2 else WOOD, "the lady went straight out of the window", 446, 1130) for i in (-2, 0, 2) for r in range(-2, 6) if np.linalg.norm(wn + P(-23 * i, 104 * r, 62 * i)) < 1106]
    pr = P(600, 560, -160); ball(pr, (58, 92, 56), PET, "she had got a parrot", 27, 13, lambda q: W.BLUE if q[2] < -0.75 else PET); ball(pr + P(-20, 112, -20), 48, PET, "she had got a parrot", 22, 12); tube(w, [pr + P(-64, 116, -30), pr + P(-96, 96, -36), pr + P(-92, 66, -34)], [22, 17, 7], W.BLUE, "she had got a parrot", 6, 26); [fill(w, pr + P(20 + 14 * m, -120 - 56 * m, 10), P(0, 0, -1), P(0.24, -1, 0), (44 - 6 * m, 14, 54), SATIN if m % 2 else PET, "she had got a parrot", 446, 1130) for m in range(4)]
    for x in range(-12, 13): [fill(w, P(x * 92, -900, z * 92), UP, X, (87, 13, 87), W.BLUE if (x + z * 2) % 5 == 0 else PET if (x + z) % 2 else WOOD, "and there was a cloth", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 92, -900, z * 92)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she had got a parrot", "she had got an alligator", "it was champagne and that was a mistake", "she had her tea on it", "the lady went straight out of the window", "it was rosewood", "it had got white satin in it and it was comfy")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bed": eye([0, 60, -2050], [0, 0, 0], 82),
    "alligator": eye([-560, -340, -1560], [-160, -260, -40], 68),
    "lid": eye([-1060, 260, -1260], [-140, 0, 0], 76),
}
PARTS = {"nucleus": "Hearts", "membrane": "Festmasks", "cytoplasm": ("Rose", "even"), "sky": "Curtainup"}
FLORA = [
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "QuakingGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "PaperLantern", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Pollen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tipula", "Charge", 4), ("Draco", "Space", 4), ("Samara", "Space", 4), ("Sagittarius", "Mass", 4), ("Raccoon", "Time", 3))]
HIVES = []
