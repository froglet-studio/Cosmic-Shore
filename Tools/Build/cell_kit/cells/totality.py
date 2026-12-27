"""The two minutes when you are allowed to look.

The moon is four hundred times smaller than the sun and four hundred times nearer, and there is no reason for that at all. When it fits, the sun
goes out, and the part of it that was always there comes out: a crown with a million degrees in it, combed into points by its own lines of force.
"""
import math

import numpy as np

import land
import world as W

KEY = "totality"
SEED = 1289
NAME = "Two Minutes of Night"
DESCRIPTION = "The moon has slid exactly over the sun, and the sun's crown stands out all round it. Great pointed helmets of light rise in nested loops, fine plumes comb out from both poles, and one last bead of daylight blazes on the edge."
ORIGIN = {
    "maker": "a hidden thing whose light is only seen when the rest of it is covered",
    "today": "suns here are seen whole (Where Stars Begin, Old Light)",
    "needs": "loops that hold a glow down, and an edge for it to stand out from",
}
H = W.frame([0.42, 0.52, 0.74], [0.9, -0.4, -0.2])
G0 = 456.0
POLE = H[:, 1]
EYE = H[:, 2]                                                    # the side the watcher is on
#        round from the watcher's right, up from the waist, half width, how tall, lean
HELMETS = [(0.10, 0.28, 0.36, 1.0, 0.25), (0.75, -0.42, 0.30, 0.8, -0.3), (1.55, 0.30, 0.33, 0.9, 0.2), (2.40, -0.18, 0.36, 1.0, -0.25), (3.05, 0.42, 0.29, 0.85, 0.3),
           (3.75, -0.36, 0.34, 0.95, 0.2), (4.55, 0.22, 0.36, 1.0, -0.2), (5.45, -0.24, 0.32, 0.9, 0.3)]


def spot(e, up):
    return W.unit((H[:, 0] * math.cos(e) + EYE * math.sin(e)) * math.cos(up) + POLE * math.sin(up))


def helmet(w, k):
    """Loops inside loops, shut at the top; over them the lines that got away, drawn together to a point and streaming off."""
    e, up, wide, tall, lean = HELMETS[k]
    d = spot(e, up)
    a = W.unit(np.cross(POLE, d))
    b = np.cross(d, a)
    x = a * math.sin(lean) + b * math.cos(lean)                  # across the loops
    y = np.cross(d, x)                                           # along the arcade
    team, other, third = (W.TEAMS[(k + i) % 3] for i in range(3))
    cusp = 300 * tall
    for m in range(-2, 3):
        thin = 1 - 0.13 * abs(m)
        base = W.unit(d + y * 0.155 * m)
        n = W.unit(y - base * (y @ base))
        for j, f in enumerate((0.34, 0.60, 0.86)):               # loops, more pointed the higher they are
            P = []
            for t in np.linspace(-1, 1, 34):
                q = wide * f * thin * math.copysign(abs(t) ** 0.85, t)
                h = cusp * f * thin * (1 - abs(t) ** (2.4 - 0.9 * j / 2)) ** 0.9
                P.append(W.unit(base * math.cos(q) + x * math.sin(q)) * (G0 - 8 + h))
            w.part = "loop"
            w.rod(np.array(P), 26, 7, 26, (third, other, team)[j] if m % 2 == 0 else (W.BLUE, other, team)[j], normal=n, fill=0.93)
        for g in (1, -1):                                        # the ones that opened
            for q0, off in ((1.03, 9), (1.32, 24)):
                P = []
                for t in np.linspace(0, 1, 40):
                    h = t * (640 * thin * (1.0 if off < 20 else 0.86))
                    q = g * (wide * q0 * thin * math.exp(-(h / (cusp * 0.62)) ** 2) + off / (G0 + h))
                    sway = 0.05 * math.sin(3.0 * t + k) * t
                    P.append(W.unit(base * math.cos(q) + x * math.sin(q) + n * sway) * (G0 - 8 + h))
                w.part = "stream"
                w.rod(np.array(P), 20, 6, 27, team if off < 20 else W.BLUE if m % 2 else other, normal=n, fill=0.92, taper=lambda t: 1.0 - 0.55 * t)


def plumes(w):
    """Fine rays from both ends, spreading like iron filings from a magnet."""
    for z in (1, -1):
        n = 0
        for i, q in enumerate(W.fibonacci(150)):
            c = q[1]
            if c < 0.80:
                continue
            n += 1
            lat = math.acos(c)
            out = W.unit(H[:, 0] * q[0] + EYE * q[2])
            far = 250 + 260 * ((i * 0.618) % 1.0)
            P = []
            for t in np.linspace(0, 1, 16):
                f = lat * (1 + 0.75 * t)
                P.append((POLE * z * math.cos(f) + out * math.sin(f)) * (G0 + 8 + far * t))
            w.part = "plume"
            w.rod(np.array(P), 11, 6, 29, W.TEAMS[i % 3] if i % 2 else W.BLUE, normal=np.cross(POLE, out), fill=0.88, taper=lambda t: 1.05 - 0.6 * t)


