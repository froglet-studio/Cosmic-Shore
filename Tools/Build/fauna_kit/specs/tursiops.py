"""The Tursiops: two dolphins, beak to beak, in the middle of a conversation.

THE REAL ANIMAL (Tursiops truncatus, the bottlenose dolphin): each one makes up a whistle in its first year that is like nobody else's, and keeps it for life. It is a name. The others learn it and call it by that whistle, and it answers. Two that have not met for twenty years still know each other's. They sleep with half the brain at a time, one eye open, so somebody is always there to talk to.
THE HYPERSEA'S: N = 2. Two dolphins face to face, each arched like a bow, a short beak and a round brow, a hooked fin on the back, a curved flipper either side and broad flat flukes.

PRISMS: 4 along the underside of each (8) + 1 at the root of each tail (2) + 1 sting = 11.
MOTION (science): the tail beats up and down, never side to side.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 136.0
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

BEAT = {"dir": [0, 0, 1], "amp": 14.0, "waves": 0.5, "pow": 1.8}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(12.0, 0.6), P(15.0, 7.0), P(24.0, 11.0), P(40.0, 12.0), P(58.0, 7.0), P(74.0, -5.0), P(86.0, -21.0), P(94.0, -38.0)], (2.6, 2.0), 4.4, sway=BEAT)          # a beak, a round brow, an arched back
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(12.0, -4.6), P(22.0, -10.0), P(38.0, -14.0), P(54.0, -16.0), P(70.0, -22.0), P(82.0, -32.0), K.along(top, 0.985)[0]], (2.6, 2.0), 4.4, sway=BEAT)
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.26, 0.40, 0.54, 0.68), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.15)[0]] + [P(20.0 - 2.0 * math.cos(q * 2 * math.pi / 6), 0.4 + 2.0 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.4, 2.4), 2.4, normal=out))
    fin = rib(f"Sail{k}", f"Fore{k}", [K.along(top, 0.44)[0], P(57.0, 17.0), P(68.0, 21.0)], (3.0, 1.2), 4.4, sway=BEAT)          # a hooked fin on the back
    rear = rib(f"Hem{k}", f"Fore{k}", [K.along(top, 0.58)[0], P(65.0, 9.0), P(67.0, 19.0)], (2.0, 1.2), 4.4, sway=BEAT)
    limbs += [fin, rear]
    membranes.append(K.web(fin, rear, 2))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.10)[0], V(24.0, 8.0 * up, 0.0), V(42.0, 11.0 * up, -2.0), V(62.0, 8.0 * up, -8.0), V(80.0, 3.0 * up, -22.0), K.along(top, 0.96)[0]], (1.8, 1.8), 7.0, sway=BEAT))          # round in the body
        arm = rib(f"Prop{k}_{i}", f"Hind{k}", [K.along(low, 0.28)[0], V(36.0, 13.0 * up, -20.0), V(48.0, 21.0 * up, -32.0)], (2.6, 1.2), 4.6)          # a curved flipper
        hem = rib(f"Case{k}_{i}", f"Hind{k}", [K.along(low, 0.42)[0], V(46.0, 13.0 * up, -20.0), V(49.0, 20.0 * up, -31.0)], (1.8, 1.0), 4.6)
        limbs += [arm, hem]
        membranes.append(K.web(arm, hem, 2))
        lead = rib(f"Fluke{k}_{i}", f"Fore{k}", [K.along(top, 0.93)[0], V(96.0, 13.0 * up, -46.0), V(104.0, 25.0 * up, -58.0)], (2.6, 1.2), 4.4, sway=BEAT)          # broad flat flukes
        back = rib(f"Wake{k}_{i}", f"Fore{k}", [K.along(top, 0.985)[0], V(97.0, 10.0 * up, -50.0), V(103.0, 24.0 * up, -58.0)], (1.8, 1.0), 4.4, sway=BEAT)
        limbs += [lead, back]
        membranes.append(K.web(lead, back, 2))
    prisms += K.plates(top, (0.86,), (0.5, 1.7, 4.2))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Hem{k}"] + [f"{w}{{k}}_{i}" for w in ("Flank", "Case", "Wake") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "gone, and back, and laughing.", grow=[("stream", "Fluke{k}_0", 0.95, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "one eye open.", grow=[("blade", "Fluke{k}_0", 0.95, (1.0, 0.0, -0.3), 6.0)], thorns=["Fluke{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "somebody is always there to talk to.", grow=[("prop", "Hind{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "say my name.", grow=[("thread", "Fluke{k}_1", 0.95, (1.0, 0.0, 0.3), 12.0)]),
}


SPEC = {
    "species": "Tursiops",
    "premise": "Two dolphins, beak to beak, in the middle of a conversation.",
    "role": "predator",
    "symmetry": N,
    "lead": 26.0,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Bottlenose dolphins, face to face (Tursiops truncatus)", "kept": ["two dolphins arched like bows, beak to beak", "a hooked fin on each back", "curved flippers and broad flat flukes"],
              "changed": ["the heart is where the beaks touch", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 18.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 1.4, "feel": "The tail beats up and down, never side to side."},
}
