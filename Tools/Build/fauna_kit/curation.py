#!/usr/bin/env python3
"""Which fauna stand for their silhouette, and which are shelved. A READER plus one list.

    python3 Tools/Build/fauna_kit/curation.py              the clusters, what each keeps and what it shelves
    python3 Tools/Build/fauna_kit/curation.py --sheet png  every body, grouped by cluster (a contact sheet)

Garrett, 2026-12-11: "I want to see more divers faun and less repetition of low effort fauna ... filter some
redundancy with cluster analysis and pick some distinct and good looking representative examples within a cluster and
shelf the rest ... if they are in a different cluster with a different silhouette keep it. a big list is good, but a
lot of the same or low grade is not." And: the Manta work "should make the top level fauna".

THE CLUSTERS are of the GESTALT, not the wire: silhouette.py's three outlines of every pose (48 axis orders x 4 rolls),
pooled to 10 x 10 (max over 4 x 4 cells, then a 3 x 3 blur), compared by soft overlap at the best pose, average
linkage cut at 0.22. silhouette.py's own 40 x 40 point outlines keep every body apart (its gate demands 0.30), which is
why a roster that passes it can still read as one scribble repeated: at a glance a sparse wire body is its envelope.

THE PICKS are made by eye from the contact sheet (one or two per cluster: the most legible body, the one with the most
substance - membranes, plates, a bell - over the sparse ones), so they are a person-level judgement to be overruled,
not a measurement. Shelving moves a body to the "Shelved" family in the tools; nothing is deleted, and nothing in Unity
changes (the untested cell keeps its creatures).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

# The top of the bestiary: the shipped six and the Manta line (Garrett: the Manta's rippling wings "should make the top
# level fauna"; the Ray is the Manta's first descendant and carries the same wing).
TOP = ("shark", "brittlestar", "worm", "clawfish", "quadfish", "tadpole", "bee", "manta", "ray")

# cluster -> (kept, shelved), by spec key. A key in no cluster here is its own silhouette and stays.
CLUSTERS = {
    "flat gliding wing": (("duskbat", "bat"), ("gull", "pterosaur", "kestrel", "daphne")),
    "a crescent of whips": (("hobby", "cinder"), ("swift", "krill", "minnow", "arrow")),
    "a ball or bell with trailing threads": (("plume", "nettle", "eel"), ("whale", "moth", "basker")),
    "a blade with swept fins": (("ray", "flyingfish"), ("swallow", "hummingbird", "beetle")),
    "a dense rounded cage": (("glasscud", "hornet"), ("firefly", "medusa")),
    "four small vanes on threads": (("quill", "salp"), ("midge", "hydra")),
    "broad paired wings": (("silkmoth",), ("butterfly", "crane")),
    "a short swimmer": (("tadpole", "clawfish", "lantern"), ()),
    "a cross of plates": (("owl",), ("murmur", "siskin")),
    "a curved shield": (("cicada",), ("desertlocust", "waxwing")),
    "a rib-fan wing": (("manta",), ("lacewing", "nautilus")),
    "a lance with a pod": (("plowsnout",), ("dart",)),
    "a needle": (("copepod",), ("albatross",)),
    "a sheaf of spars": ((), ("marlin", "teredo")),
    "a chain": (("worm",), ("mayfly",)),
    "a hooked crest": (("puffin",), ("wolf",)),
    "a fan on a stalk": (("siphon",), ("comet",)),
    "a forked stick": (("skua",), ("hopper",)),
    "a ring of blades": (("lark",), ("ember",)),
    "a pair of sails": (("mote",), ("wasp",)),
}

SHELVED = tuple(sorted({k for _kept, shelf in CLUSTERS.values() for k in shelf}))
SHELVED_FAMILY = "Shelved (a look-alike of a kept body)"
TOP_FAMILY = "Top: the shipped fauna and the Manta line"

# Silhouettes the bestiary does not have yet, by realm: recognizable at a glance, each its own cluster. Real clades
# to start from (fauna-creation: a celestial lifeform takes its silhouette and method from a real one).
GAPS = {
    "oceanic": ["octopus or squid (a mantle and a crown of arms)", "seahorse (a curled tail under an upright head)",
                "sea turtle (a domed shell and four flippers)", "hammerhead (a T-shaped head)",
                "anglerfish (a gape under a lure)", "ocean sunfish (a disc with two tall fins)",
                "siphonophore (a float over a long colony chain)", "comb jelly (an egg with eight rows of combs)",
                "nudibranch (a slug with a mane of cerata)", "a whale that reads as a whale (the current Whale is wire)"],
    "subcellular and microscopic": ["diatom (a pillbox or a pennate boat)", "bacteriophage (an icosahedron on a tail with legs)",
                                    "paramecium (a ciliated slipper)", "euglena or a flagellate (a spindle with one whip)",
                                    "volvox (a sphere of spheres)", "tardigrade (a barrel on eight stubby legs)",
                                    "rotifer (a crown of two spinning wheels)", "amoeba (a blob with pseudopods)",
                                    "coccolithophore (a ball of plates)"],
    "aerial": ["raptor in a stoop (wings folded to a dart)", "maple samara (one wing round a seed, spinning)",
               "dandelion seed (a parachute of threads)", "flying squirrel or sugar glider (a square membrane)",
               "dragonfly with four clear wings (the current one reads as a stick)"],
    "aquatic": ["frog or newt larva with legs (a tadpole midway)", "water strider (a body on four long splayed legs)",
                "crayfish (claws, a segmented tail fan)"],
}


def family_override(key):
    """The family a spec key goes in, when curation decides it (None: leave it to its usual family)."""
    k = key.lower().replace(" ", "")
    if k in TOP:
        return TOP_FAMILY
    if k in SHELVED:
        return SHELVED_FAMILY
    return None


def main(argv):
    kept = sorted({k for kept, _s in CLUSTERS.values() for k in kept})
    print(f"{len(CLUSTERS)} clusters with look-alikes; {len(kept)} kept from them, {len(SHELVED)} shelved; top: {', '.join(TOP)}")
    for name, (k, s) in CLUSTERS.items():
        print(f"  {name:38s} keep {', '.join(k) or '-':32s} shelve {', '.join(s) or '-'}")
    print("\nsilhouettes still missing:")
    for realm, items in GAPS.items():
        print(f"  {realm}: " + "; ".join(items))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
