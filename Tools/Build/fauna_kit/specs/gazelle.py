"""Gazelle: the Prism Gazelle, a celestial springer: two ringed lyre horns, leaf ears, a slim waist, and four long thin limbs flung out in a leap.

THE REAL ANIMAL: a small narrow face, two ringed horns that bow out and turn in at the tips like a lyre, a deep chest over a tucked waist, and limbs like wires, the front pair thrown forward and the
rear pair back at the top of the bound.
THE HYPERSEA'S: N = 2, seen from above at the top of the leap. The Stag has branched antlers; these are two clean ringed bows laid back over the neck. (Until 2026-12-24 it was six wavy lines on a stick.)

PRISMS: 1 on each limb (4) + 1 on each horn (2) + 1 sting = 7, the count and sizes it always had.
MOTION: a burst and a hang; the limbs gather, then throw.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 54.0
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -15.0], [0, 0, -30.0], [0, 0, -LONG]], girth=(1.4, 0.8), design="core", step=3.0)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 6.0], [0, 0, -LONG - 14.0]], girth=(0.8, 0.2), design="spar", section=2, step=2.6, sway={"dir": [0, 1, 0], "amp": 1.4, "waves": 0.4})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, h=0.1, a=a: K.lifted(r, a, z, h * r)
    face = K.grown(f"Face{k}", None, [P(0.6, -3.0), P(3.4, -4.6), P(4.4, -1.6), P(3.4, 2.6), P(1.9, 7.0), P(1.6, 10.0), P(0.3, 11.4)], girth=(0.9, 0.6), design="rib", section=2, step=1.8)
    horn = K.grown(f"Lyre{k}", f"Face{k}", [K.along(face, 0.20)[0], P(5.6, -6.8), P(9.6, -10.4), P(11.4, -15.0), P(10.0, -19.6), P(8.0, -22.6), P(9.4, -27.0)], girth=(2.0, 0.3), design="spar", section=2, step=1.8,
                    barbs={"count": 13, "length": [1.7, 0.7], "angle": 88.0, "sides": 2, "flutter": 0.0})
    leaf = [K.grown(f"Leaf{k}_{j}", f"Face{k}", [K.along(face, 0.34)[0], P(*m), P(15.4, -5.0)], girth=(0.7, 0.4), design="rib", section=2, step=1.9) for j, m in enumerate(((9.6, 0.6), (10.0, -5.6)))]
    neck = K.grown(f"Neck{k}", None, [P(0.7, -3.0), P(2.6, -8.0), P(3.0, -19.0), P(6.4, -26.0), P(7.6, -32.0), P(4.6, -42.0), P(6.2, -49.0), P(4.4, -LONG + 0.6), P(0.6, -LONG)], girth=(1.0, 0.6), design="rib", section=2, step=2.4)
    limbs += [face, horn] + leaf + [neck]
    membranes.append(K.web(leaf[0], leaf[1], 2))
    for tag, share, pts, ph in (("Fore", 0.47, ((17.0, -23.0), (24.0, -16.0), (22.6, -7.0), (26.4, 1.0)), 0.0), ("Hind", 0.84, ((13.0, -50.0), (20.0, -56.0), (17.6, -63.4), (22.0, -70.6)), 2.6)):
        limb = K.grown(f"{tag}{k}", f"Neck{k}", [K.along(neck, share)[0]] + [U(*q) for q in pts], girth=(1.9, 0.5), design="spar", section=2, step=2.8, sway={"dir": [0, 0, 1], "amp": 4.6, "waves": 0.2, "phase": ph})
        limbs.append(limb)
        prisms += K.plates(limb, (0.44,), (0.5, 1.2, 3.5))
    prisms += K.plates(horn, (0.74,), (0.5, 1.0, 2.8))
    flag = K.grown(f"Flag{k}", "Core", [P(0.5, -LONG + 0.4), P(2.4, -LONG - 4.0), P(2.6, -LONG - 9.0), P(0.3, -LONG - 13.0)], girth=(0.7, 0.4), design="rib", section=2, step=2.0)
    limbs.append(flag)
membranes += [K.web("Face0", "Face1", 3), K.web("Neck0", "Neck1", 4), K.web("Flag0", "Flag1", 2)]
prisms.append(K.sting(tail, -LONG - 13.6, 5.0))
SKIN = ["Leaf{k}_1", "Neck{k}", "Flag{k}"]

K.stout_all(["Lyre#", "Fore#", "Hind#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "the bound: gone before the grass moves.", grow=[("stream", "Lyre{k}", 0.97, (0.5, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "the horns come down.", grow=[("blade", "Lyre{k}", 0.40, (0.8, 0.0, 0.8), 7.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the old ram: it stands.", grow=[("prop", "Hind{k}", 0.40, (1.0, 0.0, 0.0), 7.0)]),
    "Space": K.form(limbs, N, "the mirage: always one rise further on.", grow=[("thread", "Lyre{k}", 0.97, (0.8, 0.0, -0.6), 26.0)]),
}


SPEC = {
    "species": "Gazelle",
    "premise": "The Prism Gazelle: a slim springer grown round its Etherion, two lyre horns and four sprung limbs. "
               "It is for the burst: faster than anything for a heartbeat, then it has to hang and breathe.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 0.9,
    "lead": 12.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "gazelles (Gazella, Eudorcas), springbok", "kept": ["lyre horns", "dog-leg hocks", "stotting bound"],
              "changed": ["two-fold: each face a fore and hind spring", "both faces are the same: no up"],
              "vessel": "no hull is a horned springer"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 26.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 8.0,
                   "motion": {"kind": "pulse", "period": 1.1, "kick": 1.9, "glide": 0.6, "glide_turn": 12.0},
                   "feel": "Nimble springer: every bound is a burst faster than the wolf, then a hang. Jink in the hang."},
}
