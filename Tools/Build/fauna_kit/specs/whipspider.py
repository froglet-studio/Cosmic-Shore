"""The Whip Spider: spined arms folded like a gate, and two feelers three times its length.

THE REAL ANIMAL (Amblypygi): it lives flat on cave walls. It has no silk and no venom: a pair of spined, folding arms seize its prey, and its
first pair of limbs are no longer for walking, they are whips that feel the dark all round it.
THE HYPERSEA'S: N = 2, seen from above; it is flat, so its limbs arch and its body is a shield with two keels. The whips sweep forward, out and right back.

PRISMS: 2 on each of three walking pairs (12) + 1 on each upper arm behind the crystal (2) + 1 sting = 15.
MOTION (science): it stands still while the whips circle, one and then the other; the arms open and shut.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -11.0], [0, 0, -20.0], [0, 0, -30.0]], girth=(1.5, 0.6), design="core", step=3.0)
tail = K.grown("Tail", "Core", [[0, 0, -30.0], [0, 0, -42.0], [0, 0, -56.0]], girth=(0.35, 0.12), design="whip", sway={"dir": [1, 0, 0], "amp": 1.2, "waves": 0.5})
tails = [tail]
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    L = lambda r, z, a=a: K.lifted(r, a, z, K.arch(max(0.0, r - 7.0), 32.0, 9.0, 9.0))
    shield = [(0.8, -3.0), (7.0, -3.4), (10.4, -7.0), (8.6, -12.0), (3.0, -14.4), (0.8, -14.8)]
    belly = [(0.8, -15.0), (4.6, -16.6), (6.4, -21.0), (5.0, -26.6), (0.8, -30.0)]
    carapace = K.grown(f"Shield{k}", "Core", [P(*q) for q in shield], girth=(0.8, 0.4), design="rib", section=2, step=2.4)
    belt = K.grown(f"Bowl{k}", "Core", [P(*q) for q in belly], girth=(0.6, 0.3), design="rib", section=2, step=2.4)
    limbs += [carapace, belt, K.keel(k, a, "Core", shield, 0.35), dict(K.keel(k, a, "Core", belly, 0.8), name=f"Ridge{k}")]
    grip = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "phase": math.pi * k * 0.3}
    arm = K.grown(f"Arm{k}", f"Shield{k}", [K.along(carapace, 0.34)[0], L(13.0, -2.6), L(17.6, 3.6), L(18.6, 8.2)], girth=(1.6, 1.0), design="spar", section=2, step=2.4, sway=grip)
    claw = K.grown(f"Claw{k}", f"Arm{k}", [L(18.6, 8.2), L(13.0, 11.6), L(7.4, 12.0), L(2.6, 9.8)], girth=(1.2, 0.3), design="spar", section=2, step=2.4, sway=grip)
    limbs += [arm, claw]
    for j, t in enumerate((0.15, 0.40, 0.66)):                                                   # the spines that shut the gate
        p, _ = K.along(claw, t)
        limbs.append(K.grown(f"Spine{k}{j}", f"Claw{k}", [p, [p[0] * 0.80, p[1] * 0.80, p[2] - 5.6 + 1.2 * j]], girth=(0.6, 0.12), design="spar", section=2, sway=grip))
    feel = {"dir": [0, 0, 1], "amp": 9.0, "waves": 0.6, "pow": 1.3, "phase": math.pi * k}
    limbs.append(K.grown(f"Whip{k}", f"Shield{k}", [K.along(carapace, 0.42)[0], L(18.0, -4.6), L(30.0, 5.0), L(45.0, 9.0), L(60.0, 0.0), L(69.0, -18.0), L(71.0, -40.0)], girth=(0.7, 0.1), design="whip", step=3.4, sway=feel))
    for j, (z0, knee, foot, tip) in enumerate(((-7.6, (24.0, -7.0), (39.0, -10.0), (46.0, -15.0)), (-9.6, (23.0, -15.0), (37.0, -24.0), (42.0, -32.0)), (-11.6, (20.0, -22.0), (30.0, -36.0), (32.0, -46.0)))):
        step = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.3, "phase": 2.1 * j + math.pi * k}
        leg = K.grown(f"Stride{k}{j}", f"Shield{k}", [K.along(carapace, (0.44, 0.56, 0.68)[j])[0], L((8.0 + knee[0]) / 2, (z0 + knee[1]) / 2 + 1.0), L(*knee), L(*foot), L(*tip)], girth=(1.2, 0.2), design="spar", section=2, step=2.8, sway=step)
        limbs.append(leg)
        prisms += K.plates(leg, (0.22, 0.50), (0.5, 1.6, 3.8))
    prisms += K.plates(carapace, (0.66,), (0.6, 1.8, 3.8))
membranes += [K.web("Keel0", "Shield0", 3), K.web("Shield0", "Keel1", 3), K.web("Keel1", "Shield1", 3), K.web("Shield1", "Keel0", 3),
              K.web("Ridge0", "Bowl0", 3), K.web("Bowl0", "Ridge1", 3), K.web("Ridge1", "Bowl1", 3), K.web("Bowl1", "Ridge0", 3)]
prisms.append(K.sting(tail, -55.6, 5.0))
K.stout_all(["Stride#", "Whip#"], limbs, membranes, N, (1.6, 1.0), every=7.0)          # wide enough to see in the game
FORMS = {
    "Time": K.form(limbs, N, "the quick dark: ribbons off its last feet.", grow=[("stream", "Stride{k}2", 0.96, (0.6, 0.0, -1.0), 36.0)]),
    "Charge": K.form(limbs, N, "the gate shuts: a great spine on each elbow.", grow=[("blade", "Arm{k}", 0.96, (0.7, 0.1, 1.0), 28.0)], thorns=["Stride{k}0"]),
    "Mass": K.form(limbs, N, "part of the wall: limb braced to limb.", grow=[("prop", "Stride{k}1", 0.7, (1.0, -0.5, 0.0), 20.0)], struts=[("Stride{k}0", 0.5, "Stride{k}1", 0.5), ("Stride{k}1", 0.5, "Stride{k}2", 0.5)]),
    "Space": K.form(limbs, N, "it can feel the whole cave: more whips.", grow=[("thread", "Stride{k}0", 0.96, (0.9, 0.2, 0.7), 46.0), ("thread", "Stride{k}2", 0.96, (0.5, 0.0, -1.0), 44.0)]),
}


SPEC = {
    "species": "WhipSpider",
    "premise": "A flat shield with two spined arms folded before it like a gate, and two feelers that reach three times its own length into the dark. "
               "It has touched you before you see it.",
    "role": "predator",
    "symmetry": N,
    "lead": 13.0,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Amblypygi (whip spiders)", "kept": ["whips for a first pair of limbs", "spined folding arms", "a flat shield of a body", "six walking limbs"],
              "changed": ["two identical faces", "a sting: the real one has none"], "vessel": "no hull is an arachnid"},
    "spindles": [core] + limbs + tails,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 22.0, "mouth_reach": 42.0, "attack": "whip", "turn_rate": 7.0, "feel": "Slow until it isn't. The whips find it, the gate shuts on it."},
}
