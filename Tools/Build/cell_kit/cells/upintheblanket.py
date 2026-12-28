"""They have thrown a whole lady in the air and she does not mind.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "upintheblanket"
SEED = 3025
NAME = "They Do Not Do It to the Ones That They Do Not Like"
DESCRIPTION = "It is a blanket, and it is made of a walrus. It is about four walruses, all sewn up, and there are thirty people round the outside, and they have all got hold of it. And there is a lady in the middle. And they pull. And up she goes! She goes as high as a house, and she keeps her legs straight, and she runs in the air. And it is all flat, there. You can see for ever, and there is nothing to see. So that is how they used to look for the whales. You throw somebody up and they have a look and they come down and they tell you. And then you throw them up again, because you did not believe them. And now it is for when they have had a good year. And she has got her pockets full of sweets, and when she is right at the top, she lets go of all of them. And she stops, up there. Just for a bit. The sweets as well. They are all just sitting there in the air with her, and she is not any weight at all. And if she comes down on somebody then it is their turn."
SUBJECT = "the Inupiat blanket toss at Nalukataq, a walrus skin pulled tight by a ring of people, a jumper at the top, whaling lookout, sweets"
ORIGIN = {
    "maker": "four walruses, and thirty people",
    "today": "she is right at the top, and she has let go of all the sweets",
    "needs": "to look for whales while she is there",
}
SKIN, PEOPLE, SWEETS = W.TEAMS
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
    """A thick thing with a bend in it. bands says what colour it is, by how far along."""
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, g), part, 448.0, 1150.0)


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    G = -790.0
    dip = lambda r: -520 - 62 * math.cos(min(1, r / 740) * math.pi / 2) + 34 * (r / 740) ** 2
    for m in range(15):                                                      # it is about four walruses, all sewn up
        r = 26 + 50 * m
        c = max(5, round(math.tau * r / 56))
        for i in range(c):
            g = math.tau * i / c
            o = P(math.cos(g), 0, math.sin(g))
            seam = min(abs((g + math.pi / 4 * 0) % (math.pi / 2)), abs((g % (math.pi / 2)) - math.pi / 2)) * r < 26
            slope = (dip(r + 5) - dip(r - 5)) / 10
            fill(w, o * r + UP * dip(r), UP - o * slope, o + UP * slope, (math.tau * r / c * 0.93, 9, 47), W.BLUE if seam or m == 14 else SKIN, "walruses", 424, 1172)
    n = 22
    for k in range(n):                                                       # and they have all got hold of it, and they pull
        g = -math.pi / 2 + math.tau * (k + 0.5) / n
        o = P(math.cos(g), 0, math.sin(g))
        dom = (PEOPLE, SWEETS, PEOPLE, SKIN)[k % 4]
        up = W.unit(UP + o * 0.36)
        c = o * 800 + UP * (G + 10)
        K = 1.45
        man(w, c, up, -o, dom, K, ((0.75, 0.25), (0.75, 0.25)), 0.5 * (-1) ** k, part="thirty people")
        q = c + up * 182 * K - o * 4 * K                                     # everybody has got a furry hood
        for i in range(13):
            a = 0.35 + (math.tau - 0.7) * i / 12 - math.pi / 2
            s = np.cross(up, o)
            v = s * math.cos(a) + up * math.sin(a)
            fill(w, q - o * 14 + v * 52, v, o, (21, 19, 30), W.BLUE, "hoods", 424, 1172)
        for i in range(4):
            t = P(-o[0], 0, -o[2])
            fill(w, o * (748 + 13 * i) + UP * (dip(740) + 4 - 3 * i), UP, np.cross(UP, o), (15, 15, 40), W.BLUE, "ropes", 424, 1172)
    K = 2.5
    c = P(-30, 440, -110)                                                     # she runs in the air
    u = W.unit(P(0.07, 1, 0.02))
    f = W.unit(P(-0.35, 0, -1))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * K
    for m in range(6):
        r = (44 - 2.6 * m) * K * (0.92 if m else 1.0)
        y = 44 + 17 * m
        q = round(math.tau * r / 36)
        for i in range(q):
            g = math.tau * i / q
            v = f * math.cos(g) + s * math.sin(g)
            fill(w, h(0, y) + v * r, v + u * 0.25, u, (math.tau * r / q * 0.92, 15, 34), W.BLUE if m == 0 else (SWEETS if m == 1 and i % 2 else PEOPLE), "her", 424, 1172)
    for e in (-1, 1):
        tube(w, [h(0, 50, 14 * e), h(16 * e, 28, 15 * e), h(30 * e, 4 + 5 * (e < 0), 15 * e)], [33, 28, 27], W.BLUE, "her", 8, 32, lambda q, g: SWEETS if q > 1.3 else W.BLUE)
        tube(w, [h(0, 128, 26 * e), h(8, 152, 56 * e), h(12, 186, 80 * e)], [31, 27, 21], PEOPLE, "her", 9, 32, lambda q, g: W.BLUE if q > 1.6 else PEOPLE)
    for q in W.fibonacci(56):
        fill(w, h(2, 172) + q * 50, q, W.tangent_pair(q)[0], (25, 13, 25), W.BLUE if q @ f > 0.2 else PEOPLE, "her head", 424, 1172)
    for e in (-1, 1):
        fill(w, h(27, 176, 8 * e), f, u, (13, 12, 15), SKIN, "her head", 424, 1172)
    fill(w, h(26, 163), f, s, (11, 12, 32), SWEETS, "her head", 424, 1172)
    for i in range(19):
        g = math.tau * i / 19
        v = s * math.cos(g) + u * math.sin(g)
        fill(w, h(14, 172) + v * 66, v, f, (22, 24, 36), W.BLUE, "her hood", 424, 1172)
    for k in range(130):                                                     # and they are all just sitting there in the air
        q = W.fibonacci(130)[k]
        r = 190 + 420 * ((k * 0.7549) % 1)
        c0 = P(-20, 660, -60) + q * r * P(1.25, 0.72, 1.0)
        if abs(c0[0] + 30) < 270 and c0[2] < 60 and c0[1] > 480:
            continue
        a = W.tangent_pair(q)[k % 2]
        dom = (SWEETS, SWEETS, SKIN, SWEETS)[k % 4]
        fill(w, c0, np.cross(a, q), a, (34, 30, 34), dom, "sweets", 424, 1172)
        for e in (-1, 1):
            fill(w, c0 + a * 30 * e, q, a, (27, 9, 19), W.BLUE, "sweets", 424, 1172)
    for r in range(8):                                                       # it is all flat, there. You can see for ever
        rr = 640 + 60 * r
        c = round(math.tau * rr / 74)
        for i in range(c):
            g = math.tau * (i + 0.5 * (r % 2)) / c
            crack = (i * 7 + r * 5) % 13 == 0
            if crack:
                continue
            fill(w, P(rr * math.cos(g), G - 12, rr * math.sin(g)), UP, P(math.cos(g), 0, math.sin(g)), (math.tau * rr / c * 0.92, 11, 56), W.BLUE if (i + r) % 3 == 0 else SKIN, "ice", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "her head", "her hood", "her", "sweets", "hoods", "thirty people", "ropes", "walruses", "limb", "ice")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 100, -1165], [0, 40, 0], 118),
    "her": eye([-420, 760, -960], [0, 680, 0], 88),
    "down": eye([330, 1010, 460], [0, -100, 0], 108),
    "low": eye([-820, -330, -800], [0, -40, 0], 110),
}
PARTS = {"nucleus": "Nodding", "membrane": "Nineintheair", "cytoplasm": ("Confetti", "even"), "sky": "Asagreed"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Hare", "Time", 3), ("Ladybird", "Mass", 3))]
HIVES = []
