"""Who is that? Is that ME? What is that on my head?
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theypaintedacrossonherheadandshewenttothemirror"
SEED = 4269
NAME = "They Built Her a Big One and She Looked Behind It First"
DESCRIPTION = "If you show a cat a mirror then it is another cat. And if you show a fish a mirror then it is a fight. And there was an elephant, and they thought, well, let us see. And they had to make it very strong, and it was as big as a garage door. And they put it in the yard, and they went and stood round the corner. And she came. And she stopped. And she put her trunk over the top, to see who was behind it. And there was nobody behind it. And she got down on her knees and she looked underneath. And then she went very quiet. And she put her head out at the side, and then she put it back. And then she did it again, quickly. And she opened her mouth, and she had never seen in there, and she put her trunk in and she had a really good look. And so then they painted a white cross on her head, over one eye, and you can not see it if it is you. And they painted one on the other side too, and it was pretend, there was no colour in it. And she had a walk about. And she went past the mirror. And she stopped with one foot up. And she came back. And she touched the glass. And then she touched her own head. And she touched it, and she touched it, forty seven times. And her keeper had something in his eye. And everybody else was looking at the elephant. And she was looking at Happy."
SUBJECT = "Elephant mirror self-recognition test, Bronx Zoo 2006, white cross painted on her forehead, jumbo mirror"
ORIGIN = {
    "maker": "a lady with a pot of white paint",
    "today": "there is another one in there",
    "needs": "a flannel",
}
MIRROR, YARD, ELEPHANT = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def build(w):
    ball, rod, disc, hd, spin = on(w, "ball", "rod", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is her in the mirror and she is as big as the garage, and the core is the end of her nose
    FY = -800; PF = "that is her face and she is looking at it"; PE = "and those are her ears and they are out because she is surprised"; PX = "that is the white cross and she can feel it now"
    zf = lambda r: -300 + 0.52 * (r - 450)
    for ri in range(6):
        r = 470 + 56 * ri; k = round(math.tau * r / 60)
        for i in range(k):
            a = math.tau * (i + 0.5 * (ri % 2)) / k; x, y = math.cos(a) * r, math.sin(a) * r
            if y < -330 or abs(x) > 500 - 0.12 * abs(y): continue
            near_eye = min(math.hypot(abs(x) - 385, y - 330), 999)
            if near_eye < 124: continue
            cross = x > 0 and min(abs((x - 210) + (y - 640)), abs((x - 210) - (y - 640))) < 48 and math.hypot(x - 210, y - 640) < 230
            fill(w, P(x, y, zf(r)), W.unit(P(math.cos(a) * 0.45, math.sin(a) * 0.45, -1)), P(-math.sin(a), math.cos(a), 0), (52, 22, math.tau * r / k * 0.92), W.BLUE if cross else ELEPHANT, PX if cross else PF, 446, 1130)
    for e in (-1, 1):
        q = P(e * 385, 330, -285); disc(q, P(0, 0, -1), 112, W.BLUE, "and those are her eyes", 34, 18, col=lambda t: W.BLUE if t > 0.45 else YARD); ball(q - Z * 40, P(46, 46, 26), YARD, "and those are her eyes", 24, 13, None, None)
        for i in range(8):
            for j_ in range(9):
                u, v = (i + 0.5) / 8, (j_ - 4) / 4.2; wd = 430 * math.sqrt(max(0, 1 - (v * 0.92 + 0.1) ** 2)); x = 590 + u * wd * 0.92; y = 180 + v * 400
                if j_ in (0,) and i > 5: continue
                fill(w, P(e * x, y, -170 + 190 * u * u), W.unit(P(-e * 0.7 * u, 0, -1)), UP, (wd / 8 * 0.86, 18, 86), ELEPHANT if i in (0, 7) else W.BLUE if (i * 3 + j_) % 9 == 0 else YARD, PE, 446, 1130)
    tr = [P(0, -440, -300), P(0, -560, -430), P(-40, -690, -530), P(-130, -745, -640), P(-240, -690, -690), P(-270, -580, -680)]; tube(w, tr, [112, 96, 80, 66, 54, 44], ELEPHANT, "and that is her trunk and it is coming up to see", 11, 50, bands=lambda t, i: YARD if int(t * 13) % 2 else ELEPHANT)
    for e in (-1, 1): [fill(w, P(e * (190 + 34 * m), -500 - 26 * m + 7 * m * m, -420 - 40 * m), W.unit(P(e, 0, -0.6)), W.unit(P(e * 0.5, -0.5 + 0.2 * m, -0.6)), (46 - 5 * m, 40 - 4 * m, 52), W.BLUE, "and those are her tusks", 446, 1130) for m in range(6)]
    # that is the mirror, it is as big as a garage door
    PM = "that is the mirror and it had to be a strong one"
    for m in range(15):
        for e in (-1, 1):
            y = -770 + 118 * m; rr = math.hypot(1040, y)
            if rr < 1112: fill(w, P(e * 1040, y, 60), -Z, UP, (74, 34, 112), MIRROR if m % 3 else W.BLUE, PM, 446, 1130)
    for m in range(17):
        x = -944 + 118 * m; ya = 860 - 0.00022 * x * x
        if math.hypot(x, ya) < 1112: fill(w, P(x, ya, 60), -Z, W.unit(P(1, -0.00044 * x, 0)), (80, 34, 112), MIRROR if m % 3 else W.BLUE, PM, 446, 1130)
    # that is her and she is really here, she is only little next to it, and that is the lady with the paint round the corner
    PH = "that is her and she has got one foot up"; c = P(290, FY + 14, -700); f = W.unit(P(-0.5, 0, 0.9)); s_ = np.cross(UP, f); ball(c + UP * 190, P(104, 96, 128), ELEPHANT, PH, 36, 13, None, None); h = c + UP * 250 + f * 134; ball(h, P(66, 72, 62), ELEPHANT, PH, 28, 12, None, None); [disc(h + s_ * e * 92 - f * 14, W.unit(s_ * e * 0.4 - f), 58, MIRROR, PH, 26, 12) for e in (-1, 1)]; [rod(c + s_ * e * 60 + f * z * 74 + UP * (112 if not (e == 1 and z == 1) else 130), c + s_ * e * 60 + f * z * 74 + UP * (0 if not (e == 1 and z == 1) else 50) + f * (0 if not (e == 1 and z == 1) else 40), 42, ELEPHANT, PH, 40) for e in (-1, 1) for z in (-1, 1)]; tube(w, [h + f * 50, h + f * 92 - UP * 50, h + f * 100 + UP * 20, h + f * 60 + UP * 96], [28, 22, 18, 15], ELEPHANT, PH, 7, 34)
    PL = "that is the lady and she is round the corner"; c = P(560, FY + 10, -560); f = W.unit(P(-1, 0, -0.5)); s_ = np.cross(UP, f); man(w, c, UP, f, MIRROR, 1.7, ((0.8, 0.5), (0.3, 0.2)), 0.0, part=PL); hd(c + UP * 333, 49, f, W.BLUE, YARD, PL, 0.8); spin(c + f * 120 + UP * 150, [(0, 32), (52, 36)], "and that is the pot of paint", lambda m, a, i: YARD, 28, 11); disc(c + f * 120 + UP * 196, UP, 28, W.BLUE, "and that is the pot of paint", 22, 11)

    floors.lay(w, "bricks", FY - 6, "and that is the yard and those are her feet", MIRROR, YARD)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the white cross and she can feel it now", "and those are her eyes", "and those are her tusks", "and that is her trunk and it is coming up to see", "that is her and she has got one foot up", "that is the lady and she is round the corner", "and that is the pot of paint")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "mirror": eye([-60, 160, -1950], [0, 40, 0], 92),
    "yard": eye([-20, -330, -1850], [60, -560, -700], 54),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Microscope", "membrane": "Tracery", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Calla", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Sloth", "Mass", 2), ("Buceros", "Charge", 4), ("AngelShark", "Space", 4), ("SpiderCrab", "Time", 4), ("Puffin", "Charge", 4))]
HIVES = []
