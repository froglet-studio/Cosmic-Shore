"""FlyingFishBody: the flying fish's slim torpedo and its deep forked tail, the colony's two stings at the fork's tips.

THE REAL ANIMAL (Exocoetidae, e.g. Cheilopogon, Cypselurus): a slender, round-sectioned torpedo, blunt at the head,
narrowing to a short stock and a deeply forked tail whose lower lobe is much longer than the upper: the lobe that is
still in the water, sculling up to 50 to 70 beats a second, when the rest of the fish is airborne and taxiing to
take-off (Davenport 1994, Rev. Fish Biol. Fish. 4:184; the beat figure from that review, from memory, not looked up).
THE HYPERSEA'S: the fork lies in the colony's ICON PLANE (angle 0), the same plane as the great fin-wings, so one view
shows the whole glider. With N = 2 the two lobes here are equal; the colony makes one lobe longer by laying the
`flying_fish_lobe` member along it (a member is the same N times round its axis; a colony need not be).
The fork carries the colony's stings, so the body (which withers last) keeps them to one crystal.
"""
from _env import K, member, staves, skin

N = 2
prisms, membranes, limbs = [], [], []
scull = {"dir": [0, 1, 0], "amp": 1.6, "waves": 0.45, "pow": 2.2}
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -18.0], [0, 0, -40.0], [0, 0, -62.0]], girth=(0.9, 0.6), design="core", step=4.0, sway=scull)
# the torpedo: deepest just behind the crystal, tapering in a long clean line to the stock (8 staves, all round: no up)
SHAPES = [
    (-90.0, [(1.0, 2.4), (6.6, 1.0), (8.4, -8.0), (8.0, -24.0), (6.2, -40.0), (3.6, -53.0), (2.4, -61.0)], [0.3, 0.55]),     # in the icon plane
    (0.0, [(1.0, 2.4), (6.0, 1.0), (7.6, -8.0), (7.2, -24.0), (5.6, -40.0), (3.2, -53.0), (2.2, -61.0)], [0.3, 0.55]),       # across it
    (45.0, [(1.0, 2.2), (6.2, 0.6), (8.0, -8.0), (7.6, -24.0), (5.9, -40.0), (3.4, -53.0), (2.3, -61.0)], [0.42]),
    (135.0, [(1.0, 2.2), (6.2, 0.6), (8.0, -8.0), (7.6, -24.0), (5.9, -40.0), (3.4, -53.0), (2.3, -61.0)], []),
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.6, 2.4, 3.8), design="rib", step=2.6, sway=dict(scull, amp=1.0))
skin(N, SHAPES, membranes, across=2)
beat = {"dir": [0, 1, 0], "amp": 4.0, "waves": 0.5, "pow": 1.5}
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    # each lobe: a stiff outer edge sweeping out and back, an inner edge from the fork's notch, membrane between
    lead = K.grown(f"Lobe{k}", "Keel", [P(0.8, -56.0), P(7.0, -64.0), P(14.0, -74.0), P(21.0, -87.0), P(27.0, -102.0)],
                   girth=(0.7, 0.18), design="spar", step=1.5, sway=beat)
    inner = K.grown(f"LobeIn{k}", "Keel", [P(0.6, -62.0), P(4.0, -70.0), P(10.0, -79.0), P(18.0, -89.0), P(27.0, -102.0)],
                    girth=(0.35, 0.12), design="vein", step=1.6, sway=dict(beat, phase=0.7))
    limbs += [lead, inner]
    membranes.append({"name": f"Fork{k}", "a": f"Lobe{k}", "b": f"LobeIn{k}", "across": 3})
    for i, t in enumerate((0.35, 0.6, 0.82)):
        at, axis = K.along(lead, t)
        prisms.append({"name": f"Blade{k}_{i}", "spindle": f"Lobe{k}", "kind": "health", "at": at, "size": [0.6, 2.2, 3.4], "axis": axis})
    prisms.append({"name": f"Sting{k}", "spindle": f"Lobe{k}", "kind": "danger", "role": "stinger", "at": P(27.6, -105.0),
                   "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})

PART = member("FlyingFishBody", N, [keel] + wall + limbs, prisms, membranes,
              premise="The flying fish's slim torpedo and its deep forked tail, a sting at each tip of the fork.",
              feel="A dart that sculls, then glides.", sway_hz=1.4, rear=60.0, nest=0.0)
