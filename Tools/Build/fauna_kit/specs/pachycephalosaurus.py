"""The Pachycephalosaurus: two dome-crowned dinosaurs, settling something.

THE REAL ANIMAL (Pachycephalosaurus wyomingensis): the roof of its skull was solid bone as thick as a brick is long, a smooth dome with a ring of knobs round it. What for? One in five of the domes that have been found has an old wound healed over on the top, in just the place it would be if they ran at each other. The rest of the animal is hardly known at all, because the domes last and nothing else does: they are found rolled smooth in old river beds like cobblestones.
THE HYPERSEA'S: N = 2. Two two-legged dinosaurs, bodies level, tails straight out, meeting crown to crown, each with a great smooth dome, a ring of knobs round the back of it, a short narrow snout below, little arms, and strong hind legs.

PRISMS: 4 along the underside of each (8) + 1 on one hind leg of each (2) + 1 sting = 11.
MOTION (science): back. Back. Bonk.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 126.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -106.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

WALK = {"dir": [1, 0, 0], "amp": 7.0, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(3.0, 8.0), P(9.0, 16.0), P(18.0, 18.6), P(26.0, 13.0), P(28.0, 3.0), P(35.0, -2.0), P(44.0, 2.0), P(56.0, 5.0), P(69.0, 0.0), P(84.0, -5.0), P(98.0, -6.0), P(112.0, -4.0)], (2.8, 0.8), 4.4)          # a dome, a neck, a level back, a long stiff tail
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(6.0, -7.0), P(7.0, -17.0), P(10.0, -25.0), P(15.0, -24.0), P(21.0, -14.0), P(32.0, -18.0), P(44.0, -26.0), P(56.0, -26.0), P(69.0, -18.0), P(84.0, -12.0), P(98.0, -9.0), P(110.0, -4.6)], (2.8, 0.8), 4.4)          # a brow, a short snout pointing down, a throat, a belly
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.40, 0.49, 0.58, 0.67), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Hind{k}", [K.along(low, 0.05)[0]] + [P(14.0 - 1.9 * math.cos(q * 2 * math.pi / 6), -7.0 + 1.9 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    limbs.append(rib(f"Dome{k}", f"Fore{k}", [K.along(top, 0.01)[0], P(10.0, -1.6), P(20.0, -1.0), K.along(top, 0.265)[0]], (2.4, 2.4), 4.0, normal=out))          # the rim of the dome
    for q, (t0, r1, z1) in enumerate(((0.19, 27.0, 21.0), (0.22, 32.0, 15.0), (0.245, 33.6, 8.0))):          # knobs round the back of it
        limbs.append(rib(f"Knob{k}_{q}", f"Fore{k}", [K.along(top, t0)[0], P(r1, z1)], (3.6, 1.2), 3.0))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.36)[0], V(44.0, 9.0 * up, -8.0), V(56.0, 11.0 * up, -9.0), V(70.0, 8.0 * up, -8.0), K.along(top, 0.74)[0]], (1.8, 1.8), 7.0))
        arm = rib(f"Prop{k}_{i}", f"Hind{k}", [K.along(low, 0.42)[0], V(38.0, 7.0 * up, -31.0), V(31.0, 7.0 * up, -34.0), V(28.0, 7.0 * up, -40.0)], (2.2, 1.0), 4.0)          # a little arm
        s = 9.0 * up
        leg = rib(f"Stride{k}_{i}", f"Fore{k}", [K.along(top, 0.55)[0], V(56.0, 9.0 * up, -20.0), V(52.0 - s, 9.0 * up, -34.0), V(65.0 - s, 9.0 * up, -52.0), V(59.0 - s, 9.0 * up, -70.0)], (4.4, 2.0), 5.0, sway=WALK)
        back = rib(f"Case{k}_{i}", f"Fore{k}", [K.along(top, 0.63)[0], V(70.0, 9.0 * up, -20.0), V(67.0 - s, 9.0 * up, -38.0), V(66.4 - s, 9.0 * up, -51.0)], (2.6, 1.8), 6.0, sway=WALK)          # a strong thigh
        limbs += [arm, leg, back]
        membranes.append(K.web(leg, back, 2))
        e = K.along(leg, 0.985)[0]
        for w, d in (("Claw", -12.0), ("ClawB", -8.0)):
            limbs.append(rib(f"{w}{k}_{i}", leg["name"], [e, V(59.0 - s + d, (9.0 + (3.0 if w == "ClawB" else -2.0)) * up, -73.0)], (2.4, 0.8), 4.0))
        if i == 0:
            prisms += K.plates(leg, (0.62,), (0.5, 1.7, 4.2))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Prop{k}_0", f"Prop{k}_1"], limbs, membranes, a, (5.5, 3.7))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Dome{k}"] + ["Knob{k}_%d" % q for q in range(3)] + [f"{w}{{k}}_{i}" for w in ("Flank", "Case", "Claw", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "a run-up.", grow=[("stream", "Stride{k}_0", 0.7, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "bonk.", grow=[("blade", "Stride{k}_0", 0.7, (1.0, 0.0, -0.3), 6.0)], thorns=["Prop{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "solid bone, as thick as a brick is long.", grow=[("prop", "Hind{k}", 0.45, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "back, and back, and back.", grow=[("thread", "Stride{k}_0", 0.7, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Pachycephalosaurus",
    "premise": "Two dome-crowned dinosaurs, settling something.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 32.0,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Pachycephalosaurus (Pachycephalosaurus wyomingensis)", "kept": ["two two-legged dinosaurs meeting crown to crown", "a great smooth dome with a ring of knobs round the back", "a short snout, little arms, a long stiff tail"],
              "changed": ["the heart is where the domes meet", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 1.4, "feel": "Back. Back. Bonk."},
}
