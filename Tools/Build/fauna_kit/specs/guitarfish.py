"""The Guitarfish: half ray, half shark. A clear pointed shovel of a snout, a flat heart of a disc, and then, where a ray would have a whip, the whole back half of a shark.

THE REAL ANIMAL (Rhinobatos): it lies under a skin of sand with its two lamps out, and swims with its tail and not its wings.
THE HYPERSEA'S: N = 2, seen from above. The Ray flies on its disc and trails a whip; this is a disc on a long finned body.

PRISMS: 2 on the disc, 1 on the flank and 1 on the tail fin a side, + 1 sting = 9.
MOTION (science): the disc is held still; the tail swings from the hips in a slow wave.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 66.0
FORE = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -24.0], [0, 0, -46.0], [0, 0, -LONG]], girth=(1.7, 0.9), design="core", step=2.8)

BEND = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.6, "pow": 1.8}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 6.0], [0, 0, -LONG - 12.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    disc = rib(f"Disc{k}", None, [P(0.3, -2.0), P(0.3, 17.6), P(1.6, 15.6), P(4.6, 7.0), P(8.6, -2.0), P(13.6, -11.0), P(17.0, -18.4), P(16.8, -23.4), P(13.0, -27.6), P(7.2, -29.6), P(5.0, -27.4)], (1.6, 1.2), 2.0)
    beam = rib(f"Beam{k}", f"Disc{k}", [K.along(disc, 0.33)[0], P(1.3, 8.0), P(2.0, 0.6), P(3.0, -5.4)], (1.0, 0.8), 1.8)
    lamp = rib(f"Lamp{k}", f"Beam{k}", [K.along(beam, 0.92)[0]] + [P(*q) for q in loop(4.4, -7.0, 1.5, 1.8, 9)], (1.5, 1.4), 1.0)
    limbs += [disc, beam, lamp]
    for j in range(5):          # fine rays that fan through the disc
        s = 0.56 + 0.075 * j
        q = K.rz(K.along(disc, s)[0])
        limbs.append(rib(f"Ray{k}_{j}", f"Disc{k}", [K.along(disc, s)[0], P(q[0] * 0.44 + 2.6, q[1] * 0.40 - 10.0)], (0.8, 0.5), 2.6))
    side = rib(f"Side{k}", "Core", [P(0.6, -11.0), P(4.6, -13.0), P(6.0, -20.0), P(6.4, -30.0), P(5.2, -40.0), P(3.6, -52.0), P(2.2, -62.0), P(1.6, -LONG)], (1.4, 1.0), 2.4, sway=BEND)
    limbs.append(side)
    def fin(tag, s0, s1, pts, own, count):
        out = rib(f"{tag}{k}", f"Side{k}", [K.along(side, s0)[0]] + [P(*q) for q in pts] + [K.along(side, s1)[0]], (1.3, 0.8), 2.0, sway=own)
        limbs.append(out)
        for j in range(count):
            s = 0.30 + 0.40 * j / max(1, count - 1)
            limbs.append(rib(f"{tag}Ray{k}_{j}", f"Side{k}", [K.along(side, s0 + (s1 - s0) * (j + 1) / (count + 1))[0], K.along(out, s)[0]], (0.8, 0.5), 2.8, sway=own))
        return out
    fin("Vent", 0.34, 0.50, ((11.4, -31.6), (15.0, -37.0), (13.6, -41.0), (8.6, -40.4)), BEND, 3)
    fin("Sail", 0.72, 0.80, ((7.0, -58.4), (8.6, -62.6), (5.6, -61.8)), BEND, 1)
    lobe = rib(f"Sweep{k}", f"Side{k}", [K.along(side, 0.95)[0], P(5.6, -67.4), P(9.4, -72.0), P(10.6, -77.4), P(6.8, -75.4), P(3.2, -71.0), K.along(side, 1.0)[0]], (1.4, 0.9), 2.0, sway=SWING)
    limbs.append(lobe)
    prisms += K.plates(disc, (0.62, 0.76), (0.5, 1.6, 3.6)) + K.plates(side, (0.55,), (0.5, 1.5, 3.4)) + K.plates(lobe, (0.36,), (0.5, 1.4, 3.0))
membranes += [K.web("Disc0", "Disc1", 5), K.web("Side0", "Side1", 2)]
prisms.append(K.sting(tail, -LONG - 11.6, 5.2))
SKIN = ["Beam{k}", "Lamp{k}", "Vent{k}", "Sail{k}"] + [f"Ray{{k}}_{j}" for j in range(5)] + [f"VentRay{{k}}_{j}" for j in range(3)] + ["SailRay{k}_0"]
FORMS = {
    "Time": K.form(limbs, N, "one swing, and it had already left.", grow=[("stream", "Sweep{k}", 0.5, (0.5, 0.0, -1.0), 22.0)]),
    "Charge": K.form(limbs, N, "the sand moved first.", grow=[("blade", "Disc{k}", 0.55, (1.0, 0.0, -0.3), 5.0)], thorns=["Vent{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a weight on the sea bed, with two lamps.", grow=[("prop", "Disc{k}", 0.7, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "nobody could agree what it was, so it kept both halves.", grow=[("thread", "Vent{k}", 0.5, (1.0, 0.0, 0.3), 22.0)]),
}


SPEC = {
    "thin": True,
    "species": "Guitarfish",
    "premise": "A pointed shovel of a snout, a flat heart of a disc, and behind it the whole back half of a shark. It never chose.",
    "role": "predator",
    "symmetry": N,
    "lead": 17.6,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Guitarfish (Rhinobatos)", "kept": ["the pointed clear snout", "the heart-shaped disc", "a shark's tail with one small sail", "two lamps on top"],
              "changed": ["no up: two faces the same", "a sting between the lobes"], "vessel": "no hull is half and half"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 26.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 3.6, "speed_ease": 1.4, "feel": "It sits, and then it is somewhere else. A strong slow tail behind a flat still front."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
