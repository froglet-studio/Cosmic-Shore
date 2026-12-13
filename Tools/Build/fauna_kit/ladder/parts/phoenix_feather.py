"""PhoenixFeather: one flight feather of the phoenix's wing: a broad two-sided vane on a shaft, its end bursting into
flame tongues.

THE REAL ANIMAL: a bird's flight feather is a rachis (the shaft) with a vane either side, the barbs locked into a
flat blade; the primaries at the hand are the longest, the secondaries behind them shorter (from memory, not looked
up). A child draws a phoenix's wing as a fan of long feathers whose ends are flames.
THE HYPERSEA'S: a shaft (N = 2: one vane each side of it), a barb ray and a rim each side, skinned; the rim swells to
its widest two thirds along and then breaks into two flame tongues that curl outward past the end (DELIBERATELY
BONKERS: a feather that ends in fire). The colony fans these out from the shoulder, two to a spoke.
"""
from _env import K, member

N = 2
L = 100.0          # its length along the shaft (the next feather out joins here)
R = 20.0           # half its width at its widest
NEST = 3.0
prisms, membranes, limbs = [], [], []
flap = {"dir": [0, 1, 0], "amp": 1.4, "waves": 0.5, "pow": 1.4}
shaft = K.grown("Shaft", None, [[0, 0, 2.6], [0, 0, -30.0], [0, 0, -70.0], [0, 0, -L]], girth=(1.3, 0.6), design="spar", step=4.0, sway=flap)
limbs.append(shaft)
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    ray = K.grown(f"Barb{k}", "Shaft", [[0, 0, 0.6], P(0.25 * R, 1.6), P(0.5 * R, -20.0), P(0.55 * R, -60.0), P(0.3 * R, -L + 4.0)],
                  girth=(0.5, 0.3), design="vein", step=4.0, sway=dict(flap, phase=0.3))
    rim = K.grown(f"Rim{k}", "Shaft", [[0, 0, 2.4], P(0.5 * R, NEST), P(0.8 * R, -15.0), P(R, -45.0), P(R, -66.0), P(0.7 * R, -82.0)],
                  girth=(0.4, 0.3), design="vein", step=4.0, sway=dict(flap, phase=0.6))
    r0, z0 = K.rz(K.along(rim, 0.82)[0])
    tongue = K.grown(f"Flame{k}", f"Rim{k}", [P(r0, z0), P(r0 + 4.0, z0 - 12.0), P(r0 - 1.0, z0 - 26.0), P(r0 + 2.0, -L - 26.0)],
                     girth=(0.6, 0.1), design="frond", step=3.0, sway=dict(flap, amp=2.4, phase=0.9))
    lick = K.grown(f"Lick{k}", f"Rim{k}", [P(0.7 * R, -82.0), P(0.45 * R, -94.0), P(0.3 * R, -L - 8.0), P(0.08 * R, -L - 16.0)],
                   girth=(0.5, 0.1), design="frond", step=3.0, sway=dict(flap, amp=2.0, phase=1.1))
    limbs += [ray, rim, tongue, lick]
    membranes.append({"name": f"Vane{k}0", "a": "Shaft", "b": f"Barb{k}", "across": 2})
    membranes.append({"name": f"Vane{k}1", "a": f"Barb{k}", "b": f"Rim{k}", "across": 2})
    membranes.append({"name": f"Fire{k}", "a": f"Rim{k}", "b": f"Flame{k}", "across": 2})
    for i, t in enumerate((0.3, 0.5, 0.7, 0.88)):
        at, axis = K.along(ray, t)
        prisms.append({"name": f"Barbule{k}{i}", "spindle": ray["name"], "kind": "health", "at": at, "size": [0.6, 3.6, 9.0], "axis": axis})
    for i, t in enumerate((0.45, 0.8)):
        at, axis = K.along(tongue, t)
        prisms.append({"name": f"Ember{k}{i}", "spindle": tongue["name"], "kind": "health", "at": at, "size": [0.5, 2.4, 6.0], "axis": axis})

PART = member("PhoenixFeather", N, limbs, prisms, membranes,
              premise="A flight feather of the phoenix: a broad vane on a shaft whose end breaks into flame.",
              feel="A slow downstroke; the flames lick behind.", rear=L, nest=NEST)
