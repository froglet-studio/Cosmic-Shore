"""Who is a good boy? He is. It has got spikes on.
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "therewasacastleanditwasallcollarsfordogs"
SEED = 4183
NAME = "It Has Got Spikes On and It Is Not Because He Was Naughty"
DESCRIPTION = "It is a castle and it has got water all round it, and there is not a crown in it, and there is not a throne. It is dog collars. And that is all it is. And there are more than a hundred. And there is a big iron one with spikes, and it is not because the dog was naughty. It is for the wolf. Because the wolf goes for the neck. And the wolf goes, ow. And there is a gold one with velvet in it, and that dog did not do anything, he had a cushion. And there is one with bells. And there is one with a padlock, and only the man with the key was allowed to say it was his dog. And there is one with a little poem on it. And a lady had them all in her house, and her husband looked for them for years and years, and she gave them to the castle. And in the middle there is a great big dog, and he is having his one put on, and he has got his chin up. And the little dogs have come to see. And there is a label, and it says, please do not bark."
SUBJECT = "Dog Collar Museum, Leeds Castle in Kent, five hundred years of collars, iron spikes against wolves"
ORIGIN = {
    "maker": "the round tag, it has got his name on",
    "today": "woof, jingle, clank, sniff, wuff",
    "needs": "another hook for the little one",
}
KING, WOLF, COLLAR = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def build(w):
    hd, dog = on(w, "hd", "dog")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the big iron collar, it is for the wolf, the core is the tag, that is the buckle, and those are the spikes
    FY = -800; PC = "that is the collar and it is for the wolf"; ax = W.unit(P(0, 0.9, -0.42)); e1 = X; e2 = np.cross(ax, e1)
    for i in range(48):
        a = math.tau * i / 48; o = e1 * math.cos(a) + e2 * math.sin(a); t = e2 * math.cos(a) - e1 * math.sin(a)
        for r in range(4):
            q = o * 690 + ax * (r - 1.5) * 84
            fill(w, q, o, t, (78, 26, 83), W.BLUE if r in (0, 3) and i % 2 == 0 else COLLAR, PC, 446, 1130)
        if i % 3 == 0:
            for (r, sg) in ((0.75, 1), (-0.75, -1)):
                b = o * 716 + ax * r * 84
                for g in range(4): fill(w, b + o * (34 + 58 * g), W.unit(np.cross(o, t)), o, ((66 - 17 * g), (66 - 17 * g), 54), W.BLUE if g == 3 else KING, "and those are the spikes and the wolf says ow", 446, 1130)
    # that is the big dog, he has got his chin up, those are the little ones who came to see, and that is the lady
    PB = "that is the big one and he is having his put on"; dog(P(-330, FY + 8, -560), W.unit(P(0.45, 0, -0.9)), WOLF, 2.3, COLLAR, PB, 0.8, 0.35)
    PV = "those are the ones who came to see"
    for i in range(13):
        a = math.radians((-64, -44, -22, 0, 20, 40, 62, 84, 106, 128, 150, 172, 192)[i]); k = (1.5, 1.35, 1.7, 1.4, 1.6, 1.35, 1.7)[i % 7]; b0 = P(math.cos(a), 0, math.sin(a)); dog(b0 * 720 + UP * (FY + 8), W.unit(-b0 + P(0.2, 0, -0.3)), (WOLF, KING)[i % 2], k, COLLAR, PV, 0.3 + 0.2 * (i % 4), 0.2)
    PL = "that is the lady and she is doing the buckle"; c = P(-60, FY + 8, -680); f = P(-1, 0, 0); man(w, c, UP, f, KING, 1.7, ((0.9, 1.4), (0.9, 1.7)), 0.2, part=PL); hd(c + UP * 333, 46, f, W.BLUE, COLLAR, PL, True)
    for i in range(20):
        a = math.tau * i / 20; [fill(w, P(math.cos(a) * 1010, 60 + 150 * g + 40 * (i % 2), math.sin(a) * 1010), P(math.cos(a), 0, math.sin(a)), P(math.cos(b), 0, 0) * 0 + W.unit(P(-math.sin(a) * math.cos(b), -math.sin(b), math.cos(a) * math.cos(b))), (28, 12, 44), (KING, WOLF)[(i + g) % 2], "and those are the ones on the hooks", 446, 1130) for g in (0,) if math.sin(a) > -0.3 for b in ()]
        if math.sin(a) > -0.3:
            for g in (0, 1):
                c = P(math.cos(a) * 960, 130 - 300 * g, math.sin(a) * 960); s_ = P(-math.sin(a), 0, math.cos(a))
                for n in range(10): b = math.tau * n / 10; o = s_ * math.cos(b) + UP * math.sin(b); fill(w, c + o * 78, o, UP * math.cos(b) - s_ * math.sin(b), (34, 12, 46), W.BLUE if n == 7 else (KING, WOLF, COLLAR)[(i + g) % 3], "and those are the ones on the hooks", 446, 1130)

    floors.lay(w, "plait", FY - 6, "that is the castle floor", WOLF, KING)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the big one and he is having his put on", "that is the lady and she is doing the buckle")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "collar": eye([-60, 160, -1950], [0, 0, 0], 92),
    "bigdog": eye([-260, -420, -1950], [-230, -570, -600], 42),
    "dogs": eye([1500, 260, -1150], [200, -620, -100], 60),
}
PARTS = {"nucleus": "Druse", "membrane": "Tracery", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "Bromeliad", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cherry", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "Ginkgo", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Lepas", "Charge", 4), ("Chlamydoselachus", "Space", 4), ("Toucan", "Time", 4), ("Apteryx", "Mass", 4), ("Corythosaurus", "Time", 2))]
HIVES = []
