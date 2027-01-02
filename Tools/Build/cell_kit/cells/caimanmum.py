"""Looking down on a black caiman with all her children on her head, and the core is the lily pad in front of her nose.

She's the only thing in the river that isn't frightened of her.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "caimanmum"
SEED = 1386
NAME = "Some of Them Are Next Door's"
DESCRIPTION = "She's fifteen feet long and there isn't anything in the lake that would argue. She heard them inside the eggs. They were saying something like yup. She dug it open with her hands and she took them down to the water in her mouth, ten or so at a time, very carefully, behind teeth that go through a turtle. They're as long as a pencil. They've got yellow stripes on. Now they ride. They sit on her head and along her neck and on the warm bit between her eyes, and there are some there that aren't hers, she's got next door's as well. She sinks a little and they all shuffle up. A heron's come down at the edge to have a look. She has opened one eye, and it has remembered that it was only passing."
SUBJECT = "A black caiman mother carrying her hatchlings on her head and back."
PARTS = {"nucleus": "Mindthestep", "membrane": "Goodevening", "cytoplasm": ("Lilypond", "even"), "sky": "Lastcollection"}
ORIGIN = {
    "maker": "living caimans, and still water with lilies on it",
    "today": "a frightening creature being used as a boat",
    "needs": "a dark lake with something in it that's kind to some people",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BABY, LILY, CAIMAN = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def curve(P, lo=500, hi=1090, step=40):
    """A smooth line through all of these, kept off the core and inside the wall."""
    C = []
    Q = [P[0]] + P + [P[-1]]
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.linspace(0, 1, 16, endpoint=False):
            C.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return W.resample(np.array([hold(p, lo, hi) for p in C]), step)


def mum(w):
    """From above, all round one side of the core, snout to tail."""
    P = curve([at(470, 650, 180), at(690, 380, 180), at(760, 40, 180), at(690, -320, 170), at(470, -620, 150), at(110, -780, 120), at(-260, -760, 90), at(-560, -590, 60)], 700, 1010, 28); n = len(P); W_ = [(0, 126), (0.10, 116), (0.28, 168), (0.45, 150), (0.62, 84), (1, 30)]
    b = B.Body(B.path(P), W_, [(t, r * 0.62) for t, r in W_], back=Z); skin(w, b, n, 40, 12, lambda t, f, i, q: ("caiman", W.BLUE if i % 5 == 4 else LILY if abs(f) > 1.9 else CAIMAN))
    for i in range(2, n - 2):                                              # rows of points, all the way down
        for a in ((-0.62, -0.2, 0.2, 0.62) if i < 0.55 * n else (-0.15, 0.15) if i < 0.75 * n else (0,)):
            q0 = b.at(i / (n - 1), a, 8); g = W.unit(P[i + 1] - P[i - 1]); w.part = "scute"; w.plate(hold(q0 + Z * 12, 474, 1130), W.unit(np.cross(g, Z)), Z, (23, 14, 30), W.BLUE if i % 4 == 0 else CAIMAN)
    H = curve([P[0] + at(-30, 24, 6), at(300, 780, 210), at(60, 830, 220), at(-200, 800, 220), at(-400, 710, 220)], 700, 1010, 24); k = len(H); V = [(0, 122), (0.22, 142), (0.42, 108), (0.75, 78), (0.9, 82), (1, 60)]
    h = B.Body(B.path(H), V, [(t, r * 0.55) for t, r in V], back=Z); skin(w, h, k, 34, 13, lambda t, f, i, q: ("head", W.BLUE if i % 6 == 5 else CAIMAN))
    for i in range(int(0.34 * k), k):                                      # teeth, outside, where you can see them
        for m in (-1, 1):
            q0 = h.at(i / (k - 1), 1.62 * m, 6); o = W.unit(q0 - H[i]); w.part = "tooth"; w.plate(hold(q0 + o * 12, 474, 1130), Z, o, (13, 20, 24), W.BLUE if i % 4 == 0 else BABY)
    for m in (-1, 1):
        e = h.at(0.27, 0.72 * m, 12); g = W.unit(H[int(0.27 * k)] - H[int(0.27 * k) - 2]); w.part = "eye"
        for r, z, C in ((0, 44, W.BLUE), (27, 36, BABY), (50, 16, BABY)):
            kk = max(1, int(math.tau * r / 27))
            for q in range(kk):
                t = q / kk * math.tau; w.plate(hold(e + (g * math.cos(t) + np.cross(Z, g) * math.sin(t)) * r + Z * z, 474, 1140), Z, g, (25, 24, 25), C)
        w.part = "nostril"; w.plate(hold(h.at(0.95, 0.5 * m, 14), 474, 1140), Z, g, (24, 24, 24), LILY)
        for t0, sw_ in ((0.17, 0.55), (0.46, -0.75)):
            i0 = int(t0 * n); g = W.unit(P[i0 - 2] - P[i0]); o = np.cross(Z, g) * m; Q = curve([P[i0] + o * 120, P[i0] + o * (230 if o @ P[i0] > 0 else 190) + g * 50 * sw_, P[i0] + o * (270 if o @ P[i0] > 0 else 200) + g * 170 * sw_], 560, 1080, 24); w.part = "leg"; w.rod(Q, 62, 40, 23, lambda i, *_: W.BLUE if i % 4 == 3 else CAIMAN, normal=Z)
            for j in range(-2, 3):
                w.part = "toe"; w.rod([hold(Q[-1] + W.unit(g * sw_ + o * (0.3 + 0.2 * j)) * (20 + 22 * i), 480, 1125) for i in range(4)], 17, 14, 21, lambda i, *_: W.BLUE if i == 3 else CAIMAN, normal=Z)
    return P, b, H, h


def baby(w, c, f, u, k=1.0):
    s = np.cross(u, f)
    for i in range(9):                                                     # a pencil, with stripes
        x = 56 - 23 * i; wd = [22, 30, 27, 36, 40, 34, 24, 17, 12][i]; w.part = "baby"; w.plate(hold(c + (f * x + s * 9 * math.sin(0.8 * i)) * k, 474, 1135), u, f, (wd * k, 25, 21 * k), W.BLUE if i in (3, 6) else BABY)
    for m in (-1, 1):
        w.part = "baby eye"; w.plate(hold(c + (f * 38 + s * 12 * m) * k + u * 20, 474, 1140), u, f, (10, 16, 10), W.BLUE)
        for x in (12, -42):
            w.part = "baby leg"; w.rod([hold(c + (f * x + s * m * (25 + 17 * i)) * k, 474, 1135) for i in range(2)], 12, 14, 16, BABY)


def family(w, P, b, H, h):
    for q, (t, a) in enumerate(((0.05, 0.55), (0.08, -0.5), (0.45, 0.0), (0.58, 0.3), (0.72, -0.1))):
        k = len(H); i = int(t * (k - 1)); g = W.unit(H[min(k - 1, i + 1)] - H[max(0, i - 1)]); baby(w, h.at(t, a, 34), W.unit(g + np.cross(Z, g) * 0.6 * math.sin(2.7 * q)), Z)
    n = len(P)
    for q in range(12):
        t = 0.03 + 0.043 * q; i = int(t * (n - 1)); g = -W.unit(P[min(n - 1, i + 1)] - P[max(0, i - 1)]); a = 0.55 * (1 if q % 2 else -1); baby(w, b.at(t, a, 40), W.unit(g + np.cross(Z, g) * 0.7 * math.sin(3.3 * q)), W.unit(Z + (b.at(t, a, 40) - b.at(t, a, 0)) / 60))
    for q, a in enumerate((2.75, 3.05, 3.42)):                              # and three who fell off
        baby(w, at(760 * math.cos(a), 760 * math.sin(a), 60), at(math.sin(a + 0.5 * q), -math.cos(a + 0.5 * q), 0), Z, 1.15)


def lake(w):
    for q in range(26):                                                    # lily pads
        a = q * W.GOLDEN; r = 560 + 480 * ((q * 0.7549) % 1); z = -150 - 0.00018 * r * r - 90 * ((q * 0.5698) % 1); c = at(r * math.cos(a), r * math.sin(a), z); R = 60 + 50 * ((q * 0.4302) % 1)
        for rr in np.arange(0, R, 30):
            k = max(1, int(math.tau * rr / 36))
            for j in range(k):
                t = j / k * math.tau; p = c + at(math.cos(t), math.sin(t), 0) * rr; w.part = "pad"
                if 500 < np.linalg.norm(p) < 1112 and not (rr > 0 and abs(((t - a) % math.tau) - math.pi) < 0.35):
                    w.plate(p, Z, at(-math.sin(t), math.cos(t), 0), (27, 16, 33), W.BLUE if rr + 30 >= R and j % 3 == 0 else LILY)
    for ring_ in range(8):                                                 # rings on the water, from her nose
        r = 90 + 78 * ring_; k = int(math.tau * r / 58)
        for q in range(k):
            t = q / k * math.tau; p = at(-430 + r * math.cos(t), 690 + r * math.sin(t), -80 - 14 * ring_); w.part = "ripple"
            if 500 < np.linalg.norm(p) < 1115 and q % 4:
                w.plate(p, Z, at(-math.sin(t), math.cos(t), 0), (13, 13, 48), W.BLUE if q % 2 else LILY)


def build(w):
    P, b, H, h = mum(w)
    family(w, P, b, H, h)
    lake(w)
    B.first(w, "eye", "baby", "baby eye", "tooth", "nostril", "head", "caiman", "baby leg", "scute", "leg", "toe", "pad", "ripple")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-160, 1040, 880).tolist(), "target": at(0, 810, 230).tolist(), "fov": 80},
    "back": {"pos": at(1000, 120, 860).tolist(), "target": at(720, 60, 170).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Lotus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("TreeFrog", "Mass"), ("Minnow", "Time"), ("Dragonfly", "Charge"), ("Egret", "Space"))]
HIVES = []
