#!/usr/bin/env python3
"""
Spawn Matrix roster: every spawnable flora and fauna on the release bench.

The Spawn Matrix toy (Assets/_SO_Assets/Toys/Toy_SpawnMatrix.asset) is the one place a single
species can be released into a cell on demand, which is how a life form is inspected on its own
in the Barren cell (Cell Selector > Barren, then Spawn Matrix). Before this script its rows were
the original Lifeforms set plus whatever a species generator appended (Borromean, Mandelbulb), so
everything the Swarm cell grew - the swarms, the seven substrate species, the builders, the threat
flora, the Swarm Borromean bands - and eight generic 4-element flora sets were unreachable.

This script owns the rows it lists below and nothing else: a row is replaced in place if it is
already there and appended to the end of its kingdom otherwise, so rows owned by other generators
(author_borromean_flora_assets.py, author_mandelbulb_flora_assets.py) keep their content and
order. Configs are resolved by PATH and read for their guid, so a renamed or deleted asset fails
loudly here instead of leaving a dangling reference in the toy.

FAUNA ROWS NAME THEIR CONFIGS BY KEY (ElementKeys: each config's guid), not by reference, so the toy - which the
menu holds - loads no creature until its row is opened (Docs/ON_DEMAND_ASSETS.md). Tools/Build/on_demand.py writes
the handle each key is loaded through; this script runs it. Flora rows stay references (ElementConfigs).

A species may express fewer than four elements (most Swarm-cell species are one element each);
the toy's variant row shows one station per element the species actually has.

It also owns speciesDescriptions - one description per row, for EVERY row in the toy (its own and
the other generators') - and fails when a row has none.

    python3 Tools/Build/author_spawn_matrix_roster.py           # write
    python3 Tools/Build/author_spawn_matrix_roster.py --check   # exit 1 if the toy has drifted
"""
import argparse
import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "Tools" / "Build"))
import on_demand  # noqa: E402
SO = ROOT / "Assets/_SO_Assets"
TOY = SO / "Toys/Toy_SpawnMatrix.asset"

ELEMENTS = ("Charge", "Mass", "Space", "Time")


def lifeform_set(name):
    return [f"Lifeforms/{name} Flora {e}.asset" for e in ELEMENTS]


# ── Bench-only swarm configs ─────────────────────────────────────────────────────────────────
# The Swarm cell ships the SORT model only (round 7 repointed / deleted the configs of the other
# three sim models), but SWARM_FAUNA.md §14 keeps the FIELD, GRID and EVOFATE prefabs in the tree
# for the bench. Nothing pointed a FaunaConfigurationSO at them, so they were unreachable. These
# configs exist only for the Spawn Matrix: one per element per model, in their own folder so the
# Swarm-cell and Lifeforms generators never see them. Cloned from the shipped Sort config.
BENCH_DIR = "Swarm Fauna/Bench"
SWARM_DONOR = "Cell Configs/Swarm Cell/Swarm Inner Mass Swarm Fauna Config Data.asset"
SWARM_PREFAB_FILEID = "4174204561870355101"
# model: (prefab guid, band inner, band outer) - bands are each model's last shipped band.
SWARM_MODELS = {
    "Field": ("d38acaa5904e7a000730e2d5ad289ffc", 610, 740),
    "Grid": ("fdf92e28cdd61e8c14732eb0bc7c549d", 430, 560),
    "EvoFate": ("a6815be88f6a14d8e8197168459d2680", 970, 1120),
}
SORT_PREFAB = "dba51f6ae2c167ee689fa855305270f7"
ELEMENT_VALUES = {"Charge": 1, "Mass": 2, "Space": 3, "Time": 4}


def bench_guid(name):
    return hashlib.md5(f"spawn-matrix-bench:{name}".encode()).hexdigest()


def bench_name(model, element):
    return f"Bench Swarm {model} {element} Fauna Config Data"


def bench_configs():
    """{relative path: (asset text, guid)} for every bench-only swarm config."""
    donor = (SO / SWARM_DONOR).read_text()
    out = {}
    plan = [(m, e, *SWARM_MODELS[m]) for m in SWARM_MODELS for e in ELEMENTS]
    # The shipped Sort swarm has Charge, Mass and Space; its Time element (the dragonfly) is
    # bench-only, in the shipped middle band.
    plan.append(("Sort", "Time", SORT_PREFAB, 690, 840))
    for model, element, prefab, inner, outer in plan:
        name = bench_name(model, element)
        text = donor
        for pattern, repl in (
            (r"^  m_Name: .*$", f"  m_Name: {name}"),
            (r"^  FaunaPrefab: .*$",
             f"  FaunaPrefab: {{fileID: {SWARM_PREFAB_FILEID}, guid: {prefab}, type: 3}}"),
            (r"^  BandInnerRadius: .*$", f"  BandInnerRadius: {inner}"),
            (r"^  BandOuterRadius: .*$", f"  BandOuterRadius: {outer}"),
            (r"^  Element: .*$", f"  Element: {ELEMENT_VALUES[element]}"),
        ):
            text, n = re.subn(pattern, repl, text, count=1, flags=re.M)
            if n != 1:
                sys.exit(f"author_spawn_matrix_roster: donor swarm config lacks '{pattern}'")
        out[f"{BENCH_DIR}/{name}.asset"] = (text, bench_guid(name))
    return out


ASSET_META = """fileFormatVersion: 2
guid: {guid}
NativeFormatImporter:
  externalObjects: {{}}
  mainObjectFileID: 11400000
  userData: 
  assetBundleName: 
  assetBundleVariant: 
"""

FOLDER_META = """fileFormatVersion: 2
guid: {guid}
folderAsset: yes
DefaultImporter:
  externalObjects: {{}}
  userData: 
  assetBundleName: 
  assetBundleVariant: 
"""


def bench_set(model):
    return [f"{BENCH_DIR}/{bench_name(model, e)}.asset" for e in ELEMENTS]


# (row name, [config paths relative to Assets/_SO_Assets]) in display order.
FAUNA = [
    ("Piranha", ["Cell Configs/Astro League Cell/Astro League Piranha Fauna Config Data.asset"]),
    ("Swarm", [
        "Cell Configs/Swarm Cell/Swarm Middle Charge Swarm Fauna Config Data.asset",
        "Cell Configs/Swarm Cell/Swarm Inner Mass Swarm Fauna Config Data.asset",
        "Cell Configs/Swarm Cell/Swarm Outer Space Swarm Fauna Config Data.asset",
        f"{BENCH_DIR}/{bench_name('Sort', 'Time')}.asset",
    ]),
    ("Swarm Field", bench_set("Field")),
    ("Swarm Grid", bench_set("Grid")),
    ("Swarm EvoFate", bench_set("EvoFate")),
    ("Pack Hunter", ["Substrate Fauna/Substrate Pack Hunter Fauna Config Data.asset"]),
    ("Locust", ["Substrate Fauna/Substrate Locust Fauna Config Data.asset"]),
    ("Lurker", ["Substrate Fauna/Substrate Lurker Fauna Config Data.asset"]),
    ("Stampede", ["Substrate Fauna/Substrate Stampede Fauna Config Data.asset"]),
    ("Mobber", ["Substrate Fauna/Substrate Mobber Fauna Config Data.asset"]),
    ("Leech", ["Substrate Fauna/Substrate Leech Fauna Config Data.asset"]),
    ("Leviathan", ["Substrate Fauna/Substrate Leviathan Fauna Config Data.asset"]),
    ("Shoal", ["Substrate Fauna/Substrate Shoal Fauna Config Data.asset"]),
    ("Harrier", ["Substrate Fauna/Substrate Harrier Fauna Config Data.asset"]),
    ("Fortress Builders", ["Cell Configs/Swarm Cell/Swarm Fortress Builder Fauna Config Data.asset"]),
    ("Thief Nest", ["Cell Configs/Swarm Cell/Swarm Thief Nest Builder Fauna Config Data.asset"]),
    ("Wearer Builders", ["Cell Configs/Swarm Cell/Swarm Wearer Builder Fauna Config Data.asset"]),
    # every remaining fauna prefab a config spawns (2026-12-13, Garrett: "all flora and fauna in the game should be
    # spawnable in the spawn toy"): the siege, Tandava's two swarms, the NCA lizard and the shapeshifters
    ("Siege", ["Substrate Fauna/Substrate Siege Fauna Config Data.asset"]),
    ("Tandava Swarm", ["Cell Configs/Tandava Cell/Tandava Swarm Fauna Config Data.asset"]),
    ("Severing Swarm", ["Cell Configs/Tandava Severing Cell/Tandava Severing Swarm Fauna Config Data.asset"]),
    ("NCA Lizard", ["NCA Creatures/Swarm Middle NcaLizard Fauna Config Data.asset"]),
    ("Shapeshifter", [f"Lifeforms/Shapeshifter Fauna {e}.asset" for e in ELEMENTS]),
    ("Kaiju", ["Lifeforms/Shapeshifter Kaiju Fauna.asset"]),
    # colonies born as one named giant (author_shapeshifter_cell.py NAMED): the living subjects of the fauna cells
    *[(giant, [f"Lifeforms/{giant} Fauna.asset"]) for giant in ("Great Volvox", "Luna Moth", "Siphonophore Giant", "Kraken Kaiju")],
    # the pollinator (Docs/ECOSYSTEM.md 66): released without a hive a bee pollinates wherever it is; a hive raises its own
    ("Bee", [f"Lifeforms/Bee Fauna {e}.asset" for e in ELEMENTS]),
    # the first GROWN creature (Tools/Build/fauna_kit/unity_port.py ray; Docs/Studios/FAUNA_LAB.md round 7)
    ("Ray", [f"Lifeforms/Ray Fauna {e}.asset" for e in ELEMENTS]),
    ("Plume", [f"Lifeforms/Plume Fauna {e}.asset" for e in ELEMENTS]),
    ("Lantern", [f"Lifeforms/Lantern Fauna {e}.asset" for e in ELEMENTS]),
    ("Ammon", [f"Lifeforms/Ammon Fauna {e}.asset" for e in ELEMENTS]),
    ("Nettle", [f"Lifeforms/Nettle Fauna {e}.asset" for e in ELEMENTS]),
    ("Spanish Dancer", [f"Lifeforms/SpanishDancer Fauna {e}.asset" for e in ELEMENTS]),
    # the creatures of the Moth Court, Kraken and Urchins cells (2026-12-24)
    *[(n, [f"Lifeforms/{n} Fauna {e}.asset" for e in ELEMENTS]) for n in ("Silkmoth", "Octopus", "Diadem")],
    # the dunes, forests and caves (2026-12-24): each element is its own body
    *[(n, [f"Lifeforms/{n} Fauna {e}.asset" for e in ELEMENTS]) for n in ("Flittermouse", "BarnOwl", "Ant", "Olm", "Stag", "Sidewinder", "Tumbleweed", "Deathstalker")],
    *[(n, [f"Lifeforms/{n} Fauna {e}.asset" for e in ELEMENTS]) for n in ("TreeFrog", "Gecko", "SugarGlider", "Harvestman", "Jerboa", "FrilledLizard", "WhipSpider", "Toucan", "PeacockSpider", "Hummingbird", "Hornet", "Turtle", "Crocodile", "Crayfish", "Koi", "WeaverBird", "FanWorm", "Platypus", "WaterStrider", "Sawfish", "StarMole", "LeafInsect", "Armadillo", "Penguin", "Walrus", "Narwhal", "Seahorse", "Anglerfish", "Hammerhead", "Squid", "Axolotl", "Eurypterid", "Mola", "Crab", "Rhamphorhynchus", "Tardigrade", "Horsefly", "Cuttlefish", "Isopod", "Porcupine", "FeatherStar", "Moloch", "SeaSpider", "Centipede", "Trilobite", "StagBeetle", "Anomalocaris", "Plesiosaur", "Draco", "Glaucus", "HorseshoeCrab", "Ladybird", "CaveFish", "Gull", "Egret", "Puffin", "Mayfly", "Wolf", "Gazelle", "Pike", "Daphne", "Dumbo", "Lion", "Pelican", "Hare", "Scallop", "Owl", "Giraffe", "Raccoon", "Beaver", "Rhino", "Anteater", "Osprey", "Dart", "Arrow", "Stooper", "Hopper", "Hydra", "Tiger", "Ram", "Hippo", "Sloth", "Bear", "Skua", "Waxwing", "Starling", "Siphon", "Minnow", "Camel", "Badger", "Warthog", "Squirrel", "Moose", "Orca", "Skunk", "Seal", "Bison", "Panda", "Spoonbill", "Zebra", "Leopard", "Salamander", "Koala", "Swan", "Cinder", "Comet", "Hobby", "Otter", "Lemur", "Kingfisher", "Macaw", "WhaleShark", "Chameleon", "Manatee", "Vulture", "SeaDragon", "MantisShrimp", "AntLion", "MuskOx", "Kitten", "Mouse", "Moth", "Kestrel", "Mote", "Midge", "Fox", "Monitor", "Angelfish", "Paramecium", "Rotifer", "VelvetWorm", "Hedgehog", "Kangaroo", "Ostrich", "Earwig", "Weevil", "Longhorn", "Silverfish", "StickInsect", "MoleCricket", "Polliwog", "Backswimmer", "Scutiger", "Siskin", "Wasp", "Trapdoor", "DesertLocust", "Duskbat", "Solifuge", "Chelifer", "Flounder", "Sturgeon", "Triops", "Guitarfish", "Cockroach", "Tarsier", "Archaeopteryx", "Diplocaulus", "Dobsonfly", "Opabinia", "Hallucigenia", "Marrella", "Goose", "Cordylus", "Gharial", "Catfish", "Kabuto", "Lyrebird", "Stegosaur", "Dungbeetle", "Ichthyosaur", "Wobbegong", "Waterscorpion", "Mosasaur", "Cephalaspis", "Gulper", "Orthocone", "Cowfish", "Shieldbug", "SeaAngel", "Microraptor", "SlipperLobster", "Tully", "Paddlefish", "Remora", "StalkEyedFly", "ViolinBeetle", "Bocydium", "Spoonwing", "MoonMoth", "Nightjar", "HornWeaver", "Walliserops", "Gurnard", "Pipa", "Harlequin", "VampireSquid", "Fulgora", "Quetzal", "Cassida", "Colugo", "Matamata", "Snakefly", "CombJelly", "SpiderCrab", "Ichneumon", "FlyingFrog", "GiraffeWeevil", "BigfinSquid", "BlanketOctopus", "SpinyLobster", "YetiCrab", "Echidna", "OrchidMantis", "Arthropleura", "Sharovipteryx", "Bothriolepis", "EagleRay", "Bipalium", "Sunbittern", "CoconutCrab", "WaterBug", "Leatherback", "Deinopis", "Pteridophora", "Shoebill", "SwordBill", "LaceBug", "AngelShark", "Owlfly", "BoxJelly", "Porpita", "Haliclystus", "Aurelia", "SandDollar", "Phyllosoma", "Tipula", "Vinegaroon", "Uroplatus", "Fregata", "Puffer", "Dunkleosteus", "Oarfish", "Chlamyphorus", "Cetorhinus", "Mudskipper", "Sagittarius", "Pagurus", "Caddis", "Apteryx", "Weta", "Orycteropus", "Aphrodita", "Buceros", "Mitsukurina", "Macroglossum", "Opisthocomus", "Thylacinus", "Lybia", "Pegasus", "Mantispa", "Bathypterois", "Chimaera", "Watusi", "Tanystropheus", "Therizinosaurus", "Jacana", "Odontomachus", "Drongo", "Kudu", "Eunice", "Murex", "Theraphosa", "Chalcosoma", "Myrmecocystus", "Olindias", "Heterocentrotus", "Oryx", "Parthenope", "Wiwaxia", "Hymenocera", "Cheirotonus", "Styracosaurus", "Panorpa", "Tyrannosaurus", "Alopias", "Argusianus", "Physeter", "Nemichthys", "Myrmecobius", "Mammuthus", "Glyptodon", "Dickinsonia", "Cambroraster", "Heloderma", "Kerygmachela", "Carassius", "Pseudobiceros", "Leanchoilia", "Megaptera", "Perla", "Dimetrodon", "Stethacanthus", "Upupa", "Nyctosaurus", "Latimeria", "Parasaurolophus", "Gallus", "Zeus", "Basilisk", "Cacatua", "Helicoprion", "Longisquama", "Amargasaurus", "Tapejara", "Dynastes", "Chauliodus", "Physalia", "Clio", "Cestum", "Lampris", "Tomopteris", "Yi", "Babirusa", "Spinosaurus", "Casuarius", "Gerris", "Remipes", "Chlamydoselachus", "Megaloceros", "Polypterus", "Rupicola", "Ceratogaulus", "Alucita", "Duliticola", "Macrochelys", "Alectis", "Lophius", "Lepas", "Kentrosaurus", "Cucumaria", "Balistoides", "Deinocheirus", "Centrocercus", "Synthetoceras", "Gnathonemus", "Henodus", "Edestus", "Gerrothorax", "Cotylorhiza", "Cyanea", "Zanclus", "Caprella", "Apalone", "Betta", "Thunnus", "Hapalochlaena", "Amphiprion", "Dytiscus", "Nematistius", "Ceratophrys", "Anhinga", "Laphria", "Chelodina", "Triturus", "Calopteryx", "Actias", "Brachypelma", "Spirobranchus", "Balaena", "Caligo", "Musca", "Uca", "Tridacna", "Chiton", "Enhydra", "Myrmeleon", "Euprymna", "Solaster", "Acherontia", "Phrynosoma", "Symphysodon", "Chelmon", "Artemia", "Torpedo", "Scyliorhinus", "Macrotermes", "Argyroneta", "Colinus", "Lycosa", "Cymothoa", "Vipera", "Helostoma", "Cygnus", "Japonensis", "Helix", "Podiceps", "Tursiops", "Agapornis", "Giraffa", "Equus", "Amblyrhynchus", "Zalophus", "Aix", "Ceratotherium", "Bactrianus", "Phoenicopterus", "Diplodocus", "Smilodon", "Velociraptor", "Saiga", "Merops", "Delphinapterus", "Pachycephalosaurus", "Threskiornis", "Tapirus", "Dryocopus", "Micromys", "Ailurus", "Hylobates", "Litocranius", "Raphus", "Meleagris", "Dachshund", "Quetzalcoatlus", "Poodle", "Greyhound", "Geococcyx", "Antilope", "Llama", "Paradisaea", "Elasmotherium", "Carnotaurus", "Deinotherium", "Macrauchenia", "Corgi", "Corythosaurus", "Protoceratops", "Hydrochoerus", "Crocuta", "BullTerrier", "Dromedary", "Pug", "Porker", "Scottie", "Chrysocyon", "AfghanHound", "Connochaetes", "Bulldog", "Dilophosaurus", "Hammerkop", "Marabou", "Curlew", "Basset", "Numida", "RatKing", "Piranha", "Himantopus", "Allosaurus", "Capra", "Pulex", "Argyropelecus", "Gammarus", "Coryphaena", "Selene", "Oncorhynchus", "Chitala", "Xiphophorus", "Macrosiphum", "Umbonia", "Osteoglossum", "Gasterosteus", "Poecilia", "Ephemera", "Rhaphidophora", "Perca", "Tettigonia", "Abudefduf", "Anoplogaster", "Cheilinus", "Rynchops", "Recurvirostra", "Phorusrhacos", "Platybelodon", "Rhynchocyon", "Arsinoitherium", "Ouranosaurus", "Oviraptor", "Gorilla", "Okapia", "Chalicotherium", "Chromobotia", "Vanellus", "Nycticorax", "Equetus", "Ephippiorhynchus", "Hyaena", "Micrurus", "Leptinotarsa", "Rosalia", "Nephrops", "Goliathus", "Bombus", "Nicrophorus", "Pyrrhocoris", "Episyrphus", "Aglais", "Vanessa", "Zygaena", "Heliconius", "Trichius", "Cicindela", "Clytus", "Galathea", "Melolontha", "Anthocharis", "Porcellana", "Ocypus", "Polygonia", "Corixa", "Eretmochelys", "Portunus", "Misumena", "Pristiophorus", "Polyphylla", "Bombylius", "Platymeris", "Laticauda", "Alaus", "Graphosoma", "Leptoglossus", "Bitis", "Alpheus", "Latrodectus", "Argiope", "Salamandra", "Blaberus", "Dendrobates", "Eupoecila", "Automeris", "Histriophoca", "Saturnia", "Eresus", "Eurytides", "Astrochelys", "Diaethria", "Kallima", "Acromyrmex", "Xiphias", "Holstein", "Dalmatian", "Lynx", "Pinto", "Markhor", "Nasua", "Cardinalis", "Attacus", "Sphyraena", "Pandinus", "Prionotus", "Columba", "Carduelis", "Cyanocitta", "Troglodytes", "Melopsittacus", "Charadrius", "Taeniopygia", "Mellivora", "Alectoris", "Genetta", "Loxia", "Synchiropus", "Macrotis", "Ceratosaurus", "Cephalopterus", "Spatula", "Eublepharis", "Alytes", "Tiktaalik", "Baryonyx", "Psittacosaurus", "Lambeosaurus", "Einiosaurus", "Uintatherium", "Kelenken", "Pterodaustro", "Saddleback", "Giardia", "Cyclops", "Euglena", "Nauplius", "Trochophore", "Gypaetus", "Heteroconger", "Antennarius", "Bipes", "Heterocephalus", "Amphioctopus", "Sula", "Turdus", "Ectophylla", "Ciconia", "Pygoscelis", "Gymnothorax", "Sapajus", "Oryctolagus", "Hyla", "Athene", "Saguinus", "Corvus", "Elephas", "Macaca", "Pongo", "Thalarctos", "Galago", "Chrysolophus", "Mesocricetus", "Mustela", "Pagophilus", "Setonix", "Nycticebus", "Propithecus", "Callithrix", "Vombatus", "Theropithecus", "Lama", "Helarctos", "Harpia", "Nyctibius", "Daubentonia", "Otocolobus", "Alouatta", "Chinchilla", "Ateles", "Desmodus", "Caracal", "Tympanuchus", "Opistognathus", "Hyalinobatrachium", "Ptilonorhynchus", "Pogona", "Sphynx", "Syncerus", "Strix", "Chimpanzee", "Acinonyx", "Poephagus", "Rangifer", "Husky", "Asio", "Nymphicus", "Psychrolutes", "Symphalangus", "Cystophora", "Anarrhichthys", "Cyclopes", "Colobus", "Bubalus", "Zebu", "Tremarctos", "Rhinolophus", "Sharpei", "Hamadryas", "Papillon", "Schnauzer", "Larosterna", "Eudyptes", "Oreamnos", "Lycaon", "Trioceros", "Hydropotes", "Loddigesia", "Probosciger", "Jacobin", "Polishhen", "Procnias", "Ogcocephalus", "Neoclinus", "Morelia", "Cercopithecus", "Dacelo", "Keeshond", "Archosargus", "Frenchie", "Scottishfold", "Chihuahua", "Valais", "Doberman", "Nubian", "Bernese", "Tuxedo", "Boston", "Silenus", "Selenarctos", "Dutch", "Pulsatrix", "Pteronura", "Skye", "Vanner", "Potbelly", "Silkie", "Pacos", "Samoyed", "Beagle", "Southdown", "Rupicapra", "Otocyon", "Cavalier", "Vultur", "Taxidea", "Pecari", "Lagopus", "Potamochoerus", "Tamandua", "Alcelaphus", "Pygathrix", "Barbatus", "Bedlington", "Bordercollie", "Angoragoat", "Pekingese", "Borzoi", "Boergoat", "Brahma", "Suffolk", "Saluki", "Madoqua", "Damaliscus", "Acryllium", "Kobus", "Tetracerus", "Anodorhynchus", "Antilocapra", "Capreolus", "Parus", "Leontopithecus", "Spheniscus", "Pyrrhula", "Suricata", "Diana", "Melursus", "Antarcticus", "Cirrhata", "Aegithalos", "Panurus", "Lophophanes", "Pithecophaga", "Nyala", "Eolophus", "Boselaphus", "Cyanistes", "RoughCollie", "Aepyceros", "Haliaeetus", "Papua", "Saxicola", "Ararauna", "Mainecoon", "Histrionicus", "Elanoides", "Xema", "Arenaria", "Phaethon", "Terathopius", "Milvus", "Tichodroma", "Plectrophenax", "Agelaius", "Trigonoceps", "Gypohierax", "Tadorna", "Caracara", "Oenanthe", "Dendrocopos", "Setophaga", "Leucogaster", "Bucephala", "Chlidonias", "Pluvianus", "Chordeiles", "Chrysaetos", "Tyrannus", "Abdimii", "Mimus", "Senator", "Ceryle", "Tachymarptis", "Morus", "Balearica", "Macrodipteryx", "Hydrophasianus", "Terpsiphone", "Aglaiocercus", "Vidua", "Oceanites", "Semioptera", "Enicurus", "Urocissa", "Xanthocephalus", "Colaptes", "Florisuga", "Willet", "Cornix", "Ocreatus", "Uropsalis", "Cepphus", "Nymphalis", "Danaus", "Morpho", "Sarcoramphus", "Hyalophora", "Hyles", "Chrysiridia", "Hemaris", "Greta", "Pterophorus", "Pieris", "Gonepteryx", "Ourapteryx", "Gaurus", "Obscurus", "Racka", "Addax", "Malinois", "Fantail", "Rottweiler", "Nyctea", "Shiba", "Hereford", "Lionhead", "Zoea", "Didinium", "Noctiluca", "Highland", "Asinus", "Crane", "Stingray", "Starfish", "Elephant", "Triceratops", "Ankylosaur", "Cicada", "Lacewing", "Swallow", "Flyingfish", "Pterosaur", "Albatross", "Grasshopper", "Mantid", "Peafowl", "Fennec", "Cobra", "Scarab", "Firefish", "Manis", "Gorgon", "BoneSnake", "Phage", "Vorticella", "Tripos", "Krill", "Samara", "Umbrel", "Butterfly", "Marlin", "Firefly", "Eel")],
    # the untested-lifeforms batch (2026-12-09): twelve lab creatures taken to Unity with their own four forms
    ("Rootvole", [f"Lifeforms/Rootvole Fauna {e}.asset" for e in ELEMENTS]),
    ("Glasscud", [f"Lifeforms/Glasscud Fauna {e}.asset" for e in ELEMENTS]),
    ("Plowsnout", [f"Lifeforms/Plowsnout Fauna {e}.asset" for e in ELEMENTS]),
    ("Wisp", [f"Lifeforms/Wisp Fauna {e}.asset" for e in ELEMENTS]),
    ("Whale", [f"Lifeforms/Whale Fauna {e}.asset" for e in ELEMENTS]),
    ("Spore", [f"Lifeforms/Spore Fauna {e}.asset" for e in ELEMENTS]),
    ("Weaver", [f"Lifeforms/Weaver Fauna {e}.asset" for e in ELEMENTS]),
    ("Salp", [f"Lifeforms/Salp Fauna {e}.asset" for e in ELEMENTS]),
    ("Beetle", [f"Lifeforms/Beetle Fauna {e}.asset" for e in ELEMENTS]),
    ("Heron", [f"Lifeforms/Heron Fauna {e}.asset" for e in ELEMENTS]),
    ("Copepod", [f"Lifeforms/Copepod Fauna {e}.asset" for e in ELEMENTS]),
    ("Tern", [f"Lifeforms/Tern Fauna {e}.asset" for e in ELEMENTS]),
    # the murmuration bodies and flocks (Tools/Build/author_murmuration_cell.py, 2026-12-13): approved lab flock rules
    ("Swift", [f"Lifeforms/Swift Fauna {e}.asset" for e in ELEMENTS]),
    ("Dragonfly", [f"Lifeforms/Dragonfly Fauna {e}.asset" for e in ELEMENTS]),
    *[(flock, [f"Cell Configs/Murmurations Cell/Murmuration {flock} Fauna {e} Config Data.asset" for e in ELEMENTS])
      for flock in ("Spindle Swifts", "Kite Tail", "Hourglass Swarm", "Flashburst")],
]

