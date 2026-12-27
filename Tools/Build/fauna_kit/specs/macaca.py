"""The Macaca: two snow monkeys in the hot water.

THE REAL ANIMAL (Macaca fuscata): the Japanese macaque, which lives further north than any other monkey. In the winter of
1963 a young female went into a hot spring after some beans. Her friends followed. It is now what they do all winter: they
sit in it up to the chest with snow on their heads and their eyes shut, and the high-born get the best places.

THE HYPERSEA'S: N = 2, a monkey to each side, facing you, cheek to cheek at the heart: a bare face in a thick ruff, a cap of
snow, shoulders, and then the water, a round basin of it, with the steam going up.

PRISMS: 2 on each ruff (4) + 2 on each shoulder (4) + 2 along the basin to each side (4) + 1 sting = 13.
MOTION (science): they breathe; the steam wanders; nobody gets out.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 84.0
STEAM = {"dir": [1, 0, 0], "amp": 4.0, "waves": 0.8, "pow": 1.2}
RIPPLE = {"dir": [0, 0, 1], "amp": 1.6, "waves": 1.0, "pow": 1.0}
BOB = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.2}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}

def shape(name, parent, points, girth=(1.4, 1.1), step=2.8, **own):
    """One closed outline, rooted on its parent where its first point falls. K.fill names it afterwards."""
    root = near(parent, points[0]) if parent else points[0]
    return rib(name, parent["name"] if parent else None, [root] + points[1:] + [root], girth, step, **own)



def ring(name, parent, r, z, size, a, girth=(1.0, 1.0), step=1.4):
    """A round outline at (r, z): an eye, a pupil."""
    pts = [K.polar(r + size * math.cos(t * math.pi / 4), a, z + size * math.sin(t * math.pi / 4)) for t in range(9)]
    return shape(name, parent, pts[:-1], girth, step)




def rib(name, parent, points, girth=(1.4, 1.0), step=3.0, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


def near(limb, p):
    """The point of a limb nearest to p: where a part is rooted on it."""
    return min((K.along(limb, v / 120)[0] for v in range(121)), key=lambda q: math.dist(p, q))


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -0.3 * LONG], [0, 0, -0.7 * LONG], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.3), design="spar", step=2.2, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    turn = [math.pi - q * math.pi / 5 for q in range(11)]
    fur = [P(20.0 + (16.6 + (1.8 if q % 2 else 0.0)) * math.cos(u), -8.0 + (15.6 + (1.8 if q % 2 else 0.0)) * math.sin(u)) for q, u in enumerate(turn)]
    face = [P(20.0 + x, -9.6 + z) for x, z in ((-9.4, 0.6), (-8.4, 6.6), (-3.6, 8.6), (0.0, 6.0), (3.6, 8.6), (8.4, 6.6), (9.4, 0.6), (7.4, -5.6), (4.6, -11.4), (-4.6, -11.4), (-7.4, -5.6))]
    face = [face[0], face[1], face[2], face[3], face[4], face[5], face[6], face[7], face[8], face[9], face[10]]
    ruff = rib(f"Ruff{k}", "Core", [near(core, P(0.0, -5.0))] + fur, (1.9, 1.7), 2.6, sway=BOB)
    mask = rib(f"Mask{k}", f"Ruff{k}", [near(ruff, fur[0])] + face + face[:1], (1.7, 1.5), 2.2, sway=BOB)
    limbs += [ruff, mask]
    membranes.append(K.web(ruff, mask, 3, every=2.6))          # thick fur, round a bare dark face
    for j, r in enumerate((15.4, 24.6)):
        limbs.append(ring(f"Lamp{k}_{j}", mask, r, -7.4, 2.4, a, (1.5, 1.5)))
    limbs.append(shape(f"Muzzle{k}", mask, [P(15.4, -15.0), P(20.0, -11.6), P(24.6, -15.0), P(24.0, -19.6), P(20.0, -21.0), P(16.0, -19.6)], (1.5, 1.3), 2.0))
    limbs.append(rib(f"Smile{k}", f"Muzzle{k}", [near(limbs[-1], P(16.6, -17.6)), P(20.0, -18.8), P(23.4, -17.6)], (1.4, 1.2), 1.6))
    for j, s in enumerate((-1, 1)):          # ears, just clear of the fur
        limbs.append(shape(f"Ear{k}_{j}", ruff, [P(20.0 + s * 16.4, -4.0), P(20.0 + s * 20.6, -1.6), P(20.0 + s * 21.4, -6.6), P(20.0 + s * 17.4, -10.0)], (1.4, 1.3), 1.8, sway=BOB))
    limbs.append(shape(f"Snow{k}", ruff, [P(9.0, 6.4), P(12.0, 10.4), P(20.0, 12.6), P(28.0, 10.4), P(31.0, 6.4), P(20.0, 9.4)], (1.6, 1.4), 2.4, sway=BOB))
    out = rib(f"Upper{k}", f"Ruff{k}", [near(ruff, P(33.0, -17.0)), P(39.0, -23.0), P(45.0, -33.0), P(48.0, -45.0), P(48.0, -54.0)], (1.9, 1.5), 3.2)
    inn = rib(f"Lower{k}", f"Ruff{k}", [near(ruff, P(8.0, -18.0)), P(4.0, -24.0), P(2.0, -33.0), P(2.0, -45.0), P(2.0, -54.0)], (1.8, 1.4), 3.2)
    limbs += [out, inn]
    membranes.append(K.web(out, inn, 3, every=2.8))
    top = rib(f"Pool{k}", "Core", [near(core, P(0.0, -46.0)), P(8.0, -44.6), P(16.0, -46.6), P(24.0, -44.6), P(32.0, -46.6), P(40.0, -44.6), P(48.0, -46.6), P(56.0, -44.6), P(66.0, -46.0)], (1.9, 1.6), 3.0, sway=RIPPLE)
    low = rib(f"PoolIn{k}", "Core", [near(core, P(0.0, -74.0)), P(14.0, -73.6), P(28.0, -71.0), P(41.0, -66.0), P(53.0, -58.0), P(66.0, -46.0)], (1.9, 1.6), 3.8)
    limbs += [top, low]
    membranes.append(K.web(top, low, 4, every=3.2))
    for j, (r, z) in enumerate(((54.0, 0.0), (62.0, -12.0))):          # the steam
        limbs.append(rib(f"Wisp{k}_{j}", f"Pool{k}", [near(top, P(r, -45.0)), P(r + 4.0, z - 33.0), P(r - 3.0, z - 22.0), P(r + 4.0, z - 10.0), P(r - 1.0, z)], (2.4, 1.0), 3.4, sway=STEAM))
        limbs.append(rib(f"WispIn{k}_{j}", f"Pool{k}", [near(top, P(r + 5.0, -45.0)), P(r + 8.0, z - 33.0), P(r, z - 22.0), P(r + 7.0, z - 10.0), P(r - 1.0, z)], (2.0, 1.0), 3.4, sway=STEAM))
        membranes.append(K.web(limbs[-2], limbs[-1], 2, every=3.4))
    prisms += K.plates(ruff, (0.62, 0.69), (0.6, 2.0, 4.0)) + K.plates(out, (0.32, 0.66), (0.6, 2.0, 4.4)) + K.plates(low, (0.45, 0.75), (0.6, 2.0, 4.6))
for k in range(N):
    for part in (f"Muzzle{k}", f"Snow{k}", f"Lamp{k}_0", f"Lamp{k}_1", f"Ear{k}_0", f"Ear{k}_1"):
        K.fill(part, limbs, membranes, prisms)
    K.round_out(membranes, [f"WebUpper{k}Lower{k}", f"WebPool{k}PoolIn{k}"], 0.8)
    K.round_out(membranes, [f"WebMuzzle{k}Muzzle{k}In", f"WebLamp{k}_0Lamp{k}_0In", f"WebLamp{k}_1Lamp{k}_1In"], 0)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Smile{k}", "Muzzle{k}", "Snow{k}", "Wisp{k}_0", "Wisp{k}_1", "WispIn{k}_0", "WispIn{k}_1", "Lamp{k}_0", "Lamp{k}_1"]
FORMS = {
    "Time": K.form(limbs, N, "until spring, if possible.", grow=[("stream", "PoolIn{k}", 0.70, (0.6, 0.0, -0.8), 20.0)]),
    "Charge": K.form(limbs, N, "that was my place.", grow=[("blade", "Upper{k}", 0.30, (0.6, 0.3, 1.0), 13.0)], thorns=["PoolIn{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "hot water, all the way up.", grow=[("prop", "PoolIn{k}", 0.50, (0.2, 0.0, -1.0), 7.0)]),
    "Space": K.form(limbs, N, "the snow coming down on everything else.", grow=[("thread", "Pool{k}", 0.92, (1.0, 0.0, 0.3), 26.0)]),
}


SPEC = {
    "species": "Macaca",
    "premise": "Two monkeys up to the chest in hot water, with snow on their heads and their eyes shut. It is for not getting out yet.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 13.6,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Macaca fuscata (Japanese macaque)", "kept": ["a bare face in a thick ruff", "a cap of snow", "the hot water and the steam"],
              "changed": ["a pair cheek to cheek, the heart between them"], "vessel": "Rhino"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 22.0, "mouth_reach": 25.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Warm, slow, and unwilling to be moved."},
}
