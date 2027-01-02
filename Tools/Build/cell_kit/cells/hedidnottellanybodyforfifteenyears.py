"""There are a lot of people in the wood and they are all made of plates.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hedidnottellanybodyforfifteenyears"
SEED = 3759
NAME = "He Had Been Mending the Road and He Had Kept the Bits"
DESCRIPTION = "They were building a new town, and it was going to be very straight. And they knocked down twenty villages to put it on. And there was a man, and his job was the road, and he had a bicycle. And there were broken plates everywhere, and cups with no handles, and bangles, and the tops of the electric light. And he thought that it was a pity. So he put them on the back of his bicycle. And there was a wood, and nobody was allowed to go in it. And he went in it, every night, when he had had his tea, and he had a fire made out of old tyres so that he could see. And he made a king. And he made some people to go with the king. And he made a lot of geese, and some monkeys, and some ladies with bangles all the way up, and he made a waterfall. And it was fifteen years. And he had not said anything to anybody, only to his wife, and she had wondered. And then some men came to cut down the bushes, and they walked round a corner. And there were two thousand people looking at them. And they went and got the important ones, and they said, this is not allowed. And then they looked at it. And they did not say anything for a bit. And they gave him fifty men, and they said, carry on. And he had to have a sign up. And it says, please leave your broken plates here."
SUBJECT = "Nek Chand's Rock Garden of Chandigarh, statues of broken crockery and bangles made in secret from 1957 and found in 1975."
ORIGIN = {
    "maker": "a man with a bicycle, and a road to mend",
    "today": "it is night time, and he is putting the bangles on",
    "needs": "another cup, and it does not matter if it has a handle",
}
KING, PLATES, WOOD = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # he made some people to go with the king, and they stand all round, up the bank
    PT_ = "he made some people to go with the king"
    for r in range(4):
        R = 560 + 120 * r; y = -560 + 170 * r; k = round(math.radians(250) * R / 128)
        for n in range(k):
            a = math.radians(-35 + 250 * (n + 0.5) / k); o = P(math.cos(a), 0, math.sin(a)); t = P(-math.sin(a), 0, math.cos(a)); fill(w, o * R + UP * y, UP, t, (112, 14, math.radians(250) * R / k * 0.92), W.BLUE if (n + r) % 4 == 0 else WOOD, "there was a wood", 446, 1130)
            if r == 3 and n % 2: continue
            b = o * R + UP * (y + 14); C_ = (PLATES, KING, PLATES, WOOD)[(n + r) % 4]; arms = [((0.5, 2.7), (0.5, 2.7)), ((0.9, 1.4), (0.2, 0.4)), ((0.3, 2.9), (0.6, 0.7))][(n * 2 + r) % 3]; k_ = 0.72
            for m in range(5): q = b + UP * (14 + 24 * m); rr = (30, 26, 22, 25, 28)[m]; [fill(w, q + P(math.cos(v), 0, math.sin(v)) * rr, P(math.cos(v), 0, math.sin(v)), UP, (math.tau * rr / 5 * 0.86, 9, 21), W.BLUE if m == 2 else C_, PT_, 446, 1130) for v in np.linspace(0, math.tau, 5, endpoint=False) + a]
            for e, (fo, up) in zip((-1, 1), arms): s0 = b + UP * 112 + t * 34 * e; fill(w, s0 - o * 20 * fo + UP * 34 * (up - 1.4), t * e, W.unit(-o * fo * 0.6 + UP * (up - 1.4)), (15, 12, 74), C_, PT_, 446, 1130)
            h = b + UP * 160; [fill(w, h + q * 21, q, W.tangent_pair(q)[0], (19, 8, 19), W.BLUE, PT_, 446, 1130) for q in W.fibonacci(9)]; fill(w, h + UP * 30, UP, t, (34, 10, 34), KING if C_ is not KING else PLATES, PT_, 446, 1130)
    # and he made a king, and he had a cloak made of plates
    c = P(-540, -430, -420); g = W.unit(P(0.45, 0, -1)); s_ = np.cross(UP, g); man(w, c, UP, g, KING, 2.2, ((0.9, 1.3), (0.8, 2.3)), 0.0, part="he made a king"); h = c + UP * 432; hd(h, 78, g, W.BLUE, KING, "he made a king")
    for n in range(12): v = math.tau * n / 12; o = P(math.cos(v), 0, math.sin(v)); fill(w, h + UP * 72 + o * 72, o, UP, (30, 12, 64 if n % 2 else 38), PLATES if n % 2 else W.BLUE, "he made a king", 446, 1130)
    for m in range(6): [disc(c + UP * (330 - 58 * m) - g * (84 + 10 * m) + s_ * (62 + 6 * m) * i, -g, 27, PLATES if (i + m) % 2 else WOOD, "broken plates everywhere", 24, 8, lambda t: W.BLUE if t < 0.4 else PLATES if (i + m) % 2 else WOOD) for i in (-1, 0, 1)]
    # he had a bicycle and he put them on the back of it
    c = P(300, -560, -640); f = W.unit(P(-1, 0, -0.35)); s_ = np.cross(UP, f)
    for e in (-1, 1): q = c + f * 128 * e; [fill(w, q + (f * math.cos(v) + UP * math.sin(v)) * 82, f * math.cos(v) + UP * math.sin(v), -f * math.sin(v) + UP * math.cos(v), (15, 13, math.tau * 82 / 16 * 0.9), PLATES, "he had a bicycle", 446, 1130) for v in np.linspace(0, math.tau, 16, endpoint=False)]; [rod(q + (f * math.cos(v) + UP * math.sin(v)) * 10, q + (f * math.cos(v) + UP * math.sin(v)) * 70, 6, W.BLUE, "he had a bicycle", 60) for v in np.linspace(0, math.tau, 6, endpoint=False)]
    for a_, b_ in (((-128, 0), (-40, 100)), ((-40, 100), (90, 110)), ((90, 110), (0, 0)), ((0, 0), (-40, 100)), ((128, 0), (92, 128))): rod(c + f * a_[0] + UP * a_[1], c + f * b_[0] + UP * b_[1], 13, KING, "he had a bicycle", 44)
    q = c - f * 150 + UP * 128; [disc(q + UP * (12 + 17 * m) + s_ * (8 * math.sin(2.1 * m)), W.unit(UP + s_ * 0.12 * math.sin(m * 1.7)), 58 - 3 * (m % 3), (WOOD, W.BLUE, PLATES)[m % 3], "broken plates everywhere", 30, 8) for m in range(7)]
    b = c + f * 250; man(w, b, UP, f, WOOD, 1.35, ((0.9, 1.4), (0.2, 0.4)), 0.7, part="he put them on the back of his bicycle"); h = b + UP * 265; hd(h, 45, W.unit(-f * 0.4 - Z), W.BLUE, WOOD, "he put them on the back of his bicycle")
    # he made a lot of geese
    for n in range(9): a = math.radians(-128 + 9 * n); q = P(math.cos(a) * (560 + 60 * (n % 2)), -760, math.sin(a) * (560 + 60 * (n % 2))); g = W.unit(P(-math.sin(a), 0, math.cos(a))); ball(q, P(28, 24, 28), W.BLUE if n % 3 else PLATES, "he made a lot of geese", 18, 8); tube(w, [q + g * 26, q + g * 40 + UP * 54, q + g * 52 + UP * 62], [9, 7, 9], KING if n % 2 else PLATES, "he made a lot of geese", 5, 26)
    # and he made a waterfall
    for i in range(7):
        for m in range(13): x = -168 + 56 * i; y = 760 - 66 * m; z = 560 + 60 * math.sin(m * 0.5) - 14 * m; (fill(w, P(x + 14 * math.sin(m + i), y, z), -Z, UP, (47, 10, 61), W.BLUE if (m * 2 + i) % 4 == 0 else WOOD, "he made a waterfall", 446, 1130) if np.linalg.norm(P(x, y, z)) > 470 else None)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he made a king", "he had a bicycle", "he made some people to go with the king", "he made a lot of geese")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "king": eye([-250, 0, -1700], [-460, -250, -400], 50),
    "bicycle": eye([200, -300, -1600], [230, -470, -640], 48),
    "crowd": eye([700, 300, -1500], [-100, -150, 200], 62),
}
PARTS = {"nucleus": "Cauldron", "membrane": "Tracery", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Cocoa", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Fig", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Musca", "Mass", 4), ("Mouse", "Time", 3), ("Goose", "Time", 5), ("Squirrel", "Space", 2), ("Cockroach", "Time", 3))]
HIVES = []
