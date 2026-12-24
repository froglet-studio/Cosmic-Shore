"""The Eel: a long muscle. A blunt closed head, two small fins at the neck, one smooth fin round the end of the tail and back.

THE REAL ANIMAL (Anguilla): a snake's length on a fish's head. The side fins are small and right behind it; the long fin starts a third of the way down
and never stops.
THE HYPERSEA'S: N = 2, the long fin on both faces.
REDRAWN 2026-12-24: two ribbons wound on a rod were "a DNA helix" to both blind readers; a moray with open jaws and a ruffled fin was "a mantis shrimp"
(two jaws in the mirror plane are pincers, a scalloped edge is a row of limbs). So: mouth shut, edge smooth.

PRISMS: 8 down the core + 2 on each long fin (4) + 1 on each side fin (2) + 1 sting = 15.
MOTION (science): anguilliform: more than one whole wave on the body at once, small at the head and wide at the tail; the fin follows a beat behind.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 150.0
WAVE = {"dir": [0, 1, 0], "amp": 13.0, "waves": 1.3, "pow": 1.1}
LATE = dict(WAVE, phase=-0.5)
core = K.grown("Core", None, [[0, 0, -1.6]] + [[0, 0, -LONG * t] for t in (0.25, 0.5, 0.75, 1.0)], girth=(1.8, 0.7), design="core", step=3.4, sway=WAVE)
pith = K.grown("Pith", "Core", [[0, 0, -LONG], [0, 0, -LONG - 8.0], [0, 0, -LONG - 16.0]], girth=(0.6, 0.15), design="spar", step=4.0)


def thick(t):
    """The body's half width a share t of the way down: a neck, a long even trunk, a flat point."""
    return 6.4 * min(1.0, 1.25 * (1.0 - t)) ** 0.8


def edge(t):
    """The fin's half width: it rises a third of the way down, runs smooth, and it meets its other half behind the tail."""
    rise = min(1.0, 3.0 * max(0.0, t - 0.30))
    return thick(t) + rise * 4.6 * min(1.0, 5.0 * (1.02 - t)) ** 0.6


limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z)
    head = K.grown(f"Brow{k}", None, [P(1.4, -2.4), P(6.6, -10.0), P(7.2, 0.0), P(6.0, 9.0), P(3.8, 16.0), P(0.3, 18.6)], girth=(0.9, 0.7), design="rib", section=2, step=2.6)
    lens = K.grown(f"Lens{k}", f"Brow{k}", [K.along(head, 0.66)[0], P(7.6, 9.6), P(7.0, 11.8), P(5.0, 12.6)], girth=(0.9, 0.6), design="rib", section=2, step=1.6)
    vane = K.grown(f"Vane{k}", "Core", [P(0.8, -9.0), P(9.0, -13.0), P(15.0, -18.0), P(17.6, -25.0)], girth=(0.8, 0.2), design="spar", section=2, step=3.0, sway={"dir": [1, 0, 0], "amp": 1.6, "waves": 0.3})
    trim = K.grown(f"Trim{k}", "Core", [P(0.8, -15.0), P(7.4, -20.0), P(13.0, -25.0), P(17.6, -25.0)], girth=(0.4, 0.2), design="spar", section=2, step=3.6, sway={"dir": [1, 0, 0], "amp": 1.6, "waves": 0.3})
    limbs += [head, lens, vane, trim]
    membranes.append(K.web(vane, trim, 3))
    side = K.grown(f"Side{k}", "Core", [P(0.8, -6.0)] + [P(thick(t), -6.0 - (LONG - 6.0) * t) for t in (0.05, 0.2, 0.4, 0.6, 0.8, 0.93)] + [P(0.8, -LONG)], girth=(0.7, 0.4), design="rib", section=2, step=5.4, sway=WAVE)
    keel = K.grown(f"Keel{k}", "Core", [Q(0.8, -6.0)] + [Q(0.72 * thick(t), -6.0 - (LONG - 6.0) * t) for t in (0.05, 0.2, 0.4, 0.6, 0.8, 0.93)] + [Q(0.8, -LONG)], girth=(0.5, 0.3), design="rib", section=2, step=6.0, sway=WAVE)
    hem = K.grown(f"Hem{k}", f"Side{k}", [K.along(side, 0.30)[0]] + [P(edge(t), -6.0 - (LONG - 6.0) * t) for t in (0.40, 0.52, 0.64, 0.76, 0.87, 0.95)] + [P(1.0, -LONG - 5.0)], girth=(0.7, 0.3), design="rib", section=2, step=3.4, sway=LATE)
    limbs += [side, keel, hem]
    membranes.append(K.web(side, hem, 3))
    prisms += K.plates(hem, (0.34, 0.66), (0.6, 2.2, 5.0)) + K.plates(vane, (0.62,), (0.6, 1.8, 3.8))
membranes += [K.web("Brow0", "Brow1", 3), K.web("Side0", "Keel0", 3), K.web("Keel0", "Side1", 3), K.web("Side1", "Keel1", 3), K.web("Keel1", "Side0", 3)]
prisms += K.plates(core, tuple(0.17 + 0.098 * i for i in range(8)), (0.7, 3.2, 5.6))
prisms.append(K.sting(pith, -LONG - 15.6, 6.0))
FORMS = {
    "Time": K.form(limbs, N, "the feint: a ribbon let go from the fin.", grow=[("stream", "Hem{k}", 0.60, (0.7, 0.0, -1.0), 42.0)]),
    "Charge": K.form(limbs, N, "a shock saved up: a blade behind each fin.", grow=[("blade", "Side{k}", 0.16, (1.0, 0.2, -0.7), 30.0)], thorns=["Hem{k}"], bare=["Keel{k}", "Trim{k}"]),
    "Mass": K.form(limbs, N, "the old one that fills its cave.", grow=[("prop", "Side{k}", 0.35, (1.0, 0.0, 0.0), 17.0)], struts=[("Side{k}", 0.55, "Hem{k}", 0.55), ("Side{k}", 0.75, "Hem{k}", 0.75)]),
    "Space": K.form(limbs, N, "open water: threads off the long fin.", grow=[("thread", "Hem{k}", 0.30, (1.0, 0.0, 0.7), 42.0), ("thread", "Hem{k}", 0.75, (1.0, 0.0, -0.7), 42.0)]),
}
SPEC = {
    "species": "Eel",
    "premise": "A long muscle with two small fins at the neck and one great one that runs round the end of its tail and never stops.",
    "role": "predator", "symmetry": N, "lead": 19.2, "sway_hz": 0.6, "steering_up": "carried", "mouth": "front",
    "clade": {"real": "Anguilla (the freshwater eels)", "kept": ["a blunt closed head", "two small side fins at the neck", "one fin with no end", "a flat ribbon of a tail"],
              "changed": ["the fin on both faces alike"], "vessel": "the Serpent hull is closed segments; this is one body in one fin"},
    "spindles": [core] + limbs + [pith], "membranes": membranes, "prisms": prisms, "elements": K.elements(prisms), "forms": FORMS,
    "possession": {"top_speed": 30.0, "mouth_reach": 46.0, "attack": "whip", "turn_rate": 6.0, "feel": "Feint wide with the tail, then cut in."},
}
