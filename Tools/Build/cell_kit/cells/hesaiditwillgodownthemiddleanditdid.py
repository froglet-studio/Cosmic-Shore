"""Ping. Ping ping ping. OPEN UP, IT IS THE POLICE.
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "hesaiditwillgodownthemiddleanditdid"
SEED = 4195
NAME = "He Pointed at Where It Was Going to Go and It Went There"
DESCRIPTION = "It was against the law to play pinball. And it was a big city, and the mayor had a big hammer, and he went in the shops and he smashed them, bash, and there was glass and there were little silver balls all down the street, and he had them put on a boat and tipped in the sea. And he had his picture taken. Because he said it was luck, and luck is naughty, it takes the dinner money off the children. And it was more than thirty years. And they hid them down in the cellar behind a curtain. And then there was a man, and he was very very good at it, and they took him to the big men with ties on, and there was a machine in the room. And he said, it is not luck. And they said, go on then. And he pulled it back and he said, it will go down the middle. And nobody breathed. And it went ping, and it went up, and round, and it came down, and it went down the middle. And they said, oh. And they let everybody play. And he said after, that he did not know how it did it. It was a bit of luck."
SUBJECT = "New York pinball ban 1942 to 1976, mayor with a sledgehammer, the called shot before the council"
ORIGIN = {
    "maker": "the ball, it knows where it is going",
    "today": "ping, ping ping, bonk, tilt, oh",
    "needs": "another go, it is five cents",
}
TABLE, POLICE, LIGHTS = W.TEAMS


def build(w):
    ball, hd = on(w, "ball", "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the machine, it is on a slope, the core is the ball, those are the bumpers, those are the flippers, and that is the glass at the top
    FY = -800; PT5 = "that is the machine and it was behind a curtain"; e2 = W.unit(P(0, 0.74, 0.67)); nn = W.unit(P(0, 0.67, -0.74)); o0 = -nn * 575
    def at(u, v, h=0): return o0 + X * u + e2 * v + nn * h
    for i in range(14):
        for j_ in range(19):
            u = (i - 6.5) * 86; v = -560 + 78 * j_; q = at(u, v)
            if np.linalg.norm(q) < 1085: d = math.hypot(u, v - 60); fill(w, q, nn, e2, (80, 16, 72), W.BLUE if 250 < d < 320 else LIGHTS if d < 130 or (abs(abs(u) - (v + 560) * 0.35) < 45 and v < 200) else TABLE, PT5, 446, 1130)
    for e in (-1, 1):
        for j_ in range(18): [fill(w, at(e * 640, -540 + 80 * j_, 40 + 74 * r), X, e2, (70, 24, 75), W.BLUE if r == 1 and j_ % 2 else POLICE, "and that is the side of it", 446, 1130) for r in range(2) if np.linalg.norm(at(e * 640, -540 + 80 * j_, 40 + 74 * r)) < 1085]
    PB = "those are the bumpers and they go ping"
    for (n_, (u, v)) in enumerate(((-330, 330), (330, 330), (0, 480), (-420, 20), (420, 20), (-230, 620), (230, 620))):
        c = at(u, v, 20); R = 92
        for r in range(3):
            for n in range(10): b = math.tau * (n + 0.5 * r) / 10; o = X * math.cos(b) + e2 * math.sin(b); RR = (56, 60, 98)[r]; q = c + o * RR + nn * (20 + 44 * r); fill(w, q, W.unit(o + nn * (0.9 if r == 2 else 0)), X * -math.sin(b) + e2 * math.cos(b), (40, 14, math.tau * RR / 10 * 0.9), W.BLUE if r == 1 else LIGHTS if n_ % 2 else POLICE, PB, 446, 1130)
        fill(w, c + nn * 126, nn, X, (84, 16, 84), W.BLUE if n_ % 2 else LIGHTS, PB, 446, 1130)
    for e in (-1, 1): [fill(w, at(e * (300 - 62 * g), -330 - 34 * g, 66), nn, W.unit(X * -e * 62 - e2 * 34), (64 - 10 * g, 40, 66), W.BLUE if g == 0 else LIGHTS, "and those are the flippers", 446, 1130) for g in range(4)]
    PG = "that is the glass at the top and it has got a lady with a feather on it"
    for i in range(13):
        for r in range(4):
            q = P((i - 6) * 92, 540 + 88 * r, 520 - 10 * r); fill(w, q, Z, UP, (86, 20, 82), W.BLUE if (i + r) % 6 == 0 else LIGHTS if r in (0, 3) or i in (0, 12) else POLICE if (i * 3 + r) % 4 else TABLE, PG, 446, 1130) if np.linalg.norm(q) < 1080 else None
    # that is the mayor and that is his hammer, those are the police, that is the man, and that is the row of men with ties on
    PM = "that is the mayor and that is his hammer"; c = P(-430, FY + 10, -640); f = W.unit(P(0.8, 0, -0.6)); man(w, c, UP, f, POLICE, 1.9, ((0.6, 2.7), (0.6, 2.6)), 0.3, part=PM); hd(c + UP * 372, 54, f, W.BLUE, POLICE, PM, False); [fill(w, c + f * (74 + 6 * g) + UP * (430 + 50 * g), f, UP, (20, 20, 46), W.BLUE, PM, 446, 1130) for g in range(3)]; [fill(w, c + f * 98 + UP * 594 + f * (g - 1) * 60, UP, f, (76, 72, 56), TABLE, PM, 446, 1130) for g in range(3)]
    PH = "that is the man and he said it will go down the middle"; c = P(110, FY + 10, -790); f = P(-0.2, 0, -0.98); man(w, c, UP, f, LIGHTS, 1.6, ((0.9, 2.4), (0.3, 0.5)), 0.0, part=PH); hd(c + UP * 313, 46, f, W.BLUE, TABLE, PH, False); [ball(c + X * 0 + P(-150 + 74 * n, 30, 40 + 12 * (n % 2)), P(27, 27, 27), W.BLUE, "and those are the balls all down the street", 18, 12, None, None) for n in range(-2, 7) if n not in (2,)]

    for i in range(20):
        a = math.radians(-24 + (204 - (-24)) * i / max(1, 20 - 1)); c = P(math.cos(a) * 730, FY + 10, math.sin(a) * 730); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (POLICE, TABLE)[i % len((POLICE, TABLE))]
        if np.linalg.norm(c) < 1150: man(w, c, UP, f, C, 1.45, ((0.3, 0.4), (0.3, 0.4)), 0.15, part="those are the men with ties on and nobody breathed"); hd(c + UP * 1.45 * 196, 27 * 1.45, W.unit(f + UP * 0.3), W.BLUE, (POLICE, TABLE)[(i + 1) % len((POLICE, TABLE))], "those are the men with ties on and nobody breathed", i % 3 == 0)

    floors.lay(w, "steps", FY - 6, "that is the floor of the big hall", LIGHTS, POLICE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the mayor and that is his hammer", "that is the man and he said it will go down the middle", "those are the bumpers and they go ping", "and those are the flippers")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "machine": eye([-60, 1000, -1700], [0, 0, 60], 86),
    "hammer": eye([-160, -330, -1980], [-140, -560, -700], 46),
    "front": eye([-60, 160, -1950], [0, 20, 0], 92),
}
PARTS = {"nucleus": "Tumblers", "membrane": "Signals", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "PassionFlower", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "BubbleCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SpiderLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Physalia", "Time", 4), ("SandDollar", "Charge", 4), ("FanWorm", "Mass", 4), ("Parthenope", "Space", 4), ("Turtle", "Time", 2))]
HIVES = []
