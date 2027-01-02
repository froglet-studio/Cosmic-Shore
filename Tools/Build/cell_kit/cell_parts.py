#!/usr/bin/env python3
"""
The CELL PARTS: nuclei, membranes and cytoplasm any cell can wear, drawn in Python and written as Unity assets.

    python3 Tools/Build/cell_kit/cell_parts.py list                    # every part, one line each, and how many cells wear it
    python3 Tools/Build/cell_kit/cell_parts.py covered [key,key]       # how much of the nucleus, then of the wall and sky, each cell's own prisms hide
    python3 Tools/Build/cell_kit/cell_parts.py suggest key[,key]       # the cores, walls and skies that suit a cell by its own words, least worn first
    python3 Tools/Build/cell_kit/cell_parts.py twins                   # cells that wear the same nucleus, wall and sky as another
    python3 Tools/Build/cell_kit/cell_parts.py look [Name,Name] [dir]  # pictures: a nucleus or membrane from outside and in
    python3 Tools/Build/cell_kit/cell_parts.py write                   # author the game's files
    python3 Tools/Build/cell_kit/cell_parts.py --check                 # hold every shipped file to its Python (ship gate)

A cell wears them with one optional line in cells/<key>.py; a part it does not name stays the shared one:

    PARTS = {"nucleus": "Druse", "membrane": "Fangs", "cytoplasm": ("Splinter", "clumps")}

The shapes are in parts/nuclei.py, parts/membranes.py and parts/shards.py: add a function and its name to the table there,
look, write. The rules of the game a part may not change: the nucleus is the control zone, radius 392 (its mesh bounds are
exactly one unit); the membrane stands at 1,200; a mote's +z points at the crystal, which is how a pilot finds it. No part
has a collider. Only the look is made here, in the cage's two-tone, out of colours every colour set already repaints.
"""
from __future__ import annotations

import ast
import base64
import collections
import functools
import glob
import hashlib
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.dirname(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)
import author_primitive_meshes as PM  # noqa: E402
import world as W  # noqa: E402
from parts import membranes as MB, mesh as M, nuclei as NU, shards as SH, skies as SK, walls as WL, moving_walls as MW, crowds as CR, company as CO, keepsakes as KS, wayside as WY, friezes as FZ, borders as BD, ribbons as RB, murals as ML, storeys as SO, cutaways as CA, crosssections as XS, insides as IN, outsides as OT, whereabouts as WA, premises as PZ, excursions as EU, destinations as DE, daysout as DY, farafield as FA, bigpictures as BP, talltales as TA, tallorders as TO, farfetched as FF, oversized as OV, extralarge as XL, outsize as OS, fulllength as FL, headroom as HR, fullstretch as FS, overhead as OD, skyhigh as SY, tallstorey as TY, standingroom as SR, highandlow as HL, headandshoulders as HS, leanings as LG, upanddown as UD, takenasread as TR, roomforonemore as RO, nobodysawathing as NS, missedabit as MQ, bothlacesatonce as BL, dioramas as DI, outings as OU  # noqa: E402

MB.MEMBRANES.update({**WL.WALLS, **MW.MOVING_WALLS, **CR.CROWDS, **CO.COMPANY, **KS.KEEPSAKES, **WY.WAYSIDE, **OU.OUTINGS, **FZ.FRIEZES, **BD.BORDERS, **RB.RIBBONS, **ML.MURALS, **SO.STOREYS, **CA.CUTAWAYS, **XS.CROSSSECTIONS, **IN.INSIDES, **OT.OUTSIDES, **WA.WHEREABOUTS, **PZ.PREMISES, **EU.EXCURSIONS, **DE.DESTINATIONS, **DY.DAYSOUT, **FA.FARAFIELD, **BP.BIGPICTURES, **TA.TALLTALES, **TO.TALLORDERS, **FF.FARFETCHED, **OV.OVERSIZED, **XL.EXTRALARGE, **OS.OUTSIZE, **FL.FULLLENGTH, **HR.HEADROOM, **FS.FULLSTRETCH, **OD.OVERHEAD, **SY.SKYHIGH, **TY.TALLSTOREY, **SR.STANDINGROOM, **HL.HIGHANDLOW, **HS.HEADANDSHOULDERS, **LG.LEANINGS, **UD.UPANDDOWN, **TR.TAKENASREAD, **RO.ROOMFORONEMORE, **NS.NOBODYSAWATHING, **MQ.MISSEDABIT, **BL.BOTHLACESATONCE, **DI.DIORAMAS})

REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
MESHES = "Assets/_Models/CellParts"
MATERIALS = "Assets/_Graphics/Materials/CellParts"
PREFABS = "Assets/_Prefabs/Environment/CellParts"
MOTION = "Assets/_SO_Assets/Cell Data/CellParts"
SKYBOXES = "Assets/_Graphics/Skyboxes/CellParts"
NUCLEUS_RADIUS = 391.911                      # what the shared nucleus measures; the control zone
FRAMES, LOOP = 24, 12                         # a wall's baked motion: keys in a loop, seconds (the game blends between keys)

LAVENDER = (0.32514533, 0.3480816, 0.754717, 0.4117647)              # the shared cage's three, to the digit: the colour
BLUE = (0, 0.023529412, 0.7490196, 0.4117647)                        # trace knows them, so every colour set repaints them
NAVY = (0.0733298857, 0.079784937, 0.164468809, 0.411764711)
BRIGHT = (0.36976376, 0.39671606, 0.9559748, 1)                      # the spindles' bright
DEEP = (0, 0.015686275, 0.25, 1)                                        # and two dark blues the game already draws with
SHADE = (0.0060816035, 0.13338894, 0.38679248, 1)
INK = (0.0063706073, 0.0071669333, 0.02309345, 1)                       # the cage's own rim before it had a property for it
# face, edge, rim, chosen in the real game. The nucleus's face is the bright blue because NucleusControlTint paints
# the holder's colour there; a wall is dark all through, because it fills the view behind a world that must stand out;
# a wall of thin open drawings (PICTURES) is mostly empty and is there to be read, so it is a step lighter; a wall cut
# out of card (parts/dioramas.py) has broad faces turned to the pilot, so those are ink, and its lines are lit by their normals
PAINT = {"Nucleus": (BLUE, NAVY, LAVENDER), "Membrane": (DEEP, DEEP, SHADE), "Picture": (SHADE, SHADE, LAVENDER), "Card": (INK, INK, LAVENDER), "Shard": (NAVY, BRIGHT, BRIGHT)}

BUDGET = {"Nucleus": 16000, "Membrane": 320000, "Shard": 80}         # triangles: a nucleus, a whole wall, one mote
OPEN = 0.40                                   # share of the lines through a nucleus that must be clear: play goes on in it

