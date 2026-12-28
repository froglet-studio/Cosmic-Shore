"""Can you smell something?
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "shewentonthephoneandthejuicewenttocoal"
SEED = 4187
NAME = "She Only Went to Answer the Phone and It Was a Long One"
DESCRIPTION = "She put the apple juice on to get warm, for a treat, with a stick of cinnamon in. And the phone went. And it was her friend. And it was a very good phone call. And when she came back it was not juice, and it was standing up. It was all black, and it had gone up in the pan like a tower with a hole in it, and it was shiny, and it was the best thing she had ever made. And so she did not throw it away. She put it on a shelf and she put a label on it. And then everybody sent her theirs. And there is a pizza, and it is called Why Sure You Can Bake a Quiche in the Toaster. No, that is the quiche. And there is a shrimp kebab and it is only the idea of one. And there is a toast that is so old it is a fossil. And they have to dust them with a very soft brush, because one of them sneezed and it was gone. And nobody is allowed a biscuit. And there is a sign on the wall and it says, to cook the exhibits properly you must first forget them."
SUBJECT = "Museum of Burnt Food, free-standing hot apple cider, carbonized kitchen accidents on plinths"
ORIGIN = {
    "maker": "the last bit that is still juice",
    "today": "ring ring, yes, no, REALLY, sizzle, pop",
    "needs": "another biscuit, do not eat it",
}
COAL, PAN, SMOKE = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def build(w):
    ball, hd = on(w, "ball", "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the pan, that is the handle, that is the juice and it is standing up, it has got holes in and the core is still a bit warm
    FY = -800; PN = "that is the pan and it was never the same"
    for r in range(5):
        y = -640 + 80 * r; R = 560 + 26 * r; n = int(math.tau * R / 94)
        for i in range(n):
            a = math.tau * (i + 0.5 * (r % 2)) / n; fill(w, P(math.cos(a) * R, y, math.sin(a) * R), W.unit(P(math.cos(a), -0.3, math.sin(a))), W.unit(P(-math.sin(a), 0, math.cos(a))), (75, 18, math.tau * R / n * 0.92), W.BLUE if r == 4 else PAN, PN, 446, 1130)
    hx = W.unit(P(0.86, 0.12, -0.5)); hs = W.unit(np.cross(UP, hx)); [fill(w, P(0, -330, 0) + hx * (700 + 80 * g) + hs * e * 36, UP, hx, (68, 42, 75), W.BLUE if g == 4 else COAL if g % 2 else PAN, "and that is the handle", 446, 1130) for g in range(5) for e in (-1, 1)]
    PJ = "that is the juice and it is standing up"
    for r in range(19):
        y = -470 + 78 * r; t = r / 18; n = max(8, int(math.tau * (560 - 330 * t ** 1.6) / 78))
        for i in range(n):
            a = math.tau * (i + 0.5 * (r % 2)) / n + 0.05 * r; R = (560 - 330 * t ** 1.6) * (1 + 0.11 * math.sin(3 * a + 0.55 * r) + 0.07 * math.sin(7 * a - 0.4 * r)); q = P(math.cos(a) * R + 60 * math.sin(0.35 * r), y, math.sin(a) * R)
            hole = math.sin(4.0 * a + 0.9 * r) + math.sin(0.8 * r - 2.3 * a) > 1.25 or (math.sin(a) < -0.45 and abs(y) < 330 + 60 * math.sin(5 * a))
            if hole or not 505 < np.linalg.norm(q) < 1085: continue
            nx = W.unit(P(math.cos(a), 0.35 * t + 0.3 * math.sin(2 * a + r), math.sin(a))); fill(w, q, nx, W.unit(np.cross(nx, P(0.2, 1, 0.1))), (70, 22, 74), W.BLUE if (3 * i + 7 * r) % 23 == 0 else COAL, PJ, 446, 1130)
    # that is the smoke, it is curly, that is her on the phone and that is the wire, and those are the ones people sent
    PK = "that is the smoke and it is having a look at the ceiling"
    for j in range(5):
        a0 = 1.257 * j + 0.5; pts = [P(math.cos(a0 + 0.13 * g) * (780 + 60 * math.sin(0.8 * g + j)), -120 + 82 * g, math.sin(a0 + 0.13 * g) * (780 + 60 * math.sin(0.8 * g + j))) for g in range(10)]; pts = [p for p in pts if np.linalg.norm(p) < 1060 and not (p[2] < -500 and abs(p[1]) < 420)]
        if len(pts) > 3: tube(w, pts, [46 - 2 * g for g in range(len(pts))], SMOKE, PK, 6, 66, lambda t, k: W.BLUE if k % 5 == 0 else SMOKE, th=13)
    PH = "that is her and it was a very good phone call"; c = P(-230, FY + 10, -720); f = W.unit(P(-0.6, 0, -0.8)); man(w, c, UP, f, SMOKE, 1.8, ((0.4, 2.3), (0.7, 1.4)), 0.0, part=PH); h = c + UP * 352; hd(h, 50, f, W.BLUE, COAL, PH, True); s_ = np.cross(UP, f); [fill(w, h + s_ * 72 + UP * (34 * g), s_, UP, (40, 38 - 14 * (g == 0), 32), W.BLUE if g else PAN, PH, 446, 1130) for g in (-1, 0, 1)]; tube(w, [h + s_ * (72 + 26 * math.cos(1.9 * g)) + P(14 * g, -46 - 19 * g, 26 * math.sin(1.9 * g)) for g in range(16)], [11] * 16, PAN, "and that is the wire and it goes all the way to her friend", 3, 30, lambda t, k: PAN, th=11)
    PO = "those are the ones people sent and that one is a toast"
    for i in range(9):
        a = math.radians(-50 + 280 * i / 8); b0 = P(math.cos(a), 0, math.sin(a)); s_ = P(-math.sin(a), 0, math.cos(a)); c = b0 * 730 + UP * FY; [fill(w, c + UP * (40 + 60 * g), b0, UP, (96, 80, 54), W.BLUE if g else SMOKE, PO, 446, 1130) for g in (0, 1)]; h = c + UP * 172
        if i % 3 == 0: [fill(w, h + s_ * (u - 1) * 46 + UP * v * 46, b0, UP, (42, 24, 42), COAL, PO, 446, 1130) for u in range(3) for v in range(3) if not (v == 2 and u != 1)]
        elif i % 3 == 1: ball(h + UP * 26, P(56, 56, 56), COAL, PO, 24, 14, None, None)
        else: [fill(w, h + UP * 36 * g, UP, s_, (30 + 30 * (g % 2), 28, 60), COAL if g % 2 else PAN, PO, 446, 1130) for g in range(5)]

    floors.lay(w, "harlequin", FY - 6, "that is the kitchen floor", PAN, SMOKE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is her and it was a very good phone call", "and that is the wire and it goes all the way to her friend", "and that is the handle")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "juice": eye([-60, 160, -1950], [0, 60, 0], 92),
    "phone": eye([-420, -360, -1950], [-190, -580, -700], 40),
    "side": eye([1500, 650, -1150], [60, 40, 0], 78),
}
PARTS = {"nucleus": "Campfires", "membrane": "Telegraph", "cytoplasm": ("Ash", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "Fig", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Lemon", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Banana", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Myrmecocystus", "Space", 4), ("Sidewinder", "Time", 3), ("Oryx", "Mass", 2), ("FrilledLizard", "Charge", 3), ("Fennec", "Space", 3))]
HIVES = []
