"""The Crocodile: a long toothed snout, a plated back, and more tail than anything else.

THE REAL ANIMAL (Crocodylus): it lies in the water like a log with two lenses on it. Rows of keeled plates run from neck to tail tip; the tail is half its
length and does all the swimming; the limbs trail.
THE HYPERSEA'S: N = 2, seen from above. The snout is narrow, waved at its edges and toothed; the plates are the prisms, set across the back in rows.

PRISMS: 5 broad plates down the back (5) + 1 on each upper limb (4) + 5 down the tail + 1 sting = 15.
MOTION (science): the tail sweeps in a travelling wave, the body hardly at all.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
SWEEP = {"dir": [0, 1, 0], "amp": 11.0, "waves": 0.75, "pow": 1.5}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -15.0], [0, 0, -29.0], [0, 0, -44.0]], girth=(1.8, 1.2), design="core", step=3.6)
tail = K.grown("Tail", "Core", [[0, 0, -44.0], [0, 0, -63.0], [0, 0, -84.0], [0, 0, -108.0]], girth=(1.6, 0.15), design="spar", step=3.8, sway=SWEEP)
tails = [tail]
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    L = lambda r, z, a=a: K.lifted(r, a, z, K.arch(max(0.0, r - 6.0), 16.0, 4.0, 7.0))
    snout = K.grown(f"Snout{k}", None, [P(1.2, -2.6), P(7.4, -4.0), P(8.6, 0.6), P(5.6, 6.0), P(4.4, 12.0), P(4.9, 17.0), P(3.8, 22.0), P(0.3, 25.4)], girth=(0.8, 0.5), design="rib", section=2, step=2.4,
                    barbs={"count": 11, "length": [1.8, 1.4], "angle": 78.0, "sides": 1, "dir": [round(v, 6) for v in K.polar(1.0, a, 0.0)], "from": 0.40, "to": 0.94, "flutter": 0.0})
    ring = [P(5.0 + 1.9 * math.cos(q), 0.2 + 1.9 * math.sin(q)) for q in (0.0, 1.05, 2.1, 3.14, 4.2, 5.24, 6.1)]
    limbs += [snout, K.grown(f"Lens{k}", f"Snout{k}", [K.along(snout, 0.26)[0]] + ring, girth=(0.8, 0.8), design="rib", step=1.8)]
    line = [(0.8, -7.0), (6.4, -11.0), (9.4, -19.0), (9.6, -29.0), (6.6, -39.0), (4.6, -45.0)]
    flank = K.grown(f"Flank{k}", "Core", [P(*q) for q in line], girth=(0.8, 0.5), design="rib", section=2, step=2.8,
                    barbs={"count": 9, "length": [1.6, 1.6], "angle": 60.0, "sides": 1, "dir": [round(v, 6) for v in K.polar(1.0, a, 0.0)], "from": 0.2, "to": 1.0, "flutter": 0.0})
    hem = K.grown(f"Hem{k}", f"Flank{k}", [P(4.6, -45.0), P(4.4, -60.0), P(3.2, -78.0), P(1.8, -94.0), P(0.3, -106.0)], girth=(0.5, 0.2), design="rib", section=2, step=3.0, sway=SWEEP,
                  barbs={"count": 15, "length": [2.6, 1.2], "angle": 55.0, "sides": 1, "dir": [round(v, 6) for v in K.polar(1.0, a, 0.0)], "from": 0.0, "to": 0.95, "flutter": 0.0})
    limbs += [flank, hem, K.keel(k, a, "Core", [(0.8, -7.0), (6.4, -14.0), (7.6, -26.0), (5.0, -38.0), (0.8, -44.0)], 0.7)]
    for tag, t, pts, turn in (("Fore", 0.24, [(15.0, -15.0), (21.0, -19.0), (25.0, -14.0)], 0.7), ("Hind", 0.78, [(15.0, -36.0), (21.0, -41.0), (24.0, -48.0)], 2.2)):
        gait = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.25, "phase": math.pi * k + (0.0 if tag == "Fore" else 1.6)}
        limb = K.grown(f"{tag}{k}", f"Flank{k}", [K.along(flank, t)[0]] + [L(*q) for q in pts], girth=(1.6, 0.8), design="spar", section=2, step=2.8, sway=gait)
        limbs.append(limb)
        for j in range(3):
            th = turn + 0.5 * (j - 1)
            limbs.append(K.grown(f"{tag}Toe{k}{j}", f"{tag}{k}", [L(*pts[-1]), L(pts[-1][0] + math.sin(th) * 5.0, pts[-1][1] + math.cos(th) * 5.0)], girth=(0.6, 0.15), design="spar", section=2, sway=gait))
        prisms += K.plates(limb, (0.42,), (0.6, 1.8, 3.8))
membranes += [K.web("Snout0", "Snout1", 6), K.web("Keel0", "Flank0", 3), K.web("Flank0", "Keel1", 3), K.web("Keel1", "Flank1", 3), K.web("Flank1", "Keel0", 3), K.web("Hem0", "Hem1", 5)]
prisms += K.plates(core, (0.30, 0.45, 0.60, 0.75, 0.90), (1.0, 8.4, 3.4)) + K.plates(tail, (0.08, 0.20, 0.32, 0.44, 0.56), (1.0, 5.0, 3.2))
prisms.append(K.sting(tail, -107.6, 6.0))
K.stout_all(["Hind#", "Fore#"], limbs, membranes, N, (1.8, 1.3), every=6.0)          # wide enough to see in the game
FORMS = {
    "Time": K.form(limbs, N, "the lunge: ribbons off its hind feet.", grow=[("stream", "Hind{k}", 0.95, (0.8, -0.2, -1.0), 40.0)]),
    "Charge": K.form(limbs, N, "all teeth: a tusk at each side of the jaw.", grow=[("blade", "Snout{k}", 0.30, (0.9, 0.5, 1.0), 32.0)], bare=["ForeToe{k}0", "ForeToe{k}2", "HindToe{k}0", "HindToe{k}2"]),
    "Mass": K.form(limbs, N, "a log with lenses: braced from limb to limb.", grow=[("prop", "Hem{k}", 0.2, (1.0, -0.3, 0.0), 20.0)], struts=[("Fore{k}", 0.6, "Hind{k}", 0.5)]),
    "Space": K.form(limbs, N, "weed on a sleeper: threads from its feet.", grow=[("thread", "Fore{k}", 0.96, (0.9, 0.1, 1.0), 44.0), ("thread", "Hind{k}", 0.96, (0.8, 0.0, -1.0), 44.0)]),
}


SPEC = {
    "species": "Crocodile",
    "premise": "A long toothed snout, a back of broad plates and more tail than anything else. It has been here longer than the water, and it is in no hurry.",
    "role": "predator",
    "symmetry": N,
    "lead": 25.4,
    "sway_hz": 0.45,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Crocodylus (the crocodiles)", "kept": ["a toothed, waved snout", "rows of back plates", "a sawn-edged tail that swims", "splayed clawed limbs"],
              "changed": ["two identical faces", "a sting at the tail's end"], "vessel": "no hull is a crocodile"},
    "spindles": [core] + limbs + tails,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 29.0, "mouth_reach": 54.0, "attack": "whip", "turn_rate": 3.6, "speed_ease": 0.9, "feel": "Slow, slow, slow, and then all at once."},
}