FLORA = [
    *[(n, lifeform_set(n)) for n in
      ("Arbor", "Coral", "Frond", "Lantern", "Reed", "Rosette", "Spire", "Tendril")],
    # the alpine twelve (Tools/Build/author_alpine_flora_assets.py, 2026-12-09): untested, also in the Untested Lifeforms cell
    *[(n, lifeform_set(n)) for n in
      ("MossCampion", "Saxifrage", "Llareta", "Haircap", "StarMoss", "PixieCup", "MapLichen", "BeardLichen",
       "ReindeerLichen", "RockJasmine", "RockTripe", "GlacierMouse")],
    # the lab flora Garrett approved from the triage page (Tools/Build/author_lab_flora_assets.py, 2026-12-13):
    # untested, also in the Untested Lifeforms cell
    *[(n, lifeform_set(n)) for n in ("GiantKelp", "VeilLantern")],
    # plants grown from the drawn cells (Tools/Build/author_drawn_flora_assets.py, 2026-12-23), each also in the
    # cell it is the subject of
    *[(n, lifeform_set(n)) for n in ("Peacock", "Thistledown", "Anemone", "Quill", "Fiddlehead", "Snowflake",
                                             "Lotus", "Conifer", "Radiolarian", "Diatom", "Navicula", "Frogspawn")],
    # the glowing fungi (Tools/Build/author_figure_flora_assets.py, 2026-12-24), each also in the cells they are the subject of
    *[(n, lifeform_set(n)) for n in ("LanternCap", "GreatCap", "LatticeCage", "Morel", "Trumpet", "DevilsFingers", "Pagoda",
                                     "GhostBells", "ShelfStair", "Earthstar")],
    # the small of two cells (Tools/Build/bloom_figures.py, 2026-12-24), each also in its cell
    *[(n, lifeform_set(n)) for n in ("Rose", "BrainCoral")],
    # the subjects of four cells (Tools/Build/subject_figures.py, 2026-12-24)
    *[(n, lifeform_set(n)) for n in ("VenusBasket", "TwinHelix", "Aurora", "SeaFan")],
    # the Swarm cell grows no Mass forest since the element law armoured Mass (Docs/ECOSYSTEM.md 65.7: its whale band
    # grazes Time), so the cell's row is its Space and Time forks; the canonical Borromean row still offers Mass
    ("Swarm Borromean", [
        "Cell Configs/Swarm Cell/Swarm Outer Borromean Flora Space Config Data.asset",
        "Cell Configs/Swarm Cell/Swarm Middle Borromean Flora Time Config Data.asset",
    ]),
    ("Gyroid Topiary", ["Cell Configs/Hesperides Cell/Hesperides Gyroid Topiary Config Data.asset"]),
    ("SchwarzP Topiary", ["Cell Configs/Hesperides Cell/Hesperides SchwarzP Topiary Config Data.asset"]),
    ("Physarum", ["Threat Flora/Swarm Physarum Flora Space Config Data.asset"]),
    ("Snap Trap", ["Threat Flora/Swarm Snap Trap Flora Time Config Data.asset"]),
    # a flora slot that raises fauna: the hive is the plant, its bees its members (author_bee_assets.py)
    ("Bee Hive", lifeform_set("Bee Hive")),
    # the breathing crystal (Tools/Build/author_breathing_crystal_assets.py; Docs/ECOSYSTEM.md 37.15): one whole
    # crystal a spawn, played from a baked table - untested in the editor, also in the Breathing Crystals cell
    ("Breathing Crystal", lifeform_set("Breathing Crystal")),
]

