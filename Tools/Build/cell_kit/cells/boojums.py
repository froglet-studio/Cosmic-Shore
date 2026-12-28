"""Boojums: candles forty feet tall that grow like nothing else, and now and then lose their balance and bow.

It is all trunk, fat at the foot and drawn to a wisp, with pencils of twig sticking straight out and a flame of flowers at
the top. Fog feeds it. When one bends too far its tip touches down, roots, and starts again, so the plain is set with
hoops, one beyond another, some with a new candle standing on the far foot.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "boojums"
SEED = 587
NAME = "Boojums"
DESCRIPTION = "Tapering candles of trunk, some bowed right over until their tips took root. Run the hoops they make round the core, then climb a candle to the flame at its top."
ORIGIN = {
    "maker": "living plants fed by fog on a desert shore, which fall over and take it as an invitation",
    "today": "a plant has one foot; where it dies, it ends",
    "needs": "a stem that roots where its tip touches down, so a plant can walk across a cell by falling",
}
N = 10
AXIS = W.unit(np.array([0.36, 0.88, -0.30]))
UA, VA = W.tangent_pair(AXIS)


def ring(a):
    b = 0.34 * math.sin(3 * a)
    return W.unit((UA * math.cos(a) + VA * math.sin(a)) * math.cos(b) + AXIS * math.sin(b))


def trunk(w, pts, r0, r1, dom, k, sides=9):
    """Pale skin in long plates, with a groove winding down it."""
    w.part = "trunk"
    n = len(pts)
    T.stem(w, pts, lambda t: r1 + (r0 - r1) * (1 - t) ** 1.25 + 9 * math.exp(-t * 16), sides, 36, lambda j, i: W.BLUE if (j * 7 + i * 5 + k) % 59 == 0 else dom, thick=7, twist=1.4, stagger=0.5, furrow=0.10)


def pencils(w, pts, r0, r1, dom, tuft, k, lo=0.10, hi=0.95, every=1):
    """Twigs straight out all the way up, none longer than an arm, each with a rosette of small leaves."""
    p, g, x, y = T.frames(W.resample(pts, 21))
    m = len(p) - 1
    for j in range(int(lo * m), int(hi * m), every):
        t = j / m
        a = j * 2.39996 + k
        o = x[j] * math.cos(a) + y[j] * math.sin(a)
        r = r1 + (r0 - r1) * (1 - t) ** 1.25
        L = 58 + 26 * math.sin(j * 1.7 + k)
        if np.linalg.norm(p[j] + o * (r + L + 24)) < 442:
            continue
        w.part = "twig"
        w.plate(p[j] + o * (r + 5 + L / 2), g[j], o, (5.5, 5.5, L), dom)
        w.part = "leaf"
        for z in range(3):
            h = W.unit(o * 0.6 + g[j] * math.cos(z * math.tau / 3) + np.cross(g[j], o) * math.sin(z * math.tau / 3))
            w.plate(p[j] + o * (r + L + 8) + h * 11, np.cross(h, g[j] + o * 0.3), h, (10, 4, 21), tuft)


def flame(w, c, g, dom, k, s=1.0):
    """A head of flowers: small branches, each a brush of yellow."""
    w.part = "flame"
    for i in range(9):
        o = T.round_about(g, i * 2.39996 + k)
        h = W.unit(o * (0.95 - 0.06 * i) + g * (0.45 + 0.12 * i))
        L = (92 - 3 * i) * s
        a = c + g * 7 * i
        w.plate(a + h * (6 + L * 0.28), g, h, (6, 6, L * 0.52), dom)
        for z in range(4):
            b = W.unit(h + T.round_about(h, z * math.tau / 4 + i) * 0.75)
            w.plate(a + h * L * 0.62 + b * L * 0.24, np.cross(b, h), b, (13 * s, 5, L * 0.42), dom)


def candle(w, d, k, H, dom, foot=None):
    lean = T.round_about(d, k * 2.2)
    pts = [d * (T.FLOOR + 5 + H * t) + lean * (34 * math.sin(2.6 * t + k) * t) for t in np.linspace(0, 1, 22)]
    r0 = 26 + H * 0.045
    trunk(w, pts, r0, 5, dom, k)
    pencils(w, pts, r0, 5, dom, T.after(dom), k)
    flame(w, pts[-1], W.unit(pts[-1] - pts[-2]), T.after(dom, 2), k, 0.7 + H / 1600)
    if H > 380:                                                 # some fork near the top, for no reason anyone has found
        for q in (-1, 1):
            j = 13 + (k % 3)
            g = W.unit(d + np.cross(d, lean) * q * 0.62)
            arm = [pts[j] + g * 190 * t + d * 46 * t * t for t in np.linspace(0.06, 1, 8)]
            trunk(w, arm, 15, 4, dom, k + q, sides=6)
            pencils(w, arm, 15, 4, dom, T.after(dom), k + q, lo=0.25, every=2)
            flame(w, arm[-1], g, T.after(dom, 2), k + q, 0.62)


def hoop(w, a, b, k, high, dom):
    """One that bowed: up from a, over, thinner all the way, and down into the ground at b."""
    ang = math.acos(np.clip(a @ b, -1, 1))
    s = W.unit(np.cross(a, b))
    p = []
    for t in np.linspace(0, 1, 40):
        e = W.unit(a * math.sin((1 - t) * ang) + b * math.sin(t * ang))
        p.append(W.unit(e + s * 0.05 * math.sin(math.tau * t)) * (T.FLOOR + 6 + high * math.sin(math.pi * t ** 0.88) ** 0.78))
    trunk(w, p, 44, 11, dom, k)
    pencils(w, p, 44, 11, dom, T.after(dom), k, every=2)
    m = np.array(p[17])
    w.sow(m - W.unit(m) * 46, -W.unit(m), W.LEDGE)


def build(w):
    k = 0
    for i in range(N):                                          # the hoops stand across one road round the core
        d, e = ring(i * math.tau / N), ring((i + 0.02) * math.tau / N)
        go = W.unit(e - d * np.dot(e, d))
        s = np.cross(go, d) * (1 if i % 2 else -1)
        half = 0.30 + 0.05 * math.sin(i * 2.1)
        a, b = W.unit(d * math.cos(half) + s * math.sin(half) + go * 0.06), W.unit(d * math.cos(half) - s * math.sin(half) - go * 0.06)
        dom = W.TEAMS[i % 3]
        hoop(w, a, b, k, 300 + 90 * math.sin(i * 1.7), dom)
        if i % 2 == 0:                                          # and where the tip came down, a new one starts
            c = W.unit(b - s * 0.10)
            candle(w, c, k, 250 + 40 * math.sin(i), dom)
        for z in (-1, 1):
            g = T.ground(W.unit(d + go * 0.17), s, 62 * z, 2)
            w.sow(g, g, W.BED)
        k += 1
    free = [d for d in T.spread(60, 35, jitter=0.4) if max(float(d @ ring(a)) for a in np.linspace(0, math.tau, 60)) < math.cos(0.47)]
    pick = []
    for d in free:
        if all(d @ e < math.cos(0.40) for e in pick):
            pick.append(d)
    for j, d in enumerate(pick[:15]):
        candle(w, d, 20 + j, 555 + 50 * math.sin(j * 2.3) - 150 * (j % 3 == 2), W.TEAMS[j % 3])
        for i in range(2):
            b = T.ground(d, T.round_about(d, i * math.pi + j), 126, 2)
            w.sow(b, b, W.BED)


def V(a, h):
    return (ring(a) * (T.FLOOR + h)).tolist()


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "hoops": {"pos": V(-0.42, 170), "target": V(0.30, 150), "fov": 92},
    "side": {"pos": (ring(0.3) * 760 + AXIS * 420).tolist(), "target": (ring(0.3) * 620).tolist(), "fov": 90},
    "candles": {"pos": (AXIS * 760 + UA * 430).tolist(), "target": (AXIS * 740 - UA * 60).tolist(), "fov": 90},
}
PARTS = {"nucleus": "Keepthemgoing", "membrane": "Theatre", "cytoplasm": ("Drought", "layers"), "sky": "Redwoods"}
FLORA = [
    {"species": "Protea", "element": "Mass", "count": 12, "cap": 18, "sites": W.BED, "scale": 0.9},
    {"species": "Groundsel", "element": "Space", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.7},
    {"species": "Allium", "element": "Charge", "count": 12, "cap": 18, "sites": W.BED, "scale": 0.9},
    {"species": "BeardLichen", "element": "Time", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 0.9},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gecko", "Time"), ("Gecko", "Mass"), ("Grasshopper", "Time"), ("Grasshopper", "Charge"), ("Pterosaur", "Space"), ("Butterfly", "Time"), ("Porcupine", "Mass"))]
HIVES = [("Bee Hive", "Time")]
