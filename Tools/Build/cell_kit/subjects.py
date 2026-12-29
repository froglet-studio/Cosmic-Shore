"""Words that mean the same subject, for `cell.py names`.

The cells are written in plain English, so a search for the proper word finds nothing: on 2026-12-25 "synapse", "stoma", "coccolith" and "kinesin" all
came back empty and four subjects were drawn a second time. Every word here also looks for the others in its group. Add a group whenever a cell's plain
words hide what it is. Words are matched from their beginning, so "nerve" finds "nerves".
"""
from __future__ import annotations

GROUPS = (
    ("synapse", "neuron", "axon", "neurotransmitter", "nerve", "nerves that never touch"),
    ("stoma", "stomata", "guard cell", "pore", "leaf breathes"),
    ("coccolith", "coccolithophore", "chalk wheel", "white cliff", "chalk"),
    ("kinesin", "dynein", "microtubule", "motor protein", "walker", "two feet", "small machines walk"),
    ("clot", "scab", "platelet", "fibrin", "wound", "graze", "a cut", "blood"),
    ("tardigrade", "moss piglet", "water bear"),
    ("mitochondri", "breath is for", "turbine"),
    ("ribosome", "translation", "message aloud", "tape of letters"),
    ("chromosome", "mitosis", "becomes two", "division", "spindle"),
    ("dna", "histone", "nucleosome", "spools"),
    ("atp", "flagell", "smallest motor", "whip"),
    ("cilia", "cilium", "oars", "paramecium"),
    ("stentor", "pond trumpet"),
    ("vorticella", "bell animal"),
    ("heliozoa", "sun animal"),
    ("foraminifera", "globigerina", "round rooms"),
    ("rotifer", "wheel animal"),
    ("daphnia", "water flea"),
    ("copepod", "cyclops", "one eye is plenty", "no longer than a comma"),
    ("greenfly", "aphid", "honeydew", "cornicle", "blackfly"),
    ("golgi", "vesicle", "cisterna", "sorting office", "secretory"),
    ("tear", "ferning", "dendrite", "salt crystal", "dried drop", "eyelash"),
    ("larvacean", "oikopleura", "filter house", "appendicularian"),
    ("bryozoan", "sea mat", "moss animal", "avicularia", "lace coral"),
    ("horsetail", "equisetum", "elater", "walking spore"),
    ("clathrin", "triskelion", "endocytosis", "coated pit", "swallows", "football", "fives and sixes"),
    ("tintinnid", "lorica", "loricate", "glass vase", "vase"),
    ("springtail", "collembola", "furcula", "full stop"),
    ("root cap", "root tip", "statolith", "gravitropism", "grains of starch"),
    ("bee sting", "sting", "stinger", "venom", "poison sac", "lancet", "barbs"),
    ("pediastrum", "cogwheel", "green wheel", "sixteen cells", "coenobium"),
    ("desmid", "micrasterias", "closterium", "exactly half of it", "green star"),
    ("euglena", "rolling toward the light"),
    ("amoeba", "stay for supper"),
    ("dinoflagellate", "glowing", "stirred the sea"),
    ("trypanosome", "sleeping sickness", "wrong coat"),
    ("bacteri", "biofilm", "slime", "germ"),
    ("antibody", "immune", "germ"),
    ("virus", "phage"),
    ("penicill", "mould", "mold"),
    ("mycorrhiza", "root nodule", "fungus inside", "let to a fungus"),
    ("nematode", "worm-roping", "fungus that"),
    ("glomerulus", "kidney", "nephron", "strainer"),
    ("alveol", "lung", "windpipe", "airway"),
    ("villus", "villi", "intestine", "gut"),
    ("retina", "rod cell", "cone cell", "back of an eye"),
    ("cochlea", "inside of an ear", "snail shell"),
    ("taste bud", "tongue"),
    ("meissner", "touch corpuscle", "something landed"),
    ("dermis", "fingerprint", "fingertip"),
    ("follicle", "root of one hair", "hair in its pocket", "eyelash", "demodex", "mite"),
    ("enamel", "dentine", "tooth"),
    ("osteon", "marrow", "bone"),
    ("sarcomere", "myosin", "muscle"),
    ("nematocyst", "jellyfish sting", "capsule under pressure"),
    ("spinneret", "silk gland", "spider's thread"),
    ("setae", "gecko"),
    ("barbule", "feather"),
    ("proboscis", "butterfly's tongue"),
    ("sporangium", "annulus", "fern sows"),
    ("trichome", "fur of a leaf", "nettle"),
    ("chloroplast", "thylakoid", "light works"),
    ("pluteus", "urchin"),
    ("magnetotactic", "due north"),
    ("sweat gland", "eccrine", "perspiration"),
    ("windpipe", "trachea", "bronchus", "mucus", "cough"),
    ("myelin", "schwann", "oligodendrocyte", "wrapping round a nerve", "a nerve is wrapped"),
    ("leucocyte", "leukocyte", "neutrophil", "white blood cell"),
    ("heart valve", "mitral", "chordae", "heartstrings"),
    ("lens of an eye", "crystallin", "cataract"),
    ("nuclear pore", "importin", "gate in the wall"),
    ("osteon", "osteoclast", "inside of a bone"),
)


def widen(words):
    """The words asked for, and every word that means the same subject."""
    out = list(words)
    for word in words:
        w = word.lower()
        for group in GROUPS:
            if any(w.startswith(g) or g.startswith(w) for g in group):
                out += [g for g in group if g not in out]
    return out
