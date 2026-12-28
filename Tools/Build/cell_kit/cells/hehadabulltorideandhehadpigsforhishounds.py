"""Giddy up, he said, and the bull said no.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "hehadabulltorideandhehadpigsforhishounds"
SEED = 4035
NAME = "He Kept His Coffin in the Front Room With the Drinks In"
DESCRIPTION = "It is a man and he is on a bull and he is going hunting, and those are not dogs, they are pigs. And his name was Jemmy, and he made leather and he made a lot of money, and then he did just what he liked. And he had an otter skin coat and a hat as wide as a cartwheel. And he made a carriage with no nails in it, and it had got a bed inside and a barrel of wine. And he went to the races in it and everybody cheered. And the King asked him to come, and he said, I cannot, I am teaching my otter to fish. And he did go, after. And he shook the King's hand and he said that he looked like a nice plain chap. And he had a coffin, he was not in it, it was a cupboard, and it had got windows and a bell, and if you got in it he shut the door and you had to give him a penny. And he wanted to be carried by eight old ladies, and they all said no."
SUBJECT = "Jemmy Hirst of Rawcliffe, Yorkshire eccentric, bull Jupiter, pigs as hounds, George III, coffin drinks cabinet"
ORIGIN = {
    "maker": "a bull, his name is Jupiter",
    "today": "I am not a horse, he said, I am NOT a horse",
    "needs": "a saddle that fits, and somebody to tell the pigs",
}
BULL, PIG, JEMMY = W.TEAMS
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
    # that is Jupiter, he is a bull, he is the biggest one there is, and the core is between his horns, and he is coming at you
    PB = "he was a bull and he was called Jupiter and he was in a hurry"; FY = -800
    for e in (-1, 1):
        tube(w, [P(e * 330, -300, -330), P(e * 560, -240, -340), P(e * 720, -40, -360), P(e * 700, 220, -380), P(e * 560, 420, -420)], [92, 84, 66, 44, 20], W.BLUE, PB, 11, 78, lambda t, k: JEMMY if k % 5 == 0 else W.BLUE, th=14); [fill(w, P(e * (470 + 70 * g), -370 - 24 * g, -300), W.unit(P(0, 0.4, -1)), W.unit(P(e, -0.35, 0)), (100 - 22 * g, 18, 68), W.BLUE if g == 1 else BULL, PB, 446, 1130) for g in range(4)]
        ball(P(e * 200, -470, -560), P(44, 38, 30), W.BLUE, PB, 20, 13); ball(P(e * 196, -472, -590), P(19, 22, 13), JEMMY, PB, 12, 11)
    hdq = P(0, -470, -350); tube(w, [P(0, -430, -120), P(0, -480, -360), P(0, -590, -600), P(0, -640, -720)], [250, 220, 150, 130], BULL, PB, 19, 82, lambda t, k: W.BLUE if k == 6 else BULL, th=14); disc(P(0, -646, -752), W.unit(P(0, -0.25, -1)), 126, PIG, PB, 36, 14, lambda t: PIG if t > 0.2 else W.BLUE); [ball(P(e * 52, -636, -776), P(24, 32, 14), BULL, PB, 13, 11) for e in (-1, 1)]; [fill(w, P(math.cos(b) * 70, -716 + math.sin(b) * 62, -812), Z, P(-math.sin(b), math.cos(b), 0), (15, 13, 30), JEMMY, "and he had got a ring in his nose and he did not like it", 446, 1130) for n in range(7) for b in [math.radians(160 + 220 * n / 6)]]
    for i in range(13): a = math.radians(-90 + 26 * (i - 6)); [fill(w, P(math.cos(a) * 90 * g / 2 * 1.6, -330 + 24 * math.cos(i) + 30 * g, -420 - 30 * g), W.unit(P(math.cos(a), 1, -0.5)), W.unit(P(math.cos(a), -0.6, -1)), (34, 14, 70), JEMMY if i % 2 else BULL, PB, 446, 1130) for g in range(1, 3)]
    for r in range(9): z = 60 + 92 * r; R = 470 + 60 * math.sin(math.pi * r / 8); [fill(w, q, W.unit(P(math.cos(a), math.sin(a), 0)), Z, (math.tau * R / 32 * 0.92, 14, 87), W.BLUE if (n + r) % 11 == 0 else BULL if r % 4 != 3 else JEMMY, PB, 446, 1130) for n in range(32) for a in [math.tau * (n + 0.5 * (r % 2)) / 32] for q in [P(math.cos(a) * R, -230 + math.sin(a) * R * 0.92, z)] if 505 < np.linalg.norm(q) < 1085 and math.sin(a) < 0.62]
    # that is Jemmy, he is on top, his hat is as wide as a cartwheel, and he has got an otter coat
    PJ = "that is Jemmy and his hat is as wide as a cartwheel"; T = P(0, 640, 60); 
    for m in range(4): R = 150 - 14 * m; k = 13; [fill(w, T + P(math.cos(b) * R, -150 + 62 * m, math.sin(b) * R), W.unit(P(math.cos(b), 0.2, math.sin(b))), UP, (math.tau * R / k * 0.9, 14, 60), W.BLUE if n == 9 or n == 10 else JEMMY, PJ, 446, 1130) for n in range(k) for b in [math.tau * (n + 0.5 * (m % 2)) / k]]
    hd(T + UP * 130, 76, -Z, W.BLUE, JEMMY, PJ, False); [fill(w, T + P(0, 200, 0) + P(math.cos(b) * R, 0.0006 * R * R, math.sin(b) * R), UP, P(math.cos(b), 0, math.sin(b)), (math.tau * R / k * 0.9, 13, 76), W.BLUE if R > 260 and n % 3 == 0 else PIG if R > 260 else JEMMY, PJ, 446, 1130) for (R, k) in ((60, 6), (140, 12), (220, 18), (300, 24)) for n in range(k) for b in [math.tau * n / k] if np.linalg.norm(T + P(0, 200, 0) + P(math.cos(b) * R, 0, math.sin(b) * R)) < 1070]; [fill(w, T + P(math.cos(b) * 66, 240, math.sin(b) * 66), P(math.cos(b), 0, math.sin(b)), UP, (48, 13, 60), JEMMY, PJ, 446, 1130) for b in [math.tau * n / 8 for n in range(8)]]
    # and those are the hounds, they are pigs, they are ever so good at it, and there is a fox and he is laughing
    PP = "those are not dogs those are pigs and they knew the way"
    for (x, z, s_) in ((-430, -640, 1.0), (430, -660, 1.0), (-690, -300, 1.1), (700, -320, 1.1), (-250, -860 + 60, 0.8)):
        c = P(x, FY + 110 * s_, z); f = W.unit(P(-0.25 * np.sign(x), 0, -1)); ball(c, P(84, 72, 84) * s_, PIG, PP, 48, 14, lambda d: W.BLUE if d[1] < -0.6 else PIG); tube(w, [c + f * 60 * s_, c + f * 150 * s_ + UP * 20], [58 * s_, 46 * s_], PIG, PP, 8, 52, th=13); disc(c + f * 172 * s_ + UP * 16, f, 34 * s_, W.BLUE, PP, 20, 12); sd = P(-f[2], 0, f[0]); [fill(w, c + f * 104 * s_ + UP * 78 * s_ + sd * e * 40 * s_, W.unit(f + UP * 0.3), W.unit(UP + sd * e * 0.5), (38 * s_, 12, 46 * s_), JEMMY, PP, 446, 1130) for e in (-1, 1)]; [fill(w, c + f * a_ * 46 * s_ + sd * e * 42 * s_ - UP * 84 * s_, f, UP, (24, 22, 50 * s_), PIG, PP, 446, 1130) for a_ in (-1, 1) for e in (-1, 1)]

    floors.lay(w, "plots", FY - 6, "that is the field and the fox had gone home", JEMMY, PIG)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "those are not dogs those are pigs and they knew the way", "that is Jemmy and his hat is as wide as a cartwheel", "he was a bull and he was called Jupiter and he was in a hurry")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bull": eye([0, 60, -1950], [0, 0, 0], 86),
    "pigs": eye([-350, -300, -1950], [-60, -640, -560], 48),
    "jemmy": eye([450, 900, -1500], [0, 660, 0], 46),
}
PARTS = {"nucleus": "Bells", "membrane": "Signals", "cytoplasm": ("Leaf", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "SpiderLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("PeacockSpider", "Time", 4), ("Toucan", "Charge", 4), ("ViolinBeetle", "Space", 4), ("Carnotaurus", "Mass", 2), ("Flyingfish", "Charge", 5))]
HIVES = []
