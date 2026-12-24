"""What each Small body is meant to be, and the words that count when a blind judge names it (blind.py score).

THE RULE, applied by us and not by the judges (they only saw unlabelled pictures):
  HIT  = the judge's FIRST guess contains one of the body's `hit` words (the animal or its everyday name);
  NEAR = the SECOND guess contains a `hit` word, or the FIRST contains a `near` word (the right family or the
         nearest everyday thing: "bird" for an osprey, "shark" for a hammerhead, "jellyfish" for a feather star is NOT
         near: a different animal is a MISS);
  MISS = neither;  NONE = the body has no real-world referent (a made-up game creature), left out of every count.
Words are matched as lower-case substrings. Add a body here when it is added to the ladder; never edit a word list
after reading that body's answers (that would be fitting the bar to its number).
"""
N = None   # no referent
MEANT = {   # key: (what it is meant to be, hit words, near words)
    # ---- the ladder's new bodies (2026-12-11)
    "phage": ("a T4 bacteriophage", ["phage", "virus"], ["lunar lander"]),
    "tripos": ("the dinoflagellate Tripos: an anchor", ["anchor", "dinoflagellate", "ceratium", "tripos"], ["plankton"]),
    "vorticella": ("a Vorticella: a bell on a coiled stalk", ["vorticella", "bell animalcule", "stentor"], ["trumpet", "bell", "tulip", "ciliate"]),
    "samara": ("a maple key (samara)", ["maple", "samara", "sycamore", "winged seed"], ["seed", "propeller"]),
    "seahorse": ("a seahorse", ["seahorse", "sea horse"], ["sea dragon", "pipefish"]),
    "tardigrade": ("a tardigrade (water bear)", ["tardigrade", "water bear"], ["woodlouse", "isopod", "caterpillar", "grub"]),
    "rhamphorhynchus": ("a long-tailed pterosaur", ["pterosaur", "pterodactyl", "rhamphorhynchus", "pteranodon"], ["dragon", "flying reptile"]),
    "anglerfish": ("a deep-sea anglerfish", ["angler"], ["lanternfish", "deep-sea fish", "deep sea fish", "viperfish"]),
    "mola": ("an ocean sunfish (Mola mola)", ["sunfish", "mola"], ["fish"]),
    "squid": ("a squid", ["squid"], ["cuttlefish", "cephalopod"]),
    "axolotl": ("an axolotl", ["axolotl"], ["newt", "salamander", "tadpole"]),
    "radiolarian": ("a radiolarian", ["radiolarian"], ["snowflake", "diatom", "plankton"]),
    "octopus": ("an octopus", ["octopus"], ["cephalopod"]),
    "umbrel": N,   # the first Octopus body, renamed 2026-12-13: a made-up umbrella swimmer with no real referent
    "diadem": ("a long-spined sea urchin", ["urchin"], ["burr", "sea star", "starfish", "radiolarian"]),
    "turtle": ("a sea turtle", ["turtle"], ["tortoise"]),
    "crab": ("a crab", ["crab"], ["lobster"]),
    "dandelion": ("a dandelion seed", ["dandelion"], ["seed", "pappus"]),
    "hammerhead": ("a hammerhead shark", ["hammerhead"], ["shark"]),
    "narwhal": ("a narwhal", ["narwhal"], ["whale", "swordfish", "dolphin"]),
    "eurypterid": ("a sea scorpion (eurypterid)", ["scorpion", "eurypterid"], ["lobster", "crayfish"]),
    # ---- the game's own bodies and the lab's
    "tadpole": ("a tadpole", ["tadpole"], ["larva"]), "clawfish": N, "quadfish": N,
    "shark": ("a shark", ["shark"], ["fish"]), "brittlestar": ("a brittle star", ["brittle star", "brittlestar"], ["starfish", "sea star"]),
    "albatross": ("an albatross", ["albatross"], ["seabird", "gull", "bird"]), "ammon": ("an ammonite", ["ammonite", "nautilus"], ["snail", "ram's horn"]),
    "arrow": ("an arrow worm", ["arrow worm", "arrow"], ["worm"]), "basker": ("a basking shark", ["basking", "shark"], ["fish"]),
    "bat": ("a bat", ["bat"], []), "bee": ("a bee", ["bee"], ["wasp", "hornet", "insect"]), "beetle": ("a beetle", ["beetle"], ["insect", "clam"]),
    "butterfly": ("a butterfly", ["butterfly"], ["moth"]), "cicada": ("a cicada", ["cicada"], ["insect", "fly"]),
    "cinder": ("a soaring hawk", ["hawk", "buzzard", "eagle"], ["bird", "raptor"]), "comet": ("a stooping falcon", ["falcon", "peregrine", "shrike"], ["bird", "swallow", "swift"]),
    "copepod": ("a copepod", ["copepod"], ["plankton", "water flea"]), "crane": ("a crane in flight", ["crane", "stork", "heron"], ["bird", "albatross"]),
    "daphne": ("a water flea (Daphnia)", ["daphnia", "water flea"], ["copepod", "plankton"]), "dart": ("a reef damselfish", ["damselfish", "chromis"], ["fish"]),
    "dragonfly": ("a dragonfly", ["dragonfly"], ["damselfly"]), "duskbat": ("a bat", ["bat"], []), "eel": ("an eel", ["eel"], ["snake", "ribbon"]),
    "egret": ("an egret", ["egret", "heron"], ["bird"]), "ember": N, "firefly": ("a firefly", ["firefly"], ["beetle", "insect"]),
    "flyingfish": ("a flying fish", ["flying fish", "flyingfish"], ["fish"]), "gazelle": ("a gazelle", ["gazelle", "antelope", "deer"], []),
    "glasscud": ("an armadillo or pill bug", ["armadillo", "pill bug", "woodlouse"], ["isopod"]), "gull": ("a gull", ["gull", "tern"], ["seabird", "albatross", "bird"]),
    "harrier": ("a harrier (hawk)", ["harrier", "hawk"], ["bird", "raptor"]), "heron": ("a heron", ["heron", "egret"], ["bird"]),
    "hobby": ("a falcon", ["falcon", "kestrel", "hobby"], ["bird", "raptor"]), "hopper": ("a jerboa", ["jerboa", "kangaroo"], ["rodent"]),
    "hornet": ("a hornet", ["hornet", "wasp"], ["bee", "insect"]), "hummingbird": ("a hummingbird", ["hummingbird"], ["bird", "swallow"]),
    "hydra": ("a Hydra polyp", ["hydra", "polyp"], ["anemone"]), "kestrel": ("a kestrel", ["kestrel", "falcon"], ["bird", "swallow"]),
    "krill": ("krill", ["krill", "shrimp"], ["prawn", "crustacean"]), "lacewing": ("a lacewing", ["lacewing"], ["insect", "fly"]),
    "lantern": ("a comb jelly", ["comb jelly", "ctenophore"], ["jellyfish"]), "lark": ("a skylark", ["lark"], ["bird"]),
    "locust": ("a locust", ["locust", "grasshopper"], ["insect"]), "lurker": ("an antlion or trapdoor spider", ["antlion", "spider"], []),
    "manta": ("a manta ray", ["manta", "ray"], ["kite"]), "mantis": ("a mantis shrimp", ["mantis"], ["shrimp", "lobster"]),
    "marlin": ("a marlin", ["marlin", "swordfish", "sailfish"], ["fish"]), "mayfly": ("a mayfly", ["mayfly"], ["insect", "moth"]),
    "medusa": ("a jellyfish", ["jellyfish", "medusa"], []), "midge": ("a midge", ["midge", "gnat", "mosquito"], ["insect", "fly"]),
    "minnow": ("a minnow", ["minnow", "fish"], []), "mote": ("a herring", ["herring", "sardine", "anchovy"], ["fish"]),
    "moth": ("a moth", ["moth"], ["butterfly"]), "murmur": ("a starling", ["starling"], ["bird", "swallow"]),
    "nautilus": ("a nautilus", ["nautilus"], ["ammonite", "snail"]), "nettle": ("a jellyfish (sea nettle)", ["jellyfish", "nettle"], []),
    "osprey": ("an osprey", ["osprey"], ["bird", "hawk", "eagle"]), "owl": ("an owl", ["owl"], ["bird"]),
    "pike": ("a pike", ["pike"], ["fish"]), "plowsnout": ("a tapir or boar", ["tapir", "boar", "pig"], []),
    "plume": ("a feather star", ["feather star", "crinoid"], ["sea lily"]), "pterosaur": ("a pterosaur", ["pterosaur", "pterodactyl", "pteranodon"], ["dragon"]),
    "puffin": ("a puffin", ["puffin"], ["bird"]), "quill": ("a sparrow", ["sparrow"], ["bird"]), "ray": ("a manta ray", ["manta", "ray"], []),
    "rootvole": ("a mole or vole", ["mole", "vole"], ["rodent"]), "salp": ("a salp", ["salp"], ["tunicate", "jelly"]),
    "silkmoth": ("a silk moth", ["moth"], ["butterfly"]), "siphon": ("a siphonophore", ["siphonophore", "man o"], ["jellyfish"]),
    "siskin": ("a siskin (finch)", ["siskin", "finch"], ["bird"]), "skua": ("a skua", ["skua"], ["bird", "gull", "seabird"]),
    "spanish_dancer": ("a Spanish dancer (sea slug)", ["spanish dancer", "nudibranch", "sea slug"], ["slug", "cuttlefish", "flatworm"]),
    "spore": ("a puffball or seed head", ["puffball", "dandelion", "seed head"], ["spore", "seed"]), "starling": ("a starling", ["starling"], ["bird"]),
    "stooper": ("a peregrine falcon", ["falcon", "peregrine"], ["bird"]), "swallow": ("a swallow", ["swallow"], ["swift", "bird"]),
    "swift": ("a swift", ["swift"], ["swallow", "bird"]), "teredo": ("a shipworm", ["shipworm", "teredo"], ["worm"]),
    "tern": ("a tern", ["tern"], ["gull", "seabird", "bird"]), "wasp": ("a wasp", ["wasp", "hornet"], ["bee", "insect", "mosquito"]),
    "waxwing": ("a waxwing", ["waxwing"], ["bird"]), "weaver": ("an orb-weaver spider", ["spider"], ["spider web", "web"]),
    # ---- the dune, forest and cave creatures, written 2026-12-24 before any judge saw them
    "flittermouse": ("a bat", ["bat"], ["vampire"]), "barnowl": ("an owl", ["owl"], ["bird"]), "ant": ("an ant", ["ant", "termite"], ["insect", "beetle", "spider"]),
    "deathstalker": ("a scorpion", ["scorpion"], ["crab", "lobster"]), "olm": ("an olm or salamander", ["olm", "salamander", "newt", "axolotl"], ["lizard", "tadpole", "amphibian"]),
    "sidewinder": ("a horned snake", ["snake", "viper", "rattlesnake", "cobra", "serpent"], ["worm", "eel", "dragon"]),
    "tumbleweed": ("a tumbleweed", ["tumbleweed"], ["bush", "bramble", "nest", "twigs", "branches"]), "stag": ("a stag", ["stag", "deer", "elk", "moose", "reindeer"], ["antler"]),
    # ---- four more for the forests and caves, written 2026-12-24 before any judge saw them
    "treefrog": ("a tree frog", ["frog"], ["toad", "amphibian"]), "gecko": ("a gecko", ["gecko"], ["lizard", "salamander", "newt"]),
    "sugarglider": ("a sugar glider", ["sugar glider", "flying squirrel"], ["squirrel", "glider", "possum", "bat"]),
    "harvestman": ("a harvestman", ["harvestman", "daddy long", "spider"], ["insect", "mosquito", "crab"]),
    "crocodile": ("a crocodile", ["crocodile", "alligator", "caiman", "gharial"], ["lizard", "monitor"]), "koi": ("a koi", ["koi", "goldfish", "betta", "carp"], ["fish"]),
    "crayfish": ("a crayfish", ["crayfish", "crawfish", "lobster"], ["shrimp", "prawn", "scorpion", "crab"]),
    "weaverbird": ("a weaver bird towing its nest", ["weaver", "bird", "finch", "sparrow"], ["owl", "bat", "insect"]),
    "fanworm": ("a feather duster worm", ["fan worm", "tube worm", "feather duster", "christmas tree worm", "tubeworm", "sabellid"], ["anemone", "hydra", "polyp", "worm"]),
    "platypus": ("a platypus", ["platypus"], ["beaver", "otter", "duck"]), "sawfish": ("a sawfish", ["sawfish", "saw shark", "sawshark"], ["shark", "ray", "swordfish", "guitarfish"]),
    "waterstrider": ("a water strider", ["water strider", "pond skater", "water skipper", "water skater", "strider"], ["mosquito", "crane fly", "insect", "spider"]),
    "peacockspider": ("a peacock spider", ["peacock spider", "jumping spider", "spider"], ["crab", "peacock", "insect"]),
    "jerboa": ("a jerboa", ["jerboa", "kangaroo rat", "kangaroo mouse"], ["mouse", "rat", "rodent", "hare", "rabbit", "kangaroo"]), "frilledlizard": ("a frilled lizard", ["frilled", "frill-neck", "lizard"], ["dragon", "dinosaur"]),
    "whipspider": ("a whip spider", ["whip spider", "amblypyg", "tailless whip", "spider"], ["scorpion", "insect", "crab"]), "toucan": ("a toucan", ["toucan", "hornbill"], ["bird"]),
    "wisp": N, "wolf": ("a wolf", ["wolf", "dog"], []),
    # ---- colonies (blind.py --colonies), written 2026-12-22 before any judge saw them
    "colony:atlas_beetle": ("an atlas beetle", ["beetle"], ["insect", "bug", "scorpion"]),
    "colony:horseshoe_crab": ("a horseshoe crab", ["horseshoe crab"], ["trilobite", "stingray", "ray"]),
    "colony:nautilus": ("a nautilus", ["nautilus", "ammonite"], ["snail", "shell", "squid"]),
    "colony:whale": ("a whale", ["whale"], ["dolphin", "fish"]),
    "colony:sailfish": ("a sailfish", ["sailfish", "marlin", "swordfish"], ["fish"]),
    "colony:luna_moth": ("a luna moth", ["moth"], ["butterfly"]),
    "colony:mantis_shrimp": ("a mantis shrimp", ["mantis shrimp"], ["shrimp", "lobster", "prawn", "crayfish"]),
}
