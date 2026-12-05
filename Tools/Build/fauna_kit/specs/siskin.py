"""Gilt Siskin: a tiny bright seed-eater of the HyperSea that mobs in chattering flocks, all flutter and no glide.

THE REAL ANIMAL (Spinus spinus, the Eurasian siskin): 1. a child draws a round little ball, a short cone of a beak
and two rounded wings held wide in a blur. 2. It moves by FLUTTERING: fast shallow beats, never a long glide.
3. No vessel is a siskin; the Starling creature is swept crescents and a fork, this is round, open and stubby.
4. With no up, the stubby cone beak goes ON the axis (four short lobes closing to a seed-cracker ahead), and the
pair of rounded wings becomes FOUR broad round fans held straight out, an X seen from ahead, each fan ending in a
bright fluttering tuft. A notched little tail sits behind.
THE HYPERSEA'S: body plan "four round fluttering fans in an X": a stubby core, each fan a forward and a hind spar
held almost square to the axis with a membrane between, a tuft line flung out from the fan tip, a cone prow.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 4

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -5.0], [0, 0, -9.0]], girth=(1.2, 0.4), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -9.0], [0, 0, -13.5], [0, 0, -18.0]], girth=(0.3, 0.08), design="whip",
               sway={"dir": [0, 1, 0], "amp": 1.2, "waves": 1.0})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N, phase=45.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    flutter = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.5, "pow": 1.3, "phase": 0.25 * k}
    cone = K.grown(f"Cone{k}", "Core", [P(1.2, -1.8), P(2.4, 0.6), P(1.8, 2.6), P(0.7, 3.8)], girth=(0.6, 0.15),
                   design="spar", sway={"dir": "radial", "amp": 0.3, "waves": 0.3})
    fore = K.grown(f"Fore{k}", "Core", [P(1.1, -2.4), P(7.0, -2.0), P(13.0, -3.0), P(18.0, -5.0), P(21.0, -8.0)],
                   girth=(0.7, 0.2), design="spar", sway=flutter)
    hind = K.grown(f"Hind{k}", "Core", [P(1.1, -6.5), P(6.0, -9.0), P(11.0, -11.0), P(16.0, -11.5), P(20.0, -10.0)],
                   girth=(0.5, 0.15), design="vein", sway=dict(flutter, amp=2.4))
    tuft = K.grown(f"Tuft{k}", f"Fore{k}", [P(21.0, -8.0), P(25.0, -8.5), P(28.5, -10.5), P(31.0, -13.5)],
                   girth=(0.3, 0.05), design="tendril", sway=dict(flutter, amp=3.5, waves=1.2))
    limbs += [cone, fore, hind, tuft]
    membranes.append({"name": f"Fan{k}", "a": f"Fore{k}", "b": f"Hind{k}", "across": 6})
    for tag, limb, t in (("a", tuft, 0.6), ("b", fore, 0.85), ("c", hind, 0.8)):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"Plate{k}{tag}", "spindle": limb["name"], "kind": "health", "at": at,
                       "size": [0.5, 1.2, 2.4], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -20.5],
               "size": [0.5, 0.5, 4.5], "axis": [0, 0, 1]})

SPEC = {
    "species": "Siskin",
    "premise": "A Gilt Siskin: a tiny bright ball grown round its Etherion, a seed-cracker cone ahead and four round "
               "fans held out in an X, fluttering. Alone it is nothing; a flock of them mobs anything that comes near.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 4.0,
    "sway_hz": 2.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Spinus spinus (the siskin) and its mobbing flocks",
              "kept": ["a stubby cone beak", "rounded wings held wide", "fast shallow fluttering"],
              "changed": ["four round fans in an X: no up", "the cone beak closes round the Etherion",
                          "bright tufts flung from each fan tip; a short sting in the tail"],
              "vessel": "no hull is a siskin; the Starling creature is swept crescents and a fork"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 24.0, "mouth_reach": 31.0, "attack": "whip", "turn_rate": 8.0, "speed_ease": 4.0,
                   "feel": "Tiny and jittery: it stops and starts on a seed. Stay in the flock and mob together."},
}
