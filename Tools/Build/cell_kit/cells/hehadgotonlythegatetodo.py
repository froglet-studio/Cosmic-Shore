"""It is a wall and it is nearly done and there is a lady horse.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadgotonlythegatetodo"
SEED = 3392
NAME = "He Said That It Was Not His Fault That She Was Pretty"
DESCRIPTION = "A man came and he said, I will build you a wall, all the way round, and nobody will ever get in. And it will take me one winter. And they said, what do you want for it. And he said, the sun, and the moon, and that lady there with the necklace. And they all laughed, and one of them said, say yes, he will never do it, and we will get half of a wall for nothing. So they said yes, but nobody is allowed to help you. And he said, can I have my horse. And they said, all right. And they had not looked at the horse. And it could pull a hill. And it went all night and all day, and it brought the stones, and he put them on, and it was a very good wall. And there were three days left and there was only the gate to do. And they all looked at the one who had said, say yes. And they said, you had better think of something. So that night the horse was coming along with a stone, and there was another horse in the trees. And she was a white one, and she looked at him and she went, and she shook her tail. And he went mad. And he broke the ropes and he left the stone in the road, and off they both went. And the man ran after them all night shouting. And the gate never got done. And the one who had thought of it was not home for ages. And when he did come back, he had a baby horse with him. And it had eight legs. And nobody liked to ask."
SUBJECT = "Loki as a mare lures the stallion Svadilfari from the giant builder of the wall of Asgard, Norse mythology, Prose Edda: the hrimthurs, the unfinished gate, birth of Sleipnir."
ORIGIN = {
    "maker": "a man who wanted the moon for it",
    "today": "there are three days left",
    "needs": "to be told whose idea it was",
}
STONE, MARE, STALLION = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    for h in range(11):                                                       # a wall, all the way round
        y = -640 + 92 * h
        for i in range(48):
            a = math.tau * (i + 0.5 * (h % 2)) / 48; R = 860; p = P(math.sin(a) * R * 0.98, y, math.cos(a) * R * -0.70 + 60); e = W.unit(P(math.sin(a), 0, -math.cos(a) * 1.3)); front = p[2] < 0
            if front and abs(p[0]) < 560: continue
            top = 7 + (3 if i % 12 in (5, 6, 7) else 0) - (2 if 14 < i < 30 else 0)
            if h >= top or np.linalg.norm(p) > 1085: continue
            fill(w, p, e, UP, (105, 19, 87), W.BLUE if (i * 3 + h * 5) % 11 == 0 else STONE, "you will get half of a wall for nothing", 446, 1130)
    for i in range(27):                                                       # there was only the gate to do
        a = math.radians(-32 + 244 * i / 26); e = P(math.cos(a), math.sin(a), 0)
        if i in (15, 16, 17): continue
        for r in range(2): [fill(w, e * (482 + 104 * r) + Z * (-90 - 100 * q) - UP * 10, -Z if q else e, e if q else Z, (112 + 22 * r - 3, 60 if q else 36, 98), W.BLUE if (i + r * 2) % 6 == 0 else (MARE if i % 2 else STONE) if r == 0 else STONE, "only the gate to do", 446, 1130) for q in (1, )]
    for g in (-1, 1): [fill(w, P(g * (520 + 100 * (h % 2)), -370 - 94 * h, -170), -Z, UP, (150, 52, 90), W.BLUE if h == 1 else STONE, "only the gate to do", 446, 1130) for h in range(5)]
    k0 = P(-90, 880, -190); fill(w, k0, W.unit(P(-0.3, 0.2, -1)), W.unit(P(0.2, 1, 0)), (170, 90, 130), W.BLUE, "the last stone", 446, 1130)
    gc = P(330, 640, -120)                                                    # and he put them on
    man(w, gc, UP, W.unit(P(-0.9, 0, -0.5)), STALLION, 1.55, ((1.5, 1.2), (1.4, 1.1)), 0.7, hat=STALLION, part="the man ran after them all night shouting") if np.linalg.norm(gc + UP * 340) < 1100 else None
    def steed(c, f, dom, k, part, rear=0.0, leg=None):                       # a horse built out of hoops, big enough to look in the eye
        f = W.unit(f); s = W.unit(np.cross(UP, f)); up = np.cross(f, s); b = [c - f * 190 * k, c - f * 60 * k - up * 14 * k, c + f * 90 * k, c + f * 170 * k + up * 30 * k]
        tube(w, b, [72 * k, 76 * k, 76 * k, 58 * k], dom, part, 13, 44 * k, lambda t, q: W.BLUE if q in (2, 5) else dom, 18)
        nb = c + f * 190 * k + up * 60 * k; nt = nb + f * 90 * k + up * 190 * k; tube(w, [nb, nb + f * 60 * k + up * 90 * k, nt], [56 * k, 42 * k, 36 * k], dom, part, 10, 38 * k, lambda t, q: dom, 16); hf = W.unit(f * 0.8 - up * 0.55); tube(w, [nt - hf * 30 * k, nt + hf * 80 * k, nt + hf * 210 * k], [46 * k, 38 * k, 23 * k], dom, part, 9, 32 * k, lambda t, q: W.BLUE if t > 0.9 else dom, 15)
        [fill(w, nt + up * (58 + 34 * z) * k + s * g * 24 * k, f, up, ((30 - 12 * z) * k, 14, 36 * k), dom, part, 446, 1130) for g in (-1, 1) for z in (0, 1)]; [ball(nt + hf * 34 * k + s * g * 42 * k + up * 12 * k, 11 * k + 3, W.BLUE, part, 10, 10) for g in (-1, 1)]
        for m in range(8): t = m / 7; p = nb * (1 - t) + nt * t + up * 30 * k; [fill(w, p - f * (44 + 32 * q) * k + up * (10 - 16 * q) * k, s, W.unit(-f + up * 0.3 - UP * 0.4 * q), (24 * k, 15, 32 * k), W.BLUE if q == 1 else STONE, part, 446, 1130) for q in range(3)]
        for m in range(5): z = (m - 2) * 12 * k; tube(w, [c - f * 200 * k + up * 40 * k + s * z, c - f * 290 * k + up * (90 + 20 * m) * k + s * z * 2.4, c - f * 390 * k + up * (20 + 30 * m) * k + s * z * 4], [14 * k, 18 * k, 7 * k], STONE, part, 6, 40 * k, lambda t, q, m=m: W.BLUE if (q + m) % 3 == 0 else STONE)
        for g in (-1, 1):
            for x, sw in ((130, 1.0), (-160, -0.8)): b = c + f * x * k + s * g * 48 * k - up * 50 * k; d = sw * (1.0 if g > 0 else 0.35); tube(w, [b, b - up * 90 * k + f * 60 * d * k, b - up * 170 * k + f * 40 * d * k + f * (70 * d) * k, b - up * 230 * k + f * 150 * d * k], [34 * k, 21 * k, 14 * k, 19 * k], dom, part, 8, 38 * k, lambda t, q: STONE if t > 0.9 else dom)
    steed(P(-270, -470, -620), P(1, 0.10, -0.25), STALLION, 1.08, "he went mad and he broke the ropes")
    steed(P(640, -330, -560), P(0.72, 0.16, -0.62), MARE, 0.86, "she was a white one and she shook her tail")
    for g in (-1, 1): tube(w, [P(-420, -500 + 40 * g, -560 + 60 * g), P(-560, -600 + 60 * g, -520), P(-690, -640, -470 + 90 * g), P(-740, -560, -430 + 130 * g)], [11, 11, 11, 11], MARE, "he left the stone in the road", 5, 34, lambda t, k: W.BLUE if k % 3 == 0 else MARE)
    st = P(-830, -500, -230); [fill(w, st + P(76 * x, 74 * y, 76 * z), W.unit(P(x, y, z)), UP if abs(y) < 1 else X, (74, 26, 74), W.BLUE if (x + y + z) % 3 == 0 else STONE, "he left the stone in the road", 446, 1130) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) != (0, 0, 0) and np.linalg.norm(st + P(76 * x, 74 * y, 76 * z)) < 1090]; [rod(st + P(-130, -120, 70 * g), st + P(170, -120, 70 * g), 26, STALLION, "he left the stone in the road", 44) for g in (-1, 1)]
    for n in range(11):                                                       # there was another horse in the trees
        c = P(560 + 90 * (n % 4) - 20 * (n // 4), -760, -300 + 180 * (n // 4) + 40 * (n % 2)); c = c if n < 8 else P(-520 + 150 * (n - 8), -760, -880 + 30 * n)
        if np.linalg.norm(c) > 1060 or (n >= 8): continue
        H = 5 + n % 3; rod(c, c + UP * (60 + 70 * H), 22, STALLION, "in the trees", 50); [fill(w, c + UP * (90 + 66 * h) + P(math.cos(q), 0, math.sin(q)) * (100 - 14 * h), P(math.cos(q), 0.9, math.sin(q)), P(math.cos(q), -0.7, math.sin(q)), (74 - 9 * h, 15, 80), W.BLUE if (h + int(q)) % 5 == 0 else MARE, "in the trees", 446, 1130) for h in range(H) for q in [math.tau * z / 6 + h * 0.4 for z in range(6)]]
    for i in range(230): a = i * W.GOLDEN; r = 1000 * math.sqrt((i + 0.5) / 230); p = P(math.cos(a) * r, -790 + 34 * math.sin(r * 0.012 + a), math.sin(a) * r); fill(w, p, UP + P(0.12 * math.sin(i), 0, 0.12 * math.cos(i)), X, (88, 20, 84), W.BLUE if i % 3 == 0 else STALLION if abs(p[2] + 560) < 130 else MARE, "it will take me one winter", 446, 1130) if np.linalg.norm(p) < 1105 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she was a white one and she shook her tail", "he went mad and he broke the ropes", "the last stone", "he left the stone in the road", "the man ran after them all night shouting", "limb", "only the gate to do")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "horses": eye([120, -420, -1700], [120, -470, 0], 62),
    "over": eye([-820, 760, -1160], [0, -60, 0], 78),
    "stone": eye([-1180, -160, -760], [-300, -300, 0], 74),
}
PARTS = {"nucleus": "Holdthedoor", "membrane": "Icicles", "cytoplasm": ("Shoe", "streams"), "sky": "Snowfirs"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hare", "Time", 4), ("Swift", "Space", 4))]
HIVES = []
