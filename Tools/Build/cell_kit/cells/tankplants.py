"""Tank plants: rosettes that hold a pond each, three storeys up, with frogs in it that have never seen the ground.

The leaves are straps laid in a spiral, so tight at the foot that they hold water. Rain fills them, leaves fall in, and a
whole country lives there. They sit along every bough of the old trees, tilted to the light, and when one flowers it sends
up a red spike like a torch and dies.
"""
import math

import numpy as np

import land
import detail
import world as W
import wood as T

KEY = "tankplants"
SEED = 709
NAME = "Tank Plants"
DESCRIPTION = "Great rosettes perched along the boughs, each one a bowl of strap leaves with a pond at the bottom. Drop in over the rim, circle the flower, and climb out between two leaves."
ORIGIN = {
    "maker": "living plants that gave up on the ground and catch their own weather",
    "today": "water, where there is any, is one sea with one surface",
    "needs": "a leaf that keeps what falls in it, so that a crystal dropped from above stays where it lands",
}
N = 8


def tank(w, c, up, S, dom, inner, k, flower=True):
    """The rosette: c its foot, up the way it opens. Outer leaves long and arched over, inner ones short and upright."""
    x, y = W.tangent_pair(up)
    n = 16
    for i in range(n):
        a = i * 2.39996 + k
        t = (i + 0.5) / n                                       # 0 the outermost
        o = x * math.cos(a) + y * math.sin(a)
        s = np.cross(up, o)
        L = S * (1.62 - 0.85 * t)
        lift = 0.62 + 0.62 * t                                  # how upright
        wide = S * (0.44 - 0.12 * t)
        r0 = S * (0.44 - 0.30 * t)

        def f(u, v, o=o, s=s, L=L, lift=lift, wide=wide, r0=r0):
            arch = L * (0.98 * math.sin(1.05 * v * (0.75 + 0.25 * lift)))
            h = lift * L * v - (1.05 - 0.62 * t) * L * 0.62 * v ** 2.4
            b = wide * (1.0 - 0.25 * v - 0.70 * max(0, v - 0.72) / 0.28)
            trough = 0.42 * wide * (1 - v) * (2 * abs(u - 0.5)) ** 2
            return c + o * (r0 + arch * (0.80 - 0.42 * t)) + up * (h + trough) + s * b * (u - 0.5)
        w.part = "leaf"
        T.sheet(w, f, (0, 0.5, 1), np.linspace(0.02, 1, 6), inner if t > 0.72 else dom, thick=5)
        if i < 10:
            w.part = "tooth"
            for z in (2, 4):
                for q in (0, 1):
                    p, e = f(q, z / 6 + 0.06), f(1 - q, z / 6 + 0.06)
                    g = W.unit(p - e)
                    w.plate(p + g * 7, up, g, (6, 4, 11), dom)
    w.part = "pond"
    for z in range(12):
        r = S * 0.080 * math.sqrt(z + 0.3)
        g = x * math.cos(z * 2.39996) + y * math.sin(z * 2.39996)
        w.plate(c + up * S * 0.20 + g * r, up, g, (S * 0.105, 4, S * 0.105), W.BLUE)
    if flower:                                                  # a torch of folded bracts
        H = S * 1.25
        w.part = "torch"
        w.rod([c + up * (S * 0.24 + H * 0.5 * t) for t in (0, 0.5, 1)], 13, 13, 30, inner, normal=x)
        for i in range(26):
            t = i / 25
            g = x * math.cos(i * 2.39996) + y * math.sin(i * 2.39996)
            h = W.unit(g * (0.95 - 0.6 * t) + up * (0.45 + 0.6 * t))
            w.plate(c + up * (S * 0.24 + H * (0.42 + 0.58 * t)) + g * 6 + h * S * 0.13, W.unit(up - g * 0.5), h, (S * 0.13 * (1.1 - 0.5 * t), 5, S * 0.25), inner)


