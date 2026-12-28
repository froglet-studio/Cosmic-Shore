"""Hold his chin. Not there. THERE. Say ah. Drip, drip.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "hesqueezedasnakeanditwasnotmilk"
SEED = 4208
NAME = "He Had Been Bitten a Lot and He Said It Was His Own Fault"
DESCRIPTION = "It is a man, and he has got a snake by the back of its neck, and there is a jam jar with a bit of cloth on the top, and the snake is biting it. And it is called milking and it is not milk. And it goes, plip, down the inside, and it is yellow, like honey. And if a snake bites you, you need some medicine, and the only way that you can make it is out of the same snake. And so somebody has to get it. And he has got four thousand of them, and they are in drawers, like socks, and he does a drawer, and then he does the next one. And he has been doing it since he was a boy. And they put a tiny bit in a horse, and the horse does not mind, it is a big horse, and the horse's blood learns how to fight it, and that is the medicine. And so it was a snake, and a man, and a horse, and it takes all of them. And there was a man with a snake place in Florida, and he got bitten a hundred and seventy-two times, and he lived till he was a hundred. And they rang him up from hospitals, and he sent his own blood on an aeroplane. And the snake gets its dinner after, it is a mouse. And it goes back in its drawer. And it says on the front, Tuesday."
SUBJECT = "Snake venom milking, antivenom production, serpentarium, horse serum, extracting venom into a jar"
ORIGIN = {
    "maker": "the drip, it is worth a lot",
    "today": "hiss, plip, plip, hold his chin, plip",
    "needs": "a mouse, for after",
}
SNAKE, DRAWER, JAR = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def build(w):
    ball, hd, horse = on(w, "ball", "hd", "horse")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the snake, he is holding on to the jar with his teeth, the core is in the jar, that is his tail and it goes all the way round
    FY = -800; PS = "that is the snake and he is a very cross one"; pts = []; rad = []
    for g in range(64):
        t = g / 63; a = math.radians(-70 + 560 * t); R = 830 - 90 * t; y = -640 + 760 * t ** 1.1; y = y if t < 0.8 else y; pts.append(P(math.cos(a) * R, y, math.sin(a) * R)); rad.append(24 + 74 * min(1, t * 2.2))
    keep = [g for g in range(64) if not (pts[g][2] < -560 and -400 < pts[g][1] < 400)]; 
    K = []
    for g in range(64):
        if g in keep: K.append(g)
        elif len(K) > 3: tube(w, [pts[k] for k in K], [rad[k] for k in K], SNAKE, PS, 9, 62, lambda t, k: W.BLUE if k % 7 == 0 else DRAWER if k % 7 in (3, 4) else SNAKE, th=15); K = []
        else: K = []
    if len(K) > 3: tube(w, [pts[k] for k in K], [rad[k] for k in K], SNAKE, PS, 9, 62, lambda t, k: W.BLUE if k % 7 == 0 else DRAWER if k % 7 in (3, 4) else SNAKE, th=15)
    hb = [P(-640, 120, 420), P(-680, 420, 200), P(-560, 640, -40), P(-330, 760, -200), P(-60, 720, -300)]; tube(w, hb, [98, 100, 98, 94, 104], SNAKE, PS, 10, 64, lambda t, k: W.BLUE if k % 6 == 0 else DRAWER if k % 6 == 3 else SNAKE, th=15)
    hc = P(130, 650, -340); [fill(w, hc + v * P(210, 92, 150) + UP * 30, W.unit(v / P(210, 92, 150)), W.tangent_pair(W.unit(v / P(210, 92, 150)))[0], (52, 15, 52), W.BLUE if i % 11 == 0 else SNAKE, "that is his head and his mouth is as wide as a door", 446, 1130) for (i, v) in enumerate(W.fibonacci(130)) if v[1] > -0.25]; [fill(w, hc + P(60 * u - 40, -120 - 24 * (u + 1), 120 * e), W.unit(P(-0.2, -1, 0.3 * e)), X, (60, 15, 57), SNAKE, "that is his head and his mouth is as wide as a door", 446, 1130) for u in range(-1, 4) for e in (-0.6, 0, 0.6)]
    for e in (-1, 1): [fill(w, hc + P(150 + 8 * g, -44 - 46 * g, 74 * e), X, W.unit(P(0.17, -1, 0)), (30 - 7 * g, 30 - 7 * g, 44), W.BLUE, "and those are his teeth and it goes plip", 446, 1130) for g in range(3)]; ball(hc + P(60, 110, 104 * e), P(32, 32, 32), JAR, "that is his head and his mouth is as wide as a door", 19, 12, None, None)
    PJ = "that is the jar and it has got a cloth on the top"
    for r in range(12):
        y = -500 + 80 * r; R = 560 if r < 10 else 530; n = int(math.tau * R / 96)
        for i in range(n):
            a = math.tau * (i + 0.5 * (r % 2)) / n; q = P(math.cos(a) * R, y, math.sin(a) * R)
            if (math.sin(a) < -0.5 and -330 < y < 330) or np.linalg.norm(q) < 505: continue
            fill(w, q, P(math.cos(a), 0, math.sin(a)), UP, (math.tau * R / n * 0.92, 13, 75), W.BLUE if r in (0, 10) or (i + r) % 8 == 0 else JAR, PJ, 446, 1130)
    # that is him, those are the drawers and it is one each like socks, that is the horse and he does not mind
    PM = "that is him and he said it was his own fault"; c = P(-190, FY + 10, -760); f = W.unit(P(0.7, 0, -0.7)); man(w, c, UP, f, DRAWER, 1.85, ((0.9, 2.0), (0.9, 1.3)), 0.0, part=PM); hd(c + UP * 362, 52, f, W.BLUE, JAR, PM, False); tube(w, [c + f * 130 + UP * 250 + np.cross(UP, f) * (40 * math.sin(0.9 * g)) - UP * 32 * g + f * 12 * g for g in range(8)], [20] * 8, SNAKE, "and that is the one he is doing now", 5, 32, lambda t, k: W.BLUE if k % 4 == 0 else SNAKE, th=11)
    PD = "those are the drawers and there is one in each"
    for i in range(9):
        a = math.radians(18 + 144 * i / 8); b0 = P(math.cos(a), 0, math.sin(a)); s_ = P(-math.sin(a), 0, math.cos(a)); [(fill(w, b0 * (840 - 60 * ((i * 3 + r) % 7 == 0)) + UP * (FY + 48 + 86 * r), b0, s_, (80, 60, 190), W.BLUE if (i * 3 + r) % 7 == 0 else DRAWER if (i + r) % 2 else JAR, PD, 446, 1130), fill(w, b0 * (800 - 60 * ((i * 3 + r) % 7 == 0)) + UP * (FY + 48 + 86 * r), b0, s_, (18, 14, 50), SNAKE, PD, 446, 1130)) for r in range(5)]
    horse(P(430, FY + 8, -560), W.unit(P(-0.8, 0, -0.55)), JAR, 1.75, DRAWER, "that is the horse and he does not mind", 0.4, 0.8)

    floors.lay(w, "herringbone", FY - 6, "that is the floor and you have to look where you put your feet", DRAWER, SNAKE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is him and he said it was his own fault", "and that is the one he is doing now", "that is his head and his mouth is as wide as a door", "and those are his teeth and it goes plip", "that is the horse and he does not mind")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "snake": eye([-60, 160, -1950], [0, 60, 0], 92),
    "him": eye([0, -350, -1980], [0, -600, -700], 48),
    "over": eye([950, 1050, -1350], [0, 60, 0], 78),
}
PARTS = {"nucleus": "Flasks", "membrane": "Cartwheels", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Banana", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Artichoke", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Pineapple", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Peafowl", "Time", 4), ("Aphrodita", "Mass", 4), ("Caprella", "Charge", 4), ("Pteridophora", "Space", 4), ("Quetzal", "Mass", 4))]
HIVES = []