# ── Species descriptions ───────────────────────────────────────────────────────
# Shown in the Toy Box while a species (or one of its element stations) is picked. EVERY row in the
# toy needs one, including the rows other generators own (Borromean, the Mandelbulb family), and
# --check fails on a row without one: an undescribed species is one a player cannot tell apart from
# its neighbours. Each says what distinguishes it and, where it matters in the Barren cell, what it
# eats - Barren starts with no food, so a lone grazer or predator there starves on its clock.
DESCRIPTIONS = {
    # Fauna
    "Tadpole": "A small flock of tiny fish that hunt the densest mass, eat any team's trail and breed "
               "a new tadpole every 20 bites. Starves in about 90s without trail.",
    "Brittlestar": "A slow starfish with swaying, dangling arms that grazes loose mass. Easy prey for "
                   "sharks; shoot its arms or joust it for its crystal. Starves in 30s without mass or trail.",
    "Shark": "An armoured hunter that ignores prisms and stalks other creatures in bursts, snapping its "
             "jaws. Drops a big crystal. Eats only grazers: release brittlestars or quadfish first.",
    "QuadFish": "A bending fish body with four stroking fin prisms. Schools and grazes mass for a quick, "
                "mid-size crystal. Starves in 30s without mass or trail.",
    "Clawfish": "A hollow, open-mouthed horn with two tail flukes; its heart sits just inside the mouth. "
                "Grazes mass. Starves in 30s without mass or trail.",
    "Worm Colony": "A segmented giant worm that hunts mass and lunges at ships with fanged jaws. Cut it "
                   "in two and you get two worms; every segment drops a crystal. Sheds segments when starved.",
    "Piranha": "A fast pack of eight tiny, always-hungry fish that eat any team's trail and pull toward "
               "the middle of the cell. Charge crystals. Starves in 40s without trail.",
    "Swarm": "The SORT swarm: about 240 tadpoles that sort themselves into one animal per element "
             "(Charge pufferfish, Mass whale, Space jellyfish, Time dragonfly). Kill its main element "
             "and it molts into another. Eats flora only.",
    "Swarm Field": "The FIELD swarm model: designed attractor fields where every tadpole owns a slot, "
                   "so the animal reads crisp and exact. Smaller bodies than the Sort swarm. Eats flora only.",
    "Swarm Grid": "The GRID swarm model: each tadpole reads only the morphogen at its own position, so "
                  "the animal is looser and more organic than Field. Smaller bodies than Sort. Eats flora only.",
    "Swarm EvoFate": "The EVOFATE swarm model: a learned network moves every tadpole, with a light pull "
                     "toward its chosen place. The most alive texture and the most expensive. Eats flora only.",
    "Pack Hunter": "Six long hunters that ring your ship, close in and strike together, then tire for 3s. "
                   "They also hunt locusts by scent. Time crystals.",
    "Locust": "Lone, bobbing grazers that flip into a fast biting swarm when crowded and hungry, and "
              "breed from the plants they eat. Space crystals. Needs flora.",
    "Lurker": "Looks like a plant's crystal. It creeps toward you while you look away, freezes when you "
              "look, then gapes and snaps. Best among flora, which it mimics and eats.",
    "Stampede": "Grazing herds where every fourth animal is a bull that lowers its head and charges a "
                "nearby ship. Mass crystals. Needs flora.",
    "Mobber": "Roosting birds that mob a slow ship or one near their roost: they circle, dive and peck "
              "to drain you. Time crystals.",
    "Leech": "Drifting puddles that pounce on a ship within 140u, latch on and slowly drain it. Turn "
             "hard to fling them off. Charge crystals. Needs flora.",
    "Leviathan": "A shoal of grazers that assembles into a 120u manta when fed, opens its jaws and "
                 "surges into a ship ahead of it. Space crystals. Falls apart unfed: needs flora.",
    "Shoal": "120 small fish that school as the lab's evolved herd: tight, aligned schools that swerve "
             "round a hunter or a ship. Harmless; ram them. Time crystals. Needs flora.",
    "Harrier": "8 sprinters that hunt the shoal as a pack. A hunter streaks out when it bursts and can burn "
               "only after 0.4 s of it. Charge crystals. Spawn with a Shoal or it scavenges flora.",
    "Fortress Builders": "48 workers that steal loose prisms and your trail to wall in their nest. A cut "
                         "wall knits shut and defenders sting. Mass crystals. Fly a trail to feed them.",
    "Thief Nest": "Magpies that nest on a plant, tail your ship, snatch your fresh trail and fly it "
                  "home to a visible hoard. Space crystals. Fly a trail near them.",
    "Wearer Builders": "Hearts that steal your trail and wear it as a body, fuse together, then rear "
                       "and lunge. Ram one to strip the prisms back. Fly a trail to feed them.",
    "Siege": "A cloud of 150 that stalks you, wraps you in a closing shell, glows, then all dive at once. "
             "Escape through the iris before it shuts. One crystal per member.",
    "Tandava Swarm": "Tandava's dancing swarm: the Sort swarm's body, scaled for the Tandava arena, that forms "
                     "its animal and strikes. Eats flora only.",
    "Severing Swarm": "Tandava's Severing fork: the dancing swarm that can be cut apart and re-forms. Eats "
                      "flora only.",
    "NCA Lizard": "A creature whose body is a grown neural network of voxels rather than prisms: it swims "
                  "with no animation and heals. Time. Eats flora.",
    "Shapeshifter": "A fauna that is always one body of the size ladder: it shifts form, loses a prism at a "
                    "time when starving and grows one when it eats, merging and splitting with its kin.",
    "Kaiju": "A shapeshifter colony longer than three cells: one-crystal members orbiting a little cell "
             "with its own omni crystal. It circles the cell, then leaves.",
    # Flora
    "Gyroid": "A colony of 30-prism tiles of a saddle-shaped minimal surface, budding a neighbour about "
              "every 30s into one endless lattice. Space grows needles.",
    "SchwarzP": "A colony of 36-prism tiles of the cubic tube-and-chamber surface, budding into a lattice "
                "of pipes. Space tiles are five times wider.",
    "Quasicrystal": "A colony of 110-strut stars of a lattice that never repeats, budding outward. Space "
                    "struts run long, Mass beams short.",
    "Breathing Crystal": "One whole crystal of about 2,800 struts on a lattice that never repeats. Its struts "
                         "glide between places in sets of five, three and two; each element arms one kind of closed cage.",
    "Branching": "A tree that grows toward the cell's crystal, forking two or three ways at up to 60 "
                 "degrees, with up to 5,000 leaves.",
    "Cacti": "An upright trunk throwing five to nine right-angle arms per node, slowly crusted with "
             "chunky pads.",
    "Pine": "A trunk that whorls ten to thirteen level boughs per node, tier on tier, then flushes all "
            "its needles at once.",
    "Nerve": "A long, gently forking fibre of small cubes, up to 300 deep, that buds a second nerve "
             "beside its first leaf.",
    "Mandelbulb": "Fractal foliage: twisting plate helices traced over a Mandelbulb. Charge is a bead "
                  "cage, Mass spiral bracts, Space a wire cage, Time an anemone. Takes minutes to grow out.",
    "Coral Bloom": "Long untwisted arcs that cross through a whole Mandelbulb shell: an open cage you "
                   "see the fractal through. Takes minutes to grow out.",
    "Watershed": "A Mandelbulb's ridge-and-gully net, each curve running from a saddle to a peak or a "
                 "pit, in rings that differ by element. Takes minutes to grow out.",
    "Apollonia": "Circles packed in circles (an Apollonian gasket) crowning a Mandelbulb's lobes and "
                 "spiralling into its crystal. Takes minutes to grow out.",
    "Arbor": "The canopy tree: one trunk forking to ten tips, flaring whorls of five leaves and a big "
             "crown, about 280u tall.",
    "Coral": "A low thicket of three stems forking to fourteen stubby tips, with no leaves at all.",
    "Frond": "A fern of four arching, drooping stems lined with paired leaflets the whole way along.",
    "Lantern": "A hanging bell: one stem ending in a single big blossom head cupped downward.",
    "Reed": "Five straight upright blades with a pair of leaves near the top, the grass at a pool's edge.",
    "Rosette": "A ground carpet: one short stalk with eight steeply cupped leaves at every node.",
    "Spire": "A tall thin mast whose small whorls corkscrew up to a huge crown.",
    "Tendril": "A climber: three wandering stems fork to eight and trail long dangles, the longest reach "
               "per prism of any plant.",
    "Swarm Borromean": "The Swarm cell's pastures: Borromean membranes in its grazer bands. Mass grows "
                       "in the inner band, Time in the middle (four pens), Space at the outer.",
    "Physarum": "A slime-mould grove at the rim: five beating hearts cable together, danger pulses run "
                "down the cables, and your wake repels it.",
    "Snap Trap": "Venus flytraps in three clumps at the rim. Their jaws turn toward your path, glow, "
                 "then snap shut on danger teeth.",
    "Bee Hive": "A comb of hexagonal cells and the bees it raises. The bees pollinate plants of every colour, which "
                "then grow faster, and sting opposing creatures near the hive, carrying their mass home: the comb is "
                "built from it, in the colours they brought. They eat no plants.",
    "Ray": "A glider grown from woven wire: two great vanes that beat in a slow wave, two lobes curled round its "
           "crystal, a long whip with a sting. It grazes mass as it passes. Ride it with a Jewel Wasp: it eats "
           "whatever comes within its lobes.",
    "Plume": "A feather star grown from woven wire: ten feathered arms round a cup, every one ending in a sting. It "
             "eats on every side through its plumes and whips all ten arms at a vessel. Each element is its own "
             "body.",
    "Great Volvox": "Six living globes, each a wall of small cells round its young, that dance round the core. Untested.",
    "Luna Moth": "A giant moth of many one-crystal bodies that circles outside the cell. Untested.",
    "Siphonophore Giant": "A long chain of swimming bells and feeding threads that circles outside the cell. Untested.",
    "Kraken Kaiju": "The great squid, the largest of the colonies, that circles outside the cell. Untested.",
    "Silkmoth": "A soft broad-winged moth with feathered feelers. Untested: each element is its own body.",
    "Crocodile": "A long toothed snout, a back of broad plates and more tail than anything else. It is in no hurry.",
    "Crayfish": "Two great pincers with a jointed body behind them, long feelers, and a fan it can snap to be gone.",
    "Koi": "A smooth fish in long silk, with patches of colour down its back. It turns slowly and is meant to be seen from above.",
    "WeaverBird": "A small stout bird towing the nest it is still weaving. It will show it to anyone.",
    "FanWorm": "A wheel of feathers round the crystal and a ringed tube behind. It opens slowly and shuts all at once.",
    "Platypus": "A wide flat bill, four webbed paddles and a tail like a plate. It hunts with its eyes shut.",
    "WaterStrider": "A sliver of a body on four enormous thin oars, a ring spreading under each foot.",
    "Sawfish": "A flat blade of a snout with teeth down both sides, wide fins, and a shark's tail behind them.",
    "StarMole": "Two great digging hands and a star of fat rays where its nose should be. It has no use for light.",
    "LeafInsect": "A leaf that walks, with smaller leaves on its limbs. It rocks as it goes, in case you were watching.",
    "Armadillo": "Two stiff shields joined by a row of sliding bands, tall ears and a ringed tail. It has thought about being hit.",
    "Penguin": "A smooth bullet with a short beak and two hard flippers. It looks like nothing much until it moves.",
    "Walrus": "Two long tusks under a brush of whiskers, and a great deal of walrus behind them.",
    "Narwhal": "A long woven whale with one spiral tusk held level ahead of it like a lance.",
    "Seahorse": "Two ringed riders joined at the crystal, each with a long snout and a tail wound up like a spring.",
    "Anglerfish": "Mostly mouth, with a ring of fangs and two lamps held out in front on stalks. The light is not for you.",
    "Hammerhead": "A long hunter behind a wide flat hammer. It sweeps the bar from side to side before it commits.",
    "Squid": "An arrowhead that flies backwards, arms bunched behind it and two long clubs trailing on threads.",
    "Axolotl": "A broad flat face between two ferny crowns, four small paddles and a tail like a leaf. Nothing worries it.",
    "Eurypterid": "An old sea hunter in plated armour, with two swimming oars, two pincers and a spike for a tail.",
    "Mola": "A great round disc of a fish that forgot to have a tail. It rows along on two tall fins and is in no hurry.",
    "Crab": "A wide plated shell, a fan of thin striding limbs and two heavy claws held out in front.",
    "Rhamphorhynchus": "A long-tailed glider on two scalloped sails, with a kite at the end of its tail to steer by.",
    "Tardigrade": "A plump barrel of soft plates on eight stubby limbs, each with its own little claws. It has survived worse.",
    "Horsefly": "Nearly all lens, on a stout blunt pod with two clear wings held flat. It sits perfectly still, and then it is somewhere else.",
    "Cuttlefish": "A soft oval with a frill that never stops, and a face made of arms. It is deciding what to look like.",
    "Isopod": "A row of plates that walks. Touch it and it is a ball. Leave it alone and it is a row of plates that walks.",
    "FeatherStar": "Ten plumes on a knot, rowing by turns. It let go of its stalk a very long time ago.",
    "Moloch": "A small slow lizard that is thorns all the way. It has never needed to hurry.",
    "SeaSpider": "Eight stilts and almost nobody. It crosses the deep on its knees.",
    "Centipede": "One long rope of limbs and two hooks. The wave runs down it and never seems to reach the end.",
    "Trilobite": "Three lobes, a crescent and a great many ribs. It was here first.",
    "StagBeetle": "A small knight carrying its own antlers. It has only ever fought other small knights.",
    "Anomalocaris": "The first great hunter, all flaps and two barbed arms. Nothing before it had needed to be afraid.",
    "Plesiosaur": "A very long neck with four wings behind it. The front of it arrives well before the rest.",
    "Draco": "A small lizard that opens its ribs and flies. Closed, nobody looks twice. It counts on that.",
    "Glaucus": "A dragon the length of a thumb, all fans. It eats things that sting and keeps the sting.",
    "HorseshoeCrab": "A helmet, a hinge and a spike. It has not changed its mind in four hundred million years.",
    "Cicada": "A blunt singer with clear wings laid back over its body. The whole evening is its one long note.",
    "Lacewing": "Four long veined wings on almost nothing at all. It drifts more than it flies.",
    "Swallow": "Swept wings and a forked tail with two long streamers. It turns where nothing else would try.",
    "Flyingfish": "A dart of a fish that spreads two great ribbed fans and glides. It is never quite in one world or the other.",
    "Pterosaur": "A spear of a beak, a crest, and wings each held out by a single finger. The oldest shadow in the sky.",
    "Albatross": "A stout body between two endless narrow wings. It can go a week without beating them.",
    "Grasshopper": "Narrow wings before, pleated fans behind, and two levers folded to spring. It eats, it listens, it is gone.",
    "Elephant": "Two great veined sails, two curves of ivory and a hose that finds the way. The calm of something enormous walking past.",
    "Triceratops": "Three spears set in a scalloped shield as wide as its body. It turns to face you, and then it comes.",
    "Ankylosaur": "A wide studded oval with spikes down each side and a club behind. Nothing has ever hurried it.",
    "Crane": "A long straight neck, broad fingered wings and two rods trailing behind. It is going somewhere far, and it does not stop.",
    "Stingray": "A round disc with a ripple for an edge, rings within rings, and a barbed whip. The ground that lifts and glides away.",
    "Starfish": "Five broad arms that curl one after another. Slow, but nothing has ever shaken it off.",
    "Gull": "A long narrow span bent into an M, with dark bars at the tips. It hangs on the wind and circles, and it wants what you have.",
    "Egret": "A dagger of a bill, broad bowed wings and two long shanks trailing behind. Slow, patient, and longer in reach than it looks.",
    "Puffin": "A keg with a great striped bill and wings much too small for it. It whirrs in a straight line and will not be pushed.",
    "Mayfly": "Two tall glassy sails and three hairs longer than all the rest of it. It has one evening and it spends it dancing.",
    "Wolf": "A long blunt muzzle, two pricked ears, a deep ruff and a great brush. Never the fastest. It just doesn't stop.",
    "Gazelle": "Two ringed horns laid back over the neck and four limbs like wires. It leaps, hangs, and is somewhere else.",
    "Pike": "A long spotted shaft with a flat bill full of teeth and every fin at the back. It does nothing at all, and then everything.",
    "Daphne": "A clear round shell with pearls inside, one great lamp, and two huge branched oars. Hop, sink, hop.",
    "Osprey": "Long crooked wings, a dark line through each lamp, and a fish carried off behind it.",
    "Dart": "A tall thin fish of two swept sails, striped, with a long streamer off each. It is still, then it is gone.",
    "Arrow": "A glass needle with hooks round its mouth and two pairs of clear vanes. You will only see the strike.",
    "Stooper": "A falcon folded for the drop, wings swept back like the barbs of an anchor.",
    "Hopper": "Two enormous folded hind limbs, tiny hands, and a tail as heavy as the rest of it.",
    "Hydra": "A slim cup on a stalk with five long arms thrown open, and small ones budding from its side.",
    "Camel": "Two shaggy humps, a long bearded neck and pads as wide as plates. It was going before you came and it will be going after.",
    "Badger": "A face with a bold stripe down each side, a low broad body in a long coat, and great digging hooks. This is its hill.",
    "Warthog": "A flat disc of a nose, two tusks curled up beside it, and a mane down its back. It looks at you, and then it doesn't stop.",
    "Squirrel": "Tufted lobes, quick little hands, and a tail bigger than the rest of it. It has hidden something here. It is almost sure.",
    "Moose": "A long drooping face between two great open palms, taller than you had been told. Let it cross.",
    "Orca": "A smooth heavy spindle with a pale patch behind each lamp and a pale saddle on its back. You are being discussed.",
    "Skunk": "Two pale bands down its back that meet in a great plume. The plume goes up once. That was the warning.",
    "Seal": "A smooth spotted spindle, a blunt whiskered face, two hands closed behind it. It watches you from ten units off, and then it is gone.",
    "Bison": "All shoulders: a ragged mantle, a low broad face and two short hooks. It faces into the storm. You may go round.",
    "Panda": "A great round face with two dark patches, and dark limbs hung from a dark yoke. It has sat down in the middle of everything.",
    "Spoonbill": "A long straight front that opens into a flat round spoon, on broad fingered wings. It finds its supper by feel.",
    "Zebra": "Bars round its barrel and down every limb, and a stiff crest. In a herd of them, try to follow one.",
    "Leopard": "Dark rings all over a long low body, and a tail as long as the rest of it. It has been there for some time.",
    "Salamander": "A face like a shovel, a frill of loose skin down each side, and a finned tail. It has lain on this river bed longer than you have been anywhere.",
    "Koala": "Two great ragged lobes and a long smooth nose. It holds on to one thing and closes its lamps.",
    "Swan": "A front as long as its body, stretched out thin and even, and heavy white wings. You hear it before you see it.",
    "Cinder": "A magpie: short round wings with a pale window in every long feather, and a stepped wedge of a tail longer than the bird.",
    "Comet": "A tiny body, a needle, a blur, and two banded ribbons three times as long as all the rest. It has gone, and its tail is still passing.",
    "Hobby": "All sickle wings, with a dark drop under each lamp. It takes one thing out of a cloud of them, and eats it without landing.",
    "Otter": "A long sleek body, webbed feet and a thick tail that tapers to a point. It would rather slide.",
    "Lemur": "Two dark goggles, long leaping limbs and a tail in broad rings, longer than all the rest of it. Follow the flag.",
    "Kingfisher": "A dagger of a bill on a head too big for it, and hardly any tail. By the time you see it, it has already dived.",
    "Macaw": "A hooked bill, broad fingered wings and a train of long blades. You will hear the pair of them first.",
    "WhaleShark": "A face as wide as a shovel and a broad back with pale spots in rows. Fly along it; it does not mind.",
    "Chameleon": "Two turret eyes, mitten feet and a tail rolled up in spirals. One eye is on you. The other is on dinner.",
    "Manatee": "A barrel that narrows both ways, two round paddles, and a tail like the blade of a great oar. It has nowhere to be.",
    "Vulture": "Plank wings with long open fingers, and a thin bare neck out of a thick ruff. It is not in a hurry. It has seen how this ends.",
    "SeaDragon": "More leaf than dragon: torn blades drift from every bend of it. You have flown past three of them already.",
    "MantisShrimp": "Two eyes on stalks and two folded clubs. By the time you have seen it swing, it has finished.",
    "AntLion": "A fat body behind a pair of hooked jaws, at the bottom of something that looked like a hollow. Mind the slope.",
    "MuskOx": "A skirt of hair to the ground, and horns that meet in a helmet and hook up at the ends. It turns to face you, and then so do the others.",
    "Kitten": "A head too big for it, two sharp triangles, long whiskers. Everything that moves is a toy. You are moving.",
    "Mouse": "Two round lobes as big as its face, and a tail as long as the rest of it. You heard it before you saw it.",
    "Moth": "A fat furred body, wavy bands on its sails and a comb on each feeler. It is not lost. It is looking for a light.",
    "Kestrel": "Long pointed blades, and a tail spread to a full fan with a dark band along the end. It hangs still. Something below should not.",
    "Mote": "A bright slip of a fish, all scales and one deep fork. Alone it is nothing. It is never alone.",
    "Midge": "Six bent hairs, two glass blades and one long needle. You will hear it before you find it.",
    "Fox": "A sharp face, two dark-tipped triangles and a brush as big as the rest of it. It saw you a long time ago.",
    "Monitor": "Elbows out, claws down, and a forked tongue tasting where you have been. It does not hurry. It does not need to.",
    "Angelfish": "A thin diamond with one long sail above and the same below, barred from sail to sail. Turn it a little and it is gone.",
    "Paramecium": "A slipper of clear jelly, fringed all round with beating hairs. It bumps into things for a living.",
    "Rotifer": "Two wheels of hairs on a clear trumpet, and a mill grinding away inside. The wheels are not turning. Look again.",
    "VelvetWorm": "Soft rings, stump feet with two hooks each, and two thick feelers. It walks as quietly as cloth, and it carries glue.",
    "Hedgehog": "A dome of spines with a small pointed face let into the front. It trundles, it snuffles, and it has already made up its mind about you.",
    "Kangaroo": "Tall lobes, tiny forelimbs, and two long feet folded under great thighs. One push, and it is somewhere else.",
    "Ostrich": "A great round of loose plumes with a small flat face a long way out in front of it. It cannot fly. Try to catch it.",
    "Earwig": "A narrow banded body with a ring of pincers behind. The end that bites is the one you are chasing.",
    "Weevil": "A ribbed pear on six feet with a drill for a face. It walks, it stops, and it leans on its nose.",
    "Longhorn": "A slim beetle under two feelers twice as long as itself. It knew you were coming before you did.",
    "Silverfish": "Fine scaled rings running down to nothing, and three long threads behind. Turn on the light and it pours away.",
    "StickInsect": "A twig with a joint at every knot. You have been looking at it for some time.",
    "MoleCricket": "Two toothed spades on a velvet barrel. It goes through things, and it sings from the other side.",
    "Polliwog": "A round face, a leaf of a tail, and two limbs it did not have last night. It is on its way to being something else.",
    "Backswimmer": "A boat with great round lamps and one pair of long fringed oars. One pull, one glide, and it is under you.",
    "Scutiger": "A striped rod on thirty long limbs. It runs flat out or it does not move, and it stopped when you did.",
    "Siskin": "A small round finch with a sharp cone of a bill and two bars on each wing. It goes along in bounds: up, up, up, and let go.",
    "Wasp": "Two halves joined by a wire, and a sting on the far one. It does not kill what it catches. It keeps it.",
    "Trapdoor": "A stout shield, fat fangs, eight short thick limbs. There was a door here a moment ago.",
    "DesertLocust": "Two narrow banded vanes, two wide pleated fans, and no reason to stop. It has crossed three countries since breakfast.",
    "Duskbat": "Two ribbed ears as long as its whole body, and short wide wings that hardly need to hurry. It heard you before you saw it.",
    "Solifuge": "Two jaws bigger than its head, on the front of a long soft body that never stops running. It saws with one jaw, then the other.",
    "Chelifer": "Two great pincers on bent arms, a flat ringed pear of a body, and no tail at all. It gets about by holding on to somebody else.",
    "Flounder": "A flat oval with one frill all the way round it, and both its lamps on the same side of the bargain. It was the floor until a moment ago.",
    "Sturgeon": "Rows of diamond plates down a long slow body, a shovel of a nose, and feelers that taste the bed. It has been up this river before.",
    "Triops": "One round shield with a bite out of the back, a thin ringed tail, and two long threads behind that. It rained, so it has a month.",
    "Guitarfish": "A pointed shovel of a snout, a flat heart of a disc, and behind it the whole back half of a shark. It never chose.",
    "Cockroach": "A round shield over its face, wings crossed flat down a long oval back, and two feelers longer than the rest of it. It has already gone.",
    "Tarsier": "Two lamps, each as big as its whole mind, and a small animal folded up behind them with pads on its fingers. It saw you first.",
    "Archaeopteryx": "Round feathered wings with three hooked fingers still on them, and a tail with a pair of feathers at every joint. It was half way there and stayed.",
    "Diplocaulus": "A boomerang with an animal behind it. It tips the crescent, the current does the rest, and it flies slowly along the bottom.",
    "Dobsonfly": "Two long tusks that cross in front, and a cloak of netted wing far longer than the animal under it. The tusks are too long to bite with. It would rather you did not know.",
    "Opabinia": "Five lamps on stalks and one long trunk with a claw on the end. The first time anyone described it, the whole room laughed. It has not changed.",
    "Hallucigenia": "A soft thin tube with seven pairs of long spines and seven pairs of stilts. It was drawn upside down for years. It never minded.",
    "Marrella": "Four great swept horns with a small face under them and a feathered fringe beating inside. Once it was the commonest thing in the sea.",
    "Goose": "A stout neck in a dark stocking, held straight out, and two broad wings swept back in mid beat. It knows the way and it will tell everyone.",
    "Cordylus": "Rings of keeled tiles from its neck to the end of a thick thorny tail. Frighten it and it will take its tail in its mouth and be a circle until you leave.",
    "Gharial": "A snout as thin as a stick with a round pot on the end, lined with small even teeth, and a long sawn tail. The pot is for humming.",
    "Catfish": "A head like a shovel, a mouth right across the front of it, and six long whiskers that never stop feeling about. It has already tasted you.",
    "Kabuto": "One long horn that opens at the end like antlers, a smooth round shield, and two plain cases. It settles every argument by picking the other side up.",
    "Lyrebird": "A small plain bird dragging a tail like a lyre: two great curls with a fan of threads between. It can do everyone's voice. Yours is next.",
    "Stegosaur": "A back like an upturned boat, two files of tall kites standing off it, and four spikes at the end of the tail. It is all at the back.",
    "Dungbeetle": "A face like a rake, two digging arms, and a ball twice its own size held behind it. It walks backwards in a perfectly straight line. Do not ask what is in the ball.",
    "Ichthyosaur": "A long toothed beak, eyes like dinner plates and a crescent for a tail. It used to walk. It thought better of it.",
    "Wobbegong": "A wide flat shark with a fringe of leafy tassels where its face should stop. You were about to say there was nothing there.",
    "Waterscorpion": "A dead leaf with folding knives in front and a breathing straw behind, as long as the rest of it. Something always comes to look at a leaf.",
    "Mosasaur": "A lizard the size of a street, with paddles. It has not noticed you. It has not noticed the street.",
    "Cephalaspis": "A horseshoe with a fish behind it. It was here before jaws were invented and still thinks they are a fad.",
    "Gulper": "A purse on a string, a mile down, held open. You are not in it yet. Look again.",
    "Orthocone": "A squid in a spear. It moves into a bigger room every year and has never thrown one away.",
    "Cowfish": "A box with horns. It hums when it is worried. It is quite often worried.",
    "Shieldbug": "A walking shield, green in summer and bronze by autumn. It would rather you did not pick it up. You will know why.",
    "SeaAngel": "A clear little bell with sleeves, rowing up through the dark. Everything it ate today is on show.",
    "Microraptor": "A small black hunter with four wings and a diamond on its tail. It has never seen the need for the ground.",
    "SlipperLobster": "A flat stone with four shovels for a face. It will clear the path. It did not ask whether you were using it.",
    "Tully": "A ringed barrel with a claw on a hose and its eyes on a crossbar. Nobody has ever agreed what it is, least of all the Tully.",
    "Paddlefish": "A third of it is paddle. It rows with the other end, and it will not be taking questions.",
    "Remora": "It wears a sucker for a hat and it goes where the big ones go. It considers this an arrangement.",
    "StalkEyedFly": "Its eyes are further apart than you would think wise. It settles arguments by standing still and being measured.",
    "ViolinBeetle": "A violin that got up and walked off between the shelves of a fungus. It has not been tuned.",
    "Bocydium": "It carries four hairy globes on a stalk and has never explained them. You could ask. Others have.",
    "Spoonwing": "It has two wings and two ideas about wings. The ideas are three times as long and trail along behind.",
    "MoonMoth": "It has a week, no mouth and two very long tails. It has decided not to waste any of them.",
    "Nightjar": "Two small birds are chasing a larger one through the dusk. Look again. There is only the one.",
    "HornWeaver": "A small polite spider, and then the horns. They are not for anything. They are for you.",
    "Walliserops": "It came to dinner four hundred million years early and brought its own fork.",
    "Gurnard": "It walks along the bottom like a brick, and then it opens. Nobody has told it that it can't fly.",
    "Pipa": "It looks like something that was stepped on. There are fourteen small faces in its back, and they are all looking at you.",
    "Harlequin": "A painted beetle with arms for a much larger one. It can shake your hand from over there.",
    "VampireSquid": "It is not a vampire and it is not a squid. It has the cloak because it likes the cloak.",
    "Fulgora": "The front half is a crocodile and the back half is an owl. It is an insect, and it eats sap.",
    "Quetzal": "It leaves its house backwards, so as not to crease anything. It is right to.",
    "Cassida": "You can see right through the edge of it, and it hopes that you will.",
    "Colugo": "It is not a lemur and it does not fly. It has a face like a question and it has already left.",
    "Matamata": "It looks like something that fell off a tree and it smiles like something that didn't.",
    "Snakefly": "Somebody gave a fly the front of a cobra. It has never once apologised.",
    "CombJelly": "It is mostly water and it is entirely covered in oars. It is never in a hurry and it is never still.",
    "SpiderCrab": "A small thorny shell and ten very long arguments for keeping your distance.",
    "Ichneumon": "It is a thin wasp for one third of its length. The other two thirds are what it came to do.",
    "FlyingFrog": "It opened its hands on the way down and decided not to land yet.",
    "GiraffeWeevil": "The head arrives, looks round, and sends word back to the box.",
    "BigfinSquid": "It holds its arms out as if it were about to say something, and then lets them hang for eight metres instead.",
    "BlanketOctopus": "She unrolls the cloak a little at a time, so that you have a chance to reconsider.",
    "SpinyLobster": "It traded both claws for two very long opinions about where you are.",
    "YetiCrab": "It waves its sleeves over the warm places until something grows on them, and then it eats its sleeves.",
    "Echidna": "Four sensible feet, one straw, and a great many reasons to go round.",
    "OrchidMantis": "Four petals, a pleasant scent, and a pair of arms folded very patiently in the middle.",
    "Arthropleura": "A flat armoured ribbon, plate after three-lobed plate, with a fringe of limbs. It is a carpet with somewhere to be.",
    "Sharovipteryx": "A little long-tailed glider with its wings on its hind limbs. Everyone told it that is not where wings go.",
    "Bothriolepis": "A box of fitted plates with two jointed arms, and a small soft fish sticking out of the back.",
    "EagleRay": "Long pointed wings covered in rings, a blunt bill, and a tail far longer than all of it.",
    "Bipalium": "A striped ribbon with a half-moon for a head and nothing else at all. It has read about sharks.",
    "Sunbittern": "A thin-necked bird with two setting suns on each wing, kept under its coat for emergencies.",
    "CoconutCrab": "Great claws, thick pointed limbs and a round plated end. It has opened harder things than you.",
    "WaterBug": "A leaf with crossed wing cases, fringed oars and two folding arms. It grew the arms because it wanted yours.",
    "Leatherback": "A ridged teardrop with flippers as wide as it is long. It has crossed an ocean, and it was not looking for you.",
    "Deinopis": "A twig of a spider holding a woven net between four limbs. It made you something.",
    "Pteridophora": "A small round bird with two streamers on its brow, hung with little flags. Those are its eyebrows. It knows.",
    "Shoebill": "Broad slow wings and a bill like a wooden clog with a hook on it. It has been staring since before you came in.",
    "SwordBill": "A small swept-winged bird behind a bill longer than the rest of it. It has never once scratched its own nose.",
    "LaceBug": "A lace hood, a lace frill and wide lace panels. It dressed for a much better party than this one.",
    "AngelShark": "A shark somebody ironed: square wings, a notch behind the head, a plain shark's tail. You flew over it twice.",
    "Owlfly": "Four veined wings and two long drumsticks. You thought it was a dragonfly. It gets that a lot.",
    "BoxJelly": "A glass cube with a paddle at each corner and far too much ribbon. There is an eye on every wall.",
    "Porpita": "A button the size of a room, with a fringe. Somebody's coat is open.",
    "Haliclystus": "A trumpet with eight arms and a pompom on each. Do not ask it what it is cheering for.",
    "Aurelia": "A moon jelly. A pale plate, four horseshoes and no horse.",
    "SandDollar": "A flat round shell with a flower pressed into it and five holes to look through. Do not spend it.",
    "Phyllosoma": "A sheet of clear glass on ten hairs. It will be a lobster one day. It has not been told.",
    "Tipula": "A crane fly: a splinter with two narrow wings and six legs that belong to something much larger.",
    "Vinegaroon": "A whip scorpion with boxing gloves, two canes and a bare whip. It had no sting. It does now.",
    "Uroplatus": "A leaf-tailed gecko, frayed at every edge. You have been looking at it for some time.",
    "Fregata": "A frigatebird: wire wings, a pair of scissors and a balloon at its throat. It waits for you to fish.",
    "Puffer": "A fish blown up into a ball, spines out all over, rowing with two tiny fins",
    "Dunkleosteus": "A helmet of bone plates with two shearing blades for a mouth, and a fish trailing behind it",
    "Oarfish": "A ribbon of a fish longer than a bus, with a swept crest and two long oars",
    "Chlamyphorus": "The pink fairy armadillo: a cape of narrow bands and a pair of enormous digging hands",
    "Cetorhinus": "The basking shark: a mouth held open like a hoop, with a long quiet fish behind it",
    "Mudskipper": "A fish on its elbows, with two big eyes standing clear of its head",
    "Sagittarius": "The secretary bird: loose quills round its neck and legs that go on past its tail",
    "Pagurus": "A hermit crab: open claws and eyes on stalks, spilling out of a borrowed turret shell",
    "Caddis": "A caddisfly larva: a small keen head and six legs out of the end of a tube of rough stones",
    "Apteryx": "The kiwi: a pear of loose hair on two stout legs, with a long straight bill",
    "Weta": "The giant weta: a banded barrel, huge thorny hind legs and feelers that sweep right round it",
    "Orycteropus": "The aardvark: a tube of a snout, a donkey's ears and nails like spades",
    "Aphrodita": "The sea mouse: an oval of scales in a thick fringe of bristles that runs in waves",
    "Buceros": "The great hornbill: a horned casque laid over a wedge of a bill, and wings with open fingers",
    "Mitsukurina": "The goblin shark: a blade of a snout, and two jaws of needles thrown clear of its face",
    "Macroglossum": "The hummingbird hawk-moth: a tongue as long as itself, narrow wings and a brush of a tail",
    "Opisthocomus": "The hoatzin: a wild fan of a crest, a round tail, and two claws at the bend of each wing",
    "Thylacinus": "The thylacine: dark bars that close up toward a thick stiff tail, and an unhurried trot",
    "Lybia": "The pom-pom crab: a small tiled shield, and a shaggy anemone held out in each hand",
    "Pegasus": "The seamoth: a fish in ringed armour, with a flat ribbed snout and two broad fans for wings",
    "Mantispa": "The mantidfly: a mantis's folded arms on a lacewing's four netted wings",
    "Bathypterois": "The tripod fish: stilts longer than the whole fish, and a spray of feelers held forward",
    "Chimaera": "The ghost shark: great wings of fins, a stitched face, and a body that thins away to a whip",
    "Watusi": "Horns wider than the cow is long, sweeping out and round to the front. It turns its head slowly, for good reason.",
    "Tanystropheus": "A small web-footed lizard behind a neck as long as the rest of it. The head arrives first and the body follows later.",
    "Therizinosaurus": "A barrel of a belly, a small head on a long neck, and three straight scythes on each hand. It eats leaves.",
    "Jacana": "A small bird on enormous toes, every one as long as it is. It walks on whatever floats.",
    "Odontomachus": "An ant with two toothed jaws locked open in a straight line. They shut faster than you can see.",
    "Drongo": "A tufted bird towing two bare wires, each with a paddle at the end. The paddles turn a moment after it does.",
    "Kudu": "A slim striped antelope with two corkscrew horns, wide apart. It stands very still, and then it is gone.",
    "Eunice": "A long ringed worm with two pairs of toothed jaws held open at the front. It waits to be touched.",
    "Murex": "The Venus comb: a small round shell with a long tube behind it and a comb of curved spines down each side.",
    "Theraphosa": "A spider the size of a dinner plate, all of it hairy. Four feet move while the other four wait.",
    "Chalcosoma": "The Atlas beetle: a smooth split shell, one horn on its nose and two great ones from its shoulders.",
    "Myrmecocystus": "The honeypot ant: a small ant towing a glass globe of a belly, wider than its legs can reach.",
    "Olindias": "The flower hat jelly: a low striped bell, and round the brim short stalks wound into curls with beads on the ends.",
    "Heterocentrotus": "The slate pencil urchin: a round ball with twenty-four thick square-ended clubs where the needles should be.",
    "Oryx": "The oryx: a masked antelope with two dead straight horns laid back over its body, as long as its back.",
    "Parthenope": "The elbow crab: a small knobbed shield and two enormous toothed arms, bent hard at the elbow.",
    "Wiwaxia": "Wiwaxia of the Burgess Shale: an oval mound shingled in leaf scales, with ten broad sword blades swept up and back.",
    "Hymenocera": "The harlequin shrimp: a small banded shrimp behind two great spotted plates, with leaf feelers at its brow.",
    "Cheirotonus": "The long-armed chafer: a round spotted beetle whose forelegs are longer than the rest of it and bow to a hook.",
    "Styracosaurus": "A horned dinosaur with one long horn on its nose and a round frill edged with great spears, swept back like rays.",
    "Panorpa": "The scorpionfly: a long beak of a face, four narrow banded wings, and a jointed tail that swells to a bulb. This one stings.",
    "Tyrannosaurus": "The great theropod seen from above: a wide toothed head, tiny two-fingered arms, thighs as broad as its body, three-toed feet.",
    "Alopias": "The thresher shark: two notched tail blades, each longer than the rest of it. It stops, and the tail arrives.",
    "Argusianus": "The great argus: a plain bird that opens two fans of eye-spotted feathers and trails two long plumes.",
    "Physeter": "The sperm whale: a square block of a head, a thin toothed jaw down the middle of it, and a broad fluke. One third of it is forehead.",
    "Nemichthys": "The snipe eel: a thread with an enormous eye and a beak whose tips curl away from each other. It has never once closed.",
    "Myrmecobius": "The numbat: a pointed face, pale bars over the hind half only, and a tail like a bottle brush. It has an appointment.",
    "Mammuthus": "The woolly mammoth: a hill in a coat, a trunk, and two tusks that sweep out and curl back until the tips nearly meet.",
    "Glyptodon": "A mammal like a parked car: a dome of bone rosettes, a small capped face, and a ringed tail with a spiked club. It brought its own ceiling.",
    "Dickinsonia": "A quilted oval from before there were faces: a line down the middle and ribs out to a rippling rim. It lies there. Then it is elsewhere.",
    "Cambroraster": "A Cambrian hunter under a great horseshoe shield with an eye in each back notch, a row of flaps behind it and a rake for each hand.",
    "Heloderma": "The Gila monster: a fat banded lizard in a coat of beads, with its winter stored in its tail. It does not bite often. It does not let go often either.",
    "Kerygmachela": "A hunter from the oldest rocks: eight pairs of soft flaps rowing in a wave, two spiny arms that end in whips, and a tail that is one long needle.",
    "Carassius": "The telescope goldfish: an egg in round scales with two astonished eyes out on stalks, towing a gown of four long veils.",
    "Pseudobiceros": "The tiger flatworm: a striped leaf with a ruffled rim and two folded ears, that swims by being a flag.",
    "Leanchoilia": "A hooded hunter from the oldest seas with two great arms, each ending in three whips longer than it is. It has already felt you.",
    "Megaptera": "The humpback whale: two enormous knobbed flippers, a pleated throat and ragged flukes. Everybody it knows is singing the same song.",
    "Perla": "The stonefly: long netted wings folded flat, two long feelers in front and two long tails behind. It has four good wings. It is walking.",
    "Dimetrodon": "A low hunter older than the dinosaurs with a tall sail on spines, and a second sail below, because there is no up here.",
    "Stethacanthus": "A small shark of the coal seas with an anvil on its back, its flat top set with teeth, and a long whip behind each side fin.",
    "Upupa": "The hoopoe: round barred wings one way and a crest like an open fan the other. It is named for the only thing it says.",
    "Nyctosaurus": "A long-winged glider under a forked crest taller than it is long. Everybody asks about the sail. There is no sail.",
    "Latimeria": "The coelacanth: a heavy old fish in big scales that rows with paddles on stalks. It was extinct. It has asked not to be told.",
    "Parasaurolophus": "A duck-billed giant with a trombone built into its head. Nobody has ever heard the note. Everybody would like to.",
    "Gallus": "A cockerel with a saw for a hat and a fountain for a tail. He crows a little before dawn, so that he can say he caused it.",
    "Zeus": "A John Dory: a fish like a dinner plate, trailing its own rigging. There is a thumbprint on it. Nobody will say whose.",
    "Basilisk": "A lizard with three sails, one behind another, that runs across water. Nobody told it not to.",
    "Cacatua": "A cockatoo: broad round wings, a hooked bill, and a crest that goes up when it has an opinion. It screams at sunset. It will not say why.",
    "Helicoprion": "A shark that kept every tooth it ever had, in a spiral saw in its jaw. Mind the oldest ones.",
    "Longisquama": "A small lizard with a row of tall paddles standing on its back. They have been called wings, feathers and a fern. It has not said.",
    "Amargasaurus": "A small one, for a long-necked giant. It has put two rows of railings up its own neck. You may not hold them.",
    "Tapejara": "A flying reptile that is mostly the sail on its own head. It flies with this. In wind.",
    "Dynastes": "A Hercules beetle: two great horns, one above and one below, that he closes by nodding. All of this is about a rotten log.",
    "Chauliodus": "A viperfish: a mouth it cannot shut, a light on a long bent ray, and two rows of small lamps. It hangs in the dark, being interesting.",
    "Physalia": "A Portuguese man o' war: a balloon with a frill along the top, and thirty metres of regret underneath. It goes where the wind goes.",
    "Clio": "A sea butterfly: a snail that unrolled its shell into a clear cone and flies on what used to be its foot.",
    "Cestum": "Venus's girdle: a comb jelly pulled out sideways into one long waving ribbon. It is all edge. The mouth is in the middle, if you need it.",
    "Lampris": "An opah: a round spotted fish with red edges that flies on its side fins, and the only fish with a warm heart. It has not told the others.",
    "Tomopteris": "A gossamer worm: glass from end to end, two whiskers as long as its body, and eighteen oars with nobody to call the time.",
    "Yi": "A dinosaur the size of a magpie with a bat's wings, four long ribbons for a tail, and a crest it is rather proud of.",
    "Babirusa": "A smooth round pig whose top teeth have grown up through its own snout and are curling back to see it.",
    "Spinosaurus": "A crocodile's face, a ship's sail and a newt's tail on the largest hunter that ever walked. It wanted fish.",
    "Casuarius": "A tall bird in a black haystack, with a helmet on and a dagger in each boot. It plants forests by walking about.",
    "Gerris": "A pond skater: four long legs, a rumour of a body, and the four rings it stands in. It felt you land.",
    "Remipes": "A blind white rower out of a flooded cave: a long even row of forked oars, and fangs that are hollow.",
    "Chlamydoselachus": "A frilled shark: an eel's body, a blunt toothed face, six standing gill frills, and every fin crowded at the far end.",
    "Megaloceros": "The giant deer: a new pair of doors every spring, a narrow head to carry them, and four fine legs to get them through the trees.",
    "Polypterus": "A bichir: scale armour, a row of little flags down each edge, and two fins on stout arms. It can walk if it must.",
    "Rupicola": "A cock-of-the-rock: a bird that has shut its own beak in a disc of feathers and is delighted with the effect.",
    "Ceratogaulus": "A gopher with two horns on its nose, two great spades for hands, and no idea why it has the horns.",
    "Alucita": "A many-plumed moth: no wings, only twenty-four feathers that have agreed to act as if it did.",
    "Duliticola": "A trilobite beetle, who decided not to grow up: a great shield, a tiny head, and a spike at the side of every plate.",
    "Macrochelys": "An alligator snapping turtle: a rock with a mountain range on it, a saw for an edge, and a mouth.",
    "Alectis": "A pennant fish: a mirror the shape of a kite that turns edge on and is not there. Its streamers still are.",
    "Lophius": "A goosefish: a mouth, with enough fish behind it to move it about, and a flag on a rod to bring you closer.",
    "Lepas": "A goose barnacle: a shrimp standing on its head in a china box, kicking food into its mouth. It has let go.",
    "Kentrosaurus": "A Kentrosaurus: plates in front, spikes behind, and a tail that knows where you are.",
    "Cucumaria": "A sea apple: ten trees for a mouth, licked clean one at a time, and four rows of feet that hold on to nothing.",
    "Balistoides": "A clown triggerfish: half of it is spots, the other half was not told, and its first spine is up and locked.",
    "Deinocheirus": "A Deinocheirus: for forty years it was a pair of arms, and everybody was right to worry.",
    "Centrocercus": "A sage grouse: a fan of needles behind, two bare round sacs in front, and a noise like a cork.",
    "Synthetoceras": "A Synthetoceras: a slingshot with a deer behind it.",
    "Gnathonemus": "An elephantnose fish: it hums, and feels what bends the hum with one long finger.",
    "Henodus": "A Henodus: a table that eats. It is not a turtle, and the corners are sharp.",
    "Edestus": "An Edestus: a shark with a pair of pinking shears where the mouth goes. The oldest teeth arrive first.",
    "Gerrothorax": "A Gerrothorax: a lid that opens upward, with three feathered gills a side that it never grew out of.",
    "Cotylorhiza": "a fried egg jelly: a round dome on a wide flat dish, with buttons on stalks below",
    "Cyanea": "a lion's mane jelly: a bell cut into eight lobes, and eight bundles of long hair",
    "Zanclus": "a Moorish idol: a round flat plate with a tube of a mouth, two broad bars and one long curling ribbon",
    "Caprella": "a skeleton shrimp: a thin jointed stick with two great folded claws and hooked feet at the back",
    "Apalone": "a softshell turtle: a flat round disc with a soft rim, a long neck and a nose like a pipe",
    "Betta": "a Siamese fighting fish: a small body, a flared collar and three enormous veils of fin",
    "Thunnus": "a yellowfin tuna: a deep smooth body, long sickle fins, a row of small flags and a crescent tail",
    "Hapalochlaena": "a blue-ringed octopus: a small round body and eight short curled arms, with rings on all of it",
    "Amphiprion": "a clownfish: a stout body crossed by three broad bars, with round fins that wobble it along",
    "Dytiscus": "a great diving beetle: a smooth oval with a line round its edge, sucker feet in front and two fringed oars",
    "Nematistius": "a roosterfish: a strong silver body, a comb of seven long loose plumes and a deep forked tail",
    "Ceratophrys": "a horned frog: a round body, the front half all mouth, a horn each side and folded legs",
    "Anhinga": "an anhinga: a needle of a bill on a thin neck, wings held wide open and a long ridged fan of a tail",
    "Laphria": "a robber fly: two great round eyes, a stiff beak, a furry ringed body and one pair of narrow wings",
    "Chelodina": "a snake-necked turtle: a neat oval shell laid out in plates, a bare neck as long as the shell, a small flat face and four clawed feet",
    "Triturus": "a great crested newt: a tall ragged crest, a gap at the hips, a deep blade of a tail, and four thin legs with long fingers",
    "Calopteryx": "a damselfly: an eye at each end of a short bar, four narrow wings on stalks with a dark band, and a body like a pin",
    "Actias": "a luna moth: broad wings with a round window in each, hind wings that run out into long twisting ribbons, feathered feelers",
    "Brachypelma": "a tarantula: eight thick furred legs, a round flat front with two heavy jaws, a great round sack behind",
    "Spirobranchus": "a Christmas tree worm: two spiral crowns like fir trees, a small round door between them, a long ringed pipe",
    "Balaena": "a bowhead whale: a mouth a third of its length with bowed lips and a curtain of bristle, a fat body with no fin on it, broad paddles and flukes",
    "Caligo": "an owl butterfly: four very broad round wings with one huge ringed eye on each hind wing, and knobbed feelers",
    "Musca": "a housefly: two huge eyes with a narrow face between, a striped chest, one pair of broad clear wings held back, six bristled legs",
    "Uca": "a fiddler crab: a great claw on each side, two eyes on long stalks, a square shell wide at the front",
    "Tridacna": "a giant clam: two great ridged shells gaping in front, zigzag lips that fit each other, a soft frilled edge inside",
    "Chiton": "a chiton: eight arched plates in a row, overlapping, with a wide belt round them",
    "Enhydra": "a sea otter on its back: a round whiskered face with small ears, short arms holding a shell on its chest, two great webbed hind feet",
    "Myrmeleon": "an antlion larva: two long curved jaws with teeth inside, a small square face on a thin neck, a fat ringed body with tufts of bristle",
    "Euprymna": "a bobtail squid: a short round body with two round fins like ears, two enormous eyes, eight short arms",
    "Solaster": "a sun star: nine broad arms round a middle, each narrowing to a point that curls up as it feels ahead",
    "Acherontia": "a death's-head hawk moth: long narrow swept wings, a fat ringed body, and a skull between the wings",
    "Phrynosoma": "a horned lizard: a wide flat body with a saw-toothed rim, and a blunt face under a crown of long horns",
    "Symphysodon": "a discus fish: a thin round plate with nine bars, a long low fin above and below, and two small rowing fins",
    "Chelmon": "a copperband butterflyfish: a flat round body, a very long thin snout, four broad bands and a false eye in the corner of each fin",
    "Artemia": "a brine shrimp: two eyes on stalks, eleven rowing leaves down each side, a bag of eggs and a feathered fork",
    "Torpedo": "an electric ray: a thick round disc with a honeycomb kidney either side of the head, two sails and a fan on a stout tail",
    "Scyliorhinus": "a mermaid's purse: a long flat egg case with a curling string at every corner and a small shark asleep inside on its yolk",
    "Macrotermes": "a termite queen: a very small head and shoulders on an enormous pale ringed bag, with six small attendants touching her",
    "Argyroneta": "a diving bell spider: a round bell of threads held out by long lines, with the spider in its mouth, front legs out",
    "Colinus": "a nest of three quail eggs: a deep bowl wound of rings and laid sticks, with three smooth eggs in it",
    "Lycosa": "a wolf spider: two very large eyes, eight thick legs, and a crowd of small round young riding on her back",
    "Cymothoa": "a deep fish with its jaws wide open and a fat ringed louse sitting where its tongue should be",
    "Vipera": "two adders dancing: two long snakes wound round one another like a rope, crossing at the heart, heads leaning apart with their tongues out",
    "Helostoma": "two kissing gouramis: two deep flat fish lip to lip, a long low fin above and below each, the heart where they touch",
    "Cygnus": "two black-necked swans greeting: bills touching, necks bowed out so that they close a shape between them, wings lifted like sails",
    "Japonensis": "two red-crowned cranes dancing: bills touching, necks bent like hooks, wings thrown up, a drooping bustle and one leg lifted",
    "Helix": "two Roman snails courting: horns touching, a coiled shell on each back, a long flat foot tapering out behind each",
    "Podiceps": "two great crested grebes in the weed dance: up on the water breast to breast, bills touching, a beard of weed between them",
    "Tursiops": "two bottlenose dolphins beak to beak: each arched like a bow, hooked fin, curved flippers, broad flat flukes",
    "Agapornis": "two lovebirds: stout little parrots with big round heads and hooked bills touching, a short square tail each",
    "Giraffa": "two giraffes leaning head to head: long necks, knobbed horns, sloping backs, four long legs and a tufted tail each",
    "Equus": "two horses nose to nose: ears pricked, arched necks, a mane down one side, four legs and a long full tail each",
    "Amblyrhynchus": "two marine iguanas forehead to forehead: blunt faces, a tall ragged crest from crown to tail, bent clawed legs, a very long tail each",
    "Zalophus": "two California sea lions nose to nose: sitting up, ear flaps and whiskers, long front flippers propped like arms, a pair of hind flippers each",
    "Aix": "two mandarin ducks bill to bill: a crest swept back, a ruff on the cheeks, a pair of sails standing up out of each back, the tail cocked",
    "Ceratotherium": "two white rhinos horn to horn: a long thin horn on a square muzzle and a short one behind it, a shoulder hump, a barrel body on four thick legs",
    "Bactrianus": "two Bactrian camels nose to nose: necks that dip down and up again, two tall humps on each back, shaggy throats, long legs with wide soft feet",
    "Phoenicopterus": "two flamingos courting: bent bills touching, very long necks bowed out and in, small high bodies, one leg down and one tucked up",
    "Diplodocus": "two Diplodocus, small heads together: long necks, barrel bodies on four pillars, a tail that ends in a whip each",
    "Smilodon": "two sabre-toothed cats nose to nose: long curved teeth below each jaw, high shoulders, a low rump, thick legs and a bobbed tail",
    "Velociraptor": "two feathered Velociraptors jaw to jaw: quills down the neck, a fan of feathers on each arm, a sickle claw lifted, a long straight tail each",
    "Saiga": "two saiga antelopes with their swollen, drooping noses touching: two ringed horns like a lyre on each, a ruff at the throat, thin legs",
    "Merops": "two European bee-eaters bill to bill: long down-curved bills meeting at the tips, a mask through the eye, folded pointed wings, two long feathers past the tail",
    "Delphinapterus": "two belugas nose to nose: a round bulb of a brow over a short beak, a pinched neck, no fin on the back, short paddles and broad curved flukes",
    "Pachycephalosaurus": "two dome-crowned dinosaurs butting heads: a great smooth dome with a ring of knobs behind it, a short snout, little arms, a stiff tail",
    "Threskiornis": "two sacred ibises bill tip to bill tip: long sickle bills, bare round heads and necks, plump bodies, loose lacy plumes over the tail",
    "Tapirus": "two Malayan tapirs trunk to trunk: stout barrel bodies, small round ears, a pale blanket edged round the middle, short sturdy legs",
    "Dryocopus": "two black woodpeckers on opposite sides of one trunk: chisel bills striking the same spot, swept crests, folded wings, gripping feet, stiff tails propped against the bark",
    "Micromys": "two harvest mice climbing opposite sides of one stalk, noses at the same grain: big round ears, whiskers, small hands and long feet on the stem, tails wound round it",
    "Ailurus": "two red pandas climbing opposite sides of one trunk, noses touching: blunt faces, wide pointed ears, thick arms and legs round the bark, a long ringed tail swinging clear of the tree",
    "Hylobates": "two gibbons hanging from one hold, each by one very long arm: the other arm flung wide, round faces ringed with pale fur, knees drawn up, no tail",
    "Litocranius": "two gerenuks standing upright on their hind legs at one tree: tiny wedge heads, wide leaf ears, lyre horns, necks as thin as an arm, forelegs folded in the air",
    "Raphus": "two dodos bill to bill: great swollen hooked bills, a hooded bare face, a round body, a tiny useless wing, a curly tuft for a tail and thick short legs",
    "Meleagris": "two wild turkeys in full strut, face to face: a huge round fan of tail behind each, a small bare head with the snood over the bill, a beard of bristles, wings dragged",
    "Dachshund": "two sausage dogs nose to nose: long noses touching, big soft hanging ears, very long level bodies on four absurdly short legs, thin tails held up",
    "Quetzalcoatlus": "two giant pterosaurs standing on their folded wings, bill to bill: huge pointed bills, very long stiff necks, small high bodies, the wing finger folded up and back",
    "Poodle": "two show poodles nose to nose: a puff of a topknot, a great round ruff, a bare waist, a ball of wool above each foot and one at the tip of the upright tail",
    "Greyhound": "two greyhounds at full stretch, nose to nose: a keel of a chest, a waist of almost nothing, an arched loin, legs flung fore and aft, a whip of a tail",
    "Geococcyx": "two roadrunners at a sprint, bill to bill: level bodies, long bills touching, ragged crests, very long straight tails, legs in full stride with feet like an X",
    "Antilope": "two blackbucks brow to brow: long straight corkscrew horns in a V, small narrow ears, slender necks, very thin legs with one forefoot lifted",
    "Llama": "two llamas nose to nose: ears like two bananas, a fringe between them, a tall neck like a post, a level body with shaggy wool under it, a tuft of a tail",
    "Paradisaea": "two birds of paradise in display, bill to bill: a fountain of plumes over the back of each, two long bare tail wires, wings held half open, strong feet",
    "Elasmotherium": "two Siberian unicorns lip to lip: one enormous horn standing up from the brow of each, a great hump, shaggy hair along the belly, pillars of legs",
    "Carnotaurus": "two Carnotaurus brow to brow: short deep muzzles, two thick bull's horns, tiny useless arms, two great striding legs, a long stiff tail",
    "Deinotherium": "two hoe-tuskers trunk tip to trunk tip: tall long-legged beasts with a low flat skull and two hooked tusks curving down and back from the point of the chin",
    "Macrauchenia": "two Macrauchenia trunk to trunk: a very long straight thick neck, a short soft trunk hanging from the brow, no hump, broad three-toed feet",
    "Corgi": "two corgis nose to nose: stout low dogs with two enormous upright ears each, a deep chest, a round rump with no tail and four stubs of legs",
    "Corythosaurus": "two helmeted duckbills bill to bill: a round plate of bone standing on each head, a bent neck, a high arched back, slim arms and great hind legs",
    "Protoceratops": "two sheep-sized dinosaurs beak to beak: deep hooked beaks, a tall plain frill with no horn anywhere, four short sturdy legs and a deep tail",
    "Hydrochoerus": "two capybaras nose to nose: tall blunt square muzzles, tiny round ears far back on a long flat head, a barrel of a body with no tail",
    "Crocuta": "two spotted hyenas nose to nose: big round ears, a ragged mane down a thick neck, tall shoulders, a back falling away to a low rump and a short brush of a tail",
    "BullTerrier": "two bull terriers nose to nose: egg-shaped heads with no step from brow to nose, small pointed ears close together, a thick arched neck and a whip of a tail held level",
    "Dromedary": "two dromedaries lip to lip: small heads held high on a neck that hangs in a deep curve, one steep hump, very long thin legs and a thin tail",
    "Pug": "two pugs nose to nose: faces flat as plates, high round brows, small folded ears, a barrel on four short legs and a tail curled tight over the hip",
    "Porker": "two pigs snout to snout: long round barrels, dished faces, big ears flopping forward, four short legs on trotters and a tail in a corkscrew",
    "Scottie": "two Scottish terriers, beard to beard: long brick heads with square beards, small sharp ears, a coat like a skirt over four short legs, a tail like a carrot standing up",
    "Chrysocyon": "two maned wolves, nose to nose: slight dogs on stilts, thin fox muzzles, enormous upright ears, legs twice as long as anybody expects",
    "AfghanHound": "two Afghan hounds, nose to nose: long thin muzzles, silk falling from the ears, a high neck, a tucked waist, silk trousers, a thin tail with a ring at its end",
    "Connochaetes": "two wildebeest, brow to brow: long faces hanging straight down, horns out and up like brackets, a beard, a hump and a back that slopes away",
    "Bulldog": "two English bulldogs, face to face: square heads pushed flat, heavy lips, front legs bowed out like brackets under wide shoulders, hardly any tail",
    "Dilophosaurus": "two double-crested hunters, jaw to jaw: two round crests in a V on each head, a notched snout, an S of a neck, a thin level tail",
    "Hammerkop": "two hammerkops, bill to bill: a deep flat bill one way and a crest as long the other way, a hammer for a head, a folded wing, two legs",
    "Marabou": "two marabou storks, bill to bill: a huge wedge of a bill pointing down, a bald head drawn into high shoulders, a long pouch at the throat, a folded cloak, long bare legs",
    "Curlew": "two curlews, bill tip to bill tip: bills as long as their bodies curving down like sickles, small round heads, thin necks, folded wings, two long legs",
    "Basset": "two basset hounds, nose to nose: long square muzzles, ears hanging right down to the ground, a very long back on four little legs, a tail up like a sabre",
    "Numida": "two helmeted guineafowl, beak to beak: tiny heads with a helmet and wattles, necks like stalks, bodies like cushions, tails turned down",
    "RatKing": "five rats in a ring running outward, tails plaited in a knot round the heart, teardrop bodies seen from above, round ears, whiskers",
    "Piranha": "three piranhas in a ring, open toothed mouths at the heart, deep bodies, heavy lower jaws, a fin above and a forked tail",
    "Himantopus": "two black-winged stilts, needle bills touching at the heart, small bodies, bare legs with a knee, twice as long as the bird",
    "Allosaurus": "two allosaurs face to face with jaws open, a low ridge over each eye, arms with three hooked fingers, heavy legs, a long thick level tail",
    "Capra": "two Alpine ibex brow to brow, scimitar horns swept up and back, a beard, ears held out sideways, a deep belly, a little tail flipped up, four thin legs",
    "Pulex": "two fleas face to face, small bent heads, a high humped body of overlapping hoops with bristles pointing back, one pair of enormous folded legs, thin as a coin from ahead",
    "Argyropelecus": "two deep-sea hatchetfish lip to lip, a blade of a body dropping to a keel and stopping, a thin handle of a tail, a great eye, five lamps along the keel",
    "Gammarus": "two sandhoppers head to head, a plated back bent like a comma, two pairs of long feelers, claws in front, the last pair of legs thrown back over the body",
    "Coryphaena": "two mahi-mahi brow to brow, flat foreheads, one fin from the brow to the tail, a long taper, a deep sickle of a tail",
    "Selene": "two lookdowns face to face, a face straight up to a corner, a high eye, two threads of fin trailing back, a thin forked tail",
    "Oncorhynchus": "two pink salmon jaw to jaw, hooked jaws agape, a hump straight out of the head, one fin beyond it and a nub of another, a forked tail",
    "Chitala": "two clown knifefish nose to nose, a dip and a hump, a feather of a fin, four ringed spots, a ribbed ribbon of fin along the whole underside",
    "Xiphophorus": "two green swordtails lip to lip, a tall sail, a round fan of a tail and a straight sword from its lower corner as long as the body",
    "Macrosiphum": "two aphids head to head, a pear of a body, feelers swept up and back, two pipes standing up behind, six legs like bent wires",
    "Umbonia": "two thorn treehoppers brow to brow, each a small insect under one enormous striped thorn that sweeps back to a second point over its tail",
    "Osteoglossum": "two arowanas mouth to mouth, straight-backed ribbons with a slanting trapdoor of a jaw, two chin whiskers, rows of scales and two long fins far back",
    "Gasterosteus": "two three-spined sticklebacks snout to snout, three spines standing apart along each back, armour plates down the side, a tail stalk as thin as a wrist",
    "Poecilia": "two fancy guppies lip to lip, thin as a finger, a scarf of a back fin and a rayed tail like an opened fan bigger than the fish",
    "Ephemera": "two mayfly nymphs brow to brow, ringed tapering bodies, a row of feathery gills on the back, six digging legs, three long tails",
    "Rhaphidophora": "two cave crickets brow to brow, hunched backs, feelers longer than everything, stilts for legs and jumping legs with the knees above the back",
    "Perca": "two European perch nose to nose, a hump, a spiny fan with its points showing, a soft fin behind it, five bars, a small fork of a tail",
    "Tettigonia": "two leaf katydids brow to brow, each a leaf on edge with a midrib and branching veins, feelers like hairs, thin legs and two long jumping legs",
    "Abudefduf": "two sergeant majors back to back, tails to the heart and faces outward, five solid bars on a body otherwise open, a low fin that ends in a point",
    "Anoplogaster": "two fangtooths back to back, each nearly all head, a huge slanting mouth hung with separate fangs, facing out",
    "Cheilinus": "two humphead wrasse back to back, a hump bulging over the brow, thick lips, two lines back from a round eye, one low fin all along the back",
    "Rynchops": "two black skimmers back to back, low bodies on short legs, long folded wings that cross over the tail, a great straight parted bill with the lower half far longer than the upper",
    "Recurvirostra": "two pied avocets back to back, a slender S of a neck, a bill like a needle that curves up at the end, very long straight legs",
    "Phorusrhacos": "two terror birds back to back, a head that is mostly beak, deep as an axe and hooked over, stubs for wings, long heavy legs with claws",
    "Platybelodon": "two shovel-jawed elephants back to back, on four pillars each, a short trunk lying along an enormous lower jaw that ends in a wide flat blade",
    "Rhynchocyon": "two giant elephant shrews back to back, each with a long nose that tapers to a point and bends down, a big round eye, folded hind legs with long feet, and a thin tail",
    "Arsinoitherium": "two heavy beasts back to back on four pillars each, a long low head, and on the nose two enormous horns side by side, leaning forward and apart in a V",
    "Ouranosaurus": "two sail-backed duckbills tail to tail on all fours, a round sail from the root of the tail to the shoulder, and a long low head ending in a wide flat bill",
    "Oviraptor": "two feathered dinosaurs tail to tail on two long bird's legs, a curved neck, a short deep head with a parrot's beak, and arms hung with fans of feathers",
    "Gorilla": "two silverbacks on their knuckles, back to back, a back sloping up to the shoulders, a peaked crown and a heavy brow, two solid arms as thick as pillars, and short bent legs",
    "Okapia": "two okapis tail to tail, a long thick neck, very large ears and two short horns, the front of the body solid and the haunches and hind legs in bars",
    "Chalicotherium": "two horses that walk like gorillas, back to back: a horse's head, a back sloping down to short hind legs, solid arms as thick as pillars and great curved claws turned in under the wrist",
    "Chromobotia": "two clown loaches tail to tail, long arched backs and flat bellies, three broad solid bars on an open body, the front one through the eye, whiskers hanging from a down-turned mouth",
    "Vanellus": "two lapwings back to back, a dark solid back and a broad solid band across the breast with open white below, short legs with toes, and one long thin crest curling up from the back of the head",
    "Nycticorax": "two stocky hunched night herons back to back, a solid dark cap and a solid dark back on an open body, a heavy bill, short legs with toes, and two long thin plumes down the back",
    "Equetus": "two jackknife fish tail to tail, a tall narrow fin swept back like a knife half open, and one solid stripe that runs down the fin, bends at the shoulder and goes along the side to the tail",
    "Ephippiorhynchus": "two very tall storks back to back on long legs, a solid dark head, neck and wing on an open white body, and a great long bill turned up at the end with one solid band round the middle and a small saddle at its root",
    "Hyaena": "two striped hyenas tail to tail on backs that slope down behind, a stiff solid mane from the ears to the tail, four solid stripes from back to belly, tall ears and a dark blunt muzzle",
    "Micrurus": "two slender coral snakes lying in long bends with their tail tips at the heart, seven solid rings with open ones between, a solid nose and a forked tongue",
    "Leptinotarsa": "two round domed Colorado beetles seen from above, tails to the heart, solid stripes running the length of the wing cases with open ones between, a short collar, a small head, short thick-ended feelers and six short legs",
    "Rosalia": "two alpine longhorn beetles seen from above, tails to the heart, three solid bands across narrow wing cases, a small head, six long legs and two feelers longer than the beetle sweeping out and back",
    "Nephrops": "two Norway lobsters seen from above, broad tail fans to the heart, a banded tail behind a solid shield, eight walking legs, two very long arms ending in long narrow solid claws, and long feelers trailing back",
    "Goliathus": "two goliath beetles seen from above, tails to the heart, dark solid wing cases meeting in a straight open seam, a great broad shield striped solid from back to front, a square head with a forked horn, and six hooked legs",
    "Bombus": "two fat round bumblebees seen from above, tails to the heart, solid bands across a barrel of a body, a solid collar at the shoulders, a small head with bent feelers and two pairs of short veined wings held out",
    "Nicrophorus": "two square-cut sexton beetles seen from above, two solid zigzag bands across short wing cases with the tail tip showing behind, a solid shield, and feelers ending in knobs",
    "Pyrrhocoris": "two flat shield-shaped firebugs seen from above, joined at the tail as living pairs are, two great solid round spots with a small one above each, a solid triangle between the shoulders, a solid bar across the collar and a solid head",
    "Episyrphus": "two marmalade hoverflies seen from above, tails to the heart, solid double bands across a flat waisted tail, a plain open back, a wide head that is nearly all two solid eyes, and one pair of long clear wings held out",
    "Aglais": "two peacock butterflies with wings spread flat, tails to the heart, a great solid round eye on every wing, a solid patch on each leading edge, a scalloped outline, a solid furred body and knobbed feelers",
    "Vanessa": "two red admirals with wings spread flat, one broad solid band slanting across each front wing and one round the edge of each back wing, a small solid patch at each wing tip",
    "Zygaena": "two five-spot burnet moths seen from above with their wings folded back, joined at the tail as living pairs are, five solid spots down each wing, a straight seam, a dark solid collar and head, and thick feelers that swell and curl like horns",
    "Heliconius": "two zebra longwings with very long narrow wings spread flat, two solid stripes along each front wing and a broad one across each short back wing, a thin solid body and long fine feelers",
    "Trichius": "two bee beetles seen from above, joined at the tail, three solid bands reaching in from each edge of the wing cases to an open seam, a round furred collar drawn solid, a small head with short fanned feelers and long hind legs",
    "Cicindela": "two tiger beetles seen from above, joined at the tail, three solid crooked marks on each wing case, great solid eyes wider than the shield, crossed sickle jaws and very long thin legs",
    "Clytus": "two wasp beetles seen from above, joined at the tail, a solid tail tip, a solid bow and a solid bar across the narrow back, a band on a round shield, short thick bent feelers and long hind legs",
    "Galathea": "two spiny squat lobsters seen from above, joined at the tail, four solid bars across a broad pear-shaped shell, a long spike between two eyes, and two thorny arms twice as long as the body with narrow claws",
    "Melolontha": "two cockchafers seen from above, joined at the tail, a row of solid triangles down each flank, a solid shield, and feelers that open in fans of three leaves",
    "Anthocharis": "two orange tip butterflies with plain open wings held in a V, the whole outer half of each front wing solid, one spot in from it and a thin solid body",
    "Porcellana": "two broad-clawed porcelain crabs seen from above, round flat shells, two enormous solid claws held in front with hair along the edge, three pairs of short legs and very long feelers",
    "Ocypus": "two devil's coach horses seen from above, joined at the tail, a long bare tail of solid rings, two short square wing cases, a solid shield and a square head with its jaws open",
    "Polygonia": "two comma butterflies with every edge of every wing torn into points and bays, wings held in a V, loose solid blotches and a thin solid body",
    "Corixa": "two water boatmen seen from above, smooth boat-shaped bodies, fine solid bars over the shield, two great solid eyes at the corners of a wide head, and one pair of very long fringed oars",
    "Eretmochelys": "two hawksbill turtles seen from above, joined at the tail, three rows of solid plates over a heart-shaped shell, two very long front flippers swept back, a narrow head and a hooked beak",
    "Portunus": "two blue swimming crabs seen from above, very wide shells with one long spike at each corner, long thin claws with solid hands, and a last pair of legs ending in solid paddles",
    "Misumena": "two goldenrod crab spiders seen from above, a solid stripe curving down each side of a round belly, two pairs of very long arms held open and two pairs of short legs behind",
    "Pristiophorus": "two longnose sawsharks seen from above, joined at the tail, a long narrow saw with long and short teeth by turns, two whiskers halfway along it and solid pectoral fins",
    "Polyphylla": "two ten-lined June beetles seen from above, solid stripes ruled lengthwise down the wing cases and an open fan of leaves on each side of the head",
    "Bombylius": "two round furry bee flies seen from above, joined at the tail, broad wings held straight out with the front half solid dark and a straight tongue as long as the body",
    "Platymeris": "two assassin bugs seen from above, two solid spots on the back, a small head with great eyes, a curved beak and thick padded front legs",
    "Laticauda": "two sea kraits nose to nose, swimming in waves, solid hoops all the way down and a tail flattened into a solid oar",
    "Alaus": "two eyed click beetles seen from above, two great solid eyespots on a big shield, long tapering wing cases and saw feelers",
    "Graphosoma": "two striped shield bugs seen from above, joined at the tail, two solid stripes down the back, square striped shoulders and a chequered edge",
    "Leptoglossus": "two leaf-footed bugs seen from above, a great flat solid leaf on each long hind leg and a pale band across the folded wings",
    "Bitis": "two Gaboon vipers seen from above, lying in a curve, very fat, a row of solid diamonds down the back, a thin neck and a huge flat leaf-shaped head with two little horns",
    "Alpheus": "two pistol shrimps seen from above, one enormous solid claw cocked open on one side, one thin small one on the other, a jointed belly with solid rings",
    "Latrodectus": "two black widows seen from below, joined at the tail, a huge round belly with one solid hourglass in the middle, eight long legs bent at the knee",
    "Argiope": "two wasp spiders seen from above, a long egg-shaped belly with solid hoops, eight legs held together two by two",
    "Salamandra": "two fire salamanders seen from above, big solid blotches in two rows down the back, a broad flat head, four short legs with splayed toes",
    "Blaberus": "two death's-head roaches seen from above, a wide round shield with a solid mask on it, long folded wings and very long feelers",
    "Dendrobates": "two dyeing poison dart frogs seen from above, joined at the tail, broad solid stripes down both sides of the back joined by a solid bar, back legs folded in a Z",
    "Eupoecila": "two fiddler beetles seen from above, a violin in solid pale lines on the wing cases",
    "Automeris": "two io moths seen from above, wings spread, one great solid eyespot on each hind wing",
    "Histriophoca": "two ribbon seals seen from above, joined at the tail, a broad solid ribbon round the neck and one round the hips, a solid ring on each shoulder with the flipper coming out of it",
    "Saturnia": "two emperor moths seen from above, wings spread, one solid eye on every wing",
    "Eresus": "two ladybird spiders seen from above, joined at the tail, four solid round spots in a square on a round belly, a great square head and eight short thick legs",
    "Eurytides": "two zebra swallowtails nose to nose, long pointed front wings with solid stripes, and a very long straight tail on each hind wing",
    "Astrochelys": "two radiated tortoises side on, joined at the tail, a tall dome of a shell with a solid star of rays spreading down each plate, a blunt head on a stretched neck and legs like posts",
    "Diaethria": "two eighty-eight butterflies with their wings folded, joined at the tail, a bold 88 in a ring on the hind wing and a solid bar across the tip of the front wing",
    "Kallima": "two dead-leaf butterflies with their wings shut, joined at the tail, the wings one pointed leaf on a stalk with a solid rib from stalk to tip and side veins, a thin body and two clubbed feelers in front",
    "Acromyrmex": "two leafcutter ants side on, joined at the tail, a round tail, a pinched waist, a spiny back, elbowed feelers and three legs, and one big solid piece of leaf held up over the back",
    "Xiphias": "two swordfish side on, sword to sword, one tall stiff solid fin close behind the head, a sickle below, a big ringed eye and a solid new moon of a tail",
    "Holstein": "two Friesian cows side on, rump to rump, a long square body on four thin legs with three big solid patches, a heavy head with a dark cheek, an ear, a short horn and a round udder",
    "Dalmatian": "two Dalmatians side on, rump to rump, lean dogs with solid spots scattered over a pale body, a tucked waist, a square muzzle and a dark hanging ear",
    "Lynx": "two lynxes side on, rump to rump, tall cats with long legs on broad feet, scattered solid spots, a solid pointed ruff under the chin and sharp solid ears with a thin brush on each",
    "Pinto": "two painted ponies side on, rump to rump, a high arched neck with a solid standing mane, a long straight face, big solid patches on shoulder, belly and rump, and four long legs with hooves",
    "Markhor": "two markhors side on, rump to rump, a pair of tall straight horns twisted like corkscrews, a solid beard from the chin down to the chest and four short thick legs with hooves",
    "Nasua": "two coatis side on, rump to rump, a tail as long as the body held straight up with solid dark rings, a very long turned-up snout, a small round ear, a dark mask and four short legs",
    "Cardinalis": "two northern cardinals side on, long tails joined, a tall pointed crest, a short thick beak with a solid mask round the foot of it and a solid folded wing",
    "Attacus": "two Atlas moths from above, tail to tail: front wings hooked like a snake's head with an eye in it, a solid three-cornered window in every wing and broad feathered feelers",
    "Sphyraena": "two great barracuda side on, tail to tail: a long straight body, two small back fins far apart and an open jaw full of long teeth",
    "Pandinus": "two emperor scorpions from above, tail to tail: a beaded tail, a broad belly in solid rings, eight bent legs and two enormous solid claws held open",
    "Prionotus": "two sea robins from above, tail to tail: two great fans of fins swept back with a solid border and open rays, three loose fingers in front of each fan and two eyes on top of a broad head",
    "Columba": "two rock pigeons side on, tail to tail: a deep round breast, a small head on a solid collar, and a folded wing with two solid dark bars",
    "Carduelis": "two goldfinches side on, tail to tail: a solid mask round the foot of a sharp cone of a beak, a solid half collar and a wing with one broad solid bar",
    "Cyanocitta": "two blue jays side on, long tails joined: a swept-back crest, a solid necklace from the back of the head round the throat, and a wing and long tail barred across",
    "Troglodytes": "two wrens side on, back to back: very round, a tail cocked straight up, a thin needle of a beak and a wing barred across",
    "Melopsittacus": "two budgerigars side on, long pointed tails joined: a tiny hooked beak tucked into a round face, bars down the back of the head, a solid cheek and a wing of scallops",
    "Charadrius": "two killdeer side on, tail to tail: two solid black bands across a white breast, a round head, a straight beak and long thin legs",
    "Taeniopygia": "two zebra finches side on, tail to tail: a short fat solid beak, a solid round cheek, a breast band and a tail in broad solid bars",
    "Mellivora": "two honey badgers side on, rump to rump: one solid pale cloak from brow to tail with a straight hem, the half below it open, short legs and very long front claws",
    "Alectoris": "two chukar partridges side on, tail to tail: one solid band from the beak through the eye and round the throat, and a row of bold solid bars down the flank",
    "Genetta": "two genets side on, rump to rump: rows of spots along the side and a very long tail in solid rings carried up over the back",
    "Loxia": "two crossbills side on, tail to tail: a big solid beak whose two long hooked tips cross like scissors, a solid folded wing, strong feet",
    "Synchiropus": "two mandarinfish side on, tail to tail: solid bands looped over the side like a maze, two solid back fins, a belly fan and a frog's eye on top of the head",
    "Macrotis": "two bilbies side on, rump to rump: two broad solid leaves of ears, a thin pointed snout, a long hopping foot, clawed digging arms and a black tail with a white crest of hairs",
    "Ceratosaurus": "two Ceratosaurus side on, tail to tail: one tall solid horn on the nose, open jaws with long teeth, a row of short spikes down the back, two great legs and tiny arms",
    "Cephalopterus": "two long-wattled umbrellabirds side on, tail to tail: a solid parasol of a crest leaning forward over the beak and a long thick solid sleeve swinging from the throat",
    "Spatula": "two shoveler ducks side on, tail to tail: an enormous beak that widens to a solid round spoon, a round head with a bright eye and a solid folded wing",
    "Eublepharis": "two leopard geckos from above, tail to tail: a fat carrot of a tail in broad solid rings, a pinch where it joins, a body of round spots and a wide blunt head",
    "Alytes": "two midwife toads from above, back to back: a string of big round eggs wound about folded solid hind legs, two bulging eyes, short front legs turned in",
    "Tiktaalik": "two Tiktaalik from above, tail to tail: a flat pointed crocodile of a head with two eyes on top, a neck, stout front fins bent at the elbow with a solid fringe, and rows of scales",
    "Baryonyx": "two Baryonyx side on, tail to tail: a very long low open snout with small teeth, two arms each with one huge solid hooked claw, two great legs",
    "Psittacosaurus": "two Psittacosaurus side on, tail to tail: a deep round head with a solid parrot's beak and a cheek horn, and a tall row of separate bristles all along the tail",
    "Lambeosaurus": "two Lambeosaurus side on, tail to tail: a big solid crest like the head of a hatchet leaning forward, a solid spike behind it, a long flat duck's bill",
    "Einiosaurus": "two Einiosaurus side on, tail to tail: one huge solid nose horn hooked forward and down, a frill with two long solid spikes standing back, a parrot's beak",
    "Uintatherium": "two Uintatherium side on, rump to rump: solid blunt knobs standing on the head, big at the back and small on the nose, a long solid sabre tooth and four pillars of legs",
    "Kelenken": "two terror birds side on, tail to tail: a gigantic solid beak hooked down at the tip like an axe, a long thick neck, a tiny wing and two long clawed legs",
    "Pterodaustro": "two wading flying reptiles side on, tail to tail: an enormously long beak sweeping up at the end with a comb of close bristles between the jaws, a curved neck, folded wings with the finger spar up behind, thin legs",
    "Saddleback": "two belted pigs side on, tail to tail: one solid band over the shoulders and down the front leg, a solid lop ear hanging forward over the eye, a straight snout ending in a disc, a curled tail, a row of teats",
    "Giardia": "two kite-shaped cells from above, point to point: two great solid eyes side by side, a line down the middle, a solid moustache below them and eight trailing whips, so it looks back at you",
    "Cyclops": "two pond copepods from above, tail to tail: one solid eye in the middle of the front, two long feelers swept out and back, and at the hips two bags of solid round eggs",
    "Euglena": "two long pointed cells, tail to tail: solid green discs scattered through an open body, a larger nucleus, a red spot at the front and one long whip",
    "Nauplius": "two barnacle larvae, tail to tail: a shield with a solid horn at each front corner, one solid eye in the middle and three pairs of rowing legs with hairs",
    "Trochophore": "two spinning-top larvae, point to point: a solid belt round the widest part with hairs standing out at the sides, a tall tuft of hairs on the crown, a solid gut inside",
    "Gypaetus": "a bearded vulture from above: long narrow pointed wings, a solid diamond of a tail, a short beard, and a whole bone with its knobs gripped in both feet behind",
    "Heteroconger": "eight garden eels standing up out of one low solid bank of sand, tall and short by turns, each bent over at the top like a walking stick",
    "Antennarius": "two warty frogfish, tail to tail: a solid lump of a body, a huge mouth turned up at the lip, a rod with a bait over the brow, and fins that are feet with toes",
    "Bipes": "a mole lizard: one long solid ringed body like a worm, a blunt head, and a single pair of broad clawed hands right behind it",
    "Heterocephalus": "a naked mole-rat from above: a plump solid body in folds, two great front teeth sticking out of a broad head, thin limbs and a bare tail",
    "Amphioctopus": "an octopus standing between the two halves of a coconut shell, three solid arms on each side curled over the rims",
    "Sula": "two blue-footed boobies, bill to bill, each with one enormous webbed foot in the air and a solid wing lifted behind",
    "Turdus": "two robins leaning back on their heels with one long ringed worm pulled tight between their bills, the crystal in the middle of it",
    "Ectophylla": "a great ribbed leaf folded into a tent, and four small solid bats asleep under it, head down, ears down, wings folded",
    "Ciconia": "two tall storks bill to bill on one great rough nest of sticks, with a hungry chick on each side of the middle",
    "Pygoscelis": "two Adelie penguins bowing bill to bill over the crystal as if it were a pebble: bright fronts, flippers held back, a nest of solid stones under their feet",
    "Gymnothorax": "a craggy lump of reef with a thick spotted moray eel leaning out of each side of it, crest along the back, jaws wide open and full of teeth",
    "Sapajus": "two capuchin monkeys sitting on one branch, knees up, both reaching for the crystal as if it were a nut, their long tails hanging down and curled",
    "Oryctolagus": "two rabbits nose to nose over one daisy with the crystal at its middle: long solid ears up, round backs, a bright haunch, a long flat hind foot and a puff of a tail",
    "Hyla": "two tree frogs sitting face to face on one lily leaf, straight arms and folded thighs, each with its throat blown up into a solid balloon, the balloons touching at the crystal",
    "Athene": "two burrowing owls on long bare legs, cheek to cheek above the door of their hole, frowning",
    "Saguinus": "a very small monkey with a very large white moustache, holding a branch: the emperor tamarin",
    "Corvus": "two ravens on one bare branch, bill to bill at the crystal, with ragged beards and long folded wings",
    "Elephas": "two elephants side on, brow to brow, their trunks wound together at the crystal: small ears, short tusks, four columns",
    "Macaca": "two snow monkeys up to the chest in a hot spring, cheek to cheek, dark faces in thick bright fur, snow on their heads and steam going up",
    "Pongo": "an old orangutan hanging by both arms from a bough, a small dark face between two great cheek pads, long hair under the arms",
    "Thalarctos": "two polar bears reared up nose to nose on one ice floe, forepaws on each other's shoulders",
    "Galago": "a bushbaby from in front on a bough, two ears like dishes, two eyes like lamps, folded leaping legs, a bushy tail hanging down",
    "Chrysolophus": "two golden pheasant cocks beak to beak, silk crests laid back, barred capes, and barred tails twice as long as the bird",
    "Mesocricetus": "a golden hamster from in front, sitting up on a heap of grain, both cheeks full, a seed in its hands",
    "Mustela": "two stoats reared up nose to nose, long bodies bent like an S, short paws, a separate tip to each tail",
    "Pagophilus": "a harp seal pup from in front, lying on the ice, two great dark eyes, whisker pads, a flipper out to each side",
    "Setonix": "a quokka from in front, sitting up, its mouth turned up at the corners, two very long feet, a small one looking out of the pouch",
    "Nycticebus": "A small animal on a branch with both arms in the air and a dark patch round each enormous eye. It does not want to be picked up.",
    "Propithecus": "A white creature with a black face, caught in the middle of a sideways leap with its arms out. It has somewhere to be, and this is how it gets there.",
    "Callithrix": "A very small monkey on a bough, with a great white fan of hair at each ear and a tail in rings. It heard you some time ago.",
    "Vombatus": "A broad, low animal with an enormous nose, standing in its own front door. It dug the door. You may look at it.",
    "Theropithecus": "A monkey in a great cloak of hair, sitting in the grass, with the shape of an hourglass open on its chest. It is eating the lawn.",
    "Lama": "A tall, woolly animal with a very long neck and ears the shape of bananas, looking straight at you. It will not be going anywhere.",
    "Helarctos": "A small bear standing up like a person, with a crescent on its chest and its tongue all the way out. There was honey. There is still a little.",
    "Harpia": "A very large eagle on a bough with a double crest standing up and feet like a pair of rakes. It has heard something. It was you.",
    "Nyctibius": "A bird with enormous eyes and an even larger mouth, sitting very upright on a broken stump. By day it is the stump. Nobody is fooled now.",
    "Daubentonia": "A shaggy animal with a bat's ears and a beaver's teeth, and on each hand one very long thin finger. It is knocking on the branch.",
    "Otocolobus": "A very furry, very wide cat with its ears out at the sides, sitting with its tail round its feet. It would like you to finish whatever this is.",
    "Alouatta": "A bearded monkey on a bough with its mouth in a great round O. It is saying good morning to the next valley.",
    "Chinchilla": "A ball of fur with great round ears, holding a seed in both hands and looking worried about it. You may not touch it. You want to.",
    "Ateles": "A thin black monkey hanging head down from a bough by its tail, with two very long arms and two very long legs left over. It is choosing.",
    "Desmodus": "A bat walking towards you on its wrists with its wings folded back like a cloak, two teeth and a pleated nose. It only wants a very small amount.",
    "Caracal": "A slim cat sitting very straight, with a long tassel on the point of each ear. It heard that.",
    "Tympanuchus": "A stout bird with two feather horns, its tail in a fan and a great round bag of air on each side of its neck. It is dancing. Do not laugh.",
    "Opistognathus": "A fish standing up in a hole in the sand with enormous eyes and its mouth full of eggs. It cannot answer you at the moment.",
    "Hyalinobatrachium": "A frog seen from below with a window in its belly. You can see its heart, its supper and everything else, and it does not mind.",
    "Ptilonorhynchus": "A bird standing between two walls of sticks with its collection laid out at the door. Nobody lives there. It is for show, and so is he.",
    "Pogona": "A lizard up on its elbows with its mouth open and a great fan of spines round its throat. If you are bigger than it is, it will wave.",
    "Sphynx": "A cat with no coat on, sitting very straight, with enormous ears and a wrinkled brow. It has noticed that you are warm.",
    "Syncerus": "A very large dark animal with its horns grown together across its brow like a helmet. It looks at you as though you owed it money.",
    "Strix": "A tall grey owl on a broken trunk with a face like a dish of rings. It is not looking at you. It is listening to something under the snow.",
    "Chimpanzee": "An animal down on its knuckles with a bare face, a heavy brow and big ears standing straight out. It is choosing a stem.",
    "Acinonyx": "A tall thin cat sitting on a mound with a dark line running down from each eye. It is looking past you, at something three miles away.",
    "Poephagus": "A very large animal in a coat that reaches the ground, with horns like a lyre and a fringe over its eyes. It is waiting for the weather to finish.",
    "Rangifer": "A deer with more antler than deer, a flat shovel over its nose and a pale mane at its throat. Its feet click when it walks.",
    "Husky": "A dog in a dark cap with a bright mask that comes to a point between the eyes. It has something to say, and it is going to say all of it.",
    "Asio": "A very tall thin owl with two long tufts, standing against a branch and pretending to be part of it. It is quite good at it.",
    "Nymphicus": "A small bird on a branch with a tall curling crest and a round spot on each cheek. It knows one tune, and most of it is right.",
    "Psychrolutes": "A great soft fish with a hanging nose and a very wide mouth turned down at both ends. It is not sad. It was fine where it was.",
    "Symphalangus": "A dark ape hanging by both long arms from a branch, singing, with a great round bag blown up under its chin. It carries two miles.",
    "Cystophora": "A fat seal with a great bladder blown up on top of its face and a round balloon hanging out of its nose. This is how arguments are settled.",
    "Anarrhichthys": "A great lumpy head looking out over its own coils with more teeth than will go in its mouth. It is a devoted parent.",
    "Cyclopes": "A very small soft animal standing up on a branch with both fists raised and two great hooks on each. It means it.",
    "Colobus": "A monkey sitting on a branch in a cape of long pale hair, with a pale frame round its face and a brush for a tail. It roars at dawn. They all do.",
    "Bubalus": "A flat wet nose, two eyes, and a pair of horns like a new moon, all standing out of the river. The rest of it is down there somewhere.",
    "Zebu": "A pale cow with a hump standing up behind its head, ears like hanging leaves and a great fold of skin under its chin. It is not going to move.",
    "Tremarctos": "A black bear sitting down with a bright ring round each eye, exactly like a pair of glasses, and a bib. It would like you to come to the point.",
    "Rhinolophus": "A bat with a horseshoe on its face and a spear standing up behind it. It shouts through its nose. You cannot hear it, which is a mercy.",
    "Sharpei": "A dog in a skin two sizes too big, fold over fold, with small sunk eyes and a great soft muzzle. It looks worried. It isn't.",
    "Hamadryas": "A baboon sitting with his hands on his knees in a silver cloak of his own hair. He used to be a god of writing. He has written this down.",
    "Papillon": "A small dog with ears like the wings of a butterfly, fringed all round, and a stripe down its face for the body. It has not flown yet. It is working on it.",
    "Schnauzer": "A square dog with a colonel's moustache, a beard cut straight across and two enormous eyebrows. It has seen your papers. They are not in order.",
    "Larosterna": "A neat grey seabird with a long white moustache, waxed and curled at both ends. It took your fish. It was very polite about it.",
    "Eudyptes": "A small stout penguin with a spiked crown and long loose eyebrows flung out to both sides. It came up the cliff in jumps. It would like to discuss your being here.",
    "Oreamnos": "A white shaggy beast with a beard, black thorns for horns and trousers to the knee, standing on the point of a rock. It has always been there. Do not ask how.",
    "Lycaon": "A painted dog with two enormous round ears, a dark muzzle and a dark line up its forehead. The pack votes by sneezing. Bless you. That was a yes.",
    "Trioceros": "A green slow thing on a branch with three horns, mittens for feet and its tail in a coil. One eye is on you. It wins its fights by leaning.",
    "Hydropotes": "A small deer with round hairy ears, a button nose, and two long fangs that it would rather not discuss. It eats grass. Honestly.",
    "Loddigesia": "A tiny hovering bird trailing two long bare wires with a bright disc at the end of each. He can only keep this up for a few seconds. Watch closely.",
    "Probosciger": "A big black parrot with a ragged standing crest, bare cheeks that blush and a bill that never quite closes. He drums. He takes requests from nobody.",
    "Jacobin": "A pigeon at the bottom of an enormous frilled hood that opens over its head like a shell. It can only see straight ahead. It approves of what it sees.",
    "Polishhen": "A plump hen under a shaggy pompom so big that she cannot see past it. Everything is a surprise. Say hello before you come closer.",
    "Procnias": "A bird with its mouth wide open and three long worms of skin hanging from the top of it. The noise is one note. You will hear it from the next valley.",
    "Ogcocephalus": "A flat fish standing up on its elbows with a horn for a nose and an enormous painted mouth, turned down. It walked here. It is not impressed.",
    "Neoclinus": "A very small fish in a very small shell with a mouth that folds out like an umbrella. The widest mouth keeps the house. You may leave now.",
    "Morelia": "A thick green snake hung over a branch in loops, the same way every day, with its head in the middle. It is waiting for it to get dark.",
    "Cercopithecus": "A monkey with an orange crescent on its brow and a long white beard, sitting so still that it might be a painting of an ambassador. It is hoping that you think so.",
    "Dacelo": "A big flat-headed bird on a branch with a beak like a dagger. It looks very serious. In a moment it is going to laugh, and so will all the others.",
    "Keeshond": "A dog with a ruff as big as itself and pale rings round its eyes, like somebody looking up from a newspaper. It is watching the boat for you.",
    "Archosargus": "A striped fish that has come straight up to you to show you its teeth. They are square and even and white, and they are exactly like yours.",
    "Frenchie": "A small square dog with ears like a bat and a nose that has been pushed in. It is making a noise like a very old engine. It is quite happy.",
    "Scottishfold": "A cat with a perfectly round head and its ears folded down like a cap. Its eyes are enormous. It has been looking at you since before you came in.",
    "Chihuahua": "A very small dog with ears like sails and eyes like lamps. It is trembling. It has never once in its life thought of itself as a small dog.",
    "Valais": "A sheep made of long white curls, with corkscrew horns and no face, only a dark place with two eyes in it. It is very pleased to see you.",
    "Doberman": "A tall black dog with sharp ears, of which you can see only the marks: two brows, a muzzle, two triangles on the chest. It has not moved. It has seen you.",
    "Nubian": "A tall goat with a Roman nose and ears that hang down past its chin. It is telling you about its day. If you walk off it will scream.",
    "Bernese": "A very large black dog with a white blaze, rust eyebrows and a white cross on its chest. It has come to lean on you. You will have to stand still.",
    "Tuxedo": "A black cat in a white shirt front and white gloves. It has been ready for some time. It would like to know who is in charge of the kitchen.",
    "Boston": "A small black dog in a white shirt front and white socks, with very large round eyes. It has come to the door to see who you are. You may come in.",
    "Silenus": "A black monkey with a silver mane all the way round its face, like a sunflower gone dark in the middle. It yawns at you. It is showing you its teeth.",
    "Selenarctos": "A black bear with ears like a toy's and a white crescent moon on its chest. It has stood up to roar at you. It is really much more interested in the fruit.",
    "Dutch": "A rabbit painted white in front and dark behind, with a white wedge between two dark cheeks. It is holding quite still. Its nose has not stopped once.",
    "Pulsatrix": "A dark owl in white spectacles. It has turned its whole head to look at you over them. It is waiting for you to explain.",
    "Pteronura": "A very large dark otter, standing up out of the river with a fish in its hands. The pale marks on its throat are its name. It is showing you, so you will know it next time.",
    "Skye": "A long low dog behind two curtains of its own hair, with a skirt down to the ground. It has decided to wait here for somebody. It is prepared to wait.",
    "Vanner": "A black and white horse with a great deal of hair at both ends. It used to pull a whole house at a trot, with the kettle on.",
    "Potbelly": "A small round pig whose forehead has slid down over its eyes. It steers by nose. Its belly arrives slightly after the rest of it.",
    "Silkie": "A hen that has come out as a cushion. It cannot fly and does not seem to mind. If you leave anything round lying about, it will sit on it.",
    "Pacos": "A long neck with a haircut on top. It is humming because it has seen you and has not decided yet. Stand to one side of it.",
    "Samoyed": "A white dog that smiles all the time. It is very warm to lean on, and it knows. It would like to help with the reindeer.",
    "Beagle": "A small hound with soft ears and a very good nose. The nose is in charge. It has smelt something wonderful, and it was yours.",
    "Southdown": "A very small round sheep with a smile. It will mow your vineyard and is too short to take the grapes. It would take them if it could.",
    "Rupicapra": "A mountain goat-antelope with two black hooks on its head and a striped face. It is standing on something the size of a coin. It is quite comfortable.",
    "Otocyon": "A small masked fox underneath two very large ears. It is listening to a beetle, which is under the ground and thinks it is safe.",
    "Cavalier": "A small silky dog with enormous eyes. It has no work to do and does it very well. Sit down for a moment and see.",
    "Vultur": "A very large black bird with a white scarf, a bare head and fingers on the ends of its wings. It holds them open and waits for the air to do something.",
    "Taxidea": "an American badger from in front: one thin white line up a dark face, white cheeks, round ears and five long claws on each paw",
    "Pecari": "a collared peccary from in front: a bristly crest, a flat round snout and a pale collar round dark shoulders",
    "Lagopus": "an Arctic fox from in front: a broad white head with short round ears, small dark eyes and a huge tail wrapped round it",
    "Potamochoerus": "a red river hog from in front: a white crest and long white tassels on its ears round a dark masked face",
    "Tamandua": "a collared anteater standing up from in front: a long thin snout, a dark vest over a pale body and big curved claws",
    "Alcelaphus": "a hartebeest from in front: a very long narrow face and horns that go out, forward and back up",
    "Pygathrix": "a red-shanked douc from in front: a white face and beard, a dark body, white forearms and bright shins",
    "Barbatus": "a Bornean bearded pig from in front: a long thin face inside a great ragged pale beard",
    "Bedlington": "a Bedlington terrier from in front: a tall woolly topknot, tasselled ears and a long face with a big dark nose",
    "Bordercollie": "a border collie from in front: a white stripe down a black face, folded ears and a ragged white ruff",
    "Angoragoat": "an Angora goat from in front: sweeping horns, drooping ears and long ringlets down to the ground",
    "Pekingese": "a Pekingese from in front: a flat dark face, long feathered ears and a coat to the ground",
    "Borzoi": "a borzoi from in front: a very long narrow head, a deep chest hung with silk and long thin legs",
    "Boergoat": "a Boer goat from in front: a dark head with a white blaze, long hanging ears and a heavy white body",
    "Brahma": "a Brahma cock from in front: a striped collar, a huge round pale body and feathered trousers down to the toes",
    "Suffolk": "a Suffolk sheep from in front: a bare black face and long black ears in a round white fleece, on thin black legs",
    "Saluki": "a saluki from in front: a narrow gentle face between long silky ears, a slim smooth body and long legs",
    "Madoqua": "a dik-dik from in front: a tuft between two tiny horns, huge ringed eyes and a long soft nose",
    "Damaliscus": "a bontebok from in front: a white blaze pinched between the eyes, lyre-shaped horns and white socks",
    "Acryllium": "a vulturine guineafowl from in front: a tiny bald head on a thin neck over a cape of long striped feathers",
    "Kobus": "a waterbuck from in front: tall curved horns, a white bib and a white streak over each eye",
    "Tetracerus": "a four-horned antelope from in front: two tall spikes and two short ones, and big rounded ears",
    "Anodorhynchus": "a hyacinth macaw from in front: a huge dark hooked beak with a bright crescent on each side, and a long tail",
    "Antilocapra": "a pronghorn from in front: horns with one prong each and two white bands across a dark throat",
    "Capreolus": "a roe buck from in front: short antlers with three points, very large ears, a black nose and a white chin",
    "Parus": "a great tit from in front: white cheeks on a black head and a black stripe down a pale breast",
    "Leontopithecus": "a golden lion tamarin from in front: a silky mane right round a small bare dark face",
    "Spheniscus": "a Magellanic penguin from in front: a white band from the eye round to the chin and two dark bands on the chest",
    "Pyrrhula": "a bullfinch from in front: a black cap down to a stubby beak over a huge round breast",
    "Suricata": "a meerkat standing guard from in front: dark patches round the eyes, a long upright body and thin arms hanging",
    "Diana": "a Diana monkey from in front: a white bow over the eyes, a short pointed white beard and a white bib",
    "Melursus": "a sloth bear from in front: a wild shaggy ruff, a long pale muzzle, a white Y on the chest and sickle claws",
    "Antarcticus": "a chinstrap penguin from in front: a white face under a black cap and a thin black line under the chin",
    "Cirrhata": "a tufted puffin from in front: long pale plumes from the eyes, a huge grooved beak and an all-dark body",
    "Aegithalos": "a long-tailed tit from in front: a round fluffy white ball with dark brows and a very long thin tail",
    "Panurus": "a bearded reedling from in front: a drooping dark moustache on each side, doing the splits between two reeds",
    "Lophophanes": "a crested tit from in front: a tall pointed crest, a dark line curling behind each cheek and a small black bib",
    "Pithecophaga": "a Philippine eagle from in front: a fan of long pointed crown feathers, a deep hooked beak and long claws",
    "Nyala": "a nyala bull from in front: horns bowed like a lyre, a white chevron between the eyes, a shaggy fringe and thin white stripes down dark sides",
    "Eolophus": "a galah from in front on a wire: a low pale crest, a round hooked beak and dark wings against a bright breast",
    "Boselaphus": "a nilgai bull from in front: two very short horns, two white spots stacked on each cheek, a white bib and white bands on the legs",
    "Cyanistes": "a blue tit from in front on a twig: a pale band round a dark cap, a dark line through each eye and a dark streak down a bright breast",
    "RoughCollie": "a rough collie from in front: a very long narrow pale face, ears tipped over at the ends and an enormous ruff",
    "Aepyceros": "an impala ram from in front: long thin horns bent like a lyre, a dark patch on a pale brow and a slim body on long legs",
    "Haliaeetus": "a bald eagle from below, soaring: a bright head and a bright tail on dark wings with fingered tips",
    "Papua": "a gentoo penguin from in front: a white band over a dark crown, a dark throat and a bright front",
    "Saxicola": "a stonechat cock from in front: a dark hood, a white patch on each side of the neck and a bright breast",
    "Ararauna": "a blue-and-yellow macaw from in front: a bare white face with thin lines, a dark throat band and a bright breast",
    "Mainecoon": "a Maine Coon cat from in front: tall tufted ears, a square muzzle and an enormous ruff",
    "Histrionicus": "a harlequin duck drake from above: a dark duck with white crescents, dots, bars and stripes as if painted on",
    "Elanoides": "a swallow-tailed kite from below: a white body and wing lining, dark flight feathers and a deep forked tail",
    "Xema": "a Sabine's gull from above: a dark hood and wings cut into three triangles, dark, white and grey",
    "Arenaria": "a ruddy turnstone from above, flying: a white stripe down the back, one on each shoulder and a long white bar down each dark wing",
    "Phaethon": "a tropicbird from above: a white bird with a dark slanting bar on each wing and two very long tail streamers",
    "Terathopius": "a bateleur from below: a black body, broad white wings edged in black and hardly any tail",
    "Milvus": "a red kite from below: a pale window near each wing tip and a long forked tail",
    "Tichodroma": "a wallcreeper from above, wings spread: broad round wings with a glowing panel and two rows of bright spots",
    "Plectrophenax": "a snow bunting cock from above, flying: a white bird with a black back and black wing tips",
    "Agelaius": "a red-winged blackbird from above, flying: an all dark bird with one bright patch on each shoulder",
    "Trigonoceps": "a white-headed vulture from below, soaring: a white head, a black chest and a white panel along the rear of each inner wing",
    "Gypohierax": "a palm-nut vulture from below: a white head and body, a great white block at the end of each wing and a short black tail with a white end",
    "Tadorna": "a shelduck from above, flying: a dark head, a bright band round the breast and white forewings",
    "Caracara": "a crested caracara from above, flying: a black cap over a white neck, a white window at the end of each dark wing and a long white tail with a black band",
    "Oenanthe": "a wheatear from above, flying: a white rump and a white tail with a dark letter T on it",
    "Dendrocopos": "a great spotted woodpecker from above: a white patch on each shoulder and rows of white spots on dark wings",
    "Setophaga": "an American redstart cock from above, fanned: a bright band on each dark wing and two bright panels in a fanned tail",
    "Leucogaster": "a brown booby from below: a dark head and neck cut off in a straight line from a white belly, and white wing linings",
    "Bucephala": "a bufflehead drake from above, flying: a great white patch over the back of a big dark head and a white band on each wing",
    "Chlidonias": "a white-winged tern from below: a coal black body and front of the wing, bright flight feathers and a bright forked tail",
    "Pluvianus": "an Egyptian plover from above, flying: white brows that meet at the nape and a slanting black band across white wings",
    "Chordeiles": "a common nighthawk from below: one bright bar across each long bent wing near the tip and a white chevron on the throat",
    "Chrysaetos": "a young golden eagle from below, soaring: a white window in each dark wing and a white tail with a black band",
    "Tyrannus": "a scissor-tailed flycatcher from below: a small pale body and two enormously long tail feathers open like scissors",
    "Abdimii": "an Abdim's stork from below, soaring: a dark head and neck, a white belly and white wing linings with dark flight feathers",
    "Mimus": "a northern mockingbird from above, flying: a white patch in each round wing and a long dark tail with white sides",
    "Senator": "a woodchat shrike from above, flying: a bright crown inside a black mask, a white oval on each shoulder and a long black tail",
    "Ceryle": "a pied kingfisher from below, hovering: a long black dagger of a bill, two black bands across a white breast and white wings",
    "Tachymarptis": "an alpine swift from below: long dark wings bent like a scythe, a white throat and a white belly",
    "Morus": "a northern gannet from below, flying: a white body pointed at both ends and long white wings with solid black tips",
    "Balearica": "a grey crowned crane in flight: a fan of bristles round the head, a long pale neck and white forewings with dark fingers",
    "Macrodipteryx": "a pennant-winged nightjar from below: a white band on each dark wing and a long white pennant streaming from it",
    "Hydrophasianus": "a pheasant-tailed jacana from above, flying: a white head, wide white wings on a dark body and a long dark tail",
    "Terpsiphone": "a white paradise flycatcher from above: a black head, a white body and two white ribbons of tail far behind",
    "Aglaiocercus": "a long-tailed sylph, a hummingbird, hovering: a glittering body, narrow dark wings and two long bright tail feathers",
    "Vidua": "a pin-tailed whydah from above: a small bird with a white collar, white shoulders and four immensely long thin tail feathers",
    "Oceanites": "a Wilson's storm petrel from above: an all dark small seabird with one broad white rump and a pale bar on each inner wing",
    "Semioptera": "a standardwing bird of paradise from in front: two long white plumes from the bend of each wing and a bright breast shield",
    "Enicurus": "a white-crowned forktail from above: a white crown, one white bar down each wing, a white rump and a very long forked tail with white steps",
    "Urocissa": "a red-billed blue magpie from above: a white nape stripe on a black head and a very long tail stepped with white tips",
    "Xanthocephalus": "a yellow-headed blackbird from below: the whole head and breast one bright hood, the rest black with a white patch at the bend of each wing",
    "Colaptes": "a northern flicker from below: a dark half moon on the breast, a belly of round spots, and wings and tail lit gold",
    "Florisuga": "a white-necked jacobin from above: a dark hood, a white crescent on the nape and a fanned white tail",
    "Willet": "a willet from above: a plain bird until it opens its wings, and then one broad white band down each",
    "Cornix": "a hooded crow from above: a whole bright back between a black hood, broad black wings and a black fan of a tail",
    "Ocreatus": "a booted racket-tail from below: a glittering throat, a white puff at each leg and two long bare wires that cross and end in round paddles",
    "Uropsalis": "a lyre-tailed nightjar from above: a pale collar and two enormous tail feathers that bow out and come in again to pale tips",
    "Cepphus": "a black guillemot from above: a coal black bird with one big white oval on each wing",
    "Nymphalis": "a mourning cloak butterfly from above: four dark ragged wings inside one broad pale border, with two pale marks on the front edge",
    "Danaus": "a monarch butterfly from above: bright panes between dark veins and a dark border dotted with white",
    "Morpho": "a blue morpho from above: four huge wings each almost filled by one bright sheet, inside an even dark border",
    "Sarcoramphus": "a king vulture from below, soaring: a whole white belly, wings white in front and black behind, and a small bright head on a dark ruff",
    "Hyalophora": "a cecropia moth from above: feathery feelers, a pale crescent in each of four round wings and one pale band outside them",
    "Hyles": "a white-lined sphinx moth from above: one pale stripe down each long swept-back wing and a stout striped body",
    "Chrysiridia": "a Madagascan sunset moth from above: bright bars across dark front wings, a wide bright patch on each back wing and a comb of six uneven tails",
    "Hemaris": "a hummingbird clearwing from above: clear wings in a solid border, a fat furry body with one dark belt and a broad fan of a tail",
    "Greta": "a glasswing butterfly from above: clear wings that are only frames and thin veins, with one bright slanting bar near each front tip",
    "Pterophorus": "a white plume moth from above: a slim T whose wings are split into bright feathers",
    "Pieris": "a cabbage white from above: broad pale wings with dark tips and dark spots, and thin clubbed feelers",
    "Gonepteryx": "a brimstone butterfly from above: plain pale wings, each ending in one sharp point like a leaf",
    "Ourapteryx": "a swallow-tailed moth from above: wide pale sharp-cornered wings ruled with two slanting lines, and one short tail on each back wing",
    "Gaurus": "a gaur from in front: a pale bulging brow between thick upturned horns, a dark face, huge dark shoulders and four white stockings",
    "Obscurus": "a dusky leaf monkey from in front: a white ring round each eye, white lips, a pale belly and a long hanging tail",
    "Racka": "a Racka sheep from in front: straight corkscrew horns in a V, a pale forelock over a dark face and a long shaggy fleece",
    "Addax": "an addax from in front: winding horns, a white cross over the nose, a pale body and wide hooves",
    "Malinois": "a Belgian Malinois from in front: tall pointed ears, a black mask up to the eyes, pale brow, cheeks, chest and legs",
    "Fantail": "a white fantail pigeon from in front: a full round fan of tail feathers behind a round puffed-out chest and a very small head",
    "Rottweiler": "a Rottweiler from in front: a pale spot over each eye, small folded ears, pale cheeks, two pale chest marks and pale feet on a wide black dog",
    "Nyctea": "a snowy owl from in front: a smooth round white head, slanted dark eyes, short dark bars down both sides and big feathered feet",
    "Shiba": "a black and tan Shiba from in front: two pale eyebrow spots, broad pale cheeks, thick upright ears and a pale chest",
    "Hereford": "a Hereford bull from in front: a broad white face with a curly poll, short horns turned down, and a white bib on a dark body",
    "Lionhead": "a lionhead rabbit from in front: a ragged mane all round a small face, two upright ears and a small round body",
    "Zoea": "two crab larvae side on, tail to tail: a round open helmet with one huge solid eye, a long solid spike curving up from the back and another down from the nose, a thin jointed tail and feathery rowing legs",
    "Didinium": "two barrels with snouts, back to back: a solid cone of a snout, two belts of hairs standing out at the sides and a solid nucleus like a horseshoe",
    "Noctiluca": "two great open balloons, dents outward: a solid knot at the dent with threads running from it to the skin all round like the ribs of an umbrella, and one curling tentacle",
    "Highland": "two Highland cows tail to tail: great solid horns swept out and up, a solid fringe hanging over the eyes, long hair hanging from the belly and short stout legs",
    "Asinus": "two donkeys tail to tail: two very long solid ears standing up, a stiff short mane, one stripe down the shoulder and thin straight legs",
    "Skua": "Broad bent wings with one bright pane in each, a deep hooked bill, and two long points in its tail. That was your dinner.",
    "Waxwing": "A swept crest, a dark mask, and a drop of wax on the end of every inner feather. They come for the fruit and leave together.",
    "Starling": "A small quick dart with three-cornered wings, covered in points of light. One is a flicker. Ten thousand are weather.",
    "Siphon": "A clear float with a crimped sail, and a curtain of coiled lines behind it. You notice it after you have crossed the strings.",
    "Minnow": "Three small silver fish in close order, one ahead and one at each shoulder, turning as one.",
    "Tiger": "Stripes that close in from both flanks, a wide pale face, and a long ringed tail that is still thinking about it.",
    "Ram": "Two ridged horns curled all the way round, and a thick coat behind them. It backs up first.",
    "Hippo": "A mouth wider than the rest of its face, with tusks in it, on a body like a barrel. Do not get between it and home.",
    "Sloth": "Four long arms, three hooks on each, and a coat hanging in strands. It will get there.",
    "Bear": "A great hump of shoulder, round lobes, and five long claws to a paw. It was here first.",
    "Giraffe": "A small face with two knobs, at the end of a neck as long as the rest of it, patched all the way down.",
    "Raccoon": "A dark mask across a pointed face, clever hands, and a fat tail of rings. Count your crystals.",
    "Beaver": "Two long front teeth, webbed paddles, and a tail like the blade of an oar. It has plans for this place.",
    "Rhino": "A great horn, a small one behind it, and a body in plates. It has chosen a direction.",
    "Anteater": "A face drawn out into a long thin tube, hooked hands, and a tail like a great broom.",
    "Lion": "A face in the middle of a great ring of tufts, on a long low body with a tassel behind. It is not in a hurry.",
    "Pelican": "A bill as long as its body with a full bag under it. It looks absurd until it opens its wings.",
    "Hare": "Two ears as long as its body, over haunches folded like springs. Look away and it is gone.",
    "Scallop": "A ribbed fan with a waved rim and a fringe of feelers. It claps, and it flies.",
    "Owl": "Two great round lamps under two tufts, and its wings folded. It has been awake all along.",
    "Dumbo": "A soft bell with two great round flaps, two big lamps, and a skirt that ends in eight curls. Weightless, and a long way down.",
    "CaveFish": "No sight, and no need of it. Long feelers ahead, wide walking fins, and ribs that show through its skin.",
    "Ladybird": "Two spotted half shells, thrown open, and wings too big for them. It is always just leaving.",
    "Porcupine": "A small mild face at the front of an enormous opinion.",
    "Mantid": "A three-cornered face, a neck like a stalk and two folded blades. All the rest of it is patience.",
    "Peafowl": "A small neat bird towing a wheel of eyes. It knows exactly how much room it takes up.",
    "Fennec": "Two enormous ears, a small sharp face between them, and a brush that arrives a moment later. It heard you an hour ago.",
    "Cobra": "A hood like an open hand, and a long smooth argument behind it.",
    "Scarab": "A round armoured beetle with a rake for a brow, rolling the whole world along behind it.",
    "Firefish": "A small stout fish in the middle of a burst of quills. It hangs perfectly still, because nothing has ever made it move.",
    "Manis": "A walking pine cone, scaled from its brow to the end of its tail, with two digging claws and a tongue like a loose thread.",
    "Gorgon": "Five arms that fork and fork until the ends are lace. It opens like a bowl and closes on whatever drifts in.",
    "BoneSnake": "A long skull, a string of beads and more ribs than it can count, going about its business without the rest of the snake.",
    "Phage": "A faceted lantern on six jointed stilts, with a needle underneath. Small, exact and not on your side.",
    "Vorticella": "A bell with a beating fringe on a long coiled spring. Come too close and the spring snaps shut.",
    "Tripos": "One armoured cell with a long straight horn and two curved ones, turning slowly as it drifts.",
    "Krill": "A small combed swimmer with rows of feathered oars and long streaming feelers. It is happiest as one of thousands.",
    "Samara": "Two veined wings joined at the seed they carry. It spins, and it never quite lands.",
    "Umbrel": "A woven hood under an umbrella of long arms. It opens, snaps shut, and trails its curls behind it.",
    "Butterfly": "Two great painted sails and a pair of curled feelers. A few slow beats, then a long drift.",
    "Marlin": "A bill like a rapier, a swept sail and a crescent for a tail. A spear that has to be thrown well.",
    "Firefly": "A soft beetle with its wing cases thrown open and a caged lamp for a tail. It blinks, and somewhere another one blinks back.",
    "Eel": "A long muscle with two small fins at the neck and one great one that runs round the end of its tail and never stops.",
    "PeacockSpider": "A tiny square-faced hunter with two great lenses and no web. It throws open a painted fan behind it and dances.",
    "Hummingbird": "A needle of a bill, a bead of a body and wings too quick to see. The only thing here that can stop.",
    "Hornet": "A waist like a thread, a fat banded pod and a sting exactly where you expect it. One is a warning.",
    "Turtle": "A sea turtle in flight: a shell domed on both sides and two long flippers that beat together. Slow, steady and far.",
    "TreeFrog": "A tree frog with a round pad on every toe and long hind limbs folded under it. It gathers, kicks and hangs in the air.",
    "Gecko": "A gecko flat on a wall: four hands with every toe spread and a fat banded tail. Every side is up.",
    "SugarGlider": "A small face, a square sail of skin from wrist to ankle, and a plume of a tail. All glide.",
    "Harvestman": "A bead of a body slung between eight long thin limbs, every knee held high. It bobs when it stops.",
    "Jerboa": "A desert mouse at the top of its leap: ears longer than its face, limbs like springs, and a flag at the end of its tail.",
    "FrilledLizard": "A slender lizard in a great ribbed ruff, thrown open. A small thing pretending, very well, to be a large one.",
    "WhipSpider": "A flat shield, two spined arms folded like a gate, and feelers three times its length. It touches you before you see it.",
    "Toucan": "A bill almost as big as the bird that follows it, short round wings and a long square tail. Flap, flap, dip.",
    "Flittermouse": "A bat with ears as long as its body and scalloped wings on long fingers. It hears all round and turns on a coin.",
    "BarnOwl": "A great heart of a face with two round lamps in it, between two broad soft wings. Slow, silent, and it sees far ahead.",
    "Ant": "Three beads on a thread: open jaws, bent feelers, six quick limbs and a great striped bulb. Best in a crowd.",
    "Olm": "A pale blind cave salamander: feathered gills, tiny limbs, and a body that goes on and on. Slow and sure.",
    "Stag": "A deer in full leap, wearing a crown wider than he is long. He gathers, throws himself forward and hangs there.",
    "Sidewinder": "A horned viper that throws itself along in loops, a diamond-backed body behind an arrow of a head, and a rattle.",
    "Tumbleweed": "An open ball of thorny twigs with a light caught in it, that never stops rolling. Harmless until you meet its sting.",
    "Deathstalker": "A scorpion seen from above: two great pincers held wide, eight limbs, a tail of beads and its needle.",
    "Octopus": "Eight arms round a soft head, that crawls, jets and curls. Untested: each element is its own body.",
    "Diadem": "A sea urchin, a ball of long needles that whips the longest at what comes near. Untested: each element is its own body.",
    "Spanish Dancer": "A sea slug that is all skirt: a wide ruffled mantle that swims by a wave running down its hem, "
                      "two ringed horns ahead, a flower of gills behind. Each element is its own body.",
    "Lantern": "A lit comb jelly: eight rows of beating combs round a woven body, two long stinging lines behind. "
               "The smoothest swimmer here and quick to turn; it lunges. Each element is its own body.",
    "Ammon": "Twin coiled shells either side of its heart, like a ram's horns, with six stinging feelers between. "
             "It swims in jets: a kick, then a glide it turns in. Each element is its own body.",
    "Nettle": "A woven bell that swims in pulses, eight stinging tendrils hanging from its rim and four frilled arms "
              "beneath. It eats on every side and whips a vessel anywhere inside its tendrils. Each element is its "
              "own body.",
    "Rootvole": "A burrower grown from woven wire: a three-vane auger bores ahead of its crystal and three spade lobes dig behind. It shoves forward in bores and whips its feelers. Untested: each element is its own body.",
    "Glasscud": "A herd grazer whose body is four flared glass bands with light between them. Slow and steady, it eats a wide swath as it rolls through. Untested: each element is its own body.",
    "Plowsnout": "A pack grazer with a two-share plough for a snout and a harrow of tines behind. Quick and low, it shoves a lane open and whips the harrow. Untested: each element is its own body.",
    "Wisp": "A drifting veil: three gauze ribbons spiral round its crystal like a scarf in the wind, each ending in a fringe. Untested: each element is its own body.",
    "Whale": "A vast slow filter feeder whose whole front is a mouth, with a long taper and a fluke. It lunges through a swarm. Untested: each element is its own body.",
    "Spore": "A sluggish cloud of fuzzy puffballs round its crystal, trailing wisps of spore. It barely moves. Untested: each element is its own body.",
    "Weaver": "A slow hunter whose body is its web: a wheel of spokes with rings of thread spread across its path. Untested: each element is its own body.",
    "Salp": "A wheel of clear jet-pulsing barrels linked round one short hub. It swims in pulses. Untested: each element is its own body.",
    "Beetle": "An armoured grazer shut inside two great ridged shells. Slow to start, slow to turn, hard to stop. Untested: each element is its own body.",
    "Heron": "A wading hunter with a spear bill straight ahead and three tall stilt spars thrown wide. It waits, then stabs. Untested: each element is its own body.",
    "Copepod": "A teardrop drifter held between two enormous sideways feelers; it hangs still, then jumps. Untested: each element is its own body.",
    "Tern": "A light white grazer of the open water: narrow swept wings, a dark cap, a dagger of a bill and a tail drawn out into two streamers. Untested: each element is its own body.",
    "Swift": "The sprinter of a murmuration: a short cigar of light with three crescent blades and a forked tail. Untested.",
    "Dragonfly": "A tandem-winged darter: four glassy vanes across a bright hub and a long straight tail. It hangs, then dashes. Untested.",
    "Spindle Swifts": "A flock of swifts in twin whirlpools spinning against each other, trading birds through the waist. Release several.",
    "Kite Tail": "A flock of dragonflies: a dense head chasing a lure and a long tail that replays the head's path. Release several.",
    "Hourglass Swarm": "A flock of terns that parts round a vessel like an hourglass, then pours back into one. Release several.",
    "Flashburst": "A school of QuadFish: a tight silver ball that bursts outward from a vessel, then snaps back. Release several.",
    "MossCampion": "An untested alpine plant: A tight hemispherical dome dotted with flowers: many short tips fanned wide, a small whorl at every node and a flower crown on each tip. Each element is its own plant.",
    "Saxifrage": "An untested alpine plant: A mound of small rosettes: five short stalks fanned out, each opening a cupped rosette of seven leaves at every node. Each element is its own plant.",
    "Llareta": "An untested alpine plant: A lumpy noise-displaced dome mat: dense low forking with stubby jittered prisms and no whorls, wandering in every direction. Each element is its own plant.",
    "Haircap": "An untested alpine plant: A field of thin stalks with capsules: nine hair-fine upright stalks, a sparse pair of scales every second node and a capsule on top. Each element is its own plant.",
    "StarMoss": "An untested alpine plant: Stalks topped with six-armed stars: six bare upright stalks, each ending in one flat six-leaf star. Each element is its own plant.",
    "PixieCup": "An untested alpine plant: Goblet stalks: four upright stalks, each flaring into a cup of nine leaves pitched steeply up. Each element is its own plant.",
    "MapLichen": "An untested alpine plant: A thin crust spreading over a boulder: tips run out sideways, fork often and lay broad flat plates, so the plant is a sheet rather than a mound. Each element is its own plant.",
    "BeardLichen": "An untested alpine plant: Hanging strands from a twig: one short twig that forks into long thin strands, every one drooping away from the growth axis. Each element is its own plant.",
    "ReindeerLichen": "An untested alpine plant: A recursive branching cushion: five stems that fork and fork again at narrow angles, tapering every generation. Each element is its own plant.",
    "RockJasmine": "An untested alpine plant: A phyllotaxis dome of florets: nine short shoots fanned into a dome, a small whorl at every node turned by a near golden twist and a floret crown on every shoot. Each element is its own plant.",
    "RockTripe": "An untested alpine plant: A wavy leathery disc on a stub: a stub of three segments carrying one wide disc of seven broad jittered blades held almost flat. Each element is its own plant.",
    "GlacierMouse": "An untested alpine plant: A free-rolling moss ball: fourteen tips thrown out on every side of its axis, wandering and wearing small whorls, so the plant is a fuzzy puff. Each element is its own plant.",
    "GiantKelp": "An untested reef plant from the NCA lab: A tall swaying stipe with alternating golden blades: one thin stalk ten nodes high, one broad flat blade at every node, each turned almost half a turn from the last. Each element is its own plant.",
    "VeilLantern": "An untested glowing fungus from the NCA lab: A small cap with a lace skirt hanging below it: three rings of ten thin strands pitched steeply down, widening as they go. Each element is its own plant.",
    "Peacock": "A fan of eyed feathers in one plane: fifteen bare stalks side by side, each opening one round eye that faces the way the fan faces. Each element is its own plant.",
    "Thistledown": "A ball of seeds on hair-fine stalks: forty-four shoots spread over a whole sphere, each ending in an open cup of seven bristles. Each element is its own plant.",
    "Anemone": "A crown of tentacles round an open mouth: thirty shoots leaning out all round, each curling back up and ending in a small open star. Each element is its own plant.",
    "Quill": "One feather: a bare quill, then a vane of paired barbs that swells and closes to a point, bowing back at its tip. Each element is its own plant.",
    "Fiddlehead": "A young fern: a thick stem that leaves the ground straight and winds up into a coil, small leaves standing out in pairs on both sides. Each element is its own plant.",
    "Snowflake": "A flat six-armed crystal: every arm carries the same side branches, longest near its middle, and the hub stands open. Each element is its own plant.",
    "Rose": "A garden rose: petals a golden angle apart, cupped round the light with their lips rolled back, on a thorned stem with two leaves. Each element is its own plant.",
    "BrainCoral": "A brain coral: a dome of walls that wind and never cross, lit from inside. Each element is its own plant.",
    "LanternCap": "A glowing mushroom: a round cap over a wheel of tall gills, lit from inside, on a stem with a torn ring. Each element is its own plant.",
    "GreatCap": "The great glowing mushroom of Gill Hall: a broad scaled dome over three rings of gills, on a tall fluted stem with a skirt. Each element is its own plant.",
    "LatticeCage": "A basket stinkhorn: a round open cage of thick ridged bars with its crystal hanging in the middle. Each element is its own plant.",
    "Morel": "A glowing morel: a tall hollow egg of honeycomb pits between thin standing walls, on a pale stem. Each element is its own plant.",
    "Trumpet": "A glowing chanterelle: a deep ruffled funnel to fly into, ridges down its outside and the light in its throat. Each element is its own plant.",
    "DevilsFingers": "An octopus stinkhorn: six studded arms that rise from a split egg, arch over and curl at the tips. Each element is its own plant.",
    "Pagoda": "A tiered fungus: four caps with hanging fringes on one stem, wide at the foot, the light cradled on the spire. Each element is its own plant.",
    "GhostBells": "A tuft of little glowing bells on long bowed stems, each at its own height, over one lit foot. Each element is its own plant.",
    "ShelfStair": "Bracket fungi: half-moon shelves winding up a hollow trunk like a stair, the light inside the trunk. Each element is its own plant.",
    "Earthstar": "An earthstar: a paper globe with a pursed mouth on six rays that curl back under it. Each element is its own plant.",
    "VenusBasket": "A glass sponge: a woven basket you can dive into, ledges winding up its outside, its crystal in the foot. Each element is its own plant.",
    "TwinHelix": "Two strands wound round one line with a rung at every step; it climbs, then leans over. Each element is its own plant.",
    "SeaFan": "A lace fan: thick limbs dividing into twigs in one plane, spread square to the current, with two windows in it. Each element is its own plant.",
    "Aurora": "A folded curtain of light: ribbons standing on a winding runner, with a gate at the crystal. Each element is its own plant.",
    "Lotus": "An open lotus: sixteen broad petals over a bowl, the inner ones standing and the outer ones lying back. Each element is its own plant.",
    "Conifer": "A pine cone: broad scales in two sets of spirals, each lapping the one above. Each element is its own plant.",
    "Diatom": "A round glass shell, flat: spokes from an open hub, tied by rings that widen to the rim. Each element is its own plant.",
    "Navicula": "A glass boat: one straight keel with ribs either side, closing to a point at both ends. Each element is its own plant.",
    "Frogspawn": "A clear egg: a hollow ball of flat stars standing round its crystal, mostly windows. Each element is its own plant.",
    "Radiolarian": "A glass globe with a smaller globe inside it, both hung on needles that run out from the crystal. Each element is its own plant.",
    "Bee": "A pollinator. It eats no plants: it makes the plants it visits, of every colour, grow faster. Released "
           "on its own it pollinates wherever it is; predators hunt it.",
    "Gyroid Topiary": "A clipped gyroid specimen for garden beds: 30-prism tiles with smaller leaves in "
                      "Mass slabs, a colony that stops at eight instead of sprawling into a lattice.",
    "SchwarzP Topiary": "A clipped Schwarz-P specimen for garden beds: 36-prism tiles with smaller leaves "
                        "in Mass slabs, a colony that stops at four instead of sprawling into a lattice.",
    "Nested Gyroid": "Seven nested gyroid sheets woven together by fibres: a solid 3D lattice rather than "
                     "one surface. Each plant is one octagon tile on every sheet; the colony buds into "
                     "neighbouring tiles about every 30s.",
    "Borromean": "One closed soap-film membrane spanning three interlocked rings, grown out from its "
                 "crystal. Space spans twice as wide.",
}


