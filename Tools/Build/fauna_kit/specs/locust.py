"""LOCUST: a swarming grazer of the HyperSea, the single flyer of a locust cloud.

THE REAL ANIMAL: a long tube, two narrow forewings over two broad fanned hindwings, and the folded hind leg (a long
lever bent back on itself in a sharp V). It moves by clattering wing-beat in a swarm, and by a sudden spring.
THE HYPERSEA'S: the tube is the core on the axis, trailing behind the crystal. With no up, the one pair of folded
levers becomes two opposite V-levers (N=2), and every pair of wings is a mirrored twin. Each side carries a narrow
leathery fore-vane and a broad hind-fan of four spokes webbed between them: the many veins are the spokes and the
dense weave. The V-lever is the signature that tells it from the Ray, the Bee and every other body.

1. A child draws: a long tube, a fan of veined panes each side, a bent V-lever.
2. It moves: a fast clattering beat, and a spring forward (the lunge).
3. Vessels: no hull is a locust.
4. No up: N=2. Both faces are identical; the folded lever appears twice, opposite, like a grasshopper seen from below
   and above at once. It still reads as a locust because the V and the fanned panes are kept whole.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -9.0], [0, 0, -18.0], [0, 0, -26.0]], girth=(1.3, 0.4), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -26.0], [0, 0, -31.0], [0, 0, -36.0]], girth=(0.3, 0.08), design="whip",
               sway={"dir": [0, 1, 0], "amp": 1.2, "waves": 0.8})
limbs, membranes, prisms = [], [], []
clatter = {"dir": [0, 1, 0], "amp": 4.5, "waves": 0.6, "pow": 1.4}
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    # the fore-vane: narrow, leathery, swept back
    fl = K.grown(f"ForeLead{k}", "Core", [P(1.2, -2.4), P(6.5, -4.0), P(12.0, -8.0), P(16.0, -12.5), P(17.5, -15.0)],
                 girth=(0.55, 0.12), design="spar", sway=clatter)
    ft = K.grown(f"ForeTrail{k}", "Core", [P(1.1, -5.6), P(6.5, -8.6), P(12.0, -11.6), P(16.0, -14.0), P(17.5, -15.0)],
                 girth=(0.3, 0.08), design="vein", sway=dict(clatter, phase=0.4))
    limbs += [fl, ft]
    membranes.append({"name": f"ForePane{k}", "a": fl["name"], "b": ft["name"], "across": 7})
    # the hind-fan: four spokes from one root, webbed between neighbours (the many veins)
    spokes = []
    for i, (r, z) in enumerate(((16.0, -16.0), (14.5, -21.0), (11.5, -25.5), (8.0, -28.5))):
        s = K.grown(f"Spoke{k}{i}", "Core", [P(1.2, -7.5), P(r * 0.35, -8.5 + (z + 7.5) * 0.25), P(r * 0.7, -8.0 + (z + 8.0) * 0.65),
                                             P(r, z)], girth=(0.32, 0.07), design="vein", step=2.2,
                    sway=dict(clatter, phase=0.7 + 0.12 * i))
        spokes.append(s)
    limbs += spokes
    for i in range(len(spokes) - 1):
        membranes.append({"name": f"HindPane{k}{i}", "a": spokes[i]["name"], "b": spokes[i + 1]["name"], "across": 5})
    # the folded lever: a thigh running out and back, a shin folded back in along it, spined. It stands in the plane
    # square to the vanes (a quarter turn round), so the V is never hidden behind a fan.
    a = a + 3.141592653589793 / 2
    P = lambda r, z, a=a: K.polar(r, a, z)
    thigh = K.grown(f"Thigh{k}", "Core", [P(1.2, -10.0), P(8.0, -13.5), P(15.0, -19.0), P(20.5, -25.0), P(23.5, -30.0)],
                    girth=(0.9, 0.35), design="spar", sway={"dir": "radial", "amp": 0.8, "waves": 0.4})
    shin = K.grown(f"Shin{k}", f"Thigh{k}", [P(23.5, -30.0), P(25.3, -24.5), P(25.9, -18.0), P(24.9, -11.5), P(23.0, -6.0)],
                   girth=(0.4, 0.12), design="spar",
                   barbs={"count": 7, "length": [1.4, 0.6], "angle": 60.0, "sides": 1, "dir": K.polar(1.0, a, 0.0), "flutter": 0.2})
    limbs += [thigh, shin]
    for tag, limb, t in (("a", thigh, 0.7), ("b", shin, 0.55), ("c", spokes[1], 0.8), ("d", fl, 0.8)):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"Plate{k}{tag}", "spindle": limb["name"], "kind": "health", "at": at, "size": [0.5, 1.4, 3.0], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -39.0],
               "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Locust",
    "premise": "A swarming grazer grown round its crystal: a long tube, narrow fore-vanes over broad many-veined fans, "
               "and two folded V-levers ready to spring. It is for the dread and wonder of a cloud that eats the sky.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 1.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Schistocerca (desert locust)", "kept": ["the long tube", "narrow forewings over fanned hindwings",
                                                              "the folded hind lever", "the clattering beat"],
              "changed": ["two identical faces: the lever appears twice, opposite", "the tube ends in a sting"],
              "vessel": "no hull is a locust"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 28.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 7.0,
                   "motion": {"kind": "pulse", "period": 1.2, "kick": 2.0, "glide": 0.7, "glide_turn": 10.0},
                   "feel": "It springs: a hard kick off the levers, then a clattering glide. Turn in the glide."},
}
