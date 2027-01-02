"""He says that the horse does not eat cucumber salad. WHAT?
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "thefirstthingonthephonewasaboutahorseandcucumber"
SEED = 4293
NAME = "It Was a Violin and a Sausage Skin and a Knitting Needle"
DESCRIPTION = "There was a teacher and he had a class of deaf boys, and he wanted to make an ear. And he made one out of wood, it was a real big ear. And he put a sausage skin over the hole, for the drum. And he put a bit of wire on it. And at the other end there was a violin, and there was a knitting needle stuck in it, with a coil round. And if you sang in the ear then the violin sang. And it was a long way away, it was across the garden! And so his friend said, but it might be a trick, you might just know the song. And so his friend said, I will say something silly and nobody could guess. And he went to the ear. And he said, the horse does not eat cucumber salad. And in the house they were all round the violin. And it said, very small, it said, the horse does not eat. And there was a bit of a crackle. And they said, what does it not eat. And he said, cucumber salad! And he had to shout it over the hedge. And then he said, the sun is made of copper. And they wrote down, the sun is made of sugar. And that was fifteen years before the other telephone. And nobody bought it. And the horse was in the field, and it was looking at them, and it had got something green on its lip."
SUBJECT = "Philipp Reis telephone 1861, first sentence the horse does not eat cucumber salad, sausage skin membrane, violin and knitting needle"
ORIGIN = {
    "maker": "a teacher with a sausage skin",
    "today": "the horse does not",
    "needs": "cucumber salad",
}
EAR, FIDDLE, VOICE = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def build(w):
    ball, rod, hd, horse, spin = on(w, "ball", "rod", "hd", "horse", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the ear and he made it out of wood, and the core is the hole and it has got a sausage skin on
    FY = -800; PE = "that is the ear and it is made of wood"
    out = [P(-250, -640, 60), P(-90, -720, 40), P(90, -620, 30), P(260, -420, 20), P(480, -240, 10), P(660, 60, 0), P(720, 380, 0), P(600, 680, 10), P(320, 860, 20), P(0, 890, 30), P(-320, 780, 40), P(-540, 540, 50), P(-600, 300, 60)]
    inn = [P(-470, 210, 20), P(-420, 440, 10), P(-180, 610, 0), P(120, 620, -10), P(380, 480, -10), P(500, 220, -10), P(470, -60, -10), P(300, -400, 0), P(60, -500, 10)]
    tube(w, out, [70, 92, 96, 88, 86, 92, 96, 96, 94, 92, 90, 82, 60], EAR, PE, 11, 64, bands=lambda t, i: W.BLUE if (int(t * 60) + i * 2) % 11 == 0 else EAR); tube(w, inn, [44, 52, 56, 56, 56, 56, 52, 48, 36], EAR, PE, 8, 60, bands=lambda t, i: W.BLUE if int(t * 40) % 7 == 0 else EAR)
    PF = "and that is the front bit and nobody knows what it is for"; ball(P(-560, -120, -60), P(110, 180, 90), EAR, PF, 50, 15, lambda v: W.BLUE if v[0] > 0.75 else EAR, None)
    for r in (470, 540): k = round(math.tau * r / 74); [fill(w, P(math.cos(a) * r, math.sin(a) * r, 130), -Z, P(-math.sin(a), math.cos(a), 0), (64, 14, math.tau * r / k * 0.92), VOICE if i % 3 else W.BLUE, "that is the sausage skin and it is the drum", 446, 1130) for i in range(k) for a in [math.tau * i / k]]
    # that is the wire, and that is the violin and the knitting needle is stuck in it
    PV = "that is the violin and it is what does the talking"; c0 = P(-690, -330, -470); u_ = W.unit(P(-0.32, 1, 0.1)); n_ = W.unit(P(0.3, 0, -1)); n_ = W.unit(n_ - u_ * (n_ @ u_)); s_ = np.cross(u_, n_)
    wid = [96, 128, 132, 104, 74, 72, 92, 108, 84]
    for m, W_ in enumerate(wid):
        y = (m - 4) * 46
        for z in (-1, 1): [fill(w, c0 + u_ * y + s_ * x * W_ / 2 + n_ * z * 40, n_ * z, u_, (W_ * 0.46 * 2 / 2, 14, 43), VOICE if m == 3 and x == 0 else FIDDLE, PV, 446, 1130) for x in ((-1.25, -0.25 - 0.25, 0.5, 1.25) if W_ > 100 else (-1, 0, 1))]
        [fill(w, c0 + u_ * y + s_ * e * (W_ * 0.92), s_ * e, u_, (66, 14, 42), W.BLUE, PV, 446, 1130) for e in (-1, 1)]
    [fill(w, c0 + u_ * (228 + 50 * m) + n_ * 30, n_, u_, (40, 30, 47), VOICE if m < 5 else FIDDLE, PV, 446, 1130) for m in range(6)]; ball(c0 + u_ * 548 + n_ * 30, P(38, 38, 38), FIDDLE, PV, 24, 13, None, None); [fill(w, c0 + u_ * (460 + 40 * m) + n_ * 30 + s_ * e * 48, u_, s_, (17, 17, 50), W.BLUE, PV, 446, 1130) for m in range(2) for e in (-1, 1)]
    PN = "and that is the knitting needle"; rod(c0 + u_ * -60 + n_ * 90 - s_ * 230, c0 + u_ * 40 + n_ * 90 + s_ * 230, 15, W.BLUE, PN, 58); ball(c0 + u_ * 52 + n_ * 90 + s_ * 264, P(28, 28, 28), VOICE, PN, 18, 12, None, None)
    tube(w, [c0 + u_ * 44 + n_ * 90 + s_ * 300, P(-420, -470, -560), P(-160, -520, -600), P(120, -480, -560), P(330, -560, -400)], [14, 14, 14, 14, 14], VOICE, "and that is the wire and it goes across the garden", 6, 46)
    # that is the hedge, and that is the horse and it has got something green
    PH = "that is the horse and it does not eat cucumber salad"; horse(P(610, FY + 14, -430), W.unit(P(-0.75, 0, -0.65)), VOICE, 2.0, EAR, PH, 0.4, 0.9)
    PS = "and that is the salad and there is not very much left"; c = P(330, FY + 14, -730); spin(c, [(0, 50), (30, 96), (70, 124)], PS, lambda m, a, i: W.BLUE if i % 4 == 0 else EAR, 38, 13); [ball(c + P(math.cos(g * 2.4) * 56, 82 + 14 * (g % 3), math.sin(g * 2.4) * 56), P(34, 16, 34), FIDDLE, PS, 22, 11, lambda v: W.BLUE if v[1] > 0.6 else FIDDLE, None) for g in range(6)]
    for g in range(17):
        a = math.radians(-18 + 13.6 * g); r = 850
        for j_ in range(3): q = P(math.cos(a) * r, FY + 56 + 88 * j_, math.sin(a) * r); ball(q, P(98, 54, 60), FIDDLE, "that is the hedge and they had to shout over it", 40, 13, lambda v, g=g, j_=j_: W.BLUE if (g + j_) % 4 == 0 and v[1] > 0.4 else FIDDLE, None) if np.linalg.norm(q) < 1080 else None
    # that is his friend and he is saying something silly, and those are the ones writing it down
    PM = "that is his friend and he said something silly"; c = P(80, FY + 14, -780); f = W.unit(P(-0.7, 0.0, -0.6)); s2 = np.cross(UP, f); man(w, c, UP, f, FIDDLE, 1.95, ((0.7, 2.2), (0.7, 2.2)), 0.0, part=PM); hd(c + UP * 382, 57, f, W.BLUE, EAR, PM); [fill(w, c + UP * 366 + f * (120 + 70 * m) + UP * 10 * m, f, s2, (24 + 24 * m, 13, 60 + 50 * m), VOICE, "and that is what he said", 446, 1130) for m in range(3)]
    PB = "that is the boy and he is writing down sugar"; c = P(-240, FY + 14, -800); f = W.unit(P(-0.6, 0, -0.8)); s2 = np.cross(UP, f); man(w, c, UP, f, VOICE, 1.5, ((0.9, 0.9), (0.9, 0.7)), 0.0, part=PB); hd(c + UP * 294, 46, W.unit(f - UP * 0.4), W.BLUE, EAR, PB); [fill(w, c + UP * 190 + f * 108 + s2 * i * 46, W.unit(UP - f * 0.8), s2, (62, 12, 43), W.BLUE, PB, 446, 1130) for i in (-0.5, 0.5)]

    floors.lay(w, "furrows", FY - 6, "and that is the garden", VOICE, FIDDLE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is the knitting needle", "that is the violin and it is what does the talking", "that is his friend and he said something silly", "that is the horse and it does not eat cucumber salad", "that is the boy and he is writing down sugar", "and that is the salad and there is not very much left")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "ear": eye([-60, 160, -1950], [0, 40, 0], 98),
    "salad": eye([0, -330, -1850], [100, -560, -700], 56),
    "side": eye([1300, 650, -1450], [0, 0, 0], 86),
}
PARTS = {"nucleus": "MusicBox", "membrane": "Telegraph", "cytoplasm": ("Note", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Paradisaea", "Space", 4), ("Alucita", "Time", 4), ("Velociraptor", "Charge", 2), ("Toucan", "Mass", 4), ("Mantid", "Charge", 4))]
HIVES = []
