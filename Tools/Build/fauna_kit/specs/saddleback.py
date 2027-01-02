"""The Saddleback: two belted pigs, tail to tail.

THE REAL ANIMAL (Sus scrofa domesticus, the British Saddleback): a big black pig with a white band over its shoulders that runs down both front legs, as if somebody had thrown a towel across it. Its ears are so long they hang over its eyes, so it goes by nose, and a pig's nose can find a truffle a hand's breadth under the ground. There were once so few left that the two old breeds, from Essex and from Wessex, had to be made into one.

THE HYPERSEA'S: N = 2. Two long pigs side on, tails to the heart, facing out: one solid band over the shoulders and down the front leg, a solid lop ear hanging forward over the eye, a straight snout ending in a solid round disc, a curled tail, a row of teats, four short legs.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): stay out all winter.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(6.0, 2.0), P(18.0, 9.0), P(34.0, 13.0), P(52.0, 13.0), P(68.0, 11.0), P(80.0, 8.0), P(90.0, 4.0), P(101.0, 1.0), P(112.0, 0.0), P(114.0, -7.0)], (2.8, 1.8), 5.0)          # the under side
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(6.0, -22.0), P(16.0, -30.0), P(34.0, -30.0), P(52.0, -29.0), P(68.0, -32.0), P(80.0, -34.0), P(89.0, -31.0), P(98.0, -19.0), P(113.0, -14.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the back
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    u = rib(f"Bar{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(58.0, -30.0))), P(56.0, -16.0), P(55.0, 0.0), min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(56.0, 13.0)))], (1.8, 1.0), 5.0, normal=out)          # the belt, right round the middle
    v = rib(f"BarIn{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(71.0, -32.5))), P(72.0, -16.0), P(71.0, 0.0), min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(70.0, 10.5)))], (1.8, 1.0), 5.0, normal=out)
    limbs += [u, v]
    membranes.append(K.web(u, v, 6))
    x = rib(f"Lobe{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(81.0, -34.0))), P(82.0, -21.0), P(97.0, -9.0)], (1.6, 0.8), 5.0, normal=out)          # the ear, a drooping leaf
    y = rib(f"LobeIn{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(89.0, -31.0))), P(95.0, -20.0), P(97.5, -10.0)], (1.4, 0.8), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 3))
    a = rib(f"Flank{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(111.0, -14.5))), P(112.0, -8.0), P(111.0, 0.5)], (1.2, 1.2), 4.0, normal=out)          # the disc at the end of the snout
    b = rib(f"FlankIn{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(113.0, -14.0))), P(119.0, -8.0), P(117.0, 2.5)], (1.2, 1.2), 4.0, normal=out)
    limbs += [a, b]
    membranes.append(K.web(a, b, 2))
    for q in range(4):          # the teats
        r0 = 30.0 + 7.0 * q
        limbs.append(rib(f"Mask{k}_{q}", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0, 13.0))), P(r0, 16.0), P(r0 + 0.5, 18.5)], (1.2, 1.0), 4.0, normal=out))
    tl = rib(f"Whip{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(13.0, -28.0))), P(4.0, -34.0), P(6.0, -41.0), P(12.0, -38.0), P(8.0, -33.0), P(2.0, -38.0)], (1.6, 1.4), 5.0, normal=out)          # the tail and its tuft
    limbs.append(tl)
    limbs.append(rib(f"Ring{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(98.0, -19.0))), P(99.5, -15.3), P(100.7, -15.2), P(101.4, -14.2), P(101.0, -13.1), P(99.9, -12.6), P(98.8, -13.2), P(98.7, -14.4), P(99.5, -15.3)], (1.4, 1.4), 3.0, normal=out))
    for q, (r0, f) in enumerate(((17.0, 2.0), (26.0, 3.0), (64.0, 1.0), (74.0, 2.0))):          # four legs, each a post with a foot
        a0, a1 = (min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0 + d, 0.0))) for d in (-3.2, 3.2))
        limbs.append(rib(f"Stride{k}_{q}", f"Fore{k}", [a0, P(r0 - 2.2 + f, 15.0), P(r0 - 2.2 + f, 30.0), P(r0 + 4.8 + f, 30.0), P(r0 + 1.9 + f, 24.0), P(r0 + 1.9 + f, 12.6), a1], (1.8, 1.8), 7.0, normal=out, sway=WALK))
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Stride{k}_0", f"Stride{k}_1", f"Stride{k}_2", f"Stride{k}_3",):
        K.fill(outline, limbs, membranes, prisms)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Ring{k}_0", "Flank{k}", "FlankIn{k}", "Mask{k}_0", "Mask{k}_1", "Mask{k}_2", "Mask{k}_3", "Whip{k}", "Lobe{k}", "LobeIn{k}"]
FORMS = {
    "Time": K.form(limbs, N, "roots about.", grow=[("stream", "Stride{k}_2", 0.28, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "goes by nose.", grow=[("blade", "Stride{k}_0", 0.28, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_2"], bare=SKIN),
    "Mass": K.form(limbs, N, "wears a towel.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "finds a truffle.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Saddleback",
    "premise": "Two belted pigs, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "British Saddleback pig (Sus scrofa domesticus)", "kept": ["two long pigs side on, tails to the heart, facing out", "one solid band over the shoulders and down the front leg, a solid lop ear hanging forward over the eye", "a straight snout ending in a solid round disc, a curled tail, a row of teats, four short legs"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Find a truffle."},
}