# a name that two kinds of part share has its plain line for one of them, and a (kind, name) line for the other
ABOUT = {
    "Cats": "cats sitting up, walking, and one asleep",
    "Dice": "dice in the air, no two showing the same",
    "Post": "letters shut and open, parcels, a pillar box",
    ("nucleus", "Hands"): "hands: open, pointing, waving, a thumb up",
    "Telephones": "telephones with dials, some off the hook",
    "Shears": "scissors, blades out",
    "Flasks": "a chemist's flasks and tubes, some bubbling over",
    "Cakes": "tiered cakes, slices and little ones in paper",
    "Ducks": "ducks and their ducklings",
    "Hearts": "plump hearts, some with an arrow through",
    "Padlocks": "padlocks, sprung and shut",
    "Candles": "candles alight in their saucers",
    "Owlery": "owls on posts, all looking out",
    "Pod": "small whales going round, blowing",
    "Tortoises": "tortoises all over a small world",
    "Frogchorus": "frogs on their leaves with their throats full",
    "Huddle": "penguins, some with a chick on their feet",
    "Fountains": "three-basin fountains playing outward",
    "Waterlilies": "water lilies open on their pads",
    "Sunheads": "sunflowers, faces out",
    "Mills": "windmills, their sails at every angle",
    "Showers": "small clouds raining",
    "Beehives": "straw hives with their bees out",
    "Hedgehogs": "hedgehogs, noses down",
    "Elephants": "elephants, some with trunks up",
    "Seahorses": "seahorses with their tails curled",
    "Snailrace": "snails, all in the lead",
    "Birdhouses": "bird boxes on poles, a bird at each",
    "Fiveroofs": "pagodas of five roofs",
    "Paperlamps": "paper lamps on poles, round and long",
    "Drums": "drums, their sticks lying ready",
    "Barrels": "barrels on end, and one or two that got away",
    "Baskets": "baskets, something in every one",
    "Marquees": "show tents, a pennant on each",
    "Palms": "palm trees with a few coconuts",
    "Snowpeople": "snowmen in somebody's hat",
    "Camels": "camels with a load on",
    "Horses": "horses out for a trot",
    "Pumpkins": "pumpkins, some with a face",
    "Crowns": "crowns, plain and arched",
    "Lightkeepers": "lighthouses and the keeper's house",
    "Campfires": "campfires, a pot over some of them",
    "Pianos": "grand pianos, lids up",
    "Pennyfarthings": "penny-farthings",
    "Saucers": "a cow in the air and the saucers that came for her",
    ("nucleus", "Wagontrain"): "covered wagons round a camp fire",
    "Lightship": "a lighthouse, its two beams and ships going round",
    "Dragons": "a castle with dragons round it",
    "Picnic": "a cake, and two lines of ants",
    "Penguinmarch": "an igloo and penguins walking round it",
    "Oakchase": "an oak and the squirrels chasing round it",
    "Bigparade": "elephants going round a circus tent",
    "Trawler": "a trawler with its net up, and every gull there is",
    "Turtlereef": "a coral head, its small fish and turtles",
    "Sheepdog": "a pen, a flock and one dog",
    "Marchingband": "a band walking round its bandstand",
    "Goldfishbowl": "a goldfish in a bowl and six cats",
    "Cheeseboard": "a cheese with holes in it, and mice",
    "Haunted": "a house and its ghosts",
    "Whalewatch": "an iceberg and the whales round it",
    "Phagehunt": "a bacterium and a great many phages",
    "Spacewalk": "a space station with everybody outside",
    "Belfry": "a bell and the bats it wakes",
    "Minehead": "a seam of crystal and the mine tubs going round it",
    "Waltz": "a grand piano and the last dance",
    "Pearldive": "a giant clam, its pearl and the submarines",
    "Pterosaurs": "a volcano and the pterosaurs who live on it",
    "Sauropods": "one tall tree and everybody who can reach it",
    "Cauldron": "something on the boil, and nine cats",
    "Rushhour": "a statue on a roundabout, and the traffic",
    "Eights": "an island with the eights rowing round it",
    "Toadstool": "a house in a toadstool, and snails",
    "Scarecrow": "a scarecrow, and the crows it doesn't bother",
    "Smallworld": "a very small world with rings, a rose and rockets",
    ("nucleus", "Bathtime"): "a bath with too many bubbles, and the ducks",
    "Countingsheep": "a bed, and the sheep going over it",
    "Snowglobe": "a house in a snow globe, just shaken",
    "Dodgems": "the dodgems, going both ways",
    "Roundtable": "ten knights at a round table, and six riding round it",
    "Stormcloud": "a storm cloud over one person, and everybody else's umbrellas",
    "Pillarbox": "a pillar box, and the pigeons who used to do it",
    "Moonbase": "a base on the moon, a rocket, and the cars going round",
    "Treehouse": "a tree house, and bicycles below",
    "Oilrig": "an oil rig, its ships and its helicopters",
    "Hippopool": "a hippopotamus in its pool, with crocodiles",
    "Wishingwell": "a wishing well winding up its bucket, and frogs",
    "Grindstone": "a knife grinder at the wheel",
    "Catherinewheel": "a catherine wheel, and children with sparklers",
    "Tractor": "a tractor ploughing, and the gulls behind it",
    "Sandcastle": "a sandcastle, and the crabs who are looking it over",
    "Igloo": "an igloo with somebody in it, and bears going round",
    "Treasurechest": "a treasure chest an octopus has moved into",
    ("nucleus", "Cuckooclock"): "a cuckoo clock at four, with everybody out",
    "Washingline": "a washing line on a good drying day",
    "Stonecircle": "standing stones on the longest day, and the procession",
    "Birdbath": "a birdbath, one at a time please",
    "Beetleball": "the biggest dung ball anybody has seen, and the others",
    "Anthill": "an anthill, and the leaves coming home",
    "Microscope": "a microscope, and what was under it",
    "Heartbeat": "a heart at work, and the blood going round",
    "Waterhole": "a waterhole at five o'clock, when nobody eats anybody",
    "Weddingcake": "a wedding cake, and the mice who have found it",
    "Flowerpot": "a sunflower in a pot, and the gnomes who look after it",
    "Flytrap": "a Venus flytrap in a pot, counting to two",
    "Dandelionclock": "a dandelion clock, and who is going with the seeds",
    "Divingbell": "a diving bell with two people in it, and divers",
    "Beaverlodge": "a beaver lodge, and the logs still coming",
    "Batroost": "a cave roof full of bats, and the ones who are up",
    "Chrysalis": "a butterfly getting out of its chrysalis, and the next eight",
    "Bonsai": "a bonsai and its gardeners",
    "Anvil": "a smith at the anvil, and a queue of horses",
    "Potterswheel": "a vase on the wheel, and all the pots before it",
    "Sewingmachine": "a sewing machine and one endless hem",
    "Puppetshow": "a puppet booth, a crocodile and the front two rows",
    "Volcano": "a volcano, and people who came to look",
    "Helterskelter": "a helter-skelter, and the queue for a mat",
    "Typewriter": "a typewriter half way down the page, and the post flying",
    "Rockinghorse": "a rocking horse with a rider, and eleven small ones",
    "Jackinthebox": "a jack-in-the-box, out, and everybody jumping",
    "Sphinx": "a sphinx, three pyramids and a camel train",
    "Peacock": "a peacock with his tail up, and hens walking past",
    "Mousetrap": "a mousetrap, and mice carrying off the cheese",
    "Countdown": "a rocket on its pad with the count at three",
    "Bandstand": "a bandstand with the band in, and couples waltzing",
    "Stargazers": "an observatory with its telescope out, and the queue",
    "Trampoline": "five people on one trampoline, and a queue with a dog in it",
    "Seesaw": "an elephant on a seesaw, and every mouse there is",
    "Dinohall": "a long-necked skeleton in a museum, and a school trip",
    "Eggtooth": "a dinosaur half out of its egg, and the family come to look",
    "Storybook": "a pop-up book with a castle in it, and everybody who lives there",
    "Birdcage": "a birdcage with its door open, and one who likes it in there",
    "Safarijeep": "a safari jeep, everybody looking the wrong way",
    "Greenhouse": "a greenhouse full of pots, and its gardeners",
    "Anatomy": "a skeleton on a stand, waving, and a class taking notes",
    "Teslacoil": "a coil throwing sparks, and hair standing on end",
    "Tophat": "a top hat with a rabbit in it, and cards in the air",
    "Ark": "an ark, and two of everything on the way up",
    "Lobstercatch": "a lobster pot, and a discussion about getting out",
    "Boiledegg": "a boiled egg, and the toast soldiers coming",
    "Snakecharmer": "a cobra coming up out of its basket, and the one tune",
    "Swordinstone": "a sword in a stone, and a queue of knights",
    "Lightbulb": "a light bulb being changed, by nineteen people and some moths",
    "Submarine": "a submarine with its periscope up, fish, divers and ducks",
    "Ropebridge": "a rope bridge between two cliffs, and crocodiles underneath",
    "Knittingball": "a ball of wool with a scarf begun, and the cats who found it",
    "Magnifier": "a beetle under a magnifying glass, and what is queueing",
    "Puzzlecube": "a puzzle cube half way through a turn, and everybody at it",
    "Winepress": "a vat of grapes with six people treading them",
    "Golfgreen": "the eighteenth green, and a ball that stopped",
    "Shipinabottle": "a ship in a bottle, and people asking how",
    "Mountaintop": "a mountain with thirteen people roped up it, and goats",
    "Easel": "a picture on an easel, and a painter who is not happy with it",
    "Bigbrolly": "an umbrella with nine people and dogs under it, and ducks who do not mind",
    ("nucleus", "Octopus"): "an octopus juggling, with four arms to spare",
    "Teapot": "a teapot pouring, with a dormouse under the lid",
    "Cello": "a cello with its bow across it, and everybody it plays with",
    "Honeybear": "a bear with its paw in the honey, and the bees on their way",
    "Bellowscamera": "a camera on three legs, the man under the cloth, and people holding still",
    "Weighingscales": "a pair of scales, on which the mouse is heavier",
    "Hourglass": "an hourglass with people digging in both ends",
    ("nucleus", "Robot"): "a tin robot with a key in its back, and thirteen small ones",
    "Hermitcrab": "a hermit crab in a good shell, and a queue for it by size",
    ("nucleus", "Magnet"): "a magnet, and the whole of the kitchen drawer",
    "Gumball": "a gumball machine and a queue of children",
    "Toaster": "a toaster, breakfast walking round it",
    "Kangaroo": "a kangaroo with a joey, and the mob hopping round",
    "Frogking": "a frog who is king, his court on lily pads",
    "Longship": "a longship under sail, dolphins round it",
    "Lionrock": "a lion on a rock, his pride walking round it",
    "Shoehouse": "a boot with a family in it",
    "Accordion": "an accordion, and couples dancing",
    "Wheelbarrow": "a barrow full of pumpkins, and the gardeners",
    "Circuscannon": "a circus cannon with somebody in it, and clowns",
    "Tuba": "a tuba, and a band of mice",
    "Boxingring": "a boxing ring, two boxers and the crowd",
    "Rubberduck": "one very big rubber duck and a great many small ones",
    "Gorillatower": "a gorilla up a tower, and aeroplanes",
    "Burger": "a burger with everything in it, and chips",
    "Digger": "a digger at the edge of its hole, and the gang",
    "Nightbus": "a bus with two floors, everybody on it asleep",
    "Drumkit": "a drum kit, somebody at it, and the front row",
    "Anglerfish": "an anglerfish, its light, and everybody going to look",
    "Hydrant": "a fire hydrant and every dog in the street",
    "Armchair": "an armchair, the cat asleep in it, and the mice",
    "Pram": "a pram, somebody awake in it, and the toys",
    "Rollerskate": "one roller skate with wings, and skaters",
    "Skullgarden": "a skull with flowers growing out of it",
    "Television": "a television with the match on inside it",
    "Genie": "a genie out of its lamp with its arms folded",
    "Armour": "a suit of armour with nobody in it",
    "Sidecar": "a motorbike and a dog in the sidecar",
    "Popcorncart": "a popcorn cart, popping",
    "Nutcracker": "a wooden soldier who cracks nuts",
    "Fireengine": "a fire engine with its ladder up",
    "Swanboat": "a swan boat with two people in it",
    "Sundae": "an ice cream sundae with two spoons",
    "Longneck": "a giraffe with birds round her head",
    "Rhino": "a rhinoceros and the people it has surprised",
    "Clawmachine": "a claw machine that has nearly got him",
    "Tugboat": "a tug, its smoke and the gulls that go with it",
    "Cementmixer": "a cement mixer and the people waiting for it",
    "Kennel": "a dog asleep on the wrong part of his kennel",
    "Onemanband": "a one-man band and everybody dancing",
    "Conjuror": "a rabbit coming out of a hat, with the cards still in the air",
    "Walrus": "a walrus on the ice, with his neighbours",
    "Ostrich": "an ostrich with its head in the sand",
    "Moonlander": "a moon lander with its ladder down",
    "Jukebox": "a jukebox and two people who like this one",
    "Grandpiano": "a grand piano, its player and her pages",
    "Racingcar": "a racing car and the crowd round the track",
    "Stagecoach": "a stagecoach, its horses and everybody aboard",
    "Crocbird": "a crocodile with her mouth open, and the bird that does her teeth",
    "Winchman": "a helicopter coming down for one person on a ladder",
    "Phonebox": "a telephone box that is ringing, and the queue",
    "Bumblebee": "a bumblebee over a ring of flowers and hives",
    "Tramcar": "a tram with people upstairs, going to the end and back",
    "Fourposter": "a four-poster bed with three asleep in it, and the sheep",
    "Mammoth": "a mammoth in his winter coat, with the hunters keeping back",
    "Paintedwagon": "a painted caravan with the kettle on",
    "Trebuchet": "a trebuchet, just letting go",
    "Triceratops": "a horned dinosaur among her ferns",
    "Chameleon": "a chameleon on a branch, with one fly to go",
    "Barberschair": "somebody half way through a haircut",
    "Brassdiver": "a diver in a brass helmet, and the fish who have come to look",
    "Bagpiper": "a piper in his kilt, among the sheep and thistles",
    "Steamroller": "a steamroller doing the road to the coast",
    "Falseteeth": "a set of clockwork teeth that has got out of the glass",
    "Stegosaurus": "a stegosaurus, her young, and the ferns",
    "Mermaidrock": "a mermaid on her rock with a comb and a mirror",
    "Harpist": "somebody playing a harp to rows of chairs and one cat",
    "Piggybank": "a piggy bank with a coin half way in",
    "Gondolier": "a gondola with two in it and one who sings",
    "Campervan": "a camper van with its roof up, and the tents",
    "Barrelorgan": "a barrel organ, a man to turn it, and a monkey",
    "Shoptill": "an old shop till with the drawer open, and the shoppers",
    "Pirate": "a pirate with a wooden leg, among the chests and palms",
    "Ballelephant": "an elephant on a ball with a parasol, and the clowns",
    "Whitebear": "a white bear and two cubs on the last big floe",
    ("nucleus", "Nestingdolls"): "a nesting doll with her top half lifted off, and the rest in a ring",
    "Gnome": "a garden gnome fishing from a toadstool",
    "Mummycase": "a mummy on the way out of the case, among the cats and jars",
    "Highstriker": "a try-your-strength machine and a man with the mallet",
    "Snailhouse": "a snail with a house on its shell and the washing out",
    "Wrestlers": "two heavy wrestlers under a hanging roof, and the crowd",
    "Washer": "a washing machine with everything coming out, and a cat on top",
    "Tuktuk": "a three-wheeled taxi with everybody in it and a goat on the roof",
    "Hummingtop": "a humming top going round among the other toys",
    "Henlegs": "a hut on hen's legs with a ladder down, and skulls on posts",
    "Liontamer": "a lion sitting on a drum, and a tamer with a chair",
    "Knifewheel": "a knife thrower, and somebody spread out on the wheel",
    "Beekeeper": "a beekeeper with a frame of honey, a hive, and the bees",
    "Milkmaid": "a cow being milked by somebody on a stool",
    "Yeti": "a yeti with a mug, waving, and the climbers",
    "Dirigible": "an airship over a small town, with biplanes going round",
    "Samovar": "a samovar with its teapot on top, and the glasses going round",
    "Vampire": "a vampire getting up, and the bats",
    "Griffin": "a griffin on her nest with her wings up",
    "Minotaur": "a minotaur with an axe in a small maze",
    "Mowing": "somebody mowing a round lawn, and the neighbours",
    "Upholder": "somebody on one knee holding the world up, and the turtle and the sun going round",
    "Pegasus": "a winged horse going up off a cloud, and small temples",
    "Halfhorse": "a centaur with his bow drawn, and the targets",
    "Motorcycle": "a motorcycle and its rider, and the road round them with its diners",
    "Chopper": "a helicopter with its rotor turning, over the traffic",
    "Motley": "a jester on a drum, juggling, with the cards and the bells",
    "Bestseat": "a throne with a cat on it, and the king on the step",
    "Stingtail": "a scorpion with her tail up, and the tents and the palms",
    "Stonehead": "a great stone head being walked along on ropes",
    "Guitarist": "a guitarist standing on the amplifiers, and everybody's hands in the air",
    "Bigtelescope": "a big telescope with somebody at the eyepiece, and the planets",
    "Gargoyle": "a gargoyle on its corner with its wings half open, and the roofs and bats",
    "Hangingten": "a surfer in front of the curl of a wave, and the beach",
    "Samurai": "a samurai with his sword up because of a wasp, among gates and lanterns",
    "Sloth": "a sloth on its back under a bough, and the forest floor below",
    "Bearfishing": "a bear in the river with a salmon in its mouth, and more on the way",
    "Bigmantis": "a mantis with its arms folded, and the grasshoppers and butterflies",
    "Weathervane": "a cockerel turning on its pole over a roof, and all the weather there is",
    "Bullfighter": "a bull and somebody with a cloth, and the crowd's hands up",
    "Cupid": "a small person on a cloud with wings and a bow, and the people it was meant for",
    "Narwhals": "three narwhals up through the ice, and who lives on it",
    "Hippopotamus": "a hippopotamus with her mouth open and the birds doing her teeth",
    "Skijumper": "a ski jumper past the end of the hill, and the judges",
    "Fortuneteller": "a fortune teller at her table with the glass ball, the cards and the cat",
    "Rodeo": "a horse with its back legs in the air and somebody still on it, for now",
    "Chinashop": "a bull with a dinner service on its back, being careful",
    "Balconyscene": "a lady on a balcony, somebody underneath with a lute, and a ladder round the back",
    "Nodding": "somebody in a rocking chair, and the scarf going twice round the floor",
    "Bootcaught": "a man on a jetty with a boot on the end of his line, and all the fish watching",
    "Strongman": "a strong man with a person sitting on each end of his weight",
    "Torchlady": "a tall lady with a torch and a crown, and the ferries going round",
    "Totempole": "a pole of a bear, a raven, a whale and a thunderbird, front and back",
    "Pincushion": "a porcupine at a birthday party with a balloon",
    "Yourmove": "an old lady playing chess with Death, and winning",
    "Tyreswing": "an orangutan in a tyre on a rope, waving",
    "Pancakeday": "a cook with two pancakes in the air and nineteen on the plate",
    "Castanets": "a dancer with castanets and a skirt in five flounces",
    "Midnightcoach": "a pumpkin for a coach, a lizard to drive it, and a clock that is not helping",
    "Worldturtle": "a turtle with four elephants on its back and the world on theirs",
    "Pelicanpost": "a pelican on a post with a cap, a bag and a beak full of letters",
    "Shortarms": "a tyrant trying to get into a jumper",
    "Allthewayround": "a dog so long that it has met its own tail",
    "Pizzatoss": "a cook throwing a very big pizza, and the oven",
    "Finishedwithpeas": "a baby in a high chair, with a spoon up and the bowl over",
    "Donotlook": "a head with snakes for hair, and those who looked",
    "Savings": "a dragon curled up on its gold with one eye open",
    "Twoonasaw": "a woodcutter and a bear on either end of a saw, and an owl who lives in the log",
    "Inthewet": "somebody singing on a lamp post with the umbrella held out",
    "Nolanding": "somebody having tea on a carpet that does not come down",
    "Whichofus": "a man on a stool and the one on his knee, and either might be talking",
    "Probablysour": "a fox reaching for the grapes, and that much short",
    "Otherside": "something with a long neck in the water, behind the two who came to photograph it",
    "Cloudynine": "a bad temper sitting on a cloud with a thunderbolt in each hand",
    "Goodboys": "a dog with three heads at a gate, one of them with the ball",
    "Lovelyday": "a piano on one last thread over somebody with the paper",
    "Nearlythere": "a boulder nearly at the top of its hill",
    "Afteryou": "two people with swords, and the last biscuit",
    "Allofthem": "a waiter with everybody's plates",
    "Wheelitin": "a wooden horse on wheels with somebody on the ladder under it",
    "Onlyawasher": "a very big tap that drips, and a man with a small spanner",
    "Behindtheears": "an elephant in the bath, doing its own back",
    "Overitwent": "a cow going over the moon, with a cat, a fiddle, a dish and a spoon",
    "Wrongside": "somebody sawing off the branch they are sitting on",
    "Halfwayin": "a pair of boots sticking out of a chimney, and the reindeer",
    "Bottomrow": "a pyramid of acrobats, and the one at the bottom",
    "Lookingatyou": "a cat pushing a vase off a table",
    "Thegeneral": "a statue of a general on a horse, with a pigeon on his hat",
    "Cannotreach": "a tyrant lizard with an ice cream it can't reach",
    "Donotdisturb": "somebody asleep in a hammock between two palms",
    "Keepthemgoing": "a man with six plates spinning, and trouble with two",
    "Smallbucket": "a high diver on the way down to a very small bucket",
    "Herturn": "a queen playing croquet with a flamingo and a hedgehog",
    "Runcible": "an owl and a cat in a boat, with honey and a small guitar",
    "Satonawall": "an egg on a wall, and all of the horses",
    "Threeofus": "a baker, a butcher and a candle maker in one tub",
    "Besideher": "a spider raising its hat to somebody on a tuffet",
    "Paddlefaster": "a moose in a canoe, and the mouse who is paddling",
    "Mindtheback": "a man in a kilt with a very big pole on end",
    "Nohurrying": "a fox on a penny-farthing, and the hounds",
    "Somebodysin": "a snowball with skis, a dog and several people in it",
    "Headdown": "an ostrich at full stretch, with a jockey",
    "Almosthamlet": "an ape at a typewriter, nearly there",
    "Abitofftheside": "a hedge being cut into a swan",
    "Higherplease": "a hippopotamus on a swing",
    "Catinfront": "a witch on a broom with the cat steering, over a roof",
    "Nowtherace": "a tortoise going through the tape, and the hare asleep",
    "Holdmyscarf": "a biplane with somebody standing on the top wing",
    "Thereistheboat": "a whale with a rowing boat on its spout",
    "Nearlyon": "a camel, and somebody most of the way on to it",
    "Anyonein": "a white bear at the door of an igloo with a bottle",
    "Mindyournose": "somebody bent right back under a burning pole, and the band",
    "Itisagiant": "a thin knight on a thin horse, and a windmill",
    "Holdverystill": "a man with a bow, and somebody with an apple on her head",
    "Threeofthem": "a troll under his bridge, and three goats going over it",
    "Wheresthelastone": "a centipede doing up its boots, and one of them missing",
    "Halfway": "a sheep half way through being shorn",
    "Doingthehall": "a cat in a crown riding the vacuum cleaner",
    "Andbreathe": "a flamingo taking the exercise class",
    "Handsfull": "an octopus doing the washing up",
    "Goodspot": "somebody fishing for stars off the end of the moon",
    "Nineofthem": "a princess on nine mattresses, and the pea",
    "Theysaidwhen": "a pig that has got wings, over the farm",
    "Notthatone": "a mole, a lawn, and a man with a mallet looking the other way",
    "Bessiewentfirst": "somebody under a parachute with a cow",
    "Signhere": "a stork over the roofs with a delivery",
    "Overdue": "somebody bringing all of the books back at once",
    "Coldfeet": "a ghost with a candle, a hot water bottle and rabbit slippers",
    "Nearlydone": "a dragon doing marshmallows for two knights",
    "Shutthatdoor": "a white bear in the refrigerator, eating",
    "Meetinthemiddle": "somebody and a dog on either end of one piece of spaghetti",
    "Onetoomany": "a balloon seller who has sold too few, on his way up",
    "Thismaysting": "a lion with a thorn in its paw, and a mouse with the pliers",
    "Andpointe": "a rhinoceros in a skirt, up on one toe",
    "Homedelivery": "a tortoise with a sofa on its back and two people still on that",
    "Secondverse": "a seal at a row of horns",
    "Allthecreases": "an elephant being ironed, as far as the ear",
    "Goodboy": "a postman up a lamp post, and the dog with his shoe",
    "Otherwayround": "a parrot on a barrel with a pirate on its shoulder",
    "Onesmallstep": "somebody with a flag on the moon, and whose lettuces those were",
    "Dontwakehim": "somebody asleep at the very end of a plank, and the fire brigade",
    "Rowsixtytwo": "a giraffe with a scarf on, and the end of it still being knitted",
    "Shelovesme": "a gorilla with a daisy, and most of the petals on the floor",
    "Theymatch": "a crocodile in a hat, with a handbag that looks out of itself",
    "Onlyahat": "a goat with most of the washing inside it",
    "Bringitback": "a dinosaur who has fetched the wrong stick",
    "Orderinthecourt": "a judge whose wig is a sheep, and is asleep",
    "Andtheyreoff": "a snail at the races, with a jockey up",
    "Lastoneleft": "an elephant on the last chair, and everybody who is out",
    "Holdthedoor": "a moose in a revolving door",
    "Visitinghours": "a giraffe in a hospital bed with its neck in plaster",
    "Bigwednesday": "a lion under the dryer with his mane in rollers",
    "Anythingtodeclare": "a kangaroo at the customs desk, and what looks out of her pouch",
    "Eyesopenplease": "a hippopotamus having her photograph taken in a booth",
    "Thatsafoul": "a mole who has come up through a snooker table",
    "Pagefour": "a horse on a bench with the paper",
    "Allofyou": "a duck who sees everybody across the road",
    "Onlylooking": "a cat in a diving mask at the goldfish bowl",
    "Fromthetop": "an octopus conducting, and the band",
    "Justtheone": "a gull with somebody's chips, and the somebody",
    "Inthirtyminutes": "a hen on a scooter with a delivery, some of it on the road",
    "Roomforonemore": "a very large dog in a lift, and everybody else",
    "Mindthetusks": "a walrus in the barber's chair, in lather up to the eyes",
    "Dontletgo": "a pig on water skis behind a boat a good deal smaller than he is",
    "Parksanywhere": "a gorilla in a very small car",
    "Lowerthanthat": "a bullfrog playing the double bass on a lily leaf",
    "Andopenwide": "a flytrap with five mouths, being fed with a very long spoon",
    "Androundthechest": "a python at the tailor's, and everybody on the tape",
    "Onlyaminute": "a tortoise with a parking ticket and a clamp on one foot",
    "Notthroughthedoor": "a cow being got in at the window upstairs",
    "Hemeanttodothat": "a moose in goal, with the ball on his antlers",
    "Onemorerow": "a sheep in an armchair, knitting herself",
    "Mindyourback": "a leopard having her spots done by monkeys",
    "Itcanwait": "a cockerel who has slept in, and the sun, which has not",
    "Everybodyacross": "a zebra lying down for a crossing, and everybody going over",
    "Itsabottletop": "a badger with a metal detector, who has walked past a dinosaur",
    "Notanotherstep": "a donkey who has sat down, and everybody who would like it to get up",
    "Itisawoodenone": "a captain asleep, and a woodpecker at his leg",
    "Itsaysdrycleanonly": "a polar bear with his coat out on the line, waiting for it to dry",
    "Allthetens": "an armadillo on his way to the pins",
    "Youmissedabit": "an anteater being used to do the carpet",
    "Nowopen": "a crab in a top hat, with a ribbon to cut",
    "Neutralexpression": "a llama in a photograph booth, as much of it as goes in",
    "Anyminutenow": "a sloth in the starting blocks, and a starter who has nodded off",
    "Movealongplease": "a koala on the underground, round the pole",
    "Itsuitsyou": "a skunk at the scent counter, trying them all",
    "Itfits": "a tiger in the cardboard box, and its very good bed",
    "Andtheotherseven": "an octopus being measured for a suit",
    "Betterorworse": "an owl at the optician's, with a mouse going along the third line",
    "Halfanhourround": "a swan out in a boat the shape of a gentleman",
    "Isthistheone": "a magpie in a nest of silver, still looking",
    "Itisnotintherules": "a swordfish at the fencing club",
    "Itkeepstherainoff": "somebody using a jellyfish for an umbrella",
    "Foramortgage": "a goose on a golden egg, and the bank with a chair",
    "Onewilldoit": "a frog in a crown, and a princess with a cloth to her mouth",
    "Nobodybreatheout": "a whale in a sardine tin, and five sardines being good about it",
    "Onceroundtheblock": "a dog in a flat cap taking six people for their walk",
    "Itisanutroast": "a turkey who has done the dinner himself",
    "Allthebettertohear": "a wolf in somebody else's bed, in her cap and her spectacles",
    "Itisgreener": "a cow up a ladder, seeing for herself",
    "Itsaysitonthemenu": "a toad in the hole, with a napkin on",
    "Ithadoneowner": "a goat who has had most of a car",
    "Pleasedonotgetup": "an otter who is the table, and four to supper",
    "Twolefttofind": "a panda on a bouncing ball with a face on it",
    "Itusedtobecolder": "a mammoth with a foot in each bowl of ice, and the fan on",
    "Bendyourknees": "a yeti on skis, doing as he was told",
    "Anyprizefromthetop": "a unicorn at the hoopla, with five on and one coming",
    "Whoturnsthemoff": "a stag with the lights still up in his antlers",
    "Couldyougetthat": "a tyrannosaur at the door, who cannot reach the bell",
    "Sixgoesforapenny": "a ram who has rung the bell with his head",
    "Onlyalittlescratch": "a hedgehog on his front having the needles",
    "Thecoral": "a lobster having his nails done",
    "Itwaspeckish": "a beaver playing what is left of the piano",
    "Kickfromthehip": "a shark in armbands, learning to swim",
    "Oneofthegirls": "a fox in a hen costume, sitting on a nest box",
    "Buzzhesaid": "a bear dressed as a bee, at the door of a hive",
    "Oneatatime": "a spider on eight roller skates",
    "Twicealongthetop": "a walrus brushing his tusks",
    "Cucumberslices": "a pig in a mud bath with a turban on",
    "Mindthestep": "a tortoise at his own front door in a dressing gown",
    "Leaveitwithme": "a rhinoceros holding everybody's hats and coats",
    "Itfoldsout": "two people on a camel watching the television",
    "Thereisonepieceover": "a platypus on the bench, and the two who have the drawing",
    "Shewonitatthefair": "a whale in a goldfish bowl, and the small girl who won it",
    "Straightdownhesaid": "a zebra half way through being painted",
    "Blessyou": "a dragon with a cold, and the knights who are standing well back",
    "Itwassoupwhenhesetoff": "a sloth with the soup, and the two who ordered it",
    "Itwentineasilyenough": "a snail moving house, and the men with the piano",
    "Everythingisfreshtoday": "a raccoon in a tall hat, serving from the dustbin",
    "Allofyouacross": "a crocodile seeing the ducklings over the road",
    "Twostepsback": "a hippopotamus dancing, and the heron he has dipped",
    "Thisisnottheallotment": "a mole who has come up on the moon",
    "Holdstillsir": "a knight who has rusted, and the tin opener",
    "Shehasawarmheart": "a robot on one knee, and the toaster he has asked",
    "Youarefeelingsleepy": "a hen sending a fox to sleep with a watch on a chain",
    "Andpointthetoe": "a bull at the barre, and three mice doing the same",
    "Heisgoodatthis": "a wolf blowing up the bouncy castle, and the pigs who have booked it",
    "Thismaytakesometime": "two snails with lances, on their way to one another",
    "Itsaiddonotopen": "a bear with his head in the jar, and everybody pulling",
    "Sixtyfoursixtyfive": "a sheep in bed, counting people over a fence",
    "Saysonesize": "a hippopotamus in a hammock, and the two trees",
    "Hereisyourtrouble": "a crocodile up out of the sink, and the plumber",
    "Nobodyaskedforanother": "a ram with the bagpipes, and those at the front",
    "Heathasgonein": "a tortoise with the chimney going, and his windows in",
    "Onthecountofthree": "an elephant on a sledge, with penguins on behind",
    "Anddonotbreathein": "a porcupine helping the dressmaker, who wants another pin",
    "Andhold": "an ant with a barbell, and three mice with the marks",
    "Itonlygoesuptohere": "a giraffe in a shower that was made for somebody else",
    "Hislipsmoved": "a frog with a ventriloquist on his knee",
    "Threeyearsrunning": "a tortoise who has won it again, and the hare, who is third",
    "Hesqueaks": "a duck in the bath with a rubber man",
    "Helikesit": "a dog whose turn it is to throw the stick",
    "Hesstillinit": "a bear who has been found in somebody's bed",
    "Onehumportwo": "a camel laid for tea",
    "Hecandoverbs": "a seal with a professor on his nose",
    "Itisdeceptivelyspacious": "a hermit crab being shown round a teapot",
    "Lefthandsideup": "an elephant hanging a picture, and a mouse who says left a bit",
    "Dotheycomeinones": "a flamingo who only wants the one shoe",
    "Halfasizeup": "a crocodile trying on shoes, and the girl with the shoe horn",
    "Splashanddash": "a snail in for new tyres, and the mice who do it",
    "Fourtowatch": "a mole up out of the road with a drill, and the four it takes to watch him",
    "Justrestinghiseyes": "a bearskin rug who is only lying down, and the tea on top of him",
    "Bendattheknees": "a hippopotamus in a wheelbarrow, and the hen whose turn it is",
    "Canyouseetheboard": "a giraffe in the front row at school",
    "Holditverygently": "a crab who has been given a balloon",
    "Furtherdown": "a plumber who has gone into a pelican, as far as his belt",
    "Hehasalabelon": "a crocodile being taken on holiday by the handle",
    "Thelightisnotgood": "an elephant threading a needle",
    "Morepretendtea": "a gorilla at a dolls' tea party",
    "Bestofthree": "a fox and a hen arm-wrestling over a barrel",
    "Comebye": "a sheep with a whistle, and three dogs in the pen",
    "Thatwasout": "a giraffe who is the umpire's chair, and two mice at tennis",
    "Paidinfull": "a narwhal in accounts, with the paid bills on the spike",
    "Itwillnotpop": "a hippopotamus going up on a bubble of gum",
    "Alreadyprovided": "a walrus who has brought his own chopsticks",
    "Stillorsparkling": "a camel with a tap in each hump",
    "Keepquitestill": "an elephant painting a mouse as large as life",
    "Ithasbeensometime": "a dodo at the lost property, who has come about an umbrella",
    "Hedoestricks": "a monkey with a barrel organ, and a man on a string",
    "Justoutforair": "a goldfish in a walking suit, out with the cat",
    "Holdmysandwich": "an ant with the bar over his head, and a strong man sitting down",
    "Holdstillmadam": "a hedgehog standing in for the pin cushion",
    "Itislovelyout": "a snowman in a deckchair with a tall drink",
    "Heisallours": "a very big cuckoo in a small nest, and the two who feed it",
    "Whoiswalkingwho": "one man being walked by eight dogs",
    "Fairwheel": "the big wheel, everybody in it, and the queue",
    "Hamsterwheel": "a hamster, at five past three in the morning",
    "Paddlesteamer": "a paddle steamer and the ducks who race it",
    "Spinningwheel": "a spinning wheel, and a cat who is helping",
    "Logrollers": "two men on one log, and the log is winning",
    "Unicycle": "a bear on one wheel on one wire, and eight sea lions",
    "Schoolglobe": "the globe off the top of the cupboard, turning",
    "Teacups": "a teapot, and the ride nobody should go on after lunch",
    "Carpets": "a palace at rush hour, for those who have carpets",
    "Piedpiper": "a man with a tune, and everyone it is meant for",
    "Krakenship": "a ship, and what has hold of it",
    "Wolfpack": "the one who sings, and those who run",
    "Henhouse": "a house on legs, ten hens and a fox",
    "Icecreamvan": "a van playing a tune, and everybody running",
    ("nucleus", "Cranes"): "a building site with lorries going round it",
    "Derby": "a horse race, riders up",
    "Velodrome": "cyclists on a banked track",
    "Skaters": "skaters round a fire, both ways",
    "Maypole": "a maypole and the eight who are dancing it",
    "Hive": "a straw hive with its bees out",
    "Sharks": "a small boat and what is going round it",
    "Koipond": "a lotus with koi going round under it",
    "Sushibelt": "a cook, and the plates going round",
    "Toytrain": "a fir tree and the train under it",
    "Broomsticks": "witches, cats and bats round the new moon",
    "Sleigh": "a sleigh and its reindeer over a village",
    "Vultures": "vultures over a cactus and a skull",
    "Biplanes": "biplanes round an airship",
    "Butterflybush": "a bush in flower, and its butterflies",
    "Swifts": "swifts round a church tower",
    "Hareandtortoise": "hares lapping tortoises",
    "Hats": "bowlers, top hats, sun hats, a witch's and a crown",
    "Books": "books fallen open, and piles of shut ones",
    "Gramophones": "gramophones, horns out, a record on each",
    "Luggage": "suitcases, trunks and a hat box in the air",
    "Bells": "bells with their clappers flying",
    "Peaks": "a small world all mountains",
    "Viaducts": "three viaducts going right round, arch after arch",
    "Bakes": "loaves, plaits, buns, pretzels and long sticks",
    "Sheaves": "corn in sheaves, ears out",
    "Cattle": "cows standing out all over",
    "Signposts": "signposts, no two agreed about the way",
    "Chairs": "kitchen chairs, ladder backs and stools",
    "Fly": "flies",
    "Eggshell": "broken halves of eggshell",
    "Tooth": "sharks' teeth, point first",
    "Fishbone": "fish bones, head to tail",
    "Toadcap": "small toadstools",
    "Ladybird": "ladybirds with their wing cases up",
    "Dragonfly": "dragonflies",
    "Trio": "water molecules, one large ball and two small",
    "Umbrella": "open umbrellas",
    "Envelope": "letters in envelopes",
    "Balloon": "balloons on strings",
    "Teacup": "teacups",
    "Paw": "paw prints",
    "Scallop": "scallop shells",
    "Duckling": "bath ducks",
    "Gingerbread": "gingerbread men",
    "Mitten": "mittens",
    "Brick": "toy bricks",
    "Pawn": "chess pawns",
    "Cherries": "cherries in pairs",
    "Pip": "pips",
    "Amphora": "jars with two handles",
    "Candle": "candles, lit",
    "Seahorse": "seahorses",
    "Sock": "odd socks",
    "Emmet": "ants",
    "Tumbleweed": "tumbleweeds",
    "Pumpkin": "small pumpkins",
    "Snowman": "snowmen",
    "Moth": "a moth coming to the light",
    "Ghost": "a ghost with a hem",
    "Bulb": "a light bulb, screw first",
    "Froglet": "a very small frog, half way through a jump",
    "Cog": "a cog out of a clock",
    "Chilli": "a chilli, point first",
    "Die": "a die, corner first",
    "Phage": "a virus on its legs",
    "Antibody": "a Y, each arm of it double",
    "Corpuscle": "a red cell of the blood",
    "Skyrocket": "a firework going up on its stick",
    ("cytoplasm", "Pencil"): "a pencil, sharp end first",
    "Mouse": "a mouse, tail out",
    "Bat": "a bat, wings out",
    "Peg": "a clothes peg, jaws first",
    "Nail": "a nail, point first",
    "Fishhook": "a fish hook with its barb",
    "Shoe": "a horseshoe",
    "Cork": "a champagne cork",
    "Arrow": "an arrow, three feathers to it",
    "Quill": "a goose quill, nib first",
    "Swallow": "a swallow",
    "Penguin": "a penguin, under water",
    "Hatchling": "a turtle, one day old",
    "Squid": "a small squid",
    "Beetle": "a stag beetle",
    "Peapod": "a pea pod, open",
    "Tulip": "a tulip on its stalk",
    "Holly": "two leaves of holly and the berries",
    "Kite": "a kite with bows on its tail",
    "Papercrane": "a crane folded out of paper",
    "Rocket": "a rocket, its fire behind it",
    "Satellite": "a satellite with its wings out",
    "Wineglass": "a wine glass",
    "Skillet": "a frying pan with an egg in it",
    "Axe": "an axe",
    "Shovel": "a spade",
    "Jigsaw": "one piece of a jigsaw",
    "Violin": "a violin",
    "Skull": "a skull",
    "Parachute": "a parachute, and whoever it is",
    "Shark": "a shark",
    "Manta": "a manta ray, wings half up",
    "Octopus": "an octopus, arms out behind",
    "Lobster": "a lobster, claws first",
    "Viper": "a snake, halfway through a bend",
    "Hedgehog": "a hedgehog",
    "Rabbit": "a rabbit in the middle of a jump",
    "Owl": "an owl, wings wide",
    "Gecko": "a gecko",
    "Scorpion": "a scorpion, tail over its back",
    "Daisy": "a daisy, face up",
    "Pear": "a pear, stalk first",
    "Cupcake": "a cupcake with a cherry on it",
    "Saw": "a handsaw",
    "Paintbrush": "a paintbrush, wet end first",
    "Sledge": "a sledge",
    "Drum": "a side drum and its sticks",
    "Crescent": "a new moon and one star",
    "Astronaut": "somebody in a space suit",
    "Broomstick": "a broomstick, and the hat riding it",
    "Cottage": "a cottage with a chimney",
    "Hand": "a hand, held up",
    "Pickaxe": "a pickaxe",
    "Hardhat": "a miner's hat, lamp lit",
    "Cartwheel": "a wheel off a cart",
    "Cow": "a cow",
    "Goat": "a goat",
    "Fox": "a fox",
    "Pig": "a pig",
    "Whale": "a whale, blowing",
    "Crocodile": "a crocodile, mouth open",
    "Camel": "a camel",
    "Bicycle": "a bicycle",
    "Bus": "a bus with two floors",
    "Dress": "a frock",
    "Trousers": "a pair of trousers",
    "Coathanger": "a coat hanger",
    "Heron": "a heron, waiting",
    "Firtree": "a fir tree",
    "Sheep": "a sheep",
    "Dog": "a dog, delighted",
    "Bear": "a bear on its hind legs",
    "Giraffe": "a giraffe",
    "Roo": "a kangaroo, half way through a hop",
    "Monkey": "a monkey, hanging about",
    "Turtle": "a turtle on a long journey",
    "Hummingbird": "a hummingbird",
    "Sprinter": "somebody running for it",
    "Ballerina": "a dancer on one toe",
    "Diver": "somebody who has left the high board",
    "Tent": "a tent with the door open",
    "Gristmill": "a windmill",
    "Beacontower": "a lighthouse, both beams lit",
    "Palm": "a palm tree",
    "Clef": "the curly thing at the front of the music",
    "Midgetsub": "a very small submarine",
    "Helicopter": "a helicopter",
    "Kettle": "a kettle",
    "Barrow": "a wheelbarrow",
    "Cockerel": "a cockerel, up before everybody",
    "Llama": "a llama, not impressed",
    "Leapfrog": "a frog, half way there",
    "Moose": "a moose, looking straight at you",
    "Stork": "a stork, with a delivery",
    "Dodo": "a dodo",
    "Mermaid": "a mermaid, not staying",
    "Unicorn": "a unicorn, rearing up",
    "Surfer": "somebody standing on a wave",
    "Cherub": "the one with the bow",
    "Broomrider": "somebody late for a coven",
    "Balloondog": "a dog, made of one long balloon",
    "Scooter": "a scooter",
    "Wateringcan": "a watering can",
    "Saxophone": "a saxophone",
    "Harp": "a harp",
    "Knight": "the piece that never goes straight",
    "Moustache": "a moustache, waxed",
    "Shades": "dark glasses, for a bright place",
    "Cobra": "a cobra, listening to the band",
    "Pelican": "a pelican, with room for more",
    "Toucan": "a toucan, mostly beak",
    "Runningbird": "an ostrich, flat out",
    "Kiwi": "a kiwi, looking for something it dropped",
    "Meerkat": "a meerkat, on duty",
    "Whiskers": "a walrus, sitting up for this",
    "Onehorn": "a rhinoceros, in the way",
    "Narwhal": "a narwhal",
    "Pterodactyl": "a pterodactyl, over the sea there used to be",
    "Dragon": "a dragon, a small one",
    "Centaur": "a centaur, making a point",
    "Tallship": "a galleon, all sail",
    "Tinman": "a robot, arms at its sides",
    "Skier": "somebody on skis, committed",
    "Unicyclist": "somebody on one wheel, arms out",
    "Rocker": "a rocking horse, going nowhere quickly",
    "Gramophone": "a gramophone",
    "Traction": "a tractor",
    "Babycarriage": "a pram, occupied",
    "Genielamp": "the kind of lamp you rub",
    "Archer": "somebody with a bow drawn",
    "Golfswing": "a golfer at the end of the swing",
    "Weathercock": "a cockerel on an arrow",
    "Stiltwalker": "somebody on stilts",
    "Greatstag": "a stag with great antlers",
    "Ringtail": "a lemur with its tail up",
    "Anteater": "an anteater",
    "Peacocktail": "a peacock trailing its tail",
    "Hangglider": "somebody under a hang glider",
    "Sailboard": "a windsurfer leaning out",
    "Pennyfarthing": "a bicycle with one great wheel",
    "Towercrane": "a building crane with a load on",
    "Rockingchair": "a rocking chair",
    "Openpiano": "a grand piano with the lid up",
    "Candelabra": "a branched candlestick",
    "Riddler": "a sphinx lying down",
    "Bigfoot": "something large and hairy, striding",
    "Drummerboy": "a drummer marching",
    "Trapeze": "somebody on a trapeze, holding by one hand",
    "Backhoe": "a digger with its arm out",
    "Bronco": "a horse bucking, with somebody on it",
    "Polevault": "a pole vaulter, half way over",
    "Javelineer": "somebody about to throw a javelin",
    "Slamdunk": "somebody leaping with a ball",
    "Stronglift": "somebody with a bar held up over their head",
    "Handstand": "somebody standing on their hands",
    "Enguarde": "a fencer, lunging",
    "Jester": "a jester in a hat with three points",
    "Strawman": "a scarecrow",
    "Rodandline": "somebody sitting fishing",
    "Squirrel": "a squirrel sitting up",
    "Mantis": "a praying mantis",
    "Marchhare": "a hare, running flat out",
    "Ibex": "an ibex with horns that go right over",
    "Toro": "a bull with its head down",
    "Desklamp": "a desk lamp",
    "Labscope": "a microscope",
    "Stitcher": "a sewing machine",
    "Shoppingtrolley": "a shopping trolley",
    "Fieldgun": "a cannon on its wheels",
    "Discusman": "somebody winding up to throw a discus",
    "Hurdler": "somebody going over a hurdle",
    "Sculler": "somebody rowing a very thin boat",
    "Highkick": "somebody kicking higher than their head",
    "Overarm": "a tennis player, serving",
    "Kickflip": "somebody on a skateboard",
    "Norseman": "somebody in a horned helmet with an axe and a round shield",
    "Sleuth": "a detective in a cape with a magnifying glass",
    "Flamenco": "a flamenco dancer with a fan up",
    "Stallion": "a horse up on its back legs",
    "Platypus": "a platypus",
    "Armadillo": "an armadillo",
    "Vulture": "a vulture, hunched",
    "Parrot": "a parrot on a perch",
    "Tonguetip": "a chameleon with its tongue out",
    "Gorilla": "a gorilla on its knuckles",
    "Carriagereturn": "a typewriter with a page in it",
    "Oneskate": "one roller skate",
    "Bathtub": "a bath with feet and a tap",
    "Smithsblock": "an anvil",
    "Shopclock": "a clock at ten past ten",
    "Cat": "a cat, going somewhere, tail up",
    "Dachshund": "a dachshund",
    "Elephant": "an elephant with its trunk up",
    "Dinosaur": "a dinosaur, one of the long ones",
    "Horse": "a horse at the gallop",
    "Swan": "a swan on the water",
    "Flamingo": "a flamingo on one leg",
    "Pinwheel": "a paper windmill on a stick",
    "Fan": "a folding fan, open",
    "Dinghy": "a sailing dinghy",
    "Biplane": "a biplane, coming in",
    "Airballoon": "a hot air balloon and its basket",
    "Pizzaslice": "a slice of pizza",
    "Pretzel": "a pretzel",
    "Pineapple": "a pineapple",
    "Racket": "a tennis racket",
    "Trophy": "a cup for winning",
    "Teeshirt": "a T-shirt",
    "Padlock": "a padlock, shut",
    "Guitar": "a guitar",
    "Migration": "feathers and swallows",
    "Icefloe": "bubbles and penguins",
    "Firstswim": "bubbles and small turtles",
    "Inkcloud": "spores and squid",
    "Leaflitter": "leaves and stag beetles",
    "Shelling": "fern ends and pea pods",
    "Bulbfield": "petals and tulips",
    "Advent": "snow and holly",
    "Blowyday": "leaves and kites",
    "Folding": "petals and paper cranes",
    "Liftoff": "sparks and rockets",
    "Overhead": "stars and satellites",
    "Toasting": "bubbles and wine glasses",
    "Fryup": "salt and frying pans",
    "Woodcutting": "shavings and axes",
    "Digging": "sand and spades",
    "Lastpiece": "buttons and pieces of a jigsaw",
    "Recital": "notes and violins",
    "Catacomb": "ash and skulls",
    "Airdrop": "dandelion seeds and parachutes",
    "Coastguard": "bubbles and sharks",
    "Glide": "krill and manta rays",
    "Eightarms": "sand and octopuses",
    "Lobsterpot": "salt and lobsters",
    "Snakegrass": "leaves and snakes",
    "Hibernation": "leaves and hedgehogs",
    "Warren": "sprigs and rabbits",
    "Nightwatch": "feathers and owls",
    "Suntrap": "splinters and geckos",
    "Underarock": "sand and scorpions",
    "Daisychain": "petals and daisies",
    "Perry": "leaves and pears",
    "Birthday": "confetti and cupcakes",
    "Sawmill": "shavings and saws",
    "Studio": "drops of paint and brushes",
    "Downhill": "snowflakes and sledges",
    "Marchpast": "notes and drums",
    "Bedtime": "stars and new moons",
    "Tether": "stars and somebody in a space suit",
    "Broomcupboard": "ash and broomsticks",
    "Catflap": "feathers and cats",
    "Walkies": "leaves and dachshunds",
    "Trunkcall": "dust and elephants",
    "Longago": "spores and dinosaurs",
    "Gallop": "leaves and horses",
    "Swanlake": "feathers and swans",
    "Saltlake": "salt and flamingos",
    "Seabreeze": "thistledown and paper windmills",
    "Teahouse": "petals and fans",
    "Regattaday": "bubbles and dinghies",
    "Airshow": "smoke and biplanes",
    "Highfive": "confetti and hands",
    "Digdeep": "broken bits and pickaxes",
    "Nightshift": "dust and miners' hats",
    "Cartload": "shavings and cartwheels",
    "Milking": "petals and cows",
    "Billygoat": "splinters and goats",
    "Afterdark": "leaves and foxes",
    "Sty": "drops and pigs",
    "Thereshe": "bubbles and whales",
    "Smile": "bubbles and crocodiles",
    "Saltroad": "sand and camels",
    "Downhillfast": "leaves and bicycles",
    "Threeatonce": "rain and buses",
    "Ballgown": "feathers and frocks",
    "Dryingday": "thistledown and trousers",
    "Tenpastten": "thistledown and clocks",
    "Wardrobe": "buttons and coat hangers",
    "Waterside": "drops and herons",
    "Treeline": "snow and fir trees",
    "Sheepcount": "thistledown and sheep",
    "Fetch": "leaves and dogs",
    "Picnicthief": "snow and bears",
    "Treetops": "leaves and giraffes",
    "Bounce": "grains and kangaroos",
    "Swingby": "petals and monkeys",
    "Slowlane": "bubbles and turtles",
    "Hoverby": "petals and hummingbirds",
    "Raceday": "confetti and runners",
    "Pirouette": "feathers and dancers",
    "Backflip": "drops and divers",
    "Campsite": "sparks and tents",
    "Millers": "feathers and windmills",
    "Guidinglight": "rain and lighthouses",
    "Desertisland": "rings and palm trees",
    "Sonata": "splinters and clefs",
    "Downscope": "bubbles and very small submarines",
    "Airlift": "snow and helicopters",
    "Brewup": "leaves and kettles",
    "Barrowload": "petals and wheelbarrows",
    "Crackofdawn": "petals and cockerels",
    "Highpasture": "snow and llamas",
    "Leapyear": "drops and leaping frogs",
    "Moosecall": "snow and moose",
    "Newarrival": "feathers and storks",
    "Notgoneyet": "leaves and dodos",
    "Onlyatlowtide": "bubbles and mermaids",
    "Onceuponatime": "sparks and unicorns",
    "Surfsup": "drops and surfers",
    "Lovestruck": "petals and cherubs",
    "Hallowseve": "leaves and witches",
    "Partytrick": "confetti and balloon dogs",
    "Zipalong": "rings and scooters",
    "Greenfingers": "petals and watering cans",
    "Latenightjazz": "rain and saxophones",
    "Plucked": "feathers and harps",
    "Twouponeacross": "grains and chess knights",
    "Waxed": "splinters and moustaches",
    "Sunnyspell": "sparks and dark glasses",
    "Charmed": "grains and cobras",
    "Goodcatch": "drops and pelicans",
    "Canopybar": "leaves and toucans",
    "Flatout": "grains and ostriches",
    "Afterlightsout": "leaves and kiwis",
    "Onduty": "grains and meerkats",
    "Hauledout": "snow and walruses",
    "Rightofway": "grains and rhinoceroses",
    "Underice": "bubbles and narwhals",
    "Cretaceous": "ash and pterodactyls",
    "Herebe": "sparks and dragons",
    "Halfandhalf": "petals and centaurs",
    "Treasurefleet": "drops and galleons",
    "Assemblyline": "splinters and robots",
    "Freshpowder": "snow and skiers",
    "Onewheel": "confetti and unicyclists",
    "Nurseryfloor": "feathers and rocking horses",
    "Seventyeight": "rain and gramophones",
    "Ploughing": "grains and tractors",
    "Firstouting": "petals and prams",
    "Threewishes": "sparks and magic lamps",
    "Bullseye": "darts and archers",
    "Fore": "dust and golfers",
    "Northbyabit": "leaves and weathercocks",
    "Upstairswindows": "confetti and people on stilts",
    "Rutting": "leaves and great stags",
    "Sunworship": "petals and lemurs",
    "Antsforsupper": "dust and anteaters",
    "Showingoff": "feathers and peacocks",
    "Offthecliff": "darts and hang gliders",
    "Stiffbreeze": "drops and windsurfers",
    "Sundayclub": "petals and penny farthings",
    "Goingup": "bricks and tower cranes",
    "Onthestoop": "snow and rocking chairs",
    "Concerto": "notes and grand pianos",
    "Candlelit": "sparks and candlesticks",
    "Fourlegsatdawn": "dust and sphinxes",
    "Blurryphotograph": "snow and something large",
    "Halfabeatbehind": "confetti and drummers",
    "Nonet": "stars and trapeze artists",
    "Roadworks": "splinters and diggers",
    "Eightseconds": "dust and bucking horses",
    "Overthebar": "feathers and pole vaulters",
    "Personalbest": "darts and javelin throwers",
    "Buzzerbeater": "stars and people leaping with a ball",
    "Cleanandjerk": "rings and weightlifters",
    "Upsidedownday": "confetti and people on their hands",
    "Touche": "splinters and fencers",
    "Allfools": "confetti and jesters",
    "Crowsdontmind": "barley and scarecrows",
    "Quietafternoon": "drops and people fishing",
    "Wheredidiputit": "acorns and squirrels",
    "Longstare": "leaves and mantises",
    "Boxingmatch": "petals and hares",
    "Nofootholds": "snow and ibexes",
    "Redrag": "dust and bulls",
    "Homework": "pencils and desk lamps",
    "Tenfold": "diatoms and microscopes",
    "Hemming": "buttons and sewing machines",
    "Wonkywheel": "tickets and shopping trolleys",
    "Noongun": "ash and cannons",
    "Ancientgames": "leaves and discus throwers",
    "Overthethird": "darts and hurdlers",
    "Backwardsonpurpose": "drops and scullers",
    "Highkicks": "splinters and people kicking",
    "Secondserve": "stars and tennis players",
    "Kerbside": "bolts and skateboarders",
    "Longshipweather": "snow and people in horned helmets",
    "Elementary": "splinters and detectives",
    "Redskirts": "petals and flamenco dancers",
    "Reared": "dust and rearing horses",
    "Noneofthese": "bubbles and platypuses",
    "Rolledup": "ash and armadillos",
    "Nohurry": "bones and vultures",
    "Repeatafterme": "feathers and parrots",
    "Lastofafly": "flies and chameleons",
    "Knuckles": "leaves and gorillas",
    "Firstline": "notes and typewriters",
    "Topofthestairs": "confetti and roller skates",
    "Bathnight": "bubbles and baths",
    "Lookup": "sparks and anvils",
    "Chimneys": "snow and cottages",
    "Overthehills": "thistledown and hot air balloons",
    "Takeaway": "salt and slices of pizza",
    "Bakersdozen": "salt and pretzels",
    "Tropical": "drops and pineapples",
    "Matchpoint": "shuttlecocks and rackets",
    "Prizegiving": "confetti and cups",
    "Washday": "bubbles and T-shirts",
    "Lockandkey": "keys and padlocks",
    "Campfire": "sparks and guitars",
    "Popcorn": "a piece of popcorn",
    "Clover": "a clover with four leaves",
    "Rose": "a rose on a short stem",
    "Shuttlecock": "a shuttlecock, cork first",
    "Carrot": "a carrot, point first",
    "Lantern": "a lantern with its handle up",
    "Firefly": "a firefly, lamp behind",
    "Ticket": "a ticket with a corner clipped",
    "Icicle": "three icicles off one ledge",
    "Iceskate": "a skating boot on its blade",
    "Bauble": "a glass ball off a tree",
    "Handbell": "a handbell",
    "Welly": "a rubber boot",
    "Bucket": "a bucket, handle up",
    "Anchor": "a ship's anchor",
    "Lilypad": "a lily pad and its flower",
    "Lifebelt": "a lifebelt",
    "Bowler": "a bowler hat, blown along",
    "Saturn": "a world with a ring round it",
    "Crown": "a crown",
    "Bugle": "a bugle",
    "Screw": "a wood screw",
    "Spanner": "a spanner",
    "Mallet": "a mallet",
    "Match": "a lit match",
    "Ammonite": "an ammonite",
    "Trilobite": "a trilobite",
    "Barley": "an ear of barley",
    "Toast": "buttered toast",
    "Apple": "an apple",
    "Banana": "a banana",
    "Heart": "a heart",
    "Thunderbolt": "a bolt of lightning, as on a warning sign",
    "Specs": "a pair of spectacles",
    "Bottle": "a corked bottle",
    "Sandglass": "an hourglass",
    "Fork": "a table fork",
    "Comet": "a comet and its tail",
    "Book": "a book fallen open",
    "Suitcase": "a suitcase with two straps",
    "Locomotive": "a small steam engine",
    "Crab": "a crab, claws up",
    "Doughnut": "a ring doughnut",
    "Cheese": "a wedge of cheese",
    "Icecream": "two scoops in a cone",
    "Strawberry": "a strawberry under its green star",
    "Pinecone": "a pine cone, open",
    "Snail": "a snail, horns first",
    "Spider": "a spider, all eight legs",
    "Caterpillar": "a caterpillar, humped",
    "Chair": "a plain wooden chair",
    "Scissors": "scissors, a little open",
    "Reel": "a reel of thread",
    "Sword": "a sword, point first",
    "Shield": "a knight's shield",
    "Scroll": "a scroll, half unrolled",
    "Flask": "a chemist's flask",
    "Magnet": "a horseshoe magnet",
    "Telescope": "a brass telescope on three legs",
    ("cytoplasm", "Nest"): "a nest with two eggs in it",
    ("cytoplasm", "Cactus"): "a cactus in a pot, arms up",
    ("cytoplasm", "Ladder"): "a short ladder",
    "Cobweb": "down, and now and then a fly",
    "Hatchery": "feathers and eggshell",
    "Feeding": "fish bones and teeth",
    "Quayside": "rain and fish bones",
    "Toadwood": "spores and toadstools",
    "Lawn": "sprigs and ladybirds",
    "Reedbed": "drops and dragonflies",
    "Solution": "bubbles and water molecules",
    "Downpour": "rain and umbrellas",
    "Mailroom": "confetti and letters",
    "Fairground": "confetti and balloons",
    "Teatime": "petals and teacups",
    "Tracks": "dust and paw prints",
    ("pair", "Seabed"): "sand grains and scallops",
    "Bathtime": "bubbles and bath ducks",
    "Bakery": "sugar and gingerbread men",
    "Snowday": "snow and lost mittens",
    "Playroom": "scraps and toy bricks",
    "Endgame": "draughts and pawns",
    "Cordial": "juice and cherries",
    "Harvest": "leaves and small pumpkins",
    "Slicing": "juice and pips",
    "Tomb": "sherds and whole jars",
    "Vespers": "soot and candles",
    "Eelgrass": "bubbles and seahorses",
    "Laundry": "suds and odd socks",
    "Foragers": "cut leaves and ants",
    "Drought": "dust and tumbleweeds",
    ("pair", "Snowmen"): "snow and snowmen",
    "Lamplight": "dust and moths",
    "Haunting": "soot and ghosts",
    "Filament": "sparks and light bulbs",
    "Croaking": "rain and small frogs",
    "Horology": "brass shavings and cogs",
    "Spice": "salt and chillies",
    "Wager": "coins and dice",
    "Infection": "germs and the viruses that land on them",
    "Immunity": "drops and antibodies",
    ("pair", "Bloodstream"): "plasma and red cells",
    "Fireworks": "sparks and rockets",
    "Schoolroom": "shavings and pencils",
    "Crumbs": "crumbs and mice",
    "Roost": "splinters and bats",
    "Linen": "petals and clothes pegs",
    "Joinery": "shavings and nails",
    "Angling": "drops and fish hooks",
    "Farriery": "sparks and horseshoes",
    "Uncorked": "bubbles and corks",
    "Volley": "splinters and arrows",
    "Scriptorium": "sand for the ink, and quills",
    "Matinee": "salt and popcorn",
    "Luck": "sprigs and four-leaved clovers",
    "Valentine": "petals and whole roses",
    "Rally": "feathers and shuttlecocks",
    "Kitchengarden": "soil and carrots",
    "Procession": "sparks and lanterns",
    "Glowflies": "spores and fireflies",
    "Fare": "what the clippers cut out, and tickets",
    "Thaw": "drops, and icicles letting go",
    "Rink": "snow and skating boots",
    "Yuletide": "snow and glass balls",
    "Ringing": "notes and handbells",
    "Splashing": "rain and rubber boots",
    "Bailing": "drops and buckets",
    "Moorings": "bubbles and anchors",
    "Lilypond": "drops and lily pads",
    "Overboard": "bubbles and lifebelts",
    "Commuters": "rain and bowler hats",
    "Spaceflight": "stars and ringed worlds",
    "Coronation": "confetti and crowns",
    "Fanfare": "confetti and bugles",
    "Fixings": "splinters and screws",
    "Repairs": "shavings and spanners",
    "Carpentry": "splinters and mallets",
    "Kindling": "ash and lit matches",
    "Fossils": "sand and ammonites",
    "Ordovician": "sand and trilobites",
    "Threshing": "chaff and ears of barley",
    "Breakfast": "salt and buttered toast",
    "Windfalls": "leaves and apples",
    "Tropics": "drops and bananas",
    "Sweethearts": "petals and hearts",
    "Thunderstorm": "rain and bolts of lightning",
    "Reading": "feathers and spectacles",
    "Castaway": "drops and corked bottles",
    "Waiting": "sand and hourglasses",
    "Supper": "salt and forks",
    "Meteors": "sparks and comets",
    "Bookshop": "feathers, and books fallen open",
    "Departures": "paper scraps and suitcases",
    "Trainset": "ash and small steam engines",
    "Rockpool": "drops and crabs",
    "Elevenses": "sugar and doughnuts",
    "Larder": "crumbs and wedges of cheese",
    "Promenade": "drops and dropped ice creams",
    "Strawberries": "leaves and strawberries",
    "Firwood": "snow and pine cones",
    "Afterrain": "rain, and the snails that come out in it",
    "Webbing": "silk, and what made it",
    "Nibbling": "leaves, and what is eating them",
    "Movingday": "splinters and chairs",
    "Haircut": "feathery snips and scissors",
    "Haberdashery": "buttons and reels of thread",
    "Duelling": "sparks and swords",
    "Heraldry": "petals and shields",
    "Decrees": "ash and scrolls",
    ("pair", "Laboratory"): "bubbles and flasks",
    ("pair", "Filings"): "iron filings and magnets",
    "Stargazing": "stars, and telescopes to see them with",
    "Nesting": "feathers and nests",
    "Mirage": "sand and cactuses",
    "Scrumping": "leaves, and ladders to reach them",
    "Clutch": "eggs on the day they hatch",
    "Moon": "the month: eight moons from new to full round a full one",
    "Coral": "staghorn coral, forking to blunt tips",
    "Bones": "long bones crossed, a spine wound round them",
    "Web": "orb webs across a frame of twigs, a spider or two",
    "Scallops": "scallop shells standing out like a grotto's roof",
    "Tuft": "tufts of bent grass, a few in flower",
    "Acorns": "acorns in their cups, on twigs with oak leaves",
    "Plumes": "plumes with barbed vanes, all lying one way",
    "Cactus": "round cacti, ribbed and spined, a few in flower",
    "Jaws": "two round jaws of teeth facing one another",
    "Molecule": "a folded molecule, balls on sticks",
    "Caps": "toadstools with their feet together",
    "Jellies": "jellyfish drifting round on three levels",
    "Firs": "a wood of small firs in skirts",
    "Grove": "round-headed trees, as a child draws them",
    "Posy": "open flowers on short stalks",
    "Band": "horns, drums and bells pointing outward",
    "Toolbox": "hammers, spanners, saws and screwdrivers",
    "Reels": "cotton reels, each one's thread going to the next",
    "Flutter": "butterflies going round on three tilted ways",
    "Marchers": "ants in file on hoops of twig, some with a leaf",
    "Clocks": "six clock faces, no two agreeing",
    "Atom": "balls racing round a knot of balls on tilted hoops",
    "Crockery": "teapots, jugs and stacks of cups, feet together",
    "Boots": "laced boots standing out every way",
    "Castle": "six small castles on one world, each with its flag",
    "Fruitbowl": "apples, pears, bananas and grapes",
    "Allotment": "carrots, turnips, leeks and radishes, pulled up",
    ("nucleus", "Chessmen"): "the whole rank of chessmen, back to back",
    "Anchors": "anchors on their chains, let go every way",
    "Crabs": "crabs with their claws up",
    "Rockets": "rockets of the old kind, leaving",
    "Traffic": "toy cars, lorries and buses on three ring roads",
    "Satellites": "satellites going round a small striped world",
    "Carousel": "a fairground carousel of horses, two rows going round",
    "Lamp": "the lens out of a lighthouse, going round",
    "Village": "houses, steeples and lanes, right round the ball",
    "Waterwheel": "a waterwheel turning between its trestles",
    "Flotilla": "three fleets sailing past each other",
    "Feast": "six places laid, a glass at every corner",
    "Icebloom": "snow crystals edge to edge, no two alike",
    "Ziggurat": "six step pyramids back to back",
    "Vault": "the ribs and rose windows of a round church",
    "Railway": "three round railways with a train on each",
    ("nucleus", "Balloons"): "hot air balloons, all let go at once",
    "Pomegranate": "a pomegranate torn open on its seeds",
    "Masks": "carnival masks, cut through at the eyes and mouth",
    "Pendulums": "rows of pendulums, each a little faster than the last",
    "Weathercocks": "weathercocks swinging to one wind",
    ("membrane", "Sunflowers"): "sunflowers turning to a sun that goes round them",
    "Watchers": "pairs of eyes, following something behind you",
    "Compasses": "compasses hunting for a north that wanders",
    "Brollies": "umbrellas from above, being twirled",
    "Carillon": "bells rung in rounds",
    "Mobiles": "hanging mobiles, arms under arms",
    "Dominoes": "rows of dominoes going down and getting up",
    "Kites": "kites leaning on one wind",
    "Cranes": "tower cranes slewing over a town",
    "Herds": "a painted cave's bulls, horses and deer",
    "Hands": "hands stencilled on a cave's wall",
    "Starfish": "starfish on a rock at low water",
    "Slices": "oranges and lemons cut across, tipping",
    "Fishbones": "backbones and ribs, head and tail",
    "Beetles": "a collector's beetles in level rows",
    "Autumn": "maple leaves rocking down",
    "Whales": "pods of whales, calves beside",
    "Puzzle": "a jigsaw half done, its loose pieces turning over",
    "Cutlery": "a place laid, over and over",
    "Planets": "ringed worlds, a moon round each",
    "Germs": "rods with tails, shivering",
    "Wheat": "ripe wheat in gusts",
    "Geckos": "geckos going up a wall",
    "Bamboo": "clumps of jointed bamboo with sprays of leaves",
    "Pines": "the edge of a pine wood, three trees deep",
    "Owls": "owls on branches, putting their heads on one side",
    "Snails": "snails and the roads they have made",
    "Hares": "hares running, and one in three sitting up to look",
    "Frogs": "frogs from above, sitting and jumping",
    "Bicycles": "bicycles rocking to and fro",
    "Suits": "hearts, clubs, diamonds and spades, turning over",
    "Keys": "old keys hanging up, no two alike",
    "Dinghies": "small boats leaning over on their own bit of water",
    "Chromosomes": "chromosomes, doubled and banded",
    "Neurons": "nerve cells reaching for one another",
    "Bottles": "shelves of bottles and flasks",
    "Moons": "the moon's whole month in rows",
    "Spiders": "spiders let down on their threads",
    "Washing": "washing out on its lines",
    "Starbursts": "shells bursting, each at another moment",
    "Chandeliers": "chandeliers on their chains, two tiers alight",
    "Birdcages": "birdcages, a bird on the perch in each",
    "Hourglasses": "hourglasses, turned over before the sand is out",
    "Fiddles": "fiddles and their bows, hung up to dry",
    "Rungs": "ladders put up against nothing",
    "Casements": "the windows across the street, flowers under each",
    "Gaslights": "a street's lamps, going away round the corner",
    "Swans": "swans on still water, each over its reflection",
    "Paperdolls": "chains of paper dolls, hand in hand",
    "Grapes": "a vine on its wires, bunches under the leaves",
    "Horseshoes": "horseshoes nailed up, a few the wrong way round",
    "Penguins": "penguins in rows, keeping warm",
    "Skulls": "skulls over crossed bones, on shelves",
    "Thistles": "thistles gone over a hillside",
    "Swords": "two swords crossed behind a shield",
    "Buoys": "bell buoys in a swell",
    "Stags": "stags on the skyline, listening",
    "Monkeys": "monkeys swinging along a creeper by one arm",
    "Crocodiles": "crocodiles, yawning now and then",
    "Turtles": "sea turtles on their way back",
    "Mantas": "mantas flying wing over wing",
    "Dragonflies": "dragonflies holding still, then not",
    "Squirrels": "squirrels sitting up with something",
    "Flamingos": "flamingos on one leg each",
    "Bison": "bison off a cave roof",
    "Stalactites": "stone dripping down to stone growing up",
    "Baretrees": "winter trees, every twig showing",
    "Twisters": "twisters going round on their toes",
    "Rainclouds": "rainclouds in a row, raining",
    ("membrane", "Dandelions"): "dandelion clocks, going",
    "Oars": "rowing eights from above, pulling",
    ("membrane", "Teapots"): "teapots pouring and stopping",
    "Alleycats": "cats along the top of a fence",
    "Signals": "railway signals changing their minds",
    "Breakers": "great waves, about to come down",
    "Icicles": "icicles along a gutter, some dripping",
    "Arches": "an aqueduct, arches on arches",
    "Palmgrove": "palms along a front, all leaning one way",
    "Cactusrow": "cactuses with their arms up",
    "Cartwheels": "cartwheels going round",
    "Carpstreamers": "cloth carp swimming up the wind",
    "Fans": "paper fans fluttering",
    "Festmasks": "masks for one night, hung by the door",
    "Knotwork": "rope tied in a figure of eight",
    "Skiers": "skiers, none able to stop",
    "Climbers": "climbers on one rope",
    "Dancers": "dancers, skirts out, going round",
    "Gables": "tall thin canal houses, no two gables alike",
    "Trams": "trams under their wires",
    "Elephantwalk": "elephants walking in line",
    "Nightmail": "the night mail going round, smoke and all",
    "Caravan": "camels nose to tail, and one who knows the way",
    "Twobytwo": "everybody, two by two",
    "Seaserpent": "a sea serpent in hoops, and a small boat",
    "Longdog": "a dog that goes all the way round",
    "Paperdragon": "the new year's dragon on its poles",
    "Tapestry": "an invasion, sewn",
    "Chariots": "four horses and a chariot, round a jar",
    "Jousting": "knights, all of them late",
    "Conga": "everybody at the party, holding on",
    "Longships": "longships in line, oars down",
    "Ducklings": "a duck and eleven more",
    "Scrollwork": "a vine carved along the top of a wall, birds in it",
    "Bigdipper": "a big dipper with no way off",
    ("membrane", "Rooftops"): "the tops of houses, with cats",
    "Glyphs": "a wall covered in writing that is all birds and eyes",
    "Sleddogs": "a sled, five dogs, and somebody holding on",
    "Monkeyvines": "monkeys going along a creeper hand over hand",
    "Dinosaurs": "dinosaurs on the way somewhere, the small one late",
    "Circusparade": "the circus coming in by the high street",
    "Witches": "witches on a clear night, two with cats",
    "Biggerfish": "six fish, each about to be eaten, and a net",
    "Trafficjam": "a traffic jam: a bus, hay, a piano on a lorry",
    "Cranesover": "cranes going over the reeds",
    "Wagontrain": "covered wagons and oxen",
    "Penguinslide": "penguins sliding down to the sea",
    "Chaseindoors": "the cheese, the mouse, the cat, the dog and a broom",
    "Shipanddolphins": "a ship under full sail, and dolphins",
    "Cavehunt": "bison off a cave roof, and the hunt behind them",
    "Bloodstream": "the inside of a vein, with everything loose in it",
    "Woodside": "the edge of a wood, deer in the gaps",
    "Undersoil": "what is under a field: carrots, rabbits, a mole, a dinosaur",
    "Factory": "a line that makes teapots",
    "Ascent": "the ascent of somebody, ending in a chair",
    "Towpath": "a painted boat behind a horse",
    "Seabed": "the bottom of the sea: a wreck, a diver, an octopus",
    "Beetlemarch": "a stag beetle, ants with a leaf, a snail, a caterpillar",
    "Balloonrace": "hot air balloons of every size",
    "Highstreet": "a street at half past five",
    "Harvesthome": "a hay cart, a windmill, a scarecrow with friends",
    "Hurdles": "a hurdles race with no last hurdle",
    "Minecarts": "full tubs and tired miners, on the way out",
    "Danse": "skeletons, dancing",
    "Orchestra": "the whole orchestra in a row",
    "Beanstalk": "a beanstalk with somebody half way up it",
    "Fathoms": "the sea from the top to the bottom",
    "Downbelow": "one small house and everything under it",
    "Kingofthecity": "a gorilla on the tallest tower, and aeroplanes",
    "Moonshot": "a rocket, the way it went, and the moon",
    "Cataract": "a waterfall, salmon and two bears",
    "Treetown": "one tree with a town in it",
    "Snakesladders": "snakes and ladders, half played",
    "Bigtent": "a circus, all of it at once",
    "Rocklight": "a lighthouse in a storm, and arms",
    "Marblerun": "a marble run",
    "Talltale": "eight animals and one biscuit",
    "Flats": "twenty one flats with the front off, at a quarter past seven",
    "Potholers": "five people on one rope, and what is at the bottom",
    "Insidepyramid": "the way in, the wrong way, and who is at the end",
    "Livingcell": "one living cell, with all its rooms",
    "Dresser": "a kitchen dresser, and a mouse on most of the shelves",
    "Skimountain": "everybody coming down, and one who has gone wrong",
    "Firemountain": "a fire mountain cut in half, to see where it keeps it",
    "Webweaver": "a web with the dew on, its maker, and the callers",
    "Bookstacks": "books up to the ceiling, two ladders and a cat",
    "Clocktower": "the works of a clock tower, and who winds it",
    "Familytree": "everybody, all the way back",
    "Kelpforest": "a kelp forest from its feet to the otter on top",
    "Pondwater": "a drop of pond water, and everybody in it",
    "Workbasket": "a workbasket with the sock still on the needles, and a cat",
    "Marshdawn": "geese going up out of a marsh at first light",
    "Streetparty": "a street party, with the band on the roof",
    "Buildingsite": "a tower going up, and lunch on the girder",
    "Headoffice": "a head from the side, with the staff at work in it",
    "Deeptime": "the ground all the way down, from the picnic to the ammonites",
    "Galleon": "a galleon with her side off, and what lives under her",
    "Windmill": "a windmill with its side off, corn at the bottom",
    "Theatre": "a theatre from the side: the stage, the flies, the pit and the stalls",
    "Allthewayup": "the sky from the chimneys to the Moon",
    "Fourseasons": "one tree in each of the four seasons",
    "Nightwood": "a wood at night, and everybody who has just got up",
    "Restaurant": "a restaurant: calm upstairs, and what it takes downstairs",
    "Lighthouse": "a lighthouse with its side off, and the weather it is for",
    "Shipyard": "a ship on the slip, with everybody hanging off her on a plank",
    "Flowerbed": "a flower bed, from as high up as an ant",
    "Highdive": "the high board, the queue for it, and everybody already under the water",
    "Hauntedhouse": "an old house where nobody has lived for years, and it is full",
    "Riverbank": "a river bank, cut down so that everybody's front door shows",
    "Icefishing": "fishing through the ice, and what is under the ice",
    "Insideflower": "one flower cut down the middle, with the bees coming in",
    "Seacliff": "a sea cliff in June, with every ledge taken",
    "Weatherworks": "the works where the weather is made, and they are behind with the snow",
    "School": "a school with its front off, at ten to four",
    "Barn": "a barn with its side off, from the mice up to the owl",
    "Funfair": "a funfair after dark, with everybody on something",
    "Plains": "the plains when everybody comes down to drink, and who lives under them",
    ("membrane", "Attic"): "an attic, and everything that was going to be sorted out at the weekend",
    "Mangrove": "a mangrove at half tide, with somebody on every root",
    "Canyon": "a canyon with a town half way up it and a river at the bottom",
    "Terminus": "a railway terminus, and the other railway under it",
    "Moonvillage": "a village on the moon, with a cow",
    ("membrane", "Laboratory"): "a laboratory on the day that it worked",
    "Divingboat": "a submarine with her side off, and a squid looking in",
    "Castlekeep": "a castle from the flag to the dungeon",
    "Antcity": "an ants' city, the queen in the bottom room but one",
    "Hivehall": "a hive with the front off, and a bear on the roof",
    "Goldmine": "a gold mine that has dug one gallery too many",
    "Hospital": "a hospital with the front off, at visiting time",
    "Secretbase": "a villain's base inside a volcano",
    "Dinoswamp": "a swamp with dinosaurs, on an ordinary Thursday",
    "Bigtank": "an aquarium, people and penguins below",
    "Bakehouse": "a bakery at four in the morning",
    "Oceanliner": "an ocean liner with her side off, and a whale underneath",
    "Airport": "an airport, and a bag that has been going round since Tuesday",
    "Chocolateworks": "a chocolate works, and the one who has to taste it",
    "Dollshouse": "a doll's house, and the one who is not where he was put",
    "Sewers": "what is under the street, all the way down",
    "Waterpark": "a water park with six ways down",
    "Airship": "an airship on a Thursday, and a town going by underneath",
    "Sunkencity": "a city at the bottom of the sea and who lives there now",
    "Postroom": "a sorting office at Christmas",
    "Bazaar": "a market all the way up a hill, and a carpet that left",
    "Grandhotel": "a grand hotel, and a lion in the bath of number twelve",
    "Zoogarden": "a zoo, seen by the animals, who have come to look at the people",
    "Departmentstore": "a department store by its moving stairs, and a bull among the china",
    "Riceterraces": "rice terraces up a mountain, and a buffalo in no hurry",
    "Firestation": "a fire station two seconds after the bell",
    "Filmstudio": "five pictures being made at once, and an elephant bound for the wrong one",
    "Iceage": "a glacier, mammoths going somewhere, and people indoors drawing them",
    "Cliffmonastery": "a monastery on a cliff: nine hundred steps, or a basket",
    "Fishingvillage": "a fishing village up its own hill, and what it is fishing for",
    "Viaduct": "a viaduct across a valley, and the four o'clock train on time",
    "Vineyard": "a vineyard at harvest, the press, and the cellar under it",
    "Motorworks": "a motor works, a car on every floor",
    "Cupfinal": "the cup final, with one minute left",
    "Newspaperoffice": "a newspaper at midnight, the presses warm",
    "Caravanserai": "an inn for camels, with a cistern under the court",
    "Swimmingbaths": "the swimming baths, from the clock down to the boiler",
    "Hydrodam": "a dam, with the old village still at the bottom of the lake",
    "Witchhouse": "a witch's crooked house, supper on",
    "Weddingday": "a wedding with a cake eleven storeys tall",
    "Chimneytops": "the tops of the houses at night, with sweeps and cats",
    "Wildwest": "a town in the old west, under a wooden bridge with a train on it",
    "Prisonbreak": "a prison on the night everybody gets out",
    "Palmhouse": "a glass house with the jungle in it",
    "Pagodatower": "a pagoda among pines, one storey for each bell",
    "Vikinghall": "a longhouse under the great tree, the ships drawn up",
    "Skyislands": "islands in the sky, with ladders, bridges and falling water",
    "Palazzo": "a palace on a canal, with a masked ball",
    "Courthouse": "a court in session, the cells underneath",
    "Racecourse": "the races, with the grandstand full",
    "Swamphouse": "a house on stilts in a swamp",
    "Highbridge": "a great bridge being painted, a liner going under it",
    "Drillrig": "an oil rig in weather, and what it stands over",
    "Giantskitchen": "a giant's kitchen while he is out",
    "Cathedralworks": "a cathedral half built, the crypt under it",
    "Colosseum": "an arena, with the lifts and the lions underneath",
    "Templesteps": "a stepped temple in the jungle, and a way in",
    "Allotments": "the allotments, from above and from below",
    "Scrapyard": "a scrapyard with a crane and a robot",
    "Balloonmorning": "a morning of balloons, one of them a cow",
    "Musicfestival": "a music festival in the mud",
    "Trojanhorse": "the wooden horse at the gate, and everybody being quiet inside it",
    "Tieddown": "a giant tied down with all the string there is",
    "Insidethefridge": "a refrigerator with its door open, and who does the light",
    "Snowdome": "a village in a snow globe, and the works under it",
    "Pinball": "a pinball table with people running from the ball",
    "Arkworks": "the ark nearly finished, and the queue for it",
    "Lostproperty": "a lost-property office, down to the keys and the socks",
    "Underthebed": "a child asleep above, and a town of monsters under the bed",
    "Nestingdolls": "dolls inside dolls, with rooms to let in each",
    "Sandcastles": "the best sandcastle on the beach, and the tide coming",
    "Krakenattack": "a kraken with a ship in its arms, and the boat that got away",
    "Chesswar": "chessmen at war, and the two hands above them",
    "Catasleep": "a cat asleep on a town, and the underground train below",
    "Dragonsiege": "a dragon breathing on a castle, and what is under the castle",
    "Comicpage": "a page out of a comic, in seven pictures",
    "Houseofcards": "a house of cards with people in it, and the crane with the next one",
    "Impossiblestairs": "stairs that go up all the way round, and people both ways up on them",
    "Oldshoe": "an old shoe with a roof on it, and all of the children",
    "Geniescloud": "a genie out of his lamp, and three wishes",
    "Walkingtown": "a town that has got up on four legs, and the postman catching up",
    "Lethairdown": "a tower in a wood with somebody's hair out of the window, and somebody on it",
    "Teacupstorm": "a ship in a storm in a teacup, and the pot still pouring",
    "Kaijuday": "a monster and a robot in a city, and everybody else leaving",
    "Greatwave": "a great wave with its claws out, three boats and a small mountain",
    "Breach": "a whale out of the water, and the people who paid to see one",
    "Firebird": "a bird on fire from its crest to the ends of its tail, over a village with buckets",
    "Stringsattached": "a king and a dragon on strings, and the two hands above them",
    "Runningout": "an hourglass with a town in it, some of it still in the top",
    "Moonfisher": "somebody on the moon with a rod, and stars with fins",
    "Bigcoaster": "a roller coaster with a loop in it, and the fair underneath",
    "Oldmanofthewood": "an old tree with a face, a front door and lodgers",
    "Viewfromuphere": "three giraffes, a barber on a ladder and a dentist in a balloon",
    "Whosthere": "an owl as big as the wall, with some of its feathers let as flats",
    "Biggestsnowman": "a snowman with scaffolding, a crane and its own mountain rescue",
    "Oneumbrella": "a town that has only the one umbrella",
    "Alwaysabigger": "a fish, and a bigger fish, and a bigger one, and a bigger one",
    "Palacebyelephant": "a palace being moved, by elephant",
    "Starbear": "a bear made of stars, walking over the mountains, and everybody out to look",
    "Inthepalm": "a village in the palm of a hand",
    "Cloudrepairs": "a cloud being mended by people on four long ladders",
    "Captainsbeard": "a sea captain with ships, fish and a whale in his beard",
    "Skydragon": "a dragon going up through the clouds after a pearl",
    "Onetopofanother": "eight animals on one another's backs, and a cake on a window sill",
    "Eighthands": "an octopus who is the whole band",
    "Windingthemoon": "the moon on a crane, being wound up and polished",
    "Bighat": "a lady in a hat with a garden on it",
    "Bigjelly": "a jellyfish over a wreck, and a diver looking up",
    "Cactushotel": "a hotel in a cactus",
    "Chairstack": "somebody upside down on nine chairs",
    "Sittinggiant": "a giant who has sat down for a minute, and the village that moved in",
    "Twentymattresses": "a princess on twenty mattresses, and the pea",
    "Astride": "a colossus with ships between its feet",
    "Northwind": "the north wind blowing a town's washing away",
    "Everyeye": "a peacock with a picture in every eye",
    "Ranuptheclock": "a grandfather clock with mice up both sides",
    "Kingofthepond": "a frog who is a king, and the court",
    "Longspoon": "an ice cream with climbers roped to it",
    "Slowtown": "a snail with a town on its shell",
    "Hundredstrokes": "a mermaid doing her hair while the ships wait",
    "Exactchange": "a machine that sells animals, and the queue",
    "Lasttoleave": "a table lamp and every moth in the parish",
    "Doorwasopen": "a birdcage with the door open, and the parrot who stayed",
    "Nothingtowear": "a lady with snakes for hair, and those who looked",
    "Lidwasloose": "a jack out of its box",
    "Shallibemother": "a teapot pouring into a cup with boats on it",
    "Wrongwayround": "a bat asleep, wrapped up in itself",
    "Nextplease": "a sword in a stone, and the queue for it",
    "Airyinhere": "a suit of armour with a family living in it",
    "Onlysomuch": "an hourglass with a beach in the top and a town in the bottom",
    "Upforthewedding": "a wig with a ship in it",
    "Fourstrings": "a cello with a player to every string",
    "Popped": "a bottle that has just gone off, and who is on the cork",
    "Oneleg": "a heron on one leg with a boat tied to it",
    "Nolongertired": "a mummy getting up while they dust him",
    "Holdthereins": "a seahorse with a jockey, coming second to a sofa",
    "Mindbelow": "a piano coming down on a parachute, with its player",
    "Comesundone": "a zip half undone, and the morning behind it",
    "Somebodythere": "a keyhole with somebody at it",
    "Guestsfordinner": "a spider with the table laid",
    "Crewoftwelve": "a robot and everybody who works in it",
    "Stillgoinground": "a gramophone with dancers on the record",
    "Roundandup": "an elephant sitting on a ball, and a mouse on top of that",
    "Notscared": "a scarecrow having the crows to tea",
    "Headinthesand": "an ostrich with its head in the sand, and the room it has come into",
    "Nineintheair": "a juggler on one wheel with nine things up, one an aunt",
    "Bothends": "a strong man with a village on one end and an elephant on the other",
    "Straightenthestar": "a Christmas tree with the star going on",
    "Cleanover": "the cow going over the moon, and the dish and the spoon on their way",
    "Matsatthebottom": "a helter-skelter, and the pile at the bottom",
    "Throughtheeye": "a camel half way through the eye of a needle",
    "Onlyashower": "a watering can tipped over a town, with cats and dogs in the rain",
    "Thisisyourcard": "a rabbit pulling a magician out of a hat",
    "Mindthepiano": "a kangaroo moving house, with the sofa and the lamp in her pocket",
    "Middleoftheroad": "a guitar with a road up its neck and a crowd at its foot",
    "Ithasbeenfed": "a plant with teeth, a boot, and the gardener's hat",
    "Fishofthedayagain": "a penguin waiting at table, with fish for everybody",
    "Justthefringe": "a lion at the hairdresser with his mane in rollers",
    "Stilldrawingit": "a pencil drawing the rest of itself, as far as the feet",
    "Itisforyou": "a giraffe in a telephone box, and the queue for it",
    "Elevenofthem": "a man asleep under eleven hats, with monkeys in the rest",
    "Thiswonthurt": "a crocodile at the dentist, with the dentist well inside",
    "Neverputmuchin": "a whale in the bath, and most of the bath on the floor",
    "Onemorespoonful": "a baby in a high chair with a town for toys",
    "Itwasallverynice": "a snake round a tree, and everything it has had",
    "Onelegtogo": "a flamingo knitting a stocking for the other leg",
    "Whosturnisit": "a tap that nobody has turned off, and a boat in the basin",
    "Secondcoat": "somebody on the steps putting the second coat on the night",
    "Fairsfair": "a hippopotamus being weighed against buns",
    "Nobodysaidanything": "a sock with a great deal to say, and a crocodile glove who disagrees",
    "Abitoverdressed": "a bear in a deckchair, being fanned by a penguin",
    "Thatoneplease": "a lobster in a napkin, choosing somebody from the tank",
    "Dryingweather": "a moose with the washing out between his antlers",
    "Onlyforaminute": "a snowman who came in to warm his hands",
    "Hewasinvited": "a hedgehog at a party, with one balloon left",
    "Ithasmymoney": "a machine that has kept the money, and somebody most of the way in after it",
    "Thistimeanet": "somebody out of a cannon, and a net some way off",
    "Firstclasspost": "a tortoise on wheels with a rocket and a letter",
    "Halfofitsgone": "mice at work on the moon, on overtime",
    "Youcantseehim": "a chameleon on the wallpaper, and the people who chose it",
    "Closeshave": "a walrus having a shave, and a penguin with the mirror",
    "Isitstillthere": "an elephant up on a chair because of a mouse",
    "Sitattheback": "a giraffe upstairs on the bus, through the roof",
    "Threemoretogo": "an octopus with most of its boots on",
    "Shewentupherself": "a cat at the top of a tree, and a ladder that comes to half way",
    "Onemorechapter": "a bear in spectacles reading to a row of small beds",
    "Agoodlikeness": "a pig painting himself as a swan",
    "Fiveminutesmore": "a cockerel in a nightcap, and the clock that he has not heard",
    "Halfofhimishome": "a dog as long as four flights of stairs",
    "Straightfromthesheep": "a sheep knitting a jumper off her own back",
    "Dontclapyet": "a hippopotamus on a wire with a parasol",
    "Justtheonebiscuit": "a dog on top of the furniture after one biscuit",
    "Setittofour": "a toaster that has sent it past the moon",
    "Notsomuchmustard": "a sandwich from the floor to the roof",
    "Withastraw": "an anteater at a very tall milk shake",
    "Mindthecarpet": "a rhinoceros on a pogo stick",
    "Giveitabang": "a bottle upside down that will not, and those who are helping",
    "Thebottomline": "an owl having its eyes tested",
    "Shutitquickly": "a wardrobe that has been opened, and who was in it",
    "Makeawish": "a tortoise on a birthday cake with a hundred and fifty candles",
    "Itwasbyatree": "a squirrel with a map on which it is by a tree",
    "Signforhim": "a stork with an elephant to deliver",
    "Itisallintheneck": "a crane at the top of a crane, with an egg on the hook",
    "Thisoneisoverdue": "an orangutan putting the library back",
    "Heneedstogo": "a stack of five bunks, and the one at the top wide awake",
    "Thereismoreofhim": "a cat being picked up, and still on the floor",
    "Itisthatway": "a weathercock who does not agree with the wind",
    "Oneofyoumustgetout": "a lift with a hippopotamus, a bear, a goose, a penguin and a lady in it",
    "Hehasgotthebottom": "the rope trick, and a goat with the end of the rope",
    "Whatkeptyou": "a mountain with a goat already at the top of it, knitting",
    "Itisallhers": "a magpie's nest, with a bicycle in it",
    "Youmissedthecorner": "a giraffe doing the windows without a ladder",
    "Heisnothim": "a bear most of the way down a chimney",
    "Onetallgentleman": "three foxes in one long coat, buying one ticket",
    "Itiscoming": "a carrot with a good many rabbits on the end of it",
    "Alittleoffthetop": "a poodle having her hair done, and the ladder for it",
    "Hewashesyoudry": "a raccoon at the washing-up, and a pile up to the roof",
    "Heiscomingdown": "a goat who has eaten most of the ladder, and the man on the rest",
    "Itwaslikethat": "a cat and the whole of a roll of paper",
    "Thelastcleanone": "a ghost having its hem let down",
    "Heisstandingin": "a firefly standing in for a lighthouse",
    "Onetoomanyinthelegs": "a crocodile with the zip down, and five ducks in it",
    "Shehasletitgrow": "a plait from the top of a tower, and who is on it",
    "Hecametostay": "an elephant who has come to stay in a small house",
    "Iusuallycutitup": "a flamingo and one length of spaghetti",
    "Walkingthedog": "a monkey on a roof with a yo-yo as big as a cart",
    "Goldenallover": "a dragon toasting for everybody, on a very long fork",
    "Itisquitesafe": "a jelly six floors high, with an uncle in it",
    "Lethimoutabit": "a kite flying its boy",
    "Doublewindsor": "a gorilla whose tie is a python",
    "Upperiscope": "a mole with a periscope, and the gardener over the wrong hole",
    "Shelaiditherself": "a hen on an egg as tall as a house",
    "Nearlyhadit": "a frog with his tongue out as far as the ceiling, after a mark",
    "Threeturnsandstop": "a clockwork rabbit, and the mice who are winding him",
    "Whereistherestofme": "a sea serpent with a map, and some of him further along",
    "Itwasonlydamp": "a yeti after the drier",
    "Hehasgotoff": "a horse who has got off the roundabout, pole and all",
    "Itgoesonlikethat": "a rabbit out of a hat, with a hat, with a rabbit in it",
    "Blowintothisend": "a tuba, a mouse, and all that has come out of the other end",
    "Goodevening": "a shark who has called about the room, with flowers",
    "Itpicksupeverything": "a carpet sweeper that has had the cat, the bicycle and an aunt",
    "Oneofeach": "a polar bear with a cornet, who did not like to choose",
    "Mindthecandles": "a walrus on the chandelier, and the dance underneath",
    "Therightwayup": "a bat with the paper, which he has got the right way up",
    "Isthatyours": "a hippopotamus whose bath has come through the ceiling",
    "Hehasnotsaid": "a heron stood in the hall, and everybody's coats",
    "Thirdonedown": "a chest of drawers, with somebody in every one",
    "Topfloorfront": "a stag whose antlers have been let as rooms",
    "Justthelastbit": "a beaver with one bite to go, and those who live upstairs",
    "Couldyouturnitdown": "a thermometer, and the penguins who have been up to see about it",
    "Doorstomanual": "an albatross who is taking passengers",
    "Shutthedoorplease": "a refrigerator with a family of penguins in it",
    "Mindthewetink": "a fountain pen, and the blot that is getting up",
    "Eitherendofit": "a cat fishing for a fish who is fishing for a cat",
    "Isthisoneanybodys": "a pig in a cocktail glass, with everything else in it",
    "Lastonehome": "a lamp-post, and the moths dancing round it",
    "Onestickplease": "a sheep on a stick, being sold as candyfloss",
    "Whosearethose": "somebody's drawers up the flagpole, and the parade",
    "Nobodysawathing": "a cat burglar on the drainpipe, and eleven windows",
    "Idontknowhowitstaysup": "a lady whose hair has bees",
    "Nobodysneeze": "a bear on one wheel on a wire, and all that is on his head",
    "Startagainfromthebottom": "a giraffe who has done his shirt up one button out",
    "Ithasalwaysleaned": "a leaning tower, and the tortoise it is leaning on",
    "Fromthebottomplease": "a tube of toothpaste, and two elephants with a difference of opinion",
    "Goeswithanything": "a very long dog who has gone round the hat stand",
    "Isitmeantobethiscold": "an elephant in the shower, and a mouse at the taps",
    "Tryingnotto": "a dragon under a pepper mill, trying not to",
    "Shehasntnoticed": "a heron who is being the standard lamp",
    "Itlikesthetune": "a fireman playing to his hose, and the hose coming up out of its basket",
    "Toughone": "a soldier with a nut that will not, and the squirrels on the lever",
    "Missedabit": "a whale stood on his tail, having his windows done",
    "Bothlacesatonce": "a pair of boots, and the mice who are tying them to each other",
    "Toytheatre": "a ship at sea in a toy theatre, between rows of cardboard waves",
    "Cottagewood": "a wood at night, and one lit window a long way in",
    "Backrow": "the view from the cheap seats: heads, one tall hat, and a very small singer",
    "Viaductpass": "fir trees, a train on a viaduct, and the mountains it is going through",
    "Tigerleaves": "great leaves, a tiger who believes that nobody can see it, and a lost temple",
    "Lastcaravan": "a cactus, a line of camels, and pyramids they will not get to tonight",
    "Nextdoor": "a garden fence with cats on it, the washing, and everybody at their windows",
    "Millpond": "reeds with a heron in them, a boat that has stopped for lunch, and a windmill",
    "Othersideoftheglass": "hands on the glass, a reef, and a whale shark who takes a long time to go by",
    "Tentomidnight": "railings, the ghosts who are early, and a church clock that says ten to",
    "Ferncountry": "tree ferns, a very long neck having its breakfast, and a volcano clearing its throat",
    "Chimneypots": "cats and chimney pots, the houses across the way, and the tall part of town",
    "Onelongone": "a dog with one end of the sausages, and the butcher with the other",
    "Pleasedonottouchhim": "an electric eel up a pole, and the houses he is lighting",
    "Onlyasfarasthewall": "a hen in a catapult, with her goggles on",
    "Shewillneverguess": "a giraffe, wrapped up as a present",
    "Ohhesover": "an elephant at the pole vault, on his way over",
    "Sheisnotdoingit": "a cow sat on the moon with her arms folded, who is not going to jump it",
    "Donotlookdown": "a hippopotamus on the tightrope, and four people with a sheet",
    "Thatisnotthebell": "a monkey on a bough, and those who are ringing his tail",
    "Maybetheshallowend": "a penguin on the high board, and the pool frozen over",
    "Observatory": "an observatory with its dome open and its wall off",
    "Museum": "a museum after closing, when the mummy goes for a walk",
    "Reefwall": "the wall of a reef, with somebody in every hole",
    "Bodyworks": "somebody standing still, and the staff inside who are not",
    "Baobab": "a baobab in the dry season, and all who have an arrangement with it",
    "Contraption": "a machine for boiling one egg",
    "Symphony": "an orchestra stacked to the roof, and the triangle, counting",
    "Rainforest": "a rainforest from the river to the sun, every floor let",
    "Welldeep": "a well with its side off, and the frog at the bottom",
    "Spacestation": "a space station with its wall off, and the cat adrift",
    "Whaleinside": "a whale, and those who have been swallowed and are managing",
    "Submarinecut": "a submarine with its side off, at tea time",
    "Beehivecut": "a hive with the front off, one queen, one asleep",
    "Robot": "a robot, and the small people working it",
    "Cuckooclock": "a cuckoo clock as big as a house, striking",
    "Castlecut": "a castle in slices, dungeon to bedroom",
    "Treasuremap": "an island, a dotted line and a cross",
    "Icebergtall": "an iceberg, all of it, and what is frozen in",
    "Antnest": "nurseries, larders, a queen and thirteen rooms",
    "Dragonhoard": "a dragon asleep on everything it has",
    "Toyshop": "a toyshop's window on the last night",
    "Churchorgan": "a church organ with everything out",
    "Swings": "a chair swing at full speed",
    "Zoetrope": "a drum of slits, and birds flying on the spot in it",
    "Tumblers": "the wheels of a combination lock",
    "Windcups": "three storeys of wind cups, turning against each other",
    "Moths": "a lantern, and moths going round it",
    "Koi": "rings of carp going opposite ways",
    "Sails": "two crosses of windmill sails",
    "Auger": "a water screw climbing in a cage",
    "MusicBox": "a pinned drum and its steel comb",
    "Moire": "two balls of slanted wire, crossing",
    "Orchard": "petals, and a bee among them",
    "Oakfall": "leaves coming down with the acorns",
    "Pinewood": "snow, and needles shaken off with it",
    "Seafront": "rain, and gulls out in it",
    "Puddle": "paper boats among the drops",
    "Pond": "bubbles, and the tadpoles that made them",
    "Cinders": "burnt paper, and what is still alight",
    "Wreck": "broken pots and loose coins",
    "Workbench": "wood shavings and dropped bolts",
    "Kitchen": "spilt salt and the spoons",
    "Meadow": "dandelion seed and butterflies",
    "Plankton": "glass boats, and what grazes on them",
    "Swarm": "krill, and jellyfish drifting through",
    "Birdsong": "down, and a tune in it",
    "Midnight": "dust with stars in it",
    "Dig": "sand with bones in it",
    "Understorey": "spores, and the fern they came from",
    "Culture": "corkscrews and rods on one slide",
    "Reef": "small fish and their bubbles",
    "Pockets": "buttons and keys",
    "Parade": "paper planes through confetti",
    "Tideline": "hoops of foam and turret shells",
    "Hedgerow": "burrs and winged seeds",
    "Cavern": "crystal chips and dripping water",
    "Radiolarian": "a glass skeleton, three nested cages pinned together",
    "Gyroid": "a ball of tunnels, every passage joining three others",
    "SeedHead": "a dandelion clock",
    "Windings": "one cord wound round and round a ball",
    "Bud": "a flower half open, worn down to its veins",
    "Druse": "a geode, crystals pointing in",
    "Chromatin": "a beaded strand folded up on itself",
    "DesertRose": "clusters of thin gypsum blades round a hollow",
    "Peel": "two ribbons of rind, one inside the other",
    "Meander": "the ridges of a brain coral",
    "Honeycomb": "open six-sided cells, wall to wall",
    "Scales": "scales in twelve rosettes, breathing outward",
    "Wicker": "cane woven three ways, over and under",
    "Ripples": "wind ripples in sand, forking and never level",
    "Canopy": "leaves with light between them, stirred by gusts",
    "Fangs": "a cave's crystal teeth, all pointing in",
    "Foam": "bubbles of every size, each touching the next",
    "Veins": "a dragonfly's wing",
    "Cilia": "a coat of hairs with waves running through it",
    "Roots": "twelve roots that fork until they hold the whole wall",
    "Splinter": "a chip of crystal", "Leaf": "a folded leaf", "Samara": "a sycamore's winged seed",
    "Pappus": "a dandelion's seed", "Snowflake": "a six-armed flake", "Grain": "a pinch of blown sand",
    "Spore": "a studded ball", "Barb": "an arrowhead with three swept fins", "Helix": "a corkscrew tendril",
    "Ring": "a hoop on three lines, drawn along by its nose",
    "Basalt": "six-sided columns standing outward, whole faces of them gone",
    "Knot": "one three-stranded rope tied in itself",
    "Armillary": "rings within rings, each hung from the one outside it",
    "Shattered": "a shell the moment after it broke",
    "Rootball": "a strangler's roots round a tree that is gone",
    "Cone": "a pine cone, dry and open",
    "Columns": "basalt columns shoulder to shoulder, broken at steps",
    "Strata": "a canyon's ledges, each following the one above",
    "Shoal": "thousands of small fish on one current",
    "Kelp": "long stalks laid over by a current, swaying",
    "Mudflat": "cracked plates of dried mud, curled at the rim",
    "Plumage": "the inside of a wing, feathers lifting in the air",
    "Petal": "a cupped petal", "Feather": "a piece of down", "Minnow": "a small fish", "Drop": "a falling drop",
    "Ash": "a curl of burnt paper", "Burr": "a hooked seed",
    "Gears": "toothed wheels in mesh, turning",
    "PuzzleBall": "a ball carved loose inside a ball, through round holes",
    "Kusudama": "folded paper, twelve blossoms back to back",
    "Turbine": "blades from pole to pole round a shaft",
    "Suds": "soap froth, only the edges where bubbles met",
    "Flock": "birds turning together round nothing",
    "Scaffold": "a climbing frame inside two hoops",
    "Ribcage": "the spine and ribs of something very large",
    "Iris": "six camera irises, each turning in its rim",
    "Storm": "bands of cloud wound in to an eye, the inner ones faster",
    "Splash": "six crowns of water and eight drops leaving",
    "Segments": "an orange with only the skins left, eased apart",
    "Orrery": "a sun and six worlds on tilted wires, going round",
    "Ladder": "two strands and their rungs, wound into a ball",
    "Bronchi": "one stem forking until its tips make a ball",
    "Stairwell": "two flights of stairs winding round one well",
    "Nest": "twigs wound round three eggs",
    ("nucleus", "Parasols"): "twelve beach umbrellas with their feet together",
    "Diatom": "a glass boat with ribs", "Needles": "a pair of pine needles", "Krill": "a shrimp with its back bent",
    "Salt": "three cubes of salt grown together", "Sherd": "a piece of a broken pot", "Bone": "a small long bone",
    "Shaving": "a curl of wood off a plane", "Copepod": "a copepod, feelers out", "Acorn": "an acorn in its cup", "Sprig": "the end of a fern",
    "Bismuth": "square terraces stepping down into their own middles",
    "Pumice": "stone that was froth, holes of every size",
    "Agate": "a stone cut in slices, ring inside ring",
    "Nautilus": "a nautilus sawn down the middle, every room showing",
    "Husk": "a winter cherry's lantern worn to its veins, the berry in it",
    "Croziers": "fern heads still wound up on themselves",
    "Pollen": "high ridges fenced with spines, open between",
    "Linked": "smoke rings, every one through every other",
    "Antlers": "shed antlers hooked together until they held",
    "Shields": "oval shields of chalk, spoked, each lapped on the next",
    "Girders": "a dome of open girders, some bays never closed",
    "Constellation": "bright knots joined by hairlines, most of the wall empty",
    "Bunting": "strings of pennants, lifting as the wind goes by",
    "Beads": "bead curtains swinging along one current",
    "Masonry": "old brickwork, gone in places",
    "Circuit": "tracks on a board, each ending in a pad",
    "Stitches": "a quilter's running stitch",
    "Webs": "orb webs hung in the gaps, trembling",
    "Contours": "a map's contour lines, every fourth one heavier",
    "Crazing": "cracked ice, each crack stopping at an older one",
    "Orbits": "a dozen great hoops, one bead on each",
    "Swirl": "sixteen lines wound from pole to pole at one slant",
    "Filings": "iron filings lying along a magnet's pull",
    "Tendrils": "climbing tendrils that coil on nothing",
    "Tussock": "tufts of thin grass, far apart, bending together",
    "Spillikins": "heaps of long thin sticks, as they fell",
    "Drizzle": "fine straight rain, all one way",
    "Lace": "crocheted roundels, no two alike",
    "Trellis": "panels of garden trellis", "PaperChains": "paper chains from hook to hook", "Rails": "railway lines on long curves",
    "Telegraph": "telegraph poles and their wires", "Fronds": "fern fronds in clumps", "Brambles": "arching canes with thorns",
    "Geese": "skeins of geese going over", "Rigging": "shrouds, ratlines and stays", "Score": "ribbons of written music",
    "Tracery": "the stone of tall windows, the glass gone",
    "Clockwork": "trains of thin wheels, turning", "Pinwheels": "paper pinwheels, turning", "Butterflies": "butterflies opening and closing",
    "Lampions": "strings of paper lanterns, swinging", "Flames": "tongues of flame in outline", "Lightning": "forked lightning, caught",
    "Steam": "wisps that rise and roll over", "Pawprints": "the tracks of something that walked round", "Ammonites": "ribbed ammonites lying as they settled",
    "Labyrinths": "round mazes scratched on the wall",
    "Bulrushes": "stands of bulrushes, leaning with one wind", "Lilypads": "lily pads from underneath", "Blossom": "crooked boughs in blossom",
    "Netting": "a trawl hung up to dry", "Woodgrain": "the grain of a plank, parting round its knots", "CityLights": "a town at night, only its windows",
    "Knitting": "squares of plain knitting and the yarn between", "Script": "lines of handwriting", "Bats": "a ribbon of bats going out",
    "Toadstools": "toadstools in rows and rings", "Zellige": "panels of star tiles", "Ivy": "ivy going up",
    "Confetti": "a pinch of cut paper", "Dart": "a paper plane", "Star": "a five-pointed star", "Note": "a quaver",
    "Button": "a coat button", "Whelk": "a turret shell", "Bee": "a bee", "Spark": "a four-armed glint",
    "Bubbles": "three bubbles going up", "Rain": "a handful of rain", "Jelly": "a small jellyfish", "Tadpole": "a tadpole in mid-stroke",
    "Rod": "a microbe and its whips", "Gull": "a gull on set wings", "Butterfly": "a butterfly, half shut", "Key": "a door key",
    "Coin": "a coin in the air", "Spoon": "a spoon", "Bolt": "a bolt with its nut on", "Boat": "a folded paper boat",
    "Horizon": "one level line of light all round", "Dawn": "light from one end of the sky, gone before the other",
    "Smoke": "small wisps with dark between", "Beacon": "one far light in a ring of haze",
    "Edge": "a galaxy edge on, one bright line", "Lanterns": "few stars, near ones", "Shallows": "light on a pool's floor",
    "Leadlight": "a fine hard net over slow colour", "Hush": "one slow swell, for busy worlds",
    "Coal": "a fire gone to coals, low on one side", "Well": "a little light straight overhead", "Trench": "light only from far below",
    "Neighbour": "one small galaxy, a long way off", "Pinpricks": "the smallest stars, dim and even", "Afterglow": "a torn band of light nearly gone",
    "Gauze": "a cloud here and there, black between", "Frost": "a net so faint it is felt more than seen", "Pencil": "very wide cells, drawn in pencil",
    "Vigil": "two small lights at two ends of the dark",
    "Aurora": "light hung in folds, right round", "Pleats": "one low hem of light in narrow pleats", "Colony": "other cells, near and far",
    "Elder": "one other cell, filling a third of the sky", "Moonrise": "one other cell over a level line of light",
    "Shafts": "light coming down through water", "Upwelling": "light coming up out of the floor", "Currents": "a chart's lines, wide apart",
    "Marbling": "a chart's lines, crowded close",
    "Drifters": "many small cells a long way off", "Twilight": "the last light, and a curtain over it", "Veil": "one slow veil across lit water",
    "Window": "light coming in from one side", "Barometer": "a weather map, and one cell over it",
    "Sunburst": "a light with rays all round it",
    "Harbour": "lamps along a shore at night",
    "Nave": "a few wide beams from high up",
    "Stormfront": "heavy cloud low down, a light under it",
    "Rime": "frost on a pane with northern lights behind",
    "Parting": "a warm light on one side, a galaxy on the other",
    "Aquarium": "far cells going up through long beams",
    "Overhang": "one veined cell filling a third of the sky",
    "Foothills": "four ranges of low hills along the horizon",
    "Stillwater": "hills round a lake, seen twice",
    "Sierra": "high mountains with the day behind them",
    "Fjord": "steep sides, deep water, northern lights",
    "Sundown": "the last sun behind one line of hills",
    "Moonring": "a small moon with a ring round it",
    "Raindrop": "rings going out from one drop",
    "Grooves": "the whole sky a gramophone record",
    "Rooftops": "gabled houses all round, some windows lit",
    "Downtown": "tall blocks, half the offices still at work",
    "Hamlet": "small houses along the foot of the hills",
    "Bigtop": "inside a circus tent, the night under its hem",
    "Parasol": "a striped parasol over one side of the sky",
    "Curtainup": "a stage's curtains open on the night",
    "Scenery": "the same stage set with painted hills",
    "Library": "a round library, open at the top",
    "Pantry": "shelves of jars, a few of them alight",
    "Cloister": "a covered walk of arches, three deep",
    "Galleries": "four storeys of arches, nobody in them",
    "Undercroft": "tall arches standing in black water",
    "Moonroad": "the open sea and the moon's road on it",
    "Heavysea": "great swells under torn cloud",
    "Longgrass": "long grass from down inside it, the moon behind",
    "Wildflowers": "long grass in flower",
    "Rushes": "straight stems far over your head",
    "Cloudtops": "the tops of the clouds by moonlight",
    "Thunderhead": "towers of cloud, lit from behind",
    "Movement": "great toothed wheels, turning",
    "Clockface": "clocks, no two agreeing",
    "Giantrise": "a giant with its rings, close enough to count them",
    "Nearmoon": "a moon near enough to see the holes in it",
    "Eclipse": "the sun with a moon exactly in the way",
    "Lowpass": "going low over the top of a moon",
    "Bedroom": "a papered room at night, the curtains not quite shut",
    "Seaside": "a front room with the sea outside",
    "Chapel": "tall windows round a dark hall",
    "Portholes": "two rows of round windows under water",
    "Glasshouse": "a glasshouse standing in a wood",
    "Overgrown": "a glasshouse nobody has cut back",
    "Office": "a high floor after everybody has gone home",
    "Attic": "round windows under a roof, and old paper",
    "Winterroom": "mountains, seen from indoors",
    "Lanternroom": "the top of a lighthouse in bad weather",
    "Culvert": "a brick drain with water in the bottom",
    "Barrel": "a barrel with the end knocked out",
    "Gullet": "ribbed walls, going down",
    "Burrow": "a hole dug in earth",
    "Tube": "iron rings, and a light coming",
    "Rifling": "the grooves of a gun, from inside",
    "Wellshaft": "a brick shaft with the night at the top",
    "Hollowtree": "the inside of an old hollow tree",
    "Savanna": "flat-topped trees on a plain, the day just gone",
    "Oasis": "palms along the edge of a desert",
    "Saguaro": "cactuses with their arms up",
    "Pylons": "one line of pylons all the way round",
    "Windmills": "mills on flat land, some with a lamp lit",
    "Dockside": "the cranes of a port at night",
    "Bigwheel": "big wheels, all lit",
    "Trilithons": "old stones put up on a plain",
    "Tallships": "a fleet under sail by moonlight",
    "Domes": "an old city of onion domes",
    "Listeners": "great dishes, all listening",
    "Balloons": "lit balloons going up before dawn",
    "Blackboard": "sums and drawings in chalk, never quite wiped",
    "Blueprint": "a drawing office's sheet, ruled fine",
    "Circuitboard": "tracks, pads and chips",
    "Starchart": "the stars, and the lines people draw between them",
    "Tiles": "a tiled wall, a few with a pattern on",
    "Patchwork": "a quilt, and the stitches that hold it",
    "Letter": "a long letter in one hand",
    "Controlroom": "dials, lamps, screens and sliders",
    "Moai": "great stone heads on a bare plain",
    "Pagodas": "pagodas of five roofs, some alight",
    "Steeples": "a church to every village",
    "Lighthouses": "lights on rocks at sea",
    "Launchpads": "rockets on their pads at night",
    "Tipis": "tents with a fire in each",
    "Kelpbeds": "weed as tall as a wood",
    "Fairyring": "toadstools as tall as trees",
    "Snowfirs": "fir trees on snow",
    "Pumpjacks": "oil pumps nodding on a plain",
    "Longnecks": "great beasts with very long necks, far off",
    "Volcanoes": "volcanoes, all awake",
    "Longbridge": "bridges hung over dark water, lit along the deck",
    "Pyramids": "pyramids, the last light on one side",
    "Windfarm": "tall masts and slow blades",
    "Castles": "a castle on every hill",
    "Icebergs": "icebergs, lit from somewhere inside",
    "Switchback": "a wooden switchback, every light on",
    "Bonfires": "bonfires, and people round them",
    "Colossi": "giants in stone, one arm up",
    "Millchimneys": "mills on the night shift",
    "Poplars": "poplars, straight up",
    "Skyrockets": "fireworks, all the way round",
    "Cameltrain": "camels, one after another",
    "Longviaduct": "one viaduct, and the night train on it",
    "Geysers": "hot water going up",
    "Scarecrows": "scarecrows, and what is not scared",
    "Gateways": "gates standing in the sea",
    "Sunflowers": "sunflowers, a field of them, looking at you",
    "Candlelight": "candles burning down along the horizon",
    "Flukes": "whales going down, all you see is the tails",
    "Chessmen": "chessmen as tall as towers",
    "Streetlamps": "street lamps, lit",
    "Dandelions": "dandelion clocks, letting go",
    "Fancorals": "fans of coral in blue water",
    "Parasols": "striped parasols on a long beach",
    "Teapots": "teapots, just made",
    "Skeps": "straw beehives on their benches, a bee or two out",
    "Headstones": "headstones leaning in the dusk",
    "Catwatch": "cats, sitting up, looking at something behind you",
    "Rookery": "penguins waiting on the ice",
    "Sentries": "meerkats up on their back legs",
    "Herons": "herons standing in the shallows",
    "Snowmen": "snowmen in good hats",
    "Jackolanterns": "pumpkins with candles in them",
    "Laboratory": "flasks of something that has started",
    "Cellos": "cellos left standing on their spikes",
    "Tuskers": "elephants going by",
    "Tulips": "tulips a day from open",
    "Stalagmites": "stalagmites, and the next drop",
    "Stagline": "stags, all of them listening",
    "Longears": "hares sitting up to see who that is",
    "Owlposts": "owls on posts, with the rest of the night to go",
    "Tyrants": "tyrant lizards, out late",
    "Bears": "bears standing up to be sure",
    "Croakers": "frogs, about to say something",
    "Slowcoaches": "snails, nearly there",
    "Bookpiles": "piles of books, still being read",
    "Phonographs": "gramophones, wound up",
    "Eggtimers": "hourglasses, all of them running",
    "Robots": "robots waiting for the next instruction",
    "Curlytails": "seahorses holding on",
    "Giraffes": "giraffes, who saw you some time ago",
    "Callboxes": "telephone boxes, some with somebody in",
    "Nighttrain": "steam trains going home",
    "Tentacles": "long arms out of the sea",
    "Spooks": "ghosts, not very frightening",
    "Cupcakes": "cakes with a cherry on each",
    "Divers": "divers on the ends of long pipes",
    "Yarnballs": "balls of wool with the needles in",
    "Tallclocks": "tall clocks, no two agreeing",
    "Umbrellas": "people waiting in the rain",
    "Cowherd": "cows, thinking about it",
    "Cygnets": "swans on their own water",
    "Nightfishers": "people fishing from boats, by lamplight",
    "Firebreathers": "dragons, breathing out",
    "Joeys": "kangaroos with somebody in the pocket",
    "Wizards": "wizards in the middle of something",
    "Wishingwells": "wishing wells with something shining in them",
    "Recitals": "grand pianos and somebody who can play them",
    "Waders": "flamingos on the leg they like",
    "Wolves": "wolves, and what they have to say",
    "Treehouses": "houses up trees with the lamps lit",
    "Highwheelers": "people in tall hats on taller bicycles",
    "Peacocks": "peacocks with everything out",
    "Nutgatherers": "squirrels with something they found",
    "Harpists": "harps and somebody to play them",
    "Merrygorounds": "merry-go-rounds, going round",
    "Moonwalkers": "people who have got as far as the moon",
    "Mermaids": "mermaids on their rocks, keeping a light",
    "Walkinghouses": "houses that have got up and gone for a walk",
    "Jugglers": "jugglers, each on one wheel",
    "Lamplighters": "the people who light the lamps",
    "Gondolas": "people being taken home by boat",
    "Toedancers": "dancers, each on the tip of one toe",
    "Lookouts": "octopuses up on their arms to look round",
    "Eyepieces": "people looking at the stars through the proper thing",
    "Kiteflyers": "people running with kites",
    "Swinging": "swings under trees, at the top of the swing",
    "Anglers": "people fishing, with something on the line",
    "Settled": "butterflies, stopped for a moment",
    "Errantry": "knights, going somewhere on horses",
    "Seamstress": "sewing machines, half way along a seam",
    "Moosemorning": "moose, up to their knees in the morning",
    "Listening": "unicorns, stopping to listen",
    "Borrowedcow": "flying saucers, each borrowing a cow",
    "Soot": "chimney sweeps up on the ridge",
    "Untildark": "bats hanging about until dark",
    "Reedtip": "dragonflies on the ends of reeds, over water",
    "Notseenyou": "rhinoceroses, who have not seen you",
    "Backwards": "skaters, going backwards on purpose",
    "Onlybit": "mountain goats, each on the only bit there was",
    "Nurserywindow": "rocking horses, going, with nobody on them",
    "Veryloud": "heralds, about to be very loud",
    "Masthead": "airships at their masts, nosing up",
    "Lunchbreak": "people on a girder, having their lunch",
    "Topfloor": "apes on the tops of tall buildings, and small aeroplanes",
    "Threehumps": "sea serpents, three humps of each",
    "Highwire": "people crossing on a wire, and a crowd under them",
    "Billfull": "pelicans, each on its own post",
    "Presentforyou": "great wooden horses, with somebody looking out",
    "Leafcarriers": "ants with leaves a good deal bigger than they are",
    "Bambootime": "pandas, having lunch",
    "Longwaydown": "cable cars, with the mountains a long way down",
    "Silentrunning": "submarines, up for a look round",
    "Highwatermark": "sandcastles, with a bucket and a spade",
    "Highboard": "somebody going off the high board",
    "Threeriddles": "sphinxes on their plinths",
    "Sideways": "crabs with both claws up",
    "Twentytofive": "cockerels crowing",
    "Nothingtoday": "somebody in a hammock between two palms",
    "Backbymorning": "spiders in the middle of their webs",
    "Stillgoing": "tortoises, still going",
    "Fromtheroof": "fiddlers, each on the roof of a small house",
    "Hadathought": "foxes, sitting down to think",
    "Fourways": "crows on signposts, with four ways to go",
    "Ladderup": "fire engines with their ladders up",
    "Goingover": "witches crossing the moon with a cat on the back",
    "Rightout": "swordfish, right out of the water",
    "Storyontopofstory": "tall carved poles of faces",
    "Leaningonit": "racing yachts, leaning on the wind",
    "Knowsthistune": "snakes in baskets, and somebody playing to them",
    "Notinthemood": "rhinoceroses, looking for somebody to disagree with",
    "Highplace": "lions, each on the only high place for miles",
    "Notyetthought": "stegosauruses, slow to have a thought",
    "Wideopen": "crocodiles, wide open, over water",
    "Couldifitried": "ostriches, running",
    "Whatisleft": "polar bears, each on what is left of the ice",
    "Intothewind": "pipers, each on a hill in the wind",
    "Onemorefurrow": "tractors, with the plough down",
    "Everybodysball": "seals on tubs, with everybody's ball",
    "Nowherefast": "rocking horses, going nowhere at a good speed",
    "Allatsea": "rubber ducks as big as ships, at sea",
    "Nottired": "hippopotamuses, yawning, and not because they are tired",
    "Warmerbynow": "mammoths, who were told it would be warmer by now",
    "Backintheday": "walruses, each on a rock, remembering the ice",
    "Allpoints": "hedgehogs, on the way to somewhere, all points",
    "Bothways": "chameleons, each looking at two things",
    "Everythingup": "galleons with everything up",
    "Knockingoff": "diggers at the end of the day, buckets in the air",
    "Likeitnoted": "strong men with a bar over their heads",
    "Nextcounty": "toucans, with the ends of them in the next county",
    "Pigsmight": "pigs, flying, which settles a number of arguments",
    "Mostofhim": "pirates, each with most of himself, at sea",
    "Notcomingdown": "koalas up gum trees, not coming down",
    "Comingdown": "parachutes coming down slowly",
    "Upstairsatthefront": "buses with an upstairs, and somebody running",
    "Timeofitslife": "skeletons having the time of their lives",
    "Hehasgotone": "kingfishers on posts, each with a fish",
    "Everythingtheyown": "small cars with everything they own on top",
    "Somewhereelse": "grasshoppers, about to be somewhere else",
    "Notgettingup": "people in armchairs with a book and a lamp",
    "Notwhereitwasput": "rabbits in top hats, not where they were put",
    "Apointtomake": "scorpions with their tails up",
    "Comeforsomebody": "helicopters at sea, each with somebody on the end of a rope",
    "Witheverything": "ice creams with everything on them",
    "Mostofithere": "dachshunds in their coats, most of each one here already",
    "Leavingtown": "people on motorcycles, leaving town",
    "Settingthepace": "drummers with big drums, setting the pace",
    "Notafool": "mice and cheese, neither of them moving",
    "Armsfolded": "genies out of their lamps with their arms folded",
    "Countingonit": "bees, and the flowers that are counting on them",
    "Somebodywillbethere": "people on the trapeze, half way between two bars",
    "Whoareyou": "caterpillars on toadstools, each with a question",
    "Holdstill": "people taking photographs, under the cloth",
    "Bringingalamp": "anglerfish, each with its own lamp",
    "Bothsides": "toasters, and two that are done",
    "Verypatient": "flytraps, and a fly that is interested",
    "Wasburied": "treasure chests with the lids up, and the spade",
    "Attheplugend": "people at sea in the bath, with a sail up",
    "Upforamoment": "moles in lamp hats, up for a moment",
    "Straightthrough": "dolphins going through hoops, over the water",
    "Inthecurl": "people riding in the curl of a wave",
    "Asagreed": "people leaving cannons, as agreed",
    "Notfinished": "ladies in horned helmets, still singing",
    "Pulledrightback": "centaurs with their bows drawn",
    "Aboutthemenu": "lobsters standing up, with something to say",
    "Sincethursday": "sloths half way along a branch, since Thursday",
    "Whatisitfor": "people who have just invented the wheel",
    "Whichnumber": "storks with a delivery, over the roofs",
    "Nearlycalm": "cooks with the pan on fire",
    "Mindyourheads": "people on stilts, stepping over everybody",
    "Lessbrass": "conductors asking the brass for less",
    "Verylikeher": "painters with a portrait nearly done",
    "Allfrill": "triceratops, all frill",
    "Goingupslowly": "jellyfish going up very slowly",
    "Doyoumind": "raccoons in dustbins, who were here first",
    "Knewhewouldcome": "geese that knew the postman would come",
    "Nothingelseon": "two people and a cat on a sofa, with nothing else on",
    "Neitherletgo": "people at both ends of a rope, and neither lets go",
    "Whosnext": "smiths at the anvil, and the horse who is next",
    "Notafish": "pterodactyls going over with somebody's suitcase",
    "Fourthattempt": "golfers in the sand, on the fourth attempt",
    "Askmein": "counts at the door, asking to be asked in",
    "Beingreasonable": "cats talking to goldfish, very reasonably",
    "Windowopen": "people asleep, with the cat on the quilt",
    "Bounceandagain": "people going past on bouncing things with ears",
    "Forthebirds": "gnomes fishing in the birds' bath",
    "Heardaboutyou": "llamas that have heard about you",
    "Nothingbutagull": "lookouts at the masthead, with nothing in the glass but a gull",
    "Sayinggrace": "mantises saying grace, with a bee for company",
    "Nodangeratall": "dodos beside a sign for the way off",
    "Lastoneforthebus": "the last one of all, waiting for the last bus",
    "Nearlythrough": "beavers, and trees that have nearly made up their minds",
    "Tenpaces": "people walking ten paces, with a cat between them",
    "Allofithis": "somebody's washing, a cat and a basket",
    "Homewiththeshopping": "beetles rolling home with it",
    "Whichwayisit": "mummies looking for the bathroom",
    "Hasallday": "vultures on bare trees, who have all day",
    "Perfectlysafe": "lifeguards on their chairs, and one or two fins",
    "Holdeverything": "policemen holding everything up for ducks",
    "Sittinginfront": "trombones, and the people who sit in front of them",
    "Hundredandfour": "sheep going over a gate, being counted",
    "Nothingbutcoppers": "people listening to the sand, and what is under it",
    "Aboutthirtythousand": "anteaters, and what they have come for",
    "Verycarefulnow": "bulls among the china, being careful",
    "Alwaysasurprise": "somebody on a spring out of every box",
    "Quarterpast": "clocks with somebody in, coming out to say so",
    "Theyallwenthome": "skunks with their tails up, and everybody leaving",
    "Hedoeswave": "somebody large in the snow, waving",
    "Itisntmine": "hens on an egg that can't be theirs",
    "Hewentthatway": "people with a magnifying glass, and footprints",
    "Thatsnotoneofus": "bowling pins, and what they have just noticed",
    "Onthree": "people with a tree each, about to let go of it",
    "Afteryounow": "two very large people being polite to one another",
    "Thelastoneup": "people up ladders after the last apple, and pigs who can wait",
    "Itsnottheweight": "elephants and mice on seesaws, and the mice winning",
    "Didyouhearthat": "cows who have looked round to see who that is",
    "Fifteenlove": "people serving, and dogs who have the ball",
    "Hornsforeverything": "people with horns on, blowing one, and their ships",
    "Firstprizeagain": "people bringing the marrow home",
    "Notrealatall": "clockwork mice, and cats who have been had",
    "Tophalfopen": "a horse at the top half of its door, and somebody who has brought the wrong thing",
    "Heknowstheway": "somebody being taken for a walk by a dog who knows the way",
    "Everyothersunday": "a bear in a small tin bath, and somebody with a brush",
    "Donotletgo": "two otters asleep on their backs, holding hands so as not to wake up somewhere else",
    "Betteruphere": "a goat on the roof of a car, where the view is better",
    "Alongwaydown": "a giraffe having a drink, which takes some arranging",
    "Notinservice": "a moose in a bus shelter, who will not be getting the bus",
    "Laidthismorning": "a hen on a bicycle, with this morning's in the basket",
    "Saysitagain": "a parrot who has said it again, and the vicar, who has heard it",
    "Nobodyelsesturn": "an ape on a tyre, and nobody else's turn",
    "Onetoplease": "three raccoons in one long coat, buying one ticket",
    "Mindthebannister": "people who are getting a piano upstairs",
    "Brisk": "people with umbrellas, and what the wind thinks of umbrellas",
    "Noneofyourbusiness": "hens with a suitcase, who are not going to be asked why",
    "Theycantseeme": "ostriches who think nobody can see them, and somebody who can",
    "Didntfeelathing": "somebody in two halves, and quite comfortable",
    "Hehasntgotalicence": "somebody pushing the car, and the dog who is driving it",
    "Inorderoftail": "cats at the fishmonger's, who were here first",
    "Itwasntverysteep": "a pram that has gone on ahead, and somebody who had only stopped for a minute",
    "Undertheotherarm": "a crocodile in bed, and a nurse who is being careful about the thermometer",
    "Halfwayisfar": "a bear most of the way through somebody's house",
    "Hewasageneral": "a general in bronze, and those who have come to sit on him",
    "Readyornotthen": "an elephant behind a tree, and somebody who is counting",
    "Theywillallwantone": "somebody with soup, and the waiter, and what is in the soup",
    "Sheissittingstill": "a cow out in a rowing boat, and somebody who is rowing",
    "Heisverygoodreally": "a mouse taking an elephant for a walk",
    "Onlyuptoyourknees": "a shark in the paddling pool",
    "Hebroughtflowers": "a fox at the henhouse, with flowers",
    "Dontreaditout": "a hippopotamus on the scales, who would rather not see",
    "Downabitleftabit": "a knight being let down on to his horse",
    "Justcameinformilk": "a rhinoceros in a shopping trolley, and a lady who came in for milk",
    "Thatisabigone": "a fish out fishing, and what it has caught",
    "Backbackhesaid": "a lion with a chair, and somebody up on the stool",
    "Rightthroughthemiddle": "an octopus in goal, and somebody who has put the ball down",
    "Notoverinthestalls": "a pig at the opera, on the high note, and the hen who is conducting",
    "Askingforafriend": "a cat burglar on the ladder, and the dog who is holding it",
    "Slowlyatfirst": "a snake with a flute, and the gentleman in the basket",
    "Doyouneedahand": "a dragon doing the candles on somebody's cake",
    "Notthefishone": "a van with ices, and the penguins, who have been here for some time",
    "Loweryet": "a giraffe going under the bar, and the two who are holding it",
    "Ithoughtitwasfifty": "a tortoise who has been going a little fast, and a policeman with his notebook out",
    "Notbythehair": "a wolf, quite out of breath, and a house that turns out to be brick",
    "Hewastoldawallaby": "a kangaroo with the gloves on, and somebody who had been told it was a wallaby",
    "Itisforthewinter": "a squirrel at the bank, paying in",
    "Onlyresting": "a vulture with a napkin on, and somebody who is only having a rest",
    "Itwasthisbig": "a spider on the rug, and two people up on the one chair",
    "Justtheonemore": "a camel with everything on, and somebody who has one more straw",
    "Shehasbeenreadysincesix": "a peacock at the glass, and the hen, who has been ready since six",
    "Twittwoisfour": "an owl with a blackboard, and three mice getting it all down",
    "Notontheboilnow": "a lobster in charge of the pan, and the cook, up on the table",
    "Itisagoodslide": "a hippopotamus at the top of the slide, and those who were going to be next",
    "Madamorderedthefish": "a penguin with a tray, and a seal who has ordered",
    "Justbehindtheears": "an elephant with the hose on, and somebody who brought an umbrella",
    "Itranatme": "a ghost up on a chair, and the mouse",
    "Andhowdidthatmakeyoufeel": "a horse on the couch, and an owl who is writing it down",
    "Donotlookround": "two swans who have only just met, and a man in a boat looking the other way",
    "Shecomesdowneventually": "a cow on the trampoline, and somebody who has come to do the milking",
    "Andthenthemouse": "an enormous turnip, and all of those who are pulling",
    "Hehashadthecake": "a tiger who came for tea, and the small girl who is pouring",
    "Atouchoffthetop": "somebody in the chair, and a monkey with the scissors",
    "Allintogether": "two mice with a rope, which is a snake, and a hen who is skipping",
    "Hehastakenhisshoesoff": "an elephant on tiptoe, and a mouse who is asleep",
    "Justacheckup": "a vampire at the dentist's",
    "Rightoverleft": "two giraffes who have got into a knot, and a sailor who is thinking",
    "Howmuchisthebigone": "a hedgehog who would like a balloon, and the man who sells them, who has seen him",
    "Ithastolookright": "a bull at the ironing, with the cloth for tonight",
    "Fillherup": "a snail at the pump, filling up",
    "Nearlygotone": "a machine with a claw, and a bear who has nearly got one",
    "Fortymorepages": "somebody reading in the street, by the light of a fish",
    "Hehasseenyou": "a wolf up on a hill, howling at a street lamp, and the moon, which has seen",
    "Lastcollection": "a crocodile who is standing in for the letterbox, and somebody with a letter",
    "Itsaideverytenminutes": "a whale at the bus stop, and an old lady who was there before him",
    "Itisnotaboutsize": "a tug of war between an elephant and a mouse, and the mouse has got it",
    "Itwilltakethetuba": "a crocodile who is being the bridge, and the band going over",
    "Seehowyoulikeit": "a butterfly with a net, and a man with nowhere to go",
    "Allinone": "penguins stood up like skittles, and an armadillo who is on his way",
    "Hecameoverfaint": "a hippopotamus who came over faint, and the two mice with the stretcher",
    "Hassomebodyseenit": "an elephant who has sat down on it, and somebody who is asking if anyone has seen his hat",
    "Ifyouwouldntmind": "a gorilla who is holding the wool, and a grandmother who is getting through it",
    "Weleftonmonday": "somebody taking a snail out for a walk, and not being hurried",
    "Heonlynodded": "a giraffe at the auction, who only nodded, and the vase he has bought",
    "Thepoolisclosed": "a hippopotamus on the diving board, and those who are getting out",
    "Therearepeoplewaiting": "a rhinoceros outside a very small hut, and somebody in no hurry",
    "Hewasupitatthetime": "a snake who has swallowed a ladder, and the man who was up it",
    "Fiveontheway": "a hen on a motorcycle, and the eggs in the sidecar",
    "Theysaiditwasfair": "the sack race, and the kangaroo, who was told that it would be fair",
    "Itcountsasone": "a duck in the egg and spoon race, and the egg, which has hatched",
    "Mindthepaintwork": "a duck who has taken the liner in tow",
    "Justthechimneyplease": "an elephant on the end of a crane, for knocking down one small house",
    "Maybejustholdhands": "a hedgehog and a cactus on a bench, who would like to sit closer",
    "Itistheonlysize": "an elephant on a very small bicycle, and the mouse it belongs to",
    "Playsomethingsoft": "a mouse at the piano, which is a crocodile",
    "Campsitewithaview": "a camel with a tent pitched between her humps",
    "Afteryouandyou": "an octopus on point duty, and a car each way",
    "Theyhadbeenasleep": "two bats on the washing line, among the socks",
    "Notthesofathistime": "a lion and his scratching post",
    "Andpullandpull": "a bear rowing, and the salmon who is telling him when",
    "Thatisthelastplate": "a seal bringing in the washing up, all of it at once",
    "Itusedtobequiet": "a frog on a lily leaf, with a motor on it",
    "Itisraininghere": "a whale under an umbrella, who is making all of the rain",
    "Woodland": "old trees with mist between them",
    "Redwoods": "a few trunks as wide as houses",
    "Saplings": "hundreds of thin stems, a low moon behind",
    "Cavemouth": "deep in a cave, stars outside its mouth",
    "Skylights": "a cavern roof fallen in, in seven places",
    "Icecave": "northern lights through the way out",
    "Lookout": "mountains and a lake from a cave's mouth",
    "Abyss": "nearly nothing out there", "Nursery": "clouds as big as the sky", "Starfield": "many small stars",
    "River": "a galaxy from inside, wide and torn", "Lattice": "the net alone, its cells very large", "Tissue": "the net, very fine",
    "Hearth": "the galaxy's heart, near and warm", "Spiral": "another galaxy, seen whole", "Murk": "lit water",
}

