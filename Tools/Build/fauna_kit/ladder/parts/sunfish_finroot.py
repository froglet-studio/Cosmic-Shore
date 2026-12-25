"""SunfishFinroot: the root of the Moon Mola's two tall fins, the one above and its twin below, springing from the
disc's rim just ahead of the cut, swept back a little; their rays run in through the body to the keel.

THE REAL ANIMAL (Mola mola): the dorsal and anal fins are tall, stiff, mirror images of each other, set far back on
the body; they are the fish's engine, flapped together (Watanabe and Sato 2008, PLoS ONE 3:e3446). Their supports
(pterygiophores) run deep into the body (from memory, not looked up).
THE HYPERSEA'S: with no up, the two fins are the member's 2-fold turn, both in the icon plane (the member's own y). This
member carries each fin's base, from the keel out past the rim; the fin chains carry them on to their tips.
"""
from _env import K, member, math

N = 2
SW = math.tan(math.radians(12.0))      # the fins' sweep back (chosen)
RIM = 17.6                             # where the disc's rim crosses the fin, at scale 1 (the disc's radius there)
OUT = 31.0                             # where this member hands the fin to the fin chain
prisms, membranes, limbs = [], [], []
keel = K.grown("Keel", None, [[0, 0, 1.6], [0, 0, -3.0], [0, 0, -6.0]], girth=(0.9, 0.7), design="core", step=1.6,
               sway={"dir": [1, 0, 0], "amp": 0.4, "waves": 0.3})


def mid(r):
    """The fin's centre line (z) at radius r, and its chord there."""
    return -4.2 - max(0.0, r - RIM) * SW, 15.0 - 0.3 * max(0.0, r - RIM)


flap = {"dir": [1, 0, 0], "amp": 1.6, "waves": 0.35, "pow": 1.5}
for k, a in enumerate(K.angles(N, phase=90.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    # the ray (the fin's mast) runs in from the keel; the two edges spring from it inside the rim and open to the base
    ray = K.grown(f"Ray{k}", "Keel", [P(1.0, -2.6)] + [P(r, mid(r)[0]) for r in (6.0, 11.0, RIM, 24.0, OUT)],
                  girth=(0.35, 0.3), design="vein", step=1.6, sway=dict(flap, phase=0.3))
    s0 = K.along(ray, 0.3)[0]
    r0, z0 = K.rz(s0)
    lead = [P(r0, z0)] + [P(r, mid(r)[0] + 0.5 * mid(r)[1] * min(1.0, (r - r0) / (RIM - r0)) ** 0.6) for r in (14.0, RIM, 24.0, OUT)]
    hind = [P(r0, z0)] + [P(r, mid(r)[0] - 0.5 * mid(r)[1] * min(1.0, (r - r0) / (RIM - r0)) ** 0.6) for r in (14.0, RIM, 24.0, OUT)]
    L = K.grown(f"Fin{k}", f"Ray{k}", lead, girth=(0.4, 0.6), design="spar", step=1.3, sway=flap)
    H = K.grown(f"FinHind{k}", f"Ray{k}", hind, girth=(0.35, 0.5), design="spar", step=1.4, sway=dict(flap, phase=0.6))
    limbs += [L, H, ray]
    membranes.append({"name": f"FinWeb{k}", "a": f"Fin{k}", "b": f"FinHind{k}", "across": 4})
    for i, t in enumerate((0.62, 0.79, 0.96)):
        at, axis = K.along(H, t)
        prisms.append({"name": f"Hind{k}_{i}", "spindle": f"FinHind{k}", "kind": "health", "at": at, "size": [0.6, 2.4, 3.4], "axis": axis})
    for i, t in enumerate((0.7, 0.84, 0.97)):
        at, axis = K.along(ray, t)
        prisms.append({"name": f"Ray{k}_{i}", "spindle": f"Ray{k}", "kind": "health", "at": at, "size": [0.6, 2.4, 3.4], "axis": axis})

PART = member("SunfishFinroot", N, [keel] + limbs, prisms, membranes,
              premise="The roots of the Moon Mola's two tall fins, the one above and its twin below, rayed deep into the disc.",
              feel="Two blades beating as one.", rear=6.6, nest=0.0)
