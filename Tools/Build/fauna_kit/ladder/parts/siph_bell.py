"""SiphBell: a station of the swimming column: two swimming bells (nectophores) on opposite sides of the stem.

THE REAL ANIMAL: behind the float a siphonophore carries a column of swimming bells: medusae that do nothing but
pulse. Each is a cup that squeezes a jet out of its mouth; the young small ones near the float turn the colony,
the old large ones at the column's base drive it (Costello et al. 2015).
THE HYPERSEA'S: the two bells are the body's N = 2; each is four ribs from the stem to a mouth that faces out and
back, skinned. The colony turns each station a quarter round, so the column has four rows.
"""
from _env import K, member

N = 2
prisms, membranes, ribs = [], [], []
pulse = {"dir": "radial", "amp": 1.4, "waves": 0.5}
stem = K.grown("Stem", None, [[0, 0, 2.6], [0, 0, -5.0], [0, 0, -12.0], [0, 0, -19.0]], girth=(0.7, 0.6), design="core", step=1.6,
               sway={"dir": [1, 0, 0], "amp": 0.8, "waves": 0.5})
for i, z in enumerate((-7.0, -11.6, -16.2)):
    prisms.append({"name": f"Node{i}", "spindle": "Stem", "kind": "health", "at": [0, 0, z], "size": [1.2, 1.2, 3.4], "axis": [0, 0, 1]})
for k, a in enumerate(K.angles(N, phase=0.0)):
    r = K.polar(1.0, a, 0.0)                    # out from the stem
    t = [-r[1], r[0], 0.0]                      # across
    pt = lambda out, across, z: [r[0] * out + t[0] * across, r[1] * out + t[1] * across, z]
    shapes = {
        "Fore": [pt(1.0, 0, -2.0), pt(8.0, 0, -0.5), pt(15.0, 0, -4.0), pt(19.0, 0, -11.0)],        # the bell's outer wall
        "Left": [pt(1.0, 0, -2.0), pt(6.0, 6.5, -5.0), pt(11.5, 8.0, -11.0), pt(15.0, 6.0, -16.0)],
        "Aft": [pt(1.0, 0, -2.0), pt(3.4, 0, -8.0), pt(7.0, 0, -15.0), pt(11.5, 0, -20.0)],          # the wall along the stem
        "Right": [pt(1.0, 0, -2.0), pt(6.0, -6.5, -5.0), pt(11.5, -8.0, -11.0), pt(15.0, -6.0, -16.0)],
    }
    order = ["Fore", "Left", "Aft", "Right"]
    for j, nm in enumerate(order):
        limb = K.grown(f"{nm}{k}", "Stem", shapes[nm], girth=(0.34, 0.2), design="rib", step=1.5, sway=dict(pulse, phase=0.3 * j))
        ribs.append(limb)
        membranes.append({"name": f"Bell{k}_{j}", "a": f"{nm}{k}", "b": f"{order[(j + 1) % 4]}{k}", "across": 3})
    for nm, ts in (("Fore", (0.76, 0.93)), ("Left", (0.6, 0.88)), ("Right", (0.6, 0.88)), ("Aft", (0.74,))):
        limb = K.find(ribs, f"{nm}{k}")
        for i, tt in enumerate(ts):
            at, axis = K.along(limb, tt)
            prisms.append({"name": f"Rim{nm}{k}_{i}", "spindle": limb["name"], "kind": "health", "at": at, "size": [0.6, 2.2, 3.0], "axis": axis})

PART = member("SiphBell", N, [stem] + ribs, prisms, membranes,
              premise="A station of the siphonophore's swimming column: two bells that pulse and drive the colony.",
              feel="Two cups that squeeze in turn.", rear=19.0)
