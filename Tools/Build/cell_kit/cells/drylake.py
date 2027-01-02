"""They still have the regatta. They get together on the second Sunday in August with a picnic, and sit in the boats.

Somebody always says that it looks a bit like rain.
"""
import math

import numpy as np

import land
import world as W

KEY = "drylake"
SEED = 1609
NAME = "It Was a Lake Once"
DESCRIPTION = "The lake dried out and the bed of it split into forty great slabs, each curled up at the edges like old paint. The boats are where the water left them, leaning over on their sides, and the jetties walk out over nothing. Drop off a slab into the cracks, which are deep enough to fly in, and find the last of the water at the bottom."
ORIGIN = {
    "maker": "a summer that did not stop",
    "today": "ground here is whole, or was cut by water that is still in it (Riverrun, Slightly Sour Rain)",
    "needs": "a floor that has shrunk and left a maze behind it",
}
H = W.frame([0.51, 0.66, 0.55], [0.84, -0.10, -0.54])
LOW, TOP = 456.0, 590.0
N = 40


def _seeds():
    rng = np.random.default_rng(SEED)
    S = np.array([W.unit(d + 0.085 * rng.normal(size=3)) for d in W.fibonacci(N) @ H.T])
    for _ in range(3):                                           # let them push each other about until none is too small
        D = W.fibonacci(6000)
        k = np.argmax(D @ S.T, axis=1)
        S = np.array([W.unit(0.5 * S[i] + 0.5 * W.unit(D[k == i].sum(axis=0))) for i in range(N)])
    return S


SEEDS = _seeds()
GAP = 0.084
LEVEL = [TOP + 20 * math.sin(2.3 * i) for i in range(N)]
WET = int(np.argmax(SEEDS @ H[:, 0]))                            # the last of it
LEVEL[WET] = LOW + 14


def outline(i, n=72):
    """How far it is to the crack, all the way round. A slab is wherever nobody else is nearer."""
    c = SEEDS[i]
    a, b = W.tangent_pair(c)
    out = []
    for e in np.linspace(0, math.tau, n, endpoint=False):
        o = a * math.cos(e) + b * math.sin(e)
        t = SEEDS @ o
        with np.errstate(divide="ignore", invalid="ignore"):
            q = np.where(t > 1e-6, np.arctan((1 - SEEDS @ c) / t), 9.0)
        q[i] = 9.0
        out.append((o, max(0.05, q.min() - GAP * (1 + 0.16 * math.sin(5 * e + i) + 0.10 * math.sin(11 * e + 2 * i)))))
    return c, out


def ring(c, out, share, r):
    P = np.array([(c * math.cos(q * share) + o * math.sin(q * share)) * r for o, q in out])
    return np.vstack([P, P[:1]])


