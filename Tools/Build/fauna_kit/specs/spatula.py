"""The Spatula: two shovelers, tail to tail.

THE REAL ANIMAL (Spatula clypeata): a duck with somebody else's beak. It is longer than its head and wider at the end than at the start, and the edges are combs, a hundred and ten fine teeth on each side. It swims with the whole thing flat on the water and strains its dinner out. They often feed in a ring, each one paddling in the wake of the next, so that everybody's feet stir up somebody's soup.

THE HYPERSEA'S: N = 2. Two ducks side on, tails to the heart, facing out: an enormous beak that widens to a solid round spoon at the end, a round head with a bright eye, and a solid folded wing.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): stir somebody's soup.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(6.0, -4.0), P(20.0, 8.0), P(40.0, 14.0), P(58.0, 12.0), P(70.0, 3.0), P(74.0, -9.0), P(78.0, -20.0), P(87.0, -25.0), P(91.0, -30.0)], (2.8, 1.8), 5.0)          # the under side
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(6.0, -15.0), P(20.0, -19.0), P(38.0, -23.0), P(54.0, -24.0), P(62.0, -31.0), P(67.0, -43.0), P(76.0, -50.0), P(86.0, -47.0), P(91.0, -38.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the back
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    x = rib(f"Band{k}_9", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(90.0, -40.0))), P(99.0, -35.0), P(108.0, -34.0), P(118.0, -33.0), P(125.0, -26.0)], (1.6, 1.4), 5.0, normal=out)          # the beak, a solid spoon
    y = rib(f"BandIn{k}_9", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(87.0, -25.0))), P(97.0, -23.0), P(106.0, -18.0), P(116.0, -14.0), P(125.0, -20.0)], (1.6, 1.4), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 4))
    limbs.append(rib(f"Ring{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(80.0, -49.0))), P(79.2, -41.4), P(81.0, -40.3), P(81.3, -38.2), P(79.8, -36.7), P(77.7, -37.0), P(76.6, -38.7), P(77.3, -40.7), P(79.2, -41.4)], (1.4, 1.4), 3.0, normal=out))
    x = rib(f"Vane{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(58.0, -26.0))), P(46.0, -18.0), P(30.0, -14.0), P(9.0, -12.0)], (1.4, 1.2), 5.0, normal=out)          # the folded wing, solid
    y = rib(f"VaneIn{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(62.0, -20.0))), P(58.0, -5.0), P(38.0, 0.0), P(12.0, -9.0)], (1.4, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 3))
    limbs.append(rib(f"Turn{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(64.0, -36.0))), P(70.0, -28.0), min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(78.0, -20.0)))], (1.4, 1.4), 4.0, normal=out))          # the collar under the dark head
    leg = rib(f"Stride{k}_0", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(36.0, 14.0))), P(36.5, 21.0), P(33.0, 28.0)], (1.8, 1.2), 5.0, normal=out, sway=WALK)
    limbs += [leg, rib(f"Paw{k}_0", f"Stride{k}_0", [K.along(leg, 0.96)[0], P(42.0, 30.0)], (1.4, 0.8), 4.0, normal=out, sway=WALK)]
    leg = rib(f"Stride{k}_1", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(48.0, 14.0))), P(50.0, 21.0), P(48.0, 28.0)], (1.8, 1.2), 5.0, normal=out, sway=WALK)
    limbs += [leg, rib(f"Paw{k}_1", f"Stride{k}_1", [K.along(leg, 0.96)[0], P(57.0, 30.0)], (1.4, 0.8), 4.0, normal=out, sway=WALK)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Ring{k}_0", "Turn{k}", "Vane{k}", "VaneIn{k}", "Band{k}_9", "BandIn{k}_9", "Paw{k}_0", "Paw{k}_1"]
FORMS = {
    "Time": K.form(limbs, N, "paddles in the wake.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "stirs up the soup.", grow=[("blade", "Stride{k}_1", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "strains it out.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "flat on the water.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Spatula",
    "premise": "Two shovelers, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Shoveler ducks (Spatula clypeata)", "kept": ["two ducks side on, tails to the heart, facing out", "an enormous beak that widens to a solid round spoon", "a round head with a bright eye, a solid folded wing"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Stir somebodys soup."},
}
