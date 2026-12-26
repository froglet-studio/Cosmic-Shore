"""The Firefly: a soft beetle caught in flight, wing cases thrown open, with a caged lamp for a tail.

THE REAL ANIMAL (Lampyridae): a shield over the head, two narrow wing cases held up and out of the way, two clear wings doing the work behind them, and
a pod whose last bands are a lantern. It drifts, and it blinks.
THE HYPERSEA'S: N = 2, seen from above. The pod is skinned to the lamp; the lamp is open bars, so the light is seen THROUGH them.
REDRAWN 2026-12-24: the first was three vanes over six bars.

PRISMS: 1 on each case (2) + 1 on each wing (2) + 2 bands of 4 on the pod (8) + 4 round the lamp + 1 sting = 17.
MOTION (science): the cases are still, the wings blur, the pod hangs and swings; the lamp's glow travels down its bars.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
WHIR = {"dir": [1, 0, 0], "amp": 7.0, "waves": 0.2, "pow": 1.3}
HANG = {"dir": [1, 0, 0], "amp": 2.0, "waves": 0.25, "pow": 1.4}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -14.0], [0, 0, -28.0], [0, 0, -44.0]], girth=(1.6, 0.8), design="core", step=3.2, sway=HANG)
pith = K.grown("Pith", "Core", [[0, 0, -44.0], [0, 0, -58.0], [0, 0, -72.0], [0, 0, -84.0]], girth=(1.4, 0.15), design="core", step=3.2, glow={"bright": [1.0, 1.0], "waves": 1.0})
limbs, membranes, prisms = [], [], []
STAVES = 8
for i, a in enumerate(K.angles(STAVES, 45.0)):                                                    # the pod, narrow and even
    limbs.append(K.grown(f"Stave{i}", "Core", [K.polar(0.8, a, -17.0), K.polar(6.4, a, -20.0), K.polar(7.4, a, -30.0), K.polar(7.0, a, -44.0)], girth=(0.5, 0.35), design="rib", section=2, step=4.4, sway=HANG))
membranes += [K.web(f"Stave{i}", f"Stave{(i + 1) % STAVES}", 3) for i in range(STAVES)]
for share in (0.45, 0.78):
    for i in range(0, STAVES, 2):
        prisms += K.plates(limbs[i], (share,), (0.6, 3.6, 2.4))
for i, a in enumerate(K.angles(STAVES, 45.0)):                                                    # the lamp: wider than the pod, open
    bar = K.grown(f"Bar{i}", "Core", [K.polar(1.0, a, -44.0), K.polar(8.4, a, -48.0), K.polar(11.6, a, -57.0), K.polar(8.6, a, -67.0), K.polar(0.8, a, -73.0)], girth=(1.2, 0.8), design="rib", section=2, step=3.0,
                  glow={"bright": [1.0, 1.0], "waves": 2.0, "phase": 0.5 * (i % 2)})
    limbs.append(bar)
    if i % 2 == 0:
        prisms += K.plates(bar, (0.5,), (0.6, 2.2, 5.0))
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    W = lambda r, z, a=a: K.lifted(r, a, z, 0.14 * max(0.0, r - 5.0))
    U = lambda r, z, a=a: K.lifted(r, a, z, -0.34 * max(0.0, r - 5.0))
    shield = K.grown(f"Shield{k}", None, [P(1.2, -2.7), P(8.6, -10.0), P(9.6, -3.6), P(6.6, 2.4), P(0.6, 5.0)], girth=(0.9, 0.6), design="rib", section=2, step=2.4)
    keel = K.keel(k, a, "Core", [(0.8, -3.0), (7.4, -6.0), (8.0, -11.0), (5.6, -16.0), (0.9, -18.0)], 0.7)
    feeler = K.grown(f"Feeler{k}", f"Shield{k}", [K.along(shield, 0.80)[0], P(6.0, 7.4), P(10.0, 12.6), P(16.0, 15.0)], girth=(0.6, 0.3), design="spar", section=2, step=2.6, sway={"dir": [0, 0, 1], "amp": 1.4, "waves": 0.4})
    flank = K.grown(f"Flank{k}", "Core", [P(0.8, -8.0), P(7.6, -10.0), P(8.0, -14.0), P(0.9, -18.4)], girth=(0.8, 0.5), design="rib", section=2, step=2.4)
    limbs += [shield, keel, feeler, flank]
    front = K.grown(f"Case{k}", f"Flank{k}", [K.along(flank, 0.40)[0], U(18.0, -5.0), U(30.0, 0.0), U(39.0, 0.6), U(42.0, -4.0)], girth=(1.1, 0.5), design="spar", section=2, step=3.6)      # the wing case, thrown forward
    back = K.grown(f"Lid{k}", f"Flank{k}", [K.along(flank, 0.46)[0], U(18.0, -12.0), U(30.0, -10.0), U(42.0, -4.0)], girth=(0.7, 0.4), design="spar", section=2, step=4.0)
    lead = K.grown(f"Blade{k}", f"Flank{k}", [K.along(flank, 0.56)[0], W(20.0, -20.0), W(36.0, -26.0), W(50.0, -38.0), W(48.0, -45.0)], girth=(0.9, 0.3), design="spar", section=2, step=4.0, sway=WHIR)
    vein = K.grown(f"Vein{k}", f"Flank{k}", [K.along(flank, 0.64)[0], W(17.0, -27.0), W(30.0, -38.0), W(40.0, -50.0)], girth=(0.5, 0.25), design="spar", section=2, step=4.6, sway=WHIR)
    trail = K.grown(f"Vane{k}", f"Flank{k}", [K.along(flank, 0.72)[0], W(12.0, -32.0), W(18.0, -44.0), W(26.0, -52.0)], girth=(0.5, 0.25), design="spar", section=2, step=4.6, sway=WHIR)
    limbs += [front, back, lead, vein, trail]
    membranes += [K.web(front, back, 4), K.web(lead, vein, 3), K.web(vein, trail, 3)]
    prisms += K.plates(back, (0.55,), (0.6, 2.6, 5.4)) + K.plates(lead, (0.5,), (0.6, 1.8, 4.6))
membranes += [K.web("Shield0", "Shield1", 4)]
prisms.append(K.sting(pith, -83.6, 6.0))
FORMS = {
    "Time": K.form(limbs, N, "the slow blink: a trail of light off each wing.", grow=[("stream", "Blade{k}", 0.97, (0.4, 0.0, -1.0), 38.0)]),
    "Charge": K.form(limbs, N, "the lure: a blade at each case.", grow=[("blade", "Case{k}", 0.60, (0.8, -0.3, 0.7), 24.0)], bare=[f"Stave{i}" for i in range(8)] + ["Vein{k}", "Vane{k}", "Feeler{k}"]),
    "Mass": K.form(limbs, N, "the lantern keeper: its cases braced open.", grow=[("prop", "Lid{k}", 0.6, (1.0, -0.3, -0.3), 12.0)], struts=[("Vein{k}", 0.6, "Vane{k}", 0.7)]),
    "Space": K.form(limbs, N, "the whole meadow blinking: threads to the others.", grow=[("thread", "Case{k}", 0.95, (1.0, -0.2, 0.6), 40.0), ("thread", "Blade{k}", 0.8, (1.0, 0.2, -0.6), 42.0)]),
}
SPEC = {
    "species": "Firefly",
    "premise": "A soft beetle with its wing cases thrown open and a caged lamp for a tail. It drifts, it blinks, and somewhere another one blinks back.",
    "role": "pollinator", "symmetry": N, "lead": 15.6, "sway_hz": 0.8, "steering_up": "carried", "mouth": "front",
    "clade": {"real": "Lampyridae (the fireflies)", "kept": ["cases held open in flight", "two working wings", "a lantern at the end of the pod", "the blink"],
              "changed": ["the lamp is open bars, seen through"], "vessel": "no hull is a firefly"},
    "spindles": [core] + limbs + [pith], "membranes": membranes, "prisms": prisms, "elements": K.elements(prisms), "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 1.6, "feel": "A slow drifting lamp: easy to turn, gentle to speed up."},
}
