"""They were in the hole for the wolves and they were green.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyonlyatebeans"
SEED = 3253
NAME = "They Would Only Eat the Beans"
DESCRIPTION = "It was harvest and everybody was in the field. And there were some holes there, that somebody had dug to catch wolves in. And there were two children in one. It was a boy and a girl. And they were green. They were green all over, their hands and everything, and they had got funny clothes on, and nobody knew what they were saying. And they were crying. And a knight took them home, and they gave them bread and they would not touch it. They gave them meat. And they did not eat anything for days. And then somebody went past with some beans, just pulled up, and they went mad for them. And they looked in the stalks, and there is nothing in the stalks, and they cried again until somebody showed them the pods. And after a while they ate other things and they went the usual colour. And the girl learned to talk, and she said that where they lived there was not any sun, it was always like just after tea. And they had heard some bells, and they went in a cave."
SUBJECT = "The Green Children of Woolpit, Suffolk, 12th century: a green-skinned boy and girl found by the harvesters in a wolf pit, who would eat only raw broad beans and came from a twilight land underground, following the sound of bells"
ORIGIN = {
    "maker": "somebody who was only trying to catch a wolf",
    "today": "she is the usual colour now",
    "needs": "some more beans",
}
COAT, GREEN, CORN = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    for e in (-1, 1):                                                        # there were two children in it and they were green
        c = P(e * 690, -760, -60); f = W.unit(P(-e, 0, -0.42)); s = np.cross(UP, f); k = 3.5
        for m in range(11):                                                  # they had got funny clothes on
            r = (74 + 9 * m) * (1.0 if e > 0 else 0.86) ; y = 470 - 46 * m; n = round(math.tau * r / 56)
            for i in range(n):
                a = math.tau * (i + 0.5 * (m % 2)) / n; v = f * math.cos(a) + s * math.sin(a); p = c + v * r + UP * y
                if 470 < np.linalg.norm(p) < 1112: fill(w, p, v + UP * 0.15, UP, (math.tau * r / n * 0.96, 18, 50), W.BLUE if m in (0, 10) or (i + m) % 7 == 0 else CORN if m % 4 == 2 else COAT, "they had got funny clothes on", 446, 1130)
        for g in (-1, 1): tube(w, [c + s * 52 * g + UP * 10, c + s * 56 * g - UP * 130], [44, 38], GREEN, "there were two children in it and they were green", 9, 44, lambda t, q: W.BLUE if q == 0 else GREEN)
        h = c + UP * 660 + f * 10                                            # their hands and everything
        for q in W.fibonacci(170):
            p = h + q * P(152, 170, 152); hair = q @ f < -0.05 or q[1] > 0.62
            if 480 < np.linalg.norm(p) < 1112: fill(w, p, q, W.tangent_pair(q)[0], (46, 17, 46), (CORN if e > 0 else COAT) if hair else W.BLUE if abs(q[1] + 0.5) < 0.07 and abs(q @ s) < 0.4 else GREEN, "they were green all over", 446, 1130)
        for g in (-1, 1): ball(h + f * 138 + s * g * 56 + UP * 24, 26, W.BLUE, "they were green all over", 13, 13, lambda q: COAT if q @ f > 0.55 else W.BLUE)
        for i in range(12): a = math.pi * (0.55 + 0.9 * i / 11); v = f * math.cos(a) + s * math.sin(a); [fill(w, h + v * (160 + 6 * m) - UP * (60 * m - 10), v, UP, (46, 15, 58), W.BLUE if m == 3 else CORN if e > 0 else COAT, "they were green all over", 446, 1130) for m in range(1, 4 if e > 0 else 2) if np.linalg.norm(h + v * (160 + 6 * m) - UP * (60 * m - 10)) < 1108]
        for g in (-1, 1): tube(w, [c + UP * 430 + s * 96 * g, c + UP * 270 + s * 130 * g + f * 110, P(e * 360, -560 + 20 * g, -330 - 60 * g)], [46, 42, 34], GREEN, "they were green all over", 9, 44, lambda t, q: COAT if t < 0.8 else W.BLUE if q == 0 else GREEN)
    for i in range(-10, 11):                                                 # somebody showed them the pods
        x = 62 * i; wd = 150 * math.cos(i / 10.6 * math.pi / 2) ** 0.7; y0 = -620 + 0.00034 * x * x
        for g in (-1, 1):
            for m in range(3): b = -math.pi / 2 + g * (0.35 + 0.46 * m); fill(w, P(x, y0 + math.sin(b) * wd * 0.8, -330 + math.cos(b) * wd * 1.1), P(0, math.sin(b), math.cos(b)), X, (wd * 0.46 + 13, 20, 59), W.BLUE if m == 2 else GREEN, "somebody showed them the pods", 446, 1130)
        if abs(i) < 9 and i % 3 == 0: ball(P(x, y0 + 14, -345), (66, 56, 50), W.BLUE, "somebody showed them the pods", 28, 14, lambda q: CORN if q[1] > 0.3 else W.BLUE)
    for i in range(7): fill(w, P(676 + 40 * i, -580 + 26 * i, -330), -Z, X + UP * 0.6, (24, 22, 44), GREEN, "somebody showed them the pods", 446, 1130) if False else None
    for n in range(40):                                                      # it was harvest and everybody was in the field
        a = math.tau * n / 40; R = 610 + 36 * (n % 3); v = P(math.cos(a), math.sin(a) , 0); b = P(math.cos(a) * R, math.sin(a) * R, 250)
        if math.sin(a) < -0.45: continue
        for m in range(7): p = b + v * 48 * m + Z * 10 * m; fill(w, p, -Z, v + X * 0.1 * math.sin(n + m), (22, 15, 46), W.BLUE if (n + m) % 7 == 0 else CORN, "it was harvest and everybody was in the field", 446, 1130) if np.linalg.norm(p) < 1112 else None
        for m in range(4):
            for g in (-1, 1): p = b + v * (210 + 30 * m) - Z * 14 + np.cross(Z, v) * g * 19; fill(w, p, -Z, v + np.cross(Z, v) * g * 0.7, (20, 15, 40), W.BLUE if m == 3 else CORN, "it was harvest and everybody was in the field", 446, 1130) if np.linalg.norm(p) < 1112 else None
    for i in range(260):                                                     # there were some holes there to catch wolves in
        g = i * W.GOLDEN; y = 1 - 2 * (i + 0.5) / 260; r = math.sqrt(1 - y * y); q = P(math.cos(g) * r, math.sin(g) * r, y)
        if q[2] < 0.02: continue
        fill(w, q * P(520, 520, 520), q, W.tangent_pair(q)[0], (72, 20, 72), W.BLUE if i % 8 == 0 else COAT if i % 3 else GREEN, "there were some holes there to catch wolves in", 446, 1130)
    for i in range(30): a = math.tau * i / 30; v = P(math.cos(a), math.sin(a), 0); fill(w, v * 505 - Z * 40, v - Z, P(-v[1], v[0], 0), (74, 30, 98), W.BLUE if i % 5 == 0 else COAT, "there were some holes there to catch wolves in", 446, 1130)
    wf = P(-130, -850, -560); beast(w, wf, UP, W.unit(P(0.9, 0, -0.3)), W.BLUE, 1.35, legs=52, neck=(24, 64), ears=20, nose=42, tail=((-30, -4), (-52, -26)), horns=None, trim=COAT, part="somebody had dug them to catch wolves in", head_turn=0.0)
    for (x, z, dm) in ((330, -500, CORN), (-430, -480, COAT)): man(w, P(x, -900, z), UP, W.unit(P(-x * 0.3, 0, 0.8)), dm, 1.1, ((0.4, 1.4), (0.6, 0.6)), 0.1, hat=W.BLUE, part="nobody knew what they were saying")
    for n in range(5):                                                       # they had heard some bells
        a = math.pi * (0.26 + 0.12 * n); c = P(math.cos(a) * 860, math.sin(a) * 900 - 40, -200)
        c = c * min(1, 960 / np.linalg.norm(c)); sw = 0.35 * (-1) ** n; ax = W.unit(P(sw, -1, 0)); u1 = W.unit(np.cross(ax, Z)); u2 = Z
        for m in range(4):
            r = 30 + 13 * m + 4 * m * m * 0.5
            for i in range(10): b = math.tau * i / 10; v = u1 * math.cos(b) + u2 * math.sin(b); fill(w, c + ax * (30 * m) + v * r, v - ax * 0.2, ax, (math.tau * r / 10 * 0.95, 14, 29), W.BLUE if m == 3 else CORN if n % 2 else COAT, "they had heard some bells", 446, 1130)
        ball(c + ax * 118, 16, GREEN, "they had heard some bells", 9, 13); fill(w, c - ax * 26, Z, UP, (26, 20, 30), GREEN, "they had heard some bells", 446, 1130)
    for i in range(-15, 16):
        for k in range(-15, 16):
            p = P(66 * i, -930, 66 * k)
            if np.linalg.norm(p) < 1112: fill(w, p, UP, X, (62, 18, 62), W.BLUE if (i * 3 + k) % 8 == 0 else GREEN if k < 2 else CORN, "it was harvest and everybody was in the field", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "they were green all over", "somebody showed them the pods", "there were two children in it and they were green", "they had got funny clothes on", "somebody had dug them to catch wolves in", "nobody knew what they were saying", "they had heard some bells", "limb", "there were some holes there to catch wolves in", "it was harvest and everybody was in the field")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "girl": eye([260, -60, -1290], [420, -60, -100], 80),
    "wolf": eye([-420, -560, -1230], [-60, -600, -200], 84),
    "back": eye([420, 420, 1160], [0, 0, 0], 96),
}
PARTS = {"nucleus": "Nineofthem", "membrane": "Wheat", "cytoplasm": ("Acorn", "even"), "sky": "Twilight"}
FLORA = [
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Strawberry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "Cocoa", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Litocranius", "Space", 4), ("Cordylus", "Charge", 4), ("Upupa", "Mass", 4), ("Zebra", "Mass", 2), ("Helix", "Time", 4))]
HIVES = []
