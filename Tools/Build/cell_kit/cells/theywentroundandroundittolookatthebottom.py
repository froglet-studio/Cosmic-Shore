"""It has got a sledge on its back, and it is upside down.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theywentroundandroundittolookatthebottom"
SEED = 3745
NAME = "They Went Under the Top of the World and Had Chops"
DESCRIPTION = "There was a man, and he had an idea about going underneath. And everybody else had gone over the top of it with dogs, and it had not been very nice. And he got a boat that the navy was going to throw away, and it was one dollar. And he gave it a sort of moustache on the front, and a sledge on its back, upside down, so that it could slide along under the ice like a fly on the ceiling. And it had a drill to go up through with, so you could put your head out. And they had a grandson of the man who made it up to come and smash the bottle, and he smashed it, and there was only ice in it. And off they went. And there were twenty of them, and it dripped. And it was so cold inside that it dripped and then it stopped dripping. And everything that could fall off had fallen off. And they got to the edge of it, and they looked, and it was all green. And they said, you know we have not got any rudders. And he said, we will just go under a little way. And there was a noise, and nobody in the whole world had heard it before, and it was ice, going along your roof. And they had an organ, and nobody played it. And they came back, and they had only been under a bit. And they gave her a decent funeral, in a fjord. And it was twenty seven years, and one did it, and it had a juke box."
SUBJECT = "Hubert Wilkins and the submarine Nautilus of 1931, the first attempt to go under the Arctic ice to the North Pole."
ORIGIN = {
    "maker": "a man with an idea about going underneath",
    "today": "a little way, and there is a noise on the roof",
    "needs": "some rudders, they seem to have come off",
}
ICE, BOAT, DARK = W.TEAMS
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
    # it was all ice, and you are underneath it
    for r in range(9):
        R = 60 + 118 * r; k = max(5, round(math.tau * R / 118))
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; h_ = 560 + 60 * math.sin(3 * a + r) + 36 * math.sin(7 * a - 2 * r) - 16 * r; q = P(math.cos(a) * R, h_, math.sin(a) * R)
            if np.linalg.norm(q) < 1100: fill(w, q, W.unit(UP + 0.28 * P(math.sin(5 * a + r), 0, math.cos(4 * a - r))), P(-math.sin(a), 0, math.cos(a)), (106, 20, 107), W.BLUE if (n * 2 + r) % 5 == 0 else DARK if (n + r) % 7 == 0 else ICE, "it was ice going along your roof", 446, 1130)
            if (n * 3 + r) % 4 == 0 and r > 2 and np.linalg.norm(q) < 1080 and not (q[2] < -300 and abs(q[0]) < 330): L = 90 + 70 * ((n * 0.618) % 1); tube(w, [q - UP * 14, q - UP * L * 0.5, q - UP * L], [34, 21, 8], ICE if n % 2 else W.BLUE, "it was all green underneath", 6, 40)
    # he had a boat that the navy was going to throw away, and it had got a sledge on its back
    ax = W.unit(P(1, 0.10, -0.22)); s_ = W.unit(np.cross(UP, ax)); u_ = np.cross(ax, s_); u_ = u_ if u_[1] > 0 else -u_; c = P(0, -190, -610); N = 26
    for m in range(N):
        t = -1 + 2 * (m + 0.5) / N; rr = 118 * (1 - abs(t) ** 2.6) ** 0.5 + 8; bend = P(0, 0, 230 * t * t); q0 = c + ax * 620 * t + bend; k = 14
        for n in range(k):
            v = math.tau * (n + 0.5 * (m % 2)) / k; o = u_ * math.sin(v) + s_ * math.cos(v); 
            if m % 5 == 2 and abs(o @ s_ - (-1 if s_[2] > 0 else 1)) < 0.25: fill(w, q0 + o * rr, o, ax, (26, 16, 26), DARK, "there were twenty of them and it dripped", 446, 1130); continue
            fill(w, q0 + o * rr, o, ax, (math.tau * rr / k * 0.92, 13, 45), W.BLUE if m % 7 == 0 else BOAT, "one dollar and it dripped", 446, 1130)
    for e in (-1, 1): [fill(w, c + ax * 620 * t + P(0, 0, 230 * t * t) + u_ * (172 - 40 * t * t * (abs(t) > 0.6)) + s_ * 54 * e, u_, ax, (22, 18, 56), DARK if n % 5 else W.BLUE, "it had a sledge on its back upside down", 446, 1130) for n in range(19) for t in [-0.78 + 1.56 * n / 18]]
    for n in range(9): t = -0.7 + 1.4 * n / 8; q = c + ax * 620 * t + P(0, 0, 230 * t * t) + u_ * 146; fill(w, q, ax, u_, (118, 12, 34), DARK, "it had a sledge on its back upside down", 446, 1130)
    tw = c + u_ * 120 - ax * 60; tube(w, [tw, tw + u_ * 56], [64, 54], BOAT, "one dollar and it dripped", 11, 36, lambda t, k: W.BLUE if t > 0.5 else BOAT)
    # it had a sort of a moustache on the front, and a drill, so you could put your head out
    nose = c + ax * 636 + P(0, 0, 230); [fill(w, nose + s_ * e * (30 + 34 * m) - ax * (6 * m * m) + u_ * 7 * m, ax, s_ * e, (20, 14, 38), DARK, "a sort of a moustache on the front", 446, 1130) for e in (-1, 1) for m in range(4)]
    dr = c + ax * 250 + P(0, 0, 40) + u_ * 116; rod(dr, dr + UP * 460, 24, DARK, "a drill to go up through with", 44); [fill(w, dr + UP * (70 + 15 * n) + P(math.cos(n * 0.7), 0, math.sin(n * 0.7)) * 34, W.unit(UP + P(-math.sin(n * 0.7), 0, math.cos(n * 0.7)) * 0.4), P(-math.sin(n * 0.7), 0, math.cos(n * 0.7)), (30, 9, 26), W.BLUE if n % 3 == 0 else BOAT, "a drill to go up through with", 446, 1130) for n in range(27)]
    # and the rudders had come off, and they were on the bottom, looking up
    for n, (x, z, v) in enumerate(((-330, -640, 0.5), (190, -700, 2.2))): q = P(x, -640 + 30 * n, z); d = P(math.cos(v), 0.3, math.sin(v)); d = W.unit(d); nn = W.unit(np.cross(d, UP)); [fill(w, q + d * 52 * i + np.cross(nn, d) * 52 * j_, nn, d, (49, 14, 49), DARK if (i + j_) % 3 else W.BLUE, "you know we have not got any rudders", 446, 1130) for i in range(-1, 2 + n) for j_ in range(-1, 2) if not (i == 1 and j_ == 1)]
    for r in range(5): R = 440 + 128 * r; k = round(math.tau * R / 140); [fill(w, P(math.cos(a) * R, -740 + 40 * math.sin(4 * a + r), math.sin(a) * R), W.unit(UP + 0.3 * P(math.sin(3 * a), 0, math.cos(5 * a))), P(-math.sin(a), 0, math.cos(a)), (118, 13, 128), W.BLUE if (n + r) % 5 == 0 else DARK if (n + 2 * r) % 3 else ICE, "a decent funeral in a fjord", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if math.hypot(R, 760) < 1110]
    # and nobody in the whole world had heard it before, only these
    for n in range(5):
        a = math.radians(20 + 36 * n); q = P(math.cos(a) * 760, -120 + 110 * (n % 3), math.sin(a) * 760); f = W.unit(P(-math.sin(a), 0.12 * (n % 3 - 1), math.cos(a))) * (1 if n % 2 else -1); u = np.cross(UP, f); tube(w, [q + f * 170, q + f * 120, q + f * 20, q - f * 110, q - f * 190], [26, 62, 82, 46, 14], BOAT if n % 2 == 0 else ICE, "somebody else was there already", 11, 42, lambda t, k: W.BLUE if t < 0.14 else BOAT if n % 2 == 0 else ICE); [fill(w, q - f * 226 + u * e * 34, W.unit(UP), W.unit(u * e - f * 0.7), (32, 12, 74), DARK, "somebody else was there already", 446, 1130) for e in (-1, 1)]; tube(w, [q + f * 176, q + f * 420 + UP * 24], [11, 5], W.BLUE, "somebody else was there already", 5, 48)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it had a sledge on its back upside down", "a drill to go up through with", "a sort of a moustache on the front", "you know we have not got any rudders")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "boat": eye([-250, -60, -1850], [0, -160, -560], 60),
    "under": eye([-200, -560, -1150], [60, 260, -100], 82),
    "others": eye([300, 0, 1500], [0, -60, 600], 66),
}
PARTS = {"nucleus": "Nautilus", "membrane": "Icicles", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "WindPine", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Spruce", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
    {"species": "GlacierMouse", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.4},
    {"species": "Holly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Narwhal", "Charge", 2), ("YetiCrab", "Time", 4), ("Walrus", "Mass", 1), ("Elasmotherium", "Space", 2), ("Moose", "Mass", 2))]
HIVES = []
