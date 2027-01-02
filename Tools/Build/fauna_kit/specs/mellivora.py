"""The Mellivora: two honey badgers, rump to rump.

THE REAL ANIMAL (Mellivora capensis): the skin is loose and as thick as a book, so that whatever bites it finds the badger has turned round inside and is biting back. It has been seen to be struck by a cobra, sleep it off for two hours, wake, and finish the cobra. It breaks into beehives. One in a zoo opened every gate that was built for it.

THE HYPERSEA'S: N = 2. Two long low animals side on, rumps to the heart, facing out: one solid pale cloak from the brow to the tail with a straight hem, the dark half below it left open, a flat head with hardly an ear, short thick legs and very long front claws.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): does not mind.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 124.0
FORE = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -94.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

WALK = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.2, "pow": 1.4}
WAG = {"dir": [0, 1, 0], "amp": 8.0, "waves": 0.3, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = K.domed(a, -8.0, 30.0, 14.0, droop=0.3, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(8.0, 2.0), P(20.0, 4.0), P(40.0, 6.0), P(58.0, 3.0), P(72.0, 1.0), P(84.0, -2.0), P(94.0, -6.0), P(101.0, -12.0)], (2.8, 1.8), 5.0)          # the under side
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(5.0, -12.0), P(11.0, -26.0), P(24.0, -32.0), P(44.0, -32.0), P(60.0, -31.0), P(74.0, -32.0), P(86.0, -28.0), P(96.0, -19.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the back
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    x = rib(f"Vane{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(8.0, -19.0))), P(16.0, -28.0), P(26.0, -30.5), P(44.0, -30.5), P(60.0, -29.5), P(74.0, -30.0), P(85.0, -26.0)], (1.4, 1.2), 7.0, normal=out)          # the pale cloak, solid
    y = rib(f"VaneIn{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(6.0, -14.0))), P(16.0, -15.0), P(28.0, -16.0), P(44.0, -16.0), P(60.0, -17.0), P(74.0, -20.0), P(86.0, -23.0)], (1.4, 1.2), 7.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 5))
    limbs.append(rib(f"Ring{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(91.0, -24.0))), P(90.2, -16.8), P(91.5, -16.0), P(91.7, -14.4), P(90.6, -13.3), P(89.0, -13.5), P(88.2, -14.8), P(88.7, -16.3), P(90.2, -16.8)], (1.4, 1.4), 3.0, normal=out))
    for q, (r0, f) in enumerate(((14.0, -3.0), (23.0, 0.0), (62.0, -2.0), (71.0, 1.0))):          # four legs, each a post with a foot
        a0, a1 = (min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0 + d, 0.0))) for d in (-3.4, 3.4))
        limbs.append(rib(f"Stride{k}_{q}", f"Fore{k}", [a0, P(r0 - 2.4 + f, 12.5), P(r0 - 2.4 + f, 25.0), P(r0 + 5.1 + f, 25.0), P(r0 + 2.0 + f, 20.0), P(r0 + 2.0 + f, 10.5), a1], (1.8, 1.8), 7.0, normal=out, sway=WALK))
    limbs.append(rib(f"Mask{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(7.0, -18.0))), P(3.5, -26.0), P(4.0, -36.0), P(9.0, -41.0)], (4.0, 1.4), 5.0, normal=out, sway=WAG))          # a short brush of a tail, up
    limbs.append(rib(f"Crest{k}", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(95.0, -6.0))), P(90.0, -8.0), P(85.0, -8.0)], (1.4, 1.0), 4.0, normal=out))          # the line of the mouth
    limbs.append(rib(f"Peak{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(78.0, -31.0))), P(77.0, -19.0), P(80.0, -15.0), P(82.0, -19.0)], (1.4, 1.0), 4.0, normal=out))          # a little ear, flat to the head
    paw = limbs[-4]
    for q in range(3):          # very long front claws
        limbs.append(rib(f"Thorn{k}_{q}", f"Stride{k}_3", [K.along(paw, 0.42 + 0.04 * q)[0], P(80.0 + 1.0 * q, 24.0 - 2.0 * q), P(86.0 + 1.5 * q, 27.0 - 2.5 * q)], (1.4, 0.5), 3.0, normal=out))
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Stride{k}_0", f"Stride{k}_1", f"Stride{k}_2", f"Stride{k}_3",):
        K.fill(outline, limbs, membranes, prisms)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Ring{k}_0", "Vane{k}", "VaneIn{k}", "Crest{k}", "Peak{k}", "Thorn{k}_0", "Thorn{k}_1", "Thorn{k}_2"]
FORMS = {
    "Time": K.form(limbs, N, "does not mind.", grow=[("stream", "Mask{k}", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "sleeps it off.", grow=[("blade", "Stride{k}_2", 0.28, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "opened every gate.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "turned round inside.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Mellivora",
    "premise": "Two honey badgers, rump to rump.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Honey badgers (Mellivora capensis)", "kept": ["two long low animals side on, rumps to the heart, facing out", "one solid pale cloak from the brow to the tail with a straight hem, the half below it open", "a flat head with hardly an ear, short thick legs, very long front claws"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Does not mind."},
}
