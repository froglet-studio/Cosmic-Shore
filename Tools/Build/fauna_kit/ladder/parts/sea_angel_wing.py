"""SeaAngelWing: one of the halo angel's two wings (the parapodium): a broad rounded paddle on a narrow root, a spar
down its middle and a rim either side, one clear skin between (no veins: veins read as an insect's wing).

THE REAL ANIMAL (Clione limacina): the foot is drawn out into two wing-like parapodia at the neck, thin muscular lobes
that the animal rows through the water in a figure of eight, both wings together, so it seems to fly (Satterlie and
Spencer 1985, J. Exp. Biol. 116:205, on Clione swimming; from memory, not looked up). A child draws: two rounded
wings either side of the neck.
THE HYPERSEA'S: each wing is a member set facing in to the body, crystal at the root; its paddle lies in the icon
plane (the member's own x, which the colony sets along the travel axis), narrow at the neck and swelling to a broad
round end. Exaggerated: wider than the trunk and, with its tip, longer than the trunk is wide five times over.
"""
from _env import K, member

N = 2
L = 64.0
prisms, membranes, limbs = [], [], []
row = {"dir": [1, 0, 0], "amp": 1.6, "waves": 0.5, "pow": 1.4}
spar = K.grown("Spar", None, [[0, 0, 2.0], [0, 0, -20.0], [0, 0, -44.0], [0, 0, -L]], girth=(1.0, 0.6), design="spar", step=3.2, sway=row)
limbs.append(spar)
RIM = [(1.0, 1.6), (9.0, 1.4), (15.6, -2.4), (19.6, -11.0), (22.8, -24.0), (24.6, -38.0), (25.0, -50.0), (20.0, -59.0), (8.0, -L), (0.0, -L - 0.5)]
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    names = ["Spar"]
    rim = K.grown(f"Rim{k}", "Spar", [P(r, z) for r, z in RIM], girth=(0.6, 0.4), design="spar", step=3.0, sway=dict(row, phase=0.7))
    limbs.append(rim)
    names.append(rim["name"])
    for i, t in enumerate((0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9)):
        at, axis = K.along(rim, t)
        prisms.append({"name": f"Rim{k}_{i}", "spindle": rim["name"], "kind": "health", "at": at, "size": [0.6, 2.4, 3.6], "axis": axis})
    for j in range(len(names) - 1):
        membranes.append({"name": f"Web{k}{j}", "a": names[j], "b": names[j + 1], "across": 3})
for i, t in enumerate((0.45, 0.75)):
    at, axis = K.along(spar, t)
    prisms.append({"name": f"Spar{i}", "spindle": "Spar", "kind": "health", "at": at, "size": [0.6, 2.2, 3.2], "axis": axis})

PART = member("SeaAngelWing", N, limbs, prisms, membranes,
              premise="A wing of the halo angel: a broad round paddle on a narrow root, rowed in a figure of eight.",
              feel="A deep, even stroke, both wings together.", rear=L - 6.0, nest=1.0)