SCRIPTS = {"membrane": "ff4ad87cf2ae84a48a72dfbaf3ee9269", "motion": "86d9220aab7e4f5ba434905d014dbec3",
           "snow": "355219de309c3c1418444878b646dca4"}
RUNTIME = "8d4e8398eedc76c4dadb8604f89b9e1b"
DUST = ("6475208383231727548", "8282194b0e94abc4397f9c99a7d73027")                    # the shared cytoplasm's own mote
IDS = {"go": 4210000000000001, "tr": 4210000000000002, "a": 4210000000000003, "b": 4210000000000004}


def guid(name):
    return hashlib.md5(f"cosmicshore/cell-parts/{name}".encode()).hexdigest()


# ── what a cell file names ───────────────────────────────────────────────────────────────────

def cytoplasm(choice):
    """("Leaf", "streams"), "Leaf", or ("Dust", "clumps") for the shared mote strewn another way -> (mote, layout)."""
    mote, layout = (choice, "even") if isinstance(choice, str) else choice
    if mote not in SH.SHARDS and mote not in SH.PAIRS and mote != "Dust" or layout not in SH.LAYOUTS or (mote, layout) == ("Dust", "even"):
        raise SystemExit(f"PARTS cytoplasm {choice!r}: one of {', '.join([*SH.SHARDS, *SH.PAIRS])} or Dust, with {', '.join(SH.LAYOUTS)}")
    return mote, layout


