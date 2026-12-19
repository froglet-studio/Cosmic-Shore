"""SailfishTrunk: a rear segment of the sailfish's trunk, behind the sail: the same narrow barrel, and a low fin ridge.

THE REAL ANIMAL: behind the sail a sailfish's back runs bare to the tiny second dorsal and the tail stock; the sail
ends well before the tail, which is what gives it its front-heavy fan. Here the sail's last spines dwindle into a low
ridge on both faces (N = 2), so the outline narrows into the stock.
ORIGINAL NOTE (the sail segment this copies):

THE REAL ANIMAL: Istiophorus's first dorsal fin is a sail of long spines joined by membrane, taller than the body is
deep (about 150% of the body depth); it runs from the nape most of the way to the tail. Sailfish fold it flat into a
groove to sprint, and raise it to herd and corral a bait ball (Domenici et al. 2014, Proc. R. Soc. B 281:20140444).
THE HYPERSEA'S: with no up (N = 2) the sail is raised on both faces of the body: each segment stands three raked
spines on each, webbed between, their bare tips poking past the web so the sail's edge is scalloped. Exaggerated: the
spines stand four to five times the trunk's own half-depth (bonkers on purpose). The spines sway fore and aft: the
fold and the raise.
"""
from _env import K, member, staves, skin

N = 2
prisms, membranes, rays = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.4], [0, 0, -5.0], [0, 0, -12.0], [0, 0, -19.0]], girth=(0.8, 0.6), design="core", step=1.8,
               sway={"dir": [1, 0, 0], "amp": 0.6, "waves": 0.4})
SHAPES = [
    (0.0, [(1.0, 2.4), (8.0, 1.0), (12.0, -4.0), (12.0, -12.0), (11.0, -19.0)], []),                 # the dorsal / ventral ridge: the sail stands on it
    (90.0, [(1.0, 2.4), (5.0, 1.0), (7.0, -4.0), (7.0, -12.0), (6.6, -19.0)], [0.55]),                # the flank: a sailfish is narrow
    (45.0, [(1.0, 2.0), (6.6, 0.6), (9.6, -4.0), (9.6, -12.0), (9.0, -19.0)], [0.7]),
    (135.0, [(1.0, 2.0), (6.6, 0.6), (9.6, -4.0), (9.6, -12.0), (9.0, -19.0)], [0.7]),
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.6, 2.6, 3.8), design="rib", step=2.2)
skin(N, SHAPES, membranes, across=2)
fold = {"dir": [0, 0, -1], "amp": 3.0, "waves": 0.35, "pow": 1.4}          # the fold and the raise: the spines swing fore and aft
RAYS = [(-2.6, 24.0, 9.0, True), (-10.8, 20.0, 9.0, True), (-19.0, 17.0, 9.0, False)]   # (z on the ridge, spine's reach from the axis, rake back, plated?)
# the spines fall 0.9 from first to last: segments scaled 0.9 apart join in one line, so the sail's crest slopes away aft
# the last spine stands where the next segment's first one does (its crystal is 17 behind this one's at scale 1), so the
# webs of neighbours meet and the sail runs on unbroken; it carries no plates, so it never sits inside that one's


def at_z(limb, z):
    return min((abs(K.along(limb, i / 40.0)[0][2] - z), i / 40.0) for i in range(41))[1]



for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    ridge = K.find(wall, f"Stave0_{k}")
    for i, (zr, reach, rake, plated) in enumerate(RAYS):
        r0, z0 = K.rz(K.along(ridge, at_z(ridge, zr))[0])
        ray = K.grown(f"Ray{k}_{i}", ridge["name"], [P(r0, z0), P(r0 + 0.5 * (reach - r0), z0 - 0.45 * rake), P(reach, z0 - rake)],
                      girth=(0.5, 0.18), design="vein", step=2.6, sway=dict(fold, phase=0.2 * i))
        tip = K.grown(f"Tip{k}_{i}", ray["name"], [P(reach, z0 - rake), P(reach + 3.0, z0 - rake - 1.2)], girth=(0.18, 0.06),
                      design="whip", step=2.0, sway=dict(fold, amp=1.0))
        rays += [ray, tip]
        for j, u in enumerate((0.5, 0.88) if plated else ()):
            at, axis = K.along(ray, u)
            prisms.append({"name": f"Spine{k}_{i}_{j}", "spindle": ray["name"], "kind": "health", "at": at, "size": [0.5, 1.2, 3.0], "axis": axis})
    for i in range(len(RAYS) - 1):
        membranes.append({"name": f"Sail{k}_{i}", "a": f"Ray{k}_{i}", "b": f"Ray{k}_{i + 1}", "across": 4})

PART = member("SailfishTrunk", N, [keel] + wall + rays, prisms, membranes,
              premise="A rear segment of the sailfish's trunk: the sail dwindled to a low ridge, the body narrowing to the stock.",
              feel="A lean flank.", rear=19.0, nest=4.6)
