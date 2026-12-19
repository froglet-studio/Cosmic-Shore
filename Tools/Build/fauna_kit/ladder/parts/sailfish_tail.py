"""SailfishTail: the deep crescent: two tall swept lobes, a concave trailing edge, the stings at the tips.

THE REAL ANIMAL: a sailfish's caudal fin is lunate (a high-aspect crescent, span about a quarter of the body): the
thunniform engine, beating side to side while the body stays stiff (Lindsey 1978). A child draws a deep V.
THE HYPERSEA'S: N = 2 gives the two lobes. Exaggerated: each lobe sweeps out and back nearly to the trunk's sail
height, a thin leading spar and a frond hind edge bowed forward so the notch is deep; the stings trail from the tips.
"""
from _env import K, member

N = 2
prisms, membranes, limbs = [], [], []
beat = {"dir": [1, 0, 0], "amp": 4.0, "waves": 0.5, "pow": 1.4}
keel = K.grown("Keel", None, [[0, 0, 2.4], [0, 0, -5.0], [0, 0, -10.0], [0, 0, -14.0]], girth=(0.7, 0.4), design="core", step=1.8,
               sway={"dir": [1, 0, 0], "amp": 1.6, "waves": 0.5})
for i, z in enumerate((-6.6, -11.0)):
    prisms.append({"name": f"Root{i}", "spindle": "Keel", "kind": "health", "at": [0, 0, z], "size": [1.0, 1.0, 3.0], "axis": [0, 0, 1]})
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    lead = K.grown(f"Lead{k}", "Keel", [P(0.8, -3.0), P(10.0, -6.0), P(24.0, -14.0), P(38.0, -26.0), P(48.0, -40.0)],
                   girth=(0.6, 0.14), design="spar", step=1.6, sway=beat)
    hind = K.grown(f"Hind{k}", "Keel", [P(0.8, -13.5), P(10.0, -14.0), P(22.0, -18.0), P(36.0, -28.0), P(48.0, -40.0)],
                   girth=(0.3, 0.1), design="frond", step=1.6, sway=dict(beat, phase=0.9))
    tip = K.grown(f"Tip{k}", f"Lead{k}", [P(48.0, -40.0), P(50.0, -44.5), P(51.0, -49.0)], girth=(0.2, 0.06), design="whip", step=1.6,
                  sway=dict(beat, amp=1.0))
    limbs += [lead, hind, tip]
    membranes.append({"name": f"Web{k}", "a": f"Lead{k}", "b": f"Hind{k}", "across": 5})
    for i, t in enumerate((0.3, 0.46, 0.62, 0.78, 0.93)):
        at, axis = K.along(lead, t)
        prisms.append({"name": f"Blade{k}_{i}", "spindle": f"Lead{k}", "kind": "health", "at": at, "size": [0.6, 2.0, 3.6], "axis": axis})
    for i, t in enumerate((0.5, 0.8)):
        at, axis = K.along(hind, t)
        prisms.append({"name": f"Edge{k}_{i}", "spindle": f"Hind{k}", "kind": "health", "at": at, "size": [0.5, 1.6, 2.8], "axis": axis})
    prisms.append({"name": f"Sting{k}", "spindle": f"Tip{k}", "kind": "danger", "role": "stinger", "at": P(51.4, -51.6),
                   "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})

PART = member("SailfishTail", N, [keel] + limbs, prisms, membranes,
              premise="The sailfish's deep crescent tail: two tall swept lobes that drive the sprint, a sting at each tip.",
              feel="One hard flick.", rear=14.0, nest=2.4)
