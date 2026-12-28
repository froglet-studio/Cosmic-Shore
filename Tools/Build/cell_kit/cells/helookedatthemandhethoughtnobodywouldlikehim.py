"""That is the swan, and you can have that one.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "helookedatthemandhethoughtnobodywouldlikehim"
SEED = 3847
NAME = "It Was Only for a Laugh and He Would Not Let Them Have It"
DESCRIPTION = "It is a zoo and it is on two pianos. Camille Saint-Saens. It was in February in 1886, and he was on his holidays in a little town in Austria, and he was meant to be doing a big serious one, with an organ in it. And he did this one instead, because it was more fun. There is a lion, and there are some hens. There is an elephant and he is dancing, and it is a fairy's dance but it is on the double bass. There are tortoises, and they do the can can, but they do it extremely slowly. There are some kangaroos, and they stop, and they look at you. There is a fish tank. There are the skeletons, in the museum. And there are some people practising the piano, and he put them in with the animals. And he played it to his friends at a party, and they laughed until they cried. And then he put it in a drawer. And he said that nobody is to play it, not until I am dead. He thought that people would think he was not serious. And he let them have one, and it was the swan. And it was thirty five years. And then they got it out. And it is the only one of his that everybody knows. It did take the other ones a bit by surprise."
SUBJECT = "saint-saens, the carnival of the animals, private joke banned from publication until his death, the swan"
ORIGIN = {
    "maker": "a serious composer who was on his holidays",
    "today": "that is the swan, you can have that one",
    "needs": "a promise that you will not tell anybody",
}
ANIMALS, SWAN, STAVE = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # it is the swan, and it is the only one that he let them have
    neck = [P(0, -330, -400), P(0, -200, -560), P(-10, 40, -640), P(-20, 300, -600), P(-10, 520, -480), P(10, 640, -400), P(30, 640, -500), P(40, 560, -600)]
    neck = [P(-470, -130, -170), P(-600, 40, -230), P(-640, 260, -250), P(-560, 480, -260), P(-400, 610, -280), P(-230, 620, -330), P(-130, 530, -390)]
    tube(w, neck, [120, 86, 70, 62, 58, 58, 62], SWAN, "it was the swan", 10, 58, lambda t, k: W.BLUE if (k + int(t * 20)) % 7 == 0 else SWAN); h = P(-90, 480, -420); ball(h, P(88, 74, 76), SWAN, "it was the swan", 34, 12); d = W.unit(P(0.75, -0.6, -0.25)); rod(h + d * 76, h + d * 196, 42, ANIMALS, "it was the swan", 34); rod(h + d * 60 + UP * 26, h + d * 100 + UP * 14, 30, STAVE, "it was the swan", 26); [disc(h + P(24, 20, e * 74), P(0, 0.1, e), 15, W.BLUE, "it was the swan", 14, 13) for e in (-1, 1)]
    for e in (-1, 1):
        for i in range(7):
            for j_ in range(8):
                u = i / 6; v = j_ / 7; a = -0.35 + 1.35 * v + 0.10 * i; R = 470 + 62 * i; q = P(60 + 330 * v + 40 * u, R * math.sin(0.15 + 1.1 * u) * 0.9 - 170 + 160 * v, e * (R * math.cos(0.15 + 0.9 * u) * 0.92)); q = P(-250 + 760 * v + 60 * u, -210 + 640 * u ** 0.8 + 180 * v * u, e * (470 + 130 * math.sin(math.pi * u * 0.9) - 110 * u))
                if np.linalg.norm(q) < 452 or np.linalg.norm(q) > 1080: continue
                al = W.unit(P(760, 160 + 180 * u, 0)); fill(w, q, W.unit(P(0, 0.4 * (1 - u), e)), al, (98 + 30 * (1 - u), 9, 110), W.BLUE if i == 6 or (i + j_) % 6 == 0 else SWAN, "it had its wings up", 446, 1130)
    for r in range(4):
        for i in range(24): a = math.tau * i / 24; ph = -0.35 - 0.26 * r; R = 500; q = P(math.cos(a) * math.cos(ph) * R * 1.12, math.sin(ph) * R, math.sin(a) * math.cos(ph) * R); fill(w, q, W.unit(q), P(-math.sin(a), 0, math.cos(a)), (118, 12, math.tau * R * math.cos(ph) / 24 * 0.95), W.BLUE if (i + r) % 6 == 0 else SWAN, "it was the swan", 446, 1130)
    # there are five lines, and all of the other ones are on it
    def st(a): return P(math.cos(a) * 830, -500 + 130 * math.sin(2 * a + 0.6), math.sin(a) * 760)
    for i in range(56):
        a, b = math.tau * i / 56, math.tau * (i + 1) / 56; p_, q_ = st(a), st(b); t_ = W.unit(q_ - p_); o_ = W.unit(P(p_[0], 0, p_[2])); n = W.unit(np.cross(t_, o_)); n = n if n[1] > 0 else -n
        for l_ in range(5): q = (p_ + q_) / 2 + o_ * (l_ - 2) * 40; (fill(w, q, n, t_, (17, 14, np.linalg.norm(q_ - p_) * (1 + (l_ - 2) * 0.048) * 0.94), W.BLUE if l_ == 2 and i % 2 else STAVE, "it was on two pianos", 446, 1130) if np.linalg.norm(q) < 1120 else None)
        if i % 7 == 0: fill(w, p_ - n * 4, W.unit(t_), W.unit(p_ * P(1, 0, 1)), (15, 13, 184), STAVE, "it was on two pianos", 446, 1130) if np.linalg.norm(p_) < 1010 else None
    def fr(deg): a = math.radians(deg); p_ = st(a); t_ = W.unit(st(a + 0.03) - st(a - 0.03)); return p_ + UP * 14, t_
    NM = "he put them all in"
    # the elephant, and he is doing a fairy's dance
    c, t_ = fr(-112); s_ = W.unit(np.cross(UP, t_)); b = c + UP * 190; ball(b, P(92, 84, 92), ANIMALS, NM, 36, 12); [rod(b - UP * 66 + t_ * e * 34, c + t_ * (e * 30 if e < 0 else 120) + UP * (4 if e < 0 else 66), 42, ANIMALS, NM, 40) for e in (-1, 1)]; he = b + UP * 118 + t_ * 40; ball(he, P(60, 58, 60), ANIMALS, NM, 30, 12); [disc(he + s_ * e * 74 - t_ * 10, W.unit(t_ + s_ * e * 0.4), 62, STAVE, NM, 28, 10) for e in (-1, 1)]; tube(w, [he + t_ * 50, he + t_ * 110 + UP * 10, he + t_ * 140 + UP * 80, he + t_ * 110 + UP * 130], [24, 20, 16, 13], ANIMALS, NM, 6, 32); [fill(w, b - UP * 30 + (t_ * math.cos(g) + s_ * math.sin(g)) * 122, W.unit(UP - (t_ * math.cos(g) + s_ * math.sin(g)) * 0.3 * (1 if n % 2 else -1)), t_ * math.cos(g) + s_ * math.sin(g), (42, 9, 66), W.BLUE if n % 2 else SWAN, NM, 446, 1130) for n in range(18) for g in [math.tau * n / 18]]
    # the lion has got a crown
    c, t_ = fr(-62); beast(w, c, UP, -t_, ANIMALS, 2.0, legs=64, neck=(34, 40), ears=0, nose=34, tail=((-18, 10), (-40, 6), (-58, 26)), trim=W.BLUE, part=NM); hh = c + UP * 236 - t_ * 128; [fill(w, hh + W.unit(P(0, 1, 0) * math.sin(g) + W.unit(np.cross(UP, t_)) * math.cos(g)) * 74, -t_, W.unit(UP * math.sin(g) + W.unit(np.cross(UP, t_)) * math.cos(g)), (38, 20, 52), STAVE, NM, 446, 1130) for g in [math.tau * n / 13 for n in range(13)]]
    # the tortoises are doing the can can, but extremely slowly
    for j_, dg in enumerate((-158, -170, -182)):
        c, t_ = fr(dg); s_ = W.unit(np.cross(UP, t_)); b = c + UP * 104; [fill(w, b + W.unit(t_ * math.cos(g) * math.cos(p_) + UP * math.sin(g) * math.cos(p_) - s_ * math.sin(p_)) * 58, W.unit(t_ * math.cos(g) * math.cos(p_) + UP * math.sin(g) * math.cos(p_) - s_ * math.sin(p_)), W.unit(UP * math.cos(g) - t_ * math.sin(g)), (30, 11, 34), W.BLUE if n % 3 == 0 else SWAN, NM, 446, 1130) for p_ in (0.0, 0.62, 1.2) for n in range(9 if p_ < 1 else 4) for g in [math.tau * n / (9 if p_ < 1 else 4)]]; rod(b + UP * 58, b + UP * 104, 22, ANIMALS, NM, 24); ball(b + UP * 122, P(25, 23, 25), ANIMALS, NM, 17, 9); rod(b - UP * 50 - t_ * 20, c, 20, ANIMALS, NM, 28); rod(b - UP * 36 + t_ * 24, b + t_ * 116 + UP * 16, 20, ANIMALS, NM, 30)
    # the kangaroo, and it has stopped, and it is looking at you
    c, t_ = fr(-22); tube(w, [c + UP * 40, c + UP * 100 + t_ * 6, c + UP * 190 + t_ * 16, c + UP * 250 + t_ * 26], [54, 58, 34, 24], ANIMALS, NM, 8, 36); hh = c + UP * 284 + t_ * 30; ball(hh, P(32, 30, 34), ANIMALS, NM, 20, 10); [rod(hh + UP * 22 + X * e * 13, hh + UP * 96 + X * e * 26, 15, W.BLUE, NM, 34) for e in (-1, 1)]; tube(w, [c + UP * 50 - t_ * 30, c + UP * 24 - t_ * 110, c + UP * 14 - t_ * 190], [24, 18, 12], ANIMALS, NM, 5, 34); [rod(c + UP * 20 + X * e * 34 - t_ * 20, c + UP * 12 + X * e * 34 + t_ * 80, 24, ANIMALS, NM, 36) for e in (-1, 1)]
    # the fish are in the tank, and there are some hens, and somebody is practising
    c, t_ = fr(40); s_ = W.unit(np.cross(UP, t_)); [rod(c + t_ * x * 110 + s_ * z * 60, c + t_ * x * 110 + s_ * z * 60 + UP * 170, 13, STAVE, NM, 44) for x in (-1, 1) for z in (-1, 1)]; [fill(w, c + UP * y + t_ * x * 44, UP, t_, (112, 9, 41), W.BLUE, NM, 446, 1130) for y in (6, 168) for x in (-2, -1, 0, 1, 2)]; [ball(c + UP * (50 + 34 * i) + t_ * (-60 + 40 * i), P(25, 17, 11), ANIMALS, NM, 14, 9) for i in range(4)]
    for dg in (92, 104, 116): c, t_ = fr(dg); ball(c + UP * 60, P(42, 34, 38), ANIMALS, NM, 22, 10); rod(c + UP * 78 + t_ * 26, c + UP * 118 + t_ * 40, 20, ANIMALS, NM, 24); fill(w, c + UP * 146 + t_ * 44, W.unit(np.cross(t_, UP)), UP, (30, 12, 24), STAVE, NM, 446, 1130); rod(c + UP * 34, c + UP * 6, 11, STAVE, NM, 22)
    # it is a lake
    for r in range(5):
        R = 90 + 100 * r; k = max(7, round(math.tau * R / 104)); [fill(w, P(math.cos(a) * R, -800 + 16 * math.sin(R / 30.0), math.sin(a) * R), W.unit(UP + 0.4 * math.cos(R / 30.0) * P(math.cos(a), 0, math.sin(a))), P(-math.sin(a), 0, math.cos(a)), (92, 10, math.tau * R / k * 0.9), W.BLUE if (n + r) % 3 == 0 else STAVE, "it was a lake", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k]]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was the swan", "he put them all in", "it had its wings up")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "swan": eye([-300, 200, -1900], [-60, 60, 0], 62),
    "elephant": eye([-350, -150, -1700], [-120, -420, -600], 44),
    "lion": eye([700, -100, -1550], [330, -430, -560], 42),
}
PARTS = {"nucleus": "Druse", "membrane": "Fiddles", "cytoplasm": ("Feather", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "TorchLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Bromeliad", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PassionFlower", "element": "Mass", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Agapornis", "Charge", 4), ("Carnotaurus", "Space", 2), ("Lyrebird", "Mass", 4), ("Cacatua", "Time", 4), ("Opisthocomus", "Time", 4))]
HIVES = []
