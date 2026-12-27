"""The Angelfish: a thin diamond stood on edge, one long sail trailing from the top, the same from below, and dark bars from sail to sail.

THE REAL ANIMAL (Pterophyllum scalare): it slides between stems of weed, tilts, stops, and is a stem of weed itself.
THE HYPERSEA'S: N = 2, seen from the side; the sail above and the sail below are already alike.

PRISMS: 2 on the front of the sail, 1 on its trailing edge, 1 on the tail = 4 a side, + 1 sting = 9.
MOTION (science): the body still, the sails streaming late, a flick of the tail now and then.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 26.0
FORE = {"dir": [0, 0, 1], "amp": 1.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 1.6, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


SAIL = {"dir": [1, 0, 0], "amp": 6.0, "waves": 0.6, "pow": 1.6}

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -9.0], [0, 0, -17.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 7.0], [0, 0, -LONG - 14.0]], girth=(0.6, 0.2), design="spar", step=2.0, sway=SAIL)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    side = rib(f"Side{k}", None, [P(0.3, -1.8), P(0.3, 7.6), P(2.4, 5.4), P(5.6, 1.4), P(10.6, -5.0), P(12.6, -10.4), P(9.6, -17.0), P(4.6, -22.6), P(2.4, -LONG)], (1.1, 0.9), 2.0)
    lead = rib(f"Lead{k}", f"Side{k}", [K.along(side, 0.545)[0], P(15.6, -10.0), P(22.0, -16.4), P(29.0, -25.0), P(35.0, -37.0), P(38.0, -50.0)], (1.4, 0.4), 2.4, sway=SAIL)
    hem = rib(f"Hem{k}", f"Side{k}", [K.along(side, 0.80)[0], P(10.6, -21.0), P(16.6, -24.6), P(24.0, -29.6), P(31.0, -38.4), P(36.8, -49.4)], (0.8, 0.4), 2.4, sway=SAIL)
    limbs += [side, lead, hem]
    membranes.append(K.web(lead, hem, 6))
    ring = rib(f"Lamp{k}", f"Side{k}", [K.along(side, 0.01)[0], P(0.5, 3.0), P(2.2, 2.0), P(2.9, 0.0), P(2.2, -2.0), P(0.5, -3.0)], (1.4, 1.4), 1.0)          # the crystal is its eye
    limbs.append(ring)
    for j, (z0, r0, slant) in enumerate(((-5.4, 9.8, 0.6), (-12.4, 11.0, -0.4), (-20.0, 6.0, -0.6))):          # bars, two edges each and skin between
        for e in (0, 1):
            z = z0 - 2.0 * e
            limbs.append(rib(f"Bar{k}_{j}_{e}", "Core", [P(0.4, z), P(0.5 * r0, z + 0.5 * slant), P(r0 * (0.95 if e == 0 else 0.97), z + slant)], (1.1, 1.0), 2.0))
        membranes.append(K.web(f"Bar{k}_{j}_0", f"Bar{k}_{j}_1", 4))
    feeler = K.grown(f"Feeler{k}", f"Side{k}", [K.along(side, 0.44)[0], P(10.6, -9.0) if False else P(8.4, -6.0), P(5.4, -13.0), P(5.6, -24.0), P(8.4, -34.0)], girth=(0.7, 0.15), design="whip", step=2.4, sway=SAIL)
    fan = rib(f"Fan{k}", "Core", [P(0.5, -LONG + 1.6), P(3.4, -LONG - 2.0), P(7.4, -LONG - 10.0), P(9.6, -LONG - 17.4), P(5.0, -LONG - 14.0), P(0.3, -LONG - 13.0)], (1.0, 0.6), 2.0, sway=SAIL)
    limbs += [feeler, fan]
    prisms += K.plates(lead, (0.28, 0.54), (0.5, 1.6, 3.6)) + K.plates(hem, (0.44,), (0.5, 1.5, 3.4)) + K.plates(fan, (0.34,), (0.5, 1.5, 3.2))
membranes += [K.web("Side0", "Side1", 5), K.web("Fan0", "Fan1", 4)]
prisms.append(K.sting(tail, -LONG - 14.6, 4.0))
SKIN = ["Side{k}", "Hem{k}", "Lamp{k}", "Fan{k}", "Feeler{k}"] + [f"Bar{{k}}_{j}_{e}" for j in range(3) for e in (0, 1)]
FORMS = {
    "Time": K.form(limbs, N, "one flick, and it is behind the next stem.", grow=[("stream", "Fan{k}", 0.60, (0.5, 0.0, -1.0), 20.0)]),
    "Charge": K.form(limbs, N, "that patch of weed is taken.", grow=[("blade", "Hem{k}", 0.40, (0.2, 0.0, -1.0), 8.0)], thorns=["Lead{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "wide as a door, and about as thick.", grow=[("prop", "Side{k}", 0.62, (1.0, 0.0, -0.4), 6.0)]),
    "Space": K.form(limbs, N, "two long threads, going up and down for ever.", grow=[("thread", "Lead{k}", 0.97, (1.0, 0.0, -0.4), 26.0)]),
}


SPEC = {
    "species": "Angelfish",
    "premise": "A thin diamond stood on edge, one long sail above and the same below, and dark bars from sail to sail.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 7.8,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Freshwater angelfish (Pterophyllum scalare)", "kept": ["the diamond", "the two long sails", "dark bars", "thread feelers"],
              "changed": ["no up: it already had none", "a sting in the tail"], "vessel": "no hull stands on edge"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 16.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "Poised: it glides, tilts, stops dead, and slips sideways through a gap you did not see."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
