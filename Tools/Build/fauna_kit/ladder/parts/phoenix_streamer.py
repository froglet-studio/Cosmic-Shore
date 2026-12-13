"""PhoenixStreamer: one reach of a phoenix's tail streamer (and of its crest plumes): a long narrow ribbon of vane
on a fine shaft, four vanes round it.

THE REAL ANIMAL: the resplendent quetzal's "tail" is its upper tail coverts, two to four ribbons far longer than the
bird, that trail behind it in flight and ripple in a travelling wave; a peacock's train is the same kind of feather,
each ending in an eyespot (from memory, not looked up). A child draws a phoenix as mostly tail: long ribbons that
curl and end in flames.
THE HYPERSEA'S: there is no up, so the ribbon is four narrow vanes round the shaft (N = 4), a ribbon from every
side; the colony strings these into streamers far longer than the whole bird (DELIBERATELY BONKERS: most of its
length) and ends each in a flame eye (phoenix_eye).
"""
from _env import K, member

N = 4
L = 64.0
R = 8.0
NEST = 3.0
prisms, membranes, limbs = [], [], []
ripple = {"dir": [0, 1, 0], "amp": 1.6, "waves": 0.6, "pow": 1.2}
shaft = K.grown("Shaft", None, [[0, 0, 2.6], [0, 0, -20.0], [0, 0, -44.0], [0, 0, -L]], girth=(0.9, 0.7), design="spar", step=4.0, sway=ripple)
limbs.append(shaft)
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    rim = K.grown(f"Rim{k}", "Shaft", [[0, 0, 2.4], P(0.6 * R, NEST), P(R, -8.0), P(0.8 * R, -30.0), P(R, -52.0), P(0.7 * R, -L)],
                  girth=(0.35, 0.3), design="vein", step=4.0, sway=dict(ripple, phase=0.4 + 0.1 * k))
    limbs.append(rim)
    membranes.append({"name": f"Ribbon{k}", "a": "Shaft", "b": f"Rim{k}", "across": 2})
    for i, t in enumerate((0.35, 0.75)):
        at, axis = K.along(rim, t)
        prisms.append({"name": f"Sheen{k}{i}", "spindle": rim["name"], "kind": "health", "at": at, "size": [0.5, 2.2, 8.0], "axis": axis})

PART = member("PhoenixStreamer", N, limbs, prisms, membranes,
              premise="A reach of a phoenix streamer: a narrow ribbon of vane, four ways round a fine shaft.",
              feel="It ripples; a wave runs down it.", rear=L, nest=NEST)
