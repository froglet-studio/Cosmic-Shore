"""The Cockroach: a wide round shield that hides its face, wings folded flat and crossed down a long oval back, spined limbs flung wide, and two feelers longer than the rest of it.

THE REAL ANIMAL (Periplaneta americana): it feels the air move before you do, and it is gone in a twentieth of a second.
THE HYPERSEA'S: N = 2, seen from above. The Beetle's back is two hard cases; this is one flat oval of veined wing under a round shield.

PRISMS: 1 on the shield, 3 on the wing and 1 on the hind limb a side, + 1 sting = 11.
MOTION (science): two tripods of limbs, so fast they blur; the feelers never stop.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 44.0
FORE = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -15.0], [0, 0, -30.0], [0, 0, -LONG]], girth=(1.5, 0.9), design="core", step=2.8)

FEEL = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.6, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 5.0], [0, 0, -LONG - 10.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = rib(f"Face{k}", None, [P(0.3, -1.8), P(0.3, 2.8), P(1.8, 2.6), P(3.4, 1.0), P(4.0, -1.0), P(3.4, -2.6)], (1.2, 1.0), 1.2)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.74)[0], P(2.2, 1.0), P(1.8, -0.6), P(2.6, -1.6), K.along(face, 0.95)[0]], (1.4, 1.2), 1.0)
    shield = rib(f"Shield{k}", "Core", [P(0.4, -1.9), P(5.0, -0.8), P(9.2, -3.0), P(11.8, -7.6), P(12.0, -12.0), P(9.6, -14.6), P(0.4, -14.4)], (1.6, 1.3), 1.8)
    mark = rib(f"Mark{k}", f"Shield{k}", [K.along(shield, 0.12)[0], P(5.0, -5.0), P(6.6, -8.2), P(5.0, -10.8), P(0.4, -11.0)], (1.0, 0.8), 1.6)
    wing = rib(f"Veil{k}", "Core", [P(0.4, -14.6), P(9.4, -14.9), P(11.4, -19.0), P(11.8, -27.0), P(10.6, -36.0), P(7.4, -43.6), P(3.4, -47.6), P(0.4, -47.0)], (1.5, 1.1), 2.2)
    limbs += [face, lamp, shield, mark, wing]
    for j, (s, r, z) in enumerate(((0.20, 1.4, -44.0), (0.28, 4.6, -43.6), (0.38, 7.6, -40.0))):          # long veins that run down the wing
        q = K.rz(K.along(wing, 0.10 + 0.06 * j)[0])
        limbs.append(rib(f"Vein{k}_{j}", f"Veil{k}", [K.along(wing, 0.10 + 0.06 * j)[0], P(q[0] * 0.86 + 0.6, -26.0), P(r, z)], (0.9, 0.6), 2.4))
    feel = rib(f"Feeler{k}", f"Face{k}", [K.along(face, 0.55)[0], P(8.0, 9.0), P(16.0, 11.6), P(24.0, 8.0), P(30.0, -1.0), P(33.0, -13.0), P(33.4, -26.0)], (1.1, 0.4), 2.4, sway=FEEL)
    limbs.append(feel)
    limbs += K.leg(f"Fore{k}", shield, 0.52, [(14.4, -4.6), (18.4, 0.6), (20.6, 4.2)], a, wide=1.3, sway=FORE)
    limbs += K.leg(f"Mid{k}", wing, 0.20, [(17.4, -19.6), (22.6, -23.6), (26.0, -28.6)], a, wide=1.4, sway=HIND)
    limbs += K.leg(f"Hind{k}", wing, 0.32, [(18.4, -31.0), (23.0, -41.0), (25.4, -50.0)], a, wide=1.6, sway=FORE)
    for tag, pts in (("Mid", ((19.6, -21.2), (22.2, -23.3))), ("Hind", ((19.6, -33.6), (21.0, -36.6), (22.4, -39.8)))):          # spines
        host = K.find(limbs, f"{tag}{k}")
        for j, q in enumerate(pts):
            s = min((i / 100 for i in range(8, 50)), key=lambda s: math.dist(K.along(host, s)[0], K.lifted(q[0], a, q[1], 0.12 * q[0])))
            r, z = K.rz(K.along(host, s)[0])
            limbs.append(rib(f"{tag}Spine{k}_{j}", f"{tag}{k}", [K.along(host, s)[0], K.lifted(r + 2.0, a, z - 2.6, 0.12 * r)], (0.7, 0.3), 1.6, sway=HIND if tag == "Mid" else FORE))
    cercus = rib(f"Cercus{k}", f"Veil{k}", [K.along(wing, 0.86)[0], P(6.4, -49.4), P(8.0, -54.4), P(5.6, -51.4), K.along(wing, 0.92)[0]], (1.0, 0.6), 1.6, sway=SWING)
    limbs.append(cercus)
    prisms += K.plates(shield, (0.42,), (0.5, 1.5, 3.2)) + K.plates(wing, (0.32, 0.46, 0.60), (0.5, 1.6, 3.6)) + K.plates(K.find(limbs, f"Hind{k}"), (0.16,), (0.5, 1.3, 2.8))
membranes += [K.web("Shield0", "Shield1", 4), K.web("Veil0", "Veil1", 4)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Mid{k}", f"Hind{k}",):
        K.fill(outline, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 9.6, 5.0))
SKIN = ["Lamp{k}", "Mark{k}", "Cercus{k}", "Fore{k}Hook", "Mid{k}Hook", "Hind{k}Hook"] + [f"Vein{{k}}_{j}" for j in range(3)] + [f"MidSpine{{k}}_{j}" for j in range(2)] + [f"HindSpine{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "the light came on. it had already gone.", grow=[("stream", "Hind{k}", 0.3, (0.5, 0.0, -1.0), 20.0)]),
    "Charge": K.form(limbs, N, "every spine out.", grow=[("blade", "Veil{k}", 0.55, (1.0, 0.0, -0.3), 4.0)], thorns=["Mid{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it was here before the kitchen.", grow=[("prop", "Veil{k}", 0.45, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "it feels the whole room at once.", grow=[("thread", "Feeler{k}", 0.97, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Cockroach",
    "premise": "A wide round shield that hides its face, wings crossed flat down a long oval back, spined limbs, and two feelers longer than the rest of it.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 11.6,
    "sway_hz": 2.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "American cockroach (Periplaneta americana)", "kept": ["the round shield over the face", "wings folded flat", "spined limbs", "very long feelers", "two tail points"],
              "changed": ["no up: two faces the same", "a sting between the tail points"], "vessel": "no hull feels its way"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 36.0, "mouth_reach": 14.0, "attack": "whip", "turn_rate": 9.0, "speed_ease": 1.4, "feel": "Instant. It goes from nothing to flat out with no middle, and turns on a point."},
}
