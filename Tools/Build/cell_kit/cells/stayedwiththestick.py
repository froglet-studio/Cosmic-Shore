"""The boat has gone on, and he has stayed with the stick.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "stayedwiththestick"
SEED = 2995
NAME = "He Should Have Let Go of One of Them"
DESCRIPTION = "It is a boat with a flat bottom and a flat end, and there is not an engine, there is a man with a pole. He stands up on the back. He drops the pole down until it hits the mud, and then he pushes, and he walks his hands up it, and off you go. It is very quiet. Everybody else is lying on cushions with a bun. And you have to give it a twist when you pull it out, and nobody told him that. So the pole has stuck. And the boat is still going. And he has got his feet on the boat and his hands on the pole, and he has got to choose, and he did not. So now there is a pole, and there is a man on it, half way up, and he is going very, very slowly down. And they are all looking at him from the boat, and it is getting further away. A duck is looking as well. Nobody has got a paddle. My dad says that everybody does it once."
SUBJECT = "Punting on the river at Cambridge: a flat-bottomed punt drifting away from a man left clinging to the pole stuck in the mud, willow trees, stone bridge, picnic cushions, ducks"
ORIGIN = {
    "maker": "somebody that nobody had told about the twist",
    "today": "the boat has gone on without him",
    "needs": "to let go of one of them, only it is too late",
}
RIVER, BOAT, HIM = W.TEAMS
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
    for i in range(24):                                                      # the pole. It has stuck
        for e in (-1, 1):
            y = e * (450 + 52.0 * i)
            if abs(y) < 1130:
                for k in range(4):
                    g = math.pi / 2 * k + 0.4
                    o = P(math.cos(g), 0, math.sin(g))
                    fill(w, UP * y + o * 34, o, UP, (50, 16, 47), W.BLUE if i % 4 == 3 else BOAT, "pole", 424, 1172)
    H = P(-30, 660, 20)                                                     # and there is a man on it, half way up
    for i, q in enumerate(W.fibonacci(130)):
        fill(w, H + q * P(142, 156, 140), q, W.tangent_pair(q)[0], (42, 18, 42), BOAT if q[1] > 0.45 or q[2] > 0.5 else W.BLUE, "head", 424, 1168)
    for m in range(4):                                                       # he had got the proper hat on
        ring(w, H + UP * (112 + 34 * m), UP, (250, 200, 124, 118)[m], (34, 28, 18, 17)[m], (18, 44 if m < 2 else 32), HIM if m != 2 else RIVER, "hat")
    for i in range(18):
        for r in (40, 82):
            g = math.tau * i / 18
            if r > 50 or i % 2:
                fill(w, H + UP * 240 + P(math.cos(g), 0, math.sin(g)) * r, UP, P(math.cos(g), 0, math.sin(g)), (24, 14, 40), HIM, "hat", 424, 1172)
    for e in (-1, 1):
        for q in W.fibonacci(12):
            fill(w, H + P(56 * e, 22, -142) + q * 27, q, W.tangent_pair(q)[0], (21, 12, 21), W.BLUE if q[2] > -0.75 else RIVER, "eyes", 424, 1168)
        fill(w, H + P(62 * e, 74, -132), P(0, 0.2, -1), P(1, -0.42 * e, 0), (17, 18, 62), BOAT, "eyebrows", 424, 1168)
    for i in range(9):
        g = math.tau * i / 9
        fill(w, H + P(34 * math.cos(g), -72 + 24 * math.sin(g), -146), -Z, P(math.cos(g), math.sin(g), 0), (24, 18, 16), BOAT, "mouth", 424, 1168)
    tube(w, [P(-20, 470, 270), P(0, 200, 510), P(0, -80, 560), P(0, -330, 470)], [200, 250, 240, 190], HIM, "back", 18, 52, lambda u, g: W.BLUE if int(u * 5) % 3 == 0 else HIM)
    for e in (-1, 1):                                                        # both arms and both legs
        tube(w, [P(220 * e, 400, 330), P(490 * e, 260, 130), P(480 * e, 120, -200), P(230 * e, 70, -440), P(60 * e, 60 + 40 * e, -500)], [104, 92, 78, 66, 58], HIM, "arms", 12, 46, lambda u, g: W.BLUE if u > 3.15 or int(u * 5) % 5 == 0 else HIM)
        tube(w, [P(170 * e, -340, 400), P(500 * e, -330, 170), P(490 * e, -350, -180), P(200 * e, -400, -390), P(-50 * e, -440 - 60 * e, -470)], [130, 112, 96, 80, 66], RIVER, "legs", 13, 48, lambda u, g: RIVER if u < 3.2 else W.BLUE)
        for i in range(4):
            fill(w, P(-(110 + 44 * i) * e, -446 - 66 * e + 10 * i, -482 + 14 * i), Z, X, (80, 78, 41), BOAT, "shoes", 424, 1172)
    G = -900.0
    for i in range(-18, 19):                                                 # it is going very, very slowly down
        for j in range(-18, 19):
            x, z = 58.0 * i, 58.0 * j
            r = math.hypot(x, z)
            wave = 20 * math.cos(r / 58.0) * math.exp(-r / 420) + 9 * math.sin(x / 130 + z / 90)
            fill(w, P(x, G + wave, z), P(0.2 * math.sin(x / 130), 1, 0.1), X, (53, 14, 53), W.BLUE if wave > 9 else RIVER, "river", 600, 1172)
    B = P(-500, G + 44, -500)                                                # and that is the boat. It is getting further away
    f = W.unit(P(-0.8, 0, 0.6))
    s = np.cross(UP, f)
    for i in range(-7, 8):
        for j in range(-2, 3):
            lift = max(0, abs(i) - 4) * 15
            fill(w, B + f * 46 * i + s * 42 * j + UP * lift, UP, f, (39, 16, 43), BOAT if j else W.BLUE, "punt", 424, 1172)
        for e in (-1, 1):
            fill(w, B + f * 46 * i + s * 108 * e + UP * (30 + max(0, abs(i) - 4) * 15), s * e, f, (56, 18, 43), BOAT, "punt", 424, 1172)
    for k, a in enumerate((-190, -40, 120)):                                 # they are all looking at him
        c = B + f * a + s * (30 if k % 2 else -30) + UP * 12
        man(w, c - UP * 44, UP, -c * P(1, 0, 1) if k else P(1, 0, 1), (RIVER, HIM, RIVER)[k], 0.92, ((0.2, 0.9 if k == 1 else 0.0), (0.3, 0.1)), hat=HIM if k == 0 else None, part="everybody else")
        for i in range(2):
            fill(w, c - f * 46 + UP * (18 + 34 * i), f, s, (32, 22, 60), HIM if i else W.BLUE, "cushions", 424, 1172)
    for m in range(26):                                                      # the bridge that they came under
        g = math.pi * (m + 0.5) / 26
        for r, dom in ((430, BOAT), (484, W.BLUE), (538, BOAT)):
            for z in (-1, 0, 1):
                fill(w, P(r * math.cos(g), G + 20 + r * 0.92 * math.sin(g), 800 + 52 * z), P(math.cos(g), math.sin(g), 0), P(-math.sin(g), math.cos(g), 0), (48, 46, math.pi * r / 26 * 0.9), dom if (m + z) % 3 else HIM, "bridge", 424, 1172)
    for k, (x, z) in enumerate(((820, -60), (780, 330), (-900, 200))):       # and the willows
        c = P(x, G, z)
        for m in range(9):
            ring(w, c + UP * (20 + 50 * m), UP, 34 - 1.5 * m, 7, (15, 46), BOAT, "trunks")
        for a in range(13):
            g = math.tau * a / 13
            for m in range(9):
                u = m / 8
                r = 40 + 150 * math.sin(min(1.0, u * 2) * math.pi / 2)
                q = c + UP * (470 + 80 * math.sin(math.pi * min(1.0, u * 1.6)) - 520 * max(0.0, u - 0.25)) + P(math.cos(g), 0, math.sin(g)) * r
                fill(w, q, P(math.cos(g), 0, math.sin(g)), UP + P(math.cos(g), 0, math.sin(g)) * (0.8 - 2 * u if u < 0.4 else 0), (30, 11, 52), RIVER if (a + m) % 4 else W.BLUE, "willow", 424, 1172)
    d = P(330, G + 34, -620)                                                 # a duck is looking as well
    for c, r in ((P(0, 0, 0), 50), (P(-34, 62, 20), 30)):
        for q in W.fibonacci(20 if r > 40 else 12):
            fill(w, d + c + q * r, q, W.tangent_pair(q)[0], (r * 0.7, 12, r * 0.7), HIM if r > 40 else BOAT, "duck", 424, 1172)
    fill(w, d + P(-66, 58, 36), UP, P(-1, 0, 0.6), (22, 10, 34), W.BLUE, "duck", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eyes", "eyebrows", "mouth", "head", "hat", "shoes", "arms", "legs", "back", "pole", "duck", "everybody else", "limb", "cushions", "punt", "bridge", "trunks", "willow", "river")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-80, 200, -1125], [0, 60, 0], 110),
    "boat": eye([180, -620, -900], [-330, -420, -300], 104),
    "back": eye([760, 260, 820], [0, 0, 0], 108),
    "up": eye([560, -700, -600], [0, 120, 0], 112),
}
PARTS = {"nucleus": "Otherside", "membrane": "Arkworks", "cytoplasm": ("Fetch", "even"), "sky": "Nightfishers"}
FLORA = [
    {"species": "WaterHyacinth", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.6},
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 3), ("Beetle", "Time", 3), ("Moth", "Space", 2))]
HIVES = []