def yaml_quoted(text):
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def descriptions_text(names):
    body = "".join(f"  - Species: {n}\n    Description: {yaml_quoted(DESCRIPTIONS[n])}\n" for n in names)
    return "  speciesDescriptions:\n" + body if names else "  speciesDescriptions: []\n"


def guid_of(rel):
    asset = SO / rel
    meta = SO / (rel + ".meta")
    if not asset.exists() or not meta.exists():
        sys.exit(f"author_spawn_matrix_roster: config missing: {rel}")
    m = re.search(r"^guid: ([0-9a-f]{32})$", meta.read_text(), re.M)
    if not m:
        sys.exit(f"author_spawn_matrix_roster: no guid in {rel}.meta")
    return m.group(1)


def element_of(rel):
    m = re.search(r"^  Element: (\d+)$", (SO / rel).read_text(), re.M)
    return int(m.group(1)) if m else 0


def row_text(name, paths, by_key=False):
    """One roster row. `by_key` (fauna): the configs as ElementKeys, their guids; else as ElementConfigs references."""
    seen = set()
    for p in paths:
        e = element_of(p)
        if e == 0:
            sys.exit(f"author_spawn_matrix_roster: {p} has no element - the toy could not show it")
        if e in seen:
            sys.exit(f"author_spawn_matrix_roster: row '{name}' has two configs for element {e}")
        seen.add(e)
    if by_key:
        body = "\n".join(f"    - {guid_of(p)}" for p in paths)
        return f"  - Name: {name}\n    ElementKeys:\n{body}\n"
    body = "\n".join(f"    - {{fileID: 11400000, guid: {guid_of(p)}, type: 2}}" for p in paths)
    return f"  - Name: {name}\n    ElementConfigs:\n{body}\n"


