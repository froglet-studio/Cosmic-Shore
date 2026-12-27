"""The Scarab: a round armoured beetle rolling the whole world behind it.

THE REAL ANIMAL (Scarabaeus): a broad flat body, a toothed rake for a brow, saw-edged fore limbs, two grooved wing cases, and hind limbs that
hold and push a ball bigger than itself.
THE HYPERSEA'S: N = 2, seen from above. It goes first and draws the ball after it, a cage of hoops held between the hind limbs.

PRISMS: 3 down the core + 1 on each wing case (2) + 1 on each fore limb (2) + 4 round the ball's waist + 4 inside it + 1 sting = 16.
MOTION (science): the hind limbs step on the ball by turns; the ball follows with a slow wobble.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG, BALL = 2, 38.0, 20.0
MID = -LONG - BALL - 3.0                                                                        # the ball's middle
WOB = {"dir": [0, 1, 0], "amp": 1.4, "waves": 0.2}
core = K.grown("Core", None, [[0, 0, -1.6]] + [[0, 0, -LONG * t] for t in (0.35, 0.7, 1.0)], girth=(2.0, 1.2), design="core", step=3.0)
pith = K.grown("Pith", "Core", [[0, 0, -LONG], [0, 0, MID], [0, 0, MID - BALL]], girth=(0.8, 0.4), design="spar", step=4.4, sway=WOB)
barb = K.grown("Barb", "Pith", [[0, 0, MID - BALL], [0, 0, MID - BALL - 7.0], [0, 0, MID - BALL - 14.0]], girth=(0.6, 0.15), design="spar", step=4.0, sway=WOB)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z)
    U = lambda r, z, h=0.16, a=a: K.lifted(r, a, z, h * r)
    rake = K.grown(f"Rake{k}", None, [P(1.2, -2.6), P(9.0, -5.0), P(12.6, -1.0), P(9.0, 1.2), P(10.0, 6.0), P(5.6, 3.6), P(5.6, 9.4), P(2.0, 5.4), P(0.4, 10.4)], girth=(1.0, 0.8), design="rib", section=2, step=2.2)
    collar = K.grown(f"Collar{k}", None, [P(1.2, -2.6), P(9.6, -5.8), P(16.2, -8.4), P(17.4, -13.0), P(12.0, -16.6), P(0.6, -17.4)], girth=(1.0, 0.7), design="rib", section=2, step=2.8)
    case = K.grown(f"Case{k}", "Core", [P(0.8, -18.2), P(10.0, -17.8), P(17.4, -21.0), P(17.6, -29.0), P(11.4, -36.4), P(1.0, -LONG)], girth=(1.0, 0.6), design="rib", section=2, step=2.8)
    seam = K.grown(f"Seam{k}", "Core", [P(0.6, -18.6), P(1.6, -24.0), P(1.6, -32.0), P(0.6, -LONG + 0.3)], girth=(0.5, 0.4), design="rib", section=2, step=4.0)
    dome = K.grown(f"Dome{k}", None, [Q(1.0, -2.6), Q(7.0, -9.0), Q(10.0, -20.0), Q(8.0, -32.0), Q(1.0, -LONG)], girth=(0.8, 0.4), design="rib", section=2, step=3.6)
    limbs += [rake, collar, case, seam, dome]
    membranes += [K.web(case, seam, 4)]
    prisms += K.plates(case, (0.52,), (0.7, 3.0, 5.4))
    fore = K.grown(f"Digger{k}", f"Collar{k}", [K.along(collar, 0.42)[0], U(23.0, -4.0), U(27.0, 3.0), U(22.0, 11.0)], girth=(2.2, 0.8), design="spar", section=2, step=2.8, sway={"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2})
    limbs.append(fore)
    prisms += K.plates(fore, (0.20,), (0.6, 2.2, 4.4))
    for j in range(3):                                                                           # the saw on its outer edge
        at, _ = K.along(fore, 0.55 + 0.16 * j)
        r, z = math.hypot(at[0], at[1]), at[2]
        limbs.append(K.grown(f"Tooth{k}_{j}", f"Digger{k}", [at, U(r + 2.6, z + 1.2), U(r + 4.8, z + 2.8)], girth=(0.8, 0.1), design="spar", section=2, step=2.6))
    limbs.append(K.grown(f"Stride{k}", "Core", [P(0.8, -20.0), U(21.0, -20.0), U(31.0, -26.0), U(35.0, -36.0)], girth=(1.4, 0.4), design="spar", section=2, step=3.6, sway={"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "phase": 1.6}))
    limbs.append(K.grown(f"Grip{k}", "Core", [P(0.8, -31.0), U(20.0, -34.0), U(27.0, -44.0), U(BALL + 3.4, MID + 5.0), U(BALL + 1.2, MID - 3.0)], girth=(1.4, 0.4), design="spar", section=2, step=3.4, sway={"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "phase": 3.1}))
    arc = [math.radians(d) for d in (0, 30, 60, 90, 120, 150, 180)]
    for name, turn in ((f"Hoop{k}", 0.0), (f"Hoopa{k}", math.pi / 3), (f"Hoopb{k}", 2 * math.pi / 3)):  # the ball: six half hoops from end to end
        limbs.append(K.grown(name, "Pith", [K.polar(0.4 + BALL * math.sin(t), a + turn, MID + BALL * math.cos(t)) for t in arc], girth=(0.8, 0.8), design="rib", section=2, step=4.0, sway=WOB))
        prisms += K.plates(K.find(limbs, name), (0.5,), (0.7, 3.4, 5.4)) if turn != math.pi / 3 else []
    for name, z, t0 in ((f"Band{k}", 0.0, 0.0), (f"Banda{k}", 11.0, 0.0), (f"Bandb{k}", -11.0, 0.0)):    # and three belts round it
        r = math.sqrt(BALL * BALL - z * z)
        limbs.append(K.grown(name, f"Hoop{k}", [K.polar(r, a + t0 + math.radians(d), MID + z) for d in (0, 36, 72, 108, 144, 180)], girth=(0.7, 0.7), design="rib", section=2, step=4.4, sway=WOB))
membranes += [K.web("Rake0", "Rake1", 3), K.web("Collar0", "Collar1", 4)]
prisms += K.plates(core, (0.24, 0.55, 0.84), (0.7, 3.6, 5.0))
prisms += K.plates(pith, (0.28, 0.45, 0.62, 0.79), (0.7, 5.0, 5.4))
prisms.append(K.sting(barb, MID - BALL - 13.6, 6.0))
TEETH = [f"Tooth{{k}}_{j}" for j in range(3)]
BELTS = ["Band{k}", "Banda{k}", "Bandb{k}"]

K.stout_all(["Stride#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "downhill: ribbons off the cases.", grow=[("stream", "Case{k}", 0.5, (1.0, 0.0, -0.4), 40.0)]),
    "Charge": K.form(limbs, N, "the ball is lit.", grow=[("blade", "Case{k}", 0.4, (1.0, 0.2, 0.2), 22.0)], thorns=["Digger{k}"], bare=["Seam{k}", "Dome{k}"] + TEETH + BELTS),
    "Mass": K.form(limbs, N, "the whole weight of it.", grow=[("prop", "Case{k}", 0.6, (1.0, 0.0, 0.0), 11.0)], bare=TEETH),
    "Space": K.form(limbs, N, "a small beetle and a planet.", grow=[("thread", "Stride{k}", 0.96, (1.0, 0.0, 0.2), 42.0)]),
}
SPEC = {
    "species": "Scarab",
    "premise": "A round armoured beetle with a rake for a brow, rolling the whole world along behind it.",
    "role": "omnivore", "symmetry": N, "lead": 12.0, "sway_hz": 0.6, "steering_up": "carried", "mouth": "front",
    "clade": {"real": "Scarabaeus (the dung beetles)", "kept": ["the toothed rake of a brow", "saw-edged digging limbs", "grooved wing cases", "the ball"],
              "changed": ["it draws the ball instead of pushing it"], "vessel": "no hull tows a sphere"},
    "spindles": [core] + limbs + [pith, barb], "membranes": membranes, "prisms": prisms, "elements": K.elements(prisms), "forms": FORMS,
    "possession": {"top_speed": 14.0, "mouth_reach": 30.0, "attack": "whip", "turn_rate": 4.0, "feel": "Heavy, happy, and hard to stop."},
}
