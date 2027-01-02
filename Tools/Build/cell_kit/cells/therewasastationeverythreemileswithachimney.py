"""It is a train and it has not got an engine, it has got a pipe.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "therewasastationeverythreemileswithachimney"
SEED = 3772
NAME = "It Was So Quiet and Then the Rats Found the Leather"
DESCRIPTION = "There was a man with a very tall hat, and he did not like smoke. And he had an idea, and it was to have a train without an engine. And there was a pipe, and it went all the way along in between the rails, and it was as big as a bucket. And there were some engines, but they were in houses, and they sucked. And the train had a thing that went down into the pipe, and it got sucked along. And it was lovely. It did not make a noise. And there was not any smuts. And it went as fast as a swallow, by the sea, and people had their windows down. And there had to be a slit all along the top, for the thing to go in, and there had to be a flap on it, and it was leather. And there were men who had to walk along behind and rub it with fat, so that it would stay shut. And in the winter it froze, and it was like a board. And in the summer it dried up and it cracked. And then there were the rats. And somebody had told them. And they came down out of the cliffs at night, and they ate the fat. And then they ate the leather. And in the morning they were still in the pipe. And a man started the engine. And the first thing that came through was not the train. And it was less than a year. And they had to say that it was over. And the houses with chimneys are still there. And one of them is a yacht club. And nobody has told the rats that it has stopped."
SUBJECT = "Isambard Kingdom Brunel's South Devon atmospheric railway of 1847 to 1848, with its suction pipe, leather flap and pumping houses."
ORIGIN = {
    "maker": "a man with a very tall hat who did not like smoke",
    "today": "it is the morning, and here comes something",
    "needs": "some more fat, and not so nice this time",
}
PIPE, SEA, RATS = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # there was a pipe, and it went all the way along, and the core is in it, and you can look in at the end
    for i in range(15):
        z = -640 + 88 * i; R = 560
        for n in range(20):
            v = math.tau * (n + 0.5) / 20 + math.pi / 2; 
            if n in (0, 19) and i > 1: continue
            o = X * math.cos(v) + UP * math.sin(v); q = o * R + Z * z; (fill(w, q, -o, Z, (math.tau * R / 20 * 0.92, 11, 82), W.BLUE if i in (0, 1) and n % 2 or (n * 3 + i) % 9 == 0 else RATS if i == 0 else PIPE, "it went all the way along in between the rails", 446, 1130) if np.linalg.norm(q) < 1080 else None)
    # there had to be a flap on it, and it was leather, and the rats ate it
    for i in range(13):
        z = -460 + 88 * i; bite = i in (2, 5, 6, 9); [fill(w, P((38 + 62 * j_) * e, 566 + 34 * j_ * (1.6 if bite else 0.3), z), W.unit(P(-0.5 * e if bite else 0, 1, 0)), Z, (58, 12, 82), W.BLUE if (i + j_) % 5 == 0 else SEA, "there had to be a flap on it and it was leather", 446, 1130) for e in (-1, 1) for j_ in range(2) if not (bite and j_ == 0 and e == 1)]
    # and then there were the rats
    def rat(c, f, u, k_, C_=RATS):
        s_ = np.cross(u, f); tube(w, [c - f * 78 * k_, c - f * 20 * k_, c + f * 50 * k_, c + f * 104 * k_], [44 * k_, 54 * k_, 42 * k_, 14 * k_], C_, "and then there were the rats", 9, 36, lambda t, k: W.BLUE if k == 2 else C_)
        [disc(c + f * 48 * k_ + u * 48 * k_ + s_ * 30 * k_ * e, W.unit(f + u * 0.4), 25 * k_, SEA, "and then there were the rats", 16, 9) for e in (-1, 1)]; [ball(c + f * 84 * k_ + u * 24 * k_ + s_ * 19 * k_ * e, 9, W.BLUE, "and then there were the rats", 8, 7) for e in (-1, 1)]
        tube(w, [c - f * 80 * k_, c - f * 150 * k_ + s_ * 40 * k_, c - f * 230 * k_ - s_ * 20 * k_, c - f * 290 * k_ + s_ * 40 * k_], [13, 10, 8, 5], SEA, "and then there were the rats", 5, 32)
    for n, (x, y, z, fx, fz, k_) in enumerate(((-250, -455, -500, 0.6, -0.8, 1.25), (150, -470, -590, -0.4, -0.9, 1.4), (360, -370, -420, -0.8, -0.6, 1.0), (-30, -480, -300, 0.2, -1, 1.0), (-400, -330, -640, 0.9, -0.3, 0.9))): rat(P(x, y, z), W.unit(P(fx, 0, fz)), UP, k_)
    for n, (x, z, a) in enumerate(((-120, -330, 0.3), (110, 60, 2.6), (-90, 330, 1.2))): rat(P(x, 668, z), P(math.cos(a), 0, math.sin(a)), UP, 0.95)
    # the train goes over the top, by the sea, and people had their windows down
    c = P(0, 760, 420); 
    for e in (-1, 1): [fill(w, P(190 * e, 640, -520 + 96 * i), UP, Z, (26, 26, 88), PIPE if i % 3 else W.BLUE, "it was lovely and it did not make a noise", 446, 1130) for i in range(13) if np.linalg.norm(P(190 * e, 640, -520 + 96 * i)) < 1090]
    for i in range(6):
        z = 190 + 84 * i
        for e in (-1, 1): [fill(w, P(140 * e, 720 + 62 * m, z), X * e, Z, (58, 12, 78), SEA if m == 1 and i % 2 else W.BLUE if m == 1 else RATS, "people had their windows down", 446, 1130) for m in range(3) if np.linalg.norm(P(140 * e, 720 + 62 * m, z)) < 1100]
        fill(w, P(0, 900, z), UP, Z, (250, 12, 78), W.BLUE if i % 2 else RATS, "people had their windows down", 446, 1130) if np.linalg.norm(P(0, 900, z)) < 1050 else None
    for m in range(3): [fill(w, P(62 * j_, 720 + 62 * m, 142), -Z, UP, (57, 12, 58), SEA if m == 1 and j_ else RATS, "people had their windows down", 446, 1130) for j_ in (-2, -1, 0, 1, 2) if abs(j_) < 3]
    # the engines were in houses with a chimney, and they sucked
    for e in (-1, 1):
        for g_, z in enumerate((-120, 420)):
            H = P(840 * e, -330, z)
            for m in range(5): [fill(w, H + d * (110 if abs(d[0]) > 0.5 else 110) + np.cross(UP, d) * 74 * j_ + UP * 76 * m, d, UP, (69, 13, 72), SEA if m == 2 and j_ == 0 else W.BLUE if (m + j_) % 4 == 0 else PIPE if g_ else RATS, "they were in houses and they sucked", 446, 1130) for d in (X, -X, Z, -Z) for j_ in (-1, 0, 1) if 600 < np.linalg.norm(H + d * 110 + np.cross(UP, d) * 74 * j_ + UP * 76 * m) < 1100]
            tw = H + P(-60 * e, 330, 0); tube(w, [tw, tw + UP * 300], [46, 34], RATS if g_ else PIPE, "they were in houses and they sucked", 9, 44, lambda t, k: W.BLUE if t > 0.88 else (RATS if g_ else PIPE))
    # and there was a man who had to walk along and rub it with fat
    b = P(330, 480, -560); g = W.unit(P(-0.9, 0, 0.3)); man(w, b, UP, g, SEA, 1.25, ((1.3, 0.8), (1.1, 0.7)), 0.6, part="rub it with fat so that it would stay shut"); hd(b + UP * 245, 42, W.unit(g - UP * 0.3), W.BLUE, PIPE, "rub it with fat so that it would stay shut"); q = b + g * 120 + UP * 30; tube(w, [q, q + UP * 62], [30, 38], PIPE, "rub it with fat so that it would stay shut", 8, 30, lambda t, k: W.BLUE if t > 0.6 else PIPE)
    # it went by the sea
    for r in range(5):
        for i in range(17): x = -1040 + 130 * i; z = -620 + 130 * r * 1.6; y = -720 + 22 * math.sin(x / 110 + r); q = P(x, y, z); (fill(w, q, W.unit(P(-0.2 * math.cos(x / 110 + r), 1, 0)), X, (122, 10, 119), W.BLUE if (i * 2 + r) % 5 == 0 else SEA, "it went as fast as a swallow by the sea", 446, 1130) if np.linalg.norm(q) < 1105 else None)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and then there were the rats", "people had their windows down", "rub it with fat so that it would stay shut", "they were in houses and they sucked")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "rats": eye([0, -250, -1650], [0, -450, -480], 46),
    "top": eye([-250, 1100, -1300], [0, 660, 0], 58),
    "side": eye([1500, 500, -1400], [300, 100, 100], 60),
}
PARTS = {"nucleus": "Waterwheel", "membrane": "Buoys", "cytoplasm": ("Grain", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Ginkgo", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fox", "Time", 2), ("Dachshund", "Mass", 4), ("Seal", "Mass", 2), ("Gull", "Space", 4), ("Dryocopus", "Charge", 4))]
HIVES = []