def fauna_by_key(toy):
    """Any fauna row still written as references (a row another script appended) becomes keys. Changes nothing twice."""
    start, end = section_bounds(toy, "faunaSpecies")
    section = toy[start:end].replace("    ElementConfigs: []\n", "    ElementKeys: []\n")

    def keyed(m):
        guids = re.findall(r"guid: ([0-9a-f]{32}), type: 2", m.group(0))
        return "    ElementKeys:\n" + "".join(f"    - {g}\n" for g in guids)

    section = re.sub(r"    ElementConfigs:\n(?:    - \{fileID: \d+, guid: [0-9a-f]{32}, type: 2\}\n)+", keyed, section)
    if "ElementConfigs" in section:
        sys.exit("author_spawn_matrix_roster: a fauna row holds a reference this script cannot read as a key")
    return toy[:start] + section + toy[end:]


def section_bounds(toy, key):
    m = re.search(rf"^  {key}:\n", toy, re.M)
    if not m:
        sys.exit(f"author_spawn_matrix_roster: {key} not found in the toy asset")
    nxt = re.search(r"^  (?!- |  )\S", toy[m.end():], re.M)
    return m.end(), m.end() + (nxt.start() if nxt else len(toy) - m.end())


def upsert(toy, key, name, row):
    start, end = section_bounds(toy, key)
    section = toy[start:end]
    header = f"  - Name: {name}\n"
    if header in section:
        s = section.index(header)
        rest = section[s + len(header):]
        nxt = re.search(r"^  - Name: ", rest, re.M)
        e = s + len(header) + (nxt.start() if nxt else len(rest))
        section = section[:s] + row + section[e:]
    else:
        section = section + row
    return toy[:start] + section + toy[end:]


