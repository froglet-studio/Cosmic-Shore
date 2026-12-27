"""The Scallop: a ribbed fan with a scalloped rim, two small square lugs at the hinge, and a fringe of feelers.

THE REAL ANIMAL (Pecten): ribs that fan out from one hinge, a rim that waves with them, two lugs beside the hinge, a row of bright lamps along the lip,
and it swims: it claps its two shells and goes lip first.
THE HYPERSEA'S: N = 2, seen from above: the fan is one half each side of the travel axis, and it flies lip first, as the real one does.

PRISMS: 1 near the rim on each of 5 ribs, 2 further in = 7 a side, + 1 sting = 15.
MOTION (science): a clap, a glide, a clap; the rim goes down last.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, HINGE, R = 2, 34.0, 38.0
CLAP = {"dir": [1, 0, 0], "amp": 7.0, "waves": 0.35, "pow": 1.5}
FEEL = {"dir": [1, 0, 0], "amp": 9.0, "waves": 0.8, "pow": 1.5}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -11.0], [0, 0, -21.0], [0, 0, -HINGE]], girth=(1.6, 2.2), design="core", step=3.0)
tail = K.grown("Tail", "Core", [[0, 0, -HINGE], [0, 0, -HINGE - 5.0], [0, 0, -HINGE - 10.0]], girth=(1.0, 0.2), design="spar", step=2.5)
limbs, membranes, prisms = [], [], []
RIBS = 6
STEP = 14.6                                                                       # degrees from rib to rib
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)

    def F(deg, r, h=0.0, a=a):
        """A point r from the hinge, `deg` off straight ahead, the shell domed a little."""
        x = r * math.sin(math.radians(deg))
        return K.lifted(max(x, 0.3), a, -HINGE + r * math.cos(math.radians(deg)), 5.0 * (r / R) * (1 - 0.65 * r / R) * min(1.0, x / 8.0) + h)
    reach = lambda deg: R * (1.0 - 0.10 * (deg / 90.0) ** 2)
    ribs = []
    for j in range(RIBS):
        deg = STEP * (j + 0.5)
        rib = K.grown(f"Flute{k}_{j}", "Core", [[0, 0, -HINGE + 1.0]] + [F(deg, reach(deg) * t) for t in (0.16, 0.40, 0.70, 1.0)], girth=(0.5, 1.3), design="rib", section=2, step=3.0, sway=CLAP)
        ribs.append(rib)
    rim = [F(0.0, R * 0.955)]
    for j in range(RIBS):                                                         # the lip swells at each rib and dips between
        deg = STEP * (j + 0.5)
        rim += [F(deg, reach(deg) * 1.02), F(STEP * (j + 1), reach(STEP * (j + 1)) * 0.945)]
    lip = K.grown(f"Lip{k}", f"Flute{k}_0", [K.along(ribs[0], 0.985)[0], *[F(STEP * 0.5 * i / 3, reach(4) * (0.99 - 0.012 * (3 - i))) for i in (2, 1, 0)]], girth=(1.0, 0.8), design="rib", section=2, step=1.6, sway=CLAP)
    edge = K.grown(f"Rim{k}", f"Flute{k}_0", [K.along(ribs[0], 0.99)[0]] + rim[2:], girth=(1.0, 0.8), design="rib", section=2, step=2.0, sway=CLAP)
    band = K.grown(f"Band{k}", f"Flute{k}_0", [K.along(ribs[0], 0.66)[0]] + [F(STEP * (0.5 + 0.5 * i), reach(40) * (0.655 if i % 2 else 0.69)) for i in range(1, 2 * RIBS - 1)], girth=(0.5, 0.4), design="rib", section=2, step=2.4, sway=CLAP)
    lug = K.grown(f"Lug{k}", "Core", [P(0.6, -HINGE + 4.0), P(6.6, -HINGE + 3.4), P(10.6, -HINGE + 1.0), P(10.2, -HINGE - 3.4), P(5.0, -HINGE - 3.0), P(0.5, -HINGE - 3.2)], girth=(1.2, 0.9), design="rib", section=2, step=2.0)
    limbs += ribs + [lip, edge, band, lug]
    membranes += [K.web(ribs[j], ribs[j + 1], 3) for j in range(RIBS - 1)]
    for j in range(5):                                                            # the fringe, one feeler in each dip
        deg = STEP * (j + 1)
        at = K.along(edge, (2 * j + 1.0) / (2 * RIBS - 1.0) + 0.02)[0]
        limbs.append(K.grown(f"Wisp{k}_{j}", f"Rim{k}", [at, F(deg + 1.5, R * 1.03), F(deg + 4.5, R * (1.08 + 0.02 * j)), F(deg + 7.0, R * (1.11 + 0.04 * j))], girth=(0.4, 0.05), design="spar", section=2, step=2.4, sway=FEEL))
    for j, t in ((1, 0.66), (2, 0.84), (3, 0.84), (4, 0.84), (5, 0.84), (3, 0.50), (5, 0.50)):
        prisms += K.plates(ribs[j], (t,), (0.6, 2.0, 4.0))
membranes += [K.web("Flute0_0", "Flute1_0", 3), K.web("Lug0", "Lug1", 3)]
prisms.append(K.sting(tail, -HINGE - 11.0, 6.0))
FORMS = {
    "Time": K.form(limbs, N, "the clap and the glide: ribbons off the ends of the fan.", grow=[("stream", "Flute{k}_5", 0.97, (0.5, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "the shut shell: hooks along its outer ribs.", grow=[("blade", "Flute{k}_4", 0.97, (0.9, 0.0, -0.6), 11.0)], thorns=["Flute{k}_5"], bare=["Rim{k}"]),
    "Mass": K.form(limbs, N, "the great shell on the wall: braced at the lugs.", grow=[("prop", "Lug{k}", 0.45, (0.8, 0.0, -0.8), 9.0)]),
    "Space": K.form(limbs, N, "open, a long way down: threads drift from its rim.", grow=[("thread", "Flute{k}_5", 0.97, (0.3, 0.0, -1.0), 30.0)]),
}


SPEC = {
    "thin": True,
    "species": "Scallop",
    "premise": "A ribbed fan with a waved rim and a fringe of feelers, and it flies. It is for the surprise of seeing a shell get up and leave.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 10.8,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Pecten (scallops)", "kept": ["ribs that fan from one hinge", "the waved rim", "two square lugs", "the fringe along the lip", "it swims by clapping"],
              "changed": ["it flies lip first through open space", "a sting at the hinge"], "vessel": "no hull is a shell"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 30.0, "attack": "whip", "turn_rate": 6.0,
                   "motion": {"kind": "pulse", "period": 1.0, "kick": 1.9, "glide": 0.8, "glide_turn": 12.0},
                   "feel": "Clap, glide, clap. It goes by jumps, and between jumps it only steers."},
}
