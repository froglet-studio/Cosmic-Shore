"""LionsmaneMane: the lion's mane itself: the four frilled oral arms that hang from the middle of the bell.

THE REAL ANIMAL: from the centre of Cyanea capillata's bell hang four oral arms round the mouth: broad curtains of
tissue folded over and over, so a mass of frills sits close under the bell, shorter than the tentacles; prey caught
on the tentacles is passed up to them (from memory, not looked up: Russell 1970; the name is for this mane).
THE HYPERSEA'S: four arms round a short stalk (N = 4); each arm a ruffled leading edge and a ruffled hind edge with
a curtain between, flaring a little out from the axis and back.
"""
from _env import K, member

N = 4
L = 44.0
prisms, membranes, limbs = [], [], []
billow = {"dir": "tangent", "amp": 2.2, "waves": 0.8, "pow": 1.0}
stalk = K.grown("Stalk", None, [[0, 0, 2.6], [0, 0, -6.0], [0, 0, -12.0], [0, 0, -18.0]], girth=(1.4, 1.0), design="core", step=1.8,
                sway={"dir": [0, 1, 0], "amp": 0.6, "waves": 0.4})
for k, a in enumerate(K.angles(N, phase=45.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, d, a=a: K.polar(r, a + d, z)
    lead = K.grown(f"Fold{k}", "Stalk", [P(1.2, -2.0), Q(7.0, -6.0, 0.25), Q(12.0, -16.0, -0.2), Q(15.0, -28.0, 0.25), Q(15.0, -L, -0.1)],
                   girth=(1.2, 2.6), design="frill", step=2.2, sway=billow)
    hind = K.grown(f"Hem{k}", "Stalk", [P(1.2, -10.0), Q(4.0, -18.0, -0.3), Q(6.0, -28.0, 0.3), Q(8.0, -38.0, -0.25), Q(10.0, -L - 2.0, 0.1)],
                   girth=(1.0, 2.2), design="frill", step=2.2, sway=dict(billow, phase=0.5))
    limbs += [lead, hind]
    membranes.append({"name": f"Curtain{k}", "a": f"Fold{k}", "b": f"Hem{k}", "across": 4})
    for i, t in enumerate((0.3, 0.55, 0.8)):
        at, axis = K.along(lead, t)
        prisms.append({"name": f"Frill{k}_{i}", "spindle": f"Fold{k}", "kind": "health", "at": at, "size": [0.8, 3.0, 4.4], "axis": axis})
    at, axis = K.along(hind, 0.7)
    prisms.append({"name": f"Hem{k}", "spindle": f"Hem{k}", "kind": "health", "at": at, "size": [0.8, 2.6, 4.0], "axis": axis})

PART = member("LionsmaneMane", N, [stalk] + limbs, prisms, membranes,
              premise="The lion's mane: four frilled curtains of oral arm under the bell.",
              feel="A slow billow of frills.", rear=18.0)
