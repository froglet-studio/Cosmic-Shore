"""The Otter: a long sleek body that never narrows, webbed feet, and a tail as thick as a limb that tapers to a point.

THE REAL ANIMAL (Lutra lutra): flat broad face with a wide pad of whiskers, tiny lobes, a neck as wide as the head, a tube of a body, short limbs with webs, and a thick tapering tail it steers with.
THE HYPERSEA'S: N = 2, seen from above, stretched out in a glide.

PRISMS: 3 on the flank, 1 on the fore limb, 1 on the hind limb, 1 on the tail = 6 a side, + 1 sting = 13.
MOTION (science): the limbs scull in turn and the tail follows in one long wave.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 40.0
FORE = {"dir": [0, 0, 1], "amp": 3.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -14.0], [0, 0, -28.0], [0, 0, -LONG]], girth=(1.7, 0.9), design="core", step=2.8)

tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 28.0], [0, 0, -LONG - 40.0]], girth=(0.9, 0.2), design="spar", step=3.0, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    side = rib(f"Side{k}", None, [P(0.3, -1.8), P(0.3, 7.6), P(3.4, 7.2), P(5.8, 4.4), P(6.4, 0.0), P(5.8, -5.0), P(6.4, -12.0), P(7.4, -21.0), P(7.8, -30.0), P(6.4, -37.0), P(4.6, -LONG)], (1.4, 1.0), 2.2)
    lobe = rib(f"Lobe{k}", f"Side{k}", [K.along(side, 0.30)[0], P(7.8, -0.6), P(8.0, -2.4), P(6.4, -3.6)], (0.9, 0.9), 1.0)
    pad = rib(f"Pad{k}", f"Side{k}", [K.along(side, 0.16)[0], P(1.8, 8.8), P(3.6, 7.4), P(3.8, 5.2), P(1.6, 4.4), P(0.3, 5.4)], (0.8, 0.8), 1.0)
    lamp = rib(f"Lamp{k}", f"Side{k}", [K.along(side, 0.245)[0]] + [P(*q) for q in loop(3.9, 3.0, 0.8, 0.7, 7)], (0.9, 0.9), 0.7)
    limbs += [side, lobe, pad, lamp]
    for j, (r, z) in enumerate(((10.6, 8.6), (11.6, 6.0), (11.0, 3.4))):
        limbs.append(K.grown(f"Hair{k}_{j}", f"Pad{k}", [K.along(pad, 0.42 + 0.06 * j)[0], P(7.0, 0.5 * (z + 6.4)), P(r, z)], girth=(0.4, 0.1), design="spar", section=2, step=2.4))
    fore = K.pawed(f"Fore{k}", side, (0.44, 0.50), [(12.0, -9.6), (15.0, -5.0), (16.0, -1.0)], a, widths=(1.8, 1.4, 2.8), claws=4, step=2.4, reach=1.6, sway=FORE)
    hind = K.pawed(f"Hind{k}", side, (0.80, 0.88), [(14.0, -37.0), (17.4, -43.0), (18.6, -49.0)], a, widths=(2.4, 1.6, 3.6), claws=4, step=2.4, reach=1.8, sway=HIND)
    limbs += fore + hind
    rudder = rib(f"Rudder{k}", "Core", [P(0.5, -LONG + 1.0), P(4.6, -LONG - 1.0), P(4.4, -LONG - 9.0), P(3.4, -LONG - 20.0), P(1.8, -LONG - 32.0), P(0.3, -LONG - 41.0)], (1.4, 0.6), 2.6, sway=SWING)
    limbs.append(rudder)
    prisms += K.plates(side, (0.56, 0.70, 0.84), (0.6, 1.8, 3.8)) + K.plates(fore[0], (0.20,), (0.5, 1.4, 3.0)) + K.plates(hind[0], (0.20,), (0.5, 1.5, 3.2)) + K.plates(rudder, (0.40,), (0.5, 1.5, 3.4))
membranes += [K.web("Side0", "Side1", 5), K.web("Rudder0", "Rudder1", 4)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Hind{k}",):
        K.fill(outline, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 41.0, 5.0))
SKIN = ["Side{k}", "Lobe{k}", "Pad{k}", "Lamp{k}", "Hind{k}", "Rudder{k}"]
FORMS = {
    "Time": K.form(limbs, N, "down the slide again: water off both flanks.", grow=[("stream", "Side{k}", 0.86, (0.8, 0.0, -1.0), 26.0)]),
    "Charge": K.form(limbs, N, "nobody takes this fish: hooks on the hands.", grow=[("blade", "Rudder{k}", 0.40, (1.0, 0.0, -0.4), 9.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the old one of the bank, braced and low.", grow=[("prop", "Side{k}", 0.66, (1.0, 0.0, -0.3), 7.0)]),
    "Space": K.form(limbs, N, "nine rivers in one night: threads off its tail.", grow=[("thread", "Rudder{k}", 0.60, (0.5, 0.0, -1.0), 28.0)]),
}


SPEC = {
    "species": "Otter",
    "premise": "A long sleek body as wide at the front as in the middle, webbed feet, and a thick tail that tapers to a point.",
    "role": "predator",
    "symmetry": N,
    "lead": 8.9,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "European otter (Lutra lutra)", "kept": ["the tube of a body", "the whisker pad", "webbed feet", "the thick tapering tail"],
              "changed": ["no up: two faces the same", "a sting at the end of the tail"], "vessel": "no hull is a stretched animal with a rudder"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 38.0, "mouth_reach": 16.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "Sleek and playful: long glides, quick rolls out of a turn."},
}
