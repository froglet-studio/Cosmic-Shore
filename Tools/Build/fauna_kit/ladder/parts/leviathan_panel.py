"""LeviathanPanel: one panel of the leviathan's wing: a flat two-sided vane on a spanwise spar, narrowing along it.

THE REAL ANIMAL: a manta's wing is its pectoral fin fused to the head and body: radial cartilage rays (the radials)
run from the body out toward the tip, side by side, with skin over them, and the fin's chord narrows smoothly from
the body to the pointed tip (Fish et al. 2016; Rosenberger 2001, from memory, not looked up).
THE HYPERSEA'S: a panel is a piece of one spar chain: the spar runs along the member (spanwise), and its two halves
of vane (N = 2) reach forward and back across the chord, ribbed and skinned to a rim. The vane is TAPER as wide at
its end as at its front, and the colony makes each panel TAPER times the one before it, so the rims of a spar run
on as one straight edge from panel to panel and the wing's leading and trailing edges are smooth, not stepped.
"""
from _env import K, member

N = 2
L = 90.0           # its length along the span (the next panel out joins here)
R = 22.0           # half its width across the chord at its front: the next spar's panel meets its rim here
TAPER = 0.72       # its width at its end over its width at its front: the next panel's scale over this one's
NEST = 4.0
prisms, membranes, limbs = [], [], []
flap = {"dir": [0, 1, 0], "amp": 1.2, "waves": 0.5, "pow": 1.4}
spar = K.grown("Spar", None, [[0, 0, 2.6], [0, 0, -20.0], [0, 0, -45.0], [0, 0, -L]], girth=(1.3, 1.0), design="spar", step=2.6, sway=flap)
limbs.append(spar)
w = lambda z: R * (1.0 + (1.0 - TAPER) * z / L)   # the vane's half-width at z (z <= 0): R at the front, TAPER R at the end
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    ribs = []
    for j, (f, ph) in enumerate(((0.36, 0.25), (0.7, 0.5))):
        ribs.append(K.grown(f"Ray{k}{j}", "Spar", [[0, 0, 0.6 + j], P(f * R * 0.6, 1.6 + j), P(f * R, 1.0 + 0.5 * j), P(f * w(-L * 0.5), -L * 0.5),
                                                   P(f * w(-L), -L)], girth=(0.55, 0.4), design="vein", step=2.8, sway=dict(flap, phase=ph)))
    rim = K.grown(f"Rim{k}", "Spar", [[0, 0, 2.4], P(R * 0.55, NEST), P(R, NEST), P(w(-L * 0.5), -L * 0.5), P(w(-L), -L)], girth=(0.4, 0.3),
                  design="vein", step=3.0, sway=dict(flap, phase=0.8))
    limbs += ribs + [rim]
    membranes.append({"name": f"Web{k}0", "a": "Spar", "b": f"Ray{k}0", "across": 2})
    membranes.append({"name": f"Web{k}1", "a": f"Ray{k}0", "b": f"Ray{k}1", "across": 2})
    membranes.append({"name": f"Web{k}2", "a": f"Ray{k}1", "b": f"Rim{k}", "across": 2})
    for j, rib in enumerate(ribs):
        for i, t in enumerate((0.36, 0.53, 0.7, 0.87)):
            at, axis = K.along(rib, t)
            prisms.append({"name": f"Scale{k}{j}{i}", "spindle": rib["name"], "kind": "health", "at": at, "size": [0.6, 4.4, 9.0], "axis": axis})

PART = member("LeviathanPanel", N, limbs, prisms, membranes,
              premise="A panel of the leviathan's wing: a ribbed vane on a spar, narrowing outward, its edges meeting the next spar's.",
              feel="A slow beat that runs out to the tip.", rear=L, nest=NEST)
