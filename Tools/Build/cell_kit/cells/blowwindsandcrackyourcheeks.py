"""The old king has gone out in the rain and he is shouting at it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "blowwindsandcrackyourcheeks"
SEED = 3276
NAME = "He Asked Them How Much They Loved Him"
DESCRIPTION = "He was ever so old, and he was a king, and he said he had had enough of it, and he would cut the whole country up in three, like a cake. And all they had to do was say how much they loved him. And the first one said, more than my own eyes. And the second one said, the same as her but more. And the little one said, nothing. And he said, nothing will come of nothing, try again. And she would not. She said, I love you the right amount. So he threw her out. And then he went to stay with the other two, with a hundred knights, and they said fifty was plenty. And then they said twenty five. And then they said, what do you want with even one. So he went outside, and there was the biggest storm that there has ever been, and he had not got a coat, and he shouted at it. He told it to do it harder. And there was only his fool with him, and the fool had got a silly hat on, and he was the only one who had ever told him the truth. And after that he put some weeds on his head and he was happy for a bit."
SUBJECT = "King Lear by Shakespeare: the mad old king on the heath in the thunderstorm with his Fool in cap and bells, the map of Britain divided between Goneril, Regan and Cordelia, the crown of weeds and flowers, the hovel"
ORIGIN = {
    "maker": "a king, for his three girls",
    "today": "it is raining on him",
    "needs": "one coat",
}
STORM, KING, HEATH = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None):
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, e), part, 448.0, 1150.0)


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
    TH = (KING, HEATH, STORM)                                                 # he would cut the whole country up in three, like a cake
    A = W.unit(P(0.10, 0.90, -0.42)); E1 = W.unit(np.cross(A, Z)); E2 = np.cross(A, E1); E1, E2 = E1, E2
    on = lambda a, r, h=0: E1 * (math.cos(a) * r) + E2 * (math.sin(a) * r) + A * h
    for s in range(3):
        mid = math.tau * s / 3 + math.pi / 6; off = on(mid, 95, (-70, 40, -10)[s] - 40)
        for h in range(9):
            r = 440 + 62 * h; k = round((math.tau / 3 - 0.16) * r / 74)
            for i in range(k):
                a = mid + ((i + 0.5) / k - 0.5) * (math.tau / 3 - 0.16); p = on(a, r) + off; hill = 34 * math.sin(a * 5 + s) * math.sin(r * 0.013); e = on(a, 1)
                river = abs(((a - mid) * 2.2 + 0.5 * math.sin(r * 0.012))) < 0.10
                fill(w, p + A * hill, A, e, (70, 24, 58), W.BLUE if river else TH[s], "he would cut the whole country up in three", 446, 1130)
                if h == 8 or i in (0, k - 1): [fill(w, p - A * (44 + 48 * m), e if h == 8 else np.cross(A, e), A, (64, 20, 44), W.BLUE if m == 1 else TH[(s + 1) % 3], "like a cake", 446, 1130) for m in range(3)]
        for i in range(9):                                                    # a castle for each of them
            a = mid + (i % 3 - 1) * 0.10; r = 720 + 62 * (i // 3); p = on(a, r) + off
            [fill(w, p + A * (48 + 50 * m), -Z, A, (46, 40, 46), W.BLUE if m == 1 + (i % 2) * 2 else TH[(s + 2) % 3], "there was a castle for each of them", 446, 1130) for m in range(1 + (i % 2) * 2 + (i == 4) * 2)]
        g = on(mid + 0.42, 660) + off + A * 30; man(w, g, A, W.unit(-g + A * g.dot(A)), TH[(s + 1) % 3], 0.95, ((0.4, 0.9), (0.4, 0.9)), 0.05, hat=W.BLUE, part="and the little one said nothing")
    c = P(0, 472, -40)                                                        # so he went outside and he shouted at it
    man(w, c, UP, -Z, KING, 1.95, ((2.6, 0.5), (2.5, 0.45)), 0.35, hat=None, part="he shouted at it")
    hd = c + UP * 395
    for i in range(26): d = W.unit(P(0.95, 0.25 * math.sin(i * 2.4), 0.3 * math.cos(i * 1.7))); [fill(w, hd + P(0, 44 * math.sin(i * 2.4) - (30 if i % 2 else -20), 30 * math.cos(i * 1.7)) + d * (62 + 44 * m) + UP * 14 * math.sin(m * 1.1 + i), -Z, d, (17, 14, 42), W.BLUE, "and he had not got a coat", 446, 1130) for m in range(5)]
    for i in range(12): a = math.tau * i / 12; v = P(math.cos(a), 0, math.sin(a)); [fill(w, hd + v * 62 + UP * (58 + 28 * m), v, UP + v * 0.4, (26 - 8 * m, 14, 34), HEATH if i % 3 else W.BLUE, "he put some weeds on his head", 446, 1130) for m in range(1 + i % 3)]
    for i in range(6):                                                        # his robe went out sideways
        [fill(w, c + P(70 + 58 * m, 70 + 42 * i + 26 * math.sin(m * 0.9 + i * 0.5), 20 + 24 * math.sin(m * 0.8)), -Z + X * 0.3 * math.cos(m * 0.8), X, (40, 14, 54), STORM if m == 5 else KING if (i + m) % 4 else W.BLUE, "his robe went out sideways", 446, 1130) for m in range(6)]
    f = P(-330, 430, -300); man(w, f, UP, W.unit(P(0.5, 0, -0.8)), STORM, 1.2, ((1.4, 0.7), (0.5, 0.8)), 0.15, hat=None, part="there was only his fool with him")
    for g in (-1, 0, 1): d = W.unit(P(g, 0.75, 0)); [fill(w, f + UP * 262 + d * (30 + 30 * m) - UP * 8 * m * m, -Z, d, (30 - 6 * m, 24, 30), (HEATH, STORM, W.BLUE)[m % 3], "there was only his fool with him", 446, 1130) for m in range(4)]; fill(w, f + UP * 262 + d * 142 - UP * 90, -Z, UP, (30, 30, 30), KING, "there was only his fool with him", 446, 1130)
    for b in range(7):                                                        # the biggest storm that there has ever been
        a = (0.35, 0.78, 1.22, 1.95, 2.35, 2.75, 3.4)[b]; p = P(math.cos(a) * 860, 420 + 420 * abs(math.sin(a)), (120, 330, -160, 260, -80, 300, 100)[b]); p = p * min(1, 1060 / np.linalg.norm(p)); q = W.unit(P(-math.cos(a) * 0.35, -1, 0))
        for m in range(7): d = W.unit(q + X * (0.9 if m % 2 else -0.9)); [fill(w, p + d * 30 * t, -Z, d, (32 - 3 * m, 18, 40), W.BLUE if m == 0 else (STORM, HEATH)[b % 2], "the biggest storm that there has ever been", 446, 1130) for t in (0, 1)]; p = p + d * 66
    for i in range(70): v = W.fibonacci(70)[i]; p = v * (760 + 50 * (i % 7)); [fill(w, p - W.unit(P(-0.5, 1, 0)) * 44 * m, -Z, P(-0.5, 1, 0), (9, 9, 40), (STORM, W.BLUE)[i % 2], "he told it to do it harder", 446, 1130) for m in range(2)] if abs(p[1]) > 150 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he put some weeds on his head", "he shouted at it", "there was only his fool with him", "and he had not got a coat", "his robe went out sideways", "and the little one said nothing", "there was a castle for each of them", "the biggest storm that there has ever been")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "king": eye([420, 620, -1080], [0, 600, 0], 80),
    "cake": eye([-640, 900, -640], [0, 0, 0], 92),
    "behind": eye([620, 420, 980], [0, 80, 0], 90),
}
PARTS = {"nucleus": "Bagpiper", "membrane": "Veins", "cytoplasm": ("Rain", "streams"), "sky": "Thunderhead"}
FLORA = [
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Pollen", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Sagittarius", "Space", 4), ("Macaw", "Time", 3), ("Lyrebird", "Mass", 4), ("Flyingfish", "Charge", 5), ("Quetzalcoatlus", "Space", 2))]
HIVES = []
