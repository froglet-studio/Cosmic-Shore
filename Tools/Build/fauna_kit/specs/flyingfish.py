"""Flyingfish: the burst-flyer of the murmuration, a dart of a fish that spreads two great fin-wing fans and glides.

THE REAL ANIMAL (Exocoetidae): a blunt torpedo, two enormous rayed front fins opened like wings, a second smaller pair behind them, and a forked tail with
one lobe longer, which is still sculling when the rest has left the water.
THE HYPERSEA'S: N = 2, seen from above. The rays are the drawing: every fin is a fan of them.

PRISMS: 2 on each front fin (4) + 1 on each hind fin (2) + a sting at the end of each tail lobe (2) = 8.
MOTION (science): the tail sculls fast, the fins are held rigid and only tremble.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 44.0
SCULL = {"dir": [1, 0, 0], "amp": 3.4, "waves": 0.4, "pow": 1.8}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -14.0], [0, 0, -29.0], [0, 0, -LONG]], girth=(1.6, 0.8), design="core", step=3.0, sway=SCULL)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z)
    U = lambda r, z, h=0.12, a=a: K.lifted(r, a, z, h * r)
    side = K.grown(f"Side{k}", None, [P(0.6, 2.6), P(0.4, 8.6), P(3.4, 6.0), P(5.2, 0.0), P(6.2, -9.0), P(5.8, -20.0), P(3.8, -32.0), P(1.6, -LONG), P(0.5, -LONG - 1.0)], girth=(0.9, 0.5), design="rib", section=2, step=2.8, sway=SCULL)
    gill = K.grown(f"Gill{k}", "Core", [Q(0.6, -4.0), K.polar(4.0, a + math.pi / 4, -4.6), P(5.6, -3.6)], girth=(0.6, 0.6), design="rib", section=2, step=2.4)
    keel = K.grown(f"Keel{k}", None, [Q(1.0, -2.4), Q(5.0, -9.0), Q(5.0, -20.0), Q(3.0, -33.0), Q(0.6, -LONG + 0.4)], girth=(0.7, 0.4), design="rib", section=2, step=3.6, sway=SCULL)
    limbs += [side, gill, keel]
    for s, (z0, rays) in enumerate(((-8.0, ((40.0, -14.0), (41.0, -23.0), (37.0, -31.0), (30.0, -36.0), (21.0, -37.0))), (-29.0, ((17.0, -38.0), (16.0, -44.0), (11.0, -47.0))))):
        shake = {"dir": [0, 1, 0], "amp": 1.6 - 0.6 * s, "waves": 0.3, "phase": 1.5 * s}
        for j, (r, z) in enumerate(rays):                                                        # a fan of rays off one root, the first one stiff and bowed
            root = P(0.6, z0 - 0.9 * j)
            limbs.append(K.grown(f"Ray{k}_{s}_{j}", "Core", [root, U(0.30 * r, z0 + 0.22 * (z - z0) + (2.4 if j < 2 else 0.6)), U(0.68 * r, z0 + 0.58 * (z - z0) + (2.2 if j < 2 else 0.8)), U(r, z)], girth=(1.2 if j == 0 else 0.55, 0.25), design="rib", section=2, step=3.2, sway=shake))
            if j:
                membranes.append(K.web(f"Ray{k}_{s}_{j - 1}", f"Ray{k}_{s}_{j}", 3))
        prisms += K.plates(K.find(limbs, f"Ray{k}_{s}_0"), (0.42, 0.72) if s == 0 else (0.62,), (0.5, 2.0, 4.6 - 1.0 * s))
    lobe = K.grown(f"Lobe{k}", "Core", [P(0.6, -LONG + 1.0), P(5.6, -LONG - 3.0), P(11.6, -LONG - 10.0), P(15.6, -LONG - 20.0)], girth=(1.2, 0.2), design="spar", section=2, step=2.6, sway=SCULL)
    fork = K.grown(f"Fork{k}", "Core", [P(0.4, -LONG + 0.4), P(0.5, -LONG - 5.0), P(3.0, -LONG - 9.6), P(14.0, -LONG - 19.0)], girth=(0.6, 0.2), design="rib", section=2, step=3.0, sway=SCULL)
    limbs += [lobe, fork]
    membranes.append(K.web(lobe, fork, 5))
    at, was = K.along(lobe, 1.0)[0], K.along(lobe, 0.93)[0]
    n = math.dist(at, was)
    way = [(at[c] - was[c]) / n for c in range(3)]
    prisms.append({"name": f"Sting{k}", "spindle": f"Lobe{k}", "kind": "danger", "role": "stinger", "at": [round(at[c] + way[c] * 1.8, 6) for c in range(3)], "size": [0.5, 0.5, 5.0], "axis": [round(v, 6) for v in way]})
membranes.append(K.web("Side0", "Side1", 4))
RAYS = [f"Ray{{k}}_0_{j}" for j in range(1, 5)] + ["Ray{k}_1_1", "Ray{k}_1_2"]
FORMS = {
    "Time": K.form(limbs, N, "the first second in the air.", grow=[("stream", "Ray{k}_0_1", 0.97, (0.7, 0.0, -0.9), 26.0)]),
    "Charge": K.form(limbs, N, "a school of sparks.", grow=[("blade", "Gill{k}", 0.96, (1.0, 0.0, 0.6), 8.0)], thorns=["Ray{k}_0_0"], bare=["Side{k}", "Keel{k}", "Fork{k}"] + RAYS),
    "Mass": K.form(limbs, N, "it jumped, and stayed.", grow=[("prop", "Gill{k}", 0.96, (1.0, 0.0, 0.4), 6.0)]),
    "Space": K.form(limbs, N, "from one sea to the next.", grow=[("thread", "Ray{k}_0_0", 0.97, (1.0, 0.0, 0.0), 32.0)]),
}
SPEC = {
    "species": "Flyingfish",
    "premise": "The burst-flyer of the murmuration: a slim torpedo that throws open two great ribbed fin-fans and glides "
               "on them, a forked tail sculling behind. Schools of them burst out of the flock together.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 9.0,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "flying fish (Exocoetidae)", "kept": ["torpedo body", "huge rayed pectoral fins", "forked tail", "burst-and-glide"],
              "changed": ["the lower tail lobe is mirrored, both long", "each lobe ends in a sting"],
              "vessel": "no hull is a flying fish"},
    "spindles": [core] + limbs,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 33.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.0,
                   "motion": {"kind": "pulse", "period": 2.6, "kick": 1.9, "glide": 0.8, "glide_turn": 4.0},
                   "feel": "Burst and glide: a hard kick, then a long rigid sail on the fins. Turn wide, it will not snap round."},
}
