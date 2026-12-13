"""PhoenixEye: the end of a phoenix streamer: a flame eye, a broad teardrop of vane around a ring of embers,
bursting at its end into tongues of flame.

THE REAL ANIMAL: a peacock's train feathers each end in an ocellus, an eyespot of nested rings on a broad oval vane
at the end of a long bare shaft; the quetzal's streamers end in a spatulate tip (from memory, not looked up).
THE HYPERSEA'S: a teardrop of vane on four sides (N = 4: no up), its rim swelling to twice a streamer's width, an
inner loop of embers (the eyespot) and a flame tongue licking past the end on every side (DELIBERATELY BONKERS: the
eyespots burn).
"""
from _env import K, member

N = 4
L = 80.0
R = 26.0
NEST = 3.0
prisms, membranes, limbs = [], [], []
ripple = {"dir": [0, 1, 0], "amp": 2.2, "waves": 0.6, "pow": 1.3}
shaft = K.grown("Shaft", None, [[0, 0, 2.6], [0, 0, -24.0], [0, 0, -52.0], [0, 0, -L]], girth=(0.9, 0.5), design="spar", step=6.0, sway=ripple)
limbs.append(shaft)
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    rim = K.grown(f"Rim{k}", "Shaft", [[0, 0, 2.4], P(6.0, NEST), P(0.6 * R, -12.0), P(R, -32.0), P(0.9 * R, -52.0), P(0.4 * R, -68.0), P(0.0, -L)],
                  girth=(0.45, 0.3), design="vein", step=6.0, sway=dict(ripple, phase=0.5))
    ring = K.grown(f"Ocellus{k}", "Shaft", [[0, 0, -14.0], P(0.3 * R, -20.0), P(0.55 * R, -32.0), P(0.5 * R, -44.0), P(0.0, -54.0)],
                   girth=(0.6, 0.5), design="vein", step=5.0, sway=dict(ripple, phase=0.3))
    rk, zk = K.rz(K.along(rim, 0.62)[0])
    tongue = K.grown(f"Flame{k}", f"Rim{k}", [P(rk, zk), P(rk + 8.0, zk - 12.0), P(rk + 3.0, zk - 26.0), P(rk - 4.0, -L - 26.0)],
                     girth=(0.6, 0.1), design="frond", step=5.0, sway=dict(ripple, amp=3.0, phase=0.9))
    limbs += [rim, ring, tongue]
    membranes.append({"name": f"Vane{k}", "a": f"Ocellus{k}", "b": f"Rim{k}", "across": 2})
    membranes.append({"name": f"Fire{k}", "a": f"Rim{k}", "b": f"Flame{k}", "across": 2})
    for i, t in enumerate((0.3, 0.55, 0.8)):
        at, axis = K.along(ring, t)
        prisms.append({"name": f"Ember{k}{i}", "spindle": ring["name"], "kind": "health", "at": at, "size": [0.6, 2.6, 4.0], "axis": axis})
    at, axis = K.along(tongue, 0.6)
    prisms.append({"name": f"Spark{k}", "spindle": tongue["name"], "kind": "health", "at": at, "size": [0.5, 2.0, 6.0], "axis": axis})

PART = member("PhoenixEye", N, limbs, prisms, membranes,
              premise="The end of a phoenix streamer: a burning eyespot, a teardrop of vane round a ring of embers.",
              feel="It flares at the end of every wave.", rear=L, nest=NEST)
