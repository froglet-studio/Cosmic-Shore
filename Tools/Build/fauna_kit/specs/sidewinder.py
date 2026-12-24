"""The Sidewinder: a horned viper that goes sideways. An arrowhead with two horns, a long body thrown in loops, a beaded rattle.

THE REAL ANIMAL (Crotalus cerastes): a wide flat arrow of a head with a horn over each eye, a thick patterned body, a rattle. On sand it
throws its body forward in loops that touch the ground at two places only.
THE HYPERSEA'S: N = 2 and no ground. The body rides the travel axis and the loops are its MOTION: a standing picture shows it
stretched, a moving one shows the snake. The head and the diamonds lie in the plane the loops are thrown in.

PRISMS: 8 diamonds down the body + 2 horns + 2 cheeks + 3 rattle beads + 1 sting = 16.
MOTION (science): a wave wider than the body is thick travels from neck to rattle, one and a half loops on it at once.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
LONG, WAVES, AMP = 78.0, 1.5, 11.0
LOOP = {"dir": [0, 1, 0], "amp": AMP, "waves": WAVES, "pow": 0.55}


def ride(z0, z1):
    """The same wave on a limb that spans only z0..z1 of the body: its share of the loops, begun where the body's are."""
    return {"dir": [0, 1, 0], "amp": AMP * (min(1.0, -z1 / LONG)) ** 0.55, "waves": WAVES * (z0 - z1) / LONG, "phase": 2 * math.pi * WAVES * -z0 / LONG, "pow": 0.55}


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -LONG * 0.25], [0, 0, -LONG * 0.5], [0, 0, -LONG * 0.75], [0, 0, -LONG]], girth=(1.7, 0.7), design="core", step=2.2, sway=LOOP)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 18.0]], girth=(0.7, 0.3), design="spar")
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    cheek = K.grown(f"Cheek{k}", None, [P(1.0, -2.6), P(8.4, -7.0), P(10.6, -1.6), P(7.0, 7.0), P(3.6, 13.4), P(0.2, 15.0)], girth=(0.7, 0.4), design="rib", step=1.8)
    horn = K.grown(f"Horn{k}", f"Cheek{k}", [K.along(cheek, 0.5)[0], K.lifted(11.6, a, 0.4, 3.0), K.lifted(12.8, a, -2.2, 6.4), K.lifted(13.2, a, -6.2, 10.6)], girth=(1.0, 0.1), design="spar")
    fang = K.grown(f"Tongue{k}", None, [P(0.3, 0.6), P(0.5, 9.0), P(0.5, 15.6), P(1.2, 18.2), P(3.2, 20.8)], girth=(0.3, 0.1), design="whip", sway={"dir": "radial", "amp": 0.8, "waves": 0.5})      # one forked tongue
    side = K.grown(f"Side{k}", "Core", [P(0.8, -4.0)] + [P(3.4 + 1.5 * math.sin(math.pi * (0.10 + 0.9 * t)) + (0.9 if i % 2 else -0.9), -4.0 - 72.0 * t) for i, t in enumerate([j / 14 for j in range(1, 14)])] + [P(0.9, -LONG + 0.6)],
                   girth=(0.45, 0.25), design="spar", strands=2, step=2.4, sway=ride(-2.0, -LONG))
    spine = K.keel(k, a, "Core", [(0.8, -4.0), (3.6, -10.0), (4.9, -28.0), (4.6, -46.0), (3.4, -64.0), (0.9, -LONG + 0.6)], 0.7, sway=ride(-2.0, -LONG))
    limbs += [spine, cheek, horn, fang, side]
    prisms += K.plates(horn, (0.84,), (0.6, 1.0, 3.2)) + K.plates(cheek, (0.3,), (0.6, 1.8, 3.4))
membranes += [K.web("Cheek0", "Cheek1", 6), K.web("Keel0", "Side0", 4), K.web("Side0", "Keel1", 4), K.web("Keel1", "Side1", 4), K.web("Side1", "Keel0", 4)]
prisms += K.plates(core, tuple(0.2 + 0.103 * i for i in range(8)), (0.7, 3.0, 5.2))
prisms += K.plates(tail, (0.1, 0.42, 0.74), (2.0, 2.0, 2.4))
prisms.append(K.sting(tail, -LONG - 17.8, 5.0))


FORMS = {
    "Time": K.form(limbs, N, "the thrown loop: a ribbon off each horn.",
                  grow=[("stream", "Horn{k}", 0.95, (0.9, -0.6, 0.9), 40.0)]),
    "Charge": K.form(limbs, N, "the strike: horns like scythes.",
                    grow=[("blade", "Horn{k}", 0.55, (1.0, 0.1, -0.9), 44.0, -8.0)], thorns=["Side{k}"]),
    "Mass": K.form(limbs, N, "the old snake: a cobra's braced hood.",
                  grow=[("prop", "Side{k}", 0.12, (1.0, 0.1, 0.0), 36.0, -14.0), ("prop", "Side{k}", 0.24, (1.0, 0.0, 0.0), 19.0, -10.0)]),
    "Space": K.form(limbs, N, "the empty skin: its loops hang off it in threads.",
                   grow=[("thread", "Side{k}", 0.35, (0.8, 0.0, 1.0), 42.0), ("thread", "Side{k}", 0.7, (0.8, 0.0, -1.0), 42.0)]),
}


SPEC = {
    "species": "Sidewinder",
    "premise": "A horned viper that throws itself across the sand in loops: an arrowhead with two horns, a long diamond-backed body, a "
               "beaded rattle. It is for the shape it writes behind it.",
    "role": "predator",
    "symmetry": N,
    "lead": 21.0,
    "sway_hz": 0.55,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Crotalus cerastes (the sidewinder rattlesnake)", "kept": ["the arrow head with a horn over each eye", "diamonds down the back", "loops thrown wider than its body", "the rattle"],
              "changed": ["it needs no sand: it throws its loops through the open"], "vessel": "the Serpent hull is a vessel of segments; this is one skin with a horned head"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 26.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 6.0, "feel": "Your head goes straight and your body goes everywhere. Strike when the last loop closes."},
}
