"""The Stegosaur: a small narrow face, a back that swells like an upturned boat, a double file of tall kite-shaped plates standing off it from the neck to the tail, and four long spikes at the end.

THE REAL ANIMAL (Stegosaurus stenops): the plates stood in two rows and flushed with blood.
THE HYPERSEA'S: N = 2, seen from above. The plates lie out flat to each side, as if it had been pressed in a book: from above, a standing plate is a line.

PRISMS: 3 on the plates and 1 on the hind limb a side, + 1 sting = 9.
MOTION (science): a slow rolling walk; the tail swings the spikes wide.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 46.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -15.0], [0, 0, -30.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

SWEEP = {"dir": [0, 1, 0], "amp": 6.0, "waves": 0.6, "pow": 1.7}
S = 8.0
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 18.0], [0, 0, -LONG - 36.0]], girth=(0.8, 0.4), design="spar", step=3.6, sway=SWEEP)
limbs, membranes, prisms = [], [], []
rope = tail
tail = K.grown("Tip", "Tail", [[0, 0, -LONG - 36.0], [0, 0, -LONG - 40.0], [0, 0, -LONG - 44.0]], girth=(0.7, 0.2), design="spar", step=2.0, sway=SWEEP)
limbs.append(rope)
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    cap = rib(f"Cap{k}", None, [P(2.0, 6.4), P(3.8, 9.6), P(4.0, 13.0), P(2.8, 17.0), P(2.0, 20.4), P(1.7, 22.6), P(0.2, 23.6)], (1.5, 1.2), 2.6)
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.32)[0]] + [P(*q) for q in loop(2.4, 12.6, 0.7, 0.8, 7)], (1.2, 1.2), 0.8)
    OUT = [(2.0, 6.4), (2.8, 1.0), (6.0, -6.0), (9.4, -14.0), (10.6, -22.0), (9.4, -31.0), (6.0, -39.0), (3.6, -47.0), (2.4, -58.0), (1.0, -72.0)]
    side = rib(f"Side{k}", None, [P(*q) for q in OUT], (1.5, 0.7), 4.6)
    limbs += [cap, lamp, side]
    plates = []
    for j, (z, tall, wide) in enumerate(((3.0, 5.0, 4.0), (-4.0, 8.0, 5.6), (-12.0, 11.6, 7.4), (-21.6, 14.4, 9.0), (-32.0, 12.6, 8.2), (-41.6, 9.0, 6.6), (-50.0, 6.4, 5.2), (-57.6, 4.6, 4.2))):
        s = min((i / 400 for i in range(8, 396)), key=lambda s: abs(K.along(side, s)[0][2] - (z - S)))
        q = K.rz(K.along(side, s)[0])
        r0, z0 = q[0], z
        kite = [(r0 + 0.10 * tall, z0 + 0.22 * wide), (r0 + 0.46 * tall, z0 + 0.52 * wide), (r0 + tall, z0 - 0.10 * wide), (r0 + 0.50 * tall, z0 - 0.56 * wide), (r0 + 0.10 * tall, z0 - 0.26 * wide)]
        p = rib(f"Kite{k}_{j}", f"Side{k}", [K.along(side, s)[0]] + [P(*e) for e in kite], (1.2, 0.9), 3.2)
        limbs.append(p)
        if not 1 < j < 5:
            continue
        vein = rib(f"Vein{k}_{j}", f"Side{k}", [K.along(side, s)[0], P(r0 + 0.88 * tall, z0 - 0.08 * wide)], (0.7, 0.4), 4.0)
        limbs.append(vein)
        plates.append(vein)
        membranes.append(K.web(p, vein, 2))
    fore = K.pawed(f"Fore{k}", side, (0.20, 0.27), [(11.6, -9.4), (15.6, -5.0), (17.4, -0.6)], a, widths=(1.8, 1.4, 1.6), claws=3, step=4.9, reach=2.0, sway=FORE)
    hind = K.pawed(f"Hind{k}", side, (0.50, 0.60), [(15.0, -40.0), (20.4, -45.6), (23.0, -51.4)], a, widths=(3.0, 2.0, 2.0), claws=3, step=4.9, reach=2.2, sway=HIND)
    limbs += fore + hind
    for j, z in enumerate((-66.0, -72.6)):                  # the four spikes
        limbs.append(K.grown(f"Spike{k}_{j}", "Tail", [[0, 0, z - S], P(7.0, z - 3.0), P(13.6, z - 8.6)], girth=(2.2, 0.15), design="spar", section=2, step=5.0))
    prisms += [q for j in (0, 1, 2) for q in K.plates(plates[j], (0.30,), (0.5, 1.7, 3.6))] + K.plates(hind[0], (0.20,), (0.5, 1.8, 3.6))
membranes += [K.web("Cap0", "Cap1", 2), K.web("Side0", "Side1", 4)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Hind{k}",):
        K.fill(outline, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 43.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Vein{{k}}_{j}" for j in (2, 3, 4)] + [f"Kite{{k}}_{j}" for j in (0, 1, 2, 5, 6, 7)]
FORMS = {
    "Time": K.form(limbs, N, "a boat with somewhere to be.", grow=[("stream", "Hind{k}", 0.45, (0.5, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "four spikes, and a tail that knows where you are.", grow=[("blade", "Side{k}", 0.44, (1.0, 0.0, -0.3), 6.0)], thorns=["Kite{k}_3"], bare=SKIN + [f"Kite{{k}}_{j}" for j in (0, 1, 2, 3, 4, 5, 6, 7)] + [f"Vein{{k}}_{j}" for j in (2, 3, 4)] + [f"Hind{{k}}Claw_{j}" for j in range(3)]),
    "Mass": K.form(limbs, N, "a hedge of kites.", grow=[("prop", "Side{k}", 0.44, (1.0, 0.0, -0.2), 6.0)]),
    "Space": K.form(limbs, N, "every plate turned to the sun.", grow=[("thread", "Hind{k}", 0.5, (1.0, 0.0, 0.3), 24.0)]),
}


SPEC = {
    "species": "Stegosaur",
    "premise": "A back like an upturned boat, two files of tall kites standing off it, and four spikes at the end of the tail. There is very little going on at the front. It is all at the back.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 15.6,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Stegosaurus stenops", "kept": ["two files of kite-shaped plates", "a small narrow face", "four spikes on the tail", "long hind limbs"],
              "changed": ["pressed flat, so the plates lie out", "a sting past the spikes"], "vessel": "no hull has plates on its back"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 3.4, "speed_ease": 1.4, "feel": "Slow, wide and heavy. Turn your back on them: that is the good end."},
}
