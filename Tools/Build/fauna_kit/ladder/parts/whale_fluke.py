"""WhaleFluke: the flukes: two swept crescents with a notch between, and the whale's two stings at their tips.

THE REAL ANIMAL: a child draws a whale's tail as a wide V with a notch: the flukes. They beat up and down.
THE HYPERSEA'S: N = 2 gives a whale its flukes. Each is a leading spar and a scalloped hind edge with a membrane
between; the stings ride a short line trailing from each tip, the body's last points.
"""
from _env import K, member

N = 2
prisms, membranes, limbs = [], [], []
beat = {"dir": [0, 1, 0], "amp": 4.5, "waves": 0.5, "pow": 1.4}
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -6.0], [0, 0, -13.0], [0, 0, -21.0]], girth=(0.8, 0.4), design="core", step=1.6,
               sway={"dir": [0, 1, 0], "amp": 1.6, "waves": 0.5})
for i, z in enumerate((-8.0, -13.6)):
    prisms.append({"name": f"Stock{i}", "spindle": "Keel", "kind": "health", "at": [0, 0, z], "size": [1.0, 1.0, 3.6], "axis": [0, 0, 1]})
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    lead = K.grown(f"Lead{k}", "Keel", [P(0.8, -6.0), P(11.0, -8.0), P(23.0, -15.0), P(31.0, -25.0), P(33.0, -33.0)],
                   girth=(0.6, 0.16), design="spar", step=1.3, sway=beat)
    hind = K.grown(f"Hind{k}", "Keel", [P(0.8, -19.5), P(9.0, -23.5), P(19.0, -25.0), P(28.0, -28.0), P(33.0, -33.0)],
                   girth=(0.32, 0.1), design="frond", step=1.4, sway=dict(beat, phase=0.9))
    tip = K.grown(f"Tip{k}", f"Lead{k}", [P(33.0, -33.0), P(33.6, -37.0), P(33.6, -41.0)], girth=(0.2, 0.06), design="whip", step=1.4,
                  sway=dict(beat, amp=1.0))
    limbs += [lead, hind, tip]
    membranes.append({"name": f"Web{k}", "a": f"Lead{k}", "b": f"Hind{k}", "across": 6})
    for i, t in enumerate((0.26, 0.4, 0.54, 0.68, 0.82, 0.95)):
        at, axis = K.along(lead, t)
        prisms.append({"name": f"Blade{k}_{i}", "spindle": f"Lead{k}", "kind": "health", "at": at, "size": [0.6, 2.2, 3.2], "axis": axis})
    for i, t in enumerate((0.45, 0.75)):
        at, axis = K.along(hind, t)
        prisms.append({"name": f"Edge{k}_{i}", "spindle": f"Hind{k}", "kind": "health", "at": at, "size": [0.5, 1.6, 2.8], "axis": axis})
    prisms.append({"name": f"Sting{k}", "spindle": f"Tip{k}", "kind": "danger", "role": "stinger", "at": P(33.6, -43.6),
                   "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})

PART = member("WhaleFluke", N, [keel] + limbs, prisms, membranes,
              premise="The whale's flukes: the wide notched tail that drives it, a sting trailing from each tip.",
              feel="One great beat.", rear=21.0, nest=2.6)
