"""DragonTuft: the dragon's tail tuft: ten tongues of flame, long and short, flaring and flicking at the tail's tip.

THE REAL ANIMAL: none (deliberately bonkers). A child ends a lung's tail in a tuft that looks like a flame.
THE HYPERSEA'S: off a short keel, five long tongues and five short ones between them (N = 5, two shapes), each a
wavy lace that flares out, swings back in and flicks out again at its point, as a flame's edge does; veils of glow
between each long tongue and its neighbour short one. It flickers.
"""
from _env import K, member

N = 5
prisms, membranes, tongues = [], [], []
flicker = {"dir": "radial", "amp": 3.0, "waves": 1.4, "pow": 1.2}
keel = K.grown("Keel", None, [[0, 0, 2.4], [0, 0, -10.0], [0, 0, -22.0], [0, 0, -34.0]], girth=(1.0, 0.4), design="core", step=1.8,
               sway={"dir": [1, 0, 0], "amp": 1.0, "waves": 0.5})
prisms.append({"name": "Core0", "spindle": "Keel", "kind": "health", "at": [0, 0, -8.5], "size": [1.6, 1.6, 3.4], "axis": [0, 0, 1]})
prisms.append({"name": "Core1", "spindle": "Keel", "kind": "health", "at": [0, 0, -16.0], "size": [1.4, 1.4, 3.4], "axis": [0, 0, 1]})
for k, a in enumerate(K.angles(N, phase=90.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    b = a + 3.14159265 / N
    Q = lambda r, z, b=b: K.polar(r, b, z)
    long_ = K.grown(f"Flame{k}", "Keel", [P(0.8, -2.0), P(12.0, -10.0), P(22.0, -24.0), P(17.0, -40.0), P(21.0, -56.0), P(30.0, -70.0)],
                    girth=(0.7, 0.12), design="vein", step=2.0, sway=flicker)
    short = K.grown(f"Lick{k}", "Keel", [P(0.8, -6.0), Q(9.0, -14.0), Q(15.0, -26.0), Q(11.0, -36.0), Q(16.0, -48.0)],
                    girth=(0.5, 0.1), design="vein", step=2.0, sway=dict(flicker, phase=0.5))
    tongues += [long_, short]
    membranes.append({"name": f"Veil{k}", "a": f"Flame{k}", "b": f"Lick{k}", "across": 3})
    for i, t in enumerate((0.3, 0.62)):
        at, axis = K.along(long_, t)
        prisms.append({"name": f"Ember{k}_{i}", "spindle": f"Flame{k}", "kind": "health", "at": at, "size": [0.6, 2.4, 3.4], "axis": axis})

PART = member("DragonTuft", N, [keel] + tongues, prisms, membranes,
              premise="The dragon's tail tuft: ten tongues of flame that flare and flicker.",
              feel="It flickers like fire.", rear=34.0)
