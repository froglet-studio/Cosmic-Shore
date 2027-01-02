"""It is a horse and it is nailed to the ceiling and it is going very fast.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "elevenmilesanditdidnotmove"
SEED = 3044
NAME = "It Has Been Galloping All Day and It Is Still Here"
DESCRIPTION = "It is a rocking horse. He has got real hair, and it came off a real horse, and he has got a red mouth and all of his teeth. And one of his eyes is a bit mad. And he is not on those bendy things, he is on two iron ones, on a stand, so he goes forwards and backwards, and he does not go over anybody's foot. And he has got a hole under his saddle. It is for the lady who made him. She puts something in there, before she shuts him up, and she does not tell you. And everybody has had him. My mum had him and my grandad had him, and there was a boy before that who did not come back. And they have all worn off his ear. It is quite smooth. You hold on to it when you are going round the bend. And the thing is that you have to push at the right time. If you push at the wrong time it is only a horse. But if you push just when he is coming back, just a little one, every time, then he goes higher and higher, and it does not cost anything. And my brother says that it does not go anywhere. And I said, you did not look out of the window. It was Spain."
SUBJECT = "a dapple grey rocking horse on a safety stand, resonance by pumping, time capsule in the belly, worn ear"
ORIGIN = {
    "maker": "a lady who put something in his tummy and did not tell",
    "today": "it is Spain",
    "needs": "a little push, every time, at the right time",
}
HORSE, SADDLE, STAND = W.TEAMS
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
    A = W.unit(P(-0.97, 0.24, 0))                                            # he is just coming back
    U = P(0.24, 0.97, 0)
    prof = [(-640, 170), (-560, 350), (-400, 470), (-150, 500), (150, 492), (380, 470), (540, 380), (640, 230)]
    rad = lambda s: float(np.interp(s, [a for a, _ in prof], [b for _, b in prof]))
    dap = lambda s, g: math.sin(s / 74 + 2 * math.sin(2 * g)) * math.sin(5 * g + s / 160) > 0.52
    for i in range(25):
        s = -612 + 51 * i
        r = rad(s)
        n = max(10, round(math.tau * r / 54))
        sl = (rad(s + 8) - rad(s - 8)) / 16
        for k in range(n):
            g = math.tau * (k + 0.5 * (i % 2)) / n
            o = U * math.cos(g) - Z * math.sin(g)
            if -300 < s < 330 and math.sin(g) > 0.30 and -0.72 < math.cos(g):                      # he has got a hole. It is for the lady who made him
                continue
            fill(w, A * s + o * r, o - A * sl, A + o * sl, (math.tau * r / n * 0.92, 16, 47 * math.hypot(1, sl) if abs(sl) < 1.2 else 60), W.BLUE if dap(s, g) else HORSE, "the horse", 424, 1172)
    h = lambda a, b, c=0.0: A * a + U * b + Z * c
    tube(w, [h(440, 230), h(560, 400), h(620, 560), h(580, 700)], [240, 180, 138, 112], HORSE, "his neck", 20, 46, lambda u, g: W.BLUE if math.sin(4 * g + 5 * u) * math.sin(7 * u) > 0.6 else HORSE)
    tube(w, [h(520, 720), h(670, 690), h(810, 560), h(890, 440)], [106, 118, 84, 78], HORSE, "his head", 15, 40, lambda u, g: W.BLUE if u > 2.6 else HORSE)
    for e in (-1, 1):
        for i in range(4):                                                   # they have all worn off his ear
            if e < 0 and i > 1:
                continue
            fill(w, h(555 - 6 * i, 828 + 32 * i, 52 * e), Z, U, (48 - 11 * i, 20, 33), HORSE if i < 3 else W.BLUE, "his ears", 424, 1172)
        ring(w, h(705, 690, 112 * e), Z, 26, 8, (14, 18), W.BLUE, "a bit mad")
        fill(w, h(705, 690, 124 * e), Z, U, (20, 16, 20), STAND, "a bit mad", 424, 1172)
        for i in range(5):                                                   # and he has got a red mouth and all of his teeth
            fill(w, h(838 + 14 * i, 420 + 3 * i, 68 * e), Z, U, (13, 12, 28), W.BLUE, "teeth", 424, 1172)
        for i in range(17):                                                  # his bridle
            u = i / 16
            fill(w, h(815 - 330 * u, 500 - 60 * math.sin(math.pi * u) + 20 * u, (96 + 120 * u) * e), Z, A, (24, 14, 24), SADDLE, "bridle", 424, 1172)
    ring(w, h(812, 556), W.unit(A * 0.55 - U * 0.83), 100, 17, (14, 30), SADDLE, "bridle")
    for k in range(13):                                                      # he has got real hair, and it came off a real horse
        u = k / 12
        b = h(480 - 60 * u, 800 - 430 * u) + (-A * (112 + 70 * u))
        for j in range(5):
            for i in range(6):
                q = b + Z * 30 * (j - 2) - A * (24 * i + 10) - U * (3.5 * i * i) + U * 16 * math.sin(k + i)
                fill(w, q, U * 0.6 + A * 0.4, -A - U * 0.27 * i, (25, 11, 24), SADDLE if (j + k) % 4 else W.BLUE, "real hair", 424, 1172)
    for j in range(9):
        for i in range(17):
            v = i / 16
            q = h(-610 - 260 * math.sin(math.pi * 0.62 * v), 190 - 640 * v ** 1.3, (j - 4) * (15 + 20 * v))
            fill(w, q, Z * 0.3 * (j - 4) + A * -1, P(0.1, -1, 0) + -A * 0.8 * (0.5 - v), (26, 12, 43), SADDLE if j % 3 else W.BLUE, "real hair", 424, 1172)
    for i in range(11):                                                      # and a saddle
        for j in range(13):
            s, g = -190 + 38 * i, -0.95 + 1.9 * j / 12
            o = U * math.cos(g) - Z * math.sin(g)
            hi = 38 + 60 * max(0, abs(i - 5) / 5 - 0.5) ** 1.0 * math.cos(g)
            if math.sin(g) > 0.29 and False:
                continue
            fill(w, A * s + o * (rad(s) + hi), o, A, (76, 24, 35), W.BLUE if i in (0, 10) else SADDLE, "saddle", 424, 1172)
    for e in (-1, 1):
        for i in range(8):
            fill(w, h(30, 230 - 46 * i, 545 * e), Z, U, (30, 14, 42), SADDLE, "stirrups", 424, 1172)
        ring(w, h(30, -190, 545 * e), A, 54, 10, (16, 34), W.BLUE, "stirrups")
    legs = (((430, -330, 210), (640, -400, 215), (830, -330, 215), (960, -430, 215)), ((430, -330, -210), (610, -470, -215), (800, -480, -215), (900, -610, -215)),
            ((-440, -300, 220), (-590, -440, 225), (-760, -400, 225), (-930, -520, 225)), ((-440, -300, -220), (-560, -500, -225), (-720, -520, -225), (-870, -650, -225)))
    for pts in legs:                                                         # and it is going very fast
        q = [h(*p) for p in pts]
        tube(w, q, [138, 88, 58, 52], HORSE, "his legs", 11, 42, lambda u, g: W.BLUE if u > 2.55 else HORSE)
        d = W.unit(q[3] - q[2])
        ring(w, q[3] + d * 22, d, 60, 10, (18, 44), STAND, "hooves")
        fill(w, q[3] + d * 50, d, Z, (74, 14, 74), STAND, "hooves", 424, 1172)
    G = -905.0                                                               # he is on two iron ones, on a stand
    for e in (-1, 1):
        z = 330 * e
        for i in range(31):
            x = -690 + 46 * i
            for m in range(2):
                fill(w, P(x, G + 48 * m, z), Z, X, (45, 58, 43), W.BLUE if i in (0, 30) else STAND, "a stand", 424, 1172)
            if i % 1 == 0 and abs(x) < 640:
                fill(w, P(x, -668, z), Z, X, (42, 50, 43), STAND, "a stand", 424, 1172)
        for x in (-470, 470):
            for i in range(4):
                fill(w, P(x, G + 100 + 44 * i, z), X, UP, (62 - 10 * (i % 2), 62 - 10 * (i % 2), 41), W.BLUE if i == 1 else STAND, "a stand", 424, 1172)
        for x0, s0 in ((-560, 560), (560, -560)):
            a = P(x0, -640, z)
            b = h(-0.98 * x0, -545 if x0 < 0 else -500, 262 * e)
            for i in range(9):
                fill(w, a + (b - a) * (i + 0.5) / 9, Z, b - a, (20, 20, np.linalg.norm(b - a) / 9 * 0.9), W.BLUE, "iron ones", 424, 1172)
    for x in (-640, 0, 640):
        for i in range(12):
            fill(w, P(x, G, -275 + 50 * i), UP, Z, (66, 44, 47), STAND, "a stand", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a bit mad", "teeth", "bridle", "his ears", "his head", "hooves", "stirrups", "saddle", "real hair", "his neck", "his legs", "the horse", "iron ones", "a stand")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-40, 60, -1165], [0, 0, 0], 122),
    "face": eye([-800, 460, -760], [-560, 560, 0], 96),
    "below": eye([420, -500, -960], [0, -260, 0], 104),
    "far": eye([360, 420, 1010], [0, 0, 0], 110),
}
PARTS = {"nucleus": "Carousel", "membrane": "Moons", "cytoplasm": ("Gallop", "even"), "sky": "Bedroom"}
FLORA = [
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Cypress", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cherry", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Kestrel", "Charge", 2), ("Tyrannosaurus", "Time", 2), ("Drongo", "Space", 4), ("Nyctosaurus", "Mass", 4), ("Rhamphorhynchus", "Space", 4))]
HIVES = []