def slab(w, i):
    c, out = outline(i)
    r = LEVEL[i]
    hue = W.TEAMS[i % 3]
    if i == WET:
        for j, share in enumerate((0.95, 0.74, 0.53, 0.32, 0.12)):
            P = W.resample(ring(c, out, share, r), 36)
            w.part = "water"
            for m in range(len(P) - 1):
                g = P[m + 1] - P[m]
                L = np.linalg.norm(g)
                w.plate((P[m] + P[m + 1]) / 2, W.unit(P[m]), g / L, (15 if j else 24, 5, L * 0.95), W.TEAMS[0] if j % 2 else W.BLUE)
        return
    size = float(np.mean([q for _, q in out])) * r
    rows = max(2, round(size / 36))
    w.part = "slab"
    for j in range(rows):
        share = (j + 0.5) / rows
        lift = 26 * max(0.0, share - 0.62) ** 2 / 0.145           # curling
        P = W.resample(ring(c, out, share, r + lift), 39)
        for m in range(len(P) - 1):
            g = P[m + 1] - P[m]
            L = np.linalg.norm(g)
            p = (P[m] + P[m + 1]) / 2
            u = W.unit(p)
            s = W.unit(p - c * (p @ c))
            u = W.unit(u - s * (0.42 if j == rows - 1 else 0.10 if share > 0.6 else 0.0))
            w.plate(p, u, g / L, (size / rows * 0.84, 7, L * 0.93), hue if j == rows - 1 else W.BLUE)
            if (m + 3 * j) % 11 == 0 and j < rows - 1:
                w.sow(p + u * 5, u, (W.BED, W.CLIMB, W.LEDGE)[(m + j) % 3])
    # the thickness of it, in two beds of mud, one laid in a wetter year
    for j, (h0, h1, share) in enumerate(((0.0, 0.46, 0.95), (0.46, 0.93, 1.0))):
        lo, hi = LOW + (r - LOW) * h0, LOW + (r - LOW) * h1
        P0, P1 = ring(c, out, share - 0.05, lo), ring(c, out, share, hi)
        A, B = W.resample(P0, 40), None
        n = len(A) - 1
        x = np.linspace(0, len(P0) - 1, n + 1)
        at = lambda P, v: np.array([np.interp(v, np.arange(len(P)), P[:, q]) for q in range(3)])
        w.part = "side"
        for m in range(n):
            a0, a1, b0, b1 = at(P0, x[m]), at(P0, x[m + 1]), at(P1, x[m]), at(P1, x[m + 1])
            v = (a1 + b1 - a0 - b0) / 2
            u = (b0 + b1 - a0 - a1) / 2
            nrm = np.cross(v, u)
            w.plate((a0 + a1 + b0 + b1) / 4, W.unit(nrm), W.unit(v), (np.linalg.norm(u) * 0.95, 7, np.linalg.norm(v) * 0.95), hue if j else W.BLUE)


def boat(w, i, k):
    """Bigger than it needs to be, over on its side, with the mast pointing at where the sun was."""
    c, out = outline(i)
    a, b = W.tangent_pair(c)
    e = 1.7 * k + 0.4
    g = a * math.cos(e) + b * math.sin(e)
    s0 = np.cross(c, g)
    lean = 0.52 * (1 if k % 2 else -1)
    up = c * math.cos(lean) + s0 * math.sin(lean)
    s = np.cross(up, g)
    m = c * (LEVEL[i] + 40)
    hue, trim = W.TEAMS[(i + 1) % 3], W.TEAMS[(i + 2) % 3]
    z = 1.0
    for x in range(-3, 4):
        half = 42 * math.cos(0.42 * x) ** 0.7
        rise = 1.4 * x * x
        for q in (1, -1):
            w.part = "hull"
            v = W.unit(g - s * q * 0.17 * x)
            w.plate(m + g * 38 * x + s * q * half + up * (22 + rise), W.unit(s * q - up * 0.22 + g * 0.17 * x), v, (28, 7, 38), hue)
            w.plate(m + g * 38 * x + s * q * half * 0.66 + up * (-6 + rise), W.unit(s * q - up * 0.95), v, (33, 7, 38), hue if x % 2 else trim)
        w.plate(m + g * 38 * x - up * (20 - rise), s, g, (15, 8, 36), trim)
        if x % 2 == 0:
            w.part = "thwart"
            w.plate(m + g * 38 * x + up * (18 + rise), up, s, (15, 6, half * 1.75), W.BLUE)
    w.part = "mast"
    for j in range(6):
        w.plate(m + g * 42 + up * (10 + 35 * j), g, up, (10, 10, 33), W.BLUE)
    for j in range(5):
        w.plate(m + g * (24 - 33 * j) + up * 52, s, g, (8, 8, 31), W.BLUE)
    w.part = "rag"                                               # what is left of the sail
    for j in range(4):
        for h in range(4 - j):
            if (j + h + k) % 5 != 4:
                w.plate(m + g * (18 - 31 * j) + up * (74 + 31 * h) + s * 5 * math.sin(j + h), W.unit(s + g * 0.2 * math.sin(2 * h)), up, (29, 4, 29.5), trim)


