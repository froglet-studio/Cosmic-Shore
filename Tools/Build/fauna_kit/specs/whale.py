"""The Whale (Vortex Whale): a vast slow filter feeder whose whole front is a mouth, and the swarm's undoing.

THE REAL ANIMAL (a rorqual, Balaenoptera): a child draws a huge mouth, a long tapering body, and a forked fluke. It
turns slowly, opens a gape larger than its own body, and lunges through a swarm, its pleated throat ballooning; the
fluke does the work in slow strokes.
THE HYPERSEA'S: (1) a child would draw a great open mouth, a long taper, a fluke. (2) slow fluke strokes and a slow
wide turn; the mouth sweeps a swarm apart. (3) no hull is a whale's gape; vessels are hulls, this is a hollow funnel.
(4) with no up, the gape goes ON the axis: four jaw rims flare out round the Etherion like an opened flower, so the
mouth is a funnel from every side; their baleen fringes point inward; from each rim two pleats run back and converge
on the tail stock, and a sheet woven between each pair is the ballooned throat. The fluke cannot fork left and right,
so it is FOUR fluke blades round the stock, a cross of flukes, and the peduncle behind them carries the sting.

For a rider: huge, slow to turn and slow to gain speed. Holding RT feeds through the whole gape with no wait (a filter
feeder rams the swarm), and its attack is the fluke slap: the four blades whip from the stock.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 4
HZ = 0.28                                   # the fluke stroke: slow, a vast animal

stock = K.grown("Stock", None, [[0, 0, -1.6], [0, 0, -18.0], [0, 0, -36.0], [0, 0, -50.0], [0, 0, -56.0]],
                girth=(1.7, 0.6), design="core", section=2, step=2.2, sway={"dir": [1, 0, 0], "amp": 1.2, "waves": 0.4})
peduncle = K.grown("Peduncle", "Stock", [[0, 0, -56.0], [0, 0, -60.0], [0, 0, -64.0], [0, 0, -67.0]],
                   girth=(0.6, 0.2), design="spar", sway={"dir": [1, 0, 0], "amp": 2.5, "waves": 0.6})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N, phase=45.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    # the jaw rim: flaring out and forward from the Etherion, then lipping back: the gape
    lip = K.grown(f"Jaw{k}", None, [P(2.4, -1.0), P(13.0, 3.5), P(27.0, 6.5), P(37.0, 3.0), P(40.0, -4.0)],
                  girth=(1.2, 0.5), design="rib", section=2, step=1.8,
                  barbs={"count": 10, "length": [5.0, 2.0], "angle": 70.0, "sides": 1, "dir": K.polar(-1.0, a, 0.0), "flutter": 0.25},
                  sway={"dir": "radial", "amp": 1.5, "waves": 0.4})
    limbs.append(lip)
    # two throat pleats run back from the rim and converge on the stock; the sheet between them is the throat
    for s, da in enumerate((-0.28, 0.28)):
        Q = lambda r, z, b=a + da: K.polar(r, b, z)
        pleat = K.grown(f"Pleat{k}_{s}", f"Jaw{k}", [P(40.0, -4.0), Q(30.0, -16.0), Q(17.0, -30.0), Q(8.0, -42.0), Q(2.5, -48.0)],
                        girth=(0.7, 0.3), design="spar", section=2, step=2.2, strands=2, sway={"dir": "radial", "amp": 1.0, "waves": 0.5})
        limbs.append(pleat)
    membranes.append({"name": f"Throat{k}", "a": f"Pleat{k}_0", "b": f"Pleat{k}_1", "across": 4})
    # a fluke blade: from the stock's end, out wide and swept back, ahead of the sting
    fluke = K.grown(f"Fluke{k}", "Stock", [P(1.0, -54.0), P(12.0, -55.0), P(30.0, -56.0), P(46.0, -60.0)],
                    girth=(0.9, 0.25), design="frond", section=2, step=1.8,
                    sway={"dir": [0, 0, 1], "amp": 2.8, "waves": 0.5})
    limbs.append(fluke)
    # prisms, outermost first: flukes and the throat pleats
    at, axis = K.along(fluke, 0.6)
    prisms.append({"name": f"Blade{k}", "spindle": fluke["name"], "kind": "health", "at": at, "size": [0.6, 2.4, 4.5], "axis": axis})
    pl = K.find(limbs, f"Pleat{k}_0")
    at, axis = K.along(pl, 0.35)
    prisms.append({"name": f"Groove{k}", "spindle": pl["name"], "kind": "health", "at": at, "size": [0.6, 2.0, 6.0], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Peduncle", "kind": "danger", "role": "stinger", "at": [0, 0, -70.0],
               "size": [0.6, 0.6, 7.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Whale",
    "premise": "A Vortex Whale grown round its Etherion: four jaw rims flared into one vast gape fringed with baleen, "
               "pleated throats ballooning back to a long stock, a cross of flukes behind. It is for dread and awe: the "
               "sky opening and a swarm scattering before it.",
    "role": "predator",
    "symmetry": N,
    "sway_hz": HZ,
    "steering_up": "carried",
    "mouth": "front",
    "lead": 6.5,
    "clade": {"real": "Balaenopteridae (rorqual whales)", "kept": ["the vast gape", "baleen fringe", "the pleated throat",
                                                                   "the long taper", "slow fluke strokes"],
              "changed": ["four jaw rims round the axis: the gape is a funnel from every side",
                          "four fluke blades, not two: no up", "the peduncle carries a sting"],
              "vessel": "no hull is a gape; this is a hollow funnel of rims and pleats"},
    "spindles": [stock] + limbs + [peduncle],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 20.0, "mouth_reach": 46.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 0.9,
                   "suction": {"shape": "ram", "radius": 22.0}, "body_radius": 22.0,
                   "feel": "Vast and slow to turn. Hold RT to ram the swarm: the whole gape feeds with no wait. RT at a vessel slaps the flukes."},
}
