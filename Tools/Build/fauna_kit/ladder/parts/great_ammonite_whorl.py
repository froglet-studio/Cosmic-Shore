"""GreatAmmoniteWhorl: one chamber of the great ammonite's coiled shell: a short length of flat whorl crossed by
raised ribs, a keel running round its outer rim.

THE REAL ANIMAL: an ammonite's shell is a tube coiled in one plane; in the evolute (serpenticone) forms such as
Dactylioceras the whorls barely overlap, so every whorl of the coil shows from the side, and each is crossed by
strong ribs running from the umbilicus over the flank to the venter (some 40 to 60 a whorl in Dactylioceras; the
count is from memory, not looked up). Many carry a keel along the venter (Harpoceras, Hildoceras). The whorl
widens by a constant ratio a turn (Raup 1966's W; about 2 or less for a serpenticone), so the coil is a logarithmic
spiral. A child draws: a flat spiral with lines across it, a "snail shell" with ribs.
THE HYPERSEA'S: the crystal sits on the shell's outer rim (the venter) and its +z points OUT of the coil. Turned
half round that axis, a length of tube bent round the coil's centre is itself again, so the member is N = 2: the
keel through the crystal runs both ways round the coil, and two raised ribs cross the tube each way, every rib a
full ring standing proud of the shell, with a plate over each shoulder and each flank. EXAGGERATED: the ribs (two
plates a flank on every rib, standing off the shell) and the keel, a blade on the rim. The colony lays ONE part
along the spiral, each chamber turned the same angle and scaled the same ratio as the one inside it.
"""
from _env import K, member, math

N = 2
RC = 30.0                  # the tube's centre line: its radius round the coil's centre
RHO = 8.4                  # the whorl's half height, out from the coil (0.28 of RC: evolute, the whorls just touch at W = 1.8)
WIDE = 5.2                 # the whorl's half width across the coil's plane (compressed: a FLAT shell)
SPAN = math.radians(14.4)  # how far each way round the coil the chamber's tube runs (the colony lays chambers 27 degrees apart)
RIBS = (math.radians(3.5), math.radians(10.25))      # where the ribs cross the tube, each way from the crystal (even spacing, 6.75 deg)
PROUD = 1.15               # how far a rib stands off the shell
KEEL = 2.2                 # the keel blade's height over the venter
LIFT = 3.6                 # the crystal stands this far off the rim (over the keel), so every plate lies behind its back face
CENTRE = RC + RHO + LIFT
prisms, membranes, limbs = [], [], []


def tube(phi, psi, out=0.0):
    """The point on the tube at angle phi round the coil (0 = the crystal) and psi round the tube (0 = the outer rim,
    90 = the +x flank, 180 = the inner side, against the whorl inside); `out` lifts it off the shell."""
    rx, ry = (RHO + out), (WIDE + out)
    r = RC + rx * math.cos(psi)
    return [round(ry * math.sin(psi), 6), round(r * math.sin(phi), 6), round(r * math.cos(phi) - CENTRE, 6)]


def turned(p, k):
    return [p[0], p[1], p[2]] if k == 0 else [-p[0], -p[1], p[2]]


still = lambda ph=0.0: {"dir": "radial", "amp": 0.25, "waves": 0.3, "phase": ph}      # a shell barely moves
D = math.radians
arc = lambda psi, out=0.0, n=5: [tube(SPAN * i / (n - 1), psi, out) for i in range(n)]

limbs.append(K.grown("Boss", None, [[0, 0, 0], [0, 0, -LIFT / 2], [0, 0, -(LIFT - KEEL)]], girth=(0.6, 0.5), design="core", step=1.6, sway=still()))
for k in range(N):
    T = lambda pts, k=k: [turned(p, k) for p in pts]
    # the keel: a blade on the rim, running round the coil from the crystal
    limbs.append(K.grown(f"Keel{k}", "Boss", T([tube(SPAN * i / 4, 0.0, KEEL) for i in range(5)]), girth=(0.5, 0.4), design="spar", step=2.4, sway=still(0.2)))
    # the septum: the ring through the crystal, down one flank to the inner side (the turned copy takes the other)
    limbs.append(K.grown(f"Septum{k}", "Boss", T([tube(0.0, 0.0, KEEL), tube(0.0, 0.0)] + [tube(0.0, D(a)) for a in (45, 95, 140, 180)]),
                         girth=(0.4, 0.3), design="rib", step=2.2, sway=still()))
    limbs.append(K.grown(f"Rim{k}", f"Septum{k}", T(arc(0.0)), girth=(0.32, 0.28), design="vein", step=2.4, sway=still(0.2)))
    # the tube's long lines: each flank (both ways round the coil) and the inner side
    limbs.append(K.grown(f"FlankA{k}", f"Septum{k}", T(arc(D(95))), girth=(0.3, 0.25), design="vein", step=2.4, sway=still(0.3)))
    limbs.append(K.grown(f"FlankB{k}", f"Septum{k}", T([tube(-SPAN * i / 4, D(95)) for i in range(5)]), girth=(0.3, 0.25), design="vein", step=2.4, sway=still(0.3)))
    limbs.append(K.grown(f"Inner{k}", f"Septum{k}", T(arc(D(180))), girth=(0.26, 0.22), design="vein", step=2.4, sway=still(0.4)))
    # the ribs: full rings standing proud of the shell, from the keel round each flank to the inner side
    for j, ph in enumerate(RIBS):
        for side, sg in (("P", 1.0), ("M", -1.0)):
            name = f"Rib{j}{side}{k}"
            pts = T([tube(ph, sg * D(a), PROUD * (1.0 if 0 < a < 175 else 0.4)) for a in (40, 80, 125, 172)])
            pts = T([tube(ph, 0.0, KEEL)]) + pts
            limbs.append(K.grown(name, f"Keel{k}", pts, girth=(0.5, 0.32), design="rib", step=2.2, sway=still(0.5 + 0.2 * j)))
            for i, (a0, a1, ln) in enumerate(((30.0, 58.0, 3.6), (88.0, 128.0, 4.8))):     # over the shoulder, down the flank
                at = turned(tube(ph, sg * D((a0 + a1) / 2), PROUD + 0.5), k)
                p0, p1 = turned(tube(ph, sg * D(a0), PROUD), k), turned(tube(ph, sg * D(a1), PROUD), k)
                prisms.append({"name": f"Rib{j}{side}{k}_{i}", "spindle": name, "kind": "health", "at": at,
                               "size": [1.0, 1.1, ln], "axis": [p1[c] - p0[c] for c in range(3)]})
    # the shell between: rim to flank to inner side, both flanks, skinned
    membranes += [{"name": f"Upper{k}", "a": f"Rim{k}", "b": f"FlankA{k}", "across": 2},
                  {"name": f"Lower{k}", "a": f"FlankA{k}", "b": f"Inner{k}", "across": 2},
                  {"name": f"UpperB{k}", "a": f"Rim{1 - k}", "b": f"FlankB{k}", "across": 2},
                  {"name": f"LowerB{k}", "a": f"FlankB{k}", "b": f"Inner{1 - k}", "across": 2}]

PART = member("GreatAmmoniteWhorl", N, limbs, prisms, membranes,
              premise="One chamber of the great ammonite's flat coiled shell: a length of whorl crossed by raised ribs, a keel on its rim.",
              feel="Still, ancient, a ratchet of growth.", rear=2 * RHO + LIFT)
