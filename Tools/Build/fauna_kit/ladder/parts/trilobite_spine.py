"""TrilobiteSpine: one reach of a long spine: a genal spine sweeping back from the head shield's corner, or (finer)
an antenna reaching ahead.

THE REAL ANIMAL: in Olenellus and Paradoxides the genal angles of the cephalon run out into long spines that sweep
back past the thorax; trilobite antennae are long, many-jointed whips (Olenoides, from the Burgess Shale).
THE HYPERSEA'S: a three-strand spar with flanges either side, barbed, tapering; the colony strings reaches end to
end, each finer than the last, so the spine runs on as one tapering blade far past the tail.
"""
from _env import K, member

N = 2
L = 120.0
prisms, limbs, membranes = [], [], []
curl = {"dir": [0, 1, 0], "amp": 1.6, "waves": 0.5, "pow": 1.2}
shaft = K.grown("Shaft", None, [[0, 0, 2.6], [0, 0, -40.0], [0, 0, -80.0], [0, 0, -L]], girth=(2.4, 1.8), design="spar", step=4.0,
                barbs={"count": 14, "length": [4.0, 2.6], "angle": 60.0, "sides": 2, "dir": [0, 1, 0], "flutter": 0.1, "from": 0.1, "to": 0.95},
                sway=curl)
limbs.append(shaft)
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    flange = K.grown(f"Flange{k}", "Shaft", [[0, 0, 1.0], P(5.0, -4.0), P(9.0, -40.0), P(7.0, -80.0), P(4.0, -L)], girth=(0.5, 0.3), design="frond",
                     step=5.0, sway=dict(curl, phase=0.4))
    limbs.append(flange)
    membranes.append({"name": f"Blade{k}", "a": "Shaft", "b": f"Flange{k}", "across": 2})
    for i, t in enumerate((0.2, 0.4, 0.6, 0.8)):
        at, axis = K.along(flange, t)
        prisms.append({"name": f"Tine{k}{i}", "spindle": flange["name"], "kind": "health", "at": at, "size": [0.8, 2.4, 7.0], "axis": axis})

PART = member("TrilobiteSpine", N, limbs, prisms, membranes,
              premise="A reach of a trilobite's long spine: a barbed blade that runs on far past the tail.",
              feel="A lance that trails.", rear=L, nest=4.0)
