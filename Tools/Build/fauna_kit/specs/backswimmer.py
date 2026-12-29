"""The Backswimmer: a keeled boat of a body, two great round lamps, and one pair of long fringed oars held straight out to the sides.

THE REAL ANIMAL (Notonecta glauca): it rows upside down under the skin of a pond, hanging from it like a bat, and feels for what has fallen in.
THE HYPERSEA'S: N = 2, seen from above, which it would call below.

PRISMS: 4 down the boat a side, + 1 sting = 9.
MOTION (science): one long pull of both oars, then a glide.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 30.0
FORE = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -20.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

PULL = {"dir": [0, 0, 1], "amp": 9.0, "waves": 0.2, "pow": 1.3}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 3.0], [0, 0, -LONG - 6.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = rib(f"Face{k}", None, [P(0.3, -1.8), P(0.3, 3.6), P(3.2, 3.2), P(5.8, 1.2), P(6.6, -1.6), P(5.6, -3.4), P(0.4, -3.4)], (1.3, 1.0), 1.4)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.60)[0], P(4.0, 1.8), P(3.2, 0.0), P(3.8, -2.2), P(5.6, -2.6)], (1.3, 1.3), 1.0)
    limbs += [face, lamp]
    neck = rib(f"Neck{k}", "Core", [P(0.4, -4.0), P(5.2, -3.8), P(6.8, -6.0), P(7.2, -9.4), P(0.4, -9.8)], (1.3, 1.0), 1.6)
    boat = rib(f"Boat{k}", "Core", [P(0.4, -10.4), P(7.2, -10.0), P(8.0, -14.0), P(7.4, -20.0), P(5.6, -26.0), P(3.0, -31.0), P(0.4, -33.0)], (1.4, 1.1), 1.8)
    fold = rib(f"Fold{k}", f"Boat{k}", [K.along(boat, 0.16)[0], P(4.4, -14.0), P(2.0, -18.0), P(0.5, -20.6)], (1.0, 0.8), 1.8)
    seam = rib(f"Seam{k}", f"Boat{k}", [K.along(boat, 0.50)[0], P(4.6, -21.4), P(2.2, -25.4), P(1.0, -30.0)], (0.9, 0.7), 1.8)
    limbs += [neck, boat, fold, seam]
    limbs += K.leg(f"Fore{k}", neck, 0.50, [(9.6, -4.4), (11.6, -0.6)], a, wide=0.9, sway=FORE)
    limbs += K.leg(f"Mid{k}", neck, 0.66, [(11.0, -8.6), (14.0, -5.4)], a, wide=0.9, sway=HIND)
    oar = rib(f"Oar{k}", f"Boat{k}", [K.along(boat, 0.32)[0], P(12.4, -11.4), P(18.0, -9.0), P(25.0, -9.6), P(33.0, -12.6), P(32.4, -13.6), P(25.0, -11.6), P(18.0, -11.2), P(12.4, -14.0), P(8.0, -15.6)], (1.3, 0.9), 1.8, sway=PULL)
    limbs.append(oar)
    fringe = [K.along(oar, 0.56)[0]]
    for j in range(13):          # the fringe: one bent wire that combs the water behind the oar
        r = 32.0 - 1.15 * j
        z = K.rz(min((K.along(oar, 0.55 + s / 200)[0] for s in range(60)), key=lambda p, r=r: abs(K.rz(p)[0] - r)))[1]
        fringe += [P(r, z), P(r + 0.5, z - 4.2), P(r - 0.45, z - 0.2)]
    limbs.append(rib(f"Fringe{k}", f"Oar{k}", fringe, (0.5, 0.3), 2.0, sway=PULL))
    prisms += K.plates(boat, (0.26, 0.42, 0.58, 0.74), (0.5, 1.6, 3.4))
membranes += [K.web("Face0", "Face1", 3), K.web("Neck0", "Neck1", 3), K.web("Boat0", "Boat1", 4)]
prisms.append(K.sting(tail, -LONG - 7.0, 4.6))
SKIN = ["Face{k}", "Lamp{k}", "Neck{k}", "Boat{k}", "Fold{k}", "Seam{k}", "Oar{k}", "Fringe{k}"]
FORMS = {
    "Time": K.form(limbs, N, "one pull, and it has crossed the pond.", grow=[("stream", "Boat{k}", 0.7, (0.5, 0.0, -1.0), 22.0)]),
    "Charge": K.form(limbs, N, "hold it, and it will teach you not to.", grow=[("blade", "Boat{k}", 0.45, (1.0, 0.0, -0.3), 7.0)], thorns=["Mid{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a silver skin of air held under it, enough for the winter.", grow=[("prop", "Boat{k}", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "hung from the top of the water, listening to it.", grow=[("thread", "Fore{k}", 0.4, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Backswimmer",
    "premise": "A keeled boat of a body, two great round lamps, and one pair of long fringed oars held straight out to the sides.",
    "role": "predator",
    "symmetry": N,
    "lead": 8.8,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Common backswimmer (Notonecta glauca)", "kept": ["the long fringed oars", "the keeled boat", "the great round lamps"],
              "changed": ["no up at all: the real one has already given it away", "a sting at the stern"], "vessel": "no hull rows"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 30.0, "mouth_reach": 16.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "One long pull and a long glide, and then the next one."},
}
