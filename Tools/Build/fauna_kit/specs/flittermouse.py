"""The Flittermouse: a bat as a child cuts one from black paper. Two great ears, two scalloped wings of long fingers.

THE REAL ANIMAL (a long-eared bat, Plecotus): a small furred body, ears nearly as long as it is, a thumb at the wrist and
four finger bones that carry a skin scalloped between their tips. It flutters, turns on a coin and roosts in a crowd.
THE HYPERSEA'S: N = 2, so either face is the bat. Ears, fingers and tail all lie in ONE plane: the paper cut-out. (The Strobe
Bat of 2026-11 carried its ears across its wings, so no view had both, and its wings began far out on bare arms.)
A short half rib between each pair of fingers ends well inside the rim, which is what scallops it.

PRISMS: 8 on each wing + 1 sting = 17.
MOTION (science): a deep flap that runs from shoulder to tip, the hind fingers a beat behind the leading one.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
FLAP = {"dir": [1, 0, 0], "amp": 14.0, "waves": 0.3, "pow": 1.5}

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -9.0], [0, 0, -16.0], [0, 0, -23.0]], girth=(2.3, 0.7), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -23.0], [0, 0, -30.0], [0, 0, -36.0]], girth=(0.4, 0.1), design="whip", sway={"dir": [1, 0, 0], "amp": 1.2, "waves": 0.6})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.lifted(r, a, z - 8.4, K.arch(max(0.0, r - 4.0), 41.0, 17.0, 7.0))          # the wings hang behind the light, because their prisms must
    E = lambda r, z, a=a: K.polar(r, a, z - 3.6)          # the ears stand over it
    arm = K.grown(f"Arm{k}", "Core", [P(1.2, -3.0), P(7.0, 1.2), P(14.0, 1.4), P(20.0, 4.6)], girth=(1.0, 0.5), design="spar", step=2.2, sway=dict(FLAP, amp=5.0))
    wrist = P(20.0, 4.6)
    rib = lambda tag, pts, girth, late, design="spar": K.grown(f"{tag}{k}", f"Arm{k}", pts, girth=girth, design=design, section=2, step=2.6, sway=dict(FLAP, phase=late))
    first = rib("First", [wrist, P(30.0, 4.4), P(39.0, -1.0), P(45.0, -11.0)], (0.5, 0.12), 0.0)
    second = rib("Second", [wrist, P(28.0, -1.5), P(33.5, -10.0), P(35.0, -21.5)], (0.42, 0.1), 0.35)
    third = rib("Third", [wrist, P(21.5, -4.0), P(21.0, -13.0), P(19.0, -23.5)], (0.42, 0.1), 0.7)
    half1 = rib("HalfA", [wrist, P(29.0, 1.4), P(34.5, -4.5), P(36.5, -11.0)], (0.16, 0.06), 0.18, "vein")
    half2 = rib("HalfB", [wrist, P(24.8, -2.8), P(26.6, -9.5), P(26.6, -16.0)], (0.16, 0.06), 0.52, "vein")
    thumb = rib("Thumb", [wrist, P(21.6, 6.4), P(21.0, 8.4), P(18.8, 9.0)], (0.4, 0.1), 0.0)
    half3 = K.grown(f"HalfC{k}", f"Arm{k}", [K.along(arm, 0.62)[0], P(13.4, -4.0), P(12.6, -10.0), P(11.6, -15.0)], girth=(0.16, 0.06), design="vein", sway=dict(FLAP, amp=4.0, phase=0.8))
    hem = K.grown(f"Hem{k}", "Core", [P(1.0, -5.0), P(3.4, -8.5), P(4.6, -13.0), P(5.0, -19.0)], girth=(0.4, 0.12), design="vein", sway=dict(FLAP, amp=1.5, phase=0.8))
    ear_in = K.grown(f"EarIn{k}", "Core", [E(0.8, 0.6), E(1.9, 4.6), E(4.6, 8.4), E(8.6, 11.0)], girth=(0.45, 0.12), design="vein", sway={"dir": "radial", "amp": 0.6, "waves": 0.4})
    ear_out = K.grown(f"EarOut{k}", "Core", [E(1.2, -0.6), E(6.6, 0.8), E(9.4, 5.6), E(8.6, 11.0)], girth=(0.5, 0.12), design="spar", sway={"dir": "radial", "amp": 0.6, "waves": 0.4})
    limbs += [arm, first, second, third, half1, half2, half3, thumb, hem, ear_in, ear_out]
    membranes += [K.web(first, half1, 5), K.web(half1, second, 5), K.web(second, half2, 5), K.web(half2, third, 5), K.web(third, half3, 5), K.web(half3, hem, 5), K.web(ear_in, ear_out, 5)]
    prisms += K.plates(first, (0.34, 0.60, 0.86)) + K.plates(second, (0.5, 0.82)) + K.plates(third, (0.5, 0.82)) + K.plates(arm, (0.72,), (0.6, 1.8, 3.6))
prisms.append(K.sting(tail, -35.6, 5.0))


FORMS = {
    "Time": K.form(limbs, N, "the flutter: ribbons off its wingtips.",
                  grow=[("stream", "First{k}", 0.97, (0.9, -0.4, -0.9), 34.0)]),
    "Charge": K.form(limbs, N, "the vampire: one great hooked talon on each wrist.",
                    grow=[("blade", "Arm{k}", 0.97, (0.7, 0.3, 1.0), 30.0, -7.0)], thorns=["First{k}"]),
    "Mass": K.form(limbs, N, "the old one of the roost: braced wings, tips like shutters.",
                  grow=[("prop", "First{k}", 0.85, (1.0, -0.2, -0.3), 30.0, -4.0)], struts=[("First{k}", 0.62, "Second{k}", 0.6), ("Second{k}", 0.6, "Third{k}", 0.6)]),
    "Space": K.form(limbs, N, "an echo: long threads hang from its fingers.",
                   grow=[("thread", "Third{k}", 0.96, (0.15, -0.25, 1.0), 38.0), ("thread", "Second{k}", 0.96, (0.7, -0.1, -0.8), 32.0)]),
}


SPEC = {
    "species": "Flittermouse",
    "premise": "A bat cut from black paper: ears as long as its body, wings of long fingers with the skin scalloped between them. "
               "It is for the flutter overhead that you hear before you see.",
    "role": "predator",
    "symmetry": N,
    "lead": 7.8,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Plecotus (long-eared bats)", "kept": ["ears as long as the body", "four finger bones and a thumb", "skin scalloped between the tips"],
              "changed": ["either face is the bat", "a sting on its tail"], "vessel": "no hull is a bat"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 27.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 9.0, "aim_cone": 180.0,
                   "feel": "It hears all round and turns on a coin. Flutter, jink, drop."},
}