def chosen(m):
    """A cell's PARTS, checked: {"nucleus": name, "membrane": name, "cytoplasm": (mote, layout)}, only what it names."""
    parts = dict(getattr(m, "PARTS", {}))
    for k, table in (("nucleus", NU.NUCLEI), ("membrane", MB.MEMBRANES), ("sky", SK.SKIES)):
        if k in parts and parts[k] not in table:
            raise SystemExit(f"{m.KEY}: PARTS {k} {parts[k]!r} is not one of {', '.join(table)}")
    if "cytoplasm" in parts:
        parts["cytoplasm"] = cytoplasm(parts["cytoplasm"])
    if set(parts) - {"nucleus", "membrane", "cytoplasm", "sky"}:
        raise SystemExit(f"{m.KEY}: PARTS may name a nucleus, a membrane, a cytoplasm and a sky, not {sorted(parts)}")
    return parts


@functools.lru_cache(None)
def strewn():
    """Every (mote, layout) some cell names, read from the cell files."""
    out = set()
    for path in glob.glob(os.path.join(HERE, "cells", "*.py")):
        with open(path, encoding="utf-8") as fh:
            line = re.search(r"(?ms)^PARTS\s*=\s*\{.*?\}", fh.read())
        out |= set(re.findall(r'"cytoplasm":\s*\(\s*"(\w+)",\s*"(\w+)"', line[0])) if line else set()
    return out