def flames(w):
    """Tongues of red gas on the rim, held up by nothing you can see."""
    rng = np.random.default_rng(SEED)
    for i in range(13):
        e = math.tau * (i + 0.35 * rng.normal()) / 13
        d = H[:, 0] * math.cos(e) + POLE * math.sin(e)
        s = W.unit(np.cross(EYE, d) + EYE * 0.5 * rng.normal())
        s = W.unit(s - d * (s @ d))
        n = np.cross(d, s)
        big = rng.uniform(0.7, 1.35)
        for m in range(3):
            P = []
            for t in np.linspace(0, 1, 18):
                q = (t - 0.5) * 0.19 * big
                h = (62 - 13 * m) * big * math.sin(math.pi * t) * (1 + 0.35 * math.sin(5 * t + i))
                P.append(W.unit(d + s * q + n * 0.028 * (m - 1)) * (G0 + 2 + h))
            w.part = "flame"
            w.rod(np.array(P), 9, 7, 13, W.TEAMS[(i + (m == 1)) % 3], normal=n, fill=0.92)


def rim(w):
    """The edge of the moon is hills. Where there is a valley, a bead of sun gets through, and the last one goes out last."""
    N = land.noise(SEED + 3, 9.0)
    n = 116
    for i in range(n):
        e = math.tau * i / n
        d = H[:, 0] * math.cos(e) + POLE * math.sin(e)
        low = N(d)
        w.part = "rim"
        s = np.cross(EYE, d)
        w.plate(d * (G0 + 9 + 5 * low), d, s, (42, 15, 22), W.BLUE if low > -0.25 else W.TEAMS[2])
    d = H[:, 0] * math.cos(0.92) + POLE * math.sin(0.92)         # the diamond on the ring
    s = np.cross(EYE, d)
    c = d * (G0 + 58)
    w.part = "diamond"
    for i, q in enumerate(W.fibonacci(26)):
        w.plate(c + q * 25, q, W.tangent_pair(q)[0], (14, 7, 14), W.TEAMS[1])
    for i in range(16):
        e = math.tau * i / 16
        g = d * math.cos(e) + s * math.sin(e)
        far = (165, 62, 100, 62)[i % 4] * (1.25 if i % 8 == 0 else 1)
        if g @ d < -0.3:
            continue
        w.rod([c + g * 38, c + g * (38 + far)], 13, 9, 27, W.TEAMS[1] if i % 2 == 0 else W.TEAMS[0], normal=EYE, fill=0.9, taper=lambda t: 1.0 - 0.7 * t)


def moon(w):
    """The night side: grey seas, and craters with a raised lip and a peak in the middle."""
    rng = np.random.default_rng(SEED + 5)
    N = land.noise(SEED + 6, 2.1)
    C = [(W.unit(rng.normal(size=3)), rng.uniform(30, 72)) for _ in range(34)]
    for i, d in enumerate(W.fibonacci(1950) @ H.T):
        h, n, lip = 0.0, d, False
        for c, r in C:
            q = math.acos(max(-1, min(1, c @ d))) * G0 / r
            if q < 1.35:
                g = W.unit(d - c * (d @ c) + 1e-9)
                h += -11 * (1 - q * q) if q < 0.86 else 8 * (1.35 - q) / 0.49
                n = W.unit(d - g * (0.35 if q < 0.86 else -0.35))
                lip = 0.80 < q < 1.10
                break
        w.part = "ground"
        sea = N(d) > 0.55
        w.plate(d * (G0 - 14 + h), n, W.tangent_pair(d)[0], (28, 6, 28), W.TEAMS[i % 3] if lip and i % 2 else W.TEAMS[0] if sea and i % 3 == 0 else W.BLUE)
        if i % 47 == 0:
            w.sow(d * (G0 + h - 6), d, (W.BED, W.CLIMB, W.LEDGE)[(i // 47) % 3])


def build(w):
    for k in range(8):
        helmet(w, k)
    plumes(w)
    flames(w)
    rim(w)
    moon(w)
    land.first(w, "diamond", "loop", "stream", "flame", "rim", "plume", "ground")


def by(k, side, along, up, look, fov=82):
    e, u, wide, tall, lean = HELMETS[k]
    d = spot(e, u)
    a = W.unit(np.cross(POLE, d))
    b = np.cross(d, a)
    x = a * math.sin(lean) + b * math.cos(lean)
    y = np.cross(d, x)
    return {"pos": (d * up + x * side + y * along).tolist(), "target": (d * look).tolist(), "fov": fov, "up": d.tolist()}


D = H[:, 0] * math.cos(0.92) + POLE * math.sin(0.92)
SHOTS = {
    "whole": {"pos": (EYE * 1150).tolist(), "target": [0, 0, 0], "fov": 92, "up": POLE.tolist()},
    "helmet": by(0, 60, 430, 640, 660),
    "inside": by(2, 0, 190, 560, 620, 92),
    "diamond": {"pos": (D * 640 + EYE * 330).tolist(), "target": (D * 520).tolist(), "fov": 80, "up": D.tolist()},
    "plumes": {"pos": (POLE * 760 + H[:, 0] * 430).tolist(), "target": (POLE * 650).tolist(), "fov": 82, "up": POLE.tolist()},
    "side": by(5, 380, 60, 620, 660),
}
PARTS = {"nucleus": "Moon", "membrane": "Windingthemoon", "cytoplasm": ("Skyrocket", "streams"), "sky": "Eclipse"}
FLORA = [
    {"species": "Allium", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "AirPlant", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 7), ("Silkmoth", "Time", 5), ("Ray", "Space", 5), ("Beetle", "Mass", 4))]
HIVES = []
