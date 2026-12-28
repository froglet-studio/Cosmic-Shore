"""It is a man and he has got two sticks of chocolate.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadabiscuitforlater"
SEED = 3551
NAME = "He Sat Down for Five Minutes and He Was Nearly Home"
DESCRIPTION = "There were three of them, and they had been walking since November, and one of them could not walk any more. And they had put him on the sledge, and he said, leave me, and they said, no. And then they could not pull it any more either. And it was thirty five miles. And somebody had to go and somebody had to stay. And he said, I will go. And he was the biggest, and he was the one who sang. And there was not a tent for him, and there was not a stove, and there was not anything to sleep in. And he had got three biscuits and two sticks of chocolate, and that was it. And he sang a bit. And he went in up to his knees, and then he went in up to the top of his legs. And he had a sit down, and he had two of the biscuits, and he put the other one back in his pocket. And there was ice at the end, and he had not got his spikes, and he did a lot of it on his bottom. And he could see a snow storm coming up behind him. And he got to the hut, and he fell in the door. And the storm came half an hour after that. And a doctor was in, and there were some dogs. And they went and got them both."
SUBJECT = "Tom Crean's solo walk of 35 miles to Hut Point in February 1912 to save Lieutenant Teddy Evans, with Bill Lashly staying behind, at the end of the Terra Nova expedition; three biscuits, two sticks of chocolate."
ORIGIN = {
    "maker": "nobody, it is just how far it was",
    "today": "he can see the hut",
    "needs": "a doctor to be in, and some dogs",
}
SKY, HUT, ICE = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    for r in range(9):                                                        # and there was a snow storm coming up behind him
        for j in range(30 - r):
            a = math.radians(-28 + 236 * j / (29 - r)); R = 560 + 62 * r + 26 * math.sin(j * 0.8 + r * 1.3); p = P(math.cos(a) * R * 1.0, math.sin(a) * R + 40, 60 + 64 * r - 90 * math.sin(j * 0.5 + r))
            if 480 < np.linalg.norm(p) < 1110: fill(w, p, P(-0.5 * math.cos(a), -0.5 * math.sin(a), -1), P(-math.sin(a) + 0.3 * math.cos(a), math.cos(a) + 0.3 * math.sin(a), 0), (52, 13, 96), W.BLUE if (j + r * 2) % 5 == 0 else ICE if r % 3 == 1 else SKY, "there was a snow storm coming up behind him", 446, 1130)
    m0 = P(-110, -560, -470); u_ = W.unit(P(0.22, 1, -0.05)); fw = W.unit(P(0.95, -0.15, -0.35))   # and he was the biggest, and he was the one who sang
    man(w, m0, u_, fw, HUT, 3.3, ((1.2, 1.2), (1.3, 0.8)), 0.8, part="he was the one who sang"); hc = m0 + u_ * 610; hd(hc, 104, W.unit(P(0.7, 0.05, -0.75)), HUT, SKY, "he was the one who sang"); tube(w, [hc + P(-30, -100, -20), hc + P(-170, -90, 30), hc + P(-320, -30, 60), hc + P(-450, -80, 60)], [52, 38, 40, 26], SKY, "he was the one who sang", 8, 46, lambda t, k: W.BLUE if int(t * 14) % 3 == 0 else SKY)
    for r in range(15):                                                       # and he went in up to the top of his legs
        for i in range(-11, 12):
            x = i * 88 + 44 * (r % 2); z = -860 + 118 * r; y = -590 - 0.34 * x - 120 * (x > 420) + 26 * math.sin(i * 1.3 + r * 0.7) - 0.00008 * z * z; p = P(x, y, z)
            if 470 < np.linalg.norm(p) < 1115 and not (np.hypot(x + 110, z + 470) < 70): fill(w, p, P(0.34, 1, 0.12 * math.sin(i + r)), P(1, -0.34, 0), (112, 15, 82), W.BLUE if (i * 3 + r) % 4 == 0 else HUT if (i + 5 * r) % 23 == 0 else ICE, "it was thirty five miles", 446, 1130)
    for n in range(9): c = P(-1000 + 96 * n, -560 + 0.34 * (1000 - 96 * n) - 0, -430 - 10 * (n % 2) * 6); c = P(c[0], -590 - 0.34 * c[0] + 40, c[2]); [fill(w, c + P(0, 0, 30 * e), P(0.34, 1, 0), P(1, -0.34, 0), (26, 12, 62), SKY, "it was thirty five miles", 446, 1130) for e in (-1, 1)] if np.linalg.norm(c) < 1110 and abs(c[0] + 110) > 120 else None
    hx = P(700, -500, -160)                                                   # and he got to the hut
    for i in range(-2, 3):
        for m in range(4): [fill(w, hx + P(76 * i, -90 + 72 * m, 170 * e), P(0, 0, e), X, (66, 22, 72), W.BLUE if m == 3 or (i == 0 and m in (1, 2)) else HUT, "he got to the hut", 446, 1130) for e in (-1, 1) if not (e < 0 and i == 0 and m < 2)]
        for j in range(4): [fill(w, hx + P(76 * i, 186 + 46 * j, e * (190 - 56 * j)), P(0, 1, 0.8 * e), X, (70, 20, 74), W.BLUE if (i + j) % 4 == 0 else SKY, "he got to the hut", 446, 1130) for e in (-1, 1)]
    [fill(w, hx + P(190 * e, -90 + 72 * m, 76 * k), P(e, 0, 0), UP, (72, 22, 66), W.BLUE if m == 3 else HUT, "he got to the hut", 446, 1130) for e in (-1, 1) for m in range(4) for k in (-1, 0, 1) if np.linalg.norm(hx + P(190 * e, -90 + 72 * m, 76 * k)) < 1115]
    tube(w, [hx + P(110, 330, 60), hx + P(110, 440, 60), hx + P(60, 540, 40), hx + P(120, 640, 30)], [28, 28, 50, 62], W.BLUE, "a doctor was in", 8, 46, lambda t, k: ICE if t > 0.5 and k % 2 else W.BLUE); man(w, hx + P(0, -120, -200), UP, P(-0.6, 0, -1), SKY, 1.15, ((0.9, 2.6), (0.6, 0.8)), 0, part="a doctor was in")
    for n in range(5): d_ = P(250 + 92 * n, -760 - 6 * n, -560 + 40 * n); ball(d_, (58, 34, 28), SKY if n % 2 else HUT, "there were some dogs", 22, 11); ball(d_ + P(-62, 32, -6), 25, SKY if n % 2 else HUT, "there were some dogs", 17, 10, lambda q: W.BLUE if q[0] < -0.7 else SKY if n % 2 else HUT); [rod(d_ + P(38 * a, -26, 0), d_ + P(44 * a, -74, 0), 14, W.BLUE, "there were some dogs", 24) for a in (-1, 1)]; tube(w, [d_ + P(54, 16, 0), d_ + P(88, 54, 0), d_ + P(66, 84, 0)], [11, 12, 8], W.BLUE, "there were some dogs", 5, 24)
    ch = P(-700, 520, -420); [fill(w, ch + P(66 * i * math.cos(0.3) + 0, 66 * i * math.sin(0.3) + 70 * m, 0), P(0.1, 0, -1), P(math.cos(0.3), math.sin(0.3), 0), (58, 34, 62), W.BLUE if v else HUT, "two sticks of chocolate", 446, 1130) for v in (0,) for i in range(-2, 3) for m in (0, 1)]; [disc(P(-460 + 14 * n, 760 + 60 * (n % 2), -360 + 0 * n) + P(150 * n, 0, 0), P(0.1, 0.1, -1), 66, HUT, "three biscuits", 28, 18, lambda t: W.BLUE if 0.4 < t < 0.7 else HUT) for n in range(3)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "two sticks of chocolate", "three biscuits", "he was the one who sang", "there were some dogs", "a doctor was in", "he got to the hut")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([0, 60, -2050], [0, -20, 0], 78),
    "hut": eye([760, -120, -1550], [240, -200, -40], 70),
    "storm": eye([-680, 120, -1500], [-60, 0, 0], 74),
}
PARTS = {"nucleus": "Icebloom", "membrane": "Sleddogs", "cytoplasm": ("Snowflake", "streams"), "sky": "Icebergs"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 2), ("Beetle", "Mass", 3))]
HIVES = []
