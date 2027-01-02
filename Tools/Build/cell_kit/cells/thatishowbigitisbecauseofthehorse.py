"""If it is any bigger you fall off, and if it is smaller you fall off.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thatishowbigitisbecauseofthehorse"
SEED = 3852
NAME = "He Stood Up on a Horse and That Is Why It Is That Big"
DESCRIPTION = "It is a ring and there is a horse going round it. Philip Astley, in Lambeth, by the bridge. It was in 1768. He was a very big man with a very loud voice, he had been a sergeant, and when he came out they gave him a horse. And his horse could take its own saddle off, and it could make a cup of tea. And there were other people who stood up on a horse. But they went in a straight line. And you saw it, and then it was over there. So he put some rope down in a field, and it was in a circle. And everybody could see all of it. And then he found out something else. If you go round and round you lean in, and there is a sort of a push, and it holds you on. You can let go. You can stand on your head. And he tried it big and he tried it small. And if it was too big it did not push you, and if it was too small the horse fell over. And it was forty two feet. And it is still forty two feet, all of them are, everywhere in the world, because of how fast a horse goes. And there was a bit in between when he had to change his boots, so he got a man in to fall off on purpose, he was a tailor and he could not get on. And that was the first clown."
SUBJECT = "philip astley inventing the modern circus ring of forty-two feet 1768, trick riding, billy button the tailor clown"
ORIGIN = {
    "maker": "a very big sergeant with a very loud voice and a horse",
    "today": "round and round, and he has let go",
    "needs": "a man to fall off on purpose",
}
HORSE, RING, TENT = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # there is a tent over it, and it is stripes
    for i in range(32):
        a0_ = math.tau * i / 32
        for r in range(9):
            v = (r + 0.5) / 9; R = 90 + 800 * v; y = 930 - 640 * v ** 0.72 + 0; q = P(math.cos(a0_) * R, y, math.sin(a0_) * R)
            if np.linalg.norm(q) > 1120 or np.linalg.norm(q) < 470 or (r < 4 and i % 2): continue
            sl = W.unit(P(math.cos(a0_), -640 * 0.72 * v ** -0.28 / 800, math.sin(a0_))); t_ = P(-math.sin(a0_), 0, math.cos(a0_)); fill(w, q, W.unit(np.cross(sl, t_)), sl, (math.tau * R / 32 * (0.93 if r >= 4 else 1.86), 9, 98), W.BLUE if (i // 2) % 4 == 0 and r % 3 == 0 else TENT if (i // 2) % 2 else RING, "it was stripes", 446, 1130)
        for j_ in range(2): q = P(math.cos(a0_) * 900, 262 - 46 * j_ - 14 * (i % 2), math.sin(a0_) * 900); (fill(w, q, P(math.cos(a0_), 0, math.sin(a0_)), UP, (math.tau * 900 / 32 * (0.8 if j_ == 0 else 0.45), 10, 44), W.BLUE if i % 2 else TENT, "it was stripes", 446, 1130) if np.linalg.norm(q) < 1120 else None)
    tube(w, [P(0, 930, 0), P(0, 1030, 0), P(0, 1120, 0)], [22, 18, 12], TENT, "it was stripes", 5, 44)
    # it is forty two feet, because of how fast a horse goes
    RY = -660; RC = P(0, RY, -60)
    for n in range(52):
        a = math.tau * n / 52; d = P(math.cos(a), 0, math.sin(a)); [fill(w, RC + d * (610 + 24 * (m == 2)) + UP * (18 + 38 * m), d if m < 2 else W.unit(UP + d * 0.2), P(-d[2], 0, d[0]), (37 if m < 2 else 60, 17, math.tau * 610 / 52 * 0.93), W.BLUE if m == 2 and n % 2 else TENT if (n // 2) % 2 else RING, "it was forty two feet", 446, 1130) for m in range(3)]
    for r in range(5):
        R = 90 + 106 * r; k = max(8, round(math.tau * R / 100)); [fill(w, RC + P(math.cos(a) * R, -6 + 7 * math.sin(3 * n), math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (98, 9, math.tau * R / k * 0.91), W.BLUE if (n + r) % 6 == 0 else RING if r % 2 else TENT, "it was forty two feet", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k]]
    rod(RC, RC + UP * 90, 26, HORSE, "he put some rope down in a field", 44); 
    # here it comes, and it is leaning in, and he has let go
    def horse(deg, k, dom, lean):
        a = math.radians(deg); d = P(math.cos(a), 0, math.sin(a)); f = P(-math.sin(a), 0, math.cos(a)); u_ = W.unit(UP - d * lean); c = RC + d * (560 if deg < 0 else 470) + UP * 12; return c, u_, f, d
    PH = "if you go round and round it holds you on"
    c, u_, f, d = horse(-124, 1, HORSE, 0.24); beast(w, c + u_ * 14, u_, f, HORSE, 1.75, legs=92, neck=(58, 84), ears=11, nose=44, tail=((-44, 16), (-104, -14)), trim=W.BLUE, part=PH)
    s0 = c + u_ * 272; man(w, s0, W.unit(u_ + d * 0.2), f, TENT, 1.4, ((1.7, 2.0), (-1.2, 2.2)), 0.22, part="he stood up on it"); hd(s0 + W.unit(u_ + d * 0.2) * 255, 38, f, W.BLUE, W.BLUE, "he stood up on it", False); [fill(w, s0 + W.unit(u_ + d * 0.2) * (280 + 17 * m) , u_, f, (74 - 18 * m, 14, 92 - 22 * m), TENT, "he stood up on it", 446, 1130) for m in range(3)]
    for i in range(6): [fill(w, c + u_ * (30 + 10 * i) - f * (170 + 40 * i) + d * (e * 30), W.unit(UP + f * 0.3), f, (24, 14, 36 - 3 * i), W.BLUE if i % 2 else RING, "it was going very fast", 446, 1130) for e in (-1, 0, 1)]
    # and he is a tailor and he can not get on, and that was the first clown
    c, u_, f, d = horse(38, 1, HORSE, 0.2); beast(w, c + u_ * 14, u_, f, HORSE, 1.7, legs=92, neck=(58, 84), ears=11, nose=44, tail=((-44, 16), (-104, -14)), trim=RING, part="he could not get on"); q = c + u_ * 330 - f * 130; man(w, q, W.unit(-UP + f * 0.5), W.unit(f + UP * 0.4), RING, 1.2, ((0.6, 2.7), (0.9, 2.3)), 1.2, part="that was the first clown"); hd(q + W.unit(-UP + f * 0.5) * 236, 36, f, W.BLUE, HORSE, "that was the first clown", True)
    # everybody could see all of it
    for r in range(2):
        for i in range(26):
            a = math.pi * (-0.16 + 1.32 * i / 25); d = P(math.cos(a), 0, math.sin(a)); q = P(0, -560 + 110 * r, -20) + d * (760 + 100 * r)
            if np.linalg.norm(q + UP * 120) > 1090: continue
            C = (HORSE, RING, TENT)[(i * 2 + r) % 3]; fill(w, q, UP, P(-d[2], 0, d[0]), (92, 13, 88), W.BLUE if i % 2 else HORSE, "everybody could see all of it", 446, 1130); ball(q + UP * 54 - d * 6, P(32, 40, 26), C, "everybody could see all of it", 24, 9); ball(q + UP * 120 - d * 6, P(22, 24, 22), W.BLUE if i % 4 == 0 else C, "everybody could see all of it", 16, 8)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "if you go round and round it holds you on", "he stood up on it", "that was the first clown", "he could not get on")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "ring": eye([0, 100, -1950], [0, -120, 0], 64),
    "horse": eye([-650, -150, -1700], [-230, -400, -450], 42),
    "clown": eye([1300, 100, 1000], [330, -450, 250], 44),
}
PARTS = {"nucleus": "Druse", "membrane": "Festmasks", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Hops", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Maize", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Artichoke", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Weevil", "Time", 4), ("Micromys", "Mass", 4), ("Meleagris", "Space", 4), ("Chelodina", "Charge", 4), ("Swan", "Mass", 3))]
HIVES = []
