"""It is a very small island and they could not see it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theycouldhearherbutnot"
SEED = 3233
NAME = "They Could Hear Her and She Could Not Hear Them"
DESCRIPTION = "She wanted to go all the way round, at the fat bit, and nobody had ever done it. And she had done most of it. There was only the big sea left. And in the middle of it there was an island, but it was a really little one, it was flat and it was only as long as a runway, and they had to find it because of the petrol. And there was a ship there, and it was making smoke so that she would see it. And the man on the ship could hear her on the radio, and she was so loud that he ran outside to look. She said, we must be on you, but cannot see you. And he was talking to her and talking to her and it was the wrong sort of radio. And there were clouds, and they all make shadows on the water, and every one of them looks like an island. And they looked for her for sixteen days. People are still looking."
SUBJECT = "Amelia Earhart's last flight, 2 July 1937: her twin-engined Lockheed Electra head on with its propellers, looking for Howland Island in the Pacific, the coastguard cutter Itasca making smoke below and cloud shadows on the sea"
ORIGIN = {
    "maker": "somebody who had only got the big sea left",
    "today": "still looking out for some smoke",
    "needs": "the other sort of radio",
}
PLANE, SEA, SMOKE = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    ca, sa, cb, sb = math.cos(0.30), math.sin(0.30), math.cos(0.34), math.sin(0.34)
    M = np.array([[ca, -sa, 0], [sa, ca, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, cb, -sb], [0, sb, cb]])      # it is banking and looking down
    def G(p, n, al, size, dom, part, *rest): fill(w, M @ p, M @ n, M @ al, size, dom, part, 446, 1130)
    for m in range(17):                                                      # she had done most of it
        z = -240 + 78 * m; r = 500 if m < 7 else 500 - 38 * (m - 6); n = round(math.tau * r / 82)
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; v = P(math.cos(a), math.sin(a), 0); p = v * r + Z * z + UP * (6 * max(0, m - 6))
            if 480 < np.linalg.norm(p) < 1112: G(p, v, Z, (math.tau * r / n * 0.92, 18, 74), SMOKE if m % 6 == 5 else W.BLUE if (i + m) % 6 == 0 else PLANE, "she was going to go all the way round",0)
    for i in range(24):                                                      # the front of it, with the windows
        a = math.tau * i / 24; v = P(math.cos(a), math.sin(a), 0); G(v * 446 - Z * 300, v - Z * 0.8, P(-v[1], v[0], 0), (74, 22, 108), W.BLUE if 3 < i < 9 else SMOKE if i % 2 else PLANE, "she was going to go all the way round",0)
    for e in (-1, 1):
        for i in range(10):                                                  # two wings
            x = 540 + 57 * i; ch = 7 - int(i * 0.45)
            for k in range(ch):
                for s in (0, 1):
                    p = P(e * x, -130 + 9 * i + (26 if s else -14) * (1 - 0.06 * i), -110 + 62 * k)
                    if np.linalg.norm(p) < 1112: G(p, UP * (1 if s else -1), Z, (54, 14, 59), SMOKE if i == 8 else W.BLUE if (i + k) % 5 == 0 else PLANE, "it had got two engines",0)
        c = P(e * 720, -110, -250)                                           # and an engine on each
        for m in range(5):
            r = 128 - 10 * abs(m - 1)
            for i in range(13): a = math.tau * (i + 0.5 * (m % 2)) / 13; v = P(math.cos(a), math.sin(a), 0); G(c + v * r + Z * 52 * m, v, Z, (math.tau * r / 13 * 0.92, 18, 50), W.BLUE if m == 0 else PLANE if i % 4 else SMOKE, "it had got two engines",0)
        for i in range(9): a = math.tau * i / 9; v = P(math.cos(a), math.sin(a), 0); G(c + v * 66 - Z * 6, -Z, v, (26, 40, 66), SEA if i % 2 else W.BLUE, "it had got two engines",0)
        for g in range(3):                                                   # with the propellers going
            a = math.tau * g / 3 + 0.5 * e; v = P(math.cos(a), math.sin(a), 0); t = P(-v[1], v[0], 0)
            for i in range(5): G(c - Z * 74 + v * (42 + 44 * i), -Z + t * 0.5, v, (40 - 3 * abs(i - 2), 14, 42), W.BLUE if i == 4 else SMOKE, "the propellers were going round",0)
        for g in range(30):
            a = math.tau * g / 30; v = P(math.cos(a), math.sin(a), 0)
            if g % 10 > 5: G(c - Z * 74 + v * 262, v, P(-v[1], v[0], 0), (13, 13, 50), W.BLUE, "the propellers were going round",0)
        for i in range(5):                                                   # and two tails
            for k in range(3):
                p = P(e * 330, 300 + 58 * i, 830 + 60 * k); G(p, X * e, UP, (56, 18, 55), SMOKE if i == 4 else W.BLUE if (i + k) % 4 == 0 else PLANE, "she was going to go all the way round",0) if np.linalg.norm(p) < 1112 else None
    for i in range(-5, 6):
        for k in range(3): G(P(62 * i, 290, 820 + 62 * k), UP, X, (59, 18, 59), W.BLUE if (i + k) % 4 == 0 else PLANE, "she was going to go all the way round",0)
    def isl(x, z): return sum(((x - a) / c) ** 2 + ((z - b) / d) ** 2 < 1 for (a, b, c, d) in ((-560, -330, 170, 74), (250, -620, 190, 70), (620, 190, 130, 90), (-300, 480, 200, 90), (-700, 330, 110, 70)))
    for i in range(-15, 16):                                                 # there was only the big sea left
        for k in range(-15, 16):
            x, z = 66 * i, 66 * k; p = P(x, -700 + 26 * math.sin(0.011 * x + 0.017 * z) + 14 * math.sin(0.03 * z), z)
            if np.linalg.norm(p) < 1112 and (i * 3 + k * 5) % 9: fill(w, p, UP + X * 0.3 * math.cos(0.011 * x + 0.017 * z), X, (62, 16, 62), PLANE if isl(x, z) else W.BLUE if (i * 5 + k * 3) % 11 == 0 else SEA, "they all make shadows on the water", 446, 1130)
    sc = P(-250, -640, -700)                                                 # there was a ship there
    for m in range(4):
        for i in range(-5, 6):
            for g in (-1, 1):
                if abs(i) < 6 - (m == 0): fill(w, sc + X * 40 * i + P(0, 30 * m - 20, g * (46 - 1.4 * i * i + 5 * m)), Z * g, X, (28, 14, 38), W.BLUE if m == 3 or i % 4 == 0 else SMOKE if m < 2 else SEA, "there was a ship there", 446, 1130)
    for (dx, hh) in ((-40, 2), (44, 3)): 
        for m in range(hh): fill(w, sc + P(dx, 120 + 44 * m, 0), Z, UP, (70 - 16 * m, 60, 42), W.BLUE if m % 2 else SMOKE, "there was a ship there", 446, 1130)
    man(w, sc + P(-150, 90, 0), UP, -Z, W.BLUE, 0.5, ((0.4, 1.4), (0.6, 1.2)), 0.1, hat=SMOKE, part="he was so surprised that he ran outside to look")
    for i in range(46):                                                      # and it was making smoke so that she would see it
        t = i / 45; a = 2.4 * i; r = 24 + 110 * t; p = sc + P(80 - 480 * t * t + math.cos(a) * r, 230 + 60 * t ** 0.6 + math.sin(a) * r * 0.5, -40 - 60 * t + math.sin(1.7 * a) * r * 0.4)
        if 500 < np.linalg.norm(p) < 1100: fill(w, p, W.unit(P(math.cos(a), math.sin(a), -0.5)), X + UP * 0.4 * math.sin(a), (44 + 26 * t, 15, 52 + 26 * t), W.BLUE if i % 5 == 0 else SMOKE, "it was making smoke so that she would see it", 446, 1130)
    il = P(330, -650, -640)                                                  # it was a really little one
    for i in range(-3, 4): fill(w, il + X * 44 * i + UP * 14, UP, X, (70 - 7 * abs(i), 26, 42), SMOKE if abs(i) < 3 else W.BLUE, "it was a really little one", 446, 1130)
    for i in range(-2, 3): fill(w, il + X * 44 * i + UP * 34, UP, X, (13, 13, 30), W.BLUE, "it was a really little one", 446, 1130)
    for i, (x, y, z, k) in enumerate(((-760, 420, -300, 1.0), (640, 560, -330, 1.1), (-240, 860, -200, 1.0), (300, 800, 420, 1.2), (-700, 440, 500, 1.2))):      # and there were clouds
        for j in range(4): ball(P(x - 110 * k + 74 * k * j, y + 26 * (j % 2), z + 16 * (j % 3)), (64 * k, 40 * k, 56 * k), SEA, "there were clouds", 32, 13, lambda q: W.BLUE if q[1] > -0.2 else SEA)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he was so surprised that he ran outside to look", "limb", "there was a ship there", "it was a really little one", "the propellers were going round", "it had got two engines", "she was going to go all the way round", "it was making smoke so that she would see it", "there were clouds", "they all make shadows on the water")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "ship": eye([-420, -340, -1250], [-160, -520, -400], 84),
    "wing": eye([1080, 380, -560], [200, -80, 0], 96),
    "tail": eye([-540, 620, 1140], [0, 0, 100], 98),
}
PARTS = {"nucleus": "Balloons", "membrane": "Telegraph", "cytoplasm": ("Gull", "even"), "sky": "Wasburied"}
FLORA = [
    {"species": "TubeSponge", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaPalm", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.42},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Padina", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.48},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Enhydra", "Space", 4), ("Krill", "Charge", 5), ("Guitarfish", "Mass", 4), ("Puffer", "Time", 4), ("Cuttlefish", "Mass", 1))]
HIVES = []
