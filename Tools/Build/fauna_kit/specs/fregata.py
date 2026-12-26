"""The Fregata: a frigatebird, two long kinked wings thin as wire, a deep fork behind, and a balloon at its throat.

THE REAL ANIMAL (Fregata magnificens): it cannot land on water, so it steals, and stays up for weeks at a time.
THE HYPERSEA'S: N = 2, seen from above. The Tern is small with ribbons; the Albatross is a plank. This is a bent bow and a pair of scissors.

PRISMS: 4 along the front of the wing a side + 1 sting = 9.
MOTION (science): it hardly beats at all. The scissors open and close, and that is the steering.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 46.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -16.0], [0, 0, -31.0], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)

SOAR = {"dir": [0.1, 1, 0], "amp": 7.0, "waves": 0.2, "pow": 1.7}
SNIP = {"dir": [1, 0, 0], "amp": 3.0, "waves": 0.1, "pow": 1.3}
VANE = {"dir": [0.3, 1, 0], "amp": 1.2, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 24.0], [0, 0, -LONG - 50.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 9.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    cap = rib(f"Cap{k}", None, [P(1.7, 7.6), P(3.8, 5.6), P(4.0, 2.0), P(3.0, -2.6), P(4.4, -6.0)], (1.6, 1.4), 1.6)
    bill = rib(f"Bill{k}", f"Cap{k}", [K.along(cap, 0.10)[0], P(1.8, 13.0), P(1.3, 19.0), P(2.0, 22.0), P(1.4, 24.4), P(0.2, 23.0)], (1.4, 1.2), 1.6)          # long, with a hook
    limbs += [cap, bill]
    pouch = rib(f"Pouch{k}", f"Cap{k}", [K.along(cap, 0.55)[0], P(6.4, 2.4), P(8.6, -2.0), P(8.0, -7.4), P(4.4, -11.4), P(0.3, -12.6)], (2.6, 2.4), 1.5, sway=dict(VANE, amp=0.6))          # the balloon
    side = rib(f"Side{k}", f"Cap{k}", [P(4.4, -6.0), P(6.4, -13.0), P(6.6, -20.0), P(4.6, -30.0), P(2.6, -37.0)], (1.7, 1.4), 1.9)
    limbs += [pouch, side]
    lead = rib(f"Sail{k}", f"Side{k}", [K.along(side, 0.20)[0], P(16.0, -4.0), P(27.0, 3.0), P(31.0, 3.6), P(35.0, 1.8), P(48.0, -8.0), P(62.0, -20.0), P(74.0, -33.0)], (2.2, 1.0), 2.1, sway=SOAR)          # up to a sharp wrist, then a long way back
    hem = rib(f"Hem{k}", f"Side{k}", [K.along(side, 0.60)[0], P(14.0, -19.0), P(24.0, -12.0), P(32.0, -9.0), P(42.0, -14.0), P(56.0, -23.6), P(74.0, -33.0)], (1.2, 0.8), 2.1, sway=SOAR)
    limbs += [lead, hem]
    membranes.append(K.web(lead, hem, 4))
    for j in range(6):          # the long flight feathers, lying close
        p = K.along(hem, 0.40 + 0.09 * j)[0]
        r0, z0 = math.hypot(p[0], p[1]), p[2] + S
        limbs.append(rib(f"Plume{k}_{j}", f"Hem{k}", [p, P(r0 + 3.4, z0 - 4.6), P(r0 + 8.0, z0 - 9.0)], (1.3, 0.6), 1.7, sway=SOAR))
    blade = rib(f"Scissor{k}", f"Side{k}", [K.along(side, 0.88)[0], P(6.0, -44.0), P(11.0, -56.0), P(18.0, -70.0), P(26.0, -83.0)], (2.4, 0.7), 2.0, sway=SNIP)
    inner = rib(f"Scissor{k}T", f"Side{k}", [K.along(side, 0.98)[0], P(2.6, -44.0), P(6.0, -55.0), P(14.0, -69.0), P(26.0, -83.0)], (1.4, 0.7), 2.0, sway=SNIP)
    limbs += [blade, inner]
    membranes.append(K.web(blade, inner, 3))
    for j in range(3):
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, -13.0 - S - 6.5 * j, 0.8))
    limbs.append(K.hoop(f"Band{k}", pouch, a, -3.0 - S, 1.0, (1.3, 1.3), sway=dict(VANE, amp=0.6)))          # the balloon is round
    limbs.append(K.ridge(f"Ridge{k}", [h for h in limbs if h["name"].startswith((f"Band{k}", f"Hoop{k}_"))], -3.0, -LONG + 2.0))
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.26)[0]] + [P(*q) for q in loop(2.4, 5.0, 1.0, 1.1, 7)], (1.2, 1.2), 1.0)
    limbs.append(lamp)
    prisms += K.plates(lead, (0.18, 0.40, 0.60, 0.80), (0.5, 1.7, 3.9))
membranes += [K.web("Side0", "Side1", 2), K.web("Pouch0", "Pouch1", 3), K.web("Cap0", "Cap1", 2)]
prisms.append(K.sting(tail, -LONG - 49.6, 5.0))
SKIN = ["Ridge{k}", "Lamp{k}", "Hoop{k}_0", "Hoop{k}_1", "Hoop{k}_2", "Band{k}"] + [f"Plume{{k}}_{j}" for j in range(6)]
FORMS = {
    "Time": K.form(limbs, N, "it has been up here since last month.", grow=[("stream", "Sail{k}", 0.8, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "yours, a moment ago.", grow=[("blade", "Sail{k}", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Scissor{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the balloon is full.", grow=[("prop", "Pouch{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "wire wings and nothing to land on.", grow=[("thread", "Scissor{k}", 0.8, (1.0, 0.0, 0.3), 22.0)]),
}


SPEC = {
    "species": "Fregata",
    "premise": "It does not fish. It waits for you to.",
    "role": "predator",
    "symmetry": N,
    "lead": 15.6,
    "sway_hz": 0.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Magnificent frigatebird (Fregata magnificens)", "kept": ["long wings kinked at the wrist", "a deep scissor of a tail", "a balloon at the throat", "a long hooked bill"],
              "changed": ["no up: two faces the same", "a sting between the blades"], "vessel": "no hull has a balloon at its throat"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 30.0, "mouth_reach": 12.0, "attack": "whip", "turn_rate": 3.4, "speed_ease": 1.4, "feel": "Hang. Open the scissors to turn, close them to drop."},
}
