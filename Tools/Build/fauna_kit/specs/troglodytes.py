"""The Troglodytes: two wrens, back to back.

THE REAL ANIMAL (Troglodytes troglodytes): it weighs as much as a coin and for its size it is the loudest thing in the wood. He builds half a dozen nests and she picks one. On very cold nights they crowd into one box, all heads inward, and sixty-one have been counted out in the morning. In the old story it became king of the birds by riding up on the eagle's back.

THE HYPERSEA'S: N = 2. Two very round little birds side on, tails to the heart and cocked straight up, facing out: a thin curved needle of a beak, a pale stripe over the eye, a wing and a tail barred across, thin legs.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): bob, and shout.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(5.0, -6.0), P(18.0, 6.0), P(32.0, 14.0), P(48.0, 16.0), P(62.0, 10.0), P(71.0, 0.0), P(80.0, -9.0), P(87.0, -13.0), P(106.0, -15.0)], (2.8, 1.8), 5.0)          # the under side
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(4.0, -20.0), P(3.0, -36.0), P(6.0, -42.0), P(14.0, -42.0), P(20.0, -30.0), P(30.0, -23.0), P(46.0, -24.0), P(60.0, -31.0), P(72.0, -34.0), P(82.0, -29.0), P(89.0, -20.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the back
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Edge{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(52.0, -26.0))), P(58.0, -12.0), P(50.0, 0.0), P(36.0, 2.0), P(22.0, -8.0)], (1.6, 1.4), 5.0, normal=out))          # the edge of the folded wing
    x = rib(f"Band{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(28.0, -24.0))), P(27.0, -13.0), P(28.0, -4.0)], (1.2, 1.2), 5.0, normal=out)          # a solid patch
    y = rib(f"BandIn{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(32.0, -23.0))), P(33.0, -12.0), P(34.0, 0.0)], (1.2, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    x = rib(f"Band{k}_1", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(38.0, -23.0))), P(39.0, -12.0), P(40.0, 0.0)], (1.2, 1.2), 5.0, normal=out)          # a solid patch
    y = rib(f"BandIn{k}_1", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(43.0, -23.5))), P(45.0, -12.0), P(47.0, -1.0)], (1.2, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    limbs.append(rib(f"Ring{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(80.0, -31.0))), P(77.5, -20.9), P(78.8, -19.8), P(78.8, -18.1), P(77.4, -17.0), P(75.7, -17.5), P(75.0, -19.0), P(75.8, -20.6), P(77.5, -20.9)], (1.4, 1.4), 3.0, normal=out))
    for q, z0 in enumerate((-39.0, -33.0, -27.0, -21.0)):          # bars across the cocked tail
        limbs.append(rib(f"Turn{k}_{q}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(4.0, z0))), min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(18.0, z0)))], (2.4, 2.4), 4.0, normal=out))
    limbs.append(rib(f"Crest{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(85.0, -26.0))), P(76.0, -27.0), P(62.0, -27.0)], (1.6, 1.2), 5.0, normal=out))          # the pale stripe over the eye
    leg = rib(f"Stride{k}_0", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(40.0, 16.0))), P(39.0, 23.5), P(34.0, 31.0)], (1.8, 1.2), 5.0, normal=out, sway=WALK)
    limbs += [leg, rib(f"Paw{k}_0", f"Stride{k}_0", [K.along(leg, 0.96)[0], P(43.0, 33.0)], (1.4, 0.8), 4.0, normal=out, sway=WALK)]
    leg = rib(f"Stride{k}_1", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(50.0, 16.0))), P(52.0, 23.5), P(50.0, 31.0)], (1.8, 1.2), 5.0, normal=out, sway=WALK)
    limbs += [leg, rib(f"Paw{k}_1", f"Stride{k}_1", [K.along(leg, 0.96)[0], P(59.0, 33.0)], (1.4, 0.8), 4.0, normal=out, sway=WALK)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Edge{k}", "Paw{k}_0", "Paw{k}_1", "Ring{k}_0", "Crest{k}", "Turn{k}_0", "Turn{k}_1", "Turn{k}_2", "Turn{k}_3"] + [f"{w}{{k}}_{q}" for w in ("Band", "BandIn") for q in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "shouts.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "king of the birds.", grow=[("blade", "Stride{k}_1", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "sixty-one in one box.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "tail up.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Troglodytes",
    "premise": "Two wrens, back to back.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Wrens (Troglodytes troglodytes)", "kept": ["two very round little birds side on, tails to the heart and cocked straight up, facing out", "a thin curved needle of a beak, a pale stripe over the eye", "a wing and a tail barred across, thin legs"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Bob, and shout."},
}
