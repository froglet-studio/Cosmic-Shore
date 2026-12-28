"""Who should live here: plants and creatures that fit a cell's own story, and that few other cells hold.

    python3 Tools/Build/cell_kit/casting.py <key> ...            # show what each cell would hold
    python3 Tools/Build/cell_kit/casting.py --write <key> ...    # put it in the cell files (then `cell.py write` them)

Written on 2026-12-28, after 1,856 cells turned out to hold the same ivy, rose, sea holly, silkmoth, swallow, hare and beetle, because
each new file had been started from the last one. `cell.py casts` shows who shares what.

A cell's story (its opening, name and description) picks the THEMES it touches; a theme names the species that belong to it. Of those the
rarest win, counted over every cell and every cast given out in this run. A plant's element, site, scale and
numbers are never invented: it gets a setting that another cell already uses, so it is known to stand at that size.
"""
import collections
import glob
import hashlib
import math
import os
import re
import sys

import lifeforms

HERE = os.path.dirname(os.path.abspath(__file__))
CELLS = os.path.join(HERE, "cells")

# word stems : plants : creatures
THEMES = {
    "sea": ("sea|wave|tide|beach|sand|harbou?r|ship|boat|sail|island|coast|cliff|pier|shore|ocean|lighthouse|swim|fish|crab|shell|whale",
            "Anemone Coral SeaFan SeaPen Sargassum Bladderwrack GiantKelp Halimeda SeaLily SeaGrapes SeaPalm TubeSponge VenusBasket BrainCoral "
            "BubbleCoral TableCoral PipeCoral MushroomCoral Elkhorn MermaidCup GooseBarnacle Padina Marram SeaHolly Mangrove SeaSquirt TubeWorm",
            "Crab Tern Ray Gull Pelican Seahorse Squid Cuttlefish Angelfish Krill Starfish Penguin Albatross Skua Puffin Osprey Isopod Seal Eel "
            "Stingray Turtle Flyingfish Glasscud SeaSpider Brittlestar Trilobite "
            "Amblyrhynchus Amphiprion AngelShark Aurelia Balistoides BlanketOctopus BoxJelly Chelmon Chimaera Chiton CoconutCrab "
            "CombJelly Cotylorhiza Cowfish Cucumaria Cyanea Delphinapterus EagleRay Enhydra Eunice Euprymna FanWorm FeatherStar Firefish "
            "Flounder Fregata Guitarfish Gurnard Haliclystus Hammerhead Hapalochlaena Harlequin Heterocentrotus HorseshoeCrab Hymenocera "
            "Lybia MantisShrimp Megaptera Mola Murex Octopus Pagurus Parthenope Physalia Porpita Puffer Remora SandDollar Scallop "
            "SeaDragon Shark SlipperLobster Solaster SpanishDancer SpiderCrab SpinyLobster Thunnus Torpedo Tridacna Tursiops Uca "
            "WhaleShark Wobbegong Zalophus Zanclus"),
    "water": ("river|lake|pond|stream|bridge|waterfall|flood|puddle|canal|well\\b|bath|boat|ferry|drown|splash|dam\\b|marsh|swamp",
              "Lotus WaterHyacinth Reed Cattail Papyrus GiantPad Salvinia Iris Willow Frogspawn Liverwort Calla WaterNet Spirogyra Horsetail",
              "Koi Dragonfly Polliwog Hippo Crane Pike Crayfish WaterStrider Axolotl Otter Kingfisher Platypus Mayfly Swan Goose Minnow "
              "Backswimmer Crocodile Spoonbill FlyingFrog "
            "Aix Anhinga Apalone Argyroneta Beaver Betta Caddis Calopteryx Carassius Catfish Chelodina Clawfish Cygnus Dytiscus Egret "
            "Gerris Gharial Heron Hydrochoerus Jacana Macrochelys Manatee Matamata Mudskipper Paddlefish Phoenicopterus Pipa Podiceps "
            "Salamander Shoebill Sturgeon Sunbittern Symphysodon Tadpole TreeFrog Triops Triturus Waterscorpion WaterBug"),
    "cold": ("snow|ice\\b|iceberg|glacier|frost|cold|winter|freez|avalanche|polar|scarf|skat|sledge|norway",
             "Snowdrop FrostFlower Snowflake Edelweiss MossCampion ReindeerLichen Saxifrage GlacierMouse CottonGrass Conifer Spruce Holly "
             "Crocus Llareta WindPine Mistletoe Poinsettia",
             "Penguin Ram Skua Walrus Moose Waxwing Narwhal Stag Owl Seal Bear Hare Goose "
            "MuskOx Mammuthus Megaloceros Saiga Bison Wolf YetiCrab Siskin Smilodon Elasmotherium"),
    "dry": ("desert|dune|camel|sun\\b|sunset|sunrise|sunny|heat|hot\\b|thirst|cactus|drought|canyon|dust|oasis|summer",
            "Cholla PricklyPear BarrelCactus JoshuaTree FanAloe Ocotillo Hoodia Lithops DesertRose Boojum Welwitschia QuiverTree CenturyPlant "
            "SpiralAloe Saguaro OldManCactus DragonTree Acacia Baobab Stapelia DevilsClaw TortoisePlant Aeonium OrganPipe",
            "Jerboa Gecko Scarab Camel Fennec Moloch FrilledLizard Cobra Sidewinder Zebra Giraffe Kangaroo Lion Vulture Chameleon Elephant Porcupine "
            "AntLion Armadillo Bactrianus Basilisk Chlamyphorus Cordylus Deathstalker DesertLocust Gazelle Geococcyx Heloderma Litocranius "
            "Monitor Myrmecocystus Myrmeleon Orycteropus Oryx Ostrich Phrynosoma Solifuge Upupa Vinegaroon Warthog Watusi Ceratotherium "
            "Lycosa"),
    "high": ("mountain|hill|peak|valley|rock|stone|cliff|volcano|climb|summit|boulder|ridge|lava|cave|quarry",
             "Edelweiss RockJasmine Gentian Saxifrage Lupin MossCampion Rosette RockTripe MapLichen Houseleek Llareta Thistle PixieCup "
             "Clubmoss Groundsel WindPine Haircap Columbine Cypress MonkeyPuzzle ScaleTree Cooksonia",
             "Ram Kestrel Gecko Hobby Leopard Stag Vulture Hedgehog Pterosaur Echidna Fox Rootvole Triceratops Ammon "
            "Ankylosaur Bison Llama Kudu Badger Dimetrodon Kentrosaurus Pachycephalosaurus Protoceratops Rupicola Styracosaurus Stegosaur "
            "Tyrannosaurus Weta Manis Diplodocus Tiger"),
    "air": ("cloud|wind|storm|rain|thunder|lightning|sky|fog|mist|weather|tornado|kite|balloon|breeze|umbrella|rainbow|fly|wing",
            "AirPlant Blowball Thistledown CottonGrass QuakingGrass Cotton Milkweed PampasGrass Barley BeardLichen Willow Honesty Teasel "
            "Dinobryon Pollen Birch",
            "Swift Starling Albatross Kestrel Hobby Samara Crane Tern Cicada Dragonfly Midge Lacewing Flyingfish SugarGlider Butterfly "
            "Archaeopteryx Colugo Draco Fregata Hornet Microraptor Nyctosaurus Owlfly Quetzalcoatlus Rhamphorhynchus Sagittarius Snakefly "
            "Spoonwing Tapejara Tipula Yi Drongo Merops Macroglossum"),
    "night": ("night|moon|star|dark|sleep|dream|bed\\b|midnight|lantern|lamp|comet|planet|pillow|yawn|shadow|ghost",
              "GlowThreads GhostBells LanternCap Lantern PaperLantern VeilLantern Moonwort MorningGlory GhostOrchid AngelTrumpet Aurora "
              "Globigerina Radiolarian Muguet Earthstar StarMoss InkCap BleedingHeart",
              "Moth Lantern Firefly Owl Nightjar Hedgehog Flittermouse Raccoon Comet Lemur Fox Silkmoth Anglerfish Wisp "
            "Acherontia Actias BarnOwl Bathypterois Caligo Chauliodus Deinopis Duskbat Firefish Luna MoonMoth StarMole SeaAngel Tarsier "
            "Tomopteris VampireSquid Whale Vipera Wolf Zeus Orthocone Opabinia"),
    "town": ("house|street|town|city|shop|office|window|door|roof|train|station|bus|road|hotel|neighbour|lift\\b|library|school|telephone|post",
             "SpiderPlant Fuchsia Clematis Wisteria Hydrangea Hollyhock Bottlebrush Monstera Ginkgo Cyclamen Dahlia PassionFlower Bramble "
             "StranglerFig Muguet Cherry",
             "Kitten Mouse Raccoon Starling Squirrel Ladybird Cockroach Silverfish Fox Goose Swift Hedgehog "
            "Corgi Dachshund Greyhound Poodle Badger Earwig Gallus Musca Harvestman Dryocopus WeaverBird Tapirus"),
    "garden": ("garden|flower|grass|lawn|field|farm|hedge|gate|scarecrow|tractor|plant|tree|spring|bee\\b|picnic|sheep|cow|seed",
               "Tulip Daffodil Poppy Allium Foxglove Sunflower Hyacinth Dahlia Columbine Cabbage Pumpkin Maize Strawberry Carrot Turnip Hops "
               "Fritillary Coneflower Lavender Clover GlobeThistle Hogweed OakSprig Chestnut Magnolia Nigella",
               "Bee Ladybird Butterfly Grasshopper Hedgehog Weevil Ant Cicada Hare Lacewing Squirrel Hummingbird Rootvole Goose "
            "Alucita Badger Colinus Dynastes Gallus Helix Ichneumon LeafInsect Mantid Meleagris Micromys MoleCricket "
            "OrchidMantis Panorpa Shieldbug StagBeetle Spirobranchus SwordBill Triturus Wasp Equus"),
    "table": ("tea\\b|cake|soup|bread|dinner|lunch|breakfast|biscuit|kitchen|spoon|cup\\b|plate|toast|cook|sauce|jam|cheese|pie\\b|sandwich|egg",
              "Artichoke Aubergine Chilli Lemon Strawberry Pineapple Cocoa Grapevine Pomegranate Banana Pitaya GarlicScape Maize Cabbage Fig "
              "Peanut Rambutan Hops Carrot",
              "Mouse Ant Weevil Kitten Bee Raccoon Goose Cockroach Koala Squirrel "
            "Gallus Meleagris Micromys Myrmecobius Raphus Panda Babirusa Macrotermes Musca Helix"),
    "dressed": ("hat\\b|coat|sock|scarf|glove|shoe|button|dress|knit|wool|cloth|trouser|tie\\b|mirror|hair|barber|comb|wash",
                "Cotton PussyWillow PowderPuff Bottlebrush Peacock Fuchsia Calla Tulip Maidenhair Frond Trumpet Orchid JadeVine Tendril",
                "Silkmoth Butterfly Macaw Spoonbill Skunk Zebra Chameleon Peacock Cassida Sloth "
            "Argusianus Ailurus Buceros Caprella Casuarius LaceBug Paradisaea PeacockSpider Peafowl Poodle Pteridophora Quetzal Lampris "
            "Aphrodita ViolinBeetle Pseudobiceros"),
    "shy": ("shy|sorry|polite|quiet|whisper|wait|lost|alone|late\\b|tired|please|forgot|secret|hide|nervous|manners|excuse",
            "NoddingMoss SolomonsSeal Snowdrop Fritillary Muguet FallFern NestFern Maidenhair TreeFern PixieCup MossBeard Orchid Groundsel Sundew",
            "Sloth Koala Hedgehog Mouse Axolotl Echidna Owl StickInsect Porcupine Lemur Platypus "
            "Apteryx Ailurus Manis Myrmecobius Hylobates Panda Tarsier Uroplatus Latimeria Lepas Olm Chlamydoselachus "
            "VelvetWorm Colinus Phyllosoma Tapirus Anteater"),
    "loud": ("sing|song|music|band\\b|drum|dance|party|laugh|shout|bell|piano|cheer|parade|clap|play|game|race|circus",
             "BirdOfParadise Heliconia TorchLily Hibiscus KangarooPaw Protea Banksia PassionFlower DevilsFingers Trumpet Rafflesia SpiderLily "
             "Bromeliad JugVine Flytrap CobraLily",
             "Macaw Hummingbird Cicada Kangaroo Grasshopper Spoonbill Penguin FlyingFrog Lion Zebra Elephant Butterfly "
            "Cacatua Centrocercus Corythosaurus Lyrebird Parasaurolophus PeacockSpider Paradisaea Theraphosa Toucan Agapornis "
            "Hornet Velociraptor Carnotaurus Tiger ViolinBeetle Opisthocomus"),
}
# A creature this large comes in ones or twos.
LARGE = set(("Hippo Whale Elephant Giraffe Camel Crocodile Walrus Leopard Lion Moose Rhino Bear Zebra Stag Triceratops Pterosaur Orca Marlin Sawfish "
            "Leatherback Narwhal Kangaroo Albatross Pelican Cobra Seal Squid Eel Stingray Turtle Sloth Vulture "
            "Megaptera WhaleShark Shark Hammerhead Manatee Mola MuskOx Mammuthus Megaloceros Bison Smilodon Elasmotherium Bactrianus Ceratotherium Watusi "
            "Oryx Ostrich Ankylosaur Dimetrodon Kentrosaurus Pachycephalosaurus Protoceratops Styracosaurus Stegosaur Tyrannosaurus Diplodocus Tiger "
            "Quetzalcoatlus Tapejara Equus Casuarius Corythosaurus Parasaurolophus Velociraptor Carnotaurus Gharial Beaver Llama Kudu Delphinapterus "
            "Zalophus EagleRay Tursiops Wolf Panda Tapirus").split())
