"""The Siphon: a man o' war: a clear bladder with a pleated sail along it, a knot of blue under it, and a curtain of coiled lines.

THE REAL ANIMAL (Physalia physalis): not one animal but a colony: a gas float drawn out to a point, a crimped crest it can raise as a sail, clusters of feeding mouths, and beaded
fishing lines that hang far below and pull up in tight coils.
THE HYPERSEA'S: N = 2, the float lies ACROSS the way it drifts, crimped sail ahead and lines streaming behind, which is how it is always drawn from the side. (Until 2026-12-24 it was three stems.)

PRISMS: 1 on the axis, 4 on each side + 1 sting = 10, the count and sizes it always had.
MOTION: it drifts; the lines ripple long after.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 22.0
SWAY = {"dir": [0, 1, 0], "amp": 3.0, "waves": 1.2, "pow": 1.3}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -15.0], [0, 0, -LONG]], girth=(1.2, 0.5), design="core", step=2.4)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 28.0], [0, 0, -LONG - 42.0]], girth=(0.4, 0.1), design="whip", sway=dict(SWAY, amp=2.0))
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    top = K.grown(f"Top{k}", None, [P(0.3, 1.8), P(0.3, 5.4), P(6.0, 5.2), P(12.0, 4.0), P(17.0, 1.8), P(21.0, 0.6), P(25.0, 2.2)], girth=(1.4, 0.8), design="rib", section=2, step=1.9)
    under = K.grown(f"Under{k}", "Core", [P(0.3, -7.6), P(6.0, -7.2), P(12.0, -5.8), P(17.0, -3.4), P(21.0, -1.6), P(25.0, 2.2)], girth=(1.4, 0.8), design="rib", section=2, step=1.9)
    pleats = [P(0.3, 5.6), P(0.3, 12.6)]
    for j in range(1, 11):                                                         # the sail on top, crimped all along
        r = 1.7 * j
        pleats.append(P(r, K.rz(K.along(top, 0.18 + 0.056 * j)[0])[1] + (7.4 if j % 2 == 0 else 5.0) * math.cos(r / 13.2)))
    pleats.append(K.along(top, 0.80)[0])
    sail = K.grown(f"Sail{k}", f"Top{k}", pleats, girth=(1.1, 0.8), design="rib", section=2, step=1.4)
    limbs += [top, under, sail]
    membranes += [K.web(top, under, 4), K.web(sail, top, 2)]
    limbs += [K.hoop(f"Bulge{k}_{j}", host, a, z, 0.36, (0.9, 0.8), 2.4) for j, (host, z) in enumerate(((top, 3.4), (top, 0.8), (under, -4.6)))]          # the float is a bag of gas
    for j, (share, long, swing) in enumerate(((0.05, 52.0, 1.0), (0.17, 26.0, 2.0), (0.30, 42.0, 3.0), (0.44, 18.0, 3.0), (0.56, 31.0, 4.0))):    # fishing lines, long and short by turns
        r0, z0 = K.rz(K.along(under, share)[0])
        pts, steps = [P(r0, z0)], max(6, round(long / 3.6))
        for i in range(1, steps + 1):
            u = i / steps
            pts.append(P(max(0.4, r0 + swing * u + (1.3 if i % 2 else -1.3) * min(1.0, 2.0 * u)), z0 - long * u))
        line = K.grown(f"Line{k}_{j}", f"Under{k}", pts, girth=(0.9, 0.35), design="rib", section=2, step=2.1, sway=dict(SWAY, phase=0.4 * j))
        limbs.append(line)
        if j in (0, 2, 4):
            prisms += K.plates(line, (0.50,), (0.5, 1.2, 3.2))
    for j, share in enumerate((0.11, 0.24, 0.37)):                                 # the feeding mouths, a row of bulbs under the float
        r, z = K.rz(K.along(under, share)[0])
        limbs.append(K.grown(f"Mouth{k}_{j}", f"Under{k}", [P(r, z), P(r - 1.3, z - 2.6), P(r, z - 5.0), P(r + 1.3, z - 2.6), P(r, z)], girth=(1.2, 1.2), design="rib", section=2, step=1.4))
    prisms += K.plates(under, (0.62,), (0.5, 1.2, 3.2))
prisms += K.plates(core, (0.55,), (0.5, 1.2, 3.2))
prisms.append(K.sting(tail, -LONG - 41.6, 6.0))
K.stout_all(["Line#_#"], limbs, membranes, N, (1.4, 1.0), every=6.0)          # wide enough to see in the game
SKIN = ["Sail{k}", "Mouth{k}_0", "Mouth{k}_1", "Mouth{k}_2", "Line{k}_0", "Line{k}_1", "Line{k}_3"]
FORMS = {
    "Time": K.form(limbs, N, "the squall: a quick bright fringe on a slow thing.", grow=[("stream", "Top{k}", 0.97, (0.5, 0.0, -1.0), 22.0)]),
    "Charge": K.form(limbs, N, "the sting you never saw.", grow=[("blade", "Top{k}", 0.86, (0.8, 0.0, 0.8), 9.0)], thorns=["Line{k}_4"], bare=SKIN),
    "Mass": K.form(limbs, N, "the flagship: full sail, and a town underneath.", grow=[("prop", "Under{k}", 0.70, (0.5, 0.0, -0.9), 8.0)]),
    "Space": K.form(limbs, N, "the abyss: lines that go down past the light.", grow=[("thread", "Line{k}_4", 0.95, (0.3, 0.0, -1.0), 26.0)]),
}


SPEC = {
    "species": "Siphon",
    "premise": "A clear bladder with a pleated sail, a knot of mouths and a curtain of coiled lines. It is for dread: a slow bright thing you notice after you have crossed its strings.",
    "role": "predator",
    "symmetry": N,
    "sway_hz": 0.35,
    "lead": 13.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Siphonophorae (Physalia, Apolemia, Praya)", "kept": ["the gas float drawn to a point", "the crimped sail", "clusters of mouths", "coiled fishing lines"],
              "changed": ["it drifts sail first: no up", "both ends of the float are drawn to a point"],
              "vessel": "no hull is this"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 19.0, "mouth_reach": 44.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.2,
                   "suction": {"shape": "all"}, "body_radius": 22.0, "aim_cone": 180.0,
                   "feel": "It drifts: slow to turn, slow to stop. Hold RT and the curtains eat on every side, far out."},
}
