"""The Horsefly: a head that is nearly all lens, a stout blunt pod, and two broad wings held out in a still delta.

THE REAL ANIMAL (Tabanus): two huge banded lenses that meet in the middle, wider than the body behind them; short feelers like thorns; one pair of
clear wings set flat and swept back in an arrowhead when it rests. It sits quite still for an hour, and then it is somewhere else.
THE HYPERSEA'S: N = 2, seen from above. One wing a side (a fly has two, not four), a small club behind each where the second wing used to be.

PRISMS: 3 bands of 4 round the pod (12) + 1 on each wing (2) + 1 on each lens (2) + 1 sting = 17.
MOTION (science): almost none. The wings only settle; the pod breathes along its length.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
SETTLE = {"dir": [1, 0, 0], "amp": 1.4, "waves": 0.2, "pow": 1.4}
BREATHE = {"dir": [1, 0, 0], "amp": 0.8, "waves": 0.2}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -18.0], [0, 0, -25.0]], girth=(1.8, 0.8), design="core", step=3.0)
pith = K.grown("Pith", "Core", [[0, 0, -25.0], [0, 0, -40.0], [0, 0, -56.0], [0, 0, -72.0]], girth=(0.7, 0.15), design="spar", step=4.0, sway=BREATHE)
limbs, membranes, prisms = [], [], []
STAVES = 8
for i, a in enumerate(K.angles(STAVES, 45.0)):                                                    # the pod: wide at once, blunt behind
    limbs.append(K.grown(f"Stave{i}", "Core", [K.polar(0.8, a, -20.0), K.polar(8.6, a, -23.0), K.polar(11.4, a, -33.0), K.polar(10.6, a, -45.0), K.polar(6.4, a, -56.0), K.polar(0.6, a, -61.0)],
                         girth=(0.5, 0.3), design="rib", section=2, step=4.6, sway=BREATHE))
membranes += [K.web(f"Stave{i}", f"Stave{(i + 1) % STAVES}", 3) for i in range(STAVES)]
for share in (0.32, 0.52, 0.72):
    for i in range(0, STAVES, 2):
        prisms += K.plates(limbs[i], (share,), (0.6, 5.0, 2.4))
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    W = lambda r, z, a=a: K.lifted(r, a, z, 0.16 * max(0.0, r - 6.0))
    L = lambda r, z, a=a: K.lifted(r, a, z, -K.arch(max(0.0, r - 6.0), 16.0, 5.0, 8.0))
    lens = K.grown(f"Lens{k}", None, [P(1.2, -2.7), P(6.6, -5.6), P(12.6, -5.0), P(14.6, 0.6), P(11.4, 6.6), P(5.0, 8.6), P(0.5, 6.4)], girth=(1.1, 0.8), design="rib", section=2, step=2.2)
    inner = K.grown(f"Facet{k}", None, [P(1.4, -1.8), P(5.0, -3.0), P(9.2, -2.6), P(10.6, 0.4), P(8.8, 3.6), P(4.6, 5.0), P(0.6, 4.2)], girth=(0.5, 0.4), design="rib", section=2, step=2.6)
    feeler = K.grown(f"Feeler{k}", f"Lens{k}", [K.along(lens, 0.90)[0], P(3.4, 11.4), P(5.4, 14.4)], girth=(0.8, 0.15), design="spar", section=2, step=2.0)
    line = [(0.8, -5.0), (8.4, -7.0), (10.4, -12.0), (8.4, -18.0), (1.4, -21.0)]
    flank = K.grown(f"Flank{k}", "Core", [P(*q) for q in line], girth=(0.9, 0.5), design="rib", section=2, step=2.4)
    limbs += [lens, inner, feeler, flank, K.keel(k, a, "Core", line, 0.9)]
    fore = K.grown(f"Blade{k}", f"Flank{k}", [K.along(flank, 0.40)[0], W(20.0, -15.0), W(33.0, -30.0), W(41.0, -52.0), W(39.0, -62.0)], girth=(1.3, 0.4), design="spar", section=2, step=4.2, sway=SETTLE)
    mid = K.grown(f"Vein{k}", f"Flank{k}", [K.along(flank, 0.50)[0], W(18.0, -26.0), W(28.0, -44.0), W(34.0, -65.0)], girth=(0.5, 0.3), design="spar", section=2, step=5.0, sway=SETTLE)
    hind = K.grown(f"Vane{k}", f"Flank{k}", [K.along(flank, 0.62)[0], W(14.0, -32.0), W(17.0, -48.0), W(24.0, -62.0)], girth=(0.7, 0.3), design="spar", section=2, step=5.0, sway=SETTLE)
    limbs += [fore, mid, hind]
    membranes += [K.web(lens, inner, 3), K.web(fore, mid, 4), K.web(mid, hind, 3)]
    for j, (t, knee, foot) in enumerate(((0.28, (15.0, -2.0), (20.0, 7.0)), (0.52, (17.0, -8.0), (25.0, -5.0)))):
        limbs.append(K.grown(f"Stride{k}{j}", f"Flank{k}", [K.along(flank, t)[0], L(*knee), L(*foot)], girth=(0.9, 0.25), design="spar", section=2, step=3.0))
    prisms += K.plates(fore, (0.45,), (0.6, 2.0, 5.0)) + K.plates(flank, (0.5,), (0.6, 2.4, 4.0))
membranes += [K.web("Facet0", "Facet1", 3), K.web("Keel0", "Flank0", 3), K.web("Flank0", "Keel1", 3), K.web("Keel1", "Flank1", 3), K.web("Flank1", "Keel0", 3)]
prisms.append(K.sting(pith, -71.6, 7.0))
FORMS = {
    "Time": K.form(limbs, N, "gone before the slap: a ribbon off each wing tip.", grow=[("stream", "Blade{k}", 0.97, (0.4, 0.0, -1.0), 40.0)]),
    "Charge": K.form(limbs, N, "the bite: a blade beside each lens.", grow=[("blade", "Flank{k}", 0.40, (0.9, 0.6, 0.6), 34.0)], bare=["Stave1", "Stave3", "Stave5", "Stave7", "Vein{k}", "Stride{k}0", "Stride{k}1", "Stave0", "Stave4", "Facet{k}", "Feeler{k}"]),
    "Mass": K.form(limbs, N, "the stout one: its wings braced where they sit.", grow=[("prop", "Vane{k}", 0.8, (1.0, -0.3, 0.0), 18.0)], struts=[("Vein{k}", 0.6, "Vane{k}", 0.8)]),
    "Space": K.form(limbs, N, "the watcher: threads to everything that might move.", grow=[("thread", "Blade{k}", 0.97, (1.0, 0.2, 0.6), 44.0), ("thread", "Vane{k}", 0.97, (0.7, -0.2, -1.0), 42.0)]),
}
SPEC = {
    "species": "Horsefly",
    "premise": "Nearly all lens, on a stout blunt pod with two clear wings held flat. It sits perfectly still, and then it is somewhere else.",
    "role": "predator", "symmetry": N, "lead": 15.4, "sway_hz": 0.5, "steering_up": "carried", "mouth": "front",
    "clade": {"real": "Tabanus (the horseflies)", "kept": ["lenses wider than the body", "one pair of wings, not two", "a delta at rest", "a blunt banded pod"],
              "changed": ["two identical faces"], "vessel": "no hull is a fly"},
    "spindles": [core] + limbs + [pith], "membranes": membranes, "prisms": prisms, "elements": K.elements(prisms), "forms": FORMS,
    "possession": {"top_speed": 36.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 9.0, "feel": "Wait. Wait. Now."},
}
