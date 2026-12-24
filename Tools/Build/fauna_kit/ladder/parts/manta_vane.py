"""MantaVane: one broad ray of the star manta's wing: a SECTOR of a fan, a ribbed vane widening from the body to the edge.

THE REAL ANIMAL: a manta's pectoral fin (Mobula birostris) is fused to the head and trunk; inside it the radial
cartilages fan out from the shoulder girdle toward the margin, side by side, skin stretched over them, and the fin
beats in slow, deep strokes (Rosenberger 2001, J. Exp. Biol. 204:379, on batoid fin rays; from memory, not looked up).
THE HYPERSEA'S: each wing is a FAN of rays from one root point at the wing's front corner. A ray is the piece of a
sector from D to D + L out from the root (at scale 1): a spar runs out along the member, and its two halves of vane
(N = 2) widen as they go, T of the distance out either side. So neighbouring rays whose half-angles add up meet edge
to edge whatever their lengths, and the wing is one surface: its outline is wherever each ray stops (the colony stops
each on the diamond). This part is a BROAD ray (9.5 degrees either side: four tile a wing); parts/manta_slat.py is the
slim radial laid over the seams, parts/manta_tip.py the pointed cap that closes the wingtip. `sector` is shared by all three.
DELIBERATELY BIG: the broad rays carry the outline down to 11 crystals; the radials over them go first.
"""
import math

from _env import K, member

N = 2
D = 24.0           # where the ray starts, out from the fan's root (scale 1)
L = 126.0          # its length: the ray runs from D to D + L = 6.25 D out from the root
HALF = 9.5          # the ray's half-angle, degrees (four of these tile a wing's fan)
NEST = 1.0


def sector(name, d, l, half, veins, plates, point=0.0, plate=(0.5, 2.2, 5.0), flap_amp=1.0, premise="", feel="", rear=None, spar_plates=()):
    """A sector panel of a fan: spar out along the member, `veins` (shares of the half-width) and a rim either side,
    membranes between, `plates` (shares along each vein) of health plates. `point` > 0 closes the far end to a point
    that far past the rim's end (a wingtip); 0 leaves it square across."""
    t = math.tan(math.radians(half))
    w = lambda z: t * (d - z)          # the vane's half-width at z (z <= 0)
    prisms, membranes, limbs = [], [], []
    flap = {"dir": [0, 1, 0], "amp": flap_amp, "waves": 0.5, "pow": 1.4}
    far = l + point
    spar = K.grown("Spar", None, [[0, 0, 2.6], [0, 0, -0.3 * far], [0, 0, -0.65 * far], [0, 0, -far]], girth=(1.1, 0.7),
                   design="spar", step=max(2.6, far / 40.0), sway=flap)
    limbs.append(spar)
    for i, s in enumerate(spar_plates):
        at, axis = K.along(spar, s)
        prisms.append({"name": f"Bead{i}", "spindle": "Spar", "kind": "health", "at": at, "size": [plate[0], plate[1], plate[2]], "axis": axis})
    for k, a in enumerate(K.angles(N, phase=0.0)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        names = []
        for j, f in enumerate(veins):
            end = -l - point * (1.0 - f)          # with a point, the inner veins run on toward it
            v = K.grown(f"Vein{k}{j}", "Spar", [[0, 0, 0.6 + 0.5 * j], P(f * w(0) * 0.6, 1.2 + 0.5 * j), P(f * w(0), 0.6), P(f * w(-l * 0.5), -l * 0.5),
                                                 P(f * w(-l), end)], girth=(0.5, 0.35), design="vein", step=max(2.8, l / 36.0),
                        sway=dict(flap, phase=0.25 + 0.25 * j))
            limbs.append(v)
            names.append(v["name"])
            for i, s in enumerate(plates if not spar_plates else ()):
                at, axis = K.along(v, s)
                prisms.append({"name": f"Scale{k}{j}{i}", "spindle": v["name"], "kind": "health", "at": at,
                               "size": [plate[0], plate[1] + plate[1] * s, plate[2]], "axis": axis})
        rim_pts = [[0, 0, 2.4], P(w(0) * 0.6, NEST + 1.0), P(w(0), NEST), P(w(-l * 0.5), -l * 0.5), P(w(-l), -l)]
        if point > 0:
            rim_pts += [P(w(-l) * 0.45, -l - point * 0.55), [0, 0, -far]]
        rim = K.grown(f"Rim{k}", "Spar", rim_pts, girth=(0.45, 0.3), design="frond", step=max(3.0, l / 34.0), sway=dict(flap, phase=0.8))
        limbs.append(rim)
        chain = ["Spar"] + names + [rim["name"]]
        for j in range(len(chain) - 1):
            membranes.append({"name": f"Web{k}{j}", "a": chain[j], "b": chain[j + 1], "across": 2})
    return member(name, N, limbs, prisms, membranes, premise=premise, feel=feel, rear=l if rear is None else rear, nest=NEST)


PART = sector("MantaVane", D, L, HALF, veins=(0.36, 0.7), plates=(0.4, 0.58, 0.76, 0.93),
              premise="A broad ray of the star manta's wing: a ribbed sector of the fan, widening out to the diamond's edge.",
              feel="A slow deep stroke that the whole wing takes.")