def build(w):
    feet = T.spread(N, 709, jitter=0.3)
    k = 0
    for i, d in enumerate(feet):
        bark = W.TEAMS[i % 3]
        o = T.round_about(d, i * 1.6)
        s = np.cross(d, o)
        axis = lambda t: d * (T.FLOOR + 5 + 640 * t) + o * 52 * math.sin(2.4 * t + i) + s * 24 * math.sin(4 * t)
        w.part = "trunk"
        T.stem(w, [axis(t) for t in np.linspace(0, 1, 24)], lambda t: 40 - 20 * t + 28 * math.exp(-11 * t), 8, 42, bark, thick=9, stagger=0.5, furrow=0.10)
        for j in range(4):
            a = j * 2.2 + i * 1.3
            g = o * math.cos(a) + s * math.sin(a)
            b0 = axis((0.36, 0.56, 0.74, 0.92)[j])
            L = (285, 330, 260, 215)[j]
            f = lambda t: b0 + g * L * t + d * (62 * math.sin(2.6 * t) - 20 * t) + np.cross(d, g) * 34 * math.sin(3.4 * t + j)
            w.part = "bough"
            T.stem(w, [f(t) for t in np.linspace(0.05, 1, 14)], lambda t: 23 - 14 * t, 6, 34, bark, thick=7, stagger=0.5)
            dom = T.after(bark, 1 + k % 2)
            for z, t in enumerate((0.52, 0.96) if j < 3 else (0.9,)):
                p = f(t)
                u = W.unit(W.unit(p) + np.cross(d, g) * 0.35 * (1 if z else -1) + g * 0.18 * z)
                S = (112, 76)[z] + 10 * math.sin(k * 2.1 + z)
                c = p + u * (21 - 8 * t)
                if np.linalg.norm(c + u * S * 1.3) < 1120:
                    tank(w, c, u, S, dom, T.after(dom, 1 if T.after(dom) != bark else 2), k + z, flower=(k + z) % 2 == 0)
                    w.part = "root"
                    for q in range(6):                          # wiry roots that only hold on
                        h = T.round_about(W.unit(f(min(1, t + 0.03)) - f(t - 0.03)), q * math.tau / 6)
                        w.rod([p + h * 27 + g * 10 * (q % 3 - 1), p + h * 30 - u * 20 + g * 26 * (q % 3 - 1), p + h * 25 - u * 44 + g * 30 * (q % 3 - 1)], 6, 6, 24, dom, normal=h)
            if j % 2:
                w.sow(f(0.3) - d * 26, -d, W.LEDGE)
            k += 1
        for j in range(3):                                      # and those that fell off, and carry on
            h = T.round_about(d, j * math.tau / 3 + i)
            p = T.ground(d, h, 176, 18)
            dom = T.after(bark, 1 + j % 2)
            if j == 0:
                tank(w, p, W.unit(d + h * 0.4), 84, dom, T.after(dom, 1 if T.after(dom) != bark else 2), j, flower=True)
            else:
                b = T.ground(d, h, 160, 2)
                w.sow(b, b, W.BED)
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, leaf=W.TEAMS[0], trunk=W.TEAMS[1], root=W.TEAMS[1], bough=W.TEAMS[2], torch=W.TEAMS[2], tooth=W.TEAMS[2])
    land.first(w, "pond")


D0 = T.spread(N, 709, jitter=0.3)[3]
_o = T.round_about(D0, 3 * 1.6)
_s = np.cross(D0, _o)
_a = 1 * 2.2 + 3 * 1.3
G0 = _o * math.cos(_a) + _s * math.sin(_a)
P0 = D0 * (T.FLOOR + 5 + 640 * 0.56) + _o * 52 * math.sin(2.4 * 0.56 + 3) + G0 * 172 + D0 * 50
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "bowl": {"pos": (P0 + D0 * 330 + G0 * 130).tolist(), "target": P0.tolist(), "fov": 82},
    "side": {"pos": (P0 + D0 * 60 + np.cross(D0, G0) * 380).tolist(), "target": (P0 + D0 * 40).tolist(), "fov": 86},
    "under": {"pos": (D0 * 560 - _o * 330).tolist(), "target": (D0 * 900 + G0 * 80).tolist(), "fov": 94},
}
PARTS = {"nucleus": "Bigmantis", "membrane": "Kingofthepond", "cytoplasm": ("Pond", "streams"), "sky": "Whoareyou"}
FLORA = [
    {"species": "CobraLily", "element": "Charge", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.7},
    {"species": "Cycad", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Orchid", "element": "Time", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 0.7},
    {"species": "MossBeard", "element": "Space", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("TreeFrog", "Time"), ("TreeFrog", "Charge"), ("Tadpole", "Time"), ("Crab", "Space"), ("Hummingbird", "Charge"), ("Dragonfly", "Mass"), ("Draco", "Mass"))]
HIVES = [("Bee Hive", "Time")]
