"""He has woken up and he has got too many legs.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hisbosscametothehouse"
SEED = 3390
NAME = "He Was Going to Be Late as Well"
DESCRIPTION = "He had set his alarm for four o'clock and it was half past six. And he thought, I have missed my train. And he went to get up. And he was on his back, and his back was all hard, and there was a big round tummy with stripes on it, and past that there were some legs, and they were all doing something different. And he thought, I will be all right when I have had a wash. And his mum knocked. And he said, yes, yes, I am just getting up. And it did not come out very well. And his boss had come round to see why he was late. And they were all outside the door. And he worked out how to get the key round with his mouth. And he opened it, and he said, I will just get dressed. And his boss went down the stairs very fast, with his hand over his mouth. And his sister was nice about it. She brought him some milk, and he used to like milk, and she saw that, so she brought him some old cheese. And he found out that he could go on the ceiling. And he liked it up there. And then she had to move his chairs out. And then his dad threw an apple at him. And it stuck. And nobody took it out. And his sister played her violin one night, and he came out to listen, because it was so good. And everybody screamed. And he had been going to send her to the music school. He had been saving up. He was going to tell them at Christmas."
SUBJECT = "Metamorphosis by Franz Kafka: Gregor Samsa the travelling salesman wakes as a giant insect, the chief clerk, Grete and the violin, the apple lodged in his back, Die Verwandlung."
ORIGIN = {
    "maker": "a young man who sells cloth",
    "today": "he was going to be late as well",
    "needs": "to turn over",
}
BED, BEETLE, ROOM = W.TEAMS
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
    for m in range(17):                                                       # he was on his back and his back was all hard
        t = -0.95 + 1.9 * (m + 0.5) / 17; r = math.sqrt(1 - t * t) ** 0.75; k = 15
        for i in range(k):
            a = math.radians(-156 + 132 * (i + 0.5) / k); o = P(0, math.sin(a) * 500, math.cos(a) * 540); p = P(t * 760, 0, 0) + o * r; fill(w, p + UP * 20, P(t * 0.7, math.sin(a), math.cos(a)), X, (math.radians(132) / k * 520 * r * 0.96, 17, 82), W.BLUE if m % 4 == 0 else BEETLE, "his back was all hard", 446, 1130) if 446 < np.linalg.norm(p) else None
    for m in range(8):                                                        # and there was a big round tummy with stripes on it
        t = -0.80 + 1.6 * m / 7; r = math.sqrt(1 - t * t) ** 0.75
        for i in range(17): a = math.radians(8 + 164 * (i + 0.5) / 17); p = P(t * 720, math.sin(a) * 505 * r + 30, math.cos(a) * 520 * r); fill(w, p, P(t * 0.7, math.sin(a), math.cos(a)), X, (math.radians(164) / 17 * 512 * r * 0.95, 18, 50), W.BLUE if m % 2 else ROOM, "a big round tummy with stripes on it", 446, 1130) if np.linalg.norm(p) > 446 else None
    for n in range(12):                                                       # and they were all doing something different
        g = -1 if n % 2 else 1; x = -430 + 172 * (n // 2); wv = math.sin(n * 2.3); b = P(x, -150, g * 520); kn = P(x + 90 * wv, 420 + 60 * math.sin(n), g * (690 + 40 * math.cos(n))); an = P(x + 190 * wv, 700 + 130 * math.cos(n * 1.7), g * (400 + 130 * math.sin(n * 1.3)))
        tp = an + P(80 * wv, 60, -g * 60); pts = [q if np.linalg.norm(q) < 1070 else q * 1070 / np.linalg.norm(q) for q in (b, kn, an, tp)]; tube(w, pts, [44, 34, 24, 10], BEETLE, "they were all doing something different", 7, 42, lambda t, k: W.BLUE if 0.30 < t < 0.40 or t > 0.93 else BEETLE)
    hd = P(-840, 40, -60); ball(hd, (150, 170, 180), BEETLE, "it did not come out very well", 44, 14, lambda q: W.BLUE if q[0] > 0.75 else BEETLE); [ball(hd + P(-60, 90, -130 * g), 44, ROOM, "it did not come out very well", 23, 12) for g in (-1, 1)]
    for g in (-1, 1): tube(w, [hd + P(-90, 120, 60 * g), hd + P(-130, 330, 120 * g), hd + P(-20, 470, 190 * g), hd + P(120, 520, 210 * g)], [15, 13, 11, 9], ROOM, "it did not come out very well", 5, 40, lambda t, k: W.BLUE if t > 0.85 else ROOM); [fill(w, hd + P(-150 + 20 * m, -60 - 30 * m, 40 * g), -X, P(0.3, -1, -0.4 * g), (22, 14, 38), ROOM, "it did not come out very well", 446, 1130) for m in range(3)]
    ap = P(560, 470, 470); ball(ap, 92, ROOM, "his dad threw an apple at him", 34, 13, lambda q: W.BLUE if q[0] < -0.75 else ROOM); rod(ap + UP * 86, ap + P(20, 140, 0), 13, BED, "his dad threw an apple at him", 30)
    for x in range(-10, 9): [fill(w, P(x * 84 + 40, -610 - 6 * abs(z), z * 84), UP, X, (80, 38, 80), W.BLUE if (x + z) % 2 == 0 else BED, "he had set his alarm", 446, 1130) for z in range(-6, 7) if np.linalg.norm(P(x * 84, -610, z * 84)) < 1090]      # he had set his alarm
    for z in range(-6, 7): [fill(w, P(-960 - 0, -560 + 82 * h, z * 80), X, UP, (76, 26, 78), W.BLUE if h == 5 else BED, "he had set his alarm", 446, 1130) for h in range(6) if np.linalg.norm(P(-960, -560 + 82 * h, z * 80)) < 1100]; [fill(w, P(760, -560 + 82 * h, z * 80), X, UP, (76, 26, 78), W.BLUE if h == 2 else BED, "he had set his alarm", 446, 1130) for h in range(3)]
    for q in range(16): x = -40 + 50 * q; [fill(w, P(x, -560 - 74 * m + 20 * math.sin(q * 0.9), -520 - 30 * math.sin(q * 0.8 + m) - 12 * m), P(0.3 * math.cos(q * 0.8), 0.2, -1), UP, (47, 14, 71), W.BLUE if m == 3 or (q + m) % 5 == 0 else BED, "he thought that he had missed his train", 446, 1130) for m in range(5) if np.linalg.norm(P(x, -560 - 74 * m, -540)) < 1090]
    for g in (0, 1): [rod(P(x, -640, 480 * (2 * g - 1)), P(x, -900, 480 * (2 * g - 1)), 40, BED, "he had set his alarm", 50) for x in (-700, 640)]
    ck = P(-560, -780, -580); disc(ck, P(0.1, 0.2, -1), 84, ROOM, "it was half past six", 28, 22, lambda t: W.BLUE if t < 0.7 else ROOM); [fill(w, ck - Z * 26 + W.unit(P(math.sin(q), math.cos(q), 0)) * 30, -Z, P(math.sin(q), math.cos(q), 0), (13, 12, 54), BEETLE, "it was half past six", 446, 1130) for q in (math.pi, -2.9 * 0 + math.pi * 1.08)]; [ball(ck + P(58 * g, 86, 0), 32, ROOM, "it was half past six", 19, 11) for g in (-1, 1)]; [rod(ck + P(40 * g, -70, 0), ck + P(66 * g, -112, 0), 15, ROOM, "it was half past six", 28) for g in (-1, 1)]
    dr = P(900, -300, -200)                                                   # they were all outside the door
    for h in range(9): [fill(w, dr + P(0, -270 + 66 * h, -130 + 65 * z), X, UP, (61, 22, 62), W.BLUE if z in (1, 3) and h in (1, 2, 5, 6) else ROOM, "they were all outside the door", 446, 1130) for z in range(5) if np.linalg.norm(dr + P(0, -270 + 66 * h, -130 + 65 * z)) < 1105]
    for n, (x, z, dm, arm) in enumerate(((560, -600, BEETLE, ((0.3, 1.5), (-0.6, 0.6))), (390, -640, BED, ((0.7, 1.4), (0.7, 1.4))), (200, -680, ROOM, ((0.9, 0.5), (0.9, 0.4))))): man(w, P(x * 0.9, -890, z * 0.86), W.unit(P(0.25 * (n == 0), 1, 0)), P((1, -1, -1)[n], 0, -0.4), dm, 1.45, arm, (1.0, 0.2, 0.2)[n], part="and everybody screamed")
    disc(P(504, -890, -516) + P(66, 290, 0), W.unit(P(0.25, 1, 0)), 58, BEETLE, "and everybody screamed", 26, 13)
    for x in range(-11, 12): [fill(w, P(x * 84, -935, z * 84), UP, X if (x + z) % 2 else Z, (80, 18, 80), W.BLUE if (x + z) % 4 == 0 else ROOM if (x + z) % 2 else BED, "he found out that he could go on the ceiling", 446, 1130) for z in range(-8, 9) if np.linalg.norm(P(x * 84, -935, z * 84)) < 1108]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was half past six", "and everybody screamed", "it did not come out very well", "his dad threw an apple at him", "limb", "they were all doing something different", "a big round tummy with stripes on it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "family": eye([200, -480, -1600], [100, -720, 0], 60),
    "above": eye([-560, 900, -1100], [0, 60, 0], 84),
    "head": eye([-1220, 260, -900], [-200, 0, 0], 82),
}
PARTS = {"nucleus": "Clocks", "membrane": "Casements", "cytoplasm": ("Apple", "even"), "sky": "Bedroom"}
FLORA = [
    {"species": "PassionFlower", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clematis", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Spoonbill", "Time", 3), ("Goose", "Mass", 3), ("Mouse", "Mass", 3), ("FlyingFrog", "Space", 3), ("Platypus", "Charge", 3))]
HIVES = []