PLANTS, CREATURES = 4, 5
SITES = ("W.BED", "W.CLIMB", "W.LEDGE")
FLORA_ROW = re.compile(r'\{"species": "(\w+)", "element": "(\w+)", "count": (\d+), "cap": (\d+), "sites": (W\.\w+), "scale": ([\d.]+)\}')
FAUNA_ROW = re.compile(r'\("([A-Z]\w+)", "(Time|Charge|Mass|Space)", (\d+)\)')
BLOCK = re.compile(r"^FLORA = \[.*?^\]\nFAUNA = .*?(?=^HIVES)", re.S | re.M)


STORY = re.compile(r'\A"""(.*?)"""|^NAME = "(.*?)"|^DESCRIPTION = \(?"(.*?)"\)?$', re.S | re.M)


def story(text):
    return " ".join("".join(found) for found in STORY.findall(text)).lower()


class Census:
    """Every setting in use by species, and how many cells hold each species."""

    def __init__(self, skip=()):
        self.plants, self.creatures = (collections.defaultdict(collections.Counter) for _ in range(2))
        self.held = collections.Counter()
        for path in glob.glob(os.path.join(CELLS, "*.py")):
            with open(path) as f:
                text = f.read()
            if os.path.basename(path)[:-3] in skip:
                continue
            block = BLOCK.search(text)
            for s, e, n, cap, site, scale in FLORA_ROW.findall(block[0] if block else ""):
                self.plants[s][(e, site, float(scale), int(n), int(cap))] += 1
                self.held[s] += 1
            for s, e, n in FAUNA_ROW.findall(block[0] if block else ""):
                self.creatures[s][(e, int(n))] += 1
                self.held[s] += 1
        for name in os.listdir(lifeforms.LIFEFORMS):            # and the creatures the game has that no cell holds yet
            made = re.fullmatch(r"(\w+) Fauna (Time|Charge|Mass|Space)\.asset", name)
            if made and not self.held[made[1]]:
                self.creatures[made[1]][(made[2], 4)] = 1