def refs(m):
    """{slot: (fileID, guid)} of the prefabs a cell's config points at, for the slots it names."""
    out, p = {}, chosen(m)
    if "nucleus" in p:
        out["nucleus"] = (IDS["go"], guid(f"Nucleus {p['nucleus']}"))
    if "membrane" in p:
        out["membrane"] = (IDS["go"], guid(f"Membrane {p['membrane']}"))
    if "sky" in p:
        out["sky"] = (2100000, guid(f"Sky {p['sky']}"))
    if "cytoplasm" in p:
        name = "Cytoplasm %s %s" % p["cytoplasm"]
        if p["cytoplasm"][1] in SH.WORN_ONLY and not os.path.exists(os.path.join(REPO, PREFABS, name + ".prefab")):
            raise SystemExit(f"{m.KEY}: {name} is not written yet: run cell_parts.py write first")
        out["cytoplasm"] = (IDS["a"], guid(name))
    return out


# ── shapes, at the size the game shows them ──────────────────────────────────────────────────

_NUCLEUS = {}


def nucleus(name):
    """The nucleus as a unit ball."""
    if name not in _NUCLEUS:
        s = NU.NUCLEI[name]()
        _NUCLEUS[name] = s / reach(s)
    return _NUCLEUS[name]


def reach(s):
    return np.linalg.norm(s.reshape(-1, 3), axis=1).max()


