"""NautilusChamber: one chamber of the nautilus's coiled shell: a bent length of tube, ringed by tiger-stripe bands.

THE REAL ANIMAL: a chambered nautilus's shell is a tube coiled in one plane along a logarithmic spiral, divided by
septa into chambers that grow by a constant ratio as the animal lays a new one ahead of the last; the outer whorl
wraps the inner ones (involute), and the shell is cream crossed by rust-red "tiger" bands running from the umbilicus
over the flanks. A child draws: a snail-like spiral with stripes.
THE HYPERSEA'S: the crystal sits on the shell's outer rim (the venter) and its +z points OUT of the coil, away from
the coil's centre (like a Volvox cell points out of its ball). Turned half round that axis, a length of tube bent
round the coil's centre is itself again: so the member is N = 2 by construction, a septum ring through the crystal and
the tube running away from it both ways round the coil, with two tiger bands across it each way. Because a logarithmic
spiral is self-similar, the colony lays ONE part along the spiral, each chamber turned by the same angle and scaled
by the same ratio as the one inside it: the shell's own law of growth.
"""
from _env import K, member, math

N = 2
RC = 20.0                 # the tube's centre line: its radius round the coil's centre (the colony sets the centre at RC + RHO behind the crystal)
RHO = 13.0                # the tube's half height, out from the coil (the whorl section: 0.65 of the centre line's radius, a fat involute whorl)
WIDE = 14.0               # the tube's half width across the coil's plane (exaggerated: a fat whorl, the shell half as wide as it is tall)
SPAN = math.radians(29.0)  # how far each way round the coil the chamber's tube runs (the colony lays chambers 52 degrees apart: they lap)
BANDS = (math.radians(10.0), math.radians(23.0))     # where the tiger bands cross the tube, each way from the septum
LIFT = 2.8                # the crystal stands this far off the rim, so every plate lies behind its back face
CENTRE = RC + RHO + LIFT
prisms, membranes, limbs = [], [], []


def tube(phi, psi):
    """The point on the tube at angle phi round the coil (0 = the crystal's septum) and psi round the tube (0 = the
    outer rim, 90 = the +x flank, 180 = the inner side against the whorl inside)."""
    r = RC + RHO * math.cos(psi)
    return [round(WIDE * math.sin(psi), 6), round(r * math.sin(phi), 6), round(r * math.cos(phi) - CENTRE, 6)]


def turned(p, k):
    return [p[0], p[1], p[2]] if k == 0 else [-p[0], -p[1], p[2]]


still = lambda ph=0.0: {"dir": "radial", "amp": 0.25, "waves": 0.3, "phase": ph}      # a shell barely moves
D = lambda a: math.radians(a)
arc = lambda psi, n=5: [tube(SPAN * i / (n - 1), psi) for i in range(n)]

limbs.append(K.grown("Boss", None, [[0, 0, 0], [0, 0, -LIFT / 2], [0, 0, -LIFT]], girth=(0.6, 0.5), design="core", step=1.6, sway=still()))
for k in range(N):
    T = lambda pts, k=k: [turned(p, k) for p in pts]
    # the septum: the ring through the crystal, half of it round each flank (both halves start at the crystal)
    limbs.append(K.grown(f"Septum{k}", "Boss", T([tube(0.0, D(a)) for a in (0, 45, 90, 135, 180)]), girth=(0.45, 0.3), design="rib", step=2.0, sway=still()))
    # the tube's four long lines: the rim, each flank (both ways round the coil), the inner side
    limbs.append(K.grown(f"Rim{k}", f"Septum{k}", T(arc(0.0)), girth=(0.5, 0.4), design="spar", step=2.2, sway=still(0.2)))
    limbs.append(K.grown(f"FlankA{k}", f"Septum{k}", T(arc(D(90))), girth=(0.3, 0.25), design="vein", step=2.0, sway=still(0.3)))
    limbs.append(K.grown(f"FlankB{k}", f"Septum{k}", T([tube(-SPAN * i / 4, D(90)) for i in range(5)]), girth=(0.3, 0.25), design="vein", step=2.0, sway=still(0.3)))
    limbs.append(K.grown(f"Inner{k}", f"Septum{k}", T(arc(D(180))), girth=(0.3, 0.25), design="vein", step=2.0, sway=still(0.4)))
    # the tiger bands: full rings across the tube, from the rim round each flank to the inner side
    for j, ph in enumerate(BANDS):
        rim = K.find(limbs, f"Rim{k}")
        for side, sg in (("P", 1.0), ("M", -1.0)):
            name = f"Band{j}{side}{k}"
            pts = T([tube(ph, sg * D(a)) for a in (0, 45, 90, 135, 180)])
            limbs.append(K.grown(name, f"Rim{k}", pts, girth=(0.42, 0.3), design="vein", step=2.0, sway=still(0.5 + 0.2 * j)))
            for i, a in enumerate((38.0, 104.0)):          # the stripe's two plates: over the shoulder and down the flank
                at = turned(tube(ph, sg * D(a)), k)
                nxt = turned(tube(ph, sg * D(a + 4.0)), k)
                prisms.append({"name": f"Stripe{j}{side}{k}_{i}", "spindle": name, "kind": "health", "at": at,
                               "size": [0.9, 1.6 if j else 2.0, 7.2 if i == 0 else 6.4], "axis": [nxt[c] - at[c] for c in range(3)]})
    # the rim's own plate, the keel of the shell between the bands
    at = turned(tube(D(16.5), 0.0), k)
    prisms.append({"name": f"Keel{k}", "spindle": f"Rim{k}", "kind": "health", "at": [at[0], at[1], at[2] - 0.2], "size": [1.2, 0.8, 3.6],
                   "axis": [0.0, math.cos(D(16.5)) * (1 if k == 0 else -1), -math.sin(D(16.5))]})
    # the shell between: rim to flank to inner side, both flanks, skinned
    membranes += [{"name": f"Upper{k}", "a": f"Rim{k}", "b": f"FlankA{k}", "across": 3},
                  {"name": f"Lower{k}", "a": f"FlankA{k}", "b": f"Inner{k}", "across": 3}]

PART = member("NautilusChamber", N, limbs, prisms, membranes,
              premise="One chamber of the nautilus's coiled shell: a bent length of tube ringed with tiger bands, laid along the spiral.",
              feel="Still, buoyant, a ratchet of growth.", rear=2 * RHO + LIFT)
