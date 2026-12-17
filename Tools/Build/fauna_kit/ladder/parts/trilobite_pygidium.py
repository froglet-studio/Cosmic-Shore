"""TrilobitePygidium: the trilobite's tail shield: a half-moon of fused segments, the axial lobe running on down its
middle to a point.

THE REAL ANIMAL: the pygidium is the trilobite's last segments fused into one plate; the axis continues into it,
the pleural furrows fan out across it, and new thoracic segments are released from its front as the animal moults
(anamorphosis: Hughes, Minelli and Fusco 2006).
THE HYPERSEA'S: a half-moon behind its crystal (N = 2: as above, so below): a rim from the front corners round to the
tail, the axial furrows narrowing to the point, a crest along the axis, two pleural furrows fanning out, skinned.
"""
from _env import K, member

N = 2
L, W = 110.0, 120.0
prisms, membranes, limbs = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -40.0], [0, 0, -80.0], [0, 0, -L]], girth=(1.4, 0.8), design="core", step=10.0,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.3})
limbs.append(keel)
import math  # noqa: E402
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Y = lambda h, z, a=a: [round(-h * math.sin(a), 6), round(h * math.cos(a), 6), round(z, 6)]
    rim = K.grown(f"Rim{k}", "Keel", [[0, 0, 1.0], P(60.0, 0.5), P(W, -6.0), P(112.0, -50.0), P(70.0, -92.0), P(0.0, -L)],
                  girth=(1.1, 0.8), design="rib", step=8.0, sway={"dir": "radial", "amp": 0.6, "waves": 0.3})
    furrow = K.grown(f"Furrow{k}", "Keel", [[0, 0, -1.0], P(36.0, -4.0), P(30.0, -40.0), P(16.0, -80.0), P(0.0, -L + 6.0)],
                     girth=(0.8, 0.5), design="rib", step=6.0, sway={"dir": "radial", "amp": 0.5, "waves": 0.3, "phase": 0.3})
    fan = K.grown(f"Fan{k}", f"Furrow{k}", [P(33.0, -20.0), P(70.0, -24.0), P(100.0, -40.0)],
                  girth=(0.6, 0.4), design="vein", step=4.0, sway={"dir": "radial", "amp": 0.5, "waves": 0.3, "phase": 0.5})
    crest = K.grown(f"Crest{k}", "Keel", [[0, 0, -2.0], Y(28.0, -6.0), Y(26.0, -40.0), Y(14.0, -80.0), Y(2.0, -L + 4.0)],
                    girth=(1.0, 0.6), design="rib", step=6.0, sway={"dir": "radial", "amp": 0.4, "waves": 0.3, "phase": 0.6})
    limbs += [rim, furrow, fan, crest]
    membranes.append({"name": f"Shield{k}", "a": f"Rim{k}", "b": f"Furrow{k}", "across": 2})
    membranes.append({"name": f"Lobe{k}", "a": f"Furrow{k}", "b": "Keel", "across": 2})
    membranes.append({"name": f"Ridge{k}", "a": f"Crest{k}", "b": "Keel", "across": 2})
    for i, t in enumerate((0.3, 0.55, 0.8)):
        at, axis = K.along(crest, t)
        prisms.append({"name": f"Node{k}{i}", "spindle": crest["name"], "kind": "health", "at": at, "size": [8.0, 2.4, 6.0], "axis": axis})
    for i, t in enumerate((0.5, 0.85)):
        at, axis = K.along(fan, t)
        prisms.append({"name": f"Rib{k}{i}", "spindle": fan["name"], "kind": "health", "at": at, "size": [0.8, 5.0, 9.0], "axis": axis})
    for i, t in enumerate((0.56, 0.8)):
        at, axis = K.along(rim, t)
        prisms.append({"name": f"Border{k}{i}", "spindle": rim["name"], "kind": "health", "at": at, "size": [3.0, 3.0, 9.0], "axis": axis})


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
PART = member("TrilobitePygidium", N, limbs, prisms, membranes,
              premise="The trilobite's tail shield: fused segments in a half-moon, the axis running down it to a point.",
              feel="A shield that closes the body.", rear=L * G, nest=4.0 * G)
