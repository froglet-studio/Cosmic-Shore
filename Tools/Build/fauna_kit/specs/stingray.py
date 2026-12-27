"""Stingray: the disc that lies under the sand, a rounded skirt that ripples, a pattern of rings and one long barbed whip.

THE REAL ANIMAL (Taeniura, the ribbontail): one almost circular disc, its edge a single ruffle running from the snout right round to the tail, a raised middle with
the two breathing holes behind the brow, two small hind lobes, and a whip longer than the disc with a barb on it.
THE HYPERSEA'S: N = 2, seen from above. Not the Ray, which is the manta with its pointed wings; this one is round.

PRISMS: 4 round each half of the ruffle (8) + 1 on each hind lobe (2) + the barb at the tip (1) = 11.
MOTION (science): the ruffle: a wave that runs round the edge from front to back, over and over.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 50.0
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -14.0], [0, 0, -32.0], [0, 0, -LONG]], girth=(1.6, 0.8), design="core", step=3.4)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 20.0], [0, 0, -LONG - 42.0], [0, 0, -LONG - 62.0]], girth=(1.0, 0.15), design="spar", step=3.6, sway={"dir": [1, 0, 0], "amp": 7.0, "waves": 0.8, "pow": 1.6})
limbs, membranes, prisms = [], [], []
MID, WIDE, DEEP = -24.0, 34.0, 27.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z)
    U = lambda r, z, h=0.10, a=a: K.lifted(r, a, z, h * r)
    hem = []
    for j in range(15):                                                                          # half the disc, its edge ruffled
        t = math.radians(-88.0 + 12.4 * j)
        r = WIDE * math.cos(t) ** 0.85 if math.cos(t) > 0.01 else 0.5
        ripple = 1.7 * (1 if j % 2 else -1) * min(1.0, r / 14.0)
        hem.append(K.lifted(max(0.5, r), a, MID - DEEP * math.sin(t), ripple))
    skirt = K.grown(f"Ruffle{k}", None, [P(0.5, 3.0)] + hem[1:], girth=(1.0, 0.7), design="rib", section=2, step=2.6, sway={"dir": [0, 1, 0], "amp": 2.6, "waves": 2.0})
    limbs.append(skirt)
    rings = []
    for q, (w, d) in enumerate(((0.70, 0.72), (0.40, 0.46))):                                    # the pattern: rings inside the ring
        pts = [P(max(0.6, WIDE * w * math.cos(math.radians(-86.0 + 28.6 * j)) ** 0.85), MID - DEEP * d * math.sin(math.radians(-86.0 + 28.6 * j))) for j in range(7)]
        rings.append(K.grown(f"Ring{k}_{q}", "Core", [P(0.6, pts[0][2])] + pts[1:-1] + [P(0.6, pts[-1][2])], girth=(0.6, 0.6), design="rib", section=2, step=3.6))
    limbs += rings
    membranes += [K.web(skirt, rings[0], 3), K.web(rings[0], rings[1], 3)]
    brow = K.grown(f"Brow{k}", "Core", [P(0.6, -4.0), P(4.0, -5.4), P(5.6, -9.0), P(3.6, -12.4), P(0.6, -13.0)], girth=(1.0, 0.8), design="rib", section=2, step=2.0)
    crown = K.grown(f"Crown{k}", "Core", [Q(0.6, -4.0), Q(5.0, -10.0), Q(5.6, -24.0), Q(0.6, -42.0)], girth=(0.8, 0.5), design="rib", section=2, step=3.2)
    lobe = K.grown(f"Lobe{k}", "Core", [P(0.6, -LONG + 2.0), P(7.0, -LONG - 1.0), P(9.6, -LONG - 7.0), P(5.0, -LONG - 9.6), P(0.8, -LONG - 5.0)], girth=(0.9, 0.5), design="rib", section=2, step=2.4)
    limbs += [brow, crown, lobe]
    prisms += K.plates(skirt, (0.32, 0.46, 0.60, 0.74), (0.5, 2.2, 4.4)) + K.plates(lobe, (0.40,), (0.5, 1.6, 3.4))
membranes += [K.web("Ring0_1", "Ring1_1", 3), K.web("Lobe0", "Lobe1", 3)]
prisms.append(K.sting(tail, -LONG - 61.6, 6.0))
FORMS = {
    "Time": K.form(limbs, N, "a ripple, and the sand settling.", grow=[("stream", "Ruffle{k}", 0.5, (1.0, 0.0, -0.6), 18.0)]),
    "Charge": K.form(limbs, N, "stepped on.", grow=[("blade", "Lobe{k}", 0.5, (1.0, 0.0, -0.6), 9.0)], thorns=["Ruffle{k}"], bare=["Ring{k}_0", "Ring{k}_1", "Lobe{k}", "Crown{k}"]),
    "Mass": K.form(limbs, N, "a floor that was not there before.", grow=[("prop", "Lobe{k}", 0.5, (1.0, 0.0, -0.4), 9.0)]),
    "Space": K.form(limbs, N, "the whole lagoon to itself.", grow=[("thread", "Ruffle{k}", 0.5, (1.0, 0.0, 0.0), 26.0)]),
}
SPEC = {
    "thin": True,
    "species": "Stingray",
    "premise": "A round disc with one long ruffle for an edge, rings within rings on its skin and a barbed whip behind. It is for the ground that suddenly lifts and glides away.",
    "role": "predator",
    "symmetry": N,
    "lead": 5.0,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Dasyatidae (stingrays), the ribbontail Taeniura lymma", "kept": ["the round disc", "the ruffle that runs round the edge", "the ringed pattern", "two small hind lobes", "the barbed whip longer than the body"],
              "changed": ["both faces are the same: no up"], "vessel": "no hull is a round disc; the Manta hull is a swept plane"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 27.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 4.0,
                   "feel": "It pours itself forward: let the ruffle run, and keep the whip behind you."},
}
