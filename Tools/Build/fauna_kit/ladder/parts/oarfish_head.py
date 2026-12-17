"""OarfishHead: the oarfish's head and its blazing crest: a blunt blade of a head and a plume of long red rays.

THE REAL ANIMAL: the dorsal fin of Regalecus glesne begins on the head, and its first rays are greatly lengthened
into a crest of red streamers, each with a fleshy flag near its tip; it is what gave the fish its old name, "king of
herrings". The head is small, blunt and deep, the mouth a little protrusible slot.
THE HYPERSEA'S: exaggerated on purpose: the crest is a plume three times the body's depth, eight rays a side (N = 2,
no up, so it blazes from both edges), each standing up and streaming back along the body, a red flag (a prism) at its tip.
Behind the crest the fin rim starts, the same fin every segment carries, so head and ribbon are one outline.
"""
from _env import K, member, math

N = 2
L = 24.0         # the head's length behind its crystal: where the first segment joins
H = 4.5          # the blade's half-depth (the segments' own)
F = 10.0         # the fin's height outside the flank
BEND = 0.4       # how far a crest ray streams back at its tip, as a share of its length
prisms, membranes, limbs = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.4], [0, 0, -8.0], [0, 0, -16.0], [0, 0, -L]], girth=(0.8, 0.6), design="spar", step=2.0,
               sway={"dir": [1, 0, 0], "amp": 0.3, "waves": 0.4})
limbs.append(keel)
CREST = [(90.0, 7.6, 4.0), (88.0, 5.6, -4.0), (84.0, 3.6, -12.0), (78.0, 1.6, -20.0), (70.0, -0.4, -28.0), (62.0, -2.4, -36.0), (54.0, -4.4, -44.0), (46.0, -6.4, -52.0)]    # each ray: length, root (z), lean (deg, + forward)
for k, a in enumerate(K.angles(N, phase=90.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    out = K.polar(1.0, a, 0.0)
    brow = K.grown(f"Brow{k}", "Keel", [P(0.7, 2.0), P(1.6, 9.0), P(4.4, 9.4), P(H, 5.0), P(H, -6.0), P(H, -15.0), P(H, -L)], girth=(0.5, 0.4),
                   design="vein", step=2.0, sway={"dir": [1, 0, 0], "amp": 0.4, "waves": 0.5},
                   barbs={"count": 6, "length": [F * 1.3, F * 1.3], "angle": 62.0, "sides": 1, "dir": out, "flutter": 0.2, "from": 0.62, "to": 0.98})
    rim = K.grown(f"Rim{k}", f"Brow{k}", [P(H, -6.0), P(H + F * 0.8, -8.0), P(H + F, -14.0), P(H + F, -L - 3.0)], girth=(0.35, 0.3), design="vein", step=2.0,
                  sway={"dir": [1, 0, 0], "amp": 1.6, "waves": 1.0})
    limbs += [brow, rim]
    membranes.append({"name": f"Cheek{k}", "a": "Keel", "b": f"Brow{k}", "across": 3})
    membranes.append({"name": f"Fin{k}", "a": f"Brow{k}", "b": f"Rim{k}", "across": 3})
    for j, (ln, z0, lean) in enumerate(CREST):
        r0 = H if z0 < 5.0 else 5.4
        c, s = math.cos(math.radians(lean)), math.sin(math.radians(lean))
        pts = [P(r0 + ln * u * c, z0 + ln * u * s - BEND * ln * u * u) for u in (0.0, 0.25, 0.5, 0.75, 1.0)]     # out along its lean, streaming back
        ray = K.grown(f"Plume{k}_{j}", f"Brow{k}", pts, girth=(0.45, 0.18), design="vein", step=3.0,
                      sway={"dir": [1, 0, 0], "amp": 3.0, "waves": 0.6, "pow": 1.5, "phase": 0.25 * j})
        limbs.append(ray)
        at, axis = K.along(ray, 0.95)
        prisms.append({"name": f"Flag{k}_{j}", "spindle": ray["name"], "kind": "health", "at": at, "size": [0.6, 2.4, 5.6], "axis": axis})
    for i, t in enumerate((0.62, 0.9)):
        at, axis = K.along(brow, t)
        prisms.append({"name": f"Scale{k}_{i}", "spindle": f"Brow{k}", "kind": "health", "at": [at[0] * 0.8, at[1] * 0.8, at[2]], "size": [0.5, 2.6, 4.2], "axis": axis})

PART = member("OarfishHead", N, limbs, prisms, membranes,
              premise="The oarfish's head: a blunt blade crowned with a plume of long red rays, each with a flag at its tip.",
              feel="A blazing crown that streams back.", rear=L)
