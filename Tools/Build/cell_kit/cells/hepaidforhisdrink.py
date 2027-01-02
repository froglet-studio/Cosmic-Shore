"""The stairs are down at the back and it is still flying.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hepaidforhisdrink"
SEED = 3290
NAME = "He Asked for Four Parachutes and Some Lunch"
DESCRIPTION = "He had a black tie on, and he sat at the back, and he had a bourbon and soda. And he gave the lady a note. And she thought it was his phone number, so she put it in her bag. And he said, miss, you had better look at that. And it said that he had got a bomb. And he opened his case a bit and there were some red sticks and a wire. And he wanted two hundred thousand dollars and four parachutes. And he let everybody off. And they never even knew. And he said thank you, and he tried to give her a tip. And then he said, now go to Mexico, but slowly, and not very high up. And he sent her in the front with the others. And there are some stairs at the back of that one, right under the tail. And a light came on, and it said that they were down. And they called him up, and they said, is there anything we can do for you. And he said, no. And it was pouring, and it was dark, and there were trees all the way down. And when they landed there was a tie. And eight years after that a boy dug up some of the money by a river. And that is it."
SUBJECT = "D. B. Cooper, the 1971 skyjacker who parachuted from the lowered rear airstair of a Boeing 727 over the forests of Washington with ransom money, black tie, briefcase bomb, never found"
ORIGIN = {
    "maker": "a man with a good tie",
    "today": "it is two hundred miles an hour and it is raining",
    "needs": "somebody who saw him land",
}
PLANE, NOTE, WOOD = W.TEAMS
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
    fx = W.unit(P(0.42, 0.16, 0.89)); rt = W.unit(np.cross(UP + X * 0.18, fx)); up = np.cross(fx, rt)      # that one has got stairs at the back
    at = lambda x, y, z: rt * x + up * y + fx * z
    for z in range(-3, 13):
        R = 480 if z > -1 else 480 - 44 * (-1 - z + 1); k = 38
        for i in range(k):
            a = math.tau * i / k; p = at(math.cos(a) * R, math.sin(a) * R, 80 * z - 120)
            if math.sin(a) < -0.55 and z < 1 or np.linalg.norm(p) > 1105: continue
            fill(w, p, at(math.cos(a), math.sin(a), 0), fx, (R * math.tau / k * 0.93, 14, 75), W.BLUE if abs(math.sin(a) - 0.16) < 0.09 and z % 2 == 0 or z % 4 == 1 or i % 9 == 0 else NOTE if abs(math.sin(a) + 0.12) < 0.09 else PLANE, "it is still flying", 446, 1130)
    for m in range(9):                                                        # right under the tail
        y = 480 + 62 * m; [fill(w, at(0, y, 330 - 40 * m - 74 * j), rt, up, (70, 30, 58), NOTE if m in (4, 5) else W.BLUE if j == 0 else PLANE, "right under the tail", 446, 1130) for j in range(6 - m // 3) if np.linalg.norm(at(0, y, 330 - 40 * m - 74 * j)) < 1105]
    for i in range(-6, 7): [fill(w, at(i * 72, 900 - 6 * abs(i), 70 - 70 * j - 22 * abs(i)), up, rt, (66, 22, 68), W.BLUE if abs(i) == 6 else PLANE, "right under the tail", 446, 1130) for j in range(3) if np.linalg.norm(at(i * 72, 900, 70 - 70 * j - 22 * abs(i))) < 1105]
    for g in (-1, 1):
        o = at(g * 620, 150, 60); [fill(w, o + at(math.cos(b) * 110, math.sin(b) * 110, 72 * j), at(math.cos(b), math.sin(b), 0), fx, (74, 20, 68), W.BLUE if j == -2 else WOOD if j == 0 else PLANE, "and it is still flying", 446, 1130) for j in range(-2, 3) for b in [math.tau * n / 9 for n in range(9)]]; disc(o + fx * -90, fx, 84, NOTE, "and it is still flying", 28, 14)
        for i in range(8): [fill(w, at(g * (500 + 70 * i), -190 + 8 * i, 380 - 40 * i + 76 * j), up, fx, (66, 17, 72), W.BLUE if j == 0 else PLANE, "and it is still flying", 446, 1130) for j in range(5 - i // 2) if np.linalg.norm(at(g * (500 + 70 * i), -190, 380 - 40 * i + 76 * j)) < 1105]
    for m in range(11):                                                       # and a light came on and it said that they were down
        p = at(0, -470 - 44 * m, -150 - 38 * m); [fill(w, p + rt * 54 * k, up, rt, (36, 34, 50), W.BLUE if m % 3 == 0 else WOOD, "the stairs are down", 446, 1130) for k in (-1, 0, 1)]; [fill(w, p + rt * 96 * g + up * 60, rt, up, (16, 16, 74), PLANE, "the stairs are down", 446, 1130) for g in (-1, 1)]
    c = at(-250, -620, -560); c = P(-330, -560, -560); man(w, c, W.unit(P(-0.5, 0.85, -0.1)), -Z, NOTE, 1.5, ((2.1, 0.3), (1.5, 0.6)), 0.5, hat=None, part="he had a black tie on")
    ch = c + P(-190, 640, 80)                                                 # and he wanted four parachutes
    for r in range(4):
        for i in range(12): b = math.tau * i / 12; e = 0.28 + 0.36 * r; v = P(math.cos(b) * math.sin(e), math.cos(e), math.sin(b) * math.sin(e)); q = ch + v * P(190, 130, 190); fill(w, q, v, P(math.cos(b) * math.cos(e), -math.sin(e), math.sin(b) * math.cos(e)), (max(30, 100 * math.sin(e)), 15, 66), W.BLUE if r == 3 else (WOOD, NOTE)[i % 2], "he wanted four parachutes", 446, 1130) if np.linalg.norm(q) < 1105 else None
    for i in range(6): b = math.tau * i / 6; a0 = ch + P(math.cos(b) * 180, 10, math.sin(b) * 180); b0 = c + P(-110, 240, 0); [fill(w, a0 + (b0 - a0) * (m + 0.5) / 7, -Z, W.unit(b0 - a0), (9, 9, 46), W.BLUE, "he wanted four parachutes", 446, 1130) for m in range(7)]
    for i in range(150):                                                      # two hundred thousand dollars
        t = i / 150; a = i * W.GOLDEN; r = 520 + 480 * ((i * 0.7549) % 1); p = P(math.cos(a) * r, -640 + 1000 * ((i * 0.5698) % 1), -abs(math.sin(a)) * r * 0.9 + 60); 
        if 500 < np.linalg.norm(p) < 1080 and math.hypot(p[0], p[1]) > 380: fill(w, p, W.unit(P(math.sin(i * 1.3), 0.6, math.cos(i * 2.1))), P(math.cos(i), 0.3, math.sin(i)), (34, 26, 62), W.BLUE if i % 6 == 0 else NOTE, "two hundred thousand dollars", 446, 1130)
    for i in range(74):                                                       # and there were trees all the way down
        a = i * W.GOLDEN; r = 860 * math.sqrt((i + 0.5) / 74); p = P(math.cos(a) * r, -1000 + 0.10 * r, math.sin(a) * r); hh = 3 + i % 3
        if np.linalg.norm(p) > 1080: p = p * 1075 / np.linalg.norm(p)
        for m in range(hh): [fill(w, p + UP * (20 + 50 * m) + P(math.cos(b), 0, math.sin(b)) * (17 * (hh - m)), P(math.cos(b), 0.5, math.sin(b)), UP - P(math.cos(b), 0, math.sin(b)) * 0.4, (26 * (hh - m), 22, 52), W.BLUE if m == hh - 1 else WOOD, "there were trees all the way down", 446, 1130) for b in [math.tau * n / 4 + i for n in range(4)]]
    cs = P(430, -480, -600); [fill(w, cs + P(x * 46, y * 40, 0), -Z, X, (37, 46, 43), WOOD if y else W.BLUE, "and he opened his case a bit", 446, 1130) for x in (-1, 0, 1) for y in (-1, 0, 1)]; [fill(w, cs + P(x * 26, 78, 0), -Z, UP, (20, 20, 34), NOTE, "and he opened his case a bit", 446, 1130) for x in (-1, 0, 1)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had a black tie on", "he wanted four parachutes", "the stairs are down", "and he opened his case a bit", "right under the tail", "and it is still flying", "two hundred thousand dollars", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "jump": eye([-560, -420, -1080], [-120, -320, 0], 84),
    "below": eye([240, -760, -860], [0, 0, 0], 96),
    "nose": eye([700, 420, 860], [0, 0, 0], 94),
}
PARTS = {"nucleus": "Clocks", "membrane": "Rainclouds", "cytoplasm": ("Parachute", "even"), "sky": "Sittinginfront"}
FLORA = [
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cabbage", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Weevil", "Charge", 5), ("Cassida", "Mass", 3), ("Snakefly", "Space", 4), ("Owlfly", "Time", 4), ("Gerris", "Space", 4))]
HIVES = []
