"""It is a red light and there is a glove on the green one.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasnotevenred"
SEED = 3295
NAME = "They Played a Game With the Real Money"
DESCRIPTION = "The signal was green. So one of them climbed up and he put a glove over it, a big leather one, and he had four batteries, and he made the red one come on. And the train stopped. It was three in the morning. And the driver looked out and he said to the other man, go and ring them up. And the wires were cut. And there were fifteen men in the hedge. And they had brought a driver of their own, and he was somebody they knew, and he was quite old, and he had never driven that sort. He could not make it go. So they had to get the real one back. And they went on as far as a bridge. And they stood in a line all the way down the bank, and they passed the bags along, like you do with buckets. There were a hundred and twenty of them. It took half an hour. And one of them looked at his watch and he said, that is it, and they left eight behind. And they went to a farm, and there was nothing to do, so they played Monopoly. With the money. And they were ever so careful, and they wiped it all down. Only not the ketchup. And not the Monopoly."
SUBJECT = "The Great Train Robbery of August 1963: the glove over the green signal and battery-lit red light at Sears Crossing, the Glasgow to London mail train, mailbags passed by human chain down Bridego Bridge, Leatherslade Farm and the Monopoly set"
ORIGIN = {
    "maker": "a railway, for telling trains what to do",
    "today": "it is three in the morning and it is nice and quiet",
    "needs": "four batteries",
}
LAMP, NIGHT, GLOVE = W.TEAMS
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
    for R, z, dm in ((480, -40, LAMP), (540, -30, NIGHT), (600, -50, LAMP)):  # it is a red light and there is a glove on the green one
        k = round(math.tau * R / 62); [fill(w, P(math.cos(a) * R, math.sin(a) * R, z), -Z, P(-math.sin(a), math.cos(a), 0), (57, 40, 60), W.BLUE if i % 9 == 0 else dm, "the signal was green", 446, 1130) for i, a in enumerate([math.tau * j / k for j in range(k)])]
    for i in range(27): a = -0.10 + (math.pi + 0.2) * i / 26; [fill(w, P(math.cos(a) * 640, math.sin(a) * 640, -100 - 78 * m), P(math.cos(a), math.sin(a), 0), P(-math.sin(a), math.cos(a), 0), (74, 24, 74), W.BLUE if m == 4 else LAMP, "the signal was green", 446, 1130) for m in range(5)]
    for y in range(17): [fill(w, P(x * 78, 900 - 104 * y + 0, 330), -Z, UP, (72, 24, 97), W.BLUE if abs(x) == 4 and y % 2 else NIGHT, "the signal was green", 446, 1130) for x in range(-4, 5) if 452 < np.linalg.norm(P(x * 78, 900 - 104 * y, 330)) < 1095]
    for i in range(24): a = math.tau * i / 24; [fill(w, P(math.cos(a) * r, 860 + math.sin(a) * r * 0.9, -40), -Z, P(-math.sin(a), math.cos(a), 0), (40, 30, r * 0.25), LAMP if r > 100 else W.BLUE, "there is a glove on the green one", 446, 1130) for r in (90, 140, 190) if np.linalg.norm(P(math.cos(a) * r, 860 + math.sin(a) * r * 0.9, -40)) < 1090]
    gc = P(0, 850, -180)                                                      # a big leather one
    for v in W.fibonacci(74): fill(w, gc + v * P(128, 120, 52), v / P(128, 120, 52), W.tangent_pair(v)[0], (48, 24, 48), W.BLUE if v[1] < -0.72 else GLOVE, "a big leather one", 446, 1130) if np.linalg.norm(gc + v * P(128, 120, 52)) < 1100 else None
    for j in range(4): d = W.unit(P(-0.62 + 0.36 * j, -1, -0.10)); [fill(w, gc + P(-84 + 56 * j, -100, -20) + d * 46 * m, -Z, d, (47, 74, 44), W.BLUE if m == 3 else GLOVE, "a big leather one", 446, 1130) for m in range(4)]
    [fill(w, gc + P(140 + 34 * m, 10 - 40 * m, -20), -Z, P(0.6, -0.8, 0), (46, 42, 48), GLOVE, "a big leather one", 446, 1130) for m in range(3)]
    for j in range(4): b = P(-560 + 0 * j, 520 + 84 * j, -260 + 30 * j); [fill(w, b + P(math.cos(a) * 34, 0, math.sin(a) * 34) + UP * 36 * m, P(math.cos(a), 0, math.sin(a)), UP, (32, 14, 34), GLOVE if m else W.BLUE, "he had four batteries", 446, 1130) for m in (-1, 0) for a in [math.tau * q / 7 for q in range(7)]]; fill(w, b + UP * 26, UP, X, (26, 20, 26), NIGHT, "he had four batteries", 446, 1130)
    tx = 330                                                                  # and the train stopped
    fr = P(-520, -560, -330); td = W.unit(P(0.75, 0.0, 0.66)); ts = np.cross(UP, td)
    for m in range(-1, 11):
        for i in range(17):
            a = math.pi * (i / 16) * 1.0 - 0.0; p = fr + td * 78 * m + ts * math.cos(a) * 160 + UP * (30 + math.sin(a) * 190); fill(w, p, ts * math.cos(a) + UP * math.sin(a), td, (40, 22, 74), W.BLUE if i in (3, 13) else GLOVE if m % 5 == 2 and i in (4, 5, 11, 12) else LAMP if i in (0, 1, 15, 16) else NIGHT, "and the train stopped", 446, 1130) if 452 < np.linalg.norm(p) < 1100 else None
    f0 = fr - td * 124
    for i in range(-3, 4): [fill(w, f0 + ts * 44 * i + UP * (50 + 44 * j), -td, UP, (41, 26, 41), GLOVE if j == 3 and abs(i) in (1, 2) else W.BLUE if j == 0 else LAMP if (i + j) % 2 else NIGHT, "and the train stopped", 446, 1130) for j in range(5) if math.hypot(i * 44, j * 40) < 200]
    for g in (-1, 1): [fill(w, fr + td * 70 * m + ts * 90 * g - UP * 50, UP, td, (30, 26, 66), W.BLUE, "and the train stopped", 446, 1130) for m in range(-6, 13) if np.linalg.norm(fr + td * 70 * m) < 1060]
    [fill(w, fr + td * 70 * m - UP * 84, UP, ts, (30, 26, 280), LAMP if m % 2 else GLOVE, "and the train stopped", 446, 1130) for m in range(-6, 13) if np.linalg.norm(fr + td * 70 * m - UP * 84) < 1050]
    for n in range(12):                                                       # and they passed the bags along like you do with buckets
        t = n / 11; c = P(60 + 700 * t, -690 - 170 * math.sin(t * 2.0), -620 + 520 * t); c = c * min(1, 1070 / np.linalg.norm(c)); man(w, c, UP, W.unit(P(0.4, 0, -0.9)), (NIGHT, GLOVE, NIGHT)[n % 3], 0.95, ((1.6, 0.2), (1.5, 0.6)), 0.1, hat=(LAMP, W.BLUE)[n % 2], part="they stood in a line all the way down the bank"); b = c + P(70, 110, -20); ball(b, (32, 38, 30), LAMP if n % 2 else GLOVE, "they passed the bags along",24, 13); fill(w, b + UP * 58, -Z, UP, (18, 18, 26), W.BLUE, "they passed the bags along", 446, 1130)
    bq = P(690, 330, -420)                                                    # so they played Monopoly
    for i in range(7):
        for j in range(7): fill(w, bq + P((i - 3) * 50, (j - 3) * 38, (j - 3) * 32), P(0, 0.64, -0.77), X, (46, 18, 46), W.BLUE if 0 < i < 6 and 0 < j < 6 else (NIGHT, GLOVE, LAMP)[(i + j) % 3], "so they played Monopoly", 446, 1130)
    [fill(w, bq + P(-60 + 44 * i, 40 + 6 * i, -40), -Z, UP, (28, 28, 34), LAMP if i % 2 else GLOVE, "so they played Monopoly", 446, 1130) for i in range(4)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a big leather one", "there is a glove on the green one", "he had four batteries", "they passed the bags along", "they stood in a line all the way down the bank", "so they played Monopoly", "the signal was green", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "glove": eye([-360, 700, -1080], [0, 560, 0], 84),
    "bags": eye([760, -460, -1000], [220, -560, 0], 84),
    "train": eye([-960, -340, -560], [-60, -340, 0], 90),
}
PARTS = {"nucleus": "Thecoral", "membrane": "Signals", "cytoplasm": ("Envelope", "even"), "sky": "Longviaduct"}
FLORA = [
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Bromeliad", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Daffodil", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Grasshopper", "Charge", 4), ("Butterfly", "Space", 3), ("Macaw", "Time", 3), ("Cicada", "Charge", 5), ("PeacockSpider", "Mass", 4))]
HIVES = []
