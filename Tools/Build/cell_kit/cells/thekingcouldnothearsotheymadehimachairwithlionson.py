"""You have to talk into the lion. No. The other lion.
"""
import math

import numpy as np

from figures import fill, man, on, sit, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "thekingcouldnothearsotheymadehimachairwithlionson"
SEED = 4214
NAME = "You Kneel Down and You Whisper It and It Goes Up His Arm"
DESCRIPTION = "There was a king and he could not hear. And people came and told him things, and he said, what. And they said it louder, and it was a secret, and then everybody knew. And so a clever man made him a chair. And it was a great big one, and it was gold, and there was a lion on the end of each arm, with his mouth open. And the arms were hollow. And you had to get down on your knees, right down, because he was the king, and you put your face in the lion. And you said it. And it went in the lion's mouth, and along the arm, and up the back of the chair, and there was a tube, and it came out in the king's ear. And he said, OH. And he could hear all of it. And there was a lady and she said that her neighbour had got her goat. And there was a general, and he did not like putting his head in. And there was a little boy, and he had come with his daddy, and nobody was looking, and he did it, and he said, bum. And the king sat up. And he looked all round the room at all the lords. And nobody moved. And he looked at the lion. And he laughed so much that his crown came off, and it was the first joke he had heard for eleven years."
SUBJECT = "Acoustic throne of King John VI of Portugal 1819, lion mouth arm rests, ear trumpet chair by F C Rein"
ORIGIN = {
    "maker": "the king, he can hear you now",
    "today": "what, what, WHAT, mumble, bum, ha ha ha",
    "needs": "a cushion for your knees",
}
LIONS, LORDS, CHAIR = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def build(w):
    hd = on(w, "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the chair, the core is the king, that is his crown, those are the lions on the arms and it goes up his arm and into his ear
    FY = -800; PC = "that is the chair and the arms are hollow"
    for i in range(13):
        for r in range(15):
            x = (i - 6) * 88; y = -480 + 86 * r; top = 640 + 170 * math.cos(x / 300.0) ** 2 * (abs(x) < 470); q = P(x, y, 560)
            if y > top or not 505 < np.linalg.norm(q) < 1080: continue
            edge = abs(i - 6) == 6 or y > top - 90; fill(w, q, Z, UP, (83, 40 if edge else 22, 81), W.BLUE if (edge and (i + r) % 3 == 0) or (not edge and i % 3 == 0 and r % 3 == 0) else CHAIR if edge else LORDS, PC, 446, 1130)
    [fill(w, P((i - 6) * 88, -500, -420 + 90 * j_), UP, Z, (83, 46, 85), W.BLUE if (i + j_) % 7 == 0 else LORDS if 1 < i < 11 else CHAIR, "and that is where he sits", 446, 1130) for i in range(13) for j_ in range(11) if 505 < np.linalg.norm(P((i - 6) * 88, -500, -420 + 90 * j_)) < 1080]
    for e in (-1, 1):
        tube(w, [P(e * 640, -190, 520), P(e * 650, -170, 200), P(e * 650, -170, -120), P(e * 650, -180, -400)], [104, 100, 100, 104], CHAIR, "and that is the arm and it is hollow", 10, 78, lambda t, k: W.BLUE if k % 4 == 0 else CHAIR, th=20); [fill(w, P(e * 650 + dx, -300 - 84 * g, z), P(math.copysign(1, dx), 0, 0), UP, (58, 30, 79), W.BLUE if g == 2 else CHAIR, PC, 446, 1130) for z in (-380, 420) for dx in (-44, 44) for g in range(6)]
        PL = "that is the lion and you talk into him"; h = P(e * 650, -160, -530); [fill(w, h + v * P(150, 150, 130), v, W.tangent_pair(v)[0], (56, 17, 56), W.BLUE if i % 13 == 0 else LIONS, PL, 446, 1130) for (i, v) in enumerate(W.fibonacci(130)) if not (v[2] < -0.3 and -0.75 < v[1] < 0.0 and abs(v[0]) < 0.55)]
        for (n, R, dz) in ((18, 205, 40), (22, 262, 78)): [fill(w, h + P(math.cos(b) * R, math.sin(b) * R, dz), W.unit(P(math.cos(b) * 0.5, math.sin(b) * 0.5, -1)), P(math.cos(b), math.sin(b), 0), (46, 17, 92 + 20 * (g % 2)), W.BLUE if g % 6 == 0 else CHAIR if R > 220 and g % 2 else LIONS, "and that is his mane", 446, 1130) for g in range(n) for b in [math.tau * g / n] if np.linalg.norm(h + P(math.cos(b) * R, math.sin(b) * R, dz)) < 1080]
        [fill(w, h + P(dx * 54, 62, -138), W.unit(P(0.3 * dx, 0.2, -1)), X, (34, 17, 26), LORDS, PL, 446, 1130) for dx in (-1, 1)]; [fill(w, h + P(dx * 30, 14, -158), Z, X, (30, 24, 40), LORDS if dx == 0 else LIONS, PL, 446, 1130) for dx in (-1, 0, 1)]; [fill(w, h + P(dx * 46, -28, -132), Z, UP, (16, 14, 40), W.BLUE, PL, 446, 1130) for dx in (-1, 1)]
        tube(w, [P(e * 560, 80, 500), P(e * 540, 330, 470), P(e * 470, 430, 330), P(e * 420, 330, 160)], [44, 42, 46, 74], LIONS, "and that is the tube and it goes in his ear", 7, 60, lambda t, k: W.BLUE if t > 0.85 else LIONS, th=14)
    PK = "that is his crown and it came off because he laughed"
    for i in range(30): a = math.tau * i / 30; o = P(math.cos(a), 0, math.sin(a)); c = P(40, 500, 0); tl = lambda q: q + UP * 0.14 * q[0]; [fill(w, tl(c + o * (330 + 14 * g) + UP * 72 * g), W.unit(o - UP * 0.15), UP, (65, 20, 68), W.BLUE if (i % 5 == 0 and g == 1) else CHAIR, PK, 446, 1130) for g in range(2 + (i % 5 in (0, 1, 4)) + 2 * (i % 5 == 0)) if 505 < np.linalg.norm(tl(c + o * (330 + 14 * g) + UP * 72 * g)) < 1080]
    # that is the little boy and he said it, that is the lady with no goat, those are the lords and nobody moved
    PB = "that is the little boy and he said it"; c = P(-560, FY + 10, -790) * P(0.86, 1, 0.98); f = W.unit(P(-0.35, 0, 0.6)); [fill(w, c + UP * (30 + 60 * g), UP, f, (116 - 26 * g, 56, 100 - 20 * g), W.BLUE if g else CHAIR, PB, 446, 1130) for g in range(2)]; man(w, c + UP * 118, UP, f, LORDS, 1.4, ((0.9, 2.1), (0.9, 2.1)), 0.0, part=PB); hd(c + UP * 118 + UP * 274 + f * 10, 41, W.unit(f + UP * 0.3), W.BLUE, LIONS, PB, False)
    PN = "that is the lady and it is about her goat"; c = P(470, FY + 10, -770); f = W.unit(P(0.3, 0, 0.7)); sit(w, c + UP * 60, f, LIONS, 1.8, ((0.8, 1.6), (0.8, 1.6)), PN); hd(c + UP * 285, 47, W.unit(f + UP * 0.5), W.BLUE, LORDS, PN, True)
    PO = "those are the lords and nobody moved"
    for i in range(12):
        a = math.radians(-18 + 216 * i / 11) if i < 9 else math.radians((252, 268, 284)[i - 9]); R = 800 if i < 9 else 800; c = P(math.cos(a) * R, FY + 10, math.sin(a) * R); f = W.unit(-c * P(1, 0, 1)) if i < 9 else W.unit(P(0.4 * (i - 10), 0, -1)); man(w, c, UP, f, LORDS if i % 2 else CHAIR, 1.45, ((0.1, 0.3), (0.1, 0.3)), 0.0, part=PO); hd(c + UP * 284, 42, f, W.BLUE, W.BLUE if i % 3 == 0 else LIONS, PO, i % 3 == 0)

    floors.lay(w, "planks", FY - 6, "that is the floor of the big room", LIONS, CHAIR)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the little boy and he said it", "that is the lady and it is about her goat", "that is the lion and you talk into him")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "throne": eye([-60, 160, -1950], [0, 20, 0], 92),
    "boy": eye([-760, -260, -1880], [-480, -480, -700], 44),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Bells", "membrane": "Festmasks", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "PassionFlower", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Sundew", "element": "Charge", "count": 3, "cap": 5, "sites": W.LEDGE, "scale": 0.35},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.1},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Olm", "Space", 4), ("Phyllosoma", "Time", 4), ("Tapirus", "Mass", 2), ("Anteater", "Charge", 4), ("Hylobates", "Time", 4))]
HIVES = []
