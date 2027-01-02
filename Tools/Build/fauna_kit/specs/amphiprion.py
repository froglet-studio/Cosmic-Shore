"""The Amphiprion: a clownfish, three white bars and an unreasonable amount of courage.

THE REAL ANIMAL (Amphiprion ocellaris): it lives in the arms of an anemone that would kill any other fish its size, wearing a coat of slime that the anemone takes for its own. It never goes far. The largest in the house is the mother and the next is the father, and if she is lost he becomes her. It will bite a diver a thousand times its weight for looking in.
THE HYPERSEA'S: N = 2. In one plane, a stout egg of a body crossed by three broad bars, the middle one bulging forward, a round-cornered fin in two humps above and below, and a round paddle of a tail with a dark rim. In the other, two round side fins far too large for it, with which it wobbles.

PRISMS: 3 on each edge of the body (6) + 1 on each fin (2) + 1 on each half of the tail (2) + 1 sting = 11.
MOTION (science): it wobbles. It has never swum in a straight line and is not going to begin now.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 110.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -26.0], [0, 0, -66.0], [0, 0, -LONG]], girth=(2.2, 0.9), design="core", step=2.8)

FAN = {"dir": [1, 0, 0], "amp": 6.0, "waves": 0.3, "pow": 1.4}
ROW = {"dir": [0, 0, 1], "amp": 8.0, "waves": 0.2, "pow": 1.1}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 26.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 26.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane
    side = rib(f"Side{k}", None, [P(1.8, 24.4), P(1.6, 38.0), P(0.8, 50.0), P(10.0, 46.0), P(20.0, 32.0), P(26.0, 12.0), P(24.0, -10.0), P(15.0, -30.0), P(8.0, -42.0), P(8.0, -50.0)], (3.0, 2.2), 3.4)          # a stout egg
    limbs.append(side)
    prisms += K.plates(side, (0.50, 0.62, 0.74), (0.5, 2.1, 4.8))
    limbs.append(rib(f"Lamp{k}", f"Side{k}", [K.along(side, 0.27)[0]] + [P(*q) for q in loop(8.4, 39.0, 2.6, 2.6, 10)], (1.9, 1.9), 1.5))
    bars = []
    for j, (t, r1, z1, z2) in enumerate(((0.42, 10.0, 30.0, 29.0), (0.50, 10.0, 21.0, 20.0), (0.63, 11.0, 7.0, 11.0), (0.735, 11.0, -9.0, -8.0), (0.895, 5.0, -34.0, -34.0), (0.965, 5.0, -43.0, -43.0))):          # three bars, each with two edges
        bar = rib(f"Bar{k}_{j}", f"Side{k}", [K.along(side, t)[0], P(r1, z1), P(0.8, z2)], (2.2, 2.2), 5.0)
        limbs.append(bar); bars.append(bar)
    membranes += [K.web(bars[0], bars[1], 2), K.web(bars[2], bars[3], 2), K.web(bars[4], bars[5], 2)]
    hump = rib(f"Hump{k}", f"Side{k}", [K.along(side, 0.55)[0], P(37.0, 9.0), P(38.0, -4.0), P(31.0, -13.0), P(40.0, -20.0), P(39.0, -33.0), P(27.0, -38.0), K.along(side, 0.88)[0]], (2.4, 1.4), 4.0, sway=FAN)          # two humps of fin
    limbs.append(hump)
    prisms += K.plates(hump, (0.62,), (0.5, 1.8, 4.4))
    fan = rib(f"Fan{k}", f"Side{k}", [K.along(side, 0.985)[0], P(20.0, -58.0), P(25.0, -72.0), P(18.0, -84.0), P(1.0, -88.0)], (2.6, 1.6), 3.8, sway=FAN)          # a round paddle
    rim = rib(f"Rim{k}", f"Side{k}", [K.along(side, 0.985)[0], P(14.0, -60.0), P(18.0, -71.0), P(12.0, -79.0), P(1.0, -82.0)], (1.6, 1.2), 4.4, sway=FAN)
    limbs += [fan, rim]
    membranes.append(K.web(fan, rim, 2))
    prisms += K.plates(fan, (0.46,), (0.5, 1.8, 4.4))
    flank = rib(f"Case{k}", None, [Q(1.8, 24.4), Q(11.0, 16.0), Q(12.0, -4.0), Q(6.0, -30.0), Q(1.6, -50.0)], (2.0, 1.4), 5.0)
    limbs.append(flank)
    oar = rib(f"Oar{k}", f"Case{k}", [K.along(flank, 0.24)[0], Q(22.0, 22.0), Q(33.0, 16.0), Q(35.0, 2.0), Q(26.0, -7.0), K.along(flank, 0.46)[0]], (2.0, 1.2), 4.4, sway=ROW)          # a side fin too large for it
    limbs.append(oar)
    root = rib(f"Root{k}", f"Case{k}", [K.along(flank, x)[0] for x in (0.25, 0.32, 0.39, 0.455)], (0.9, 0.9), 6.0)
    limbs.append(root)
    membranes.append(K.web(oar, root, 2))
prisms.append(K.sting(tail, -LONG - 25.6, 5.0))
SKIN = ["Lamp{k}", "Case{k}", "Oar{k}", "Rim{k}"] + [f"Bar{{k}}_{j}" for j in range(6)]

K.stout_all(["Side#", "Case#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "it wobbled past. You did not see it leave.", grow=[("stream", "Fan{k}", 0.7, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "for looking in.", grow=[("blade", "Hump{k}", 0.6, (1.0, 0.0, -0.3), 8.0)], thorns=["Hump{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "three bars. Count them.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "it never goes far. Far comes to it.", grow=[("thread", "Hump{k}", 0.6, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Amphiprion",
    "premise": "Three white bars and an unreasonable amount of courage.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 27.0,
    "sway_hz": 1.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ocellaris clownfish (Amphiprion ocellaris)", "kept": ["a stout egg of a body crossed by three broad bars", "a round-cornered fin in two humps and a round tail with a rim", "large round side fins that wobble it along"],
              "changed": ["humps above and below alike", "a sting behind the paddle of the tail"], "vessel": "no hull wobbles on purpose"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "Wobble. Wobble. Bite the diver."},
}
