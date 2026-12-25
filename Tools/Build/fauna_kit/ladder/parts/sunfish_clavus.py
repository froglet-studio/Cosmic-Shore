"""SunfishClavus: the Moon Mola's clavus, the scalloped rim that closes the disc behind where a tail should be: a
band from the keel to each fin's root, a skin hemmed in round lobes, and the colony's two stings trailing from it.

THE REAL ANIMAL (Mola mola): the caudal fin never develops; the clavus forms in its place from rays of the dorsal
and anal fins, a stiff, scalloped rudder (Johnson and Britz 2005, Biol. Bull. 209:6). Its edge is cut into rounded
lobes, often with small bony ossicles (from memory, not looked up).
THE HYPERSEA'S: the band runs across the icon plane (the member's own y) at the cut; the hem bulges behind it in
four round lobes each side, plated at each lobe's crown. The middle lobes each trail a sting: the body's last point.
"""
from _env import K, member

N = 2
prisms, membranes, limbs = [], [], []
keel = K.grown("Keel", None, [[0, 0, 1.6], [0, 0, -2.0], [0, 0, -4.4]], girth=(0.8, 0.6), design="core", step=1.4,
               sway={"dir": [1, 0, 0], "amp": 0.5, "waves": 0.3})
BAND = [(1.0, -1.6), (6.0, -3.0), (11.0, -3.4), (15.0, -2.8), (18.0, -1.2)]
LOBES = [(1.6, 5.4), (5.4, 9.4), (9.4, 13.4), (13.4, 17.6)]          # each lobe's span along the band (r from, r to)
DEEP = 6.6                                                            # how far a lobe bulges behind the band


def zband(r):
    for (r0, z0), (r1, z1) in zip(BAND, BAND[1:]):
        if r <= r1:
            return z0 + (z1 - z0) * (r - r0) / (r1 - r0)
    return BAND[-1][1]


wag = {"dir": [1, 0, 0], "amp": 1.2, "waves": 0.4, "pow": 1.2}
for k, a in enumerate(K.angles(N, phase=90.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    rim = K.grown(f"Band{k}", "Keel", [P(r, z) for r, z in BAND], girth=(0.55, 0.5), design="spar", step=1.3, sway=wag)
    hem_pts = [P(1.0, -2.6)]
    for r0, r1 in LOBES:
        w = r1 - r0
        zb = zband(0.5 * (r0 + r1))
        hem_pts += [P(r0 + 0.18 * w, zb - 0.62 * DEEP), P(0.5 * (r0 + r1), zb - DEEP), P(r1 - 0.18 * w, zb - 0.62 * DEEP), P(r1, zband(r1) - 1.6)]
    hem = K.grown(f"Hem{k}", "Keel", hem_pts, girth=(0.45, 0.4), design="rib", step=0.9, sway=dict(wag, phase=0.4))
    limbs += [rim, hem]
    membranes.append({"name": f"Rudder{k}", "a": f"Band{k}", "b": f"Hem{k}", "across": 4})
    for i, (r0, r1) in enumerate(LOBES):
        rm = 0.5 * (r0 + r1)
        prisms.append({"name": f"Lobe{k}_{i}", "spindle": f"Hem{k}", "kind": "health", "at": P(rm, zband(rm) - DEEP),
                       "size": [0.6, 2.4, 1.4], "axis": [0, 0, 1]})
    for i, t in enumerate((0.3, 0.58)):
        at, axis = K.along(rim, t)
        prisms.append({"name": f"Band{k}_{i}", "spindle": f"Band{k}", "kind": "health", "at": at, "size": [0.6, 2.0, 3.0], "axis": axis})
    rm = 0.5 * sum(LOBES[1])
    z0 = zband(rm) - DEEP
    tip = K.grown(f"Tip{k}", f"Hem{k}", [P(rm, z0), P(rm, z0 - 3.0), P(rm, z0 - 6.0)], girth=(0.3, 0.1), design="whip", step=1.2,
                  sway=dict(wag, amp=1.6))
    limbs.append(tip)
    prisms.append({"name": f"Sting{k}", "spindle": f"Tip{k}", "kind": "danger", "role": "stinger", "at": P(rm, z0 - 8.6),
                   "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})

PART = member("SunfishClavus", N, [keel] + limbs, prisms, membranes,
              premise="The Moon Mola's clavus: the scalloped rudder that stands where a tail should be, a sting trailing each side.",
              feel="A stiff rudder's flick.", rear=4.4, nest=0.0)
