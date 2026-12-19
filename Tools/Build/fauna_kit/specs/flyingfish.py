"""Flyingfish: the burst-flyer of the murmuration, a dart of a fish that spreads two great fin-wing fans and glides.

THE REAL ANIMAL: a child draws a slim torpedo, two huge clear fins spread like wings, and a deep forked tail;
it bursts from the school and glides, fins rigid, the long lower tail lobe sculling.
THE HYPERSEA'S: STEP 1 answers.
1. Child draws: a slim torpedo, two big ribbed fan-fins, a forked V tail.
2. Moves: a burst then a long rigid glide, the tail sculling side to side, the fins barely beating.
3. Vessel: no hull is a flying fish; the Sparrow is a delta, this is two fans and a fork.
4. No up: a flying fish already reads flat and two-fold from above; the two pectoral fans are the N=2 copies, the
   torpedo is the axis core, and the forked tail's two lobes are mirrored (the real lower lobe's extra length is
   lost - both lobes are long). It rolls with no top.
PLAN: RAYED FAN AND FORK - a long torpedo core, per side a fan of three fin-rays sprung from ONE root point near the
crystal with a clear membrane in each gap (a pleated fish fin, not the Ray's two-edge sheet nor the Bat's wrist fan),
a small pelvic fin-ray further back, and a forked caudal of two lobes off the core's end, each lobe with a sting.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -7.0], [0, 0, -13.0], [0, 0, -19.0], [0, 0, -24.0]],
               girth=(1.3, 0.4), design="core", sway={"dir": [0, 1, 0], "amp": 0.8, "waves": 0.6})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    still = {"dir": [0, 1, 0], "amp": 1.2, "waves": 0.5, "pow": 1.5}
    rays = []
    for j, (reach, back) in enumerate(((19.0, -4.0), (21.0, -9.0), (17.0, -15.0))):
        ray = K.grown(f"FinRay{k}{j}", "Core",
                      [P(1.0, -3.0 - j * 0.8), P(reach * 0.35, -3.6 - j * 1.4), P(reach * 0.7, back * 0.7 - 2.5),
                       P(reach, back - 3.0)],
                      girth=(0.45, 0.12), design="spar", sway=still)
        rays.append(ray)
    limbs += rays
    membranes += [{"name": f"Fin{k}a", "a": rays[0]["name"], "b": rays[1]["name"], "across": 5},
                  {"name": f"Fin{k}b", "a": rays[1]["name"], "b": rays[2]["name"], "across": 5}]
    pelvic = K.grown(f"Pelvic{k}", "Core", [P(0.8, -15.0), P(3.5, -16.5), P(6.0, -19.5), P(7.0, -22.0)],
                     girth=(0.35, 0.1), design="spar", sway=still)
    lobe = K.grown(f"Lobe{k}", "Core", [[0, 0, -24.0], P(2.5, -27.5), P(6.0, -32.0), P(9.0, -37.0), P(11.0, -41.0)],
                   girth=(0.4, 0.1), design="whip", sway={"dir": [0, 1, 0], "amp": 2.5, "waves": 1.0, "phase": 0.5})
    limbs += [pelvic, lobe]
    for j, t in ((0, 0.8), (1, 0.85), (2, 0.8)):
        at, axis = K.along(rays[j], t)
        prisms.append({"name": f"Scale{k}{j}", "spindle": rays[j]["name"], "kind": "health", "at": at,
                       "size": [0.5, 1.0, 2.2], "axis": axis})
    prisms.append({"name": f"Sting{k}", "spindle": lobe["name"], "kind": "danger", "role": "stinger",
                   "at": P(11.0, -43.5), "size": [0.5, 0.5, 5.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Flyingfish",
    "premise": "The burst-flyer of the murmuration: a slim torpedo that throws open two great ribbed fin-fans and glides "
               "on them, a forked tail sculling behind. Schools of them burst out of the flock together.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "flying fish (Exocoetidae)", "kept": ["torpedo body", "huge rayed pectoral fins", "forked tail", "burst-and-glide"],
              "changed": ["no head: the crystal leads", "the lower tail lobe is mirrored, both long", "each lobe ends in a sting"],
              "vessel": "no hull is a flying fish"},
    "spindles": [core] + limbs,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 33.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.0,
                   "motion": {"kind": "pulse", "period": 2.6, "kick": 1.9, "glide": 0.8, "glide_turn": 4.0},
                   "feel": "Burst and glide: a hard kick, then a long rigid sail on the fins. Turn wide, it will not snap round."},
}
