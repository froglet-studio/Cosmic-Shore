"""They are having a fight with the sea and they are winning.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "putthemallinyourhat"
SEED = 3274
NAME = "The Sea Did Not Say Anything"
DESCRIPTION = "He was in charge of everything, and he was only twenty eight, and he was not well. And he took the army up to the top of France, all of it, thousands and thousands. And they thought that they were going to get in the boats and go to Britain, and they did not want to. And he stood them in a long line on the beach. And they had all of the big machines for throwing rocks, and they pointed them at the water. And he went out a bit in a boat, and he came back, and he sat on a very high chair. And then he shouted. And nobody knew what he meant. And he said it again. He said, pick up the shells. So they did. They put them in their hats. They put them in their skirts. And there were big hard men with scars, and they were going, oh, that is a nice one. And he said, well done, we have beaten the sea. And they all got some money. And he built a lighthouse. And they took the shells home to Rome, in boxes, and they had a parade. And he had a horse, and it had got its own house."
SUBJECT = "Caligula's war against the sea, AD 40: Roman legions drawn up on the shore at Boulogne ordered to gather seashells in their helmets as spoils of the ocean, ballistas aimed at the waves, the emperor on a high tribunal, the lighthouse and his horse Incitatus"
ORIGIN = {
    "maker": "a young man on a very high chair",
    "today": "they have got enough now",
    "needs": "somebody to tell the sea",
}
CREST, HELM, SEA = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    tc, ts = math.cos(0.80), math.sin(0.80); tilt = lambda v: P(v[0], v[1] * tc + v[2] * ts, -v[1] * ts + v[2] * tc)      # somebody has tipped it up so that you can see
    def G(p, n, d, sz, col, part, *lim):
        fill(w, tilt(p), tilt(n), tilt(d), sz, col, part, 446, 1108)
    for i in range(620):                                                     # they put them in their hats
        g = i * W.GOLDEN; y = -1 + 1.16 * (i + 0.5) / 620; r = math.sqrt(max(0, 1 - y * y)); q = P(math.cos(g) * r, y, math.sin(g) * r)
        G(q * P(540, 560, 540) + UP * 40, q, UP - q * q[1], (62, 26, 62), W.BLUE if abs(q[0]) < 0.05 or i % 23 == 0 else HELM, "they put them in their hats", 446, 1130)
    for i in range(52):                                                      # and look at the size of the hat
        a = math.tau * i / 52; v = P(math.cos(a), 0, math.sin(a)); dy = 0; [G(v * (548 + 44 * g) + UP * (130 + dy - 13 * g), UP * 0.9 + v * 0.3, v, (math.tau * 580 / 52 * 0.95, 30, 42), W.BLUE if (i + g) % 5 == 0 else HELM, "they put them in their hats", 446, 1130) for g in range(3)]
    for e in (-1, 1):                                                        # two bits for the cheeks
        for m in range(6): [G(P(e * (600 + 20 * m), 190 + 58 * m, 60 + 52 * k), X * e, UP + Z * 0.05 * k, (50, 24, 55), W.BLUE if abs(k) == 2 - (m > 3) or m == 5 else HELM, "they put them in their hats", 446, 1130) for k in range(-2 + (m > 3), 3 - (m > 3))]
    for i in range(34):                                                      # with a big red brush on it
        a = math.pi * (1.02 + 0.96 * i / 33); v = P(0.0, math.sin(a), math.cos(a)); c = v * 600 + UP * 40
        for m in range(4): [G(c + v * (30 + 52 * m) + X * 32 * g, X * g, v + P(0, 0, 0.12 * math.sin(i)), (math.pi * 700 / 33 * 0.9, 20, 50), W.BLUE if m == 0 else CREST, "with a big red brush on it", 446, 1130) for g in (-1, 1)] if True else None
    def shell(c, n, u, k, dm, part, rb=9):                                   # oh, that is a nice one
        n = W.unit(n); u = W.unit(u - n * (n @ u)); s = np.cross(n, u)
        for i in range(rb):
            a = (i - (rb - 1) / 2) * 0.235; d = u * math.cos(a) + s * math.sin(a)
            for m in range(4): R = (40 + 44 * m) * k; G(c + d * R + n * (34 * math.sin(math.pi * (m + 0.6) / 4.4)) * k, n + d * 0.5 * (m - 1.5) / 2 + s * 0.16 * (-1) ** i, d, (R * 0.225 + 5, 15, 42 * k), W.BLUE if m == 3 or i % 4 == 2 and m > 1 else dm, part, 446, 1130)
        [G(c + s * g * 26 * k, n, s, (26 * k, 17, 32 * k), W.BLUE, part, 446, 1130) for g in (-1, 1)]
    def whelk(c, d, k, dm, part):
        d = W.unit(d); a1, a2 = W.tangent_pair(d)
        for i in range(44): t = i / 43; a = 0.62 * i; r = 84 * (1 - t) ** 0.85 * k + 8; v = a1 * math.cos(a) + a2 * math.sin(a); G(c + d * 210 * t * k + v * r, v - d * 0.3, np.cross(d, v) + d * 0.2, (34 * k * (1 - 0.6 * t), 18, r * 0.62 + 6), W.BLUE if i % 5 == 0 else dm, part, 446, 1130)
    for (a, y, k, dm) in ((-2.45, 330, 1.35, CREST), (-0.75, 340, 1.3, SEA), (0.5, 400, 1.5, CREST), (1.6, 440, 1.4, SEA), (2.7, 400, 1.45, HELM), (3.5, 360, 1.2, SEA)): v = P(math.cos(a), 0, math.sin(a)); shell(v * 470 + UP * (y - 60), -Z * 0.8 + UP * 0.5 + v * 0.2, UP + v * 0.6, k, dm, "pick up the shells, he said")
    whelk(P(120, 560, 120), P(0.5, 1, -0.2), 1.35, CREST, "pick up the shells, he said"); whelk(P(-190, 540, 80), P(-0.7, 0.9, -0.3), 1.2, SEA, "pick up the shells, he said")
    for i in range(5): d = W.unit(P(math.cos(math.tau * i / 5 + 0.3), math.sin(math.tau * i / 5 + 0.3), 0)); [fill(w, P(-380, 330, -520) + d * (24 + 40 * m), -Z + UP * 0.2, d, (44 - 11 * m, 18, 38), W.BLUE if m == 2 else HELM, "oh, that is a nice one", 446, 1130) for m in range(3)]      # a starfish got in as well
    for i in range(-15, 16):                                                 # they were having a fight with the sea
        for k in range(-15, 16):
            x, z = 66 * i, 66 * k; sea = z < -120 + 60 * math.sin(0.006 * x); hy = (34 * math.sin(0.022 * z + 0.004 * x) if sea else 26); p = P(x, -880 + hy, z)
            if np.linalg.norm(p) < 1112: fill(w, p, UP - Z * (0.4 * math.cos(0.022 * z + 0.004 * x) if sea else 0), X, (62, 18, 62), W.BLUE if (hy > 28 and sea) or (i * 3 + k) % 11 == 0 else SEA if sea else HELM if (i + k) % 5 else CREST, "he stood them in a long line on the beach" if not sea else "having a fight with the sea", 446, 1130)
    for n in range(8):                                                       # there were big hard men with scars
        a = math.pi * (-0.86 + 0.72 * n / 7) ; c = P(math.cos(a) * 720, -830, math.sin(a) * 560); f = W.unit(P(-c[0] * 0.2, 0, -1)); s = np.cross(UP, f); bend = n % 3 == 1
        u0 = W.unit(UP + f * (0.9 if bend else 0)); man(w, c, u0, W.unit(f - UP * (0.9 if bend else 0)), CREST if n % 2 else HELM, 1.2, ((0.9, 0.5), (0.8, 0.5)) if bend else ((0.7, 1.1), (0.7, 1.1)), 0.15, hat=HELM if n % 2 else CREST, part="there were big hard men with scars")
        if not bend: [fill(w, c + UP * (150 + 0 * j) + f * 90 + s * 26 * j, UP * 0.6 + f, s, (24, 40, 24), W.BLUE if j == 0 else SEA, "oh, that is a nice one", 446, 1130) for j in (-1, 0, 1)]
    th = P(640, -840, 330)                                                   # and he sat on a very high chair
    for m in range(11): [fill(w, th + P(g * (60 - 2 * m), 56 * m, h * (60 - 2 * m)), P(g, 0, h), UP, (24, 24, 54), W.BLUE if m % 4 == 3 else CREST, "he sat on a very high chair", 446, 1130) for g in (-1, 1) for h in (-1, 1)]
    for m in range(1, 11, 2): fill(w, th + P(0, 56 * m, -58), -Z, X, (14, 14, 96), W.BLUE, "he sat on a very high chair", 446, 1130)
    [fill(w, th + P(48 * i, 620, 48 * k), UP, X, (46, 24, 46), CREST, "he sat on a very high chair", 446, 1130) for i in (-1, 0, 1) for k in (-1, 0, 1)]; [fill(w, th + P(48 * i, 660 + 50 * m, 74), Z, UP, (46, 18, 48), W.BLUE if m == 2 else CREST, "he sat on a very high chair", 446, 1130) for i in (-1, 0, 1) for m in range(3)]; sit(w, th + UP * 640, W.unit(P(-0.7, 0, -0.7)), SEA, 1.4, ((1.3, 1.0), (0.4, 0.5)), "he was in charge of everything")
    lh = P(-660, -840, 360)                                                  # and he built a lighthouse
    for m in range(12): r = 96 - 4.6 * m; [fill(w, lh + P(math.cos(b), 0, math.sin(b)) * r + UP * 60 * m, P(math.cos(b), 0, math.sin(b)), UP, (math.tau * r / 9 * 0.95, 22, 58), W.BLUE if m % 3 == 2 else SEA if m < 11 else CREST, "and he built a lighthouse", 446, 1130) for b in [math.tau * j / 9 for j in range(9)]]
    for m in range(3): [fill(w, lh + UP * (740 + 40 * m) + X * 12 * (-1) ** m * g, -Z if g > 0 else X, UP, (44 - 13 * m, 22, 40), CREST, "and he built a lighthouse", 446, 1130) for g in (-1, 1)]
    for x in (-230, 210):                                                    # all of the big machines for throwing rocks
        c = P(x, -830, -20); [rod(c + P(56 * g, 20, 90), c + P(56 * g, 40, -110), 24, HELM, "all of the big machines for throwing rocks", 44) for g in (-1, 1)]; rod(c + P(0, 60, 60), c + P(0, 220, 150), 24, CREST, "all of the big machines for throwing rocks", 44); [fill(w, c + P(80 * g, 26, 60 * h), X * g, UP, (56, 18, 56), W.BLUE, "all of the big machines for throwing rocks", 446, 1130) for g in (-1, 1) for h in (-1, 1)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "oh, that is a nice one", "pick up the shells, he said", "there were big hard men with scars", "he was in charge of everything", "he sat on a very high chair", "all of the big machines for throwing rocks", "limb", "with a big red brush on it", "they put them in their hats", "and he built a lighthouse", "having a fight with the sea", "he stood them in a long line on the beach")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "men": eye([-420, -420, -1260], [-60, -560, -200], 82),
    "shells": eye([360, 900, -760], [0, 260, 0], 86),
    "chair": eye([1000, 60, -720], [340, -160, 100], 88),
}
PARTS = {"nucleus": "Scallops", "membrane": "Starfish", "cytoplasm": ("Scallop", "even"), "sky": "Moonroad"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Crab", "Mass", 5), ("Swift", "Space", 3), ("Lantern", "Charge", 3))]
HIVES = []
