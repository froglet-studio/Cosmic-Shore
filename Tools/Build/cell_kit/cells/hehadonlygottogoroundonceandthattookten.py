"""He is nearly there, and he is going the wrong way.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadonlygottogoroundonceandthattookten"
SEED = 3800
NAME = "He Fell Down Five Times and They Were All Shouting"
DESCRIPTION = "He made cakes, and he was from an island. And he was quite small, and he had a moustache, and he had red shorts on. And it was twenty six miles, and it was the hottest day. And it began at a castle, so that the children could see, and it had a funny bit on the end so that the queen could. And there was a man from Africa who was winning, and then somebody gave him some champagne. And so it was the little man. And he came in at the door, and there were eighty thousand people, and they all stood up. And he had only got to go round, and not even all the way. And he went the wrong way. And they said, no, no, that way. And he looked at them. And his legs had stopped being anything to do with him. And he fell over. And there was a doctor, and there was a man with a big megaphone and a straw hat, and they got him up. And he did a bit more. And he fell over. And that was five times. And it was ten minutes. And you could hear people crying, and they did not know him. And they got hold of his elbow, and he went through the tape. And he lay down. And then an American came in, and he was second. And he said, he was helped. And he was, so they took it off him. And that night they thought that he was dead. And the next day he came back in his good suit. And the queen gave him a cup, and it was gold, and it was bigger than the real one. And nobody can remember who won."
SUBJECT = "Dorando Pietri at the end of the marathon in the London Olympic stadium on 24 July 1908, helped over the line, and Queen Alexandra's cup."
ORIGIN = {
    "maker": "a man who made cakes, and he was from an island",
    "today": "it is ten minutes, and he has not got to the end",
    "needs": "somebody to say which way",
}
GRASS, CROWD, CUP = W.TEAMS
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
    # the queen gave him a cup, and it was gold, and it was bigger than the real one, and the core is in it
    pf = [(470, 150), (500, 60), (506, -40), (494, -140), (462, -240), (410, -330), (330, -410), (230, -470)]
    for m, (R, y) in enumerate(pf):
        k = 30 if m < 5 else 22 if m < 7 else 16; R2, y2 = pf[min(m + 1, 7)]
        [fill(w, P(math.cos(a) * (R + 16), y, math.sin(a) * (R + 16)), W.unit(P(math.cos(a), -0.9 * m / 7, math.sin(a))), W.unit(P(-math.cos(a) * 0.12 * m, -1, -math.sin(a) * 0.12 * m)), (math.tau * R / k * 0.92, 9, 93), W.BLUE if m == 1 or (n % 5 == 0 and m > 3) else CROWD if m == 3 else CUP, "the queen gave him a cup and it was gold", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (m % 2)) / k] if not (math.sin(a) < -0.45 and m < 3)]
    tube(w, [P(0, -480, 0), P(0, -540, 0), P(0, -590, 0), P(0, -640, 0)], [110, 62, 80, 190], CUP, "the queen gave him a cup and it was gold", 15, 46, lambda t, k: W.BLUE if 0.4 < t < 0.6 else CUP)
    [tube(w, [P(500 * e, 110, 0), P(640 * e, 210, 0), P(780 * e, 140, 0), P(780 * e, -30, 0), P(640 * e, -160, 0), P(500 * e, -190, 0)], [34, 38, 40, 38, 34, 30], CUP, "the queen gave him a cup and it was gold", 9, 50, lambda t, k: W.BLUE if k == 2 else CUP) for e in (-1, 1)]
    # there were eighty thousand people, and they all stood up
    for r in range(5):
        R = 740 + 74 * r; y = -560 + 76 * r; k = round(math.radians(240) * R / 96)
        for n in range(k):
            a = math.radians(-30 + 240 * (n + 0.5) / k); q = P(math.cos(a) * R, y, math.sin(a) * R)
            if np.linalg.norm(q + UP * 110) > 1085: continue
            fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (70, 12, 88), W.BLUE if n % 6 == 0 else GRASS, "there were eighty thousand people", 446, 1130); C_ = (CROWD, CROWD, GRASS, CROWD, CUP)[(n * 2 + r) % 5]; o = P(-math.cos(a), 0, -math.sin(a)); fill(w, q + UP * 42, o, UP, (42, 28, 62), C_, "there were eighty thousand people", 446, 1130); ball(q + UP * 94, 21, W.BLUE, "there were eighty thousand people", 17, 9); (fill(w, q + UP * 118, UP, o, (46, 9, 46), C_, "there were eighty thousand people", 446, 1130) if n % 2 else fill(w, q + UP * 104 + P(-math.sin(a), 0, math.cos(a)) * 32, P(-math.sin(a), 0, math.cos(a)), UP, (13, 11, 60), C_, "there were eighty thousand people", 446, 1130))
    # he had only got to go round, and he went the wrong way
    for r in range(6): R = 330 + 112 * r; k = round(math.tau * R / 116); [fill(w, P(math.cos(a) * R, -800 if math.sin(a) < -0.1 or r < 3 else -660, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (104, 11, math.tau * R / k * 0.92), W.BLUE if r == 3 and n % 2 else CUP if r in (4, 5) and n % 3 else CROWD if r in (4, 5) else GRASS, "he had only got to go round", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if math.hypot(R, 800 if math.sin(a) < -0.1 or r < 3 else 660) < 1108]
    # and he fell over
    b = P(-60, -760, -700); ld = W.unit(P(-0.62, 1, -0.12)); g = W.unit(P(-0.9, -0.3, -0.45)); man(w, b, ld, W.unit(g - ld * (g @ ld)), CUP, 1.6, ((1.5, 2.6), (0.4, 0.4)), 0.5, part="and he fell over and that was five times"); h = b + ld * 314; hd(h, 53, W.unit(P(-0.6, 0.1, -0.9)), W.BLUE, CROWD, "and he fell over and that was five times"); [fill(w, h + W.unit(P(-0.6, 0.1, -0.9)) * 54 - UP * 12 + X * 18 * e, W.unit(P(-0.6, 0.1, -0.9)), X, (13, 14, 34), CROWD, "and he fell over and that was five times", 446, 1130) for e in (-1, 1)]; [fill(w, h + UP * 30 + P(math.cos(v), 0.1, math.sin(v)) * 54, P(math.cos(v), 0.2, math.sin(v)), UP, (34, 10, 19), W.BLUE, "and he fell over and that was five times", 446, 1130) for v in np.linspace(0, math.tau, 9, endpoint=False)]; fill(w, b + ld * 210 - Z * 62, W.unit(P(0, 0, -1)), ld, (62, 9, 62), W.BLUE, "and he fell over and that was five times", 446, 1130)
    # there was a doctor, and there was a man with a big megaphone and a straw hat
    b = P(260, -790, -640); g = W.unit(P(-0.95, 0, -0.3)); s_ = np.cross(UP, g); man(w, b, UP, g, CROWD, 1.65, ((1.4, 1.4), (1.0, 2.0)), 0.7, part="a man with a big megaphone and a straw hat"); h = b + UP * 323; hd(h, 53, W.unit(g - Z * 0.4), W.BLUE, CROWD, "a man with a big megaphone and a straw hat"); disc(h + UP * 38, UP, 92, W.BLUE, "a man with a big megaphone and a straw hat", 30, 11); tube(w, [h + UP * 48, h + UP * 86], [54, 52], CUP, "a man with a big megaphone and a straw hat", 10, 36); mg = b + UP * 130 - Z * 90; tube(w, [mg - g * 90 + UP * 30, mg, mg + g * 90 - UP * 40], [18, 38, 72], GRASS, "a man with a big megaphone and a straw hat", 10, 40, lambda t, k: W.BLUE if t > 0.8 else GRASS)
    b = P(-430, -790, -600); g = W.unit(P(0.9, 0, -0.4)); man(w, b, UP, g, GRASS, 1.6, ((1.4, 1.7), (1.3, 1.5)), 0.7, part="there was a doctor and they got him up"); h = b + UP * 314; hd(h, 51, W.unit(g - Z * 0.4), W.BLUE, CROWD, "there was a doctor and they got him up"); tube(w, [h + UP * 36, h + UP * 48, h + UP * 120], [72, 44, 47], CROWD, "there was a doctor and they got him up", 9, 34, lambda t, k: W.BLUE if 0.25 < t < 0.5 else CROWD)
    # and he went through the tape
    for x in (430, 780): rod(P(x, -800, -480 - 0.0 * x), P(x, -540, -480), 20, W.BLUE, "and he went through the tape", 50); ball(P(x, -516, -480), 24, CUP, "and he went through the tape", 14, 9)
    [fill(w, P(430 + 350 * (i + 0.5) / 7, -590 - 30 * math.sin(math.pi * (i + 0.5) / 7), -486), -Z, X, (22, 9, 46), CUP if i % 2 else W.BLUE, "and he went through the tape", 446, 1130) for i in range(7)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and he fell over and that was five times", "a man with a big megaphone and a straw hat", "there was a doctor and they got him up", "and he went through the tape")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "fall": eye([-50, -350, -1750], [-60, -590, -660], 44),
    "crowd": eye([-700, 300, -1500], [100, -300, 500], 64),
    "cup": eye([1300, 350, -1500], [0, -80, 0], 62),
}
PARTS = {"nucleus": "Bones", "membrane": "Signals", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Pitaya", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Lemon", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Torpedo", "Time", 4), ("Firefish", "Mass", 4), ("Heterocentrotus", "Space", 4), ("Cockroach", "Time", 4), ("Wobbegong", "Charge", 4))]
HIVES = []
