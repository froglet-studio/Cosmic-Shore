"""LionfishCrown: one band of the lionfish's trunk, crowned with two long venom spines above and two below.

THE REAL ANIMAL: Pterois volitans carries 13 dorsal spines, long, separate and banded, joined only near their base
by a deeply notched membrane; its 2 pelvic and 3 anal spines carry the same venom glands in grooves along each spine
(Halstead 1965; Morris 2009, NOAA Tech. Memo NOS NCCOS 99). The body is laterally compressed and banded red and white.
A child draws: a striped fish with a crown of long stripy needles sticking up.
THE HYPERSEA'S: with no up, the dorsal crown and the anal/pelvic spines are the same crown twice (N = 2 about the
travel axis): each band of the trunk carries two spines on each side, far longer than the body is deep (exaggerated:
three times the trunk's depth), swept back, banded with plates, a danger prism at each venom tip. A notched web
joins each pair near the base only, so the spines read as separate needles. The barrel is deep and narrow.
"""
from _env import K, member, staves, skin

N = 2
prisms, membranes, spines = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -5.0], [0, 0, -12.0], [0, 0, -18.0]], girth=(0.9, 0.7), design="core", step=1.8,
               sway={"dir": [0, 1, 0], "amp": 0.6, "waves": 0.4})
SHAPES = [
    (0.0, [(1.0, 2.4), (11.0, 1.4), (16.6, -3.0), (17.0, -10.0), (16.0, -18.0)], [0.62, 0.86]),       # the deep side: the crest the spines rise from
    (90.0, [(1.0, 2.4), (7.0, 1.4), (9.6, -3.0), (9.8, -10.0), (9.2, -18.0)], [0.7]),               # the narrow flank (compressed)
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.7, 3.2, 4.4), step=2.0)
skin(N, SHAPES, membranes, across=3)
quill = {"dir": [0, 0, -1], "amp": 1.6, "waves": 0.35, "pow": 1.4}
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    crest = K.find(wall, f"Stave0_{k}")
    for j, (t, rake, reach) in enumerate(((0.3, 0.0, 1.0), (0.72, 4.0, 0.94))):
        r0, z0 = K.rz(K.along(crest, t)[0])
        L = 58.0 * reach
        pts = [P(r0, z0)] + [P(r0 + t * L, z0 - t * L * (0.22 + 0.2 * t) - rake * t) for t in (0.3, 0.6, 0.85, 1.0)]     # nearly upright needles, raked back toward the tip
        sp = K.grown(f"Spine{k}_{j}", crest["name"], pts, girth=(0.45, 0.12), design="whip", step=1.6, sway=dict(quill, phase=0.3 * j))
        flag = K.grown(f"Flag{k}_{j}", crest["name"], [pts[0], K.lerp(pts[0], pts[1], 0.6), K.lerp(pts[1], pts[2], 0.3)],
                       girth=(0.2, 0.08), design="vein", step=1.8, sway=dict(quill, amp=0.8, phase=0.3 * j))
        spines += [sp, flag]
        for i, tt in enumerate((0.42, 0.7)):
            at, axis = K.along(sp, tt)
            prisms.append({"name": f"Band{k}_{j}_{i}", "spindle": sp["name"], "kind": "health", "at": at, "size": [0.6, 1.4, 2.6], "axis": axis})
        at, axis = K.along(sp, 0.97)
        prisms.append({"name": f"Venom{k}_{j}", "spindle": sp["name"], "kind": "danger", "at": at, "size": [0.5, 0.5, 4.2], "axis": axis})
    membranes.append({"name": f"Web{k}", "a": f"Flag{k}_0", "b": f"Flag{k}_1", "across": 3})

PART = member("LionfishCrown", N, [keel] + wall + spines, prisms, membranes,
              premise="A band of the lionfish's trunk crowned with long separate venom spines, above and below alike.",
              feel="A slow bristling sway.", rear=18.0, nest=4.4)
