"""CICADA: a stout droning flyer of the HyperSea, the single body of a cicada swarm.

THE REAL ANIMAL: a broad blunt head with a bead of sight at each corner, a fat short ringed barrel that tapers to a point, and two pairs of clear
veined wings, the front pair far longer than the barrel. It moves in short heavy flights, droning.
THE HYPERSEA'S: N = 2, seen from above, wings half open.

PRISMS: 1 on each front wing (2) + 1 on each hind wing (2) + 2 down the barrel + 1 sting = 7.
MOTION (science): a fast shallow beat, the hind wings hooked to the front ones, so both pairs move as one.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 27.0
BEAT = {"dir": [0, 1, 0], "amp": 4.0, "waves": 0.2}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -9.0], [0, 0, -18.0], [0, 0, -LONG]], girth=(1.4, 0.7), design="core", step=2.4)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 5.0], [0, 0, -LONG - 11.0]], girth=(0.6, 0.12), design="spar", step=2.6)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z)
    U = lambda r, z, h=0.10, a=a: K.lifted(r, a, z, h * r)
    face = K.grown(f"Face{k}", None, [P(1.0, -2.4), P(5.6, -3.6), P(8.4, -1.8), P(7.0, 1.0), P(3.6, 3.4), P(0.3, 4.6)], girth=(0.8, 0.5), design="rib", section=2, step=2.0)
    bead = K.grown(f"Bead{k}", f"Face{k}", [K.along(face, 0.46)[0], P(9.6, -3.4), P(11.4, -2.0), P(11.0, 0.4), P(8.8, 0.6), P(8.0, -1.0)], girth=(0.9, 0.9), design="rib", section=2, step=1.8)
    side = K.grown(f"Side{k}", "Core", [P(0.6, -4.4), P(7.6, -5.0), P(8.2, -9.0), P(7.4, -15.0), P(5.4, -22.0), P(2.2, -28.0), P(0.6, -LONG - 3.6)], girth=(0.8, 0.5), design="rib", section=2, step=2.2)
    limbs += [face, bead, side]
    for j in range(4):                                                                           # the rings of the barrel
        z, r = -11.0 - 4.2 * j, 7.6 - 1.3 * j
        limbs.append(K.grown(f"Ring{k}_{j}", "Core", [Q(0.6, z), Q(0.62 * r, z), K.polar(0.80 * r, a + math.pi / 4, z), P(r, z - 0.6)], girth=(0.5, 0.5), design="rib", section=2, step=2.6))
    tip, htip = U(27.0, -37.0), U(18.0, -31.0)
    fore = K.grown(f"Fore{k}", "Core", [P(0.6, -5.4), U(9.0, -6.0), U(18.0, -13.0), U(25.0, -24.0), tip], girth=(1.2, 0.4), design="rib", section=2, step=2.6, sway=BEAT)
    vein = K.grown(f"Vein{k}", "Core", [P(0.6, -6.4), U(9.0, -9.6), U(16.0, -18.0), U(21.4, -28.0), U(24.6, -37.4)], girth=(0.5, 0.3), design="rib", section=2, step=3.0, sway=BEAT)
    trail = K.grown(f"Edge{k}", "Core", [P(0.6, -7.4), U(8.0, -13.0), U(13.0, -22.0), U(18.6, -32.0), tip], girth=(0.6, 0.3), design="rib", section=2, step=3.0, sway=BEAT)
    hind = K.grown(f"Hind{k}", "Core", [P(0.6, -9.0), U(7.6, -14.4), U(12.0, -21.6), htip], girth=(0.8, 0.3), design="rib", section=2, step=2.8, sway=BEAT)
    hem = K.grown(f"Hem{k}", "Core", [P(0.6, -12.0), U(6.4, -20.0), U(10.6, -28.6), htip], girth=(0.5, 0.3), design="rib", section=2, step=3.0, sway=BEAT)
    limbs += [fore, vein, trail, hind, hem]
    membranes += [K.web(fore, vein, 3), K.web(vein, trail, 3), K.web(hind, hem, 3)]
    prisms += K.plates(fore, (0.56,), (0.5, 1.9, 4.0)) + K.plates(hind, (0.62,), (0.5, 1.7, 3.4))
membranes += [K.web("Face0", "Face1", 3), K.web("Side0", "Side1", 3)]
prisms += K.plates(core, (0.42, 0.74), (0.6, 3.0, 4.0))
prisms.append(K.sting(tail, -LONG - 10.6, 5.0))
RINGS = [f"Ring{{k}}_{j}" for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "the first note of summer.", grow=[("stream", "Fore{k}", 0.97, (0.5, 0.0, -1.0), 20.0)]),
    "Charge": K.form(limbs, N, "the drone, all of them at once.", grow=[("blade", "Bead{k}", 0.4, (1.0, 0.0, 0.5), 7.0)], thorns=["Fore{k}"], bare=["Vein{k}", "Edge{k}", "Hem{k}", "Side{k}"] + RINGS),
    "Mass": K.form(limbs, N, "seventeen years in the ground.", grow=[("prop", "Bead{k}", 0.4, (1.0, 0.0, 0.3), 5.0)]),
    "Space": K.form(limbs, N, "heard from very far off.", grow=[("thread", "Fore{k}", 0.97, (0.8, 0.0, -0.8), 26.0)]),
}
SPEC = {
    "species": "Cicada",
    "premise": "A stout droning flyer grown round its crystal: a fat barrel under clear veined panes held like a roof, "
               "and ribbed drums that ripple. It is for the summer drone of a swarm that fills the whole sky with sound.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 5.4,
    "sway_hz": 1.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Cicadidae (periodical cicada)", "kept": ["the stout ringed barrel", "a broad head with sight at its corners", "long clear veined wings"],
              "changed": ["two identical faces", "the barrel ends in a sting"],
              "vessel": "no hull is a cicada"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 22.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 5.0,
                   "motion": {"kind": "pulse", "period": 1.6, "kick": 1.7, "glide": 0.65, "glide_turn": 8.0},
                   "feel": "Heavy and droning: a short buzzing kick, then a slow tented glide. Turn in the glide."},
}
