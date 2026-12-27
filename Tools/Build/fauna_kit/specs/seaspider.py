"""The Sea Spider: eight stilts and almost nobody.

THE REAL ANIMAL (Pycnogonida): a body so small that its stomach runs down its limbs, eight very long thin jointed limbs held out like the ribs of an
umbrella, and a blunt tube of a mouth in front.
THE HYPERSEA'S: N = 4, two stilts to a side. It treads slowly through open water, all knees.

PRISMS: 2 on each of 4 stilts + 1 on each of the other 4 (12) + 2 down the core + 1 sting = 15.
MOTION (science): it treads water: the stilts rise and fall in turn, never together.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 4
STEP = math.pi / N
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -20.0], [0, 0, -30.0]], girth=(2.2, 1.4), design="core", step=3.0)
pith = K.grown("Pith", "Core", [[0, 0, -30.0], [0, 0, -44.0], [0, 0, -62.0]], girth=(1.0, 0.2), design="spar", step=4.0)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, da=0.0, a=a: K.polar(r, a + da, z)
    tube = K.grown(f"Tube{k}", None, [P(1.6, -2.4), P(5.0, -3.6), P(5.4, 2.0), P(3.6, 8.0), P(3.4, 12.6), P(3.4, 12.6, 1.0), P(3.4, 12.6, 2 * STEP)], girth=(1.0, 0.7), design="rib", section=2, step=2.8)
    side = K.grown(f"Side{k}", None, [P(1.6, -2.4), P(4.4, -8.0), P(3.0, -13.0), P(4.8, -18.0), P(3.0, -23.0), P(3.6, -27.0), P(0.8, -30.4)], girth=(0.9, 0.6), design="rib", section=2, step=2.8)
    limbs += [tube, side]
    for s, (da, z0, reach, high) in enumerate(((0.0, -8.0, 1.0, 1.0), (STEP, -18.0, 0.9, -0.2))):
        tread = {"dir": [0, 0, 1], "amp": 5.0, "waves": 0.25, "phase": 1.57 * k + 3.14 * s}
        pts = [(1.0, z0), (14.0 * reach, z0 - 9.0 + 3.0 * high), (30.0 * reach, z0 - 3.0 + 3.0 * high), (33.0 * reach, z0 - 4.0 + 3.0 * high), (51.0 * reach, z0 - 21.0), (53.0 * reach, z0 - 24.0), (58.0 * reach, z0 - 44.0), (66.0 * reach, z0 - 54.0)]
        stilt = K.grown(f"Stilt{k}_{s}", "Core", [P(r, z, da) for r, z in pts], girth=(1.8, 0.3), design="spar", section=2, step=4.0, sway=tread)
        limbs.append(stilt)
        prisms += K.plates(stilt, (0.22, 0.50) if s == 0 else (0.48,), (0.6, 1.8, 6.0))
        for q, t in enumerate((0.33, 0.62, 0.84)):                                               # a knuckle at each joint
            at, _ = K.along(stilt, t)
            r, z = math.hypot(at[0], at[1]), at[2]
            limbs.append(K.grown(f"Knuckle{k}_{s}_{q}", f"Stilt{k}_{s}", [at, P(r + 0.6, z + 2.4, da), P(r + 2.2, z + 3.6, da)], girth=(1.6, 0.4), design="spar", section=2, step=2.8, sway=tread))
membranes += [K.web(f"Tube{k}", f"Tube{(k + 1) % N}", 2) for k in range(N)] + [K.web(f"Side{k}", f"Side{(k + 1) % N}", 2) for k in range(N)]
prisms += K.plates(core, (0.40, 0.72), (0.7, 4.0, 5.0))
prisms.append(K.sting(pith, -61.6, 7.0))
KNUCKLES = [f"Knuckle{{k}}_{s}_{q}" for s in (0, 1) for q in (0, 1, 2)]
K.stout_all(["Stilt#_#"], limbs, membranes, N, (2.4, 1.6), every=6.0)          # wide enough to see in the game
FORMS = {
    "Time": K.form(limbs, N, "drifting off: ribbons where it stood.", grow=[("stream", "Side{k}", 0.6, (0.8, 0.0, -1.0), 42.0)]),
    "Charge": K.form(limbs, N, "every joint lit.", grow=[("blade", "Side{k}", 0.4, (1.0, 0.0, -0.5), 18.0)], thorns=["Stilt{k}_1"], bare=["Side{k}", "Tube{k}"]),
    "Mass": K.form(limbs, N, "the giant of cold water.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.3), 10.0)]),
    "Space": K.form(limbs, N, "taller than the dark.", grow=[("thread", "Stilt{k}_0", 0.97, (0.7, 0.0, -1.0), 46.0)]),
}
SPEC = {
    "species": "SeaSpider",
    "premise": "Eight stilts and almost nobody. It crosses the deep on its knees, and it is in no hurry to be seen.",
    "role": "predator", "symmetry": N, "lead": 14.0, "sway_hz": 0.35, "steering_up": "carried", "mouth": "front",
    "clade": {"real": "Pycnogonida (the sea spiders)", "kept": ["eight very long jointed limbs", "a body hardly wider than a limb", "a blunt tube of a mouth"],
              "changed": ["its limbs stand all round it"], "vessel": "no hull is all stilts"},
    "spindles": [core] + limbs + [pith], "membranes": membranes, "prisms": prisms, "elements": K.elements(prisms), "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 3.0, "feel": "One knee at a time."},
}
