"""It is a horse and it has got to get over the bridge.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "onlyhehadshoutedout"
SEED = 3375
NAME = "They Are Not Allowed Past the Middle"
DESCRIPTION = "He should have gone home at six. But it was market day and his friend was there and there was a fire and the ale was very nice. And his wife had said, you will come to a bad end. So he came home at midnight, and it was raining sideways. And the old church had all of its lights on. And he thought, that is funny, that has not got a roof. So he had a look in at the window. And it was full of witches, and they were dancing, and somebody with horns was doing the bagpipes. And he should have kept quiet. And he did keep quiet, for a good long while. But there was a young one and her shirt was much too short, and she did a very good jump, and he shouted out, well done. And all of the lights went off. And they came out like bees. And his horse did not wait to be told. And everybody knows that a witch can not go over water, so all you have to do is get to the middle of the bridge. And the horse knew that as well. And she was a good old horse, and she went for the middle with everything that she had, and the young one jumped, and she got hold of the tail. And the front of the horse got over. And all of the rest of the horse got over. And that is why she looks like that, and please do not ask him about it in front of his wife."
SUBJECT = "Tam o' Shanter by Robert Burns: Meg the grey mare, Alloway Kirk, witches and warlocks, Cutty-sark, the Brig o' Doon keystone, the pulled off tail."
ORIGIN = {
    "maker": "an innkeeper, at about six",
    "today": "it is raining sideways",
    "needs": "to get to the middle",
}
WITCH, STONE, MEG = W.TEAMS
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
    top = lambda x: -470 - 250 * (abs(x) / 900) ** 2                           # all you have to do is get to the middle of the bridge
    for x in range(-12, 13):
        xx = x * 76; y = top(xx); n = W.unit(P(xx * 0.0006 * 2, 1, 0))
        for z in range(-3, 3): p = P(xx, y, -330 + 72 * z); fill(w, p, n, X, (72, 11, 68), W.BLUE if x == 0 else STONE if (x + z) % 5 else MEG, "the middle of the bridge", 446, 1130)
        for g, zz in ((-1, -590), (1, -160)): fill(w, P(xx, y + 44, zz), Z * g, X, (72, 10, 78), W.BLUE if x == 0 or x % 4 == 0 else STONE, "the middle of the bridge", 446, 1130)
        if abs(x) > 1:
            for h in range(1, 6):
                yy = y - 66 * h; r2 = (xx / 640) ** 2 + ((yy + 940) / 330) ** 2
                if r2 > 1 and abs(xx) < 900: [fill(w, P(xx + 38 * (h % 2), yy, zz), Z * g, X, (72, 11, 60), W.BLUE if (x + h * 2) % 7 == 0 else STONE, "the middle of the bridge", 446, 1130) for g, zz in ((-1, -570), (1, -180))]
    for i in range(19): a = math.pi * i / 18; v = P(math.cos(a) * 640, math.sin(a) * 330, 0); [fill(w, P(0, -925, -375 + 98 * z) + v, P(v[0] / 640, v[1] / 330, 0), P(-v[1], v[0], 0), (100, 22, 92), W.BLUE if i == 9 else WITCH if i % 2 else STONE, "the big stone in the top", 446, 1130) for z in range(-2, 3)]
    hc = P(-400, -470, -400); beast(w, hc, W.unit(P(0.25, 1, 0)), W.unit(P(-1, 0.22, -0.10)), MEG, 1.95, legs=92, neck=(74, 78), ears=30, nose=46, tail=((-14, 6), (-22, 10)), trim=W.BLUE, part="she was a good old horse")      # and she was a good old horse
    for m in range(6): [fill(w, hc + P(-130 - 25 * m + 34, 290 + 24 * m - 60, (q - 0.5) * 20) + X * 0, Z, P(-0.6, 0.8, 0), (30, 13, 40), W.BLUE, "she was a good old horse", 446, 1130) for q in range(2)]
    man(w, hc + P(20, 230, 0), W.unit(P(-0.35, 1, 0)), P(-1, 0, -0.1), STONE, 1.5, ((1.1, 0.4), (1.0, 0.1)), 0.3, part="he should have gone home at six"); disc(hc + P(-86, 510, 0), W.unit(P(-0.35, 1, 0)), 62, WITCH, "he should have gone home at six", 26, 14)
    tl = P(-215, -170, -400); hw = P(40, -205, -450)                          # and she got hold of the tail
    tube(w, [tl + P(20, -10, 0), (tl + hw) / 2 + UP * 26, hw + P(30, 0, 0)], [26, 34, 20], MEG, "she got hold of the tail", 7, 34, lambda t, k: W.BLUE if k % 3 == 0 else MEG)
    def hag(c, u, f, k, sk, arms, pt):
        man(w, c, u, f, WITCH, k, arms, 0.7, part=pt); h = c + W.unit(u) * 182 * k; s = W.unit(u)
        disc(h + s * 26 * k, s, 50 * k, STONE, pt, 24, 13); e1, e2 = W.tangent_pair(s); [fill(w, h + s * (44 + 26 * m) * k + (e1 * math.cos(a) + e2 * math.sin(a)) * (25 - 7 * m) * k, e1 * math.cos(a) + e2 * math.sin(a), s, ((21 - 5 * m) * k, 11, 25 * k), W.BLUE if m == 0 else STONE, pt, 446, 1130) for m in range(3) for a in [math.tau * z / 6 for z in range(6)]]
        [fill(w, c + s * (70 - 22 * m) * k + (e1 * math.cos(a) + e2 * math.sin(a)) * (34 + 10 * m) * k, e1 * math.cos(a) + e2 * math.sin(a), s, (30 * k, 11, 22 * k), W.BLUE if m == sk else WITCH, pt, 446, 1130) for m in range(sk + 1) for a in [math.tau * z / 9 for z in range(9)]]
    hag(P(420, -330, -470), W.unit(P(-0.95, 0.24, 0.02)), P(-0.2, -1, 0), 1.65, 1, ((0.2, 1.4), (0.1, 1.3)), "the young one jumped")
    for n in range(11):                                                       # and they came out like bees
        t = n / 10; a = math.radians(-14 + 78 * t); r = 620 + 170 * ((n * 0.7549) % 1); c = P(math.cos(a) * r, math.sin(a) * r - 40, -420 + 560 * t); d = W.unit(P(-0.8, 0.5 - 0.7 * t, -0.5)); u = W.unit(P(-0.55, 0.8, -0.2 + 0.3 * math.sin(n * 2)))
        if np.linalg.norm(c) < 1000: hag(c, u, d, 0.92, 2, ((1.2, 0.8), (1.2, 0.3)), "they came out like bees"); rod(c - d * 120, c + d * 110, 14, MEG, "they came out like bees", 46); ball(c - d * 140, 27, MEG, "they came out like bees", 20, 12)
    kb = P(690, -430, 420)                                                    # that has not got a roof
    for h in range(7):
        for i in range(24):
            side = i // 6; t = ((i % 6) - 2.5) * 62; o = 186; p = kb + UP * (64 * h) + (P(t, 0, -o) if side == 0 else P(o, 0, t) if side == 1 else P(-t, 0, o) if side == 2 else P(-o, 0, -t)); n = (-Z, X, Z, -X)[side]
            if h > 4 and (side in (1, 3) or abs(t) > (7 - h) * 62): continue
            fill(w, p, n, UP, (58, 20, 60), W.BLUE if h in (1, 2, 3) and i % 6 in (1, 4) else STONE, "that has not got a roof", 446, 1130)
    for x in range(-11, 12): [fill(w, P(x * 82, -985 + 16 * math.sin(x * 1.1 + z), z * 82), P(0.3 * math.sin(x + z * 0.8), 1, 0.2 * math.cos(z)), X, (77, 18, 77), W.BLUE if (x + z * 2) % 4 == 0 else WITCH, "a witch can not go over water", 446, 1130) for z in range(-6, 7) if np.linalg.norm(P(x * 82, -985, z * 82)) < 1110]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she got hold of the tail", "she was a good old horse", "the young one jumped", "he should have gone home at six", "limb", "the big stone in the top", "they came out like bees")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "tail": eye([-120, -260, -1640], [-60, -260, 0], 58),
    "witches": eye([1120, 260, -960], [0, -160, 0], 84),
    "above": eye([-760, 620, -1060], [0, -260, 0], 84),
}
PARTS = {"nucleus": "Andtheyreoff", "membrane": "Bats", "cytoplasm": ("Bat", "even"), "sky": "Afterglow"}
FLORA = [
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "GiantPad", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Triops", "Time", 4), ("Lepas", "Space", 4), ("Axolotl", "Mass", 2), ("Lemur", "Mass", 3), ("Gerris", "Charge", 4))]
HIVES = []
