"""The Velociraptor: two of them, feathers up, neither much bigger than a turkey.

THE REAL ANIMAL (Velociraptor mongoliensis, late Cretaceous of Mongolia): it had feathers. There are bumps along the bone of the arm where the quills were tied down, as on a hen. It could not fly. The second toe carried a claw like a sickle, held up off the ground so that it kept its edge, and the tail was stiffened with long thin bones and swung out straight for balance. One was found in the sand still gripping the horned dinosaur that had it by the arm. Neither had let go.
THE HYPERSEA'S: N = 2. Two feathered hunters jaw to jaw, a crest of quills down each neck, a fan of feathers on each arm, a sickle claw lifted, and a long straight tail.

PRISMS: 4 along the underside of each (8) + 1 on one leg of each (2) + 1 sting = 11.
MOTION (science): the head stays still. Everything else moves round it.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 124.0
FORE = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4}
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

WALK = {"dir": [1, 0, 0], "amp": 7.0, "waves": 0.2, "pow": 1.4}
FAN = {"dir": [0, 0, 1], "amp": 7.0, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(5.0, 3.0), P(16.0, 4.0), P(27.0, 10.0), P(36.0, 6.0), P(38.0, -5.0), P(41.0, -16.0), P(48.0, -21.0), P(62.0, -21.0), P(78.0, -23.0), P(102.0, -24.0), P(126.0, -22.0)], (2.4, 1.2), 4.6)          # a long low skull, a bent neck, a back, a long straight tail
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(5.0, -5.0), P(16.0, -8.0), P(28.0, -8.0), P(32.0, -13.0), P(32.0, -23.0), P(38.0, -33.0), P(48.0, -38.0), P(62.0, -35.0), P(78.0, -28.0), P(102.0, -26.4), K.along(top, 0.985)[0]], (2.4, 1.2), 4.6)
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.24, 0.34, 0.44, 0.54), (0.5, 1.8, 4.4))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.13)[0]] + [P(24.0 - 2.1 * math.cos(q * 2 * math.pi / 6), 4.0 + 2.1 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    comb = [K.along(top, 0.23)[0]]          # quills down the neck, one ragged line
    for q in range(4):
        c, d = K.along(top, 0.265 + 0.045 * q)[0], K.along(top, 0.275 + 0.045 * q)[0]
        comb += [[c[0] + (9.0 - q) * math.cos(a), c[1] + (9.0 - q) * math.sin(a), c[2] + 6.0], d]
    limbs.append(rib(f"Crest{k}", f"Fore{k}", comb, (1.8, 1.2), 5.0, normal=out))
    limbs.append(rib(f"Gill{k}", f"Hind{k}", [K.along(low, 0.02)[0], P(12.0, -2.4), P(24.0, -1.0)], (1.8, 1.4), 3.6, normal=out))          # the line of the jaw
    for i, up in enumerate((1.0, -1.0)):
        arm = rib(f"Sail{k}_{i}", f"Hind{k}", [K.along(low, 0.27)[0], V(38.0, 11.0 * up, -38.0), V(27.0, 15.0 * up, -44.0)], (2.8, 1.4), 4.4, sway=FAN)          # an arm with a fan of feathers
        hem = rib(f"Hem{k}_{i}", f"Hind{k}", [K.along(low, 0.36)[0], V(52.0, 14.0 * up, -44.0), V(50.0, 18.0 * up, -58.0)], (1.8, 0.8), 5.0, sway=FAN)
        limbs += [arm, hem]
        membranes.append(K.web(arm, hem, 2))
        leg = rib(f"Stride{k}_{i}", f"Hind{k}", [K.along(low, 0.52)[0], V(56.0 - 5.0 * up, 7.0 * up, -52.0), V(68.0 - 5.0 * up, 7.0 * up, -64.0), V(62.0 - 5.0 * up, 7.0 * up, -80.0)], (4.6, 2.0), 5.0, sway=WALK)
        limbs.append(leg)
        e = K.along(leg, 0.985)[0]
        limbs.append(rib(f"Claw{k}_{i}", f"Stride{k}_{i}", [e, [e[0] - 11.0 * math.cos(a), e[1] - 11.0 * math.sin(a), e[2] - 1.0]], (2.6, 1.0), 4.4, normal=out))
        limbs.append(rib(f"Barb{k}_{i}", f"Stride{k}_{i}", [K.along(leg, 0.95)[0], [e[0] - 6.0 * math.cos(a), e[1] - 6.0 * math.sin(a), e[2] + 10.0], [e[0] - 14.0 * math.cos(a), e[1] - 14.0 * math.sin(a), e[2] + 6.0]], (3.0, 0.8), 3.6, normal=out))          # a sickle claw, held up
        if i == 0:
            prisms += K.plates(leg, (0.40,), (0.5, 1.7, 4.2))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Crest{k}", "Gill{k}"] + [f"{w}{{k}}_{i}" for w in ("Hem", "Claw", "Barb") for i in range(2)]

K.stout_all(["Stride#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "the head stays still. The rest does not.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "the second toe.", grow=[("blade", "Stride{k}_0", 0.6, (1.0, 0.0, -0.3), 6.0)], thorns=["Sail{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "feathers up.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "neither of them had let go.", grow=[("thread", "Sail{k}_0", 0.95, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Velociraptor",
    "premise": "Two of them, feathers up, neither much bigger than a turkey.",
    "role": "predator",
    "symmetry": N,
    "lead": 24.0,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Velociraptor, a pair (Velociraptor mongoliensis, late Cretaceous)", "kept": ["two feathered hunters jaw to jaw", "quills down the neck and a fan on each arm", "a sickle claw lifted", "a long straight tail"],
              "changed": ["the heart is where the jaws touch", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 19.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 1.4, "feel": "The head stays still. Everything else moves round it."},
}
