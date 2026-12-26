"""The Daphne: a water flea of the HyperSea: a clear round shell drawn out to a long spine, one great dark lamp, and two huge branched oars.

THE REAL ANIMAL (Daphnia): a glassy round shell ending in a spine, a small beaked face with a single big round lamp in it, eggs showing through, and two enormous forked and feathered arms that row
it along in hops.
THE HYPERSEA'S: N = 2: the shell from the front, both oars thrown up and out. (Until 2026-12-24 it was a bow with a small loop on it.)

PRISMS: 2 on each oar (4) + 1 on each edge of the shell (2) + 1 sting = 7, the count and sizes it always had.
MOTION: hop, sink, hop: the oars sweep down together and the whole body jumps.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 40.0
ROW = {"dir": [0, 0, 1], "amp": 6.0, "waves": 0.2, "pow": 1.4}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -14.0], [0, 0, -27.0], [0, 0, -LONG]], girth=(1.3, 0.6), design="core", step=2.8)
spine = K.grown("Spine", "Core", [[0, 0, -LONG], [0, 0, -LONG - 11.0], [0, 0, -LONG - 22.0]], girth=(1.0, 0.2), design="spar", section=2, step=2.8)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, h=0.1, a=a: K.lifted(r, a, z, h * r)
    hood = K.grown(f"Hood{k}", None, [P(0.6, -3.0), P(6.4, -7.0), P(8.0, -2.0), P(7.0, 3.6), P(4.0, 7.6), P(0.3, 9.0)], girth=(1.0, 0.7), design="rib", section=2, step=1.9)
    lamp = K.grown(f"Lamp{k}", None, [P(0.6, -2.7), P(3.2, -2.6), P(4.2, 0.6), P(2.8, 3.8), P(0.2, 4.8)], girth=(1.8, 1.8), design="rib", section=2, step=1.4)
    shell = K.grown(f"Shell{k}", "Core", [P(0.6, -7.0), P(8.0, -7.6), P(14.6, -13.0), P(16.4, -21.0), P(13.4, -30.0), P(6.6, -37.0), P(1.4, -LONG - 1.0), P(0.5, -LONG - 8.0)], girth=(1.2, 0.6), design="rib", section=2, step=2.4,
                     barbs={"count": 16, "length": [1.0, 1.4], "angle": 60.0, "sides": 1, "dir": list(K.polar(1.0, a, 0.0)), "flutter": 0.0})
    limbs += [hood, lamp, shell]
    for j, (r, z) in enumerate(((4.6, -17.0), (8.6, -20.6), (5.0, -25.4))):                            # the eggs, seen through the shell
        ring = [P(r + 2.0 * math.cos(th), z + 2.0 * math.sin(th)) for th in (2 * math.pi * i / 7 for i in range(8))]
        limbs.append(K.grown(f"Pearl{k}_{j}", "Core", [[0, 0, z], P(0.4 * r, z)] + ring, girth=(0.9, 0.9), design="rib", section=2, step=1.6))
    oar = K.grown(f"Oar{k}", f"Hood{k}", [K.along(hood, 0.34)[0], P(14.0, -6.0), P(20.0, -4.6), P(25.0, -2.8)], girth=(2.6, 1.8), design="spar", section=2, step=2.2, sway=ROW)
    limbs.append(oar)
    for j, pts in enumerate((((31.0, -2.8), (36.0, -3.6), (42.0, -7.0)), ((31.0, -7.4), (37.0, -13.0), (41.0, -21.0)))):   # the fork
        fork = K.grown(f"Fork{k}_{j}", f"Oar{k}", [K.along(oar, 0.99)[0]] + [P(*q) for q in pts], girth=(1.5, 0.4), design="spar", section=2, step=2.4, sway=ROW)
        limbs.append(fork)
        prisms += K.plates(fork, (0.42,), (0.5, 1.4, 3.0))
        for i in range(5):                                                                           # long bristles, all trailing
            at, _ = K.along(fork, 0.36 + 0.16 * i)
            r, z = math.hypot(at[0], at[1]), at[2]
            limbs.append(K.grown(f"Seta{k}_{j}_{i}", f"Fork{k}_{j}", [at, P(r + 2.4, z - 3.6), P(r + 3.4, z - 9.0)], girth=(0.45, 0.08), design="spar", section=2, step=3.4, sway=ROW))
    prisms += K.plates(shell, (0.34,), (0.5, 2.0, 3.0))
membranes += [K.web("Hood0", "Hood1", 3), K.web("Shell0", "Shell1", 5)]
prisms.append(K.sting(spine, -LONG - 21.8, 5.0))
SKIN = [f"Pearl{{k}}_{j}" for j in range(3)] + [f"Seta{{k}}_{j}_{i}" for j in range(2) for i in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "hop.", grow=[("stream", "Fork{k}_1", 0.97, (0.3, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "the helmet: it grows one when it is hunted.", grow=[("blade", "Hood{k}", 0.72, (0.4, 0.0, 1.0), 5.0)], thorns=["Oar{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "full of pearls.", grow=[("prop", "Shell{k}", 0.45, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "a mote in a whole lake.", grow=[("thread", "Fork{k}_0", 0.97, (0.8, 0.0, -0.3), 26.0)]),
}


SPEC = {
    "species": "Daphne",
    "premise": "A Daphne: a water flea grown round its Etherion, a clear round shell with pearls in it and two enormous forked oars "
               "that row it in hops. It is for the jerky, hopping life of the very small.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 0.9,
    "lead": 13.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Daphnia (water flea)", "kept": ["the clear shell with eggs in it", "two big branched antennae", "the hop-and-sink stroke",
                                                    "the tail spine"],
              "changed": ["the oars flung to opposite sides round the axis: no up", "the spine carries a sting"],
              "vessel": "no hull is a water flea"},
    "spindles": [core] + limbs + [spine],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 22.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 7.0,
                   "motion": {"kind": "pulse", "period": 1.2, "kick": 2.0, "glide": 0.45, "glide_turn": 10.0},
                   "feel": "Hop, sink, hop: every stroke of the great oars throws it forward, then it drifts and turns."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
