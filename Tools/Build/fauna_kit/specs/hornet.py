"""The Hornet: a waist like a thread, a banded pod, and two pairs of narrow wings swept back.

THE REAL ANIMAL (Vespa): a broad head with big curved lenses and jaws that meet, a short fore body, a waist so thin it seems a mistake, and a fat pod in
bands that ends in the sting. The two wings of a side hook together and beat as one. It hunts, and it nests in hundreds.
THE HYPERSEA'S: N = 2, seen from above. The pod is round, eight staves tied by three rings of prisms, the bands; the sting is where it should be.

PRISMS: 4 in each of three bands (12) + 1 on each fore wing (2) + 1 on each fore body (2) + 1 sting = 17.
MOTION (science): the wings hum, small and quick; the pod pumps along its own length and the limbs trail.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
HUM = {"dir": [1, 0, 0], "amp": 8.0, "waves": 0.2, "pow": 1.3}
PUMP = {"dir": [1, 0, 0], "amp": 1.6, "waves": 0.3}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -12.0], [0, 0, -22.0], [0, 0, -30.0]], girth=(1.6, 0.6), design="core", step=3.0)
pith = K.grown("Pith", "Core", [[0, 0, -30.0], [0, 0, -45.0], [0, 0, -60.0], [0, 0, -78.0]], girth=(0.6, 0.15), design="spar", step=4.0, sway=PUMP)
tails = [pith]
limbs, membranes, prisms = [], [], []
STAVES = 8
for i, a in enumerate(K.angles(STAVES, 45.0)):                                                    # the pod
    limbs.append(K.grown(f"Stave{i}", "Core", [K.polar(0.8, a, -28.6), K.polar(6.6, a, -34.0), K.polar(9.4, a, -43.0), K.polar(7.4, a, -55.0), K.polar(3.2, a, -65.0), K.polar(0.6, a, -71.0)],
                         girth=(0.5, 0.25), design="rib", section=2, step=3.4, sway=PUMP))
membranes += [K.web(f"Stave{i}", f"Stave{(i + 1) % STAVES}", 3) for i in range(STAVES)]
for share in (0.26, 0.46, 0.66):
    for i in range(0, STAVES, 2):
        prisms += K.plates(limbs[i], (share,), (0.6, 4.2, 2.6))
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    W = lambda r, z, a=a: K.lifted(r, a, z, 0.20 * max(0.0, r - 5.0))
    L = lambda r, z, a=a: K.lifted(r, a, z, -K.arch(max(0.0, r - 5.0), 18.0, 6.0, 8.0))
    lens = K.grown(f"Lens{k}", None, [P(1.2, 1.6), P(4.0, 5.0), P(8.0, 4.4), P(8.8, 0.0), P(6.0, -3.6), P(1.4, -3.0)], girth=(0.9, 0.6), design="rib", section=2, step=2.0)
    jaw = K.grown(f"Jaw{k}", f"Lens{k}", [K.along(lens, 0.26)[0], P(5.2, 8.6), P(3.6, 11.2), P(0.6, 11.6)], girth=(1.0, 0.3), design="spar", section=2, sway={"dir": "radial", "amp": 1.0, "waves": 0.3})
    feeler = K.grown(f"Feeler{k}", f"Lens{k}", [K.along(lens, 0.36)[0], P(9.0, 9.4), P(15.0, 12.4), P(21.0, 9.6)], girth=(0.5, 0.35), design="spar", section=2, step=2.4, sway={"dir": [0, 0, 1], "amp": 1.8, "waves": 0.4})
    line = [(0.8, -5.0), (5.4, -6.6), (7.4, -12.0), (5.6, -19.0), (1.4, -23.4)]
    flank = K.grown(f"Flank{k}", "Core", [P(*q) for q in line], girth=(0.8, 0.4), design="rib", section=2, step=2.4)
    limbs += [lens, jaw, feeler, flank, K.keel(k, a, "Core", line, 0.9)]
    fore = K.grown(f"Blade{k}", f"Flank{k}", [K.along(flank, 0.34)[0], W(18.0, -11.0), W(33.0, -18.0), W(46.0, -29.0)], girth=(1.2, 0.4), design="spar", section=2, step=3.2, sway=HUM)
    mid = K.grown(f"Vein{k}", f"Flank{k}", [K.along(flank, 0.46)[0], W(18.0, -18.0), W(32.0, -26.0), W(46.0, -29.0)], girth=(0.5, 0.25), design="spar", section=2, step=3.6, sway=HUM)
    hind = K.grown(f"Vane{k}", f"Flank{k}", [K.along(flank, 0.60)[0], W(14.0, -22.4), W(24.0, -30.0), W(33.0, -38.0)], girth=(0.7, 0.3), design="spar", section=2, step=3.6, sway=dict(HUM, phase=-0.3))
    limbs += [fore, mid, hind]
    membranes += [K.web(fore, mid, 4), K.web(mid, hind, 3)]
    for j, (t, knee, foot) in enumerate(((0.30, (12.0, -3.4), (17.0, 1.0)), (0.62, (12.0, -22.0), (17.0, -31.0)), (0.74, (10.0, -27.0), (16.0, -46.0)))):
        limbs.append(K.grown(f"Trail{k}{j}", f"Flank{k}", [K.along(flank, t)[0], L(*knee), L(*foot)], girth=(0.8, 0.2), design="spar", section=2, step=3.0, sway={"dir": [0, 0, 1], "amp": 1.6, "waves": 0.4, "phase": 1.4 * j}))
    prisms += K.plates(fore, (0.52,), (0.6, 1.8, 4.2)) + K.plates(flank, (0.52,), (0.6, 2.0, 4.0))
membranes += [K.web("Lens0", "Lens1", 5), K.web("Keel0", "Flank0", 3), K.web("Flank0", "Keel1", 3), K.web("Keel1", "Flank1", 3), K.web("Flank1", "Keel0", 3)]
prisms.append(K.sting(pith, -77.6, 7.0))
FORMS = {
    "Time": K.form(limbs, N, "the dart: ribbons off its wing tips.", grow=[("stream", "Blade{k}", 0.97, (0.5, 0.0, -1.0), 38.0)]),
    "Charge": K.form(limbs, N, "the whole nest is awake: a second sting at each side.", grow=[("blade", "Flank{k}", 0.52, (0.9, 0.7, 0.6), 34.0)], bare=["Stave1", "Stave3", "Stave5", "Stave7", "Trail{k}0", "Trail{k}1", "Trail{k}2", "Vein{k}", "Stave0", "Stave4"]),
    "Mass": K.form(limbs, N, "paper and pulp: wings braced to the pod.", grow=[("prop", "Vane{k}", 0.8, (1.0, -0.4, 0.0), 18.0)], struts=[("Vein{k}", 0.6, "Vane{k}", 0.8)]),
    "Space": K.form(limbs, N, "the sentry: threads to the edge of its ground.", grow=[("thread", "Blade{k}", 0.97, (1.0, 0.2, 0.7), 44.0), ("thread", "Vane{k}", 0.97, (0.8, -0.2, -1.0), 42.0)]),
}


SPEC = {
    "species": "Hornet",
    "premise": "A waist like a thread, a fat banded pod and a sting exactly where you expect it. One is a warning. A nest of them is the weather.",
    "role": "predator",
    "symmetry": N,
    "lead": 12.6,
    "sway_hz": 2.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Vespa (the hornets)", "kept": ["a thread of a waist", "a pod in bands", "two wings a side that beat as one", "curved lenses and meeting jaws"],
              "changed": ["two identical faces"], "vessel": "no hull is a hornet"},
    "spindles": [core] + limbs + tails,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 34.0, "mouth_reach": 36.0, "attack": "whip", "turn_rate": 8.0, "feel": "Straight lines and sudden corners. The sting follows you round."},
}