def jetty(w, i, j):
    """From a slab, out over a crack, to where it used to be worth going."""
    a, b = SEEDS[i], SEEDS[j]
    n = W.unit(np.cross(a, b))
    far = math.acos(np.clip(a @ b, -1, 1))
    t = np.cross(n, a)
    hue = W.TEAMS[(i + 1) % 3]
    r = max(LEVEL[i], TOP) + 48
    L = int((far * 0.66) * r / 17)
    for q in range(L):
        e = 0.10 + q * 17 / r
        d = a * math.cos(e) + t * math.sin(e)
        g = np.cross(n, d)
        w.part = "plank"
        if (q * 7 + i) % 11:
            w.plate(d * r, d, n, (14, 6, 58), W.BLUE if q % 4 else hue)
        if q % 6 == 2:
            w.part = "pile"
            drop = r - LOW - 20
            for z in (1, -1):
                for h in range(int(drop / 36)):
                    w.plate(d * (r + 22 - 36 * h) + n * z * 36, g, d, (10, 10, 34), hue)


def cracks(w):
    """The bottom. It is still a little damp."""
    for i, d in enumerate(W.fibonacci(2050) @ H.T):
        c = np.arccos(np.clip(SEEDS @ d, -1, 1))
        o = np.argsort(c)[:2]
        k = int(o[0])
        away = c[o[1]] - c[o[0]]
        if away > 0.255 or (k == WET and away > 0.11):
            continue
        t = W.unit(np.cross(d, SEEDS[o[1]] - SEEDS[o[0]]))
        w.part = "bed"
        w.plate(d * (LOW - 14), d, t, (24, 6, 32), W.TEAMS[(k + 2) % 3] if away < 0.045 else W.BLUE)
        if i % 13 == 0:
            w.sow(d * (LOW - 9), d, (W.BED, W.CLIMB, W.LEDGE)[(i // 13) % 3])


def build(w):
    order = sorted((i for i in range(N) if i != WET), key=lambda i: -np.mean([q for _, q in outline(i)[1]]))
    chosen = []
    for i in order:
        if all(SEEDS[i] @ SEEDS[j] < math.cos(0.62) for j in chosen) and len(chosen) < 9:
            chosen.append(i)
    for k, i in enumerate(chosen):
        boat(w, i, k)
    n = 0
    used = set(chosen)
    for i in order[::-1]:
        j = int(np.argsort(-(SEEDS @ SEEDS[i]))[1 + n % 2])
        if i in used or j in used or n >= 7:
            continue
        jetty(w, i, j)
        used |= {i, j}
        n += 1
    for i in range(N):
        slab(w, i)
    cracks(w)
    land.first(w, "mast", "rag", "hull", "thwart", "plank", "pile", "slab", "side", "water", "bed")


BOATS = sorted((i for i in range(N) if i != WET), key=lambda i: -np.mean([q for _, q in outline(i)[1]]))


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else up).tolist()}


def edge(i, n=0):
    j = int(np.argsort(-(SEEDS @ SEEDS[i]))[1 + n])
    m = W.unit(SEEDS[i] + SEEDS[j])
    return m, W.unit(np.cross(SEEDS[i], SEEDS[j]))


_i = BOATS[0]
_m, _t = edge(_i)
SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "boat": look(SEEDS[_i] * 780 + W.tangent_pair(SEEDS[_i])[0] * 300, SEEDS[_i] * 650, 82),
    "crack": look(_m * 530 - _t * 60, _m * 520 + _t * 130, 100, _m),
    "over": look(_m * 860 - _t * 260, _m * 580 + _t * 80, 86),
    "water": look(SEEDS[WET] * 760 + W.tangent_pair(SEEDS[WET])[1] * 190, SEEDS[WET] * 470, 90),
    "rim": look(SEEDS[BOATS[3]] * 700 + W.tangent_pair(SEEDS[BOATS[3]])[0] * 330, SEEDS[BOATS[3]] * 600 - W.tangent_pair(SEEDS[BOATS[3]])[0] * 60, 94),
}
PARTS = {"nucleus": "Shattered", "membrane": "Dinghies", "cytoplasm": ("Croaking", "streams"), "sky": "Fourthattempt"}
FLORA = [
    {"species": "Allium", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "AirPlant", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Jerboa", "Time", 6), ("Crane", "Space", 5), ("Beetle", "Mass", 5), ("Dragonfly", "Charge", 4))]
HIVES = []
