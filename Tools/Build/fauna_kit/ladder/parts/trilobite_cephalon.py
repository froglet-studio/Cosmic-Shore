"""TrilobiteCephalon: the trilobite's head shield: a half-moon of armour, the glabella's ridge down its middle, a
crescent lens on each cheek, and the genal angles at its rear corners where the long spines begin.

THE REAL ANIMAL: a trilobite's cephalon is a single calcite shield, a half-moon in plan: the raised glabella in the
middle (the front of the axial lobe), the cheeks (genae) either side carrying the crescent compound eyes, and at
each rear corner a genal angle that in many species runs out into a long genal spine (Olenellus, Paradoxides).
THE HYPERSEA'S: with no up the shield is the same above and below (N = 2 turns it left for right, top for bottom):
an outline rim from the brow round to each genal angle, a glabella ridge, a cheek stave between them, skinned. The
colony hangs the genal spine chains from the genal angles.
"""
from _env import K, member

N = 2
FRONT, REAR, HALF = 70.0, -80.0, 200.0      # the brow's lead, the rear edge, the half-width at the genal angle
prisms, membranes, limbs = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -30.0], [0, 0, -55.0], [0, 0, REAR]], girth=(1.6, 1.3), design="core", step=14.0,
               sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.3})
prow = K.grown("Prow", "Keel", [[0, 0, 2.6], [0, 0, 25.0], [0, 0, 50.0], [0, 0, FRONT]], girth=(1.4, 0.8), design="rib", step=6.0,
               sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.3, "phase": 0.5})
limbs += [keel, prow]
for k, a in enumerate(K.angles(N, phase=0.0)):          # k = 0 the +x side, 1 its turn (-x, -y)
    P = lambda r, z, a=a: K.polar(r, a, z)
    Y = lambda r, h, z, a=a: [round(r * __import__("math").cos(a) - h * __import__("math").sin(a), 6),
                             round(r * __import__("math").sin(a) + h * __import__("math").cos(a), 6), round(z, 6)]
    # the rim: from the brow round the half-moon to the genal angle (in the shield's plane)
    rim = K.grown(f"Rim{k}", "Prow", [P(0.0, FRONT - 1.0), P(70.0, FRONT - 6.0), P(130.0, 46.0), P(175.0, 10.0), P(196.0, -35.0), P(HALF, REAR)],
                  girth=(1.2, 1.0), design="rib", step=12.0, sway={"dir": "radial", "amp": 0.6, "waves": 0.3})
    # the rear border: from the glabella's neck out to the genal angle, straight
    hind = K.grown(f"Hind{k}", "Keel", [[0, 0, REAR + 1.0], P(60.0, REAR + 2.0), P(130.0, REAR + 1.0), P(HALF - 2.0, REAR + 0.5)],
                   girth=(0.9, 0.8), design="vein", step=8.0, sway={"dir": "radial", "amp": 0.4, "waves": 0.3})
    # the axial furrow: the glabella's outline in the shield's plane, a pear wide at the brow, narrow at the neck
    cheek = K.grown(f"Furrow{k}", "Prow", [[0, 0, 60.0], P(30.0, 56.0), P(54.0, 36.0), P(50.0, 0.0), P(40.0, -30.0), P(30.0, REAR + 1.0)],
                    girth=(0.9, 0.7), design="rib", step=10.0, sway={"dir": "radial", "amp": 0.5, "waves": 0.3, "phase": 0.3})
    # the glabella's crest: the raised axial lobe, standing off the plane (above on one turn, below on the other: no up)
    glab = K.grown(f"Glabella{k}", "Prow", [[0, 0, FRONT - 4.0], Y(0.0, 14.0, 52.0), Y(0.0, 30.0, 24.0), Y(0.0, 36.0, -20.0), Y(0.0, 32.0, REAR + 2.0)],
                   girth=(1.2, 0.9), design="rib", step=10.0, sway={"dir": "radial", "amp": 0.4, "waves": 0.3, "phase": 0.6})
    # the cheek's lens: a crescent stave in the plane between the furrow and the rim (a schizochroal eye)
    lens = K.grown(f"Lens{k}", f"Furrow{k}", [P(48.0, -6.0), P(80.0, -2.0), P(104.0, -22.0), P(94.0, -50.0)],
                   girth=(1.0, 0.8), design="rib", step=4.0, sway={"dir": "radial", "amp": 0.4, "waves": 0.3, "phase": 0.2})
    limbs += [rim, hind, cheek, glab, lens]
    membranes.append({"name": f"Shield{k}", "a": f"Rim{k}", "b": f"Furrow{k}", "across": 2})
    # the glabella: a tent from its crest down to both axial furrows, so it stands as a lens across (above as below)
    membranes.append({"name": f"Tent{k}", "a": f"Glabella{k}", "b": f"Furrow{k}", "across": 2})
    membranes.append({"name": f"Fold{k}", "a": f"Glabella{k}", "b": f"Furrow{1 - k}", "across": 2})
    # the crescent lens: three plates along the cheek, a schizochroal eye's big lenses
    for i, t in enumerate((0.62, 0.79, 0.96)):
        at, axis = K.along(lens, t)
        prisms.append({"name": f"Lens{k}{i}", "spindle": lens["name"], "kind": "health", "at": at, "size": [9.0, 5.0, 13.0], "axis": axis})
    for i, t in enumerate((0.65, 0.9)):
        at, axis = K.along(glab, t)
        prisms.append({"name": f"Node{k}{i}", "spindle": glab["name"], "kind": "health", "at": at, "size": [10.0, 3.0, 9.0], "axis": axis})
    for i, t in enumerate((0.8, 0.95)):
        at, axis = K.along(rim, t)
        prisms.append({"name": f"Genal{k}{i}", "spindle": rim["name"], "kind": "health", "at": at, "size": [3.0, 3.0, 9.5], "axis": axis})


def _shrink(limbs, prisms, g):
    """Draw the member at g of its size (the colony scales it back up by 1 / g): a membrane's rows follow its length at
    scale 1, so a big shield drawn small stays under the vertex cap. Points at the crystal's face stay where they are."""
    f = lambda p: [round(v * g, 6) for v in p] if sum(v * v for v in p) > 9.0 else list(p)
    for s in limbs:
        s["path"] = [f(p) for p in s["path"]]
        s["from"], s["to"] = s["path"][0], s["path"][-1]
        if "step" in s:
            s["step"] = s["step"] * g
    for p in prisms:
        p["at"] = [round(v * g, 6) for v in p["at"]]
        p["size"] = [round(max(0.6, v * g), 4) for v in p["size"]]


G = 0.5         # drawn at half size; the colony doubles its scale
_shrink(limbs, prisms, G)
PART = member("TrilobiteCephalon", N, limbs, prisms, membranes,
              premise="The trilobite's head shield: a half-moon of armour with a ridge down its middle and a crescent lens on each cheek.",
              feel="A plough of armour that leads.", rear=-REAR * G, nest=0.0)
