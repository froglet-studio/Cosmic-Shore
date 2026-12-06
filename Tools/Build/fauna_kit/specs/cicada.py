"""CICADA: a stout droning flyer of the HyperSea, the single body of a cicada swarm.

THE REAL ANIMAL: a fat short barrel, two big clear wings held tented over it like a roof, and a drum (the tymbal) that
buckles to make the drone. It moves in short heavy flights, droning.
THE HYPERSEA'S: the barrel is a thick core on the axis. With no up the one roof becomes two roofs (N=2): each side holds
one big clear pane swept back and closed in toward the axis at its rear, so the pair tents round the barrel. The tymbals
become two ribbed drum hoops a quarter turn round from the panes, rippling.

1. A child draws: a fat barrel, two big clear wings meeting in a tent behind, a ribbed drum.
2. It moves: a heavy buzzing glide, a hard short drone-kick.
3. Vessels: no hull is a cicada.
4. No up: N=2, the tent is mirrored, so it reads as two leaves closing round a barrel; the stout core keeps it a cicada.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -6.0], [0, 0, -11.0], [0, 0, -15.0]], girth=(1.7, 0.7), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -15.0], [0, 0, -18.0], [0, 0, -21.0]], girth=(0.4, 0.1), design="whip",
               sway={"dir": [0, 1, 0], "amp": 0.8, "waves": 0.6})
limbs, membranes, prisms = [], [], []
drone = {"dir": [0, 1, 0], "amp": 2.5, "waves": 0.5, "pow": 1.3}
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    # the clear pane: a leading spar flung out and swept back, then closing toward the axis (the tent)
    lead = K.grown(f"Lead{k}", "Core", [P(1.2, -2.4), P(9.0, -4.0), P(15.0, -9.0), P(16.0, -16.0), P(11.0, -22.0)],
                   girth=(0.6, 0.15), design="spar", sway=drone)
    trail = K.grown(f"Trail{k}", "Core", [P(1.2, -6.0), P(6.0, -9.5), P(8.5, -14.0), P(9.5, -18.5), P(11.0, -22.0)],
                    girth=(0.3, 0.08), design="vein", sway=dict(drone, phase=0.3))
    limbs += [lead, trail]
    membranes.append({"name": f"Pane{k}", "a": lead["name"], "b": trail["name"], "across": 7})
    # the tymbal: a ribbed drum hoop, a quarter turn round from the panes
    b = a + 3.141592653589793 / 2
    Q = lambda r, z, b=b: K.polar(r, b, z)
    drum = K.grown(f"Drum{k}", "Core", [Q(1.2, -4.0), Q(5.5, -5.0), Q(7.0, -8.0), Q(5.5, -11.0), Q(1.8, -12.5)],
                   girth=(0.7, 0.3), design="rib",
                   barbs={"count": 9, "length": [1.6, 1.0], "angle": 80.0, "sides": 1, "dir": K.polar(1.0, b, 0.0), "flutter": 0.6},
                   sway={"dir": "radial", "amp": 0.6, "waves": 1.5})
    limbs.append(drum)
    for tag, limb, t in (("a", lead, 0.75), ("b", trail, 0.6), ("c", drum, 0.5)):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"Plate{k}{tag}", "spindle": limb["name"], "kind": "health", "at": at, "size": [0.5, 1.6, 3.0], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -24.0],
               "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Cicada",
    "premise": "A stout droning flyer grown round its crystal: a fat barrel under two clear panes closed like a tent, "
               "and ribbed drums that ripple. It is for the summer drone of a swarm that fills the whole sky with sound.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 1.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Cicadidae (periodical cicada)", "kept": ["the stout barrel", "clear wings tented over it", "the tymbal drum"],
              "changed": ["two identical faces: the tent is mirrored", "the barrel ends in a sting"],
              "vessel": "no hull is a cicada"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 22.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 5.0,
                   "motion": {"kind": "pulse", "period": 1.6, "kick": 1.7, "glide": 0.65, "glide_turn": 8.0},
                   "feel": "Heavy and droning: a short buzzing kick, then a slow tented glide. Turn in the glide."},
}
