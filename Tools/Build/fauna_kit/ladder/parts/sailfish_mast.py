"""SailfishMast: the first segment behind the head, where THE SAIL rises: its tallest spines, standing nearly upright
at the front and fanning back, so one segment alone is already a sail (a sailfish of 2 crystals is a bill under a sail).
ORIGINAL NOTE (the sail segment it extends):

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
keel = K.grown("Keel", None, [[0, 0, 2.4], [0, 0, -7.0], [0, 0, -16.0], [0, 0, -26.0]], girth=(0.8, 0.6), design="core", step=2.4,
               sway={"dir": [1, 0, 0], "amp": 0.6, "waves": 0.4})
SHAPES = [
    (0.0, [(1.0, 2.4), (8.0, 1.0), (12.0, -4.0), (12.4, -15.0), (11.4, -26.0)], []),                 # the dorsal / ventral ridge: the sail stands on it
    (90.0, [(1.0, 2.4), (5.6, 1.0), (8.0, -4.0), (8.2, -15.0), (7.6, -26.0)], [0.4, 0.75]),                # the flank: a sailfish is narrow
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.6, 2.6, 3.8), design="rib", step=3.0)
skin(N, SHAPES, membranes, across=2)
fold = {"dir": [0, 0, -1], "amp": 3.0, "waves": 0.35, "pow": 1.4}          # the fold and the raise: the spines swing fore and aft
RAYS = [(-4.0, 62.0, 1.0, True), (-9.5, 66.0, 4.0, True), (-15.0, 66.0, 7.5, True), (-20.5, 63.0, 11.0, True), (-26.0, 60.0, 15.0, False)]   # (z on the ridge, spine's reach from the axis, rake back, plated?)
# the front spine stands upright (the sail's leading edge), each after it rakes further back, so the segment is a fan; the last
# matches the next segment's first (rake 15) and its reach times this scale is that one's reach times its scale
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
                      girth=(0.5, 0.18), design="vein", step=3.4, sway=dict(fold, phase=0.2 * i))
        tip = K.grown(f"Tip{k}_{i}", ray["name"], [P(reach, z0 - rake), P(reach + 6.0, z0 - rake - 2.2)], girth=(0.18, 0.06),
                      design="whip", step=3.0, sway=dict(fold, amp=1.0))
        rays += [ray, tip]
        for j, u in enumerate((0.5, 0.88) if plated else ()):
            at, axis = K.along(ray, u)
            prisms.append({"name": f"Spine{k}_{i}_{j}", "spindle": ray["name"], "kind": "health", "at": at, "size": [0.5, 1.4, 4.4], "axis": axis})
    for i in range(len(RAYS) - 1):
        membranes.append({"name": f"Sail{k}_{i}", "a": f"Ray{k}_{i}", "b": f"Ray{k}_{i + 1}", "across": 3})

PART = member("SailfishMast", N, [keel] + wall + rays, prisms, membranes,
              premise="The segment where the sailfish's sail rises: its tallest spines, upright in front and fanning back.",
              feel="A sail snapped open.", rear=26.0, nest=4.6)
