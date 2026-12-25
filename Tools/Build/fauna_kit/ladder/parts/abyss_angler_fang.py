"""AbyssAnglerFang: one needle fang of the Lantern Maw: a long flat blade, thick at its root in the jaw's rim and
drawn out to a point, its crystal seated in the rim where the tooth is rooted.

THE REAL ANIMAL (Melanocetus): the jaws carry rows of long, slender, needle-sharp teeth that are depressible: they
fold inward to let prey in and stand up to stop it getting out (Pietsch 2009, Oceanic Anglerfishes; from memory, not
looked up). The longest stand at the front of the lower jaw.
THE HYPERSEA'S: each fang is its own crystal, so the maw's teeth are what it loses first and grows back first. The
blade lies in one plane (the member's own y); the colony turns that plane to the icon plane so every fang shows its
full length in profile. Its crystal is at the root and the blade trails it, pointing into the gape.
"""
from _env import K, member

N = 2
L = 16.0           # root to point, at scale 1
W = 0.95           # the blade's half-width at its thickest
prisms, membranes, limbs = [], [], []
bite = {"dir": "radial", "amp": 0.25, "waves": 0.3, "pow": 1.4}
core = K.grown("Core", None, [[0, 0, -1.4], [0, 0, -6.0], [0, 0, -11.0], [0, 0, -L]], girth=(1.1, 0.12), design="spar", step=1.4,
               sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.3, "pow": 1.5})
limbs.append(core)
for k, a in enumerate(K.angles(N, phase=90.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    edge = K.grown(f"Edge{k}", "Core", [[0, 0, -1.6], P(1.3, -2.6), P(W, -5.0), P(1.25, -9.0), P(0.6, -13.0), [0, 0, -L + 0.2]],
                   girth=(0.55, 0.12), design="rib", section=2, step=1.2, sway=dict(bite, phase=0.2 * k))
    limbs.append(edge)
    membranes.append({"name": f"Blade{k}", "a": "Core", "b": f"Edge{k}", "across": 2})
    for i, t in enumerate((0.34, 0.56, 0.76)):
        at, axis = K.along(edge, t)
        prisms.append({"name": f"Root{k}{i}", "spindle": edge["name"], "kind": "health", "at": at, "size": [0.5, 0.7, 2.2], "axis": axis})
for i, t in enumerate((0.9,)):
    at, axis = K.along(core, t)
    prisms.append({"name": f"Point{i}", "spindle": "Core", "kind": "health", "at": at, "size": [0.5, 0.5, 2.0], "axis": axis})

PART = member("AbyssAnglerFang", N, limbs, prisms, membranes,
              premise="A needle fang of the Lantern Maw: a long flat blade rooted in the rim, pointing into the gape.",
              feel="It folds in to let prey pass and stands to hold it.", rear=L)
