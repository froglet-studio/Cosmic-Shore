"""The Zanclus: a Moorish idol, a plate on edge with a drinking straw for a mouth and one long ribbon it did not need.

THE REAL ANIMAL (Zanclus cornutus): it is flat as a plate and as tall as it is long, barred in black, white and yellow, with a thin tube of a mouth for picking sponges out of cracks. One ray of the fin on its back runs out into a white sickle that can be longer than the fish. It is the last of its whole family. It does badly in a tank: it will simply stop eating.
THE HYPERSEA'S: N = 2. In one plane, a round plate with a long thin snout, two broad bars right across it, a tall swept fin above and another below, each drawn out into one long curling ribbon, and a short straight tail. In the other, how thin a plate is, and two small side fins.

PRISMS: 2 on each edge of the plate (4) + 1 up each tall fin (2) + 2 along each ribbon (4) + 1 sting = 11.
MOTION (science): the side fins row, the plate glides, and the ribbon follows in its own time.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 148.0
FORE = {"dir": [0, 0, 1], "amp": 3.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.2, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -28.0], [0, 0, -90.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

TRAIL = {"dir": [1, 0, 0], "amp": 10.0, "waves": 0.8, "pow": 1.6}
ROW = {"dir": [0, 0, 1], "amp": 6.0, "waves": 0.2, "pow": 1.2}
FAN = {"dir": [1, 0, 0], "amp": 4.0, "waves": 0.2, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 26.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 34.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: how thin a plate is
    side = rib(f"Side{k}", None, [P(1.8, 32.4), P(9.0, 36.0), P(15.0, 30.0), P(28.0, 20.0), P(36.0, 4.0), P(34.0, -14.0), P(23.0, -30.0), P(9.0, -41.0), P(6.0, -50.0)], (2.8, 1.8), 3.4)          # the plate
    limbs.append(side)
    prisms += K.plates(side, (0.50, 0.80), (0.5, 2.0, 4.8))
    snout = rib(f"Snout{k}", None, [P(1.8, 32.4), P(9.0, 38.0), P(5.0, 48.0), P(3.0, 60.0), P(2.6, 72.0), P(0.5, 74.0)], (2.2, 1.6), 3.0)          # the straw
    limbs.append(snout)
    limbs.append(rib(f"Lamp{k}", f"Side{k}", [K.along(side, 0.13)[0]] + [P(*q) for q in loop(9.4, 27.0, 2.6, 2.6, 10)], (1.7, 1.7), 1.4))
    bars = []
    for j, (t, r, z) in enumerate(((0.32, 1.6, 12.0), (0.46, 1.6, 2.0), (0.72, 1.6, -22.0), (0.82, 1.6, -31.0))):          # two broad bars, each an edge and an edge
        bar = rib(f"Bar{k}_{j}", f"Side{k}", [K.along(side, t)[0], P(r, z)], (2.4, 2.4), 5.0)
        limbs.append(bar); bars.append(bar)
    membranes += [K.web(bars[0], bars[1], 2), K.web(bars[2], bars[3], 2)]
    mast = rib(f"Mast{k}", f"Side{k}", [K.along(side, 0.46)[0], P(50.0, -2.0), P(66.0, -12.0), P(80.0, -30.0)], (2.6, 1.2), 3.6, sway=FAN)          # the tall fin's front edge
    limbs.append(mast)
    prisms += K.plates(mast, (0.42,), (0.5, 1.8, 4.4))
    hem = rib(f"Hem{k}", f"Side{k}", [K.along(side, 0.82)[0], P(33.0, -42.0), P(50.0, -40.0), P(80.0, -30.0)], (1.6, 0.9), 4.4, sway=FAN)          # its hollow back edge
    limbs.append(hem)
    membranes.append(K.web(mast, hem, 2))
    line = rib(f"Train{k}", f"Mast{k}", [K.along(mast, 0.985)[0], P(90.0, -54.0), P(90.0, -86.0), P(76.0, -116.0), P(54.0, -136.0)], (1.8, 0.3), 5.0, sway=TRAIL)          # the ribbon: a sickle
    limbs.append(line)
    prisms += K.plates(line, (0.18, 0.42), (0.5, 1.6, 4.0))
    fan = [rib(f"Fan{k}_{j}", f"Side{k}", [K.along(side, 0.985)[0], P(r, z)], (2.0, 0.8), 3.6, sway=FAN) for j, (r, z) in enumerate(((17.0, -72.0), (6.0, -69.0)))]
    limbs += fan
    membranes.append(K.web(fan[0], fan[1], 2))
    flank = rib(f"Case{k}", None, [Q(1.8, 32.4), Q(6.0, 22.0), Q(7.0, 0.0), Q(4.6, -26.0), Q(1.6, -50.0)], (1.8, 1.3), 5.0)
    limbs.append(flank)
    oar = [rib(f"Oar{k}_{i}", f"Case{k}", [K.along(flank, 0.26 + 0.06 * i)[0], Q(r, z)], (1.6, 0.7), 3.6, sway=ROW) for i, (r, z) in enumerate(((23.0, 6.0), (20.0, -8.0)))]
    limbs += oar
    membranes.append(K.web(oar[0], oar[1], 2))
membranes += [K.web("Fan0_1", "Fan1_1", 2)]
prisms.append(K.sting(tail, -LONG - 25.6, 5.0))
SKIN = ["Case{k}", "Lamp{k}", "Oar{k}_0", "Oar{k}_1"] + [f"Bar{{k}}_{j}" for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "the plate has gone. The ribbon is just leaving.", grow=[("stream", "Train{k}", 0.95, (0.5, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "a straw is enough, if you know which crack.", grow=[("blade", "Mast{k}", 0.7, (1.0, 0.0, -0.3), 8.0)], thorns=["Hem{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "last of its family, and dressed for it.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "one ribbon it did not need, longer than all of it.", grow=[("thread", "Train{k}", 0.95, (1.0, 0.0, 0.3), 34.0)]),
}


SPEC = {
    "species": "Zanclus",
    "premise": "A plate on edge, a straw for a mouth, and one long ribbon it did not need.",
    "role": "predator",
    "symmetry": N,
    "lead": 43.0,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Moorish idol (Zanclus cornutus)", "kept": ["a round flat plate of a body with a thin tube of a mouth", "two broad bars across it", "a tall swept fin drawn out into one long sickle of a ribbon"],
              "changed": ["the ribbon runs from both edges, because there is no up", "a sting behind the tail"], "vessel": "no hull trails a ribbon it did not need"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 18.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Row. Glide. Let the ribbon catch up."},
}