def paint(kind):
    """The renderer adds light, so it wants what Unity makes of a colour the material holds: its linear value."""
    linear = lambda c: [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c[:3]]
    return {**dict(zip(("square", "edge", "dark"), map(linear, PAINT[kind]))), "alpha": 1}


def layers(parts, folder, crystal=(0, 0, 0), phase=0.0):
    """The parts as renderer layers (card_art_harness kind "glass")."""
    out = []

    def add(kind, soup):
        path = os.path.join(folder, f"part_{kind}.f32")
        soup.astype("<f4").tofile(path)
        out.append({"kind": "glass", "file": path, **paint(kind)})
    if "nucleus" in parts:
        add("Nucleus", nucleus(parts["nucleus"]) * NUCLEUS_RADIUS)
    if "membrane" in parts:
        add("Picture" if parts["membrane"] in PICTURES else "Membrane", MB.laid(MB.MEMBRANES[parts["membrane"]](), phase))
    if "cytoplasm" in parts and parts["cytoplasm"][0] != "Dust":
        add("Shard", SH.laid(*parts["cytoplasm"], crystal=crystal))
    return out


# ── the files ────────────────────────────────────────────────────────────────────────────────

BLANK = "    - stream: 0\n      offset: 0\n      format: 0\n      dimension: 0\n"


