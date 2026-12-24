"""CaveFish: the pale swimmer of flooded caves, no lamps in its face, long feelers in front and its own bones showing through.

THE REAL ANIMAL (Horaglanis and the other blind cave catfishes): a broad flat shovel of a snout with nothing where the sight should be, long feelers fanned out
ahead and to the sides, wide rayed front fins it all but walks on, a body so clear that the spine and ribs show, and a round paddle behind.
THE HYPERSEA'S: N = 2, seen from above. The Koi has scales and flowing fins; this one is a skeleton in a thin skin.

PRISMS: 2 on the front ray of each fin (4) + 2 along each flank (4) + 1 on each small hind fin (2) + 1 sting = 11.
MOTION (science): one slow wave down the whole body; the feelers sweep from side to side, always a little ahead of the turn.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 52.0
SCULL = {"dir": [1, 0, 0], "amp": 4.6, "waves": 0.7, "pow": 1.6}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -17.0], [0, 0, -34.0], [0, 0, -LONG]], girth=(1.7, 0.8), design="core", step=3.2, sway=SCULL)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 17.0]], girth=(0.6, 0.12), design="spar", step=3.0, sway=SCULL)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z)
    U = lambda r, z, h=0.12, a=a: K.lifted(r, a, z, h * r)
    snout = K.grown(f"Snout{k}", None, [P(0.6, -3.0), P(6.6, -9.4), P(8.8, -8.0), P(9.6, -2.0), P(9.2, 3.0), P(6.8, 6.4), P(0.3, 7.4)], girth=(1.0, 0.6), design="rib", section=2, step=2.2)
    side = K.grown(f"Side{k}", "Core", [P(0.6, -8.6), P(8.4, -10.0), P(9.4, -17.0), P(8.0, -28.0), P(5.6, -40.0), P(3.6, -50.0), P(3.2, -LONG - 0.6)], girth=(1.0, 0.5), design="rib", section=2, step=2.8, sway=SCULL)
    limbs += [snout, side]
    for j, (r, z, bow) in enumerate(((9.4, 13.6, 0.6), (25.0, 10.4, 2.4))):       # the feelers
        root = K.along(snout, (0.82, 0.70)[j])[0]
        limbs.append(K.grown(f"Feeler{k}_{j}", f"Snout{k}", [root, P(0.55 * r + 3.0, 0.45 * root[2] + 0.55 * z + bow), P(r, z), P(r + (2.0 if j == 0 else 9.0), z + (2.4 if j == 0 else -5.0))], girth=(0.5, 0.12), design="spar", section=2, step=2.4, sway={"dir": [1, 0, 0], "amp": 2.0, "waves": 0.6, "phase": 0.6 * j}))
    for j in range(6):                                                                           # the ribs, bare from spine to flank
        z = -14.4 - 5.4 * j
        limbs.append(K.grown(f"Bone{k}_{j}", "Core", [[0, 0, z], P(0.5 * (9.0 - 0.95 * j), z - 0.6), K.along(side, 0.30 + 0.105 * j)[0]], girth=(1.1, 0.5), design="rib", section=2, step=2.4, sway=SCULL))
    beat = {"dir": [0, 1, 0], "amp": 2.6, "waves": 0.3, "phase": 0.6}
    for s, (z0, rays) in enumerate(((-11.0, ((20.0, -10.0), (24.0, -15.0), (24.0, -21.0), (20.0, -26.0), (14.0, -28.0))), (-32.0, ((12.0, -36.0), (12.6, -41.0), (8.6, -44.6))))):
        for j, (r, z) in enumerate(rays):
            root = P(0.6, z0 - 0.8 * j)
            limbs.append(K.grown(f"Ray{k}_{s}_{j}", "Core", [root, U(0.42 * r, z0 + 0.30 * (z - z0) + (1.4 if j == 0 else 0.0)), U(r, z)], girth=(1.1 if j == 0 else 0.5, 0.25), design="rib", section=2, step=2.8, sway=beat))
            if j:
                membranes.append(K.web(f"Ray{k}_{s}_{j - 1}", f"Ray{k}_{s}_{j}", 2))
        prisms += K.plates(K.find(limbs, f"Ray{k}_{s}_0"), (0.55, 0.84) if s == 0 else (0.72,), (0.5, 1.8, 3.8 - 0.8 * s))
    prisms += K.plates(side, (0.36, 0.58), (0.6, 2.0, 4.4))
    paddle = K.grown(f"Paddle{k}", "Core", [P(0.5, -LONG + 0.6), P(3.4, -LONG - 1.0), P(6.4, -LONG - 7.0), P(7.0, -LONG - 13.0), P(4.4, -LONG - 17.4), P(0.3, -LONG - 18.4)], girth=(0.9, 0.5), design="rib", section=2, step=2.6, sway=SCULL)
    limbs.append(paddle)
membranes += [K.web("Snout0", "Snout1", 4), K.web("Side0", "Side1", 2), K.web("Paddle0", "Paddle1", 5)]
prisms.append(K.sting(tail, -LONG - 18.8, 6.0))
FINS = [f"Ray{{k}}_0_{j}" for j in range(1, 5)] + ["Ray{k}_1_1", "Ray{k}_1_2"]
FORMS = {
    "Time": K.form(limbs, N, "it felt you before you turned.", grow=[("stream", "Ray{k}_0_1", 0.97, (0.7, 0.0, -0.8), 18.0)]),
    "Charge": K.form(limbs, N, "every feeler is awake.", grow=[("blade", "Paddle{k}", 0.5, (1.0, 0.0, -0.4), 7.0)], thorns=["Ray{k}_0_0"], bare=["Side{k}", "Paddle{k}"] + FINS),
    "Mass": K.form(limbs, N, "old, and as clear as the water.", grow=[("prop", "Paddle{k}", 0.5, (1.0, 0.0, -0.3), 7.0)]),
    "Space": K.form(limbs, N, "one fish in a lake with no sky.", grow=[("thread", "Feeler{k}_1", 0.96, (1.0, 0.0, 0.2), 26.0)]),
}
SPEC = {
    "species": "CaveFish",
    "premise": "A pale swimmer with no sight and no need of it: long feelers fanned out ahead, wide walking fins, and its own ribs showing through its skin. It is for the dark water that turns out to be lived in.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 16.6,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "blind cave catfishes (Horaglanis, Phreatobius)", "kept": ["a flat shovel snout with no sight", "long feelers", "wide rayed front fins", "bones showing through the skin", "the round paddle"],
              "changed": ["both faces are the same: no up", "the paddle carries a sting"], "vessel": "no hull is a catfish"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 5.0,
                   "feel": "Unhurried and exact: it noses along a wall, feelers first, and never bumps it."},
}
