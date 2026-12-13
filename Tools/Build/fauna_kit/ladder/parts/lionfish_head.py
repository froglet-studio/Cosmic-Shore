"""LionfishHead: the lionfish's head: a deep, blunt bow with a wide mouth, crowned with feathery tabs.

THE REAL ANIMAL: Pterois volitans has a steep head, a large upturned mouth that engulfs prey in one rapid strike, and
fleshy, frilled tentacles above each eye and under the mouth (supraocular tentacles, from memory, not looked up:
Schultz 1986, Copeia 1986:843 on Pterois species). A child draws: a fish face with a frown and two tufts on top.
THE HYPERSEA'S: with no up, the tufts grow from both deep sides (N = 2), each a frilled plume sweeping back over the
nape, and behind each rises the crown's first venom spine, so the head alone already bristles. The bow leads the
crystal (a member may).
"""
from _env import K, member, staves, skin

N = 2
prisms, membranes, extra = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -5.0], [0, 0, -12.0], [0, 0, -18.0]], girth=(0.9, 0.7), design="core", step=2.0,
               sway={"dir": [0, 1, 0], "amp": 0.5, "waves": 0.4})
SHAPES = [
    (0.0, [(0.6, 14.4), (9.0, 12.0), (14.0, 6.0), (16.6, -3.0), (17.0, -10.0), (16.0, -18.0)], [0.7, 0.84, 0.97]),    # the steep brow
    (90.0, [(0.6, 14.4), (6.4, 12.0), (8.8, 5.0), (9.6, -3.0), (9.8, -10.0), (9.2, -18.0)], [0.72, 0.94]),             # the cheek
    (45.0, [(0.6, 14.4), (8.0, 12.0), (12.0, 5.5), (13.6, -3.0), (14.0, -10.0), (13.2, -18.0)], [0.82]),
    (135.0, [(0.6, 14.4), (8.0, 12.0), (12.0, 5.5), (13.6, -3.0), (14.0, -10.0), (13.2, -18.0)], [0.82]),
]
snout = K.grown("Snout", "Keel", [[0, 0, 2.6], [0, 0, 7.0], [0, 0, 11.0], [0, 0, 14.6]], girth=(0.8, 0.6), design="core", step=2.0,
                sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.3})
wall = staves(N, "Snout", SHAPES, prisms, plate=(0.7, 3.0, 4.2), step=2.2)
skin(N, SHAPES, membranes, across=3)
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    brow = K.find(wall, f"Stave0_{k}")
    r0, z0 = K.rz(K.along(brow, 0.42)[0])
    tuft = K.grown(f"Tuft{k}", brow["name"], [P(r0, z0), P(r0 + 6.0, z0 + 1.0), P(r0 + 12.0, z0 - 4.0), P(r0 + 16.0, z0 - 14.0)],
                   girth=(0.5, 0.15), design="vein", step=1.8,
                   barbs={"count": 6, "length": [2.0, 4.0], "angle": 70.0, "sides": 2, "from": 0.2, "to": 0.95, "flutter": 0.25},
                   sway={"dir": [0, 0, -1], "amp": 1.2, "waves": 0.4})
    extra.append(tuft)
    # the first venom spine of the crown, rising from the nape: the head alone already bristles
    r1, z1 = K.rz(K.along(brow, 0.9)[0])
    L = 44.0
    spine = K.grown(f"Spine{k}", brow["name"], [P(r1, z1)] + [P(r1 + t * L, z1 - t * L * (0.22 + 0.2 * t)) for t in (0.3, 0.6, 0.85, 1.0)],
                    girth=(0.45, 0.12), design="whip", step=1.6, sway={"dir": [0, 0, -1], "amp": 1.6, "waves": 0.35, "pow": 1.4})
    extra.append(spine)
    at, axis = K.along(spine, 0.97)
    prisms.append({"name": f"Venom{k}", "spindle": spine["name"], "kind": "danger", "at": at, "size": [0.5, 0.5, 4.2], "axis": axis})
    at, axis = K.along(tuft, 0.88)
    prisms.append({"name": f"TuftPad{k}", "spindle": tuft["name"], "kind": "health", "at": at, "size": [0.6, 1.4, 2.6], "axis": axis})
PART = member("LionfishHead", N, [keel, snout] + wall + extra, prisms, membranes,
              premise="The lionfish's head: a deep blunt bow with a wide engulfing mouth and feathery tufts.",
              feel="A sudden gulp.", rear=18.0, nest=0.0)
