"""GreatHammerheadTail: the caudal fin as a tall crescent, and the shark's two stings at its tips.

THE REAL ANIMAL: a hammerhead's tail is heterocercal, the upper lobe much longer, swept back in a sickle; it drives
the shark with a side-to-side beat (any shark text).
THE HYPERSEA'S: with no up the two lobes are equal, a clean lunate crescent (the small hammerhead's ROUND 6 choice);
it lies in the ICON PLANE with the hammer and pectorals. The stings trail from the lobes' tips, the body's last points.
"""
from _env import K, member

N = 2
prisms, membranes, limbs = [], [], []
beat = {"dir": [0, 1, 0], "amp": 4.5, "waves": 0.5, "pow": 1.4}
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -6.0], [0, 0, -12.0], [0, 0, -18.0]], girth=(0.7, 0.35), design="core", step=1.6,
               sway={"dir": [0, 1, 0], "amp": 1.6, "waves": 0.5})
for i, z in enumerate((-6.6, -9.8, -13.0, -16.2)):
    prisms.append({"name": f"Stock{i}", "spindle": "Keel", "kind": "health", "at": [0, 0, z], "size": [1.0, 1.0, 3.0], "axis": [0, 0, 1]})
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    lead = K.grown(f"Lobe{k}", "Keel", [P(0.8, -4.0), P(10.0, -8.0), P(20.0, -15.0), P(29.0, -26.0), P(35.0, -40.0)],
                   girth=(0.6, 0.14), design="spar", step=1.3, sway=beat)
    hind = K.grown(f"LobeHind{k}", "Keel", [P(0.8, -15.0), P(9.0, -20.0), P(18.0, -26.0), P(27.0, -32.0), P(35.0, -40.0)],
                   girth=(0.32, 0.1), design="frond", step=1.4, sway=dict(beat, phase=0.9))
    tip = K.grown(f"Tip{k}", f"Lobe{k}", [P(35.0, -40.0), P(35.6, -44.0), P(35.6, -48.0)], girth=(0.2, 0.06), design="whip", step=1.4,
                  sway=dict(beat, amp=1.0))
    limbs += [lead, hind, tip]
    membranes.append({"name": f"Web{k}", "a": f"Lobe{k}", "b": f"LobeHind{k}", "across": 6})
    for i, t in enumerate((0.3, 0.46, 0.62, 0.78, 0.94)):
        at, axis = K.along(lead, t)
        prisms.append({"name": f"Blade{k}_{i}", "spindle": f"Lobe{k}", "kind": "health", "at": at, "size": [0.6, 2.2, 3.2], "axis": axis})
    for i, t in enumerate((0.5, 0.8)):
        at, axis = K.along(hind, t)
        prisms.append({"name": f"Edge{k}_{i}", "spindle": f"LobeHind{k}", "kind": "health", "at": at, "size": [0.5, 1.6, 2.8], "axis": axis})
    prisms.append({"name": f"Sting{k}", "spindle": f"Tip{k}", "kind": "danger", "role": "stinger", "at": P(35.6, -50.6),
                   "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})

PART = member("GreatHammerheadTail", N, [keel] + limbs, prisms, membranes,
              premise="The hammerhead's crescent tail: the beat that drives it, a sting trailing from each tip.",
              feel="One hard sweep.", rear=18.0, nest=2.6)