def dice(*words):
    """A number from 0 to 1 that is the same every time for the same words."""
    return int(hashlib.sha256("/".join(words).encode()).hexdigest()[:8], 16) / 0xFFFFFFFF


def cast(key, text, census):
    told = story(text)
    weight = {t: len(re.findall(r"\b(?:" + words + ")", told)) for t, (words, _, _) in THEMES.items()}
    if not any(weight.values()):
        weight["garden"] = 1

    def ranked(kingdom, known):
        fits = collections.Counter()
        for t, row in THEMES.items():
            for s in row[kingdom].split():
                if weight[t] and known.get(s):
                    fits[s] += math.sqrt(weight[t])
        return sorted(fits, key=lambda s: -(1.2 * math.log(1 + fits[s]) - 0.55 * math.log(1 + census.held[s]) + 0.5 * dice(key, s)))

    plants, sites = [], list(SITES)
    for s in ranked(1, census.plants):
        grazed = any(p[1] != "Mass" for p in plants) or len(plants) < 2     # nothing can graze a cell whose plants are all armoured
        open_to = [c for c in census.plants[s] if c[1] in SITES and (c[1] in sites or not sites) and (grazed or c[0] != "Mass")]
        if open_to and len(plants) < PLANTS:
            e, site, scale, n, cap = max(open_to, key=lambda c: (min(census.plants[s][c], 3), dice(key, s, str(c))))
            plants.append((s, e, min(n, 4), min(cap, 6), site, scale))
            if site in sites:
                sites.remove(site)
    creatures = []
    for s in ranked(2, census.creatures)[:CREATURES]:
        used = {e for _, e, _ in creatures}
        e, n = max(census.creatures[s], key=lambda c: (c[0] not in used, dice(key, s, str(c))))
        creatures.append((s, e, min(n, 2 if s in LARGE else 5)))
    for s in [p[0] for p in plants] + [c[0] for c in creatures]:
        census.held[s] += 1
    return plants, creatures


def written(plants, creatures):
    rows = "".join(f'    {{"species": "{s}", "element": "{e}", "count": {n}, "cap": {cap}, "sites": {site}, "scale": {scale:g}}},\n'
                   for s, e, n, cap, site, scale in plants)
    beasts = ", ".join(f'("{s}", "{e}", {n})' for s, e, n in creatures)
    return (f"FLORA = [\n{rows}]\nFAUNA = [{{\"species\": s, \"element\": e, \"count\": c}} for s, e, c in (\n    {beasts})]\n")


def main(argv):
    keys = [a for a in argv if not a.startswith("--")]
    census = Census(skip=set(keys))
    for key in keys:
        path = os.path.join(CELLS, key + ".py")
        with open(path) as f:
            text = f.read()
        if not BLOCK.search(text):
            print(f"{key}: no FLORA and FAUNA block of the usual shape, left alone")
            continue
        plants, creatures = cast(key, text, census)
        print(f"{key}: {', '.join(p[0] for p in plants)} | {', '.join(c[0] for c in creatures)}")
        if "--write" in argv:
            with open(path, "w") as f:
                f.write(BLOCK.sub(lambda _: written(plants, creatures), text, count=1))


if __name__ == "__main__":
    main(sys.argv[1:])
