"""The Water Strider: a sliver of a body on four enormous thin oars.

THE REAL ANIMAL (Gerridae): it stands on the skin of the water, which dents under each foot and does not break. The middle pair rows, the hind pair steers, and
the short front pair holds what it caught.
THE HYPERSEA'S: N = 2, seen from above. A needle of a trunk; the oars rise to a knee and come down to a ring, the dent each foot makes.

PRISMS: 3 on each rowing oar (6) + 2 on each steering oar (4) + 3 down the back + 1 sting = 14.
MOTION (science): the middle pair rows together in short strokes; the rest is still.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -16.0], [0, 0, -32.0], [0, 0, -46.0]], girth=(1.4, 0.8), design="core", step=3.6)
tail = K.grown("Tail", "Core", [[0, 0, -46.0], [0, 0, -56.0], [0, 0, -68.0]], girth=(0.6, 0.15), design="spar", step=3.6)
tails = [tail]
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    line = [(0.8, -4.0), (3.4, -8.0), (4.4, -18.0), (3.6, -30.0), (2.0, -40.0), (0.6, -46.0)]
    flank = K.grown(f"Flank{k}", "Core", [P(*q) for q in line], girth=(0.7, 0.4), design="rib", section=2, step=2.8)
    brow = K.grown(f"Brow{k}", None, [P(1.2, -2.4), P(4.0, -3.4), P(4.4, 0.6), P(2.4, 4.4), P(0.3, 6.0)], girth=(0.8, 0.5), design="rib", section=2, step=2.0)
    limbs += [flank, brow, K.keel(k, a, "Core", line, 0.8)]
    limbs.append(K.grown(f"Feeler{k}", f"Brow{k}", [K.along(brow, 0.72)[0], P(6.4, 8.6), P(9.0, 14.6)], girth=(0.5, 0.15), design="spar", section=2, step=3.0))
    limbs.append(K.grown(f"Clasp{k}", f"Flank{k}", [K.along(flank, 0.14)[0], K.lifted(10.0, a, -4.0, 2.0), K.lifted(12.0, a, 4.0, 0.0), K.lifted(8.6, a, 11.0, -1.0)], girth=(1.1, 0.4), design="spar", section=2, step=2.8))
    for tag, t, reach, z, back, amp, shares in (("Oar", 0.34, 58.0, -14.0, -6.0, 6.0, (0.16, 0.32, 0.50)), ("Rudder", 0.50, 44.0, -20.0, -44.0, 1.6, (0.24, 0.46))):
        root = K.along(flank, t)[0]
        r0, z0 = K.rz(root)
        row = {"dir": [0, 0, 1], "amp": amp, "waves": 0.12, "pow": 1.3, "phase": 0.0 if tag == "Oar" else 1.5}
        pts = [root] + [K.lifted(r0 + (reach - r0) * s, a, z0 + back * s ** 1.4, K.arch(s, 1.0, 13.0, 9.0)) for s in (0.2, 0.42, 0.7, 1.0)]
        oar = K.grown(f"{tag}{k}", f"Flank{k}", pts, girth=(1.7, 0.4), design="spar", section=2, step=3.4, sway=row)
        limbs.append(oar)
        prisms += K.plates(oar, shares, (0.6, 1.8, 4.6))
        for j, size in enumerate((4.0, 7.6)):                                              # the dent under each foot
            zf = z0 + back
            pts = [K.lifted(reach + size * math.cos(q), a, zf + size * math.sin(q), -9.0 + 0.9 * j) for q in (0.0, 0.9, 1.8, 2.7, 3.6, 4.5, 5.4, 6.2)]
            limbs.append(K.grown(f"{tag}Dent{k}{j}", f"{tag}{k}", [K.along(oar, 1.0)[0]] + pts, girth=(0.5, 0.4), design="rib", section=2, step=3.0, sway=row))
membranes += [K.web("Brow0", "Brow1", 3), K.web("Keel0", "Flank0", 2), K.web("Flank0", "Keel1", 2), K.web("Keel1", "Flank1", 2), K.web("Flank1", "Keel0", 2)]
prisms += K.plates(core, (0.34, 0.56, 0.78), (0.8, 3.0, 5.4))
prisms.append(K.sting(tail, -67.6, 5.0))
K.stout_all(["Rudder#", "Oar#"], limbs, membranes, N, (1.8, 1.4), every=5.0)          # wide enough to see in the game
FORMS = {
    "Time": K.form(limbs, N, "one long skate: ribbons off its steering oars.", grow=[("stream", "Rudder{k}", 0.72, (0.8, 0.1, -1.0), 34.0)]),
    "Charge": K.form(limbs, N, "a spike at each knee.", grow=[("blade", "Oar{k}", 0.42, (0.3, 1.0, 0.4), 28.0)], bare=["OarDent{k}1", "RudderDent{k}1", "Feeler{k}"]),
    "Mass": K.form(limbs, N, "a raft: oar braced to oar.", grow=[("prop", "Rudder{k}", 0.9, (1.0, 0.0, -0.4), 16.0)], struts=[("Oar{k}", 0.6, "Rudder{k}", 0.6)]),
    "Space": K.form(limbs, N, "wider water.", grow=[("thread", "Oar{k}", 0.97, (1.0, 0.1, 0.2), 36.0), ("thread", "Rudder{k}", 0.97, (0.9, 0.0, -0.5), 34.0)]),
}


SPEC = {
    "species": "WaterStrider",
    "premise": "A sliver of a body on four enormous thin oars, a ring spreading under each foot. It stands on what everyone else falls through.",
    "role": "predator",
    "symmetry": N,
    "lead": 14.6,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Gerridae (the water striders)", "kept": ["four long oars", "a needle of a body", "short front claspers", "the dents in the water"],
              "changed": ["two identical faces", "a sting behind"], "vessel": "no hull is a water strider"},
    "spindles": [core] + limbs + tails,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 33.0, "mouth_reach": 60.0, "attack": "whip", "turn_rate": 6.5, "feel": "Stroke and skate. It never quite stops."},
}