def mesh_asset(name, soup, unit=False, lit=None):
    """A native mesh, positions and flat normals only: nothing here reads a UV or a tangent. unit: bounds exactly +-1.
    lit: the triangles whose normals point out of the cell instead, which paints them in the material's rim colour."""
    n = np.cross(soup[:, 1] - soup[:, 0], soup[:, 2] - soup[:, 0])
    faces = np.linalg.norm(n, axis=1) > 0                      # a triangle with no area has no way to face
    if lit is not None:
        n[lit] = soup[lit].mean(1)
    soup, n = soup[faces], n[faces]
    n = n / np.linalg.norm(n, axis=1, keepdims=True)
    raw = np.concatenate([soup.reshape(-1, 3), np.repeat(n, 3, 0)], 1)
    key = np.round(raw, 5)
    _u, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    v = raw[first].astype("<f4")
    if len(v) > 65535:
        raise SystemExit(f"{name}: {len(v)} vertices, over one 16-bit mesh")
    p = v[:, :3]
    lo, hi = (np.full(3, -1.0), np.full(3, 1.0)) if unit else (p.min(0), p.max(0))
    c, e = (lo + hi) / 2, (hi - lo) / 2
    blob = v.tobytes()
    text = PM.ASSET.format(
        name=name, index_count=len(soup) * 3, vertex_count=len(v), index_buffer=inv.reshape(-1).astype("<u2").tobytes().hex(),
        vertex_data=blob.hex(), data_size=len(blob), blank_channels=BLANK * 9,
        cx=PM.fmt(c[0]), cy=PM.fmt(c[1]), cz=PM.fmt(c[2]), ex=PM.fmt(e[0]), ey=PM.fmt(e[1]), ez=PM.fmt(e[2]))
    none = "      offset: %d\n      format: 0\n      dimension: %d\n"
    for offset, size in ((32, 4), (24, 2)):                    # the tangent and the UV streams the template carries
        text = text.replace(none % (offset, size), none % (0, 0))
    return text


def material(kind):
    """The cage's own material made solid: the same shader and colours, opaque, writing depth, drawn by the instanced path.
    _scale switches off the cage's vertex shrink, which would crack a body made of many parts."""
    with open(os.path.join(REPO, "Assets/_Graphics/Materials/CageMaterial.mat"), encoding="utf-8") as fh:
        t = fh.read().replace("\r\n", "\n")

    def put(a, b):
        nonlocal t
        if t.count(a) != 1:
            raise SystemExit(f"CageMaterial.mat changed: {a!r} is there {t.count(a)} times")
        t = t.replace(a, b)
    put("m_Name: CageMaterial", f"m_Name: CellPart{kind}")
    put("  m_ValidKeywords:\n  - _SURFACE_TYPE_TRANSPARENT\n", "  m_ValidKeywords: []\n")
    put("m_EnableInstancingVariants: 0", "m_EnableInstancingVariants: 1")
    put("m_CustomRenderQueue: 3000", "m_CustomRenderQueue: 2000")
    put("RenderType: Transparent", "RenderType: Opaque")
    put("  - SHADOWCASTER\n  - DepthOnly\n", "  - SHADOWCASTER\n")
    for key, value in (("DstBlend", 0), ("DstBlendAlpha", 0), ("SrcBlend", 1), ("Surface", 0), ("ZWrite", 1), ("alpha", 1)):
        t, k = re.subn(rf"(?m)^    - _{key}: .*$", f"    - _{key}: {value}", t)
        if k != 1:
            raise SystemExit(f"CageMaterial.mat changed: _{key}")
    put("_scale: -17376.4", "_scale: -1000000000")
    for key, c in zip(("Straight_Color", "Edge_Color", "Nucleus_Dark"), PAINT[kind]):
        rgba = "{r: %.9g, g: %.9g, b: %.9g, a: %.9g}" % c
        t = re.sub(rf"(?m)^    - _{key}: .*$", f"    - _{key}: {rgba}", t)
    return t


def template(path):
    with open(os.path.join(REPO, path), encoding="utf-8") as fh:
        return fh.read().replace("\r\n", "\n")


def solid_prefab(source, name, mesh, mat, scale):
    """A prefab of one mesh on one renderer, from the shared part's own, with new ids."""
    t = template(source)
    for old, new in zip(re.findall(r"(?m)^--- !u!\d+ &(-?\d+)$", t), IDS.values()):
        t = t.replace(old, str(new))
    for pattern, new in ((r"m_Name: .+", f"m_Name: {name}"), (r"m_Mesh: .+", f"m_Mesh: {{fileID: 4300000, guid: {guid(mesh)}, type: 2}}"),
                         (r"  - \{fileID: 2100000, guid: .+", f"  - {{fileID: 2100000, guid: {guid(mat)}, type: 2}}"),
                         (r"m_LocalScale: .+", "m_LocalScale: {x: %g, y: %g, z: %g}" % ((scale,) * 3)),
                         (r"m_LocalRotation: .+", "m_LocalRotation: {x: 0, y: 0, z: 0, w: 1}"),
                         (r"m_CastShadows: 1", "m_CastShadows: 0"), (r"m_ReceiveShadows: 1", "m_ReceiveShadows: 0")):
        t, k = re.subn(pattern, new, t)
        if k != 1:
            raise SystemExit(f"{source}: {pattern} is there {k} times")
    return t


def moving_prefab(name, parts):
    """A nucleus whose parts turn: the still body on the root, a child for each part, and NucleusMotion to turn them."""
    t = solid_prefab("Assets/_Prefabs/Environment/Nucleus.prefab", f"Nucleus {name}", f"Nucleus {name} Mesh", "CellPartNucleus", NUCLEUS_RADIUS)
    head, *docs = re.split(r"(?m)^(?=--- !u!)", t)
    ids = lambda k: {slot: n + 10 * (k + 1) for slot, n in IDS.items()}
    children = {None: [], **{k: [] for k in range(len(parts))}}
    for k, (hangs, _axis, _rate, _soup) in enumerate(parts):
        children[hangs].append(ids(k)["tr"])

    def family(text, k):
        kids = "".join(f"\n  - {{fileID: {c}}}" for c in children[k]) or " []"
        text, n = re.subn(r"m_Children: \[\]", f"m_Children:{kids}", text)
        if n != 1:
            raise SystemExit("Nucleus.prefab changed: no empty m_Children")
        return text
    out = head + family("".join(docs), None).replace(
        f"  - component: {{fileID: {IDS['b']}}}\n", f"  - component: {{fileID: {IDS['b']}}}\n  - component: {{fileID: {IDS['b'] + 1}}}\n")
    for k, (hangs, _axis, _rate, _soup) in enumerate(parts):
        piece = family("".join(docs), k)
        for slot, new in ids(k).items():
            piece = piece.replace(str(IDS[slot]), str(new))
        for old, new in ((f"m_Name: Nucleus {name}\n", f"m_Name: Part {k + 1}\n"), (guid(f"Nucleus {name} Mesh"), guid(f"Nucleus {name} Part {k + 1} Mesh")),
                         ("m_LocalScale: {x: %g, y: %g, z: %g}" % ((NUCLEUS_RADIUS,) * 3), "m_LocalScale: {x: 1, y: 1, z: 1}"),
                         ("m_Father: {fileID: 0}", f"m_Father: {{fileID: {IDS['tr'] if hangs is None else ids(hangs)['tr']}}}")):
            if piece.count(old) != 1:
                raise SystemExit(f"Nucleus.prefab changed: {old!r} is there {piece.count(old)} times")
            piece = piece.replace(old, new)
        out += piece
    rows = "".join("  - Piece: {fileID: %d}\n    Axis: {x: %.7g, y: %.7g, z: %.7g}\n    DegreesPerSecond: %g\n" % (ids(k)["tr"], *axis, rate)
                   for k, (_hangs, axis, rate, _soup) in enumerate(parts))
    return out + (f"--- !u!114 &{IDS['b'] + 1}\nMonoBehaviour:\n  m_ObjectHideFlags: 0\n  m_CorrespondingSourceObject: {{fileID: 0}}\n"
                  f"  m_PrefabInstance: {{fileID: 0}}\n  m_PrefabAsset: {{fileID: 0}}\n  m_GameObject: {{fileID: {IDS['go']}}}\n  m_Enabled: 1\n"
                  f"  m_EditorHideFlags: 0\n  m_Script: {{fileID: 11500000, guid: {guid('script NucleusMotion')}, type: 3}}\n  m_Name: \n"
                  f"  m_EditorClassIdentifier: \n  parts:\n{rows}")


