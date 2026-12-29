"""AtlasBeetleLegs: pairs of long hooked limbs from one keel under the shell: elbow out, shin back, a split claw.

THE REAL ANIMAL: six long legs, spined on the shin, a pair of hooks on each foot. A child draws: three bent lines a side.
THE HYPERSEA'S: one crystal carries both sides (N = 2). `build` makes the fore member (two pairs, one reaching ahead)
and atlas_beetle_hind (one longer pair raked back).
"""
from _env import K, member

N = 2


def build(name, pairs, length, premise):
    prisms, membranes, limbs = [], [], []
    keel = K.grown("Keel", None, [[0, 0, 2.4], [0, 0, -length * 0.5], [0, 0, -length]], girth=(0.8, 0.5), design="spar", step=1.9,
                   sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.3})
    for k, sx in enumerate((1, -1)):
        P = lambda x, y, z, sx=sx: [sx * x, sx * y, z]
        for i, (z0, elbow, foot) in enumerate(pairs):
            walk = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.35, "pow": 1.3, "phase": 0.33 * i + 0.5 * k}
            mid = [(elbow[0] + foot[0]) / 2 + 2.0, (elbow[1] + foot[1]) / 2]
            up = K.grown(f"Thigh{k}_{i}", "Keel", [P(0, 0, z0), P(elbow[0] * 0.5, 0.6, (z0 + elbow[1]) / 2), P(elbow[0], 1.0, elbow[1])],
                         girth=(2.6, 2.0), design="spar", step=1.7, sway=walk)
            low = K.grown(f"Shin{k}_{i}", up["name"], [P(elbow[0], 1.0, elbow[1]), P(mid[0], 0.6, mid[1]), P(foot[0], 0, foot[1])],
                          girth=(2.0, 0.7), design="spar", step=1.7, sway=walk,
                          barbs={"count": 5, "length": [3.2, 2.2], "angle": 55.0, "sides": 1, "dir": [sx, 0, 0], "flutter": 0.1, "from": 0.25, "to": 0.9})
            limbs += [up, low]
            for j, dx in enumerate((4.5, -1.5)):
                limbs.append(K.grown(f"Claw{k}_{i}_{j}", low["name"], [P(foot[0], 0, foot[1]), P(foot[0] + dx * 0.7, 0, foot[1] - 3.0), P(foot[0] + dx, 0, foot[1] - 7.0)],
                                     girth=(1.0, 0.2), design="whip", step=1.6, sway=walk))
            for limb, ts in ((up, (0.55,)), (low, (0.2, 0.5, 0.8))):
                for t in ts:
                    at, axis = K.along(limb, t)
                    if at[2] > -4.2:      # law L1: a prism trails the crystal, so the reaching pair carries none past the elbow
                        continue
                    prisms.append({"name": f"Guard{limb['name']}_{int(t * 100)}", "spindle": limb["name"], "kind": "health", "at": at, "size": [1.2, 1.2, 4.0], "axis": axis})
    return member(name, N, [keel] + limbs, prisms, membranes, premise=premise, feel="It grips.", rear=length, nest=0.0)


if True:
    PART = build("AtlasBeetleLegs", [(-3.0, (24.0, -4.0), (35.0, 12.0)), (-16.0, (28.0, -20.0), (39.0, -38.0))], 24.0,
                 "Two pairs of long hooked legs, one reaching ahead, one raked back.")
