"""It is a bridge and it does not go to the other side.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "youcouldlookdownbetweentheplanksandtherewasthesea"
SEED = 3754
NAME = "It Was So You Could Get Off and Then Nobody Went Away"
DESCRIPTION = "It was very shallow. And you came on the boat, and the boat could not get in, and a man carried you, and he had wet trousers, and it was sixpence, and if you were a big lady it was two men. So they built a bridge that did not go to the other side. It went out and out, and it was only so that you could get off. And then they noticed that people had got off, and they had not gone away. And they were walking up and down on it. And they had hats on, and there was a wind. And you could look down between the planks, and there was the sea, and it was green, and it was going about underneath you. And somebody put a chair on it. And somebody put a band on it. And then there was a theatre, and it was right at the end, and it had onions on the roof, and when there was a storm the actors had to shout. And it got a little train. And it was a mile and a third long. And there was a boat that did not look, and it went straight through the middle, and there was a man on the end with his supper. And another one burned, and another one burned. And they mended it. And there is a clock, and there is a man who guesses how heavy you are. And it does not go anywhere. And everybody goes to the end, and they touch the rail, and they come back."
SUBJECT = "The seaside pleasure pier, from Ryde in 1814 to Southend's mile and a third."
ORIGIN = {
    "maker": "somebody tired of being carried through the sea by a man",
    "today": "you can get off now, and nobody has",
    "needs": "a mile and a third more",
}
SEA, PIER, LAMPS = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # they built a bridge that did not go to the other side
    for n in range(31):
        z = -960 + 66 * n
        for i in range(-3, 4):
            q = P(62 * i, -452, z)
            if np.linalg.norm(q) < 1110: fill(w, q, UP, X, (30 if n % 2 else 57, 14, 59), W.BLUE if (n * 2 + i) % 9 == 0 else PIER if n % 4 else LAMPS, "you could look down between the planks", 446, 1130)
        for e in (-1, 1):
            q = P(236 * e, -404, z)
            if np.linalg.norm(q) < 1100: fill(w, q, X, UP, (12, 12, 76), LAMPS, "they touch the rail and they come back", 446, 1130); fill(w, q + UP * 48, UP, Z, (22, 14, 62), W.BLUE if n % 3 == 0 else LAMPS, "they touch the rail and they come back", 446, 1130)
    for n in range(11):
        z = -900 + 180 * n
        for e in (-1, 0, 1):
            A = P(190 * e, -470, z); B = P(214 * e, -800, z); 
            if np.linalg.norm(B) < 1110: rod(A, B, 26, PIER, "it went out and out", 58)
        if np.linalg.norm(P(200, -780, z)) < 1100: [rod(P(-190 * e, -500, z), P(200 * e, -760, z), 14, W.BLUE, "it went out and out", 56) for e in (-1, 1)]
    # and there was the sea, and it was green, and it was going about underneath
    for r in range(9):
        R = 250 + 100 * r; k = round(math.tau * R / 122)
        for n in range(k): a = math.tau * (n + 0.5 * (r % 2)) / k; y = -690 + 40 * math.sin(4 * a + 1.4 * r); q = P(math.cos(a) * R, y, math.sin(a) * R); fill(w, q, W.unit(UP + 0.4 * P(math.cos(4 * a + r), 0, math.sin(3 * a))), P(-math.sin(a), 0, math.cos(a)), (92, 11, 114), W.BLUE if math.sin(4 * a + 1.4 * r) > 0.72 else SEA, "it was green and it was going about underneath", 446, 1130) if np.linalg.norm(q) < 1110 else None
    # there was a theatre right at the end, and it had onions on the roof
    for sx in (-1, 1): [fill(w, P(sx * 330, -420 + 62 * m, 640 + 62 * j_), X * sx, UP, (57, 14, 57), W.BLUE if m % 2 and j_ % 2 else PIER, "it had onions on the roof", 446, 1130) for m in range(7) for j_ in range(-3, 4) if np.linalg.norm(P(330, -420 + 62 * m, 640 + 62 * j_)) < 1100]
    for i in range(-5, 6): [fill(w, P(62 * i, -420 + 62 * m, 450), -Z, UP, (57, 14, 57), LAMPS if m == 6 else W.BLUE if m % 2 and i % 2 else PIER, "it had onions on the roof", 446, 1130) for m in range(9) if not (abs(i) < 2 and m < 3)]
    def onion(c, R, C_):
        for m in range(9): z = m / 8; rr = R * (math.sin(math.pi * (0.24 + 0.62 * z)) ** 0.8 * (1 - 0.55 * max(0, z - 0.55) / 0.45) if z < 0.95 else 0.16); k = max(5, round(math.tau * rr / 42)); [fill(w, c + UP * R * 1.9 * z + P(math.cos(v), 0, math.sin(v)) * rr, W.unit(P(math.cos(v), 0, math.sin(v)) + UP * (z - 0.4)), P(-math.sin(v), 0, math.cos(v)), (R * 0.22, 12, math.tau * rr / k * 0.9), W.BLUE if (n + m) % 6 == 0 else C_, "it had onions on the roof", 446, 1130) for n, v in enumerate(np.linspace(0, math.tau, k, endpoint=False))]
        rod(c + UP * R * 2.0, c + UP * R * 2.8, 11, LAMPS, "it had onions on the roof", 34)
    onion(P(0, 160, 560), 170, LAMPS); onion(P(-280, 90, 520), 92, SEA); onion(P(280, 90, 520), 92, SEA)
    # they had hats on, and there was a wind, and nobody had gone away
    rr_ = [(-150, -770, 0.4), (120, -740, 2.6), (-90, -620, 1.4), (160, -520, 4.0), (-170, 330, 0.8), (150, 390, 2.0)]
    for n, (x, z, h_) in enumerate(rr_):
        b = P(x, -440, z); g = P(math.cos(h_), 0, -math.sin(h_)); C_ = (PIER, SEA, LAMPS)[n % 3]; man(w, b, UP, g, C_, 1.25, ((0.6, 2.4 if n % 2 else 0.7), (0.4, 0.6)), 0.4, part="they had hats on and there was a wind"); h = b + UP * 245; hd(h, 42, g, W.BLUE, C_, "they had hats on and there was a wind"); H_ = h + UP * (54 if n % 3 else 150) + (P(90, 0, 0) if n % 3 == 0 else P(0, 0, 0)); ti = W.unit(UP + P(0.5, 0, 0) * (n % 3 == 0)); disc(H_, ti, 68, LAMPS if C_ is not LAMPS else PIER, "they had hats on and there was a wind", 26, 10); ball(H_ + ti * 20, P(36, 28, 36), LAMPS if C_ is not LAMPS else PIER, "they had hats on and there was a wind", 19, 9)
    # there were lamps all the way along, on strings
    for e in (-1, 1):
        last = None
        for n in range(6):
            z = -760 + 270 * n; q = P(300 * e, -440, z); top = P(300 * e, -110, z)
            if np.linalg.norm(q) > 1080: continue
            tube(w, [q, top], [15, 11], PIER, "there were lamps on strings", 6, 48); ball(top + UP * 34, 30, W.BLUE, "there were lamps on strings", 19, 9)
            if last is not None: [ball(last + (top - last) * (i + 0.5) / 6 - UP * 74 * math.sin(math.pi * (i + 0.5) / 6), 13, (LAMPS, SEA, W.BLUE)[i % 3], "there were lamps on strings", 12, 7) for i in range(6)]
            last = top
    # there was a boat that did not look, and it went straight through the middle
    c = P(620, -600, -250); f = W.unit(P(-0.97, 0, 0.2)); s_ = np.cross(UP, f)
    for m in range(4): [fill(w, c + f * (-250 + 500 * (i + 0.5) / 9) + s_ * e * (34 + 16 * m) * math.sin(math.pi * (0.14 + 0.84 * (i + 0.5) / 9)) ** 0.7 * 1.5 + UP * (30 * m), W.unit(s_ * e - UP * 0.35), f, (29, 14, 52), W.BLUE if m == 3 else LAMPS if m == 0 else PIER, "a boat that did not look", 446, 1130) for i in range(9) for e in (-1, 1)]
    tube(w, [c + UP * 100 - f * 40, c + UP * 260 - f * 60], [40, 36], LAMPS, "a boat that did not look", 9, 40, lambda t, k: W.BLUE if k == 2 else LAMPS); [ball(c + UP * (300 + 46 * i) - f * (70 + 40 * i), 26 + 7 * i, W.BLUE, "a boat that did not look", 22, 9) for i in range(5)]
    # and you could be carried, for sixpence, and he had wet trousers
    b = P(-600, -700, -520); g = W.unit(P(0.7, 0, -0.6)); s_ = np.cross(UP, g); man(w, b, UP, g, SEA, 1.7, ((1.3, 1.4), (1.3, 1.4)), 0.4, part="a man carried you and it was sixpence"); hd(b + UP * 333, 56, g, W.BLUE, SEA, "a man carried you and it was sixpence"); q = b + g * 130 + UP * 260; tube(w, [q - s_ * 120, q - s_ * 40, q + s_ * 60], [40, 66, 54], LAMPS, "a man carried you and it was sixpence", 10, 36, lambda t, k: W.BLUE if t < 0.2 else LAMPS); hd(q + s_ * 150 + UP * 40, 44, W.unit(g + UP * 0.5), W.BLUE, LAMPS, "a man carried you and it was sixpence", long=1); disc(q + s_ * 170 + UP * 84, W.unit(UP + s_ * 0.5), 74, PIER, "a man carried you and it was sixpence", 28, 10)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "they had hats on and there was a wind", "it had onions on the roof", "a boat that did not look", "a man carried you and it was sixpence")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "pier": eye([-420, 60, -1750], [0, -250, 0], 60),
    "theatre": eye([-200, 0, -500], [60, 60, 620], 84),
    "carried": eye([-800, -300, -1600], [-560, -500, -520], 48),
}
PARTS = {"nucleus": "Paddlesteamer", "membrane": "Buoys", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Liverwort", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "SeaPalm", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.42},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cucumaria", "Charge", 4), ("FeatherStar", "Time", 4), ("Calopteryx", "Space", 4), ("Macrochelys", "Mass", 4), ("TreeFrog", "Mass", 4))]
HIVES = []
