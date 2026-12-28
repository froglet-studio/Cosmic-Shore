"""They all went somewhere and they left one word.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theytookthehousesaswell"
SEED = 3281
NAME = "He Had Only Popped Out for Some Food"
DESCRIPTION = "There were a hundred and seventeen of them, and they had come over on a boat to live there, and nobody ever had before, not from where they were from. And there was a baby. She was the very first one. And they were running out of things. So her grandad said, I will go and get some more, and I will be back in three months. And they said, if we go anywhere, we will write it on a tree. And if it is bad we will put a cross on top. And he got home and there was a war on, and they took his boat off him. So it was three years. And it was her birthday when he got back. She would have been three. And they blew a trumpet from the boat, and they sang some songs, so that everybody would know it was them. And nobody came. And all of the houses were gone. Not knocked down. Taken down. And there was a big fence, and on one of the posts somebody had cut a word, and it was ever so neat. And on a tree there were just three letters. And there was not a cross. And then there was a storm, and he could not go and look. And that was that."
SUBJECT = "The lost colony of Roanoke, 1590: John White returning to find the settlers and his granddaughter Virginia Dare gone, the word CROATOAN carved on a palisade post and CRO on a tree, houses taken down, an empty fort"
ORIGIN = {
    "maker": "a hundred and seventeen people, and a baby",
    "today": "there is nobody in it",
    "needs": "somebody to be on time",
}
FENCE, WORD, SEA = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    G = {"C": "0111010001100001000010000100010111 0", "R": "", "O": "", "A": "", "T": "", "N": ""}
    G = {"C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"), "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"), "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"), "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"), "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"), "N": ("10001", "11001", "10101", "10101", "10011", "10001", "10001")}
    def write(txt, at, s, dom, part):                                         # and it was ever so neat
        for j, ch in enumerate(txt):
            o, u, n = at(j)
            for r in range(7):
                for q in range(5):
                    if G[ch][r][q] == "1": fill(w, o + u * (q - 2) * s + UP * (3 - r) * s * 1.05 + n * 34, n, UP, (s * 0.92, 26, s * 0.98), dom, part, 446, 1130)
    N = 30; R = 700                                                           # and there was a big fence
    for i in range(N):
        a = -math.pi / 2 + math.tau * (i + 0.5) / N; v = P(math.cos(a), 0, math.sin(a)); u = P(-v[2], 0, v[0]); front = min(abs(i), abs(N - 1 - i)) < 4; gap = i in (11, 12, 13)
        if gap: continue
        top = -200 if front else 60 + 60 * math.sin(i * 2.3)
        for m in range(40):
            y = -800 + 58 * m
            if y > top: break
            [fill(w, v * R + u * 50 * k + UP * (y + 10 * k), v, UP, (47, 22, 54), FENCE if (i + m // 5) % 5 else W.BLUE, "and there was a big fence", 446, 1130) for k in (-1, 0, 1)]
        [fill(w, v * R + u * 50 * k + UP * (top + 40 + 10 * k), v, UP, (28, 28, 44), W.BLUE if k == 0 else FENCE, "and there was a big fence", 446, 1130) for k in (-1, 0, 1)]
        if i % 2 == 0: [fill(w, v * (R - 46) + UP * y, v, u, (40, 26, 140), SEA, "and there was a big fence", 446, 1130) for y in (-660, -300)]
    for y in range(4): [fill(w, P((i - 8.5) * 58, -520 + 52 * y, -716), -Z, X, (49, 24, 55), FENCE, "somebody had cut a word", 446, 1130) for i in range(18)]      # and there was one word
    write("CROATOAN", lambda j: (P((j - 3.5) * 124, -442, -716), X, -Z), 19.5, WORD, "they left one word")
    for g in (-1, 1): p = P(g * 800, 0, -120); [fill(w, p + P(0, y, 0) + P(math.cos(b), 0, math.sin(b)) * (96 + 40 * max(0, (-y - 480) / 200)), P(math.cos(b), 0, math.sin(b)), UP, (76, 40, 66), W.BLUE if (k + m) % 7 == 0 else (FENCE if g > 0 else SEA), "and on a tree there were just three letters", 446, 1130) for m, y in enumerate(range(-640, 560, 70)) for k, b in enumerate([math.tau * q / 8 for q in range(8)]) if np.linalg.norm(p + UP * y) < 1000]
    p = P(-800, 0, -120); vv = W.unit(P(-0.25, 0, -1)); uu = P(-vv[2], 0, vv[0]); write("CRO", lambda j: (p + UP * (170 - 170 * j) + vv * 74, uu, vv), 21, WORD, "and on a tree there were just three letters")
    for g in (-1, 1):                                                         # the trees have gone on growing, right over the top
        for j in range(5):
            e = (j - 2) * 0.5; pts = [P(g * 800, 470, -120), P(g * 640, 640 + 40 * j, -120 + 200 * e), P(g * (420 - 30 * j), 760 + 40 * j, 330 * e), P(g * 170, 830 + 30 * (j % 2), 420 * e)]; pts = [q * min(1, 1050 / np.linalg.norm(q)) for q in pts]; tube(w, pts, [48, 36, 26, 15], FENCE if g > 0 else SEA, "nobody came", 7, 44)
            for i in range(26): q = pts[1 + i % 3] + W.fibonacci(26)[i] * (90 + 10 * (i % 3)); fill(w, q, W.unit(W.fibonacci(26)[i] + UP * 0.6), W.tangent_pair(W.fibonacci(26)[i])[0], (62, 14, 84), W.BLUE if i % 6 == 0 else WORD if (i + j) % 3 == 0 else SEA, "nobody came", 446, 1130) if np.linalg.norm(q) < 1090 else None
    for h in range(9):                                                        # and all of the houses were gone, not knocked down, taken down
        r = 80 + 68 * h; k = max(5, round(math.tau * r / 82))
        for i in range(k):
            a = math.tau * i / k; p = P(math.cos(a) * r, -830, math.sin(a) * r); hs = any(abs(p[0] - x) < 120 and abs(p[2] - z) < 85 for x, z in ((-330, 60), (330, 60), (0, -300), (0, 400))); fill(w, p - UP * 30 * hs, UP, P(math.cos(a), 0, math.sin(a)), (74, 34, 64), W.BLUE if hs else (SEA, WORD)[h % 2], "and all of the houses were gone", 446, 1130)
    for x, z in ((-330, 60), (330, 60), (0, -300), (0, 400)): [fill(w, P(x + 130 * sx, -790, z + 95 * sz), UP, X, (34, 90, 34), WORD, "not knocked down taken down", 446, 1130) for sx in (-1, 1) for sz in (-1, 1)]; [fill(w, P(x + (i - 1) * 34, -770, z + 20), -Z, UP, (30, 40, 60), WORD, "not knocked down taken down", 446, 1130) for i in range(3)]
    c = P(150, -800, -480); [fill(w, c + P(math.cos(a) * 62, 26 + 26 * (abs(math.cos(a)) > 0.7), math.sin(a) * 40), P(math.cos(a), 0.4, math.sin(a)), UP, (36, 14, 54), W.BLUE if i % 4 == 0 else WORD, "she would have been three", 446, 1130) for i, a in enumerate([math.tau * j / 12 for j in range(12)])]
    for n in range(3): c = P(-150 + 90 * n, -815, -560 + 40 * n); man(w, c, UP, W.unit(P(0.2 * (n - 1), 0, 1)), (SEA, WORD, FENCE)[n], 0.95, ((2.2, 0.5) if n == 0 else (0.3, 0.3), (0.4, 0.4)), 0.1, hat=(WORD, FENCE, WORD)[n], part="he had only popped out for some food")
    s = P(330, 560, 560); s = s * (900 / np.linalg.norm(s))                   # and they sang some songs so that everybody would know it was them
    for i in range(9): x = (i - 4) * 48; [fill(w, s + P(x, 60 * (abs(i - 4) / 4) ** 2 - 40 * math.cos(b) * (1.2 - abs(i - 4) / 5), 60 * math.sin(b) * (1.15 - abs(i - 4) / 4.5)), P(0, -math.cos(b), math.sin(b)), X, (36, 16, 45), FENCE if abs(b) < 1 else W.BLUE, "they sang some songs so that everybody would know", 446, 1130) for b in (-1.4, -0.7, 0, 0.7, 1.4)]
    for i, hh in ((-1, 4), (0, 5), (1, 4)): [fill(w, s + P(i * 120, 60 + 46 * m, -14), -Z, X, (104 - 14 * m, 14, 42), WORD if m % 2 else W.BLUE, "they sang some songs so that everybody would know", 446, 1130) for m in range(hh)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "they left one word", "somebody had cut a word", "and on a tree there were just three letters", "she would have been three", "he had only popped out for some food", "not knocked down taken down", "they sang some songs so that everybody would know", "and there was a big fence", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "word": eye([0, -300, -1180], [0, -400, 0], 74),
    "inside": eye([560, 420, -620], [0, -420, 0], 96),
    "tree": eye([-900, 160, -760], [-300, 0, 0], 84),
}
PARTS = {"nucleus": "Threeofus", "membrane": "Script", "cytoplasm": ("Leaf", "even"), "sky": "Woodland"}
FLORA = [
    {"species": "BubbleCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "SeaGrapes", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "TubeSponge", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Mola", "Time", 2), ("Balistoides", "Charge", 4), ("Haliclystus", "Mass", 4), ("WhaleShark", "Space", 2), ("Tursiops", "Time", 2))]
HIVES = []
