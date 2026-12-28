"""They have come from Mars, and it is only on the wireless.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadacoldandhehadturneditonhalfwaythrough"
SEED = 3788
NAME = "They Had Said It Was Made Up but That Was at the Start"
DESCRIPTION = "It was a Sunday, and it was the night before Hallowe'en. And there was a man on one side who had a puppet, and it was funny, and everybody listened to that. And then there was a song on it, so they all turned the knob to see what else there was. And on the other side there was some dance music. And a man stopped the music. And he said that there had been some flashes on Mars. And then they had the music again. And then he said that something had come down in a field, and he was there, and you could hear people pushing. And he said, wait a minute. The top is coming off. And he said, it has got eyes. And then there was a noise. And then there was not anything. And it was a play. And there was a young man in a room with a script, and he had got his hands up, and he was making them all wait. And there was a man with a jam jar, and he was unscrewing it in the toilet, because it made the right echo, and that was the space ship. And in a place in New Jersey there was a water tower, on three legs, and some farmers came out in the dark and they shot it. And a man went for the train and he had got his wife's coat on. And people put wet towels round their heads for the gas. And one lady came home and said that it did not matter about the washing up. And the young man said, at the end, it was only us, dressing up in a sheet and jumping out of a bush and saying boo. And it was a quarter to nine. And there were a lot of policemen in the corridor."
SUBJECT = "Orson Welles and the Mercury Theatre's radio play The War of the Worlds, broadcast on 30 October 1938."
ORIGIN = {
    "maker": "a young man in a room with a script",
    "today": "the top is coming off",
    "needs": "a jam jar, and somewhere with the right echo",
}
MARS, TOWN, RADIO = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # it was a water tower, on three legs, and the core is what they thought was in it
    for m in range(6):
        R = 540 - 88 * m; y = 400 + 78 * m; k = max(6, round(math.tau * R / 100)); [fill(w, P(math.cos(a) * R, y, math.sin(a) * R), W.unit(P(math.cos(a) * 0.75, 1, math.sin(a) * 0.75)), W.unit(P(-math.cos(a), 0.9, -math.sin(a))), (math.tau * R / k * 0.9, 13, 108), W.BLUE if (n + m) % 5 == 0 else MARS if m % 2 == 0 or n % 2 else RADIO, "it was a water tower on three legs", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (m % 2)) / k]]
    for y, C_ in ((330, MARS), (-330, MARS)): [fill(w, P(math.cos(a) * 560, y, math.sin(a) * 560), P(math.cos(a), 0, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (57, 17, math.tau * 560 / 38 * 0.9), W.BLUE if n % 6 == 0 else C_, "it was a water tower on three legs", 446, 1130) for n in range(38) for a in [math.tau * n / 38]]
    for n in range(12): a = math.tau * n / 12 + 0.13; rod(P(math.cos(a) * 560, 290, math.sin(a) * 560), P(math.cos(a) * 560, -290, math.sin(a) * 560), 17, W.BLUE if n % 3 == 0 else MARS, "it was a water tower on three legs", 60) if abs(math.cos(a)) > 0.5 or math.sin(a) > 0 else None
    for d_ in (-62, 90, 208):
        a = math.radians(d_ if d_ != -62 else -28); o = P(math.cos(a), 0, math.sin(a)); pt = [o * 540 - UP * 350, o * 700 - UP * 400, o * 760 - UP * 560, o * 770 - UP * 780]; tube(w, pt, [50, 58, 44, 34], MARS, "it was a water tower on three legs", 9, 52, lambda t, k: W.BLUE if k % 4 == 1 else MARS); [fill(w, o * 770 - UP * 800 + P(math.cos(v), 0, math.sin(v)) * 62, UP, P(math.cos(v), 0, math.sin(v)), (44, 16, 80), MARS, "it was a water tower on three legs", 446, 1130) for v in np.linspace(0, math.tau, 5, endpoint=False)]
    for i in range(4): a = math.radians(-125 + 22 * i); s0 = P(math.cos(a) * 520, -350, math.sin(a) * 470); tube(w, [s0, s0 + P(60 * math.sin(2 * i), -90, -60), s0 + P(-50 * math.cos(i), -170, -90), s0 + P(70 * math.sin(i), -240, -150)], [22, 19, 14, 6], RADIO if i % 2 else MARS, "they said that it had got eyes", 6, 40, lambda t, k: W.BLUE if k == 1 else MARS)
    # there was a young man in a room with a script, and he had got his hands up
    c = P(-420, -860, -560); [fill(w, c + P(74 * i, 0, 74 * j_), UP, X, (68, 13, 68), W.BLUE if (i + j_) % 4 == 0 else RADIO, "a young man with a script and he had got his hands up", 446, 1130) for i in range(-3, 4) for j_ in range(-1, 2) if np.linalg.norm(c + P(74 * i, 0, 74 * j_)) < 1120]
    b = c + P(-60, 10, 20); g = W.unit(P(0.7, 0, -0.7)); man(w, b, UP, g, TOWN, 1.65, ((0.8, 2.7), (0.8, 2.7)), 0.3, part="a young man with a script and he had got his hands up"); hd(b + UP * 323, 54, g, W.BLUE, MARS, "a young man with a script and he had got his hands up"); [fill(w, b + g * 60 + UP * (250 - 30 * i) - np.cross(UP, g) * (20 * i - 20), W.unit(g + UP * 0.4 * (i - 1)), UP, (72, 8, 92), W.BLUE, "a young man with a script and he had got his hands up", 446, 1130) for i in range(2)]
    q = c + P(150, 40, -50); rod(q, q + UP * 210, 15, RADIO, "it is only on the wireless", 50); ball(q + UP * 262, P(50, 62, 34), RADIO, "it is only on the wireless", 24, 10, lambda v: W.BLUE if abs(v[1]) < 0.22 else RADIO)
    for i in range(3): R = 90 + 44 * i; [fill(w, q + UP * 262 + P(math.cos(v), math.sin(v), 0) * R - Z * 14 * i, P(math.cos(v), math.sin(v), 0), P(-math.sin(v), math.cos(v), 0), (17, 10, R * 0.16), RADIO if i % 2 else W.BLUE, "it is only on the wireless", 446, 1130) for v in np.linspace(-0.45, 0.95, 9)]
    b = c + P(-190, 10, 60); g = W.unit(P(0.6, 0, -0.8)); man(w, b, UP, g, RADIO, 1.2, ((1.2, 1.5), (1.2, 1.5)), 0.2, part="he was unscrewing a jam jar in the toilet"); hd(b + UP * 235, 40, g, W.BLUE, TOWN, "he was unscrewing a jam jar in the toilet"); tube(w, [b + g * 96 + UP * 130, b + g * 96 + UP * 200], [30, 30], W.BLUE, "he was unscrewing a jam jar in the toilet", 8, 34); disc(b + g * 96 + UP * 214, UP, 34, MARS, "he was unscrewing a jam jar in the toilet", 17, 12)
    # some farmers came out in the dark, and they shot it
    for n, (x, z) in enumerate(((330, -640), (470, -560), (610, -600))):
        b = P(x, -800, z); g = W.unit(P(-0.5, 0, -0.35)); man(w, b, UP, g, (RADIO, TOWN, RADIO)[n], 1.4, ((1.3, 2.4), (1.0, 2.2)), 0.8, part="some farmers came out in the dark and they shot it"); h = b + UP * 274; hd(h, 45, W.unit(g + UP * 0.5 - Z * 0.4), W.BLUE, MARS, "some farmers came out in the dark and they shot it"); disc(h + UP * 38, W.unit(UP - g * 0.2), 76, (TOWN, RADIO, TOWN)[n], "some farmers came out in the dark and they shot it", 28, 10); ball(h + UP * 58, P(38, 30, 38), (TOWN, RADIO, TOWN)[n], "some farmers came out in the dark and they shot it", 16, 9); g0 = b + UP * 220 + g * 50; gd = W.unit(g * 0.45 + UP); rod(g0, g0 + gd * 250, 17, W.BLUE, "some farmers came out in the dark and they shot it", 50); [fill(w, g0 + gd * 290 + (g * math.cos(v) + Z * math.sin(v)) * 26, W.unit(np.cross(gd, g)), W.unit(gd + (g * math.cos(v) + Z * math.sin(v)) * 0.8), (14, 11, 50), RADIO if i % 2 else W.BLUE, "some farmers came out in the dark and they shot it", 446, 1130) for i, v in enumerate(np.linspace(0, math.tau, 6, endpoint=False))]
    # and people put wet towels round their heads, and there were a lot of houses
    for r in range(6): R = 360 + 122 * r; k = round(math.tau * R / 120); [fill(w, P(math.cos(a) * R, -835, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (114, 10, math.tau * R / k * 0.92), W.BLUE if (n * 2 + r) % 7 == 0 else TOWN, "something had come down in a field", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if math.hypot(R, 835) < 1112 and not (a > math.pi and R > 420 and abs(math.cos(a) * R + 420) < 260)]
    for n in range(11):
        a = math.radians(-12 + 20.4 * n); R = 680 if n % 2 else 560; c = P(math.cos(a) * R, -800, math.sin(a) * R); o = P(math.cos(a), 0, math.sin(a)); t = P(-math.sin(a), 0, math.cos(a)); H = 2 + n % 2
        if abs(math.degrees(a) - 90) < 9 or abs(math.degrees(a) - 208) < 9: continue
        for d, e_ in ((-o, t), (o, t), (t, o), (-t, o)): [fill(w, c + d * 66 + e_ * 33 * z + UP * (34 + 66 * m), d, UP, (61, 13, 61), RADIO if m == 0 and z == 1 else W.BLUE if m == 1 and z == -1 else TOWN, "a lady came home and there was the washing up", 446, 1130) for z in (-1, 1) for m in range(H)]
        [fill(w, c + t * 42 * z + UP * (30 + 66 * H + 34), W.unit(t * z + UP * 0.8), W.unit(UP - t * z * 1.25), (142, 12, 104), MARS if n % 2 else RADIO, "a lady came home and there was the washing up", 446, 1130) for z in (-1, 1)]
    for i in range(9): a = math.radians(158 - 17 * i); q = P(math.cos(a) * 830, 200 + 640 * math.sin(a), 420); (ball(q, 20 + 8 * (i % 3), RADIO, "there had been some flashes on Mars", 13, 9) if np.linalg.norm(q) < 1070 else None)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a young man with a script and he had got his hands up", "some farmers came out in the dark and they shot it", "he was unscrewing a jam jar in the toilet", "it was a water tower on three legs")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "studio": eye([-350, -300, -1750], [-430, -660, -560], 46),
    "farmers": eye([500, -250, -1700], [450, -560, -580], 48),
    "tower": eye([1100, -300, -1600], [0, 0, 0], 66),
}
PARTS = {"nucleus": "Tumblers", "membrane": "Signals", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "PassionFlower", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "TorchLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Macaw", "Time", 3), ("Tarsier", "Mass", 4), ("Paradisaea", "Space", 4), ("PeacockSpider", "Charge", 4), ("ViolinBeetle", "Time", 4))]
HIVES = []
