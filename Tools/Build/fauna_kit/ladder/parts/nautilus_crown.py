"""NautilusCrown: the nautilus's crown of tentacles: a sheath cup round the mouth and a sheaf of long curling
tentacles streaming out of it, the longest pair carrying the stings.

THE REAL ANIMAL: a nautilus has some ninety suckerless tentacles (cirri) in rings round its mouth, each drawn out of
a sheath; they grip with ridges, not suckers, and trail behind the shell as it jets shell-first. A child draws: a
bunch of wiggly lines coming out of the shell's mouth.
THE HYPERSEA'S: exaggerated: a crown longer than the shell is wide, flaring like a comet's tail. Six sheaths stand
round the mouth, skinned into a cup; out of each come two tentacles, one flaring wide and curling in at its tip, one
streaming straight back. The colony lays two crowns, the second turned a twelfth round, so the sheaf reads as many.
"""
from _env import K, member

N = 2
prisms, membranes, limbs = [], [], []
mouth = K.grown("Mouth", None, [[0, 0, 0], [0, 0, -2.5], [0, 0, -5.0]], girth=(0.7, 0.5), design="core", step=1.6,
                sway={"dir": [1, 0, 0], "amp": 0.3, "waves": 0.3})
limbs.append(mouth)
SHEATHS = (0.0, 60.0, 120.0)            # three sheaths a half turn, six round the mouth
ring = []
for j, off in enumerate(SHEATHS):
    for k, a in enumerate(K.angles(N, phase=90.0 + off)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        sh = f"Sheath{j}_{k}"
        sheath = K.grown(sh, "Mouth", [[0, 0, -2.0], P(2.6, -4.5), P(4.6, -8.0), P(5.4, -11.0)], girth=(0.5, 0.4), design="spar", step=1.8,
                         sway={"dir": "radial", "amp": 0.5, "waves": 0.3, "phase": 0.2 * j})
        limbs.append(sheath)
        ring.append(((off + 180.0 * k) % 360.0, sh))
        at, axis = K.along(sheath, 0.62)
        prisms.append({"name": f"Hood{j}_{k}", "spindle": sh, "kind": "health", "at": at, "size": [0.8, 1.8, 3.4], "axis": axis})
        lash = {"dir": "radial", "amp": 2.2, "waves": 0.7, "pow": 1.5, "phase": 0.15 * j + 0.5 * k}
        long = j == 0                          # the pair that carries the stings is the longest
        reach = 1.25 if long else 1.0
        wide = K.grown(f"Flare{j}_{k}", sh, [P(5.4, -11.0), P(8.6, -18.0 * reach), P(11.4, -28.0 * reach), P(11.6, -37.0 * reach), P(9.0, -44.0 * reach)],
                       girth=(0.42, 0.1), design="whip", step=1.8, sway=lash)
        straight = K.grown(f"Stream{j}_{k}", sh, [P(5.4, -11.0), P(6.0, -19.0), P(6.2, -28.0), P(5.0, -37.0)],
                           girth=(0.34, 0.08), design="whip", step=1.8, sway=dict(lash, phase=lash["phase"] + 0.3))
        limbs += [wide, straight]
        at, axis = K.along(wide, 0.38)
        prisms.append({"name": f"Ridge{j}_{k}", "spindle": wide["name"], "kind": "health", "at": at, "size": [0.6, 1.0, 3.2], "axis": axis})
        if long:
            tip = K.grown(f"Tip{j}_{k}", wide["name"], [P(9.0, -55.0), P(8.0, -59.0), P(7.6, -63.0)], girth=(0.2, 0.06), design="whip",
                          step=1.4, sway=dict(lash, amp=1.0))
            limbs.append(tip)
            prisms.append({"name": f"Sting{j}_{k}", "spindle": tip["name"], "kind": "danger", "role": "stinger", "at": P(7.6, -63.4),
                           "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})
        else:
            at, axis = K.along(straight, 0.7)
            prisms.append({"name": f"Cirrus{j}_{k}", "spindle": straight["name"], "kind": "health", "at": at, "size": [0.5, 0.9, 2.6], "axis": axis})
ring.sort()
for i, (_, a) in enumerate(ring):         # the sheath cup: every gap skinned
    membranes.append({"name": f"Cup{i}", "a": a, "b": ring[(i + 1) % len(ring)][1], "across": 2})

PART = member("NautilusCrown", N, limbs, prisms, membranes,
              premise="The nautilus's crown: a cup of sheaths round the mouth and a sheaf of long tentacles streaming from it, stings on the longest pair.",
              feel="A comet's tail of grasping lines.", rear=11.0)