def add_drawn_plants():
    """A plant drawn as a figure (Tools/Build/*_figures.py) that no row above names gets its row here, with the third entry of
    its own SPECIES row as the player's description. A new plant so touches no shared list, and two branches do not collide."""
    import flora_figure
    named = {n for n, _paths in FLORA}
    for n, row in flora_figure.drawings().items():
        if n not in named:
            FLORA.append((n, lifeform_set(n)))
        if n not in DESCRIPTIONS and len(row) > 2:
            DESCRIPTIONS[n] = row[2]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    add_drawn_plants()

    # Bench-only configs first: the rows below resolve their guids from the metas on disk.
    drifted = []
    files = {}
    for rel, (text, guid) in bench_configs().items():
        files[SO / rel] = text
        files[SO / (rel + ".meta")] = ASSET_META.format(guid=guid)
    files[SO / (BENCH_DIR + ".meta")] = FOLDER_META.format(guid=bench_guid("folder"))
    for path, text in files.items():
        if path.exists() and path.read_text() == text:
            continue
        drifted.append(path.relative_to(ROOT))
        if not args.check:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, newline="\n")    # the repo holds LF; Windows would write CRLF
    if drifted and args.check:
        print("author_spawn_matrix_roster: bench configs drifted: " + ", ".join(map(str, drifted)))
        sys.exit(1)

    original = TOY.read_text()
    toy = original
    for name, paths in FAUNA:
        for p in paths:
            if "Flora" in Path(p).name:
                sys.exit(f"author_spawn_matrix_roster: flora config listed as fauna: {p}")
        toy = upsert(toy, "faunaSpecies", name, row_text(name, paths, by_key=True))
    toy = fauna_by_key(toy)
    for name, paths in FLORA:
        for p in paths:
            if "Fauna" in Path(p).name:
                sys.exit(f"author_spawn_matrix_roster: fauna config listed as flora: {p}")
        toy = upsert(toy, "floraSpecies", name, row_text(name, paths))

    # author_borromean_flora_assets.py re-appends its "Borromean" row at the END of the flora
    # list on every run, and author_nested_gyroid_flora_assets.py splices "Nested Gyroid"
    # immediately before it; keep both in that order at the end so every generator agrees on
    # the file byte-for-byte.
    start, end = section_bounds(toy, "floraSpecies")
    section = toy[start:end]
    tail = ""
    for owned in ("Nested Gyroid", "Borromean"):
        m = re.search(rf"^  - Name: {re.escape(owned)}\n(?:    .*\n)+", section, re.M)
        if m:
            section = section[:m.start()] + section[m.end():]
            tail += m.group(0)
    toy = toy[:start] + section + tail + toy[end:]

    # One description per row, in roster order, kept between floraSpecies and vesselRoster (the
    # definition's field order, so a Unity re-save does not move it).
    names = []
    for key in ("faunaSpecies", "floraSpecies"):
        names += re.findall(r"^  - Name: (.+)$", toy[slice(*section_bounds(toy, key))], re.M)
    missing = [n for n in names if n not in DESCRIPTIONS]
    if missing:
        sys.exit("author_spawn_matrix_roster: species with no description (add them to DESCRIPTIONS): "
                 + ", ".join(missing))
    stale = sorted(set(DESCRIPTIONS) - set(names))
    if stale:
        sys.exit("author_spawn_matrix_roster: DESCRIPTIONS names rows the toy does not have: "
                 + ", ".join(stale))
    block = descriptions_text(names)
    m = re.search(r"^  speciesDescriptions:(?: \[\])?\n(?:  [- ] .*\n)*", toy, re.M)
    if m:
        toy = toy[:m.start()] + block + toy[m.end():]
    else:
        m = re.search(r"^  vesselRoster:", toy, re.M)
        if not m:
            sys.exit("author_spawn_matrix_roster: vesselRoster not found in the toy asset")
        toy = toy[:m.start()] + block + toy[m.start():]

    # Every guid in the toy must resolve to an asset somewhere (catches rows other generators own).
    known = set()
    for meta in (ROOT / "Assets").rglob("*.asset.meta"):
        m = re.search(r"^guid: ([0-9a-f]{32})$", meta.read_text(errors="ignore"), re.M)
        if m:
            known.add(m.group(1))
    dangling = [g for g in re.findall(r"guid: ([0-9a-f]{32}), type: 2", toy) + on_demand.keys_named(toy) if g not in known]
    if dangling:
        sys.exit(f"author_spawn_matrix_roster: toy references missing assets: {dangling}")

    fauna_rows = len(re.findall(r"^  - Name: ", toy[slice(*section_bounds(toy, "faunaSpecies"))], re.M))
    flora_rows = len(re.findall(r"^  - Name: ", toy[slice(*section_bounds(toy, "floraSpecies"))], re.M))

    if toy == original:
        print(f"author_spawn_matrix_roster: up to date ({fauna_rows} fauna, {flora_rows} flora rows)")
        if not args.check:
            on_demand.sync(str(ROOT))
        return
    if args.check:
        print("author_spawn_matrix_roster: Toy_SpawnMatrix.asset has drifted; run without --check")
        sys.exit(1)
    TOY.write_text(toy, newline="\n")
    print(f"author_spawn_matrix_roster: wrote Toy_SpawnMatrix.asset ({fauna_rows} fauna, {flora_rows} flora rows)")
    on_demand.sync(str(ROOT))   # one handle per fauna key, so the toy can load it


if __name__ == "__main__":
    main()