SIGNATURE = (("subdivisions", 3), ("radius", 1200), ("seed", 0), ("placementJitter", 0), ("radialJitter", 0),
             ("noiseFrequency", 0), ("noiseAmplitude", 0), ("pulseSpeed", 0), ("loopDuration", LOOP), ("bakeFps", FRAMES // LOOP))


def membrane_files(name):
    """The wall's piece, its baked places, sizes and motion, and its prefab. subdivisions 3 is a signature, not a count: at
    that level no quality tier trims the pieces (CapsuleMembrane.TierCappedCount)."""
    parts = MB.MEMBRANES[name]()
    piece, at, _R, size, turn = parts
    still = turn is not None and not np.abs(turn(0.3)).any()
    frames = 2 if still else FRAMES
    travels = {**FZ.LOOPS, **BD.LOOPS, **RB.LOOPS}
    loop, hz = travels.get(name, LOOP), 60 if name in travels else 20    # a wall that travels is slow, and must not be seen to step
    q = np.stack([W.quaternion(MB.posed(parts, f / frames)) for f in range(frames)])
    for f in range(1, frames):                                 # neighbours on one side, so the blend takes the short way
        q[f] *= np.where((q[f] * q[f - 1]).sum(1, keepdims=True) < 0, -1, 1)
    vec = lambda a: "".join("  - {x: %.7g, y: %.7g, z: %.7g}\n" % tuple(v) for v in a)
    sig = "".join(f"    {k}: {v}\n" for k, v in {**dict(SIGNATURE), "loopDuration": loop}.items())
    motion = ("%YAML 1.1\n%TAG !u! tag:unity3d.com,2011:\n--- !u!114 &11400000\nMonoBehaviour:\n  m_ObjectHideFlags: 0\n"
              "  m_CorrespondingSourceObject: {fileID: 0}\n  m_PrefabInstance: {fileID: 0}\n  m_PrefabAsset: {fileID: 0}\n"
              "  m_GameObject: {fileID: 0}\n  m_Enabled: 1\n  m_EditorHideFlags: 0\n"
              f"  m_Script: {{fileID: 11500000, guid: {SCRIPTS['motion']}, type: 3}}\n  m_Name: Membrane {name} Motion\n"
              f"  m_EditorClassIdentifier: \n  capsuleCount: {len(at)}\n  frameCount: {frames}\n  loopDuration: {loop}\n"
              f"  signature:\n{sig}  capsuleOffsets:\n{vec(at)}  pieceScales:\n{vec(size)}"
              f"  rotationData: {base64.b64encode(q.astype('<f4').tobytes()).decode()}\n")
    t = template("Assets/_Prefabs/Environment/CapsuleMembrane.prefab")
    for old, new in zip(re.findall(r"(?m)^--- !u!\d+ &(-?\d+)$", t), IDS.values()):
        t = t.replace(old, str(new))
    head = t[:t.index("  subdivisions: ")].replace("m_Name: CapsuleMembrane", f"m_Name: Membrane {name}")
    s = dict(SIGNATURE)
    prefab = head + (
        f"  subdivisions: {s['subdivisions']}\n  radius: {s['radius']}\n"
        f"  capsuleMesh: {{fileID: 4300000, guid: {guid(f'Membrane {name} Piece')}, type: 2}}\n  capsuleScale: {{x: 1, y: 1, z: 1}}\n"
        f"  placementJitter: 0\n  radialJitter: 0\n  seed: 0\n  noiseFrequency: 0\n  noiseAmplitude: 0\n  pulseSpeed: 0\n"
        f"  membraneMaterial: {{fileID: 2100000, guid: {guid('CellPartCard' if name in DI.DIORAMAS else 'CellPartPicture' if name in PICTURES else 'CellPartMembrane')}, type: 2}}\n  renderingLayerMask: 1\n"
        f"  matrixUpdateHz: {hz}\n  animationPreset: {{fileID: 11400000, guid: {guid(f'Membrane {name} Motion')}, type: 2}}\n"
        f"  loopDuration: {loop}\n  bakeFps: {s['bakeFps']}\n")
    return mesh_asset(f"Membrane {name} Piece", piece, lit=DI.lines(name) if name in DI.DIORAMAS else None), motion, prefab


def cytoplasm_prefab(mote, layout):
    t = template("Assets/_Prefabs/Environment/Cytoplasm/SnowChanger.prefab")
    for old, new in zip(re.findall(r"(?m)^--- !u!\d+ &(-?\d+)$", t), IDS.values()):
        t = t.replace(old, str(new))
    first, second, every = SH.PAIRS.get(mote, (mote, None, 0))
    file, g = DUST if mote == "Dust" else (IDS["go"], guid(f"Shard {first}"))
    t = t.replace("m_Name: SnowChanger", f"m_Name: Cytoplasm {mote} {layout}")
    t, k = re.subn(r"(?m)^  snow: .*$", f"  snow: {{fileID: {file}, guid: {g}, type: 3}}", t)
    size = f"\n  shardSize: {SH.SIZE_FIGURE}" if layout in SH.FIGURES else ""      # the others keep the field's own 1
    if second:
        size += f"\n  companion: {{fileID: {IDS['go']}, guid: {guid(f'Shard {second}')}, type: 3}}\n  companionEvery: {every}"
    t, j = re.subn(r"(?m)^  shardDistance: (.*)$", rf"  shardDistance: \g<1>\n  layout: {SH.LAYOUTS[layout]}{size}", t)
    if k != 1 or j != 1:
        raise SystemExit("SnowChanger.prefab changed: no snow or shardDistance line")
    return t


NATIVE = PM.META                                               # a mesh, material or ScriptableObject


def emit():
    """{path: text} of every part."""
    prefab_meta = ("fileFormatVersion: 2\nguid: {guid}\nPrefabImporter:\n  externalObjects: {{}}\n  userData: \n"
                   "  assetBundleName: \n  assetBundleVariant: \n")
    out = {}

    def add(folder, name, ext, text, meta=NATIVE):
        out[f"{folder}/{name}{ext}"] = text
        main = {".mat": "2100000", ".asset": "4300000" if folder == MESHES else "11400000"}.get(ext)
        head = meta.format(guid=guid(name))
        out[f"{folder}/{name}{ext}.meta"] = head.replace("mainObjectFileID: 0", f"mainObjectFileID: {main}") if main else head
    for folder in (MESHES, MATERIALS, PREFABS, MOTION, SKYBOXES):
        out[folder + ".meta"] = PM.FOLDER_META.format(guid=guid("folder " + folder))
    shared = template("Assets/_Graphics/Skyboxes/HyperSeaSkybox.mat")
    for name, sky in SK.SKIES.items():
        add(SKYBOXES, f"Sky {name}", ".mat", SK.material(shared, name, sky))
    for kind in PAINT:
        add(MATERIALS, f"CellPart{kind}", ".mat", material(kind))
    for name, make in NU.MOVING.items():
        still, parts = make()
        size = reach(NU.NUCLEI[name]())
        add(MESHES, f"Nucleus {name} Mesh", ".asset", mesh_asset(f"Nucleus {name} Mesh", still / size, unit=True))
        for k, part in enumerate(parts):
            add(MESHES, f"Nucleus {name} Part {k + 1} Mesh", ".asset", mesh_asset(f"Nucleus {name} Part {k + 1} Mesh", part[3] / size))
        add(PREFABS, f"Nucleus {name}", ".prefab", moving_prefab(name, parts), prefab_meta)
    for name in NU.NUCLEI:
        if name in NU.MOVING:
            continue
        add(MESHES, f"Nucleus {name} Mesh", ".asset", mesh_asset(f"Nucleus {name} Mesh", nucleus(name), unit=True))
        add(PREFABS, f"Nucleus {name}", ".prefab", solid_prefab("Assets/_Prefabs/Environment/Nucleus.prefab", f"Nucleus {name}",
            f"Nucleus {name} Mesh", "CellPartNucleus", NUCLEUS_RADIUS), prefab_meta)
    for name in MB.MEMBRANES:
        piece, motion, prefab = membrane_files(name)
        add(MESHES, f"Membrane {name} Piece", ".asset", piece)
        add(MOTION, f"Membrane {name} Motion", ".asset", motion)
        add(PREFABS, f"Membrane {name}", ".prefab", prefab, prefab_meta)
    for name in SH.SHARDS:
        add(MESHES, f"Shard {name} Mesh", ".asset", mesh_asset(f"Shard {name} Mesh", SH.mesh(name)))
        add(PREFABS, f"Shard {name}", ".prefab", solid_prefab("Assets/_Prefabs/Environment/Cytoplasm/shard.prefab", f"Shard {name}",
            f"Shard {name} Mesh", "CellPartShard", 1), prefab_meta)
    for mote in [*SH.SHARDS, *SH.PAIRS, "Dust"]:
        for layout in SH.LAYOUTS:
            if (mote, layout) != ("Dust", "even") and (layout not in SH.WORN_ONLY or (mote, layout) in strewn()):
                name = f"Cytoplasm {mote} {layout}"
                add(PREFABS, name, ".prefab", cytoplasm_prefab(mote, layout), prefab_meta)
    return out


# ── the gates ────────────────────────────────────────────────────────────────────────────────

def problems():
    out = []

    def closed(name, s):
        """Every edge is met as often one way as the other: no hole a front-faces-only material would show."""
        _v, i = np.unique(np.round(s.reshape(-1, 3), 5), axis=0, return_inverse=True)
        i = i.reshape(-1, 3)
        e = np.concatenate([i[:, [0, 1]], i[:, [1, 2]], i[:, [2, 0]]])
        n = int(i.max()) + 1
        a, b = np.sort(e[:, 0] * n + e[:, 1]), np.sort(e[:, 1] * n + e[:, 0])
        if len(a) != len(b) or (a != b).any():
            out.append(f"{name} is not closed: {len(np.setxor1d(a, b))} loose edges, near {s.reshape(-1, 3)[np.isin(i, np.setxor1d(a, b) % n).ravel()][:3].round(3).tolist()}")
        if M.volume(s) <= 0:
            out.append(f"{name} is inside out")
    for name in NU.NUCLEI:
        s = nucleus(name)
        closed(name, s)
        clear = NU.sightlines(s)
        if len(s) > BUDGET["Nucleus"]:
            out.append(f"{name}: {len(s)} triangles, over {BUDGET['Nucleus']}")
        if clear < OPEN:
            out.append(f"{name}: only {clear:.2f} of the lines through it are clear, under {OPEN}")
    for name, make in MB.MEMBRANES.items():
        p = make()
        closed(name, p[0])
        n = len(p[0]) * len(p[1])
        r = np.linalg.norm(MB.laid(p).reshape(-1, 3), axis=1)
        if n > BUDGET["Membrane"]:
            out.append(f"{name}: {n} triangles, over {BUDGET['Membrane']}")
        if r.min() < 1050 or r.max() > 1400:
            out.append(f"{name} reaches from {r.min():.0f} to {r.max():.0f}; a wall stands at 1,200")
    for name in SH.SHARDS:
        s = SH.mesh(name)
        closed(name, s)
        if len(s) > BUDGET["Shard"]:
            out.append(f"{name}: {len(s)} triangles a mote, over {BUDGET['Shard']}")
    return out


def numbers(text):
    """An asset's numbers, for a comparison that forgives two machines' last digits."""
    out = []
    for key, dtype in (("rotationData", None), ("_typelessdata", "<f4"), ("m_IndexBuffer", "<u2")):
        m = re.search(rf"(?m)^ *{key}: (\S+)$", text)
        if m:
            raw = bytes.fromhex(m.group(1)) if dtype else base64.b64decode(m.group(1))
            out.append(np.frombuffer(raw, dtype or "<f4").astype(float))
            text = text.replace(m.group(1), "")
    number = r"-?\d+\.?\d*(?:e-?\d+)?"
    out.append(np.array([float(x) for x in re.findall(rf"(?<=[xyz]: ){number}", text)]))
    return re.sub(rf"(?<=[xyz]: ){number}", "#", text), out


def same(path, want):
    full = os.path.join(REPO, path)
    if not os.path.exists(full):
        return False
    with open(full, encoding="utf-8") as fh:
        have = fh.read().replace("\r\n", "\n")
    if have == want:
        return True
    (a, x), (b, y) = numbers(have), numbers(want)
    return a == b and len(x) == len(y) and all(len(p) == len(q) and (not len(p) or np.abs(p - q).max() < 2e-3) for p, q in zip(x, y))


def look(names, folder):
    import tempfile

    import look as LK
    import render_card_backgrounds as rcb
    from PIL import Image
    names = names or [*NU.NUCLEI, *MB.MEMBRANES]
    os.makedirs(folder, exist_ok=True)
    cards, paths = [], []
    with tempfile.TemporaryDirectory() as tmp:
        for n in names:
            d = os.path.join(tmp, n)
            os.makedirs(d)
            if n in NU.NUCLEI:
                L, cams = layers({"nucleus": n}, d), (([620, 420, 900], [0, 0, 0], 44), ([260, 190, 420], [-60, -20, 0], 62))
            elif n in MB.MEMBRANES:
                # a wall alone is lit as a nucleus is, or its own dark paint would hide the form
                L = [{**x, **paint("Nucleus")} for x in layers({"membrane": n}, d)]
                cams = (([1500, 1100, 2300], [0, 0, 0], 50), ([120, 60, -500], [0, 100, 1200], 75))
            else:
                path = os.path.join(d, "one.f32")
                (SH.mesh(n) * SH.FAR).astype("<f4").tofile(path)
                L, cams = [{"kind": "glass", "file": path, **paint("Shard")}], (([14, 9, 14], [0, 0, 0], 50), ([4, 3, 20], [0, 0, 0], 50))
            for i, (pos, at, fov) in enumerate(cams):
                cards.append({"name": f"{n}_{i}", "width": 640, "height": 480, "supersample": 2, "layers": L,
                              "camera": {"pos": pos, "target": at, "fov": fov},
                              "look": {**rcb.CELL_LOOK, "WallStrength": 0, "Dust": 0, "FogDistance": 2600}})
        LK.render(cards, tmp)
        for c in cards:
            with open(os.path.join(tmp, c["name"] + ".rgb"), "rb") as fh:
                img = Image.frombytes("RGB", (640, 480), fh.read())
            paths.append(os.path.join(folder, c["name"] + ".png"))
            img.save(paths[-1])
    return LK.sheet(paths, os.path.join(folder, "parts_sheet.png"), 4, [c["name"][:-2] for c in cards], 480)


def wearers():
    """How many cells wear each part, by (kind, name), read from their PARTS lines."""
    worn = collections.Counter()
    for path in glob.glob(os.path.join(HERE, "cells", "*.py")):
        with open(path, encoding="utf-8") as fh:
            line = re.search(r"(?ms)^PARTS\s*=\s*\{.*?\}", fh.read())
        if line:
            parts = ast.literal_eval(line[0].split("=", 1)[1].strip())
            worn.update((kind, name if isinstance(name, str) else name[0]) for kind, name in parts.items())
    return worn


# parts that never crowd the world in front of them: thin, dark and mostly open
QUIET = {"Pendulums", "Weathercocks", "Sunflowers", "Watchers", "Compasses", "Brollies", "Carillon", "Mobiles", "Dominoes", "Kites", "Cranes", "Herds", "Hands", "Starfish", "Slices", "Fishbones", "Beetles", "Autumn",
         "Whales", "Puzzle", "Cutlery", "Planets", "Germs", "Wheat", "Geckos", "Bamboo", "Pines", "Owls", "Snails", "Hares", "Frogs", "Bicycles", "Suits",
         "Keys", "Dinghies", "Chromosomes", "Neurons", "Bottles", "Moons", "Spiders",
         "Veins", "Contours", "Crazing", "Orbits", "Swirl", "Filings", "Tendrils", "Tussock", "Spillikins", "Drizzle", "Lace",
         "Trellis", "PaperChains", "Rails", "Telegraph", "Fronds", "Brambles", "Geese", "Rigging", "Score", "Tracery",
         "Clockwork", "Pinwheels", "Butterflies", "Lampions", "Flames", "Lightning", "Steam", "Pawprints", "Ammonites", "Labyrinths", "Constellation", "Webs",
         "Stitches", *WL.WALLS, *KS.KEEPSAKES, *WY.WAYSIDE, *OU.OUTINGS, *FZ.FRIEZES, *BD.BORDERS, *RB.RIBBONS, *ML.MURALS, *SO.STOREYS, *CA.CUTAWAYS, *XS.CROSSSECTIONS, *IN.INSIDES, *OT.OUTSIDES, *WA.WHEREABOUTS, *PZ.PREMISES, *EU.EXCURSIONS, *DE.DESTINATIONS, *DY.DAYSOUT, *FA.FARAFIELD, *BP.BIGPICTURES, *TA.TALLTALES, *TO.TALLORDERS, *FF.FARFETCHED, *OV.OVERSIZED, *XL.EXTRALARGE, *OS.OUTSIZE, *FL.FULLLENGTH, *HR.HEADROOM, *FS.FULLSTRETCH, *OD.OVERHEAD, *SY.SKYHIGH, *TY.TALLSTOREY, *SR.STANDINGROOM, *HL.HIGHANDLOW, *HS.HEADANDSHOULDERS, *LG.LEANINGS, *UD.UPANDDOWN, *TR.TAKENASREAD, *RO.ROOMFORONEMORE, *NS.NOBODYSAWATHING, *MQ.MISSEDABIT, *BL.BOTHLACESATONCE, *DI.DIORAMAS, "Abyss", "Coal", "Well", "Trench", "Neighbour", "Pinpricks", "Afterglow", "Gauze", "Frost", "Pencil", "Vigil", "Edge", "Beacon"}
PICTURES = (QUIET & set(MB.MEMBRANES)) - {"Veins", "Knitting", "Crazing", "Stitches", "Woodgrain", "Netting"}    # walls drawn a step lighter; these six cover too much for it
CROWD = 12                                    # cells that may share one wall and one sky before the kit says so


def backdrops():
    """What each cell stands in front of: {key: (membrane, sky)}, the shared part being None."""
    out = {}
    for path in glob.glob(os.path.join(HERE, "cells", "*.py")):
        with open(path, encoding="utf-8") as fh:
            line = re.search(r"(?ms)^PARTS\s*=\s*\{.*?\}", fh.read())
        slot = dict(re.findall(r'"(membrane|sky)":\s*"(\w+)"', line[0])) if line else {}
        out[os.path.basename(path)[:-3]] = (slot.get("membrane"), slot.get("sky"))
    return out


def crowded(keys):
    """A line for each of these cells whose backdrop too many others share, with rarer quiet parts to try. Advice, not a fault."""
    every = backdrops()
    pairs, walls, lights = (collections.Counter(x) for x in (every.values(), *zip(*every.values())))
    rare = lambda table, worn: ", ".join(sorted((n for n in table if n in QUIET), key=lambda n: worn[n])[:4])
    return [f"  {k}: {pairs[every[k]]} cells stand before {every[k][0] or 'the shared wall'} and {every[k][1] or 'the shared sky'}. "
            f"Rarer and as quiet: {rare(MB.MEMBRANES, walls)}; {rare(SK.SKIES, lights)}"
            for k in keys if k in every and pairs[every[k]] > CROWD]


def covered(layout, rays=1500):
    """How much of the view of the nucleus the cell's own prisms stand in, 0 to 1: rays from the middle, each prism a
    disc of its broad face's area, everything between the middle and 700 units."""
    k = np.arange(rays) + .5
    z, turn = 1 - 2 * k / rays, np.pi * (1 + 5 ** .5) * k
    ray = np.c_[np.sqrt(1 - z * z) * np.cos(turn), np.sqrt(1 - z * z) * np.sin(turn), z]
    at, size = np.asarray(layout["pos"], float), np.sort(np.asarray(layout["size"], float), axis=1)
    far = np.linalg.norm(at, axis=1)
    near = (far > 1) & (far < 700)
    if not near.any():
        return 0.0
    width = np.minimum(np.sqrt(size[near, 1] * size[near, 2] / np.pi) / far[near], 1.2)
    return float((ray @ (at[near] / far[near, None]).T > np.cos(width)).any(axis=1).mean())


def sky_hidden(layout, rays=400, stands=6, out=620):
    """How much of its wall and sky the cell's own prisms hide from a pilot, 0 to 1: the same rays, from `stands` places
    round the middle, `out` units from it, each prism a disc of its broad face's area."""
    k = np.arange(rays) + .5
    z, turn = 1 - 2 * k / rays, np.pi * (1 + 5 ** .5) * k
    ray = np.c_[np.sqrt(1 - z * z) * np.cos(turn), np.sqrt(1 - z * z) * np.sin(turn), z]
    at, size = np.asarray(layout["pos"], float), np.sort(np.asarray(layout["size"], float), axis=1)
    broad = np.sqrt(size[:, 1] * size[:, 2] / np.pi)
    seen = []
    for a in 2 * np.pi * np.arange(stands) / stands:
        off = at - (out * np.cos(a), 120 * np.sin(2 * a + 1), out * np.sin(a))
        far = np.linalg.norm(off, axis=1)
        near = far > 1
        width = np.minimum(broad[near] / far[near], 1.2)
        seen.append((ray @ (off[near] / far[near, None]).T > np.cos(width)).any(axis=1).mean())
    return float(np.mean(seen))


def main(argv):
    if argv[:1] == ["covered"]:
        import cell
        import world
        for m in cell.cells(argv[1].split(",") if argv[1:] else ()):
            path = os.path.join(cell.REPO, cell.layout_path(m))        # under Parked/ while the cell waits (parked.py)
            if os.path.exists(path):
                with open(path, "rb") as fh:
                    layout = world.decode(fh.read())
                parts = getattr(m, "PARTS", None) or {}
                print(f"{covered(layout):4.0%} {sky_hidden(layout):4.0%}  {m.KEY:<24}{parts.get('nucleus', 'the shared nucleus')} / {parts.get('sky', 'the shared sky')}")
        return 0
    if argv == ["twins"]:
        import cell
        same_look = collections.defaultdict(list)
        for m in cell.cells(()):
            parts = getattr(m, "PARTS", None) or {}
            if parts.get("membrane"):  # a cell with no wall of its own is a room, and hides all three
                same_look[tuple(parts.get(k, "shared") for k in ("nucleus", "membrane", "sky"))].append(m.KEY)
        twins = sorted((look_, keys) for look_, keys in same_look.items() if len(keys) > 1)
        for look_, keys in twins:
            print(f"  {' / '.join(look_):<40}{' '.join(keys)}")
        print(f"{sum(len(keys) - 1 for _, keys in twins)} cells wear what another cell wears")
        return 0
    if argv[:1] == ["suggest"] and argv[1:]:
        import cell
        import dressing
        import world
        tables = {"nucleus": NU.NUCLEI, "membrane": MB.MEMBRANES, "sky": SK.SKIES}
        kinds = {slot: dressing.tables(os.path.join(REPO, "Docs", "CELL_PARTS.md"), {n: ABOUT.get((slot, n)) or ABOUT[n] for n in table})
                 for slot, table in tables.items()}
        worn, tells = wearers(), dressing.telling(os.path.join(HERE, "cells"))
        for m in cell.cells(argv[1].split(",")):
            path, hidden = os.path.join(cell.REPO, f"Assets/_SO_Assets/Cell Configs/{m.NAME} Cell/{m.KEY}.bytes"), None
            if os.path.exists(path):
                with open(path, "rb") as fh:
                    layout = world.decode(fh.read())
                hidden = covered(layout), sky_hidden(layout)
            print("\n".join(dressing.suggest(m, hidden, kinds, worn, tells)))
        return 0
    if argv[:1] == ["list"]:
        worn = wearers()
        for title, table in (("nucleus", NU.NUCLEI), ("membrane", MB.MEMBRANES), ("cytoplasm", SH.SHARDS), ("pair", SH.PAIRS), ("sky", SK.SKIES)):
            print(("two motes in one field" if title == "pair" else title) + "".join(f"\n  {n:<14}{worn['cytoplasm' if title == 'pair' else title, n]:>4}  {'quiet  ' if n in QUIET else '       '}{ABOUT.get((title, n)) or ABOUT[n]}" for n in table))
        print("  strewn: " + ", ".join(SH.LAYOUTS) + "; Dust is the shared mote")
        print("  the number is how many cells wear it: of two that suit, take the rarer. Quiet: dark and open, for a busy world")
        print("  backdrops worn most: " + ", ".join(f"{w or 'shared'}+{k or 'shared'} {n}" for (w, k), n in collections.Counter(backdrops().values()).most_common(6)))
        return 0
    if argv[:1] == ["look"]:
        names = [n for n in argv[1].split(",") if n] if len(argv) > 1 else []
        print(look(names, argv[2] if len(argv) > 2 else "/tmp/cell_parts"))
        return 0
    if argv not in (["write"], ["--check"]):
        print(__doc__)
        return 2
    bad, files = problems(), emit()
    if argv == ["--check"]:
        bad += [f"{p} differs from what the kit authors" for p, text in files.items() if not same(p, text)]
    for b in bad:
        print("FAIL " + b)
    if not bad and argv == ["write"]:
        for p, text in files.items():
            full = os.path.join(REPO, p)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
        print(f"wrote {len(files)} files, {sum(map(len, files.values())) / 1e6:.1f} MB")
    print(f"{'FAIL' if bad else 'OK'} - {len(NU.NUCLEI)} nuclei, {len(MB.MEMBRANES)} membranes, {len(SH.SHARDS)} motes, {len(SH.PAIRS)} pairs of motes, {len(SK.SKIES)} skies")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
