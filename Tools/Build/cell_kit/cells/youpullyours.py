"""You pull your rope, and then they pull theirs.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "youpullyours"
SEED = 2992
NAME = "She Wanted to Get Down and He Did Not"
DESCRIPTION = "It is a boat, and it is hanging up. There is one of you at that end and one of you at this end, and you have both got a rope with a fluffy bit on. You pull yours and then you go up. And then they pull theirs, and they go up, and you look down and there they are, right underneath you, with their mouth open. And then you are underneath them. There is a bit at the top where it stops. It is only a tiny stop. Your tummy keeps on going. My gran and grandad went on one, before they were my gran and grandad. She wanted to get down and he did not, and so she stopped pulling. And it does not work with one. You can pull as hard as you like. And it went lower, and it went lower, and then it was only just rocking. And he said, all right then. That is what he says that he said. She says he asked her something."
SUBJECT = "Swingboat fairground ride: a painted boat hung from a frame, two riders pulling striped ropes in turn, pendulum, steam fair"
ORIGIN = {
    "maker": "two people who were not my gran and grandad yet",
    "today": "it is at the bit at the top where it stops",
    "needs": "both of them",
}
FRAME, BOAT, FOLK = W.TEAMS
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

SWING = 0.40


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    al = P(math.cos(SWING), math.sin(SWING), 0)
    up = P(-math.sin(SWING), math.cos(SWING), 0)
    B = lambda x, y, z: al * x + up * y + Z * z
    n = 31                                                                   # it is a boat, and it is hanging up
    for i in range(n):
        s = -1 + 2 * (i + 0.5) / n
        beam = 470 * (1 - abs(s) ** 2.6) ** 0.8 + 14
        keel = -480 + 560 * abs(s) ** 3
        rim = -20 + 330 * s * s
        x = 930 * s
        m = 13
        for j in range(-m, m + 1):
            g = math.pi / 2 * j / m
            y = rim - (rim - keel) * max(0.0, math.cos(g)) ** 0.8
            z = beam * math.sin(g)
            q = B(x, y, z)
            o = B(1.1 * s, -math.cos(g) * 1.0, math.sin(g) * 0.95)
            stripe = abs(j) in (6, 7)
            along = B(1, 0.36 * s, -0.5 * s * math.sin(g))
            fill(w, q, o, along, ((rim - keel + beam) * math.pi / 2 / (2 * m) * 1.12, 17, 1860 / n * 0.92), FOLK if stripe else (W.BLUE if abs(j) == 9 else BOAT), "boat", 424, 1172)
        for e in (-1, 1):
            fill(w, B(x, rim + 44, e * (beam + 16)), up, B(1, 0.70 * s, -0.5 * s * e), (50, 26, 1860 / n * 1.0), FRAME if i % 2 else W.BLUE, "gunwale", 424, 1172)
    for e in (-1, 1):                                                        # somebody on the front, with nothing on
        for k in range(7):
            g = 0.5 * k
            fill(w, B(e * (985 + 58 * math.sin(g)), 330 + 74 * (1 - math.cos(g)) + 18 * k * 0.3, 0), Z, B(e * math.cos(g), math.sin(g) + 0.3, 0), (34, 50 - 4 * k, 38), FOLK, "scroll", 424, 1174)
    top = P(0, 905, 0)
    for z in (-1, 1):                                                        # what it is hung from
        for e in (-1, 1):
            a, b = P(0, 960, 330 * z), P(700 * e, -780, 470 * z)
            v = b - a
            m = 34
            for i in range(m):
                q = a + v * (i + 0.5) / m
                fill(w, q, Z, v, (62, 40, np.linalg.norm(v) / m * 0.92), W.BLUE if i % 5 == 0 else FRAME, "frame", 424, 1172)
        for i in range(-7, 8):
            fill(w, P(47 * i, -330 - 0 * i, 0) + P(0, 0, 418 * z) if False else P(47 * i, 560, 372 * z), Z, X, (44, 34, 43), FRAME, "frame", 424, 1172)
    for i in range(-6, 7):
        fill(w, P(0, 960, 52 * i), UP, Z, (74, 60, 48), BOAT if i % 2 else FRAME, "axle", 424, 1172)
    for e in (-1, 1):
        for z in (-1, 1):
            a, b = top, B(560 * e, 120, 300 * z)
            v = b - a
            for i in range(20):
                fill(w, a + v * (i + 0.5) / 20, np.cross(v, Z), v, (22, 22, np.linalg.norm(v) / 20 * 0.9), W.BLUE, "rods", 424, 1172)
    for e in (-1, 1):                                                        # one of you at that end, and one of you at this end
        man(w, B(560 * e, 40, 0), up, -al * e, FOLK if e < 0 else FRAME, 1.65, ((1.0, 0.75), (1.0, 0.75)), hat=BOAT if e < 0 else None, part="riders")
        if e > 0:
            for i in range(9):
                g = math.pi * (i / 8 - 0.5) * 1.3 + math.pi
                for m in range(4):
                    q = B(560, 40, 0) + up * 1.65 * (206 - 24 * m) + (al * math.cos(g + math.pi) + Z * math.sin(g + math.pi)) * 62
                    fill(w, q, al * math.cos(g + math.pi) + Z * math.sin(g + math.pi), up, (21, 14, 36), FOLK, "hair", 424, 1172)
        hand = B(560 * e, 40, 0) - al * e * 118 + up * 330                    # with a fluffy bit on
        v = top + P(40 * e, -20, 0) - hand
        for i in range(14):
            fill(w, hand + v * (i + 0.5) / 14, Z, v, (30, 30, np.linalg.norm(v) / 14 * 0.9), (FOLK if e > 0 else BOAT) if i % 2 else W.BLUE, "ropes", 424, 1172)
        for q in W.fibonacci(16):
            fill(w, hand - W.unit(v) * 34 + q * 26, q, W.tangent_pair(q)[0], (20, 13, 20), BOAT if e > 0 else FOLK, "fluff", 424, 1172)
    for k, a in enumerate((-0.42, -0.02)):                                   # where it was before that, and before that
        for i in range(-10, 11):
            s = i / 10
            q = P(0, 905, 0) + P(math.sin(a), -math.cos(a), 0) * 0
            x, y = 930 * s, -500 + 560 * abs(s) ** 3
            fill(w, P(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a) - 90, 240 + 90 * k), Z, P(math.cos(a), math.sin(a), 0) + 1.6 * s * abs(s) * P(-math.sin(a), math.cos(a), 0), (18, 14, 62), W.BLUE, "before", 440, 1168)
    G = -862.0
    for i in range(-12, 13):
        for j in range(-12, 13):
            fill(w, P(56 * i, G - 14, 56 * j), UP, X, (51, 14, 51), FRAME if (i + j) % 2 else FOLK, "grass", 600, 1172)
    for k in range(9):
        g = 0.4 + 5.4 * k / 8 - math.pi / 2 + 0.05
        c = P(560 * math.cos(g), G, 560 * math.sin(g))
        man(w, c, UP, -c * P(1, 0, 1), (BOAT, FOLK, FRAME)[k % 3], 0.8, ((0.2, 0.8 if k % 3 == 0 else -0.2), (0.2, 0.6 if k % 4 == 1 else -0.2)), part="queue")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "riders", "limb", "hair", "fluff", "ropes", "gunwale", "boat", "scroll", "axle", "frame", "rods", "queue", "before", "grass")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-160, 60, -1140], [0, -20, 0], 118),
    "her": eye([330, 700, -860], [330, 240, 0], 100),
    "under": eye([-900, -560, -330], [60, -40, 0], 108),
    "end": eye([-1080, 200, -260], [0, 0, 0], 112),
}
PARTS = {"nucleus": "Posy", "membrane": "Itiscoming", "cytoplasm": ("Confetti", "even"), "sky": "Highwire"}
FLORA = [
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
    {"species": "Elkhorn", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "TableCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Thunnus", "Space", 4), ("Hammerhead", "Time", 2), ("Porpita", "Charge", 4), ("Flounder", "Mass", 4), ("Eunice", "Mass", 4))]
HIVES = []
