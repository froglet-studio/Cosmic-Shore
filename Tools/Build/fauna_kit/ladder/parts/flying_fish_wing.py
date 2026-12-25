"""FlyingFishWing: one SECTOR of the flying fish's great fin-wing: a fan of fin rays with skin stretched between them,
its far edge an arc round the fin's root.

THE REAL ANIMAL (Exocoetidae): the pectoral fins are enormous, in the four-winged kinds (Cypselurus, Cheilopogon)
reaching back past the pelvic fins, and are held stiff and flat as gliding wings once the fish leaves the water; each
is a fan of jointed fin rays springing from the shoulder girdle, the leading rays longest, so the spread fin is a broad
rounded fan; glides run 50 m and more, up to some 400 m in a chain of re-launches (Davenport 1994, Rev. Fish Biol.
Fish. 4:184; Park and Choi 2010, J. Exp. Biol. 213:3269, the wing tested as a glider; figures from memory, not looked up).
A child draws: a little fish with two huge wings held straight out.
THE HYPERSEA'S: each wing is a FAN of these sectors from one root beside the body. A sector is the piece of the fan
from D to D + L out from the root (scale 1): a spar runs out along the member, two fin rays and a rim either side
(N = 2), all radial from the root, so neighbouring sectors meet edge to edge at any scale and the wing is one surface;
the far edge is an arc about the root, so a fan of sectors of different lengths makes the rounded, scalloped trailing
edge of a real fin. Two parts: this one, the BROAD leading sector (14 degrees either side, the swept blade that carries the wing's outline
down to three crystals), and parts/flying_fish_fan.py, the slimmer sectors behind it (9 degrees), built by the same
`sector` here. The leading sector is the longest, as the fish's leading rays are. Exaggerated (Garrett: "in
just the right places"): the span is about one and a half times the body's length (a real one, about one).
"""
import math

from _env import K, member

N = 2
D = 18.0           # where a sector starts, out from the fan's root (scale 1)
L = 82.0           # its length along its spar: it ends on the arc D + L out from the root
NEST = 1.0


def sector(name, half, rays, ray_plates, premise, feel):
    """A sector of the fin-wing's fan, `half` degrees either side of its spar: a stem back to the root, `rays` fin rays
    (shares of the half-angle) and a rim either side, all radial from the root (0, 0, D), the far end an arc of radius
    D + L about it; skin between; `ray_plates` health plates (shares along) on every ray, three beads on the spar."""
    R = D + L
    prisms, membranes, limbs = [], [], []

    def ray(f):
        th = math.radians(half * f)
        return [(r * math.sin(th), D - r * math.cos(th)) for r in (1.0, 0.3 * R, 0.55 * R, 0.78 * R, R)]

    tremble = {"dir": [0, 1, 0], "amp": 0.9, "waves": 0.4, "pow": 1.5}
    spar = K.grown("Spar", None, [[0, 0, 2.4], [0, 0, -0.3 * L], [0, 0, -0.65 * L], [0, 0, -L]], girth=(1.0, 0.5), design="spar",
                   step=2.8, sway=tremble)
    # the stem: from the crystal back toward the fan's root (this member's +z), so the rays spring from the root itself
    # and the wing meets the body with no gap (wire may lead its crystal by half the member's length)
    stem = K.grown("Stem", "Spar", [[0, 0, 2.4], [0, 0, 0.5 * D], [0, 0, D - 1.0]], girth=(0.8, 0.6), design="rib", step=2.4,
                   sway=dict(tremble, amp=0.3))
    limbs += [spar, stem]
    for i, s in enumerate((0.3, 0.55, 0.8)):
        at, axis = K.along(spar, s)
        prisms.append({"name": f"Bead{i}", "spindle": "Spar", "kind": "health", "at": at, "size": [0.6, 2.6, 4.4], "axis": axis})
    for k, a in enumerate(K.angles(N, phase=0.0)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        names = []
        for j, f in enumerate(rays):
            v = K.grown(f"Ray{k}{j}", "Stem", [[0, 0, D - 1.0]] + [P(x, z) for x, z in ray(f)[1:]], girth=(0.5, 0.3), design="rib",
                        step=2.6, sway=dict(tremble, phase=0.3 + 0.2 * j))
            limbs.append(v)
            names.append(v["name"])
            for i, s in enumerate(ray_plates[j]):
                at, axis = K.along(v, s)
                prisms.append({"name": f"Scale{k}{j}{i}", "spindle": v["name"], "kind": "health", "at": at, "size": [0.5, 2.2, 3.8], "axis": axis})
        arc = [(R * math.sin(math.radians(half * g)), D - R * math.cos(math.radians(half * g))) for g in (0.66, 0.33, 0.0)]
        rim = K.grown(f"Rim{k}", "Stem", [[0, 0, D - 1.0]] + [P(x, z) for x, z in ray(1.0)[1:]] + [P(x, z) for x, z in arc],
                      girth=(0.5, 0.3), design="frond", step=2.8, sway=dict(tremble, phase=0.8))
        limbs.append(rim)
        chain = ["Spar"] + names + [rim["name"]]
        for j in range(len(chain) - 1):
            membranes.append({"name": f"Web{k}{j}", "a": chain[j], "b": chain[j + 1], "across": 2})
    return member(name, N, limbs, prisms, membranes, premise=premise, feel=feel, rear=L, nest=NEST)


HALF = 14.0        # the broad leading sector's half-angle, degrees
PART = sector("FlyingFishWing", HALF, rays=(0.36, 0.7), ray_plates=((0.5, 0.75, 0.95), (0.42, 0.66, 0.88)),
              premise="The broad leading sector of the flying fish's great fin-wing: fin rays fanned from the root, held flat to glide.",
              feel="Held rigid; it only trembles.")
