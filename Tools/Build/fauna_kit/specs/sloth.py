"""The Sloth: four long arms that end in three great hooks each, a round face with a mask, and a coat that hangs in strands.

THE REAL ANIMAL (Bradypus): arms half as long again as the hind limbs, three curved hooks as long as its hands, a small flat face with a dark streak through each lamp that seems to
smile, almost no tail, and long coarse hair that lies the wrong way because it lives upside down.
THE HYPERSEA'S: N = 2, seen from above, reaching for a bough that is not there.

PRISMS: 2 on the long arm, 2 down the flank, 2 on the hind limb = 6 a side, + 1 sting = 13.
MOTION (science): one arm, then a wait, then another; nothing it does is quick.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 42.0
FORE = {"dir": [0, 0, 1], "amp": 5.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 5.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.4, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10, start=0.0):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(start + 2 * math.pi * i / n), z + rz * math.sin(start + 2 * math.pi * i / n)) for i in range(n + 1)]


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -14.0], [0, 0, -28.0], [0, 0, -LONG]], girth=(1.6, 1.0), design="core", step=3.0)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 4.0], [0, 0, -LONG - 8.0]], girth=(0.6, 0.2), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = K.grown(f"Mask{k}", None, [P(0.3, -2.0), P(0.3, 6.6), P(3.6, 6.0), P(6.6, 3.0), P(7.6, -1.6), P(6.2, -6.4), P(0.5, -8.8)], girth=(1.2, 0.8), design="rib", section=2, step=1.7)
    lamp = K.grown(f"Lamp{k}", f"Mask{k}", [K.along(face, 0.02)[0]] + [P(*q) for q in loop(3.0, 0.2, 1.1, 1.1, 8)], girth=(1.1, 1.1), design="rib", section=2, step=0.8)
    streak = K.grown(f"Streak{k}", f"Lamp{k}", [K.along(lamp, 0.74)[0], P(5.0, 1.0), P(7.2, -2.0)], girth=(0.7, 0.5), design="rib", section=2, step=1.2)
    under = K.grown(f"Smudge{k}", f"Lamp{k}", [K.along(lamp, 0.42)[0], P(4.6, -2.0), P(7.2, -2.4)], girth=(0.6, 0.5), design="rib", section=2, step=1.2)
    nib = K.grown(f"Nib{k}", f"Mask{k}", [K.along(face, 0.32)[0], P(0.9, 4.6), P(1.4, 3.0), P(0.3, 2.4)], girth=(0.8, 0.6), design="rib", section=2, step=0.9)
    smile = K.grown(f"Smile{k}", f"Mask{k}", [K.along(face, 0.33)[0], P(1.6, 5.0), P(3.4, 3.6), P(4.2, 2.8)], girth=(0.5, 0.3), design="rib", section=2, step=1.2)
    side = K.grown(f"Side{k}", "Core", [P(0.6, -9.2), P(6.6, -10.6), P(9.4, -16.0), P(9.6, -25.0), P(9.4, -34.0), P(5.6, -40.6), P(0.5, -LONG - 0.4)], girth=(1.2, 0.8), design="rib", section=2, step=2.4)
    limbs += [face, lamp, streak, under, nib, smile, side]
    membranes.append(K.web(streak, under, 2))
    arm = K.pawed(f"Fore{k}", side, (0.14, 0.26), [(17.0, -11.0), (26.0, -13.6), (31.0, -4.0), (31.6, 3.0)], a, widths=(2.3, 1.6, 1.9), claws=0, step=2.6, sway=FORE)
    leg = K.pawed(f"Hind{k}", side, (0.64, 0.76), [(15.4, -36.6), (22.6, -40.6), (25.4, -48.0), (25.0, -53.0)], a, widths=(2.3, 1.6, 1.9), claws=0, step=2.6, sway=HIND)
    limbs += arm + leg
    for tag, limb, sw, tips in (("Fore", arm[0], FORE, (((31.4, 9.0), (27.4, 12.0), (23.4, 9.6)), ((33.4, 8.6), (31.0, 13.4), (26.4, 13.0)), ((35.0, 7.0), (35.0, 13.0), (30.4, 15.4)))),
                                ("Hind", leg[0], HIND, (((24.4, -58.4), (21.0, -60.8), (17.6, -58.6)), ((26.0, -58.6), (23.6, -63.0), (19.4, -62.2)), ((27.8, -57.6), (27.2, -63.2), (23.0, -65.4))))):
        for j, pts in enumerate(tips):                                              # three long hooks on every hand
            t = min((s / 200 for s in range(201)), key=lambda s: math.dist(K.along(limb, s)[0], P(*pts[0])))
            limbs.append(K.grown(f"{tag}Hook{k}_{j}", f"{tag}{k}", [K.along(limb, t)[0]] + [P(*q) for q in pts], girth=(1.2, 0.2), design="spar", section=2, step=1.9, sway=sw))
    for j, (t, dr, dz) in enumerate(((0.32, 3.4, -5.4), (0.42, 3.6, -6.0), (0.52, 3.4, -6.4), (0.62, 2.4, -6.6), (0.80, 1.8, -6.6), (0.88, 0.8, -6.4))):       # the coat hangs in strands
        at = K.along(side, t)[0]
        r = math.hypot(at[0], at[1])
        limbs.append(K.grown(f"Strand{k}_{j}", f"Side{k}", [at, P(r + 0.7 * dr, at[2] + 0.45 * dz), P(r + dr, at[2] + dz)], girth=(0.7, 0.1), design="spar", section=2, step=2.4))
    prisms += K.plates(arm[0], (0.14, 0.32), (0.5, 1.6, 3.6)) + K.plates(side, (0.40, 0.56), (0.5, 1.8, 3.6)) + K.plates(leg[0], (0.14, 0.32), (0.5, 1.6, 3.6))
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Hind{k}",):
        K.fill(outline, limbs, membranes, prisms)
membranes += [K.web("Side0", "Side1", 4, every=2.6)]
prisms.append(K.sting(tail, -LONG - 8.4, 5.0))
FORMS = {
    "Time": K.form(limbs, N, "one arm, then a wait: ribbons off the elbows.", grow=[("stream", "Side{k}", 0.46, (0.6, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "the swipe nobody expects: barbs down the long arms.", grow=[("blade", "Hind{k}", 0.40, (0.8, 0.0, -0.6), 10.0)], thorns=["Fore{k}"], bare=["Side{k}", "Hind{k}", "Mask{k}", "Lamp{k}"] + [f"Strand{{k}}_{j}" for j in range(6)] + [f"{t}Hook{{k}}_{j}" for t in ("Fore", "Hind") for j in range(3)]),
    "Mass": K.form(limbs, N, "asleep: braced, round and hung with moss.", grow=[("prop", "Side{k}", 0.50, (1.0, 0.0, -0.2), 8.0)]),
    "Space": K.form(limbs, N, "high in the crown: threads hang from its coat.", grow=[("thread", "Side{k}", 0.80, (0.4, 0.0, -1.0), 28.0)]),
}


SPEC = {
    "species": "Sloth",
    "premise": "Four long arms that end in three great hooks each, a round masked face that seems to smile, and a coat that hangs in strands. It is for having nowhere to be.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 15.8,
    "sway_hz": 0.25,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Bradypus (three-toed sloths)", "kept": ["three long hooks on every hand", "arms longer than hind limbs", "the streak through each lamp", "the hanging coat"],
              "changed": ["there is no bough", "a sting where the tail would be"], "vessel": "no hull is a sloth"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {'top_speed': 14.0, 'mouth_reach': 40.0, 'attack': 'whip', 'turn_rate': 2.8, 'speed_ease': 0.6, 'feel': 'Slower than anything else you can ride. It reaches a very long way, and it always arrives.'},
}
