"""SunfishPec: the Moon Mola's two small pectoral fins, one on each flat face just behind the lens, rounded paddles
swept back along the flank.

THE REAL ANIMAL (Mola mola): small rounded pectoral fins sit low on the flanks behind the gill opening; they are
small for the body and used for trim (from memory, not looked up).
THE HYPERSEA'S: across the icon plane (the member's own x), so from above they are the two paddles of a fish, and
from the side they lie along the moon's face.
"""
from _env import K, member

N = 2
prisms, membranes, limbs = [], [], []
keel = K.grown("Keel", None, [[0, 0, 1.6], [0, 0, -1.6], [0, 0, -3.6]], girth=(0.6, 0.5), design="rib", step=1.4,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.3})
paddle = {"dir": [0, 1, 0], "amp": 1.4, "waves": 0.4, "pow": 1.4}
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    lead = K.grown(f"Paddle{k}", "Keel", [P(1.0, -0.4), P(5.6, -1.4), P(8.0, -3.4), P(9.4, -7.0), P(9.4, -10.6)],
                   girth=(0.5, 0.4), design="spar", step=1.3, sway=paddle)
    hind = K.grown(f"PaddleHind{k}", "Keel", [P(1.0, -2.6), P(5.4, -3.6), P(6.6, -6.4), P(7.6, -9.4), P(9.4, -10.6)],
                   girth=(0.35, 0.3), design="vein", step=1.5, sway=dict(paddle, phase=0.5))
    limbs += [lead, hind]
    membranes.append({"name": f"Web{k}", "a": f"Paddle{k}", "b": f"PaddleHind{k}", "across": 3})
    for i, t in enumerate((0.55, 0.85)):
        at, axis = K.along(lead, t)
        prisms.append({"name": f"Paddle{k}_{i}", "spindle": f"Paddle{k}", "kind": "health", "at": at, "size": [0.5, 1.8, 2.8], "axis": axis})

PART = member("SunfishPec", N, [keel] + limbs, prisms, membranes,
              premise="The Moon Mola's two small paddles, one on each flat face, trimming its slow drift.",
              feel="A small quick scull.", rear=3.6, nest=0.0)
