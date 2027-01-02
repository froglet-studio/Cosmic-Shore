# Cell parts: a nucleus, a membrane, a cytoplasm and a sky of a cell's own

Asked for by Garrett, 2026-12-24: "Make new flora and fauna, cell nuclei and cell membranes and cytoplasm (shards). Make new
assets to make cells express as much diversity as we can while making each cell a unique and wonderful experience."

A kit cell (`Tools/Build/cell_kit/cells/<key>.py`) wears them with one optional line. A part it does not name stays the
shared one, and a cell without the line is unchanged.

```python
PARTS = {"nucleus": "Druse", "membrane": "Fangs", "cytoplasm": ("Snowflake", "streams"), "sky": "Starfield"}
```

`cell.py look` then draws the real parts, and `cell.py write` points the cell's config at their prefabs. Nothing else to do.

## What there is

`python3 Tools/Build/cell_kit/cell_parts.py list` prints this list from the code, with how many cells wear each.
Of two parts that suit, take the rarer.

**Quiet backdrops.** A busy world needs a wall that is thin, dark and mostly open, and a dark sky. For a long time Veins and
Abyss were the only pair of that kind, so on 2026-12-26 they stood behind 291 of 1,580 cells. There are now fourteen such walls and
thirteen such skies, marked `quiet` in the list, and 225 of those cells were given another pair each by their own subject. When a cell is
too busy, change to another quiet part, not to Veins and Abyss. `cell.py write` names a cell whose backdrop more than twelve share.

| Nucleus | What it is | Good for |
|---|---|---|
| Radiolarian | three nested cages pinned together | glass, plankton, anything built of struts |
| Gyroid | a ball of tunnels | caves, coral, wormholes |
| SeedHead | a dandelion clock | meadows, seeds, sparks |
| Windings | one cord wound round a ball | webs, nests, silk |
| Bud | a flower half open, worn to its veins | gardens, forests |
| Druse | a geode, crystals pointing in | caves, ice |
| Chromatin | a beaded strand folded on itself | eggs, spawn, cells about cells |
| DesertRose | clusters of thin gypsum blades | dunes, badlands |
| Peel | two ribbons of rind | fruit, bark, contrails |
| Meander | a brain coral's ridges | reefs, canyons, dunes |
| Basalt | six-sided columns standing outward, whole faces gone | caves, canyons, vents |
| Knot | one three-stranded rope tied in itself | serpents, nests, vines |
| Armillary | rings within rings, each hung from the last | machines, orbits, helices |
| Shattered | a shell the moment after it broke | eggs, storms, waves |
| Rootball | a strangler's roots round a tree that is gone | forests, mangroves |
| Cone | a pine cone, dry and open | conifers, seeds |
| Gears | eight toothed wheels in mesh, eight more inside, all turning | machines, clocks, music boxes |
| PuzzleBall | ball inside ball inside ball, through round holes | castles, carved things, games |
| Kusudama | folded paper, twelve blossoms back to back | paper, kites, festivals |
| Turbine | blades from pole to pole round a shaft | mills, engines, wind |
| Suds | soap froth, only the edges where bubbles met | baths, spawn, webs |
| Flock | birds turning together round nothing | birds, open sky |
| Scaffold | a climbing frame inside two hoops | fairgrounds, building sites, play |
| Ribcage | the spine and ribs of something very large | bones, wrecks, whales |
| Iris | six camera irises, each turning in its rim | lenses, eyes, cinemas, vaults |
| Storm | bands of cloud wound in to an eye, the inner ones faster | weather, whirlpools, washing, black holes |
| Splash | six crowns of water and eight drops leaving | baths, rivers, leaps, spills |
| Segments | an orange with only the skins left, one segment whole | fruit, pods, pumpkins |
| Orrery | a sun and six worlds on tilted wires, going round | planets, balls, games of chance |
| Ladder | two strands and their rungs, wound into a ball | cells, blood, railways, zips |
| Bronchi | one stem forking until its tips make a ball | lungs, trees, nerves, wiring |
| Stairwell | two flights of stairs winding round one well | houses, towers, dungeons, slides |
| Nest | twigs wound round three eggs | birds, burrows, hay, things with a home |
| Parasols | twelve beach umbrellas with their feet together | rain, balloons, bells of flowers, fairs |
| Bismuth | square terraces stepping down into their own middles | crystals, mines, towers of squares |
| Pumice | a thin ball with holes of every size | caves, sponges, volcanoes, cheese |
| Agate | a stone cut in slices, ring inside ring | strata, tree rings, cakes, cut fruit |
| Nautilus | a nautilus sawn down the middle, every room showing | shells, pearls, grottoes |
| Husk | a winter cherry's lantern worn to its veins, the berry in it | fruit, pods, seed heads |
| Croziers | fern heads still wound up on themselves | ferns, vines, tails and tentacles |
| Pollen | high ridges fenced with spines, open between | flowers, bees, burrs, cacti |
| Linked | smoke rings, every one through every other | chains, magnets, hoops, fields |
| Antlers | shed antlers hooked together | deer and other beasts, bare woods, thorns |
| Shields | oval shields of chalk, spoked like wheels | chalk, wheels, armour, tortoises |
| Swings | a chair swing at full speed, its seats flown out | fairs, playgrounds, roads that go round |
| Zoetrope | a drum of slits, and birds turning the other way in it | films, dances, things caught at moments |
| Tumblers | the wheels of a combination lock on one spindle | locks, vaults, gates, cellars |
| Windcups | three storeys of wind cups, turning against each other | weather, kites, ships, fields |
| Moths | a lantern, and moths going round it on five tilted ways | lamps, night flowers, candles, caves |
| Koi | rings of carp going opposite ways | ponds, tanks, fish |
| Sails | two crosses of windmill sails, turning against each other | mills, paper windmills, torn leaves |
| Auger | a water screw climbing in a cage of staves | drills, taps, corkscrews, wells |
| MusicBox | a pinned drum and its steel comb | music, instruments, songs |
| Moire | two balls of slanted wire, turning opposite ways: a third pattern moves where they cross | nets, cages, magnets, weaving |
| Lamp | the lens out of a lighthouse, four bull's-eyes going round | lights, lamps, beacons, ships at night |
| Village | houses, steeples and lanes, right round the ball | towns, streets, islands, moving house |
| Waterwheel | a waterwheel turning between its trestles | mills, rivers, fountains, washing |
| Flotilla | three fleets sailing past each other | boats, harbours, regattas |
| Feast | six places laid, a glass at every corner | kitchens, picnics, anything to eat |
| Icebloom | snow crystals edge to edge, no two alike | winter, glaciers, frost |
| Ziggurat | six step pyramids back to back | deserts, monuments, old cities |
| Vault | the ribs and rose windows of a round church | churches, theatres, halls |
| Railway | three round railways, a train on each | trains, roads, belts, pipes |
| Balloons | hot air balloons, all let go at once | parties, fairs, things that float |
| Pomegranate | a pomegranate torn open on its seeds | fruit, pods, cones, vegetables |
| Masks | carnival masks, cut through at the eyes and mouth: laughing, weeping, beaked, a cat, the sun | people, jokes, being looked at |
| Clutch | eggs on the day they hatch, some with a chick looking out | birds, mothers, anything about to hatch |
| Moon | the month: eight moons from new to full round a full one | night animals, howling, space |
| Coral | staghorn coral, thick branches forking to blunt tips | reefs, sea slugs, octopuses |
| Bones | long bones crossed, a spine wound round them | dinosaurs, vultures, X-rays |
| Web | orb webs across a frame of twigs | spiders |
| Scallops | ribbed shells like a grotto's roof | crabs, shells, the sea bed |
| Tuft | tufts of bent grass, a few in flower | meadows, plains animals, small things in grass |
| Acorns | acorns in their cups, with oak leaves | woods, squirrels, autumn |
| Plumes | plumes with barbed vanes | birds |
| Cactus | round cacti, ribbed and spined | deserts, spiny animals |
| Jaws | two round jaws of teeth facing one another | anything with its mouth open |
| Molecule | a folded molecule, balls on sticks | chemistry, the inside of living cells |
| Caps | toadstools with their feet together | fungi, damp woods |
| Jellies | jellyfish drifting round on three levels | open water, drifting things |
| Firs | a wood of small firs in skirts | conifer woods, snow |
| Grove | round-headed trees, as a child draws them | broad-leaved woods, orchards |
| Posy | open flowers on short stalks | one flower or many, gardens |
| Band | horns, drums and bells pointing outward | music, noise, waves |
| Toolbox | hammers, spanners, saws and screwdrivers | tools, machines, making and mending |
| Reels | cotton reels, each one's thread going to the next | sewing, rope, thread, spirals |
| Flutter | butterflies going round on three tilted ways | meadows, flowers, insects |
| Marchers | ants in file on hoops of twig, some with a leaf | insects, forest floors |
| Clocks | six clock faces, no two agreeing | time, waiting, slow things |
| Atom | balls racing round a knot of balls on tilted hoops | physics, light, stars |
| Crockery | teapots, jugs and stacks of cups, feet together | kitchens, tea, anything poured |
| Boots | laced boots standing out every way | walkers, soldiers, camps |
| Castle | six small castles on one world, each with its flag | towns, towers, fairy tales |
| Fruitbowl | apples, pears, bananas and grapes | fruit, pots, things that get eaten |
| Allotment | carrots, turnips, leeks and radishes, pulled up | gardens, roots, vegetables |
| Chessmen | the whole rank of chessmen, back to back | games, sums, small wooden people |
| Anchors | anchors on their chains, let go every way | ships, wrecks, knots, deep water |
| Crabs | crabs with their claws up | shores, reefs, the sea bed |
| Rockets | rockets of the old kind, leaving | bangs, bases, stars |
| Traffic | toy cars, lorries and buses on three ring roads | roads, towns, machines |
| Satellites | satellites going round a small striped world | dishes, telescopes, orbits |
| Carousel | a fairground carousel of horses, two rows going round | fairs, toys, wheels |
| Hats | bowlers, top hats, sun hats, a witch's and a crown | crowds, shows, things worn |
| Books | books fallen open, and piles of shut ones | libraries, measuring, anything written down |
| Gramophones | gramophones, horns out, a record on each | sound, sirens, speeches |
| Luggage | suitcases, trunks and a hat box in the air | journeys, moving house, lost things |
| Bells | bells with their clappers flying | churches, races, thresholds |
| Peaks | a small world all mountains | hills, passes, quarries, volcanoes |
| Viaducts | three viaducts going right round, arch after arch | bridges, borders, tunnels |
| Bakes | loaves, plaits, buns, pretzels and long sticks | kitchens, ovens, meals |
| Sheaves | corn in sheaves, ears out | farms, harvest, gardens |
| Cattle | cows standing out all over | farmyards, plains, beasts of burden |
| Signposts | signposts, no two agreed about the way | roads, crossings, the lost |
| Chairs | kitchen chairs, ladder backs and stools | rooms, audiences, houses that move |
| Cats | cats sitting up, walking, and one asleep | cats, houses, anything curious |
| Dice | dice in the air, no two showing the same | chance, games, sums |
| Post | letters shut and open, parcels, a pillar box now and then | messages, offices, copying |
| Hands | hands: open, pointing, waving, a thumb up | people, helping, holding on |
| Telephones | telephones with dials, some off the hook | calls, hearing, waiting |
| Shears | scissors, blades out | hair, hedges, cloth, cutting |
| Flasks | a chemist's flasks and tubes, some bubbling over | chemistry, kitchens, bright ideas |
| Cakes | tiered cakes, slices and little ones in paper | parties, sharing, layers |
| Ducks | ducks and their ducklings | ponds, baths, parks |
| Hearts | plump hearts, some with an arrow through | love, blood, valentines |
| Padlocks | padlocks sprung and shut, some with a key or a dial | safes, gates, lock and key |
| Candles | candles alight in their saucers | night, birthdays, mirrors |
| Owlery | owls on posts, all looking out | night woods, burrows, anything hunting in the dark |
| Pod | small whales going round, blowing | whales, dolphins, ice, long calls |
| Tortoises | tortoises all over a small world | slow things, islands, very old age |
| Frogchorus | frogs on their leaves with their throats full | ponds, rain, bromeliads |
| Huddle | penguins, some with a chick on their feet | ice, sea birds, keeping warm |
| Fountains | three-basin fountains playing outward | plumbing, geysers, taps, squares |
| Waterlilies | water lilies open on their pads | ponds, reeds, waders |
| Sunheads | sunflowers, faces out | flowers, seeds, summer |
| Mills | windmills, their sails at every angle | flat country, corn, wind |
| Showers | small clouds raining | weather, tents, umbrellas |
| Beehives | straw hives with their bees out | honey, wax, orchards |
| Hedgehogs | hedgehogs, noses down | spines, burrows, gardens at night |
| Elephants | elephants, some with trunks up | savannas, herds, remembering |
| Seahorses | seahorses with their tails curled | reefs, sea grass |
| Snailrace | snails, all in the lead | shells, slowness, wet gardens |
| Birdhouses | bird boxes on poles, a bird at each | nests, gardens, small birds |
| Fiveroofs | pagodas of five roofs | temples, gardens, festivals |
| Paperlamps | paper lamps on poles, round and long | night markets, lantern nights |
| Drums | drums, their sticks lying ready | bands, boat races, anything with a beat |
| Barrels | barrels on end, one or two that got away | cellars, breweries, ships |
| Baskets | baskets, something in every one | markets, picnics, harvest |
| Marquees | show tents, a pennant on each | circuses, camps, fairs |
| Palms | palm trees with a few coconuts | islands, beaches, oases |
| Snowpeople | snowmen in somebody's hat | snow with people in it |
| Camels | camels with a load on | deserts, long roads |
| Horses | horses out for a trot | racing, stables, coaches |
| Pumpkins | pumpkins, some with a face | October, vegetable gardens |
| Crowns | crowns, plain and arched | kings, tops of things |
| Lightkeepers | lighthouses and the keeper's house | rocks, fog, storms at sea |
| Campfires | campfires, a pot over some of them | camps, watches kept at night |
| Pianos | grand pianos, lids up | concerts, practising |
| Pennyfarthings | penny-farthings | bicycles, one big wheel |
| Saucers | a cow in the air and the saucers that came for her | cows, visitors, fields at night |
| Wagontrain | covered wagons round a camp fire | trails, camps, oxen |
| Lightship | a lighthouse, its two beams and ships going round | ships, harbours, wrecks |
| Dragons | a castle with dragons round it | serpents, castles, dragon things |
| Picnic | a cake, and two lines of ants | ants, cakes, small things |
| Penguinmarch | an igloo and penguins walking round it | penguins, ice |
| Oakchase | an oak and the squirrels chasing round it | squirrels, acorns, nuts |
| Bigparade | elephants going round a circus tent | elephants, circuses |
| Trawler | a trawler with its net up, and every gull there is | nets, harbours, gulls |
| Turtlereef | a coral head, its small fish and turtles | reefs, turtles |
| Sheepdog | a pen, a flock and one dog | sheep, dogs |
| Marchingband | a band walking round its bandstand | bands, drums, music |
| Goldfishbowl | a goldfish in a bowl and six cats | cats, bowls |
| Cheeseboard | a cheese with holes in it, and mice | mice, cheese, larders |
| Haunted | a house and its ghosts | ghosts, empty places |
| Whalewatch | an iceberg and the whales round it | whales, ice |
| Phagehunt | a bacterium and a great many phages | bacteria, viruses, medicine |
| Spacewalk | a space station with everybody outside | space, telescopes, weightless things |
| Belfry | a bell and the bats it wakes | bells, churches, towers, bats |
| Minehead | a seam of crystal and the mine tubs going round it | mines, crystals, salt |
| Waltz | a grand piano and the last dance | music, dancing, parties |
| Pearldive | a giant clam, its pearl and the submarines | shells, reefs, submarines |
| Pterosaurs | a volcano and the pterosaurs who live on it | lava, craters, old bones |
| Sauropods | one tall tree and everybody who can reach it | ferns, long necks, old bones |
| Cauldron | something on the boil, and nine cats | cooking, toads, ravens, spells |
| Rushhour | a statue on a roundabout, and the traffic | streets, cars, towns |
| Eights | an island with the eights rowing round it | rivers, lakes, boats |
| Toadstool | a house in a toadstool, and snails | fungi, snails, gardens |
| Scarecrow | a scarecrow, and the crows it doesn't bother | fields, corn, crows |
| Smallworld | a very small world with rings, a rose and rockets | stars, comets, planets |
| Bathtime | a bath with too many bubbles, and the ducks | bubbles, soap, ponds, sponges |
| Fairwheel | the big wheel, everybody in it, and the queue | fairs, piers, queues |
| Hamsterwheel | a hamster, at five past three in the morning | mice, squirrels, small busy animals |
| Paddlesteamer | a paddle steamer and the ducks who race it | rivers, boats, steam |
| Spinningwheel | a spinning wheel, and a cat who is helping | wool, silk, thread, spiders |
| Logrollers | two men on one log, and the log is winning | timber, rivers, otters |
| Unicycle | a bear on one wheel on one wire, and eight sea lions | balancing, bears, seals |
| Schoolglobe | the globe off the top of the cupboard, turning | worlds, maps, school |
| Teacups | a teapot, and the ride nobody should go on after lunch | tea, cups, cakes |
| Carpets | a palace at rush hour, for those who have carpets | palaces, deserts, gliders |
| Piedpiper | a man with a tune, and everyone it is meant for | pipes, tunes, organs |
| Krakenship | a ship, and what has hold of it | octopuses, squid, wrecks |
| Wolfpack | the one who sings, and those who run | wolves, foxes, snow |
| Henhouse | a house on legs, ten hens and a fox | hens, eggs, foxes |
| Icecreamvan | a van playing a tune, and everybody running | streets, beaches, school |
| Countingsheep | a bed, and the sheep going over it | sleep, nights, wool |
| Snowglobe | a house in a snow globe, just shaken | snow, glass, winter |
| Dodgems | the dodgems, going both ways | collisions, fairs, sparks |
| Roundtable | ten knights at a round table, six riding round it | castles, kings, tables |
| Stormcloud | a storm cloud over one person, umbrellas for the rest | rain, dripping, weather |
| Pillarbox | a pillar box and its pigeons | letters, messages, doves |
| Moonbase | a base on the moon, a rocket, the cars going round | the moon, rockets, space |
| Treehouse | a tree house, and bicycles below | woods, trees, children |
| Oilrig | an oil rig, its ships and helicopters | pipes, the sea floor, drilling |
| Hippopool | a hippopotamus in its pool, with crocodiles | rivers, mud, pools |
| Wishingwell | a wishing well winding up its bucket, and frogs | water, roots, frogs |
| Grindstone | a knife grinder at the wheel | claws, thorns, blades |
| Catherinewheel | a catherine wheel, and children with sparklers | fire, sparks, flames |
| Tractor | a tractor ploughing, and the gulls behind it | fields, worms, burrows |
| Sandcastle | a sandcastle, and the crabs who are looking it over | beaches, sand, tides |
| Igloo | an igloo with somebody in it, and bears going round | ice, snow, caves |
| Treasurechest | a treasure chest an octopus has moved into | wrecks, treasure, the sea floor |
| Cuckooclock | a cuckoo clock at four, with everybody out | clocks, time, clockwork |
| Washingline | a washing line on a good drying day | washing, cloth, wind |
| Stonecircle | standing stones on the longest day, and the procession | stones, columns, old places |
| Birdbath | a birdbath, one at a time please | birds, nests, gardens |
| Beetleball | the biggest dung ball anybody has seen, and the others | beetles, insects |
| Anthill | an anthill, and the leaves coming home | ants, burrows, colonies |
| Microscope | a microscope, and what was under it | one-celled things, spores, glass |
| Heartbeat | a heart at work, and the blood going round | blood, organs, the body |
| Waterhole | a waterhole at five o'clock, when nobody eats anybody | dry country, grass, herds |
| Weddingcake | a wedding cake, and the mice who have found it | cakes, parties, kitchens |
| Flowerpot | a sunflower in a pot, and the gnomes who look after it | flowers, seeds, gardens |
| Flytrap | a Venus flytrap in a pot, counting to two | insect eaters, flies, bogs, greenhouses |
| Dandelionclock | a dandelion clock, and who is going with the seeds | seeds, the wind, meadows, flying |
| Divingbell | a diving bell with two people in it, and divers | the sea floor, wrecks, going down |
| Beaverlodge | a beaver lodge, and the logs still coming | rivers, wood, building, rodents |
| Batroost | a cave roof full of bats, and the ones who are up | caves, bats, the dark |
| Chrysalis | a butterfly getting out of its chrysalis, and the next eight | caterpillars, moths, changing |
| Bonsai | a bonsai and its gardeners | trees, trimming, patience |
| Anvil | a smith at the anvil, and a queue of horses | iron, horses, heat, making |
| Potterswheel | a vase on the wheel, and all the pots before it | clay, turning, jugs |
| Sewingmachine | a sewing machine and one endless hem | cloth, thread, tailors |
| Puppetshow | a puppet booth, a crocodile and the front two rows | theatres, children, seasides, pretending |
| Volcano | a volcano, and people who came to look | lava, craters, islands, holidays |
| Helterskelter | a helter-skelter, and the queue for a mat | spirals, shells, fairs, towers |
| Typewriter | a typewriter half way down the page, and the post flying | letters, stories, paper, offices |
| Rockinghorse | a rocking horse with a rider, and eleven small ones | horses, nurseries, toys |
| Jackinthebox | a jack-in-the-box, out, and everybody jumping | springs, surprises, things that burst open |
| Sphinx | a sphinx, three pyramids and a camel train | deserts, dunes, ruins, cats |
| Peacock | a peacock with his tail up, and hens walking past | feathers, birds, fans, showing off |
| Mousetrap | a mousetrap, and mice carrying off the cheese | mice, traps, barns, kitchens |
| Countdown | a rocket on its pad with the count at three | space, moons, launches, planets |
| Bandstand | a bandstand with the band in, and couples waltzing | music, parks, songs, dancing |
| Stargazers | an observatory with its telescope out, and the queue | stars, night, eyes, lenses |
| Trampoline | five people on one trampoline, and a queue with a dog in it | jumping, frogs, nets, springs |
| Seesaw | an elephant on a seesaw, and every mouse there is | balance, elephants, weight |
| Dinohall | a long-necked skeleton in a museum, and a school trip | dinosaurs, fossils, bones |
| Eggtooth | a dinosaur half out of its egg, and the family come to look | eggs, nests, hatching, dinosaurs |
| Storybook | a pop-up book with a castle in it, and everybody who lives there | fairy tales, castles, wolves, goats |
| Birdcage | a birdcage with its door open, and one who likes it in there | birds, parrots, letting go |
| Safarijeep | a safari jeep, everybody looking the wrong way | big animals of the plains, cameras |
| Greenhouse | a greenhouse full of pots, and its gardeners | flowers, leaves, orchids, rain |
| Anatomy | a skeleton on a stand, waving, and a class taking notes | the inside of a body, bones, doctors |
| Teslacoil | a coil throwing sparks, and hair standing on end | electricity, magnets, atoms, lightning |
| Tophat | a top hat with a rabbit in it, and cards in the air | tricks, impossible things, hats, rabbits |
| Ark | an ark, and two of everything on the way up | animals, rain, boats, pairs |
| Lobstercatch | a lobster pot, and a discussion about getting out | claws, the sea floor, harbours |
| Boiledegg | a boiled egg, and the toast soldiers coming | breakfast, kitchens, eggs, tea |
| Snakecharmer | a cobra coming up out of its basket, and the one tune | snakes, eels, long thin things, baskets |
| Swordinstone | a sword in a stone, and a queue of knights | legends, kings, things nobody can shift |
| Lightbulb | a light bulb being changed, by nineteen people and some moths | light, ideas, moths, glass |
| Submarine | a submarine with its periscope up, fish, divers and ducks | the deep sea, fish, whales |
| Ropebridge | a rope bridge between two cliffs, and crocodiles underneath | crossings, heights, vines, ropes |
| Knittingball | a ball of wool with a scarf begun, and the cats who found it | wool, thread, sheep, cats |
| Magnifier | a beetle under a magnifying glass, and what is queueing | insects, spiders, small things |
| Puzzlecube | a puzzle cube half way through a turn, and everybody at it | puzzles, squares, folding, sums |
| Winepress | a vat of grapes with six people treading them | fruit, vines, barrels, harvests |
| Golfgreen | the eighteenth green, and a ball that stopped | golf, balls, holes, lawns |
| Shipinabottle | a ship in a bottle, and people asking how | the sea, sailors, glass, storms |
| Mountaintop | a mountain with thirteen people roped up it, and goats | mountains, goats, cold, high places |
| Easel | a picture on an easel, and a painter who is not happy with it | painting, colours, pictures, drawing |
| Bigbrolly | an umbrella with nine people and dogs under it, and ducks who do not mind | rain, umbrellas, weather, shelter |
| Octopus | an octopus juggling, with four arms to spare | octopuses, squid, arms, balance |
| Teapot | a teapot pouring, with a dormouse under the lid | tea, cups, kitchens, dormice, steam |
| Cello | a cello with its bow across it, and everybody it plays with | music, strings, sound, notes |
| Honeybear | a bear with its paw in the honey, and the bees on their way | bears, bees, honey, sweet things |
| Bellowscamera | a camera on three legs, the man under the cloth, and people holding still | photographs, eyes, looking, families |
| Weighingscales | a pair of scales, on which the mouse is heavier | weighing, balance, choosing, justice |
| Hourglass | an hourglass with people digging in both ends | time, sand, waiting, deserts |
| Robot | a tin robot with a key in its back, and thirteen small ones | machines, toys, clockwork, factories |
| Hermitcrab | a hermit crab in a good shell, and a queue for it by size | crabs, shells, houses, moving in |
| Magnet | a magnet, and the whole of the kitchen drawer | forces, metal, things that stick or pull |
| Gumball | a gumball machine and a queue of children | sweets, balls, chance |
| Toaster | a toaster, breakfast walking round it | bread, heat, kitchens, things that pop up |
| Kangaroo | a kangaroo with a joey, and the mob hopping round | Australia, pockets, jumping, mothers |
| Frogking | a frog who is king, his court on lily pads | frogs, ponds, fairy tales |
| Longship | a longship under sail, dolphins round it | the sea, raids, oars, the north |
| Lionrock | a lion on a rock, his pride walking round it | lions, dry grass, kings |
| Shoehouse | a boot with a family in it | nursery rhymes, shoes, crowded homes |
| Accordion | an accordion, and couples dancing | music, folds, things that breathe |
| Wheelbarrow | a barrow full of pumpkins, and the gardeners | harvest, gardens, seeds |
| Circuscannon | a circus cannon with somebody in it, and clowns | things thrown or fired, circuses, seeds that burst |
| Tuba | a tuba, and a band of mice | brass, bands, big low sounds |
| Boxingring | a boxing ring, two boxers and the crowd | fights, rivals, horns and claws |
| Rubberduck | one very big rubber duck and a great many small ones | baths, ponds, floats, toys |
| Gorillatower | a gorilla up a tower, and aeroplanes | apes, towers, cities, anything too big |
| Burger | a burger with everything in it, and chips | food, layers, kitchens |
| Digger | a digger at the edge of its hole, and the gang | holes, roads, mud, builders |
| Nightbus | a bus with two floors, everybody on it asleep | streets, queues, going home |
| Drumkit | a drum kit, somebody at it, and the front row | noise, bands, beats |
| Anglerfish | an anglerfish, its light, and everybody going to look | the deep, traps, teeth, lamps |
| Hydrant | a fire hydrant and every dog in the street | dogs, water, streets |
| Armchair | an armchair, the cat asleep in it, and the mice | cats, mice, rooms, sleep |
| Pram | a pram, somebody awake in it, and the toys | babies, nests, seeds, toys |
| Rollerskate | one roller skate with wings, and skaters | wheels, speed, ice, feet |
| Skullgarden | a skull with flowers growing out of it | bones, caves, old things, pirates |
| Television | a television with the match on inside it | screens, rooms, crowds, noise |
| Genie | a genie out of its lamp with its arms folded | treasure, deserts, smoke, magic |
| Armour | a suit of armour with nobody in it | castles, shells, beetles, metal |
| Sidecar | a motorbike and a dog in the sidecar | roads, dogs, journeys, wheels |
| Popcorncart | a popcorn cart, popping | seeds, fairs, bursting things, crowds |
| Nutcracker | a wooden soldier who cracks nuts | nuts, teeth, winter, wood |
| Fireengine | a fire engine with its ladder up | fire, ladders, cats, streets |
| Swanboat | a swan boat with two people in it | lakes, birds, hearts, pairs |
| Sundae | an ice cream sundae with two spoons | fruit, sweet things, cold places |
| Longneck | a giraffe with birds round her head | grassland, leaves, tall things |
| Rhino | a rhinoceros and the people it has surprised | grassland, horns, mud, herds |
| Clawmachine | a claw machine that has nearly got him | claws, toys, machines, catching |
| Tugboat | a tug, its smoke and the gulls that go with it | harbours, ships, the sea, pulling |
| Cementmixer | a cement mixer and the people waiting for it | building, roads, mud, turning |
| Kennel | a dog asleep on the wrong part of his kennel | dogs, gardens, bones, naps |
| Onemanband | a one-man band and everybody dancing | music, streets, drums, crowds |
| Conjuror | a rabbit coming out of a hat, with the cards still in the air | magic, rabbits, tricks, hats |
| Walrus | a walrus on the ice, with his neighbours | ice, seals, the far north, whiskers |
| Ostrich | an ostrich with its head in the sand | deserts, big birds, eggs, hiding |
| Moonlander | a moon lander with its ladder down | space, craters, dust, far away |
| Jukebox | a jukebox and two people who like this one | music, dancing, cafes, records |
| Grandpiano | a grand piano, its player and her pages | concerts, music, keys, ballrooms |
| Racingcar | a racing car and the crowd round the track | speed, engines, roads, winning |
| Stagecoach | a stagecoach, its horses and everybody aboard | horses, deserts, journeys, inns |
| Crocbird | a crocodile with her mouth open, and the bird that does her teeth | rivers, teeth, reeds, scales, dentists |
| Winchman | a helicopter coming down for one person on a ladder | rescues, mountains, air, seeds that spin |
| Phonebox | a telephone box that is ringing, and the queue | messages, cities, waiting, voices |
| Bumblebee | a bumblebee over a ring of flowers and hives | flowers, honey, summer, fur |
| Tramcar | a tram with people upstairs, going to the end and back | cities, rails, streets, journeys |
| Fourposter | a four-poster bed with three asleep in it, and the sheep | night, dreams, curtains, palaces |
| Mammoth | a mammoth in his winter coat, with the hunters keeping back | ice, tusks, hair, the old north |
| Paintedwagon | a painted caravan with the kettle on | roads, fairs, woods, going away |
| Trebuchet | a trebuchet, just letting go | castles, sieges, throwing, weights |
| Triceratops | a horned dinosaur among her ferns | ferns, horns, shields, very long ago |
| Chameleon | a chameleon on a branch, with one fly to go | colour, forests, eyes, spirals |
| Barberschair | somebody half way through a haircut | hair, scissors, mirrors, hedges |
| Brassdiver | a diver in a brass helmet, and the fish who have come to look | deep water, wells, wrecks, drains |
| Bagpiper | a piper in his kilt, among the sheep and thistles | hills, wind, wool, noise |
| Steamroller | a steamroller doing the road to the coast | roads, works, anything flat or heavy |
| Falseteeth | a set of clockwork teeth that has got out of the glass | faces, bites, mouths |
| Stegosaurus | a stegosaurus, her young, and the ferns | old plants, deserts, very long times |
| Mermaidrock | a mermaid on her rock with a comb and a mirror | seas, shores, pools, mirrors |
| Harpist | somebody playing a harp to rows of chairs and one cat | music, strings, still evenings |
| Piggybank | a piggy bank with a coin half way in | money, savings, jars, secrets |
| Gondolier | a gondola with two in it and one who sings | canals, courting, cities, masks |
| Campervan | a camper van with its roof up, and the tents | holidays, deserts, roads, woods |
| Barrelorgan | a barrel organ, a man to turn it, and a monkey | streets, dancing, tricks, clockwork |
| Shoptill | an old shop till with the drawer open, and the shoppers | shops, sums, queues, keys |
| Pirate | a pirate with a wooden leg, among the chests and palms | seas, beaches, birds, anything buried |
| Ballelephant | an elephant on a ball with a parasol, and the clowns | tricks, balance, circuses, big things made light |
| Whitebear | a white bear and two cubs on the last big floe | ice, snow, cold seas, last ones left |
| Nestingdolls | a nesting doll with her top half lifted off, and the rest in a ring | things inside things, families, seeds, layers |
| Gnome | a garden gnome fishing from a toadstool | gardens, moss, cabbages, small ponds |
| Mummycase | a mummy on the way out of the case, among the cats and jars | deserts, very old things, bandages, tombs |
| Highstriker | a try-your-strength machine and a man with the mallet | fairs, hammers, weights, near misses |
| Snailhouse | a snail with a house on its shell and the washing out | shells, burrows, homes, slow things |
| Wrestlers | two heavy wrestlers under a hanging roof, and the crowd | fights, grips, horns, very large friends |
| Washer | a washing machine with everything coming out, and a cat on top | washing, water, stripes, odd socks |
| Tuktuk | a three-wheeled taxi with everybody in it and a goat on the roof | streets, crowds, crossings, hot places |
| Hummingtop | a humming top going round among the other toys | spinning, circles, toys, balance |
| Henlegs | a hut on hen's legs with a ladder down, and skulls on posts | woods, eggs, tales, things that walk |
| Liontamer | a lion sitting on a drum, and a tamer with a chair | cats, circuses, teeth, bravery |
| Knifewheel | a knife thrower, and somebody spread out on the wheel | needles, spines, darts, near misses |
| Beekeeper | a beekeeper with a frame of honey, a hive, and the bees | flowers, honey, swarms, gardens |
| Milkmaid | a cow being milked by somebody on a stool | meadows, farms, calves, early mornings |
| Yeti | a yeti with a mug, waving, and the climbers | snow, mountains, shaggy things, deep cold |
| Dirigible | an airship over a small town, with biplanes going round | open air, seeds that fly, birds of prey |
| Samovar | a samovar with its teapot on top, and the glasses going round | kitchens, water, pots, long talks |
| Vampire | a vampire getting up, and the bats | bats, night, owls, old silk |
| Griffin | a griffin on her nest with her wings up | nests, claws, two animals in one |
| Minotaur | a minotaur with an axe in a small maze | mazes, horns, stripes, being lost |
| Mowing | somebody mowing a round lawn, and the neighbours | grass, sweeping, neat rows, Sundays |
| Upholder | somebody on one knee holding the world up, and the turtle and the sun going round | weights, worlds, duty, things that must not be dropped |
| Pegasus | a winged horse going up off a cloud, and small temples | horses, feathers, open air, old stories |
| Halfhorse | a centaur with his bow drawn, and the targets | deep woods, arrows, two animals in one |
| Motorcycle | a motorcycle and its rider, and the road round them with its diners | roads, engines, wheels, long distances |
| Chopper | a helicopter with its rotor turning, over the traffic | roofs, cities, rescues, seeds that spin |
| Motley | a jester on a drum, juggling, with the cards and the bells | courts, jokes, bells, games |
| Bestseat | a throne with a cat on it, and the king on the step | palaces, cats, crowns, the wrong chair |
| Stingtail | a scorpion with her tail up, and the tents and the palms | deserts, claws, stings, armour |
| Stonehead | a great stone head being walked along on ropes | stones, statues, islands, many people pulling |
| Guitarist | a guitarist standing on the amplifiers, and everybody's hands in the air | strings, songs, noise, strings that nobody touches |
| Bigtelescope | a big telescope with somebody at the eyepiece, and the planets | stars, lenses, looking, clocks |
| Gargoyle | a gargoyle on its corner with its wings half open, and the roofs and bats | churches, bats, stone, bad weather |
| Hangingten | a surfer in front of the curl of a wave, and the beach | waves, beaches, balance, things that slide |
| Samurai | a samurai with his sword up because of a wasp, among gates and lanterns | blades, blossom, paper, ceremony |
| Sloth | a sloth on its back under a bough, and the forest floor below | canopies, vines, sleep, no hurry |
| Bearfishing | a bear in the river with a salmon in its mouth, and more on the way | bears, rivers, fish, camps |
| Bigmantis | a mantis with its arms folded, and the grasshoppers and butterflies | leaves, insects, stems, waiting |
| Weathervane | a cockerel turning on its pole over a roof, and all the weather there is | hens, roofs, villages, wind and rain |
| Bullfighter | a bull and somebody with a cloth, and the crowd's hands up | cattle, horns, crowds, rings |
| Cupid | a small person on a cloud with wings and a bow, and the people it was meant for | love, letters, weddings, near misses |
| Narwhals | three narwhals up through the ice, and who lives on it | ice, whales, snow, tusks |
| Hippopotamus | a hippopotamus with her mouth open and the birds doing her teeth | mud, teeth, reeds, ponds |
| Skijumper | a ski jumper past the end of the hill, and the judges | slopes, snow, leaps, mountains |
| Fortuneteller | a fortune teller at her table with the glass ball, the cards and the cat | magic, cats, candles, the future |
| Rodeo | a horse with its back legs in the air and somebody still on it, for now | horses, ropes, deserts, fences |
| Chinashop | a bull with a dinner service on its back, being careful | crockery, shops, kitchens, breakages |
| Balconyscene | a lady on a balcony, somebody underneath with a lute, and a ladder round the back | towers, windows, creepers, songs |
| Nodding | somebody in a rocking chair, and the scarf going twice round the floor | wool, sleep, front rooms, winter |
| Bootcaught | a man on a jetty with a boot on the end of his line, and all the fish watching | ponds, boots, hooks, lakes |
| Strongman | a strong man with a person sitting on each end of his weight | circuses, ants, lifting, showing off |
| Torchlady | a tall lady with a torch and a crown, and the ferries going round | islands, harbours, statues, lights |
| Totempole | a pole of a bear, a raven, a whale and a thunderbird, front and back | woods, faces, carvings, stacks |
| Pincushion | a porcupine at a birthday party with a balloon | spines, thorns, parties, sharp things |
| Yourmove | an old lady playing chess with Death, and winning | games, winter, bones, waiting |
| Tyreswing | an orangutan in a tyre on a rope, waving | branches, fruit, monkeys, fairs |
| Pancakeday | a cook with two pancakes in the air and nineteen on the plate | kitchens, stacks, round flat things |
| Castanets | a dancer with castanets and a skirt in five flounces | dances, frills, petals, heels |
| Midnightcoach | a pumpkin for a coach, a lizard to drive it, and a clock that is not helping | pumpkins, wheels, clocks, mice |
| Worldturtle | a turtle with four elephants on its back and the world on theirs | turtles, stars, islands, anything that carries |
| Pelicanpost | a pelican on a post with a cap, a bag and a beak full of letters | seabirds, harbours, letters |
| Shortarms | a tyrant trying to get into a jumper | fossils, claws, ferns, eggs |
| Allthewayround | a dog so long that it has met its own tail | dogs, rings, long things, tails |
| Pizzatoss | a cook throwing a very big pizza, and the oven | kitchens, round flat things, spinning |
| Finishedwithpeas | a baby in a high chair, with a spoon up and the bowl over | pods, bowls, nurseries, small round things |
| Donotlook | a head with snakes for hair, and those who looked | eyes, snakes, statues, mirrors |
| Savings | a dragon curled up on its gold with one eye open | gold, caves, crowns, treasure |
| Twoonasaw | a woodcutter and a bear on either end of a saw, and an owl who lives in the log | logs, forests, rings, bark |
| Inthewet | somebody singing on a lamp post with the umbrella held out | rain, streets, umbrellas, lamps |
| Nolanding | somebody having tea on a carpet that does not come down | carpets, clouds, sand, domes |
| Whichofus | a man on a stool and the one on his knee, and either might be talking | mouths, boxes, theatres, anything on a hinge |
| Probablysour | a fox reaching for the grapes, and that much short | vines, fruit, autumn, foxes |
| Otherside | something with a long neck in the water, behind the two who came to photograph it | lakes, long necks, humps, mist |
| Cloudynine | a bad temper sitting on a cloud with a thunderbolt in each hand | storms, clouds, mountains, rain |
| Goodboys | a dog with three heads at a gate, one of them with the ball | gates, teeth, threes, bones |
| Lovelyday | a piano on one last thread over somebody with the paper | keys, strings, ropes, streets |
| Nearlythere | a boulder nearly at the top of its hill | stones, hills, spirals, work |
| Afteryou | two people with swords, and the last biscuit | blades, spines, pairs, quarrels |
| Allofthem | a waiter with everybody's plates | plates, stacks, kitchens, anything balanced |
| Wheelitin | a wooden horse on wheels with somebody on the ladder under it | timber, gates, horses, hidden things |
| Onlyawasher | a very big tap that drips, and a man with a small spanner | water, pipes, buckets, drops |
| Behindtheears | an elephant in the bath, doing its own back | water, foam, trunks, big animals |
| Overitwent | a cow going over the moon, with a cat, a fiddle, a dish and a spoon | moons, nights, rhymes, leaping |
| Wrongside | somebody sawing off the branch they are sitting on | trees, timber, saws, woods |
| Halfwayin | a pair of boots sticking out of a chimney, and the reindeer | roofs, snow, chimneys, tight places |
| Bottomrow | a pyramid of acrobats, and the one at the bottom | stacks, circuses, towers, balance |
| Lookingatyou | a cat pushing a vase off a table | cats, pots, glass, anything near an edge |
| Thegeneral | a statue of a general on a horse, with a pigeon on his hat | stone, squares, towns, birds |
| Cannotreach | a tyrant lizard with an ice cream it can't reach | old bones, ferns, teeth, cold things |
| Donotdisturb | somebody asleep in a hammock between two palms | islands, nets, sleep, hanging things |
| Keepthemgoing | a man with six plates spinning, and trouble with two | discs, wheels, kitchens, thin stalks |
| Smallbucket | a high diver on the way down to a very small bucket | falls, towers, wells, deep places |
| Herturn | a queen playing croquet with a flamingo and a hedgehog | roses, spines, cards, gardens |
| Runcible | an owl and a cat in a boat, with honey and a small guitar | boats, the sea, cats, owls |
| Satonawall | an egg on a wall, and all of the horses | eggs, walls, bricks, anything cracked |
| Threeofus | a baker, a butcher and a candle maker in one tub | threes, tubs, kitchens, barrels |
| Besideher | a spider raising its hat to somebody on a tuffet | webs, legs, thread |
| Paddlefaster | a moose in a canoe, and the mouse who is paddling | rivers, antlers, firs, the north |
| Mindtheback | a man in a kilt with a very big pole on end | trunks, heather, tall things |
| Nohurrying | a fox on a penny-farthing, and the hounds | wheels, roads, foxes, races |
| Somebodysin | a snowball with skis, a dog and several people in it | snow, slopes, ice, round things |
| Headdown | an ostrich at full stretch, with a jockey | feathers, running, grass |
| Almosthamlet | an ape at a typewriter, nearly there | letters, paper, books, keys |
| Abitofftheside | a hedge being cut into a swan | hedges, gardens, leaves |
| Higherplease | a hippopotamus on a swing | swings, ropes, heavy things |
| Catinfront | a witch on a broom with the cat steering, over a roof | cats, bats, the moon, twigs, roofs |
| Nowtherace | a tortoise going through the tape, and the hare asleep | shells, slow things, races |
| Holdmyscarf | a biplane with somebody standing on the top wing | wings, wind, anything that flies |
| Thereistheboat | a whale with a rowing boat on its spout | the sea, fountains, boats, whales |
| Nearlyon | a camel, and somebody most of the way on to it | deserts, sand, ladders, humps |
| Anyonein | a white bear at the door of an igloo with a bottle | ice, snow, domes, doors |
| Mindyournose | somebody bent right back under a burning pole, and the band | low places, dancing, parrots, flames |
| Itisagiant | a thin knight on a thin horse, and a windmill | mills, blades, turning things, horses |
| Holdverystill | a man with a bow, and somebody with an apple on her head | trees, fruit, bows, thorns |
| Threeofthem | a troll under his bridge, and three goats going over it | bridges, goats, horns, streams |
| Wheresthelastone | a centipede doing up its boots, and one of them missing | legs, feet, things that crawl |
| Halfway | a sheep half way through being shorn | wool, fur, hair, coats |
| Doingthehall | a cat in a crown riding the vacuum cleaner | cats, machines, floors, things that go round |
| Andbreathe | a flamingo taking the exercise class | balance, long legs, long necks, stillness |
| Handsfull | an octopus doing the washing up | arms, bubbles, kitchens, the sea bed |
| Goodspot | somebody fishing for stars off the end of the moon | the moon, stars, night, hooks |
| Nineofthem | a princess on nine mattresses, and the pea | seeds, layers, sleep, crowns |
| Theysaidwhen | a pig that has got wings, over the farm | wings, pigs, feathers, flight |
| Notthatone | a mole, a lawn, and a man with a mallet looking the other way | burrows, grass, soil, digging |
| Bessiewentfirst | somebody under a parachute with a cow | falling, floating, canopies |
| Signhere | a stork over the roofs with a delivery | nests, eggs, bills, roofs |
| Overdue | somebody bringing all of the books back at once | books, stacks, anything overdue |
| Coldfeet | a ghost with a candle, a hot water bottle and rabbit slippers | cold places, night, old houses, sheets |
| Nearlydone | a dragon doing marshmallows for two knights | fire, smoke, scales, red things |
| Shutthatdoor | a white bear in the refrigerator, eating | bears, food, doors, cupboards |
| Meetinthemiddle | somebody and a dog on either end of one piece of spaghetti | dogs, dinners, pairs |
| Onetoomany | a balloon seller who has sold too few, on his way up | balloons, strings, flight, fairs |
| Thismaysting | a lion with a thorn in its paw, and a mouse with the pliers | lions, mice, thorns, spines |
| Andpointe | a rhinoceros in a skirt, up on one toe | dancing, frills, petals |
| Homedelivery | a tortoise with a sofa on its back and two people still on that | tortoises, shells, furniture |
| Secondverse | a seal at a row of horns | seals, horns, noise, tunes |
| Allthecreases | an elephant being ironed, as far as the ear | elephants, folds, bark, cloth |
| Goodboy | a postman up a lamp post, and the dog with his shoe | dogs, letters, streets, posts |
| Otherwayround | a parrot on a barrel with a pirate on its shoulder | birds, ships, feathers, treasure |
| Onesmallstep | somebody with a flag on the moon, and whose lettuces those were | holes, moons, fields, far places |
| Dontwakehim | somebody asleep at the very end of a plank, and the fire brigade | sleep, roofs, night, heights |
| Rowsixtytwo | a giraffe with a scarf on, and the end of it still being knitted | long necks, tall trees, coils, wool |
| Shelovesme | a gorilla with a daisy, and most of the petals on the floor | flowers, petals, friends |
| Theymatch | a crocodile in a hat, with a handbag that looks out of itself | scales, hats, waiting, swamps |
| Onlyahat | a goat with most of the washing inside it | thistles, clothes, hats, appetites |
| Bringitback | a dinosaur who has fetched the wrong stick | branches, logs, ferns, very old things |
| Orderinthecourt | a judge whose wig is a sheep, and is asleep | arguments, wool, cards, waiting |
| Andtheyreoff | a snail at the races, with a jockey up | races, shells, spirals, slow things |
| Lastoneleft | an elephant on the last chair, and everybody who is out | music, dancing, seats |
| Holdthedoor | a moose in a revolving door | doors, gates, bridges, things that turn |
| Visitinghours | a giraffe in a hospital bed with its neck in plaster | long necks, beds, being poorly, waiting |
| Bigwednesday | a lion under the dryer with his mane in rollers | manes, wool, water, vanity |
| Anythingtodeclare | a kangaroo at the customs desk, and what looks out of her pouch | journeys, bags, bridges, borders |
| Eyesopenplease | a hippopotamus having her photograph taken in a booth | faces, portraits, big things in small rooms |
| Thatsafoul | a mole who has come up through a snooker table | games, lawns, digging, holes |
| Pagefour | a horse on a bench with the paper | horses, benches, mornings, fences |
| Allofyou | a duck who sees everybody across the road | roads, birds, families, traffic |
| Onlylooking | a cat in a diving mask at the goldfish bowl | fish, water, glass, patience |
| Fromthetop | an octopus conducting, and the band | music, pianos, dances, many arms |
| Justtheone | a gull with somebody's chips, and the somebody | birds, meals, benches, thieves |
| Inthirtyminutes | a hen on a scooter with a delivery, some of it on the road | hens, wheels, speed, errands |
| Roomforonemore | a very large dog in a lift, and everybody else | lifts, buses, crowds, large friends |
| Mindthetusks | a walrus in the barber's chair, in lather up to the eyes | soap, whiskers, mirrors, cold water |
| Dontletgo | a pig on water skis behind a boat a good deal smaller than he is | water, speed, splashes, waves |
| Parksanywhere | a gorilla in a very small car | roads, traffic, wheels, apes |
| Lowerthanthat | a bullfrog playing the double bass on a lily leaf | music, ponds, frogs, evenings |
| Andopenwide | a flytrap with five mouths, being fed with a very long spoon | plants, pots, flies, gardens |
| Androundthechest | a python at the tailor's, and everybody on the tape | coils, cloth, climbers, long things |
| Onlyaminute | a tortoise with a parking ticket and a clamp on one foot | slow things, shells, streets, waiting |
| Notthroughthedoor | a cow being got in at the window upstairs | houses, heights, ropes, lifting |
| Hemeanttodothat | a moose in goal, with the ball on his antlers | games, pitches, nets, antlers |
| Onemorerow | a sheep in an armchair, knitting herself | wool, warmth, thread, winter |
| Mindyourback | a leopard having her spots done by monkeys | paint, patterns, ladders, spots |
| Itcanwait | a cockerel who has slept in, and the sun, which has not | mornings, beds, birds, clocks |
| Everybodyacross | a zebra lying down for a crossing, and everybody going over | roads, stripes, queues, crossing over |
| Itsabottletop | a badger with a metal detector, who has walked past a dinosaur | digging, fossils, treasure, holes |
| Notanotherstep | a donkey who has sat down, and everybody who would like it to get up | loads, hills, being stubborn, ropes |
| Itisawoodenone | a captain asleep, and a woodpecker at his leg | wood, beaks, pirates, sleep |
| Itsaysdrycleanonly | a polar bear with his coat out on the line, waiting for it to dry | ice, bears, washing, the cold |
| Allthetens | an armadillo on his way to the pins | games, rolling, balls, knocking things down |
| Youmissedabit | an anteater being used to do the carpet | noses, dust, ants, housework |
| Nowopen | a crab in a top hat, with a ribbon to cut | claws, shells, beaches, occasions |
| Neutralexpression | a llama in a photograph booth, as much of it as goes in | faces, portraits, mirrors, long necks |
| Anyminutenow | a sloth in the starting blocks, and a starter who has nodded off | races, waiting, sleep, slow things |
| Movealongplease | a koala on the underground, round the pole | trains, holding on, crowds, trees |
| Itsuitsyou | a skunk at the scent counter, trying them all | flowers, scent, shops, dressing up |
| Itfits | a tiger in the cardboard box, and its very good bed | cats, boxes, tight places, stripes |
| Andtheotherseven | an octopus being measured for a suit | arms, sleeves, cloth, many legs |
| Betterorworse | an owl at the optician's, with a mouse going along the third line | eyes, owls, reading, looking hard |
| Halfanhourround | a swan out in a boat the shape of a gentleman | lakes, boats, long necks, hire by the hour |
| Isthistheone | a magpie in a nest of silver, still looking | nests, treasure, spoons, things kept |
| Itisnotintherules | a swordfish at the fencing club | fish, swords, contests, rules |
| Itkeepstherainoff | somebody using a jellyfish for an umbrella | rain, umbrellas, jellyfish, shelter |
| Foramortgage | a goose on a golden egg, and the bank with a chair | eggs, geese, gold, sitting still |
| Onewilldoit | a frog in a crown, and a princess with a cloth to her mouth | frogs, crowns, ponds, queues |
| Nobodybreatheout | a whale in a sardine tin, and five sardines being good about it | whales, tins, fish, no room |
| Onceroundtheblock | a dog in a flat cap taking six people for their walk | dogs, streets, lamp-posts, being pulled along |
| Itisanutroast | a turkey who has done the dinner himself | kitchens, nuts, birds, being asked to supper |
| Allthebettertohear | a wolf in somebody else's bed, in her cap and her spectacles | beds, woods, wolves, what big teeth |
| Itisgreener | a cow up a ladder, seeing for herself | cows, walls, ladders, grass |
| Itsaysitonthemenu | a toad in the hole, with a napkin on | toads, puddings, dinners, being mistaken |
| Ithadoneowner | a goat who has had most of a car | goats, motors, chewing, careful owners |
| Pleasedonotgetup | an otter who is the table, and four to supper | otters, rivers, tables, keeping still |
| Twolefttofind | a panda on a bouncing ball with a face on it | pandas, bamboo, balls, bouncing |
| Itusedtobecolder | a mammoth with a foot in each bowl of ice, and the fan on | elephants, heat, ice, summer |
| Bendyourknees | a yeti on skis, doing as he was told | snow, slopes, skis, trees in the way |
| Anyprizefromthetop | a unicorn at the hoopla, with five on and one coming | rings, horses, fairs, prizes |
| Whoturnsthemoff | a stag with the lights still up in his antlers | deer, lights, winter, January |
| Couldyougetthat | a tyrannosaur at the door, who cannot reach the bell | doors, bells, bones, short arms |
| Sixgoesforapenny | a ram who has rung the bell with his head | sheep, fairs, hammers, winning |
| Onlyalittlescratch | a hedgehog on his front having the needles | needles, clinics, patients, hedgehogs |
| Thecoral | a lobster having his nails done | lobsters, claws, polish, afternoons off |
| Itwaspeckish | a beaver playing what is left of the piano | beavers, wood, concerts, teeth |
| Kickfromthehip | a shark in armbands, learning to swim | sharks, pools, lessons, bravery |
| Oneofthegirls | a fox in a hen costume, sitting on a nest box | foxes, hens, disguises, counting |
| Buzzhesaid | a bear dressed as a bee, at the door of a hive | bears, bees, honey, being let in |
| Oneatatime | a spider on eight roller skates | spiders, legs, wheels, first goes |
| Twicealongthetop | a walrus brushing his tusks | walruses, teeth, ice, mornings |
| Cucumberslices | a pig in a mud bath with a turban on | pigs, mud, spas, treats |
| Mindthestep | a tortoise at his own front door in a dressing gown | tortoises, shells, homes, callers |
| Leaveitwithme | a rhinoceros holding everybody's hats and coats | rhinos, horns, cloakrooms, evenings out |
| Itfoldsout | two people on a camel watching the television | camels, humps, sofas, evenings in |
| Thereisonepieceover | a platypus on the bench, and the two who have the drawing | odd animals, workshops, spare parts, puzzles |
| Shewonitatthefair | a whale in a goldfish bowl, and the small girl who won it | whales, bowls, tight fits, fairs |
| Straightdownhesaid | a zebra half way through being painted | stripes, paint, horses, unfinished work |
| Blessyou | a dragon with a cold, and the knights who are standing well back | dragons, fires, weather, being unwell |
| Itwassoupwhenhesetoff | a sloth with the soup, and the two who ordered it | slow things, bones, waiting, dinners |
| Itwentineasilyenough | a snail moving house, and the men with the piano | shells, spirals, houses, heavy lifting |
| Everythingisfreshtoday | a raccoon in a tall hat, serving from the dustbin | bins, raccoons, suppers, night |
| Allofyouacross | a crocodile seeing the ducklings over the road | crocodiles, ducks, roads, crossings |
| Twostepsback | a hippopotamus dancing, and the heron he has dipped | dances, birds, large animals being graceful |
| Thisisnottheallotment | a mole who has come up on the moon | moons, moles, holes, gardens |
| Holdstillsir | a knight who has rusted, and the tin opener | armour, metal, rain, being stuck |
| Shehasawarmheart | a robot on one knee, and the toaster he has asked | machines, robots, kitchens, sweethearts |
| Youarefeelingsleepy | a hen sending a fox to sleep with a watch on a chain | hens, foxes, clocks, tricks |
| Andpointthetoe | a bull at the barre, and three mice doing the same | bulls, dances, balance, theatres |
| Heisgoodatthis | a wolf blowing up the bouncy castle, and the pigs who have booked it | wolves, pigs, wind, castles |
| Thismaytakesometime | two snails with lances, on their way to one another | shells, spirals, slow things, contests |
| Itsaiddonotopen | a bear with his head in the jar, and everybody pulling | bears, honey, bees, being stuck |
| Sixtyfoursixtyfive | a sheep in bed, counting people over a fence | sheep, beds, night, numbers |
| Saysonesize | a hippopotamus in a hammock, and the two trees | large animals, palms, ropes, summer |
| Hereisyourtrouble | a crocodile up out of the sink, and the plumber | water, pipes, teeth, surprises |
| Nobodyaskedforanother | a ram with the bagpipes, and those at the front | sheep, horns, hills, music |
| Heathasgonein | a tortoise with the chimney going, and his windows in | tortoises, shells, houses, smoke |
| Onthecountofthree | an elephant on a sledge, with penguins on behind | snow, slopes, speed, elephants |
| Anddonotbreathein | a porcupine helping the dressmaker, who wants another pin | spines, thorns, needles, cloth |
| Andhold | an ant with a barbell, and three mice with the marks | ants, weights, carrying, small strong things |
| Itonlygoesuptohere | a giraffe in a shower that was made for somebody else | rain, soap, long necks, queues |
| Hislipsmoved | a frog with a ventriloquist on his knee | voices, mouths, frogs, keeping quiet |
| Threeyearsrunning | a tortoise who has won it again, and the hare, who is third | races, firsts, hares, shells |
| Hesqueaks | a duck in the bath with a rubber man | ponds, ducks, bubbles, baths |
| Helikesit | a dog whose turn it is to throw the stick | dogs, sticks, walks, trees |
| Hesstillinit | a bear who has been found in somebody's bed | bears, beds, honey, sleep |
| Onehumportwo | a camel laid for tea | deserts, camels, tea, sand |
| Hecandoverbs | a seal with a professor on his nose | seals, schools, balance, books |
| Itisdeceptivelyspacious | a hermit crab being shown round a teapot | shells, houses, moving, tight fits |
| Lefthandsideup | an elephant hanging a picture, and a mouse who says left a bit | walls, pictures, elephants, mice |
| Dotheycomeinones | a flamingo who only wants the one shoe | legs, feet, long birds, shoes |
| Halfasizeup | a crocodile trying on shoes, and the girl with the shoe horn | feet, shoes, scales, shops |
| Splashanddash | a snail in for new tyres, and the mice who do it | snails, wheels, races, hurry |
| Fourtowatch | a mole up out of the road with a drill, and the four it takes to watch him | moles, digging, roads, holes |
| Justrestinghiseyes | a bearskin rug who is only lying down, and the tea on top of him | bears, rugs, naps, tea |
| Bendattheknees | a hippopotamus in a wheelbarrow, and the hen whose turn it is | wheels, gardens, heavy things, hens |
| Canyouseetheboard | a giraffe in the front row at school | long necks, schools, books, mice |
| Holditverygently | a crab who has been given a balloon | crabs, balloons, claws, presents |
| Furtherdown | a plumber who has gone into a pelican, as far as his belt | beaks, pipes, leaks, fish |
| Hehasalabelon | a crocodile being taken on holiday by the handle | crocodiles, luggage, stations, journeys |
| Thelightisnotgood | an elephant threading a needle | needles, threads, trunks, patience |
| Morepretendtea | a gorilla at a dolls' tea party | apes, dolls, cups, being small |
| Bestofthree | a fox and a hen arm-wrestling over a barrel | foxes, hens, contests, barrels |
| Comebye | a sheep with a whistle, and three dogs in the pen | sheep, hills, fences, being told |
| Thatwasout | a giraffe who is the umpire's chair, and two mice at tennis | long necks, nets, games, summer |
| Paidinfull | a narwhal in accounts, with the paid bills on the spike | horns, paper, ice, offices |
| Itwillnotpop | a hippopotamus going up on a bubble of gum | bubbles, heavy things, floating, pink things |
| Alreadyprovided | a walrus who has brought his own chopsticks | tusks, noodles, bowls, dinners out |
| Stillorsparkling | a camel with a tap in each hump | camels, deserts, water, thirst |
| Keepquitestill | an elephant painting a mouse as large as life | trunks, paint, portraits, large and small |
| Ithasbeensometime | a dodo at the lost property, who has come about an umbrella | lost things, birds, counters, long ago |
| Hedoestricks | a monkey with a barrel organ, and a man on a string | monkeys, music, strings, streets |
| Justoutforair | a goldfish in a walking suit, out with the cat | fish, bowls, cats, walks |
| Holdmysandwich | an ant with the bar over his head, and a strong man sitting down | ants, weights, picnics, strength |
| Holdstillmadam | a hedgehog standing in for the pin cushion | spines, thorns, needles, dressmaking |
| Itislovelyout | a snowman in a deckchair with a tall drink | snow, ice, beaches, hot days |
| Heisallours | a very big cuckoo in a small nest, and the two who feed it | nests, reeds, eggs, birds |
| Whoiswalkingwho | one man being walked by eight dogs | dogs, parks, ropes, anything that pulls |
| Cranes | a building site with lorries going round it | building, machines |
| Derby | a horse race, riders up | horses, racing |
| Velodrome | cyclists on a banked track | bicycles, laps |
| Skaters | skaters round a fire, both ways | ice, rinks |
| Maypole | a maypole and the eight who are dancing it | spring, ribbons, dances |
| Hive | a straw hive with its bees out | bees, honey, flowers |
| Sharks | a small boat and what is going round it | sharks, being alone at sea |
| Koipond | a lotus with koi going round under it | ponds, Japan |
| Sushibelt | a cook, and the plates going round | kitchens, restaurants, dinners |
| Toytrain | a fir tree and the train under it | Christmas, toys |
| Broomsticks | witches, cats and bats round the new moon | moons, magic, bats |
| Sleigh | a sleigh and its reindeer over a village | snow, winter nights |
| Vultures | vultures over a cactus and a skull | deserts, bones |
| Biplanes | biplanes round an airship | flying machines, balloons |
| Butterflybush | a bush in flower, and its butterflies | gardens, flowers, moths |
| Swifts | swifts round a church tower | towers, bells, summer |
| Hareandtortoise | hares lapping tortoises | hares, anything slow, races |

**Start with `cell_parts.py suggest <key>`** (three seconds, several keys with commas). With more than 1,600 parts nobody remembers
them all, and a cell dressed from memory ends in the same few: on 2026-12-28, 441 of the 1,497 newest cells wore the plain
Pinpricks sky, and 212 wore the same core, wall and sky as another. It reads the cell's name and the text at the top of its file,
lists the cores, walls and skies whose lines share the most telling words, least worn first, and leaves out what the cell's own
prisms hide. It only matches words, so look at the part before choosing it, and write the file's text about what is really there.

**Where the middle is open, the nucleus is half the cell.** `cell_parts.py covered <key>` prints how much of the nucleus
the cell's own prisms hide. Under 40% it is seen from everywhere: choose it with care and take a rare one. Over 65% only
glints of it show, so spend the thought on the wall, the sky and the motes. On 2026-12-26, 604 of 1,580 cells were open and
600 were shut; the ten newest nuclei were first given to cells by subject alone, and every cell that wore Iris hid it. The same slip was made
with `places.py`: cells about streets and railways close a ball round the middle, animals and plants leave it open. Run `covered` with no key (several minutes
for every cell; give it a hundred names at a time, a few at once) before drawing a set, and draw for the open cells.
On 2026-12-27 it was slipped on again: a set chosen by subject under 80% was hidden in five of the twelve cells flown, and the next, chosen under 48%, read in
nine of ten. So the number goes into the script that picks the cells, not into the head of whoever reads the list.
A third set the same day put a finer edge on it: eight cells under 33% all read, and the two at 41% and 46% were hidden. Pick under 35%, and fly any above it.
A flat end of an `M.skin` is cut into triangles from its first corner, and from its last at the near end: if either lies in one line with the corners after it, those
triangles are dropped and the end has a hole ("not closed"). Bow the straight side by a hair.
The second number `covered` prints is how much of the wall and the sky a pilot's own view loses to the prisms. Under 50% the sky is the place and
is worth the rarest one that fits; over 80% (rooms, caves, insides) nobody will see it, so leave it alone. Of the 199 cells first given windows and
pipes by subject, 45 hid them, 2026-12-27. Run it over every cell first and spend new skies where the number is low.

**A thing with a name beats a pattern.** A village, a laid table, a church's ribs are known at a glance and belong to one kind of cell; a lattice belongs to all of
them and so to none. Peel, the plainest, was on 306 cells until `parts/places.py`. A closed shell (an egg was tried) is a dull lump from most sides: draw a thing by
its ribs, or as many small copies standing out from the middle.

Broad smooth bodies do not work: a ring of breaking waves (tried for `parts/belongings.py`) was a heap of domes from every side. Water reads by its
drops, as in Splash. A bridge needs thick piers and a wide deck, or its arches look like the spokes of a wheel.

**Sixty-two of them move**: Saucers to Hareandtortoise and Swings to Moire above, Lamp, Waterwheel, Flotilla, Railway, Jellies, Flutter, Marchers, Clocks, Atom, Traffic, Satellites, Carousel, and Iris, Storm, Orrery, Gears, Armillary (each ring swings on its pivots and carries the ones inside), Turbine, PuzzleBall (the inner
balls roll) and Peel (the inner ribbon winds). In `parts/working.py` (`WORKING`) and `parts/nuclei.py` such a nucleus is in `MOVING`: its function returns the still body
and its parts, each with what it hangs from, an axis through the centre and a rate. `NucleusMotion` turns them from the clock, so
wheels in mesh stay in mesh. Every part turns about the centre and stays inside the ball, so the control zone never changes.

| Membrane | What it is | Moves | Good for |
|---|---|---|---|
| Honeycomb | six-sided cells, wall to wall | leans slowly | hives |
| Scales | scales in twelve rosettes | breathes outward from each heart | fish, serpents, cones |
| Wicker | cane woven three ways | still | nests, baskets |
| Ripples | wind ripples that fork | a wind passes over | dunes, sea floor |
| Canopy | leaves with light between | gusts cross the cell | forests |
| Fangs | crystal teeth pointing in | still | caves, ice |
| Foam | bubbles of every size | each bobs | surf, spawn |
| Veins | a dragonfly's wing | still | wings, leaves, cracked ground |
| Cilia | a coat of hairs | waves of lean run through it | tide pools, microbes |
| Roots | roots that fork until they hold the wall | still | forests, river deltas |
| Columns | basalt columns broken off at steps | still | caves, vents |
| Strata | a canyon's ledges, one above another | still | canyons, arches, dunes |
| Shoal | thousands of small fish on one current | tails beat, a roll crosses the shoal | open water, reefs |
| Kelp | long stalks with floats and blades | sways down each stalk | kelp forests, tide pools |
| Mudflat | dried plates curled at the rim | still | dry lakes, shed skins |
| Plumage | the inside of a wing | feathers lift as air passes | birds, nests, peacocks |
| Girders | a dome of open girders, some bays never closed | still | machines, coasters, stations |
| Constellation | knots joined by hairlines, most of the wall empty | still | night, observatories, any small-featured world |
| Bunting | strings of pennants | each flag lifts as the wind goes by | fairs, kites, streets |
| Beads | bead curtains on one current | swings down each thread | rooms, reefs, jewellery |
| Masonry | old brickwork, gone in places | still | castles, cellars, chimneys |
| Circuit | tracks on a board, each ending in a pad | still | machines, circuits, games |
| Stitches | a quilter's running stitch | still | cloth, toys; the quietest wall |
| Webs | orb webs hung in the gaps | trembles | spiders, attics, woods |
| Contours | a map's contour lines, every fourth heavier | still | hills, islands, weather, anything surveyed |
| Crazing | cracked ice, each crack stopping at an older one | still | ice, dry ground, old glaze, bone |
| Orbits | a dozen great hoops, one bead on each | still | clocks, juggling, planets, games |
| Swirl | sixteen lines from pole to pole at one slant | still | shells, whirlpools, records, spinning things |
| Filings | iron filings lying along a magnet's pull | still | sparks, stings, nerves, sound |
| Tendrils | climbing tendrils that coil on nothing | still | climbers, flowers, fruit, jungles |
| Tussock | tufts of thin grass, far apart | bend as the wind goes over | meadows, heaths, animals on the ground |
| Spillikins | heaps of long thin sticks | still | felled woods, nests, games, needles |
| Drizzle | fine straight rain, all one way | still | towns, waterfalls, deep water, bells |
| Lace | crocheted roundels, no two alike | still | flowers, chalk plankton, old things, tea |
| Trellis | arched panels of garden trellis | still | climbers, fruit, kitchen gardens |
| PaperChains | paper chains from hook to hook | still | parties, fairs, toys, games |
| Rails | railway lines on long curves | still | trains, roads, races, anything on wheels |
| Telegraph | poles over the hills, four wires sagging | still | machines, messages, wide country |
| Fronds | fern fronds in clumps | still | woods, wet valleys, plants that hunt |
| Brambles | arching canes, thorns raked back | still | old trees, seed heads, thickets, ruins |
| Geese | skeins of geese, all bound one way | each beats its wings, the beat running back down the skein | skies, birds, autumn, things that fly |
| Rigging | shrouds with ratlines, stays from head to head | still | ships, tents, harbours, ropes |
| Score | ribbons of written music | still | instruments, dances, clocks |
| Tracery | the stone of tall windows, the glass gone | still | old buildings, knights, glass |
| Clockwork | trains of thin wheels, tooth in gap | each wheel turns against its neighbours | machines, clocks, sums, puzzles |
| Pinwheels | paper pinwheels | spin, each at its own pace | wind, fairs, summer |
| Butterflies | butterflies in drifts | open and close their wings | flowers, gardens |
| Lampions | strings of paper lanterns | swing from the string | parties, evenings, crowds |
| Flames | tongues of flame in outline | lick to and fro | hearths, kitchens, fire |
| Lightning | forked lightning, caught | still | storms, nerves, anything about to go off |
| Steam | wisps that rise and roll over | still | kettles, baths, hot springs, soup |
| Pawprints | the tracks of something that walked right round | still | animals, lost things, long walks |
| Ammonites | ribbed ammonites lying as they settled | still | sea beds, rock, shells, deep time |
| Labyrinths | round mazes, one way in | still | puzzles, queues, burrows, offices |
| Bulrushes | stands of bulrushes | lean with one wind | ponds, river banks, herons, frogs |
| Lilypads | lily pads from underneath, notched and ribbed | still | ponds, pond life |
| Blossom | crooked boughs in blossom | still | orchards, single flowers, bees |
| Netting | a trawl hung up to dry, with its floats | still | the sea, nets of every kind |
| Woodgrain | the grain of a plank, parting round its knots | still | trees, timber, things made of wood |
| CityLights | a town at night, only its windows | still | towns, stations, lifts, buses |
| Knitting | squares of plain knitting and the yarn between | still | wool, beds, jumpers |
| Script | lines of handwriting | still | books, pens, notes, names |
| Bats | a ribbon of bats going out | rock and pitch as they fly | caves with a way out, night |
| Toadstools | toadstools in rows | still | fungi, the floor of a wood |
| Zellige | panels of star tiles, missing at the edges | still | baths, halls, mosques, kitchens |
| Ivy | ivy going up, a leaf at every turn | still | gardens, ruins, climbers |
| Pendulums | rows of pendulums | let go together, each a little faster than the last | clocks, waiting, swings |
| Weathercocks | weathercocks on their rods | swing to one wind that changes its mind | roofs, farms, wind |
| Sunflowers | open sunflowers in patches | faces follow a sun that goes right round | gardens, summer, anything that is a sun |
| Watchers | pairs of round eyes | all look at one thing going round behind you | the dark, hiding, being watched |
| Compasses | compasses, large and small | hunt for a north that wanders | magnets, the lost |
| Brollies | umbrellas from above | twirl | rain, beaches, crowds |
| Carillon | rows of bells | ring in rounds, down each row | bells, churches |
| Mobiles | arms hung under arms, a leaf at each end | each arm drifts round | nurseries, hanging things |
| Dominoes | long winding rows of dominoes | go down one after another, and get up again | games, cards |
| Kites | kites with bowed tails | lean and nod on one wind | beaches, kite days |
| Cranes | tower cranes with a load on the hook | slew to and fro | docks, building sites, yards |
| Herds | a bull, a horse and a deer running, over and over | still | painted caves, large beasts |
| Hands | hands with a stencil's mist round them | still | caves, hands, string, people |
| Starfish | starfish with bent arms, solid | still | reefs, tide lines; a black sky only |
| Slices | oranges and lemons cut across | tip to and fro | fruit, kitchens |
| Fishbones | backbones with ribs, head and tail | still | fishes, fishers, wrecks |
| Beetles | beetles in level rows, large to small | still | insects, spiders, collections |
| Autumn | maple leaves with their veins | rock down, each at its own pace | woods, animals of the woods |
| Whales | pods of whales with calves | rise and sink at the nose | open sea, ice |
| Puzzle | jigsaw pieces, most of them joined | loose ones turn over and over | puzzles, small odd rooms |
| Cutlery | a plate, a fork, a knife and a spoon | still | meals, shops, houses |
| Planets | ringed worlds, many small and a few large, solid | spin, a moon going round each | stars, light, weather high up |
| Germs | rods with tails and hairs | shiver, some turn end for end | microscopic life, bodies |
| Wheat | ears of wheat with awns | lean as gusts go over | fields, birds, grass |
| Geckos | geckos climbing, toes spread | still | lizards, warm forests, caves |
| Bamboo | clumps of jointed bamboo with sprays of leaves | still | jungle, pandas, temples |
| Pines | the edge of a pine wood, three trees deep | still | northern woods, snow, camps |
| Owls | owls on branches | heads go over and back | woods at night, anything watched |
| Snails | snails and the roads they have made | still | gardens, damp, vegetables |
| Hares | hares running, and one in three sitting up to look | still | fields, grassland, chases |
| Frogs | frogs from above, sitting and jumping | still | ponds, rain, leaves |
| Bicycles | bicycles with nobody on them | rock | wheels, hills, fairs |
| Suits | hearts, clubs, diamonds and spades | turn over | games, chance, sums |
| Keys | old keys hanging up, no two alike | swing | doors, locks, houses, ghosts |
| Dinghies | small boats on their own bit of water | lean over and back | lakes, harbours, ships |
| Chromosomes | chromosomes, doubled and banded | still | cells dividing, inheritance |
| Neurons | nerve cells reaching for one another | still | nerves, brains, eyes |
| Bottles | shelves of bottles and flasks | still | kitchens, chemists, jars |
| Moons | the moon's whole month in rows | still | nights, tides, calendars |
| Spiders | spiders let down on their threads | swing and turn | webs, attics, silk |
| Washing | washing out on its lines | blow and sag | houses, streets, anything with clothes in it |
| Starbursts | shells bursting, each at another moment | still | fireworks, parties, explosions |
| Chandeliers | chandeliers on their chains, two tiers alight | a few swing | palaces, ballrooms, theatres |
| Birdcages | birdcages, a bird on the perch in each | turn on their hooks | parrots, canaries, anything shut in |
| Hourglasses | hourglasses, turned over before the sand is out | turn over | waiting, being late, very old things |
| Fiddles | fiddles and their bows, hung up to dry | sway a little | music, dances, workshops |
| Rungs | ladders put up against nothing | still | climbing, building, orchards, deep holes |
| Casements | the windows across the street, flowers under each | still | streets, flats, rooms, towns |
| Gaslights | a street's lamps, going away round the corner | still | nights, last trains, fog |
| Swans | swans on still water, each over its reflection | rock | lakes, canals, boats |
| Paperdolls | chains of paper dolls, hand in hand | flutter | children, schools, things folded or cut |
| Grapes | a vine on its wires, bunches under the leaves | still | vineyards, cellars, picnics |
| Horseshoes | horseshoes nailed up, a few the wrong way round | still | horses, donkeys, smiths, luck |
| Penguins | penguins in rows, keeping warm | shuffle from foot to foot | ice, zoos, queues |
| Skulls | skulls over crossed bones, on shelves | still | tombs, crypts, pirates |
| Thistles | thistles gone over a hillside | nod in gusts | sheep, goats, moors, prickly plants |
| Swords | two swords crossed behind a shield | still | castles, knights, kings |
| Buoys | bell buoys in a swell | roll | harbours, ferries, lobsters |
| Stags | stags on the skyline, listening | still | woods, moors, waterfalls |
| Monkeys | monkeys swinging along a creeper by one arm | swing | jungles, great trees |
| Crocodiles | crocodiles, yawning now and then | yawn | swamps, warm rivers |
| Turtles | sea turtles on their way back | bank | beaches, islands |
| Mantas | mantas flying wing over wing | flap | the deep, the sea floor |
| Dragonflies | dragonflies holding still, then not | dart | ponds, reeds |
| Squirrels | squirrels sitting up with something | nibble | acorns, autumn, bird tables |
| Flamingos | flamingos on one leg each | sway and turn | salt, lagoons, long-legged birds |
| Bison | bison off a cave roof | still | painted caves, anything very old |
| Stalactites | stone dripping down to stone growing up | still | caves, dripping taps |
| Baretrees | winter trees, every twig showing | creak | snow, February, dead lakes |
| Twisters | twisters going round on their toes | spin | storms, whirlpools, anything that spins |
| Rainclouds | rainclouds in a row, raining | rock | weather, umbrellas |
| Dandelions | dandelion clocks, going | sway | grass, lawns, seeds |
| Oars | rowing eights from above, pulling | pull | races, rivers |
| Teapots | teapots pouring and stopping | pour | kitchens, breakfast, manners |
| Alleycats | cats along the top of a fence | sway | cats, roofs, moonlight |
| Signals | railway signals changing their minds | snap up and down | railways, exchanges, decisions |
| Breakers | great waves, about to come down | rock | storms, surf |
| Icicles | icicles along a gutter, some dripping | still | ice, thaw, cold rooms |
| Arches | an aqueduct, arches on arches | still | water brought a long way, bridges, old cities |
| Palmgrove | palms along a front, all leaning one way | sway | islands, oases |
| Cactusrow | cactuses with their arms up | still | deserts |
| Cartwheels | cartwheels | go round | coaches, wheels, mills |
| Carpstreamers | cloth carp swimming up the wind | turn and sway | festivals, koi |
| Fans | paper fans | flutter | theatres, heat |
| Festmasks | masks for one night | nod and turn | carnivals, puppets, the stage |
| Knotwork | rope tied in a figure of eight | still | ropes, string, sailors |
| Skiers | skiers, none able to stop | rock | slopes, snow |
| Climbers | climbers on one rope | still | cliffs, long stairs |
| Dancers | dancers, skirts out | go round | dances, celebrations |
| Gables | tall thin canal houses | still | streets, towns |
| Trams | trams under their wires | shiver | cities, going to work |
| Elephantwalk | elephants walking in line | step | elephants, circuses |
| Nightmail | the night mail going round, smoke and all | travels | railways, letters, night |
| Caravan | camels nose to tail, and one who knows the way | travels | deserts, trade, long journeys |
| Twobytwo | everybody, two by two | travels | animals, floods, zoos |
| Seaserpent | a sea serpent in hoops, and a small boat | travels | seas, monsters, maps |
| Longdog | a dog that goes all the way round | travels | dogs, cats, long things, jokes |
| Paperdragon | the new year's dragon on its poles | travels | dragons, festivals, streets |
| Tapestry | an invasion, sewn | still | history, ships, cloth |
| Chariots | four horses and a chariot, round a jar | travels | the ancient world, races, pots |
| Jousting | knights, all of them late | travels | knights, castles, armour |
| Conga | everybody at the party, holding on | travels | parties, dancing, queues |
| Longships | longships in line, oars down | travels | the north, seas, wood |
| Ducklings | a duck and eleven more | travels | ponds, families, rivers |
| Scrollwork | a vine carved along the top of a wall, birds in it | still | temples, gardens, wine |
| Bigdipper | a big dipper with no way off | still | fairgrounds, girders, being high up |
| Rooftops | the tops of houses, with cats | still | towns, night, chimneys |
| Glyphs | a wall covered in writing that is all birds and eyes | still | tombs, writing, deserts |
| Cavehunt | bison off a cave roof, and the hunt behind them | travels | caves, hunting, the first artists |
| Bloodstream | the inside of a vein, with everything loose in it | travels | cells, bodies, medicine |
| Woodside | the edge of a wood, deer in the gaps | still | woods, deer, dusk |
| Undersoil | what is under a field: carrots, rabbits, a mole, a dinosaur | still | soil, roots, burrows, fossils |
| Factory | a line that makes teapots | travels | machines, engines, tea |
| Ascent | the ascent of somebody, ending in a chair | travels | museums, apes, very long times |
| Towpath | a painted boat behind a horse | travels | canals, bridges, slow things |
| Seabed | the bottom of the sea: a wreck, a diver, an octopus | still | reefs, wrecks, octopuses |
| Beetlemarch | a stag beetle, ants with a leaf, a snail, a caterpillar | travels | insects, leaves, small places |
| Balloonrace | hot air balloons of every size | travels | sky, clouds, height |
| Highstreet | a street at half past five | travels | towns, traffic, shops |
| Harvesthome | a hay cart, a windmill, a scarecrow with friends | still | fields, hay, autumn |
| Hurdles | a hurdles race with no last hurdle | travels | races, jumping, games |
| Minecarts | full tubs and tired miners, on the way out | travels | mines, quarries, crystals |
| Danse | skeletons, dancing | travels | bones, graves, dancing |
| Orchestra | the whole orchestra in a row | still | music, halls, instruments |
| Sleddogs | a sled, five dogs, and somebody holding on | travels round in 200 s | snow, dogs, the north |
| Monkeyvines | monkeys going along a creeper hand over hand | travels round in 240 s | jungles, vines, figs |
| Dinosaurs | dinosaurs on the way somewhere, the small one late | travels round in 320 s | ferns, fossils, very old things |
| Circusparade | the circus coming in by the high street | travels round in 320 s | circuses, fairs, elephants |
| Witches | witches on a clear night, two with cats | travels round in 220 s | the moon, midnight, bats, cats |
| Biggerfish | six fish, each about to be eaten, and a net | travels round in 260 s | jaws, fish, being eaten |
| Trafficjam | a traffic jam: a bus, hay, a piano on a lorry | travels round in 480 s | roads, cars, towns |
| Cranesover | cranes going over the reeds | travels round in 260 s | lakes, reeds, birds |
| Wagontrain | covered wagons and oxen | travels round in 480 s | deserts, plains, ropes |
| Penguinslide | penguins sliding down to the sea | travels round in 280 s | ice, slopes, seals |
| Chaseindoors | the cheese, the mouse, the cat, the dog and a broom | travels round in 160 s | kitchens, houses, cats and mice |
| Shipanddolphins | a ship under full sail, and dolphins | travels round in 320 s | ships, harbours, the open sea |
| Beanstalk | a beanstalk with somebody half way up it | still | gardens, climbing plants, tall things |
| Fathoms | the sea from the top to the bottom | still | deep water, divers, whales |
| Downbelow | one small house and everything under it | still | soil, caves, fossils |
| Kingofthecity | a gorilla on the tallest tower, and aeroplanes | still | cities, apes, being high up |
| Moonshot | a rocket, the way it went, and the moon | still | space, rockets, the moon |
| Cataract | a waterfall, salmon and two bears | still | rivers, falls, fishing |
| Treetown | one tree with a town in it | still | woods, nests, treehouses |
| Snakesladders | snakes and ladders, half played | still | games, snakes, luck |
| Bigtent | a circus, all of it at once | still | circuses, balancing, acrobats |
| Rocklight | a lighthouse in a storm, and arms | still | storms, coasts, monsters |
| Marblerun | a marble run | still | machines, toys, things that roll |
| Talltale | eight animals and one biscuit | still | animals, jokes, balancing |
| Flats | twenty one flats with the front off, at a quarter past seven | still | houses, colonies, anything in rooms |
| Potholers | five people on one rope, and what is at the bottom | still | caves, ropes, holes |
| Insidepyramid | the way in, the wrong way, and who is at the end | still | deserts, tombs, temples |
| Livingcell | one living cell, with all its rooms | still | small worlds, cells, blood |
| Dresser | a kitchen dresser, and a mouse on most of the shelves | still | cups, kitchens, cakes |
| Skimountain | everybody coming down, and one who has gone wrong | still | snow, ice, mountains |
| Firemountain | a fire mountain cut in half, to see where it keeps it | still | fire, lava, hot springs |
| Webweaver | a web with the dew on, its maker, and the callers | still | spiders, moths, silk |
| Bookstacks | books up to the ceiling, two ladders and a cat | still | books, letters, paper |
| Clocktower | the works of a clock tower, and who winds it | still | clocks, bells, towers |
| Familytree | everybody, all the way back | still | families, crowns, branches |
| Kelpforest | a kelp forest from its feet to the otter on top | still | kelp, crabs, fish |
| Whaleinside | a whale, and those who have been swallowed and are managing | still | whales, stomachs, the sea |
| Submarinecut | a submarine with its side off, at tea time | still | diving, deep water |
| Beehivecut | a hive with the front off, one queen, one asleep | still | bees, honey, wasps |
| Robot | a robot, and the small people working it | still | machines, motors, circuits |
| Cuckooclock | a cuckoo clock as big as a house, striking | still | clocks, hours, cuckoos |
| Castlecut | a castle in slices, dungeon to bedroom | still | castles, towers, chess |
| Treasuremap | an island, a dotted line and a cross | still | islands, maps, gold |
| Icebergtall | an iceberg, all of it, and what is frozen in | still | ice, seals, frost |
| Antnest | nurseries, larders, a queen and thirteen rooms | still | ants, burrows, tunnels |
| Dragonhoard | a dragon asleep on everything it has | still | lizards, dragons, gold |
| Toyshop | a toyshop's window on the last night | still | toys, dolls, presents |
| Churchorgan | a church organ with everything out | still | pipes, churches, tunes |
| Pondwater | a drop of pond water, and everybody in it | still | ponds, one-celled things, water |
| Workbasket | a workbasket with the sock still on the needles, and a cat | still | sewing, knitting, wool |
| Marshdawn | geese going up out of a marsh at first light | still | geese, herons, reeds |
| Streetparty | a street party, with the band on the roof | still | streets, towns, cakes, bands |
| Buildingsite | a tower going up, and lunch on the girder | still | steel, towers, bridges |
| Headoffice | a head from the side, with the staff at work in it | still | nerves, eyes, teeth, thinking |
| Deeptime | the ground all the way down, from the picnic to the ammonites | still | rocks, burrows, fossils |
| Galleon | a galleon with her side off, and what lives under her | still | ships, chains, the sea |
| Windmill | a windmill with its side off, corn at the bottom | still | corn, wind, farms |
| Theatre | a theatre from the side: the stage, the flies, the pit and the stalls | still | stages, curtains, show flowers |
| Allthewayup | the sky from the chimneys to the Moon | still | clouds, kites, balloons, the Moon |
| Fourseasons | one tree in each of the four seasons | still | trees, blossom, snow |
| Nightwood | a wood at night, and everybody who has just got up | still | woods, owls, mushrooms, burrows |
| Restaurant | a restaurant: calm upstairs, and what it takes downstairs | still | food, kitchens, bottles |
| Lighthouse | a lighthouse with its side off, and the weather it is for | still | seas, storms, boats, lamps |
| Shipyard | a ship on the slip, with everybody hanging off her on a plank | still | boats, metal, building, big machines |
| Flowerbed | a flower bed, from as high up as an ant | still | bees, butterflies, snails, flowers, ants |
| Highdive | the high board, the queue for it, and everybody already under the water | still | splashes, falling, swimming, balance |
| Hauntedhouse | an old house where nobody has lived for years, and it is full | still | ghosts, bats, cobwebs, cats, bones |
| Riverbank | a river bank, cut down so that everybody's front door shows | still | rivers, otters, kingfishers, frogs, dragonflies |
| Icefishing | fishing through the ice, and what is under the ice | still | ice, whales, penguins, seals, bears |
| Insideflower | one flower cut down the middle, with the bees coming in | still | pollen, seeds, petals, moths, pollinators |
| Seacliff | a sea cliff in June, with every ledge taken | still | sea birds, cliffs, nests, eggs, wind |
| Weatherworks | the works where the weather is made, and they are behind with the snow | still | rain, snow, clouds, lightning, rainbows |
| School | a school with its front off, at ten to four | still | learning, music, paint, games |
| Barn | a barn with its side off, from the mice up to the owl | still | farm animals, hay, mice, owls, crops |
| Funfair | a funfair after dark, with everybody on something | still | wheels, rides, balloons, toys, crowds |
| Plains | the plains when everybody comes down to drink, and who lives under them | still | antelope, lions, elephants, burrows, grass |
| Attic | an attic, and everything that was going to be sorted out at the weekend | still | old things, toys, moths, cats, houses |
| Mangrove | a mangrove at half tide, with somebody on every root | still | roots, crabs, rays, crocodiles, fish |
| Canyon | a canyon with a town half way up it and a river at the bottom | still | rock, desert, eagles, rivers, bridges |
| Terminus | a railway terminus, and the other railway under it | still | trains, clocks, travellers, tunnels, signals |
| Moonvillage | a village on the moon, with a cow | still | space, planets, rockets, tunnels, gardens |
| Laboratory | a laboratory on the day that it worked | still | molecules, atoms, electricity, medicine, cells |
| Divingboat | a submarine with her side off, and a squid looking in | still | the deep, squid, pressure, bubbles |
| Castlekeep | a castle from the flag to the dungeon | still | kings, walls, crowns, stairs |
| Antcity | an ants' city, the queen in the bottom room but one | still | ants, beetles, tunnels, nests |
| Hivehall | a hive with the front off, and a bear on the roof | still | bees, wasps, flowers with nectar |
| Goldmine | a gold mine that has dug one gallery too many | still | mines, crystals, holes in the ground |
| Hospital | a hospital with the front off, at visiting time | still | blood, cells, birth, medicine |
| Secretbase | a villain's base inside a volcano | still | secrets, machines, escapes |
| Dinoswamp | a swamp with dinosaurs, on an ordinary Thursday | still | dinosaurs, fossils, old plants |
| Bigtank | an aquarium, people and penguins below | still | fish, rays, turtles, glass |
| Bakehouse | a bakery at four in the morning | still | bread, breakfast, sleep |
| Oceanliner | an ocean liner with her side off, and a whale underneath | still | ships, whales, journeys, dancing |
| Airport | an airport, and a bag that has been going round since Tuesday | still | wings, flocks, journeys, waiting |
| Chocolateworks | a chocolate works, and the one who has to taste it | still | sweet things, beans, machines |
| Dollshouse | a doll's house, and the one who is not where he was put | still | rooms, houses, toys, families |
| Sewers | what is under the street, all the way down | still | pipes, rats, tunnels, old things |
| Waterpark | a water park with six ways down | still | water, slides, spirals, summer |
| Airship | an airship on a Thursday, and a town going by underneath | still | floating things, balloons, clouds |
| Sunkencity | a city at the bottom of the sea and who lives there now | still | the sea floor, ruins, whales, mermaids |
| Postroom | a sorting office at Christmas | still | letters, pigeons, sorting, signals in a cell |
| Bazaar | a market all the way up a hill, and a carpet that left | still | spice, deserts, lamps, camels, crowds |
| Grandhotel | a grand hotel, and a lion in the bath of number twelve | still | beds, sleep, rooms, stairs, dinners |
| Zoogarden | a zoo, seen by the animals | still | big animals, cages, monkeys, tortoises |
| Departmentstore | a department store by its moving stairs, and a bull among the china | still | shops, hats, glass, china, scent |
| Riceterraces | rice terraces up a mountain, and a buffalo in no hurry | still | leaves, grass, birds of the field, slow work |
| Firestation | a fire station two seconds after the bell | still | fire, smoke, bells, ladders |
| Filmstudio | five pictures being made at once, a wall apart | still | plays, pictures, music, things that pretend |
| Iceage | a glacier, mammoths, and people indoors drawing them | still | snow, ice, caves, bones |
| Cliffmonastery | a monastery on a cliff: nine hundred steps, or a basket | still | mountains, goats, towers, bells, climbing |
| Fishingvillage | a fishing village up its own hill, and what it is fishing for | still | fish, boats, nets, crabs, gulls |
| Viaduct | a viaduct across a valley, and the four o'clock train | still | trains, bridges, long things, cows, villages |
| Vineyard | a vineyard at harvest, the press, and the cellar under it | still | fruit, hills, barrels, trees with something ripe |
| Motorworks | a motor works, a car on every floor | still | cars, roads, wheels, machines |
| Cupfinal | the cup final, with one minute left | still | balls, races, games, crowds, contests |
| Newspaperoffice | a newspaper at midnight, the presses warm | still | paper, letters, books, stories, reading |
| Caravanserai | an inn for camels, with a cistern under the court | still | deserts, wells, palms, carpets, tents |
| Swimmingbaths | the swimming baths, from the clock down to the boiler | still | baths, bubbles, divers, water birds |
| Hydrodam | a dam, with the old village still at the bottom of the lake | still | rivers, mountains, beavers, electricity |
| Witchhouse | a witch's crooked house, supper on | still | owls, cats, spiders, moons, dark woods |
| Weddingday | a wedding with a cake eleven storeys tall | still | weddings, dances, rings, lace, swans |
| Chimneytops | the tops of the houses at night, with sweeps and cats | still | towns, streets, cats, the small hours |
| Wildwest | a town in the old west, under a wooden bridge with a train on it | still | deserts, horses, cattle, tolls, hold-ups |
| Prisonbreak | a prison on the night everybody gets out | still | cages, ropes, tunnels, hats, escapes |
| Palmhouse | a glass house with the jungle in it | still | jungles, palms, insects, small creatures, flytraps |
| Pagodatower | a pagoda among pines, one storey for each bell | still | tea, bells, pines, foxes, music |
| Vikinghall | a longhouse under the great tree, the ships drawn up | still | forests, squirrels, stags, storms, feasts |
| Skyislands | islands in the sky, with ladders, bridges and falling water | still | trees, birds, balloons, ladders, monkeys |
| Palazzo | a palace on a canal, with a masked ball | still | dances, masks, lace, boats, evenings |
| Courthouse | a court in session, the cells underneath | still | judges, wigs, quarrels, scores, police |
| Racecourse | the races, with the grandstand full | still | horses, running, hats, tickets, contests |
| Swamphouse | a house on stilts in a swamp | still | herons, turtles, frogs, moss, crocodiles |
| Highbridge | a great bridge being painted, a liner going under it | still | crossings, boats, roads, long spans |
| Drillrig | an oil rig in weather, and what it stands over | still | deep water, pipes, engines, fire |
| Giantskitchen | a giant's kitchen while he is out | still | food, cheese, cups, very small thieves |
| Cathedralworks | a cathedral half built, the crypt under it | still | stone, bells, arches, long jobs |
| Colosseum | an arena, with the lifts and the lions underneath | still | contests, horns, crowds, big cats |
| Templesteps | a stepped temple in the jungle, and a way in | still | jungles, snakes, parrots, buried things |
| Allotments | the allotments, from above and from below | still | vegetables, sheds, worms, moles |
| Scrapyard | a scrapyard with a crane and a robot | still | cars, iron, springs, things that broke |
| Balloonmorning | a morning of balloons, one of them a cow | still | sky, wind, heights, clouds |
| Musicfestival | a music festival in the mud | still | music, drums, dancing, crowds, tents |
| Trojanhorse | the wooden horse at the gate, and everybody being quiet inside it | still | horses, gates, wheels, wooden things, surprises |
| Tieddown | a giant tied down with all the string there is | still | giants, knots, ropes, islands |
| Insidethefridge | a refrigerator with its door open, and who does the light | still | food, eggs, cheese, cold places |
| Snowdome | a village in a snow globe, and the works under it | still | snow, winter, villages, glass |
| Pinball | a pinball table with people running from the ball | still | games, balls, neon, anything that bounces |
| Arkworks | the ark nearly finished, and the queue for it | still | ships, planks, rain, pairs of animals |
| Lostproperty | a lost-property office, down to the keys and the socks | still | hats, umbrellas, luggage, things left behind |
| Underthebed | a child asleep above, and a town of monsters under the bed | still | beds, night, moths, bedrooms |
| Nestingdolls | dolls inside dolls, with rooms to let in each | still | shells, layers, nests, toys |
| Sandcastles | the best sandcastle on the beach, and the tide coming | still | beaches, crabs, shells, sand |
| Krakenattack | a kraken with a ship in its arms, and the boat that got away | still | the sea, ships, arms, storms |
| Chesswar | chessmen at war, and the two hands above them | still | boards, games, kings, squares |
| Catasleep | a cat asleep on a town, and the underground train below | still | cats, sleep, fur, small towns |
| Dragonsiege | a dragon breathing on a castle, and what is under the castle | still | fire, towers, scales, siege |
| Comicpage | a page out of a comic, in seven pictures | still | paper, cities, machines, heroes |
| Houseofcards | a house of cards with people in it, and the crane with the next one | still | paper, things that lean, stacks, holding your breath |
| Impossiblestairs | stairs that go up all the way round, and people both ways up on them | still | stairs, twists, mirrors, spirals |
| Oldshoe | an old shoe with a roof on it, and all of the children | still | families, chicks, shoes, too many of anything |
| Geniescloud | a genie out of his lamp, and three wishes | still | deserts, lamps, smoke, wishes |
| Walkingtown | a town that has got up on four legs, and the postman catching up | still | walking things, legs, houses on the move |
| Lethairdown | a tower in a wood with somebody's hair out of the window, and somebody on it | still | towers, hair, ladders, thorns |
| Teacupstorm | a ship in a storm in a teacup, and the pot still pouring | still | tea, cakes, storms, small worlds |
| Kaijuday | a monster and a robot in a city, and everybody else leaving | still | giants, cities, lizards, statues |
| Greatwave | a great wave with its claws out, three boats and a small mountain | still | waves, floods, mountains, anything that curls |
| Breach | a whale out of the water, and the people who paid to see one | still | whales, seals, leaps, the open sea |
| Firebird | a bird on fire from its crest to the ends of its tail, over a village with buckets | still | birds, nests, feathers, fire |
| Stringsattached | a king and a dragon on strings, and the two hands above them | still | strings, threads, stages, anything that pulls |
| Runningout | an hourglass with a town in it, some of it still in the top | still | clocks, sand, waiting, being late |
| Moonfisher | somebody on the moon with a rod, and stars with fins | still | night, fishing, stars, ponds |
| Bigcoaster | a roller coaster with a loop in it, and the fair underneath | still | tracks, wheels, loops, fairs |
| Oldmanofthewood | an old tree with a face, a front door and lodgers | still | woods, bark, roots, old things |
| Viewfromuphere | three giraffes, a barber on a ladder and a dentist in a balloon | still | tall things, grass, stalks, necks |
| Whosthere | an owl as big as the wall, with some of its feathers let as flats | still | night, eyes, feathers, the dark |
| Biggestsnowman | a snowman with scaffolding, a crane and its own mountain rescue | still | snow, ice, winter |
| Oneumbrella | a town that has only the one umbrella | still | rain, canopies, parasols, streets |
| Alwaysabigger | a fish, and a bigger fish, and a bigger one, and a bigger one | still | fish, mouths, anything about to be eaten |
| Palacebyelephant | a palace being moved, by elephant | still | elephants, palms, temples, processions |
| Starbear | a bear made of stars, walking over the mountains, and everybody out to look | still | stars, mountains, camps, bears |
| Inthepalm | a village in the palm of a hand | still | hands, fingers, small places, anything held |
| Cloudrepairs | a cloud being mended by people on four long ladders | still | clouds, wool, thread, mending |
| Captainsbeard | a sea captain with ships, fish and a whale in his beard | still | the sea, ships, harbours, beards |
| Skydragon | a dragon going up through the clouds after a pearl | still | scales, coils, spines, storms |
| Onetopofanother | eight animals on one another's backs, and a cake on a window sill | still | farms, stacks, anything balanced |
| Eighthands | an octopus who is the whole band | still | music, arms, tentacles |
| Windingthemoon | the moon on a crane, being wound up and polished | still | night, machines, wheels, ropes |
| Bighat | a lady in a hat with a garden on it | still | flowers, gardens, parties |
| Bigjelly | a jellyfish over a wreck, and a diver looking up | still | the deep sea, bells, drifting things |
| Cactushotel | a hotel in a cactus | still | deserts, spines, windows, the sun |
| Chairstack | somebody upside down on nine chairs | still | circuses, stacks, anything about to fall |
| Sittinggiant | a giant who has sat down for a minute, and the village that moved in | still | hills, stone, moss, villages, waiting |
| Twentymattresses | a princess on twenty mattresses, and the pea | still | beds, layers, stacks, bad nights |
| Astride | a colossus with ships between its feet | still | statues, harbours, bridges, stone |
| Northwind | the north wind blowing a town's washing away | still | storms, kites, leaves, breath |
| Everyeye | a peacock with a picture in every eye | still | feathers, fans, eyes, gardens |
| Ranuptheclock | a grandfather clock with mice up both sides | still | clocks, old houses, mice, cats |
| Kingofthepond | a frog who is a king, and the court | still | ponds, reeds, swamps, crowns |
| Longspoon | an ice cream with climbers roped to it | still | sweets, kitchens, snow, summits |
| Slowtown | a snail with a town on its shell | still | spirals, shells, streets, gardens |
| Hundredstrokes | a mermaid doing her hair while the ships wait | still | the sea, rocks, hair, scales |
| Exactchange | a machine that sells animals, and the queue | still | stations, shelves, boxes, anything in rows |
| Lasttoleave | a table lamp and every moth in the parish | still | moths, lamps, wings, late nights |
| Doorwasopen | a birdcage with the door open, and the parrot who stayed | still | birds, cages, gardens, wire |
| Nothingtowear | a lady with snakes for hair, and those who looked | still | snakes, statues, temples, tendrils |
| Lidwasloose | a jack out of its box | still | springs, toys, coils, surprises |
| Shallibemother | a teapot pouring into a cup with boats on it | still | kitchens, water, falls, pictures of tea |
| Wrongwayround | a bat asleep, wrapped up in itself | still | bats, attics, hanging things, the night |
| Nextplease | a sword in a stone, and the queue for it | still | swords, stones, blades, crowns |
| Airyinhere | a suit of armour with a family living in it | still | shells, armour, houses, husks |
| Onlysomuch | an hourglass with a beach in the top and a town in the bottom | still | sand, clocks, deserts, falling things |
| Upforthewedding | a wig with a ship in it | still | curls, ships, roses, grand rooms |
| Fourstrings | a cello with a player to every string | still | strings, songs, birds that sing |
| Popped | a bottle that has just gone off, and who is on the cork | still | bubbles, corks, fountains, parties |
| Oneleg | a heron on one leg with a boat tied to it | still | ponds, reeds, swamps, long legs |
| Nolongertired | a mummy getting up while they dust him | still | wrapped things, museums, tombs |
| Holdthereins | a seahorse with a jockey, coming second to a sofa | still | the sea, races, reefs |
| Mindbelow | a piano coming down on a parachute, with its player | still | seeds, falling things, canopies |
| Comesundone | a zip half undone, and the morning behind it | still | cloth, thread, seams, things that split |
| Somebodythere | a keyhole with somebody at it | still | eyes, doors, windows, things that stare |
| Guestsfordinner | a spider with the table laid | still | webs, traps, nets, flies |
| Crewoftwelve | a robot and everybody who works in it | still | works, engines, scrap, levers |
| Stillgoinground | a gramophone with dancers on the record | still | music, dancing, horns, things that turn |
| Roundandup | an elephant sitting on a ball, and a mouse on top of that | still | circuses, trunks, balls, balance |
| Notscared | a scarecrow having the crows to tea | still | fields, corn, crows, straw |
| Headinthesand | an ostrich with its head in the sand, and the room it has come into | still | deserts, burrows, holes, long necks |
| Nineintheair | a juggler on one wheel with nine things up, one an aunt | still | wheels, circuses, thrown things, hands |
| Bothends | a strong man with a village on one end and an elephant on the other | still | heavy things, scales, loads, beams |
| Straightenthestar | a Christmas tree with the star going on | still | firs, winter, candles, stars |
| Cleanover | the cow going over the moon, and the dish and the spoon on their way | still | the moon, cows, fields, nursery things |
| Matsatthebottom | a helter-skelter, and the pile at the bottom | still | spirals, towers, coils, the seaside |
| Throughtheeye | a camel half way through the eye of a needle | still | needles, thread, deserts, narrow places |
| Onlyashower | a watering can tipped over a town, with cats and dogs in the rain | still | rain, gardens, water, umbrellas |
| Thisisyourcard | a rabbit pulling a magician out of a hat | still | rabbits, hats, cards, tricks |
| Mindthepiano | a kangaroo moving house, with the sofa and the lamp in her pocket | still | pouches, houses, things that carry |
| Middleoftheroad | a guitar with a road up its neck and a crowd at its foot | still | strings, music, roads |
| Ithasbeenfed | a plant with teeth, a boot, and the gardener's hat | still | jaws, traps, pots, flies |
| Fishofthedayagain | a penguin waiting at table, with fish for everybody | still | ice, fish, seals, cold water |
| Justthefringe | a lion at the hairdresser with his mane in rollers | still | manes, hair, curls, combs |
| Stilldrawingit | a pencil drawing the rest of itself, as far as the feet | still | lines, wood, things that bend |
| Itisforyou | a giraffe in a telephone box, and the queue for it | still | long necks, calls, tall things, spots |
| Elevenofthem | a man asleep under eleven hats, with monkeys in the rest | still | monkeys, sleep, stacks, trees |
| Thiswonthurt | a crocodile at the dentist, with the dentist well inside | still | teeth, jaws, scales, mouths |
| Neverputmuchin | a whale in the bath, and most of the bath on the floor | still | whales, soap, bubbles, washing |
| Onemorespoonful | a baby in a high chair with a town for toys | still | small towns, food, anything held |
| Itwasallverynice | a snake round a tree, and everything it has had | still | snakes, coils, stems, long things |
| Onelegtogo | a flamingo knitting a stocking for the other leg | still | wading birds, wool, long legs |
| Whosturnisit | a tap that nobody has turned off, and a boat in the basin | still | drips, pipes, rain, leaks |
| Secondcoat | somebody on the steps putting the second coat on the night | still | paint, stars, the moon, ladders |
| Fairsfair | a hippopotamus being weighed against buns | still | heavy things, balances, pairs, pigs |
| Nobodysaidanything | a sock with a great deal to say, and a crocodile glove who disagrees | still | hands, voices, theatres, gloves |
| Abitoverdressed | a bear in a deckchair, being fanned by a penguin | still | ice, beaches, bears, summer |
| Thatoneplease | a lobster in a napkin, choosing somebody from the tank | still | claws, restaurants, tanks, dinners |
| Dryingweather | a moose with the washing out between his antlers | still | antlers, washing, things hung up |
| Onlyforaminute | a snowman who came in to warm his hands | still | snow, ice, stoves, anything melting |
| Hewasinvited | a hedgehog at a party, with one balloon left | still | prickles, balloons, parties |
| Ithasmymoney | a machine that has kept the money, and somebody most of the way in after it | still | shops, queues, coins, things that stick |
| Thistimeanet | somebody out of a cannon, and a net some way off | still | jumps, falls, tents, flying |
| Firstclasspost | a tortoise on wheels with a rocket and a letter | still | letters, slow things, snails, rockets |
| Halfofitsgone | mice at work on the moon, on overtime | still | the moon, cheese, holes, mines |
| Youcantseehim | a chameleon on the wallpaper, and the people who chose it | still | leaves, patterns, lizards, hiding |
| Closeshave | a walrus having a shave, and a penguin with the mirror | still | whiskers, soap, mirrors, cold water |
| Isitstillthere | an elephant up on a chair because of a mouse | still | elephants, mice, large animals in small rooms |
| Sitattheback | a giraffe upstairs on the bus, through the roof | still | buses, trains, long necks, queues |
| Threemoretogo | an octopus with most of its boots on | still | feet, shoes, arms, getting ready |
| Shewentupherself | a cat at the top of a tree, and a ladder that comes to half way | still | cats, trees, climbing, things stuck |
| Onemorechapter | a bear in spectacles reading to a row of small beds | still | bears, owls, armchairs, sleep |
| Agoodlikeness | a pig painting himself as a swan | still | pigs, portraits, vanity, weddings |
| Fiveminutesmore | a cockerel in a nightcap, and the clock that he has not heard | still | hens, mornings, beds, bells |
| Halfofhimishome | a dog as long as four flights of stairs | still | dogs, snakes, stairs, doors |
| Straightfromthesheep | a sheep knitting a jumper off her own back | still | sheep, goats, wool, washing |
| Dontclapyet | a hippopotamus on a wire with a parasol | still | bridges, balance, heavy things up high |
| Justtheonebiscuit | a dog on top of the furniture after one biscuit | still | dogs, shelves, things out of reach |
| Setittofour | a toaster that has sent it past the moon | still | breakfast, the moon, rockets, kitchens |
| Notsomuchmustard | a sandwich from the floor to the roof | still | picnics, lunch, layers |
| Withastraw | an anteater at a very tall milk shake | still | noses, milk, ice cream, ants |
| Mindthecarpet | a rhinoceros on a pogo stick | still | springs, jumps, neighbours, heavy things |
| Giveitabang | a bottle upside down that will not, and those who are helping | still | bottles, corks, lids, waiting |
| Thebottomline | an owl having its eyes tested | still | reading, spectacles, letters, owls |
| Shutitquickly | a wardrobe that has been opened, and who was in it | still | coats, doors, cupboards, bears |
| Makeawish | a tortoise on a birthday cake with a hundred and fifty candles | still | birthdays, cake, candles, great age |
| Itwasbyatree | a squirrel with a map on which it is by a tree | still | squirrels, nuts, digging, maps, lost things |
| Signforhim | a stork with an elephant to deliver | still | post, parcels, babies, rooftops |
| Itisallintheneck | a crane at the top of a crane, with an egg on the hook | still | building, bridges, lifting, hooks |
| Thisoneisoverdue | an orangutan putting the library back | still | books, quiet, letters, long arms |
| Heneedstogo | a stack of five bunks, and the one at the top wide awake | still | beds, night, sleep, snoring |
| Thereismoreofhim | a cat being picked up, and still on the floor | still | cats, long things, tails |
| Itisthatway | a weathercock who does not agree with the wind | still | wind, steeples, weather, directions |
| Oneofyoumustgetout | a lift with a hippopotamus, a bear, a goose, a penguin and a lady in it | still | lifts, queues, crowds, heavy things |
| Hehasgotthebottom | the rope trick, and a goat with the end of the rope | still | ropes, goats, tricks, knots |
| Whatkeptyou | a mountain with a goat already at the top of it, knitting | still | mountains, cliffs, climbs, goats |
| Itisallhers | a magpie's nest, with a bicycle in it | still | nests, treasure, spoons, lost things |
| Youmissedthecorner | a giraffe doing the windows without a ladder | still | windows, long necks, streets, washing |
| Heisnothim | a bear most of the way down a chimney | still | bears, chimneys, roofs, tight places |
| Onetallgentleman | three foxes in one long coat, buying one ticket | still | foxes, coats, hats, being let in |
| Itiscoming | a carrot with a good many rabbits on the end of it | still | roots, rabbits, moles, pulling |
| Alittleoffthetop | a poodle having her hair done, and the ladder for it | still | hair, brushes, barbers, dogs |
| Hewashesyoudry | a raccoon at the washing-up, and a pile up to the roof | still | plates, bubbles, cups, things that may fall |
| Heiscomingdown | a goat who has eaten most of the ladder, and the man on the rest | still | goats, ladders, painters, climbing |
| Itwaslikethat | a cat and the whole of a roll of paper | still | cats, paper, rolls, who did it |
| Thelastcleanone | a ghost having its hem let down | still | ghosts, sheets, washing, moths, night |
| Heisstandingin | a firefly standing in for a lighthouse | still | lamps, lighthouses, moths, ships |
| Onetoomanyinthelegs | a crocodile with the zip down, and five ducks in it | still | ducks, crocodiles, swimming, dressing up |
| Shehasletitgrow | a plait from the top of a tower, and who is on it | still | hair, towers, ropes, vines, waiting |
| Hecametostay | an elephant who has come to stay in a small house | still | houses, elephants, visitors, no room |
| Iusuallycutitup | a flamingo and one length of spaghetti | still | long necks, long legs, string, dinners |
| Walkingthedog | a monkey on a roof with a yo-yo as big as a cart | still | monkeys, wheels, string, roofs |
| Goldenallover | a dragon toasting for everybody, on a very long fork | still | fires, dragons, smoke, supper out of doors |
| Itisquitesafe | a jelly six floors high, with an uncle in it | still | spoons, parties, things that wobble |
| Lethimoutabit | a kite flying its boy | still | wind, kites, balloons, clouds, gliding |
| Doublewindsor | a gorilla whose tie is a python | still | snakes, apes, mirrors, getting dressed |
| Upperiscope | a mole with a periscope, and the gardener over the wrong hole | still | moles, roots, gardens, worms, under things |
| Shelaiditherself | a hen on an egg as tall as a house | still | eggs, birds, nests, unlikely claims |
| Nearlyhadit | a frog with his tongue out as far as the ceiling, after a mark | still | frogs, flies, tongues, near misses |
| Threeturnsandstop | a clockwork rabbit, and the mice who are winding him | still | clocks, mice, machines, toys |
| Whereistherestofme | a sea serpent with a map, and some of him further along | still | serpents, seas, being lost, very long things |
| Itwasonlydamp | a yeti after the drier | still | snow, baths, fur, warm air |
| Hehasgotoff | a horse who has got off the roundabout, pole and all | still | horses, fairs, going round, setting off |
| Itgoesonlikethat | a rabbit out of a hat, with a hat, with a rabbit in it | still | hats, tricks, things on things |
| Blowintothisend | a tuba, a mouse, and all that has come out of the other end | still | pipes, bands, wind, noise |
| Goodevening | a shark who has called about the room, with flowers | still | sharks, teeth, doors, visitors |
| Itpicksupeverything | a carpet sweeper that has had the cat, the bicycle and an aunt | still | dust, bags, brushes, tidy people |
| Oneofeach | a polar bear with a cornet, who did not like to choose | still | bears, ice, scoops, seasides |
| Mindthecandles | a walrus on the chandelier, and the dance underneath | still | tusks, candles, crystals, ballrooms |
| Therightwayup | a bat with the paper, which he has got the right way up | still | bats, roosts, upside down things, evenings |
| Isthatyours | a hippopotamus whose bath has come through the ceiling | still | water, bubbles, heavy things, falling |
| Hehasnotsaid | a heron stood in the hall, and everybody's coats | still | long legs, patience, birds, hats |
| Thirdonedown | a chest of drawers, with somebody in every one | still | boxes, burrows, holes, hidden things |
| Topfloorfront | a stag whose antlers have been let as rooms | still | antlers, branches, trees, lodgings |
| Justthelastbit | a beaver with one bite to go, and those who live upstairs | still | trees, bark, teeth, woods |
| Couldyouturnitdown | a thermometer, and the penguins who have been up to see about it | still | cold, heat, deserts, ice |
| Doorstomanual | an albatross who is taking passengers | still | birds, journeys, windows, queues |
| Shutthedoorplease | a refrigerator with a family of penguins in it | still | ice, eggs, cheese, kitchens |
| Mindthewetink | a fountain pen, and the blot that is getting up | still | paper, letters, paint, octopuses |
| Eitherendofit | a cat fishing for a fish who is fishing for a cat | still | boats, lakes, harbours, nets |
| Isthisoneanybodys | a pig in a cocktail glass, with everything else in it | still | baths, drinks, fruit, bubbles |
| Lastonehome | a lamp-post, and the moths dancing round it | still | night, lamps, dancing, streets |
| Onestickplease | a sheep on a stick, being sold as candyfloss | still | clouds, wool, fairs, fluff |
| Whosearethose | somebody's drawers up the flagpole, and the parade | still | wind, washing, socks, hats |
| Nobodysawathing | a cat burglar on the drainpipe, and eleven windows | still | cats, windows, walls, towns |
| Idontknowhowitstaysup | a lady whose hair has bees | still | bees, flowers, coils, haircuts |
| Nobodysneeze | a bear on one wheel on a wire, and all that is on his head | still | wheels, bridges, webs, balance |
| Startagainfromthebottom | a giraffe who has done his shirt up one button out | still | long necks, buttons, spots, going out |
| Ithasalwaysleaned | a leaning tower, and the tortoise it is leaning on | still | towers, ruins, shells, patience |
| Fromthebottomplease | a tube of toothpaste, and two elephants with a difference of opinion | still | teeth, foam, tubes, marriages |
| Goeswithanything | a very long dog who has gone round the hat stand | still | dogs, coils, hats, halls |
| Isitmeantobethiscold | an elephant in the shower, and a mouse at the taps | still | rain, bubbles, waterfalls, elephants |
| Tryingnotto | a dragon under a pepper mill, trying not to | still | dragons, smoke, volcanoes, spice |
| Shehasntnoticed | a heron who is being the standard lamp | still | herons, lamps, evenings, knitting |
| Itlikesthetune | a fireman playing to his hose, and the hose coming up out of its basket | still | snakes, coils, fire, water |
| Toughone | a soldier with a nut that will not, and the squirrels on the lever | still | nuts, seeds, squirrels, teeth |
| Missedabit | a whale stood on his tail, having his windows done | still | whales, towers, windows, tides |
| Bothlacesatonce | a pair of boots, and the mice who are tying them to each other | still | boots, mice, knots, mornings |
| Toytheatre | a ship at sea in a toy theatre, between rows of cardboard waves | still, in three depths | ships, stages, storms, toys |
| Cottagewood | a wood at night, and one lit window a long way in | still, in three depths | woods, owls, fairy tales, being lost |
| Backrow | the view from the cheap seats: heads, one tall hat, and a very small singer | still, in three depths | music, theatres, crowds, waiting |
| Viaductpass | fir trees, a train on a viaduct, and the mountains it is going through | still, in three depths | railways, mountains, bridges, snow |
| Tigerleaves | great leaves, a tiger who believes that nobody can see it, and a lost temple | still, in three depths | jungles, cats, ruins, hiding |
| Lastcaravan | a cactus, a line of camels, and pyramids they will not get to tonight | still, in three depths | deserts, dunes, long walks, heat |
| Nextdoor | a garden fence with cats on it, the washing, and everybody at their windows | still, in three depths | gardens, washing, gossip, houses |
| Millpond | reeds with a heron in them, a boat that has stopped for lunch, and a windmill | still, in three depths | ponds, rivers, birds, slow afternoons |
| Othersideoftheglass | hands on the glass, a reef, and a whale shark who takes a long time to go by | still, in three depths | the sea, fish, reefs, outings |
| Tentomidnight | railings, the ghosts who are early, and a church clock that says ten to | still, in three depths | ghosts, graves, bats, clocks |
| Ferncountry | tree ferns, a very long neck having its breakfast, and a volcano clearing its throat | still, in three depths | dinosaurs, fossils, volcanoes, ferns |
| Chimneypots | cats and chimney pots, the houses across the way, and the tall part of town | still, in three depths | roofs, towns, smoke, night |
| Onelongone | a dog with one end of the sausages, and the butcher with the other | still | dogs, strings, loops, shops |
| Pleasedonottouchhim | an electric eel up a pole, and the houses he is lighting | still | eels, sparks, lamps, wires |
| Onlyasfarasthewall | a hen in a catapult, with her goggles on | still | birds, launches, targets, nerve |
| Shewillneverguess | a giraffe, wrapped up as a present | still | presents, string, long necks, secrets |
| Ohhesover | an elephant at the pole vault, on his way over | still | elephants, sport, height, bars |
| Sheisnotdoingit | a cow sat on the moon with her arms folded, who is not going to jump it | still | moons, cows, nursery rhymes, nights |
| Donotlookdown | a hippopotamus on the tightrope, and four people with a sheet | still | ropes, circuses, balance, height |
| Thatisnotthebell | a monkey on a bough, and those who are ringing his tail | still | monkeys, tails, rain, doors |
| Maybetheshallowend | a penguin on the high board, and the pool frozen over | still | ice, penguins, diving, winter |
| Observatory | an observatory with its dome open and its wall off | still | stars, planets, lenses |
| Museum | a museum after closing, when the mummy goes for a walk | still | bones, whales, armour, old things |
| Reefwall | the wall of a reef, with somebody in every hole | still | reefs, eels, octopuses, urchins |
| Bodyworks | somebody standing still, and the staff inside who are not | still | hearts, lungs, blood, bones |
| Baobab | a baobab in the dry season, and all who have an arrangement with it | still | dry country, elephants, giraffes |
| Contraption | a machine for boiling one egg | still | clocks, gears, eggs, machines |
| Symphony | an orchestra stacked to the roof, and the triangle, counting | still | music, instruments, sound |
| Rainforest | a rainforest from the river to the sun, every floor let | still | jungle, frogs, big cats, vines |
| Welldeep | a well with its side off, and the frog at the bottom | still | wells, frogs, digging, wishes |
| Spacestation | a space station with its wall off, and the cat adrift | still | rockets, satellites, orbits |

Never put a sky drawn in lines (Currents, Marbling, Barometer, Lattice, Elder, Leadlight, Tissue, Grooves, Raindrop, Curtainup, Scenery, Cloister, Galleries, Undercroft, Heavysea, Movement, Controlroom, Blueprint, Letter, Library, Starchart) behind a wall drawn in lines: the two tangle and neither reads.

A wall made of small solid shapes (Geese, Butterflies, Pinwheels, Bats) is dark violet: put a black sky behind it, never Dawn or Tissue,
whose blue is as dark as the birds are and swallows them.

Motes: Splinter, Leaf, Samara, Pappus, Snowflake, Grain, Spore, Barb, Helix, Ring, Petal, Feather, Minnow, Drop, Ash, Burr,
Confetti, Dart (a paper plane), Star, Note (a quaver), Button, Whelk, Bee, Spark,
Bubbles, Rain (a handful of long threads), Jelly (a small jellyfish), Tadpole, Rod (a microbe and its whips), Gull,
Butterfly, Key, Coin, Spoon, Bolt, Boat (a folded paper boat), Diatom, Needles (pine), Krill, Salt (three cubes), Sherd (a piece of a pot), Bone,
Shaving (a curl of wood), Copepod, Acorn, Sprig (the end of a fern),
Fly, Eggshell, Tooth, Fishbone, Toadcap, Ladybird, Dragonfly, Trio (a water molecule), Umbrella, Envelope, Balloon, Teacup, Paw (a print), Scallop, Duckling, Gingerbread, Mitten, Brick, Pawn, Cherries, Pip, Amphora, Candle, Seahorse, Sock, Emmet (an ant), Tumbleweed, Pumpkin, Snowman, Moth, Ghost, Bulb (a light bulb), Froglet, Cog, Chilli, Die, Phage, Antibody, Corpuscle (a red blood cell), Skyrocket, Pencil, Mouse, Bat, Peg, Nail, Fishhook, Shoe (a horseshoe), Cork, Arrow, Quill, Popcorn, Clover, Rose, Shuttlecock, Carrot, Lantern, Firefly, Ticket, Icicle, Iceskate, Bauble, Handbell, Welly, Bucket, Anchor, Lilypad, Lifebelt, Bowler, Saturn, Crown, Bugle, Screw, Spanner, Mallet, Match, Ammonite, Trilobite, Barley, Toast, Apple, Banana, Heart, Thunderbolt, Specs, Bottle, Sandglass, Fork, Comet, Book, Suitcase, Locomotive, Crab, Doughnut, Cheese, Icecream, Strawberry, Pinecone, Snail, Spider, Caterpillar, Chair, Scissors, Reel, Sword, Shield, Scroll, Flask, Magnet, Telescope, Nest, Cactus, Ladder, and `Dust` for the shared one.
Layouts: `even`, `streams` (winding strands), `layers` (shells within shells), `clumps` (puffs), and twenty-seven that draw one
figure across the whole cell: `rings` (three leaning hoops), `rays` (beams from the core), `braid` (one great plaited ring),
`whorl` (two arms winding out, like a galaxy's), `disc` (a flat ring with gaps, like a planet's),
`globes` (eight hollow balls), `funnel` (three ribbons winding up a throat that opens), `pillars` (a wood of columns),
`knot` (one fat rope tied in a trefoil), `twine` (two ropes winding round each other), `fountain` (six jets rising and falling away),
`arches` (four bows, like a rainbow's), `hourglass` (two cones of rings meeting at the core), `swell` (sheets rolling like a sea),
`beads` (ten balls on a string round the core), and the twelve whole things of `parts/figures.py`: `stairs` (a post with two flights
winding up it), `lotus` (three cups of petals), `comets` (six, each going round its own way with a tail), `spikes` (twelve points, a glass
star), `ladder` (two ropes winding, and the rungs), `ripples` (a pond just disturbed), `bell` (a jellyfish), `shell` (a nautilus), `planet`
(a ball with a flat ring), `propeller`, `heart` and `crown`. Those twenty-seven draw their motes 1.8 times
the size (`SnowChanger.shardSize`; at the old size the figure was lost in the game), so give them to open cells: in a cell of
broad walls the figure is hidden. From inside a cell the pilot feels a figure more than sees it (twelve flown, 2026-12-28): a bell is a
dome overhead, ripples are sheets, a crown is a stream. So choose one for where it puts the motes, not for its name; drawn first as
4,000 dots, a broad sheet or a thick rope still reads and a thin chain or a honeycomb does not. The count of motes is the same
in each, and the emptiest place still gets some. The last twenty-three are written only for the motes some cell strews that way
(every mote every way would be a thousand files), so after giving one to a cell run `cell_parts.py write` before `cell.py write`.

**Drawing a new layout.** Append it to `CytoplasmLayout` and to `shards.py` with the same numbers in both. Give it a hard edge
(`clip((width - distance) / small)`): a soft one disappears in the few motes strewn everywhere else. Its average density over the
cell should be 0.05 or more, or the 48 tries run out and the rest falls as haze. A spider's web and the edges of a cage were
drawn too thin for that and dropped. Seen in the game: `beads` and `hourglass` read best, `knot`, `twine` and `fountain` read as
streams with a direction, `arches` and `swell` are the faintest.
There are only some four thousand motes, so what reads is a few broad sheets or a rope a tenth of the cell thick (2026-12-28): a spring
of twelve turns, a honeycomb, boxes within boxes and a band with one twist were all drawn and lost. Try a figure as four thousand dots from
outside and from inside before writing any C#, and compare the two twins on the same twenty thousand places.

**Two motes in one field.** A pair is named as a mote is, `"cytoplasm": ("Orchard", "streams")`. `SnowChanger.companion` is the
second shard and `companionEvery` says how rare it is; the count, the places and the way they point do not change, and both
wear the first one's material, so a cell's tint reaches both. It costs one more draw call. To add one, write a line in
`shards.PAIRS`: the first is the weather, the second the thing looked for in it, so make the second the more knowable shape.

| Pair | What it is | Made of |
|---|---|---|
| Orchard | petals, and a bee among them | Petal, one in 6 a Bee |
| Oakfall | leaves coming down with the acorns | Leaf, one in 5 a Acorn |
| Pinewood | snow, and needles shaken off with it | Snowflake, one in 3 a Needles |
| Seafront | rain, and gulls out in it | Rain, one in 7 a Gull |
| Puddle | paper boats among the drops | Drop, one in 6 a Boat |
| Pond | bubbles, and the tadpoles that made them | Bubbles, one in 3 a Tadpole |
| Cinders | burnt paper, and what is still alight | Ash, one in 4 a Spark |
| Wreck | broken pots and loose coins | Sherd, one in 4 a Coin |
| Workbench | wood shavings and dropped bolts | Shaving, one in 4 a Bolt |
| Kitchen | spilt salt and the spoons | Salt, one in 4 a Spoon |
| Meadow | dandelion seed and butterflies | Pappus, one in 6 a Butterfly |
| Plankton | glass boats, and what grazes on them | Diatom, one in 3 a Copepod |
| Swarm | krill, and jellyfish drifting through | Krill, one in 6 a Jelly |
| Birdsong | down, and a tune in it | Feather, one in 3 a Note |
| Midnight | dust with stars in it | Grain, one in 6 a Star |
| Dig | sand with bones in it | Grain, one in 6 a Bone |
| Understorey | spores, and the fern they came from | Spore, one in 3 a Sprig |
| Culture | corkscrews and rods on one slide | Helix, one in 2 a Rod |
| Reef | small fish and their bubbles | Bubbles, one in 2 a Minnow |
| Pockets | buttons and keys | Button, one in 3 a Key |
| Parade | paper planes through confetti | Confetti, one in 4 a Dart |
| Tideline | hoops of foam and turret shells | Ring, one in 3 a Whelk |
| Hedgerow | burrs and winged seeds | Burr, one in 3 a Samara |
| Cavern | crystal chips and dripping water | Splinter, one in 3 a Drop |
| Cobweb | down, and now and then a fly | Pappus, one in 4 a Fly |
| Hatchery | feathers and broken eggs | Feather, one in 3 an Eggshell |
| Feeding | what is left after dinner | Fishbone, one in 3 a Tooth |
| Quayside | rain on a fish market | Rain, one in 6 a Fishbone |
| Toadwood | spores, and what dropped them | Spore, one in 4 a Toadcap |
| Lawn | fern ends and ladybirds | Sprig, one in 5 a Ladybird |
| Reedbed | drops, and dragonflies over them | Drop, one in 5 a Dragonfly |
| Solution | bubbles, and water at its smallest | Bubbles, one in 2 a Trio |
| Downpour | rain, and people caught in it | Rain, one in 7 an Umbrella |
| Mailroom | confetti and the post | Confetti, one in 3 an Envelope |
| Fairground | confetti, and balloons let go | Confetti, one in 5 a Balloon |
| Teatime | petals in the tea things | Petal, one in 5 a Teacup |
| Tracks | dust, with paw prints in it | Grain, one in 4 a Paw |
| Seabed | sand and scallop shells | Grain, one in 4 a Scallop |
| Bathtime | bubbles and bath ducks | Bubbles, one in 4 a Duckling |
| Bakery | sugar and gingerbread men | Salt, one in 4 a Gingerbread |
| Snowday | snow and lost mittens | Snowflake, one in 6 a Mitten |
| Playroom | scraps and toy bricks | Confetti, one in 3 a Brick |
| Endgame | draughts and pawns | Coin, one in 3 a Pawn |
| Cordial | juice and cherries | Drop, one in 3 a Cherries |
| Harvest | leaves and small pumpkins | Leaf, one in 5 a Pumpkin |
| Slicing | juice and pips | Drop, one in 2 a Pip |
| Tomb | sherds and whole jars | Sherd, one in 4 an Amphora |
| Vespers | soot and candles | Ash, one in 5 a Candle |
| Eelgrass | bubbles and seahorses | Bubbles, one in 5 a Seahorse |
| Laundry | suds and odd socks | Bubbles, one in 4 a Sock |
| Foragers | cut leaves and ants | Leaf, one in 2 an Emmet |
| Drought | dust and tumbleweeds | Grain, one in 5 a Tumbleweed |
| Snowmen | snow and snowmen | Snowflake, one in 6 a Snowman |
| Lamplight | dust and moths | Grain, one in 4 a Moth |
| Haunting | soot and ghosts | Ash, one in 5 a Ghost |
| Filament | sparks and light bulbs | Spark, one in 4 a Bulb |
| Croaking | rain and small frogs | Rain, one in 4 a Froglet |
| Horology | brass shavings and cogs | Shaving, one in 3 a Cog |
| Spice | salt and chillies | Salt, one in 4 a Chilli |
| Wager | coins and dice | Coin, one in 3 a Die |
| Infection | germs and the viruses that land on them | Rod, one in 3 a Phage |
| Immunity | drops and antibodies | Drop, one in 2 an Antibody |
| Bloodstream | plasma and red cells | Drop, one in 2 a Corpuscle |
| Fireworks | sparks and rockets | Spark, one in 5 a Skyrocket |
| Schoolroom | shavings and pencils | Shaving, one in 4 a Pencil |
| Crumbs | crumbs and mice | Grain, one in 5 a Mouse |
| Roost | splinters and bats | Splinter, one in 4 a Bat |
| Linen | petals and clothes pegs | Petal, one in 4 a Peg |
| Joinery | shavings and nails | Shaving, one in 3 a Nail |
| Angling | drops and fish hooks | Drop, one in 4 a Fishhook |
| Farriery | sparks and horseshoes | Spark, one in 4 a Shoe |
| Uncorked | bubbles and corks | Bubbles, one in 4 a Cork |
| Volley | splinters and arrows | Splinter, one in 3 a Arrow |
| Scriptorium | sand for the ink, and quills | Grain, one in 4 a Quill |
| Matinee | salt and popcorn | Salt, one in 3 a Popcorn |
| Luck | sprigs and four-leaved clovers | Sprig, one in 4 a Clover |
| Valentine | petals and whole roses | Petal, one in 4 a Rose |
| Rally | feathers and shuttlecocks | Feather, one in 3 a Shuttlecock |
| Kitchengarden | soil and carrots | Grain, one in 4 a Carrot |
| Procession | sparks and lanterns | Spark, one in 5 a Lantern |
| Glowflies | spores and fireflies | Spore, one in 3 a Firefly |
| Fare | what the clippers cut out, and tickets | Confetti, one in 3 a Ticket |
| Thaw | drops, and icicles letting go | Drop, one in 3 a Icicle |
| Rink | snow and skating boots | Snowflake, one in 5 a Iceskate |
| Yuletide | snow and glass balls | Snowflake, one in 4 a Bauble |
| Ringing | notes and handbells | Note, one in 3 a Handbell |
| Splashing | rain and rubber boots | Rain, one in 5 a Welly |
| Bailing | drops and buckets | Drop, one in 5 a Bucket |
| Moorings | bubbles and anchors | Bubbles, one in 5 a Anchor |
| Lilypond | drops and lily pads | Drop, one in 4 a Lilypad |
| Overboard | bubbles and lifebelts | Bubbles, one in 5 a Lifebelt |
| Commuters | rain and bowler hats | Rain, one in 5 a Bowler |
| Spaceflight | stars and ringed worlds | Star, one in 5 a Saturn |
| Coronation | confetti and crowns | Confetti, one in 4 a Crown |
| Fanfare | confetti and bugles | Confetti, one in 4 a Bugle |
| Fixings | splinters and screws | Splinter, one in 3 a Screw |
| Repairs | shavings and spanners | Shaving, one in 4 a Spanner |
| Carpentry | splinters and mallets | Splinter, one in 4 a Mallet |
| Kindling | ash and lit matches | Ash, one in 4 a Match |
| Fossils | sand and ammonites | Grain, one in 4 a Ammonite |
| Ordovician | sand and trilobites | Grain, one in 4 a Trilobite |
| Threshing | chaff and ears of barley | Grain, one in 3 a Barley |
| Breakfast | salt and buttered toast | Salt, one in 4 a Toast |
| Windfalls | leaves and apples | Leaf, one in 4 a Apple |
| Tropics | drops and bananas | Drop, one in 4 a Banana |
| Sweethearts | petals and hearts | Petal, one in 3 a Heart |
| Thunderstorm | rain and bolts of lightning | Rain, one in 5 a Thunderbolt |
| Reading | feathers and spectacles | Feather, one in 4 a Specs |
| Castaway | drops and corked bottles | Drop, one in 5 a Bottle |
| Waiting | sand and hourglasses | Grain, one in 4 a Sandglass |
| Supper | salt and forks | Salt, one in 3 a Fork |
| Meteors | sparks and comets | Spark, one in 4 a Comet |
| Bookshop | feathers, and books fallen open | Feather, one in 4 a Book |
| Departures | paper scraps and suitcases | Confetti, one in 4 a Suitcase |
| Trainset | ash and small steam engines | Ash, one in 4 a Locomotive |
| Rockpool | drops and crabs | Drop, one in 4 a Crab |
| Elevenses | sugar and doughnuts | Salt, one in 4 a Doughnut |
| Larder | crumbs and wedges of cheese | Grain, one in 4 a Cheese |
| Promenade | drops and dropped ice creams | Drop, one in 5 a Icecream |
| Strawberries | leaves and strawberries | Leaf, one in 4 a Strawberry |
| Firwood | snow and pine cones | Snowflake, one in 4 a Pinecone |
| Afterrain | rain, and the snails that come out in it | Rain, one in 4 a Snail |
| Webbing | silk, and what made it | Pappus, one in 4 a Spider |
| Nibbling | leaves, and what is eating them | Leaf, one in 4 a Caterpillar |
| Movingday | splinters and chairs | Splinter, one in 5 a Chair |
| Haircut | feathery snips and scissors | Feather, one in 4 a Scissors |
| Haberdashery | buttons and reels of thread | Button, one in 3 a Reel |
| Duelling | sparks and swords | Spark, one in 4 a Sword |
| Heraldry | petals and shields | Petal, one in 4 a Shield |
| Decrees | ash and scrolls | Ash, one in 4 a Scroll |
| Laboratory | bubbles and flasks | Bubbles, one in 4 a Flask |
| Filings | iron filings and magnets | Splinter, one in 4 a Magnet |
| Stargazing | stars, and telescopes to see them with | Star, one in 4 a Telescope |
| Nesting | feathers and nests | Feather, one in 5 a Nest |
| Mirage | sand and cactuses | Grain, one in 5 a Cactus |
| Scrumping | leaves, and ladders to reach them | Leaf, one in 5 a Ladder |
| Migration | feathers and swallows | Feather, one in 4 a Swallow |
| Icefloe | bubbles and penguins | Bubbles, one in 4 a Penguin |
| Firstswim | bubbles and small turtles | Bubbles, one in 4 a Hatchling |
| Inkcloud | spores and squid | Spore, one in 4 a Squid |
| Leaflitter | leaves and stag beetles | Leaf, one in 4 a Beetle |
| Shelling | fern ends and pea pods | Sprig, one in 3 a Peapod |
| Bulbfield | petals and tulips | Petal, one in 3 a Tulip |
| Advent | snow and holly | Snowflake, one in 4 a Holly |
| Blowyday | leaves and kites | Leaf, one in 5 a Kite |
| Folding | petals and paper cranes | Petal, one in 4 a Papercrane |
| Liftoff | sparks and rockets | Spark, one in 4 a Rocket |
| Overhead | stars and satellites | Star, one in 4 a Satellite |
| Toasting | bubbles and wine glasses | Bubbles, one in 4 a Wineglass |
| Fryup | salt and frying pans | Salt, one in 5 a Skillet |
| Woodcutting | shavings and axes | Shaving, one in 4 a Axe |
| Digging | sand and spades | Grain, one in 4 a Shovel |
| Lastpiece | buttons and pieces of a jigsaw | Button, one in 2 a Jigsaw |
| Recital | notes and violins | Note, one in 3 a Violin |
| Catacomb | ash and skulls | Ash, one in 4 a Skull |
| Airdrop | dandelion seeds and parachutes | Pappus, one in 4 a Parachute |
| Coastguard | bubbles and sharks | Bubbles, one in 5 a Shark |
| Glide | krill and manta rays | Krill, one in 5 a Manta |
| Eightarms | sand and octopuses | Grain, one in 4 an Octopus |
| Lobsterpot | salt and lobsters | Salt, one in 4 a Lobster |
| Snakegrass | leaves and snakes | Leaf, one in 4 a Viper |
| Hibernation | leaves and hedgehogs | Leaf, one in 4 a Hedgehog |
| Warren | sprigs and rabbits | Sprig, one in 4 a Rabbit |
| Nightwatch | feathers and owls | Feather, one in 4 an Owl |
| Suntrap | splinters and geckos | Splinter, one in 4 a Gecko |
| Underarock | sand and scorpions | Grain, one in 4 a Scorpion |
| Daisychain | petals and daisies | Petal, one in 2 a Daisy |
| Perry | leaves and pears | Leaf, one in 4 a Pear |
| Birthday | confetti and cupcakes | Confetti, one in 4 a Cupcake |
| Sawmill | shavings and saws | Shaving, one in 4 a Saw |
| Studio | drops of paint and brushes | Drop, one in 3 a Paintbrush |
| Downhill | snowflakes and sledges | Snowflake, one in 4 a Sledge |
| Marchpast | notes and drums | Note, one in 4 a Drum |
| Bedtime | stars and new moons | Star, one in 4 a Crescent |
| Tether | stars and somebody in a space suit | Star, one in 4 an Astronaut |
| Broomcupboard | ash and broomsticks | Ash, one in 4 a Broomstick |
| Catflap | feathers and cats | Feather, one in 4 a Cat |
| Chimneys | snow and cottages | Snowflake, one in 4 a Cottage |
| Highfive | confetti and hands | Confetti, one in 3 a Hand |
| Digdeep | broken bits and pickaxes | Sherd, one in 4 a Pickaxe |
| Nightshift | dust and miners' hats | Dust, one in 4 a Hardhat |
| Cartload | shavings and cartwheels | Shaving, one in 4 a Cartwheel |
| Milking | petals and cows | Petal, one in 4 a Cow |
| Billygoat | splinters and goats | Splinter, one in 4 a Goat |
| Afterdark | leaves and foxes | Leaf, one in 4 a Fox |
| Sty | drops and pigs | Drop, one in 4 a Pig |
| Thereshe | bubbles and whales | Bubbles, one in 4 a Whale |
| Smile | bubbles and crocodiles | Bubbles, one in 4 a Crocodile |
| Saltroad | sand and camels | Grain, one in 4 a Camel |
| Downhillfast | leaves and bicycles | Leaf, one in 4 a Bicycle |
| Threeatonce | rain and buses | Rain, one in 4 a Bus |
| Ballgown | feathers and frocks | Feather, one in 4 a Dress |
| Dryingday | thistledown and trousers | Pappus, one in 4 a Trousers |
| Tenpastten | thistledown and clocks | Pappus, one in 4 a Shopclock |
| Wardrobe | buttons and coat hangers | Button, one in 3 a Coathanger |
| Waterside | drops and herons | Drop, one in 4 a Heron |
| Treeline | snow and fir trees | Snowflake, one in 4 a Firtree |
| Sheepcount | thistledown and sheep | Pappus, one in 4 a Sheep |
| Fetch | leaves and dogs | Leaf, one in 4 a Dog |
| Picnicthief | snow and bears | Snowflake, one in 4 a Bear |
| Treetops | leaves and giraffes | Leaf, one in 4 a Giraffe |
| Bounce | grains and kangaroos | Grain, one in 4 a Roo |
| Swingby | petals and monkeys | Petal, one in 4 a Monkey |
| Slowlane | bubbles and turtles | Bubbles, one in 4 a Turtle |
| Hoverby | petals and hummingbirds | Petal, one in 4 a Hummingbird |
| Raceday | confetti and runners | Confetti, one in 4 a Sprinter |
| Pirouette | feathers and dancers | Feather, one in 4 a Ballerina |
| Backflip | drops and divers | Drop, one in 4 a Diver |
| Campsite | sparks and tents | Spark, one in 4 a Tent |
| Millers | feathers and windmills | Feather, one in 4 a Gristmill |
| Guidinglight | rain and lighthouses | Rain, one in 4 a Beacontower |
| Desertisland | rings and palm trees | Ring, one in 4 a Palm |
| Sonata | splinters and clefs | Splinter, one in 3 a Clef |
| Downscope | bubbles and very small submarines | Bubbles, one in 4 a Midgetsub |
| Airlift | snow and helicopters | Snowflake, one in 4 a Helicopter |
| Brewup | leaves and kettles | Leaf, one in 4 a Kettle |
| Barrowload | petals and wheelbarrows | Petal, one in 4 a Barrow |
| Crackofdawn | petals and cockerels | Petal, one in 4 a Cockerel |
| Highpasture | snow and llamas | Snowflake, one in 4 a Llama |
| Leapyear | drops and leaping frogs | Drop, one in 4 a Leapfrog |
| Moosecall | snow and moose | Snowflake, one in 4 a Moose |
| Newarrival | feathers and storks | Feather, one in 4 a Stork |
| Notgoneyet | leaves and dodos | Leaf, one in 4 a Dodo |
| Onlyatlowtide | bubbles and mermaids | Bubbles, one in 4 a Mermaid |
| Onceuponatime | sparks and unicorns | Spark, one in 4 a Unicorn |
| Surfsup | drops and surfers | Drop, one in 4 a Surfer |
| Lovestruck | petals and cherubs | Petal, one in 4 a Cherub |
| Hallowseve | leaves and witches | Leaf, one in 4 a Broomrider |
| Partytrick | confetti and balloon dogs | Confetti, one in 4 a Balloondog |
| Zipalong | rings and scooters | Ring, one in 4 a Scooter |
| Greenfingers | petals and watering cans | Petal, one in 4 a Wateringcan |
| Latenightjazz | rain and saxophones | Rain, one in 4 a Saxophone |
| Plucked | feathers and harps | Feather, one in 4 a Harp |
| Twouponeacross | grains and chess knights | Grain, one in 4 a Knight |
| Waxed | splinters and moustaches | Splinter, one in 4 a Moustache |
| Sunnyspell | sparks and dark glasses | Spark, one in 4 a Shades |
| Charmed | grains and cobras | Grain, one in 4 a Cobra |
| Goodcatch | drops and pelicans | Drop, one in 4 a Pelican |
| Canopybar | leaves and toucans | Leaf, one in 4 a Toucan |
| Flatout | grains and ostriches | Grain, one in 4 a Runningbird |
| Afterlightsout | leaves and kiwis | Leaf, one in 4 a Kiwi |
| Onduty | grains and meerkats | Grain, one in 4 a Meerkat |
| Hauledout | snow and walruses | Snowflake, one in 4 a Whiskers |
| Rightofway | grains and rhinoceroses | Grain, one in 4 a Onehorn |
| Underice | bubbles and narwhals | Bubbles, one in 4 a Narwhal |
| Cretaceous | ash and pterodactyls | Ash, one in 4 a Pterodactyl |
| Herebe | sparks and dragons | Spark, one in 4 a Dragon |
| Halfandhalf | petals and centaurs | Petal, one in 4 a Centaur |
| Treasurefleet | drops and galleons | Drop, one in 4 a Tallship |
| Assemblyline | splinters and robots | Splinter, one in 4 a Tinman |
| Freshpowder | snow and skiers | Snowflake, one in 4 a Skier |
| Onewheel | confetti and unicyclists | Confetti, one in 4 a Unicyclist |
| Nurseryfloor | feathers and rocking horses | Feather, one in 4 a Rocker |
| Seventyeight | rain and gramophones | Rain, one in 4 a Gramophone |
| Ploughing | grains and tractors | Grain, one in 4 a Traction |
| Firstouting | petals and prams | Petal, one in 4 a Babycarriage |
| Threewishes | sparks and magic lamps | Spark, one in 4 a Genielamp |
| Bullseye | darts and archers | Dart, one in 4 a Archer |
| Fore | dust and golfers | Grain, one in 4 a Golfswing |
| Northbyabit | leaves and weathercocks | Leaf, one in 4 a Weathercock |
| Upstairswindows | confetti and people on stilts | Confetti, one in 4 a Stiltwalker |
| Rutting | leaves and great stags | Leaf, one in 4 a Greatstag |
| Sunworship | petals and lemurs | Petal, one in 4 a Ringtail |
| Antsforsupper | dust and anteaters | Grain, one in 4 a Anteater |
| Showingoff | feathers and peacocks | Feather, one in 4 a Peacocktail |
| Offthecliff | darts and hang gliders | Dart, one in 4 a Hangglider |
| Stiffbreeze | drops and windsurfers | Drop, one in 4 a Sailboard |
| Sundayclub | petals and penny farthings | Petal, one in 4 a Pennyfarthing |
| Goingup | bricks and tower cranes | Brick, one in 5 a Towercrane |
| Onthestoop | snow and rocking chairs | Snowflake, one in 4 a Rockingchair |
| Concerto | notes and grand pianos | Note, one in 4 a Openpiano |
| Candlelit | sparks and candlesticks | Spark, one in 4 a Candelabra |
| Fourlegsatdawn | dust and sphinxes | Grain, one in 4 a Riddler |
| Blurryphotograph | snow and something large | Snowflake, one in 4 a Bigfoot |
| Halfabeatbehind | confetti and drummers | Confetti, one in 4 a Drummerboy |
| Nonet | stars and trapeze artists | Star, one in 4 a Trapeze |
| Roadworks | splinters and diggers | Splinter, one in 4 a Backhoe |
| Eightseconds | dust and bucking horses | Grain, one in 4 a Bronco |
| Overthebar | feathers and pole vaulters | Feather, one in 4 a Polevault |
| Personalbest | darts and javelin throwers | Dart, one in 4 a Javelineer |
| Buzzerbeater | stars and people leaping with a ball | Star, one in 4 a Slamdunk |
| Cleanandjerk | rings and weightlifters | Ring, one in 4 a Stronglift |
| Upsidedownday | confetti and people on their hands | Confetti, one in 4 a Handstand |
| Touche | splinters and fencers | Splinter, one in 4 a Enguarde |
| Allfools | confetti and jesters | Confetti, one in 4 a Jester |
| Crowsdontmind | barley and scarecrows | Barley, one in 4 a Strawman |
| Quietafternoon | drops and people fishing | Drop, one in 4 a Rodandline |
| Wheredidiputit | acorns and squirrels | Acorn, one in 4 a Squirrel |
| Longstare | leaves and mantises | Leaf, one in 4 a Mantis |
| Boxingmatch | petals and hares | Petal, one in 4 a Marchhare |
| Nofootholds | snow and ibexes | Snowflake, one in 4 a Ibex |
| Redrag | dust and bulls | Grain, one in 4 a Toro |
| Homework | pencils and desk lamps | Pencil, one in 4 a Desklamp |
| Tenfold | diatoms and microscopes | Diatom, one in 4 a Labscope |
| Hemming | buttons and sewing machines | Button, one in 4 a Stitcher |
| Wonkywheel | tickets and shopping trolleys | Ticket, one in 4 a Shoppingtrolley |
| Noongun | ash and cannons | Ash, one in 4 a Fieldgun |
| Ancientgames | leaves and discus throwers | Leaf, one in 4 a Discusman |
| Overthethird | darts and hurdlers | Dart, one in 4 a Hurdler |
| Backwardsonpurpose | drops and scullers | Drop, one in 4 a Sculler |
| Highkicks | splinters and people kicking | Splinter, one in 4 a Highkick |
| Secondserve | stars and tennis players | Star, one in 4 a Overarm |
| Kerbside | bolts and skateboarders | Bolt, one in 4 a Kickflip |
| Longshipweather | snow and people in horned helmets | Snowflake, one in 4 a Norseman |
| Elementary | splinters and detectives | Splinter, one in 4 a Sleuth |
| Redskirts | petals and flamenco dancers | Petal, one in 4 a Flamenco |
| Reared | dust and rearing horses | Grain, one in 4 a Stallion |
| Noneofthese | bubbles and platypuses | Bubbles, one in 4 a Platypus |
| Rolledup | ash and armadillos | Ash, one in 4 a Armadillo |
| Nohurry | bones and vultures | Bone, one in 4 a Vulture |
| Repeatafterme | feathers and parrots | Feather, one in 4 a Parrot |
| Lastofafly | flies and chameleons | Fly, one in 4 a Tonguetip |
| Knuckles | leaves and gorillas | Leaf, one in 4 a Gorilla |
| Firstline | notes and typewriters | Note, one in 4 a Carriagereturn |
| Topofthestairs | confetti and roller skates | Confetti, one in 4 a Oneskate |
| Bathnight | bubbles and baths | Bubbles, one in 4 a Bathtub |
| Lookup | sparks and anvils | Spark, one in 4 a Smithsblock |
| Walkies | leaves and dachshunds | Leaf, one in 4 a Dachshund |
| Trunkcall | dust and elephants | Grain, one in 4 a Elephant |
| Longago | spores and dinosaurs | Spore, one in 4 a Dinosaur |
| Gallop | leaves and horses | Leaf, one in 4 a Horse |
| Swanlake | feathers and swans | Feather, one in 4 a Swan |
| Saltlake | salt and flamingos | Salt, one in 4 a Flamingo |
| Seabreeze | thistledown and paper windmills | Pappus, one in 4 a Pinwheel |
| Teahouse | petals and fans | Petal, one in 4 a Fan |
| Regattaday | bubbles and dinghies | Bubbles, one in 4 a Dinghy |
| Airshow | smoke and biplanes | Ash, one in 4 a Biplane |
| Overthehills | thistledown and hot air balloons | Pappus, one in 4 a Airballoon |
| Takeaway | salt and slices of pizza | Salt, one in 4 a Pizzaslice |
| Bakersdozen | salt and pretzels | Salt, one in 3 a Pretzel |
| Tropical | drops and pineapples | Drop, one in 4 a Pineapple |
| Matchpoint | shuttlecocks and rackets | Shuttlecock, one in 3 a Racket |
| Prizegiving | confetti and cups | Confetti, one in 4 a Trophy |
| Washday | bubbles and T-shirts | Bubbles, one in 4 a Teeshirt |
| Lockandkey | keys and padlocks | Key, one in 2 a Padlock |
| Campfire | sparks and guitars | Spark, one in 4 a Guitar |

| Sky | What it is | Good for |
|---|---|---|
| Abyss | nearly nothing out there | deep sea, vents, caves |
| Nursery | clouds as big as the sky | jellies, spawn, open water |
| Starfield | many small stars, a faint band | snow, deserts at night |
| River | a galaxy from inside, wide and torn, straight across | dunes, canyons, meadows |
| Lattice | the net alone, its cells very large | glass, diatoms |
| Tissue | the net, very fine | microbes, colonies |
| Hearth | the galaxy's heart, near and warm; light comes from one side | hives, nests, forests |
| Spiral | another galaxy, seen whole | sponges, still worlds |
| Murk | lit water, deeper on one side | reefs, ponds, kelp |
| Horizon | one level line of light all round | flat country, ships, fairs |
| Dawn | light from one end of the sky, gone before the other | mornings, castles, kites |
| Smoke | small wisps, many, with dark between | webs, fires, chimneys |
| Beacon | one far light in a ring of haze | coasts, lonely worlds |
| Edge | a galaxy edge on, one thin bright line | observatories, sharp worlds |
| Lanterns | few stars and near ones, each with its own arms | music, parties, small rooms |
| Shallows | the net gone soft, like light on a pool's floor | reefs, whale falls, baths |
| Leadlight | a fine hard net over slow colour | glass, circuits, chapels |
| Hush | one slow swell of colour, no feature in it | busy worlds that need a quiet back |
| Coal | a fire gone to coals, low on one side | burnt woods, kitchens, furnaces |
| Well | a little light straight overhead | gorges, gardens, anything looked up from |
| Trench | light only from far below | deep sea, ice, cells at work |
| Neighbour | one small galaxy, a long way off | lonely worlds, long journeys |
| Pinpricks | the smallest stars, dim and even | thin lines, maps, clocks |
| Afterglow | a torn band of light nearly gone | evenings, ruins, old things |
| Gauze | a cloud here and there, black between | fruit, soft things, still water |
| Frost | a net so faint it is felt more than seen | ice, microbes, knitting |
| Pencil | very wide cells, drawn in pencil | drawings, machines, paper |
| Vigil | two small lights at two ends of the dark | pairs, night streets, waiting |
| Aurora | light hung in folds, right round | snow, birds, night, the north |
| Pleats | one low hem of light in many narrow pleats | kelp, theatres, willows, jellies |
| Colony | other cells, near and far | microbes, colonies, eggs |
| Elder | one other cell, so near that it fills a third of the sky | one great creature, one lonely thing |
| Moonrise | one other cell coming up over a level line of light | deserts, shores, fairs, night roads |
| Shafts | light coming down through water | forests, ponds, halls, wrecks |
| Upwelling | light coming up out of the floor | vents, roots, cellars, fires |
| Currents | the lines of a chart, wide apart | rivers, wind, sailing, roads |
| Marbling | the same lines crowded close | shells, stone, paper, fruit |
| Drifters | many small cells a long way off, among faint cloud | drops, seeds, bones, bubbles |
| Twilight | the last of the light, and a curtain over it | things left out at dusk, deserts, single plants |
| Veil | one slow veil across lit water | orchids, fungi, climbers |
| Window | a light on one side, and its beams right across | rooms, workshops, orchards |
| Barometer | a weather map with one cell riding over it | towns, wheels, weather, games |
| Sunburst | a light with rays all round it | deserts, heat, middays |
| Harbour | lamps along a shore at night | water at night, houses, travel |
| Nave | a few wide beams from high up | halls, vaults, stations |
| Stormfront | heavy cloud low down, a light under it | storms, falls, fights |
| Rime | frost on a pane with northern lights behind | snow, ice |
| Parting | a warm light on one side, a galaxy on the other | pairs, opposites |
| Aquarium | far cells going up through long beams | deep water and what lives in it |
| Overhang | one veined cell filling a third of the sky | night animals, small things looked down on |
| Foothills | four ranges of low hills all along the horizon | farms, orchards, processions, large walking animals |
| Stillwater | hills round a lake, seen twice | water birds, boats, ponds |
| Sierra | high mountains with the day coming up behind | climbs, castles, anything with a long way down |
| Fjord | steep sides, deep water, northern lights | snow, ice, wolves, long ships |
| Sundown | the last of the sun behind one line of hills | deserts, dust, races, the end of a day |
| Moonring | a small moon with a ring of light round it | night animals, moons, sleep |
| Raindrop | nine rings going out from one drop | rain, water, small sounds |
| Grooves | the whole sky a gramophone record | music, reels, anything that turns |
| Woodland | old trees all round with mist between them | forests, forest animals, things found in a wood |
| Redwoods | a few trunks as wide as houses, long beams between | giant trees, treehouses, ladders |
| Saplings | hundreds of thin stems, a low moon behind | birch, bamboo, reeds, avenues |
| Cavemouth | deep in a cave, the stars outside its one mouth | burrows, dens, bats, hermits |
| Skylights | a cavern whose roof has fallen in, in seven places | sinkholes, mines, digging |
| Icecave | the northern lights through the way out | ice, hoards, anybody awake at night |
| Lookout | mountains and a lake from a cave above them | ledges, watchers, old stones |
| Rooftops | old streets all round, gables and chimneys, lamps in a few windows | towns, parades, postmen, burglars |
| Downtown | tall blocks at night, floor on floor of windows | flats, building sites, neon, anything high up in a city |
| Hamlet | a village on low hills, one light here and there | cottages, gardens, small railways, village affairs |
| Bigtop | the inside of a striped tent, up to its ring | circuses, fairs, camping |
| Parasol | one great sunshade seen from under it | beaches, picnics, anything that keeps the sun or the rain off |
| Curtainup | stage curtains all round, folded and lit from below | theatres, music, magicians, animals that dance |
| Scenery | painted flats and boards behind a curtain | the back of a stage, pictures, things that are not what they look like |
| Library | a round library, some spines gilt, the night over the top shelf | books, archives, maps, writing |
| Pantry | jars on every shelf, a few of them alight | kitchens, cellars, chemists, anything kept in a bottle |
| Cloister | a covered walk of arches, three deep | churches, palaces, old halls |
| Galleries | four storeys of arches with nobody in them | castles, stations, towers, big shops |
| Undercroft | tall arches standing in black water | cisterns, crypts, tunnels, moats |
| Moonroad | the open sea, a low moon and its road on the water | boats, fishing, islands, swimmers |
| Heavysea | great swells one before another under torn cloud | storms, lighthouses, wrecks, whales that fight |
| Longgrass | long grass from down inside it, a moon behind | beetles, mice, foxes, anything small in a field |
| Wildflowers | the same grass in flower | bees, moths, single flowers |
| Rushes | straight stems far over your head, mist at their feet | ponds, frogs, wading birds |
| Cloudtops | the tops of the clouds by moonlight | fliers, balloons, things that fall slowly |
| Thunderhead | towers of cloud lit from behind | storms, hail, lightning |
| Movement | great toothed wheels, turning slowly | clockwork, engines, mills |
| Clockface | clocks that do not agree | waiting, being late, anything done by the minute |
| Giantrise | a banded giant and its rings, close enough to count them | stations, probes, the first people to look up |
| Nearmoon | a moon near enough to see the holes in it | night woods, tides, moths, launderettes |
| Eclipse | a black disc with the sun behind it | the few minutes when everybody looks up |
| Lowpass | the ground of a moon going by underneath | landers, orbits, anything that left home |
| Bedroom | a papered room, the curtains not quite shut, a moon outside | beds, toys, small hours |
| Seaside | a front room with the sea outside | parlours, tea, doctors' rooms, beach huts |
| Chapel | tall arched windows round a dark hall | halls, schools, towers, music |
| Portholes | two rows of round windows under water | boats, submarines, airliners |
| Glasshouse | glass in four storeys, a wood outside | orchids, palms, tomatoes |
| Overgrown | the same glass, with the weeds inside | anything nobody has cut back |
| Office | the city at night from a high floor | machines, desks, lifts, lost property |
| Attic | round windows and old paper | puppets, paints, dolls, things put away |
| Winterroom | mountains, from indoors | huts, kitchens, workshops |
| Lanternroom | glass all round, over a bad sea | lighthouses, signal boxes, gales |
| Culvert | a round brick drain with water lying in it | sewers, cisterns, plug holes |
| Barrel | staves, and the end knocked out | casks, tubs, saunas |
| Gullet | ribbed walls going down to a light | throats, veins, windpipes, ears |
| Burrow | bare earth, a way out at each end | warrens, setts, tunnels dug by hand |
| Tube | bolted iron rings, and a light coming | railways, boring machines, wind tunnels, tubas |
| Rifling | grooves turning as they go | cannon, corkscrews, taps, trumpets |
| Wellshaft | a brick shaft, the night at the top | wells, silos, mines, anything at the bottom |
| Hollowtree | the inside of an old tree | hollow logs, woodpiles, nests in trunks |
| Savanna | flat-topped trees on a plain | big animals, dry grass, the hunt |
| Oasis | palms along a desert's edge | camels, caravans, small islands, mirages |
| Saguaro | cactuses with their arms up | the American desert, ghost towns, long roads |
| Pylons | one line of pylons, all the way round | power, telephones, roads, trains, magnets |
| Windmills | mills on flat land, some with a lamp lit | farms, barley, barns, anything the wind does |
| Dockside | the cranes of a port at night | shipbuilding, cargo, heavy lifting |
| Bigwheel | big wheels, all lit | fairs, piers, rides, toys |
| Trilithons | old stones on a plain | ruins, burials, sums, calendars |
| Tallships | a fleet under sail by moonlight | voyages, navigation, whales, lost at sea |
| Domes | an old city of onion domes | markets, carpets, chess, palaces |
| Listeners | great dishes, all listening | space, signals, sound |
| Balloons | lit balloons before dawn | flight, kites, parties |
| Moai | great stone heads on a bare plain | statues, small islands, things nobody can explain |
| Pagodas | five roofs each, some alight | gardens, paper, bamboo, lanterns |
| Steeples | a church to every village | weddings, bells, harvests, country towns |
| Lighthouses | lights on rocks at sea | storms, cliffs, sea birds, rescues |
| Launchpads | rockets on their pads at night | space, waiting for the off |
| Tipis | tents with a fire in each | camps, herds, horses, long walks |
| Kelpbeds | weed as tall as a wood | octopuses, slugs, anything that lives in weed |
| Fairyring | toadstools as tall as trees | ants, beetles, moss: a small thing on the ground |
| Snowfirs | fir trees on snow | winter, sledges, northern animals |
| Pumpjacks | oil pumps nodding on a plain | lorries, traffic, pipes |
| Longnecks | great beasts with very long necks, far off | fossils, ferns, anything very old |
| Volcanoes | volcanoes, all awake | lava, hot springs, kilns |
| Longbridge | bridges hung over dark water, lit along the deck | bridges, crossings |
| Pyramids | pyramids, the last light on one side | tombs, scarabs, Egypt |
| Windfarm | tall masts and slow blades | wind, open fields |
| Castles | a castle on every hill | kings, dragons, sieges |
| Icebergs | icebergs, lit from somewhere inside | polar seas |
| Switchback | a wooden switchback, every light on | fairs, piers |
| Bonfires | bonfires, and people round them | November, watch fires |
| Colossi | giants in stone, one arm up | statues, temples |
| Millchimneys | mills on the night shift | factories, coal, steel |
| Poplars | poplars, straight up | vineyards, long straight roads |
| Skyrockets | fireworks, all the way round | parties, New Year |
| Cameltrain | camels, one after another | deserts, trade |
| Longviaduct | one viaduct, and the night train on it | railways |
| Geysers | hot water going up | steam, hot springs |
| Scarecrows | scarecrows, and what is not scared | fields, crows, straw |
| Gateways | gates standing in the sea | shrines, gardens |
| Sunflowers | sunflowers, a field of them, looking at you | seeds, farms, pollen |
| Candlelight | candles burning down along the horizon | cakes, churches, late nights |
| Flukes | whales going down, all you see is the tails | whales, the open sea |
| Chessmen | chessmen as tall as towers | games, kings, puzzles |
| Streetlamps | street lamps, lit | streets, fog, moths |
| Dandelions | dandelion clocks, letting go | seeds, ants, lawns |
| Fancorals | fans of coral in blue water | reefs |
| Parasols | striped parasols on a long beach | beaches, crabs, holidays |
| Teapots | teapots, just made | kitchens, tea, aunts |
| Skeps | straw beehives on their benches, a bee or two out | bees, clover, orchids |
| Headstones | headstones leaning in the dusk | bones, vultures, bats |
| Catwatch | cats, sitting up, looking at something behind you | cats, mice, rooftops |
| Rookery | penguins waiting on the ice | ice, the far south |
| Sentries | meerkats up on their back legs | deserts, burrows, somebody watching |
| Herons | herons standing in the shallows | ponds, frogs, wading birds |
| Snowmen | snowmen in good hats | snow, ice, hats, Christmas |
| Jackolanterns | pumpkins with candles in them | teeth, ghosts, spiders, dragons |
| Laboratory | flasks of something that has started | cells, atoms, experiments |
| Cellos | cellos left standing on their spikes | music, strings, dancing |
| Tuskers | elephants going by | elephants, lions, dry country |
| Tulips | tulips a day from open | flowers, gardens, bulbs |
| Stalagmites | stalagmites, and the next drop | caves, mines |
| Stagline | stags, all of them listening | deer, forests, moors, antlers |
| Longears | hares sitting up to see who that is | hares, rabbits, fields, spring |
| Owlposts | owls on posts, with the rest of the night to go | owls, mice, woods at night |
| Tyrants | tyrant lizards, out late | dinosaurs, bones, birds, eggs |
| Bears | bears standing up to be sure | bears, honey, dens, salmon |
| Croakers | frogs, about to say something | frogs, toads, ponds, rain |
| Slowcoaches | snails, nearly there | snails, shells, gardens, anything slow |
| Bookpiles | piles of books, still being read | paper, letters, libraries, schools |
| Phonographs | gramophones, wound up | sound, voices, songs, machines |
| Eggtimers | hourglasses, all of them running | time, sand, waiting, very old things |
| Robots | robots waiting for the next instruction | machines, circuits, toys, cogs |
| Curlytails | seahorses holding on | reefs, seagrass, small fish |
| Giraffes | giraffes, who saw you some time ago | giraffes, acacias, dry country, anything tall |
| Callboxes | telephone boxes, some with somebody in | telephones, voices, towns, waiting |
| Nighttrain | steam trains going home | railways, tunnels, journeys, coal |
| Tentacles | long arms out of the sea | octopuses, squid, wrecks, deep water |
| Spooks | ghosts, not very frightening | ghosts, empty houses, lost things |
| Cupcakes | cakes with a cherry on each | cakes, kitchens, parties, sugar |
| Divers | divers on the ends of long pipes | sea beds, wrecks, pearls, pipes |
| Yarnballs | balls of wool with the needles in | wool, knitting, sheep, spiders, thread |
| Tallclocks | tall clocks, no two agreeing | clocks, waiting, old houses, cogs |
| Umbrellas | people waiting in the rain | rain, queues, towns, weather |
| Cowherd | cows, thinking about it | cows, milk, grass, farms |
| Cygnets | swans on their own water | swans, ponds, rivers, eggs |
| Nightfishers | people fishing from boats, by lamplight | fish, lakes, nets, quiet water |
| Firebreathers | dragons, breathing out | dragons, fire, treasure, kings |
| Joeys | kangaroos with somebody in the pocket | kangaroos, dry grass, mothers, jumping |
| Wizards | wizards in the middle of something | spells, stars, towers, potions |
| Wishingwells | wishing wells with something shining in them | wells, wishes, coins, water underground |
| Recitals | grand pianos and somebody who can play them | music, concerts, strings, hammers |
| Waders | flamingos on the leg they like | flamingos, salt lakes, shrimp, marshes |
| Wolves | wolves, and what they have to say | wolves, snow, the moon, forests at night |
| Treehouses | houses up trees with the lamps lit | trees, dens, children, birds |
| Highwheelers | people in tall hats on taller bicycles | wheels, races, roads, inventions |
| Peacocks | peacocks with everything out | peacocks, feathers, eyes, showing off |
| Nutgatherers | squirrels with something they found | squirrels, oaks, nuts, autumn |
| Harpists | harps and somebody to play them | strings, music, webs, looms |
| Merrygorounds | merry-go-rounds, going round | fairs, horses, wheels, birthdays |
| Moonwalkers | people who have got as far as the moon | space, craters, dust, far away |
| Mermaids | mermaids on their rocks, keeping a light | the sea, coral, sirens, wrecks |
| Walkinghouses | houses that have got up and gone for a walk | houses, stories, hens, forests |
| Jugglers | jugglers, each on one wheel | circuses, balls, balance, tricks |
| Lamplighters | the people who light the lamps | streets, lamps, evenings, old towns |
| Gondolas | people being taken home by boat | canals, boats, bridges, still water |
| Toedancers | dancers, each on the tip of one toe | dances, music, swans, ribbons |
| Lookouts | octopuses up on their arms to look round | the deep, arms, suckers, wrecks |
| Eyepieces | people looking at the stars through the proper thing | stars, lenses, planets, night |
| Kiteflyers | people running with kites | wind, kites, clouds, birds |
| Swinging | swings under trees, at the top of the swing | trees, summer, childhood, ropes |
| Anglers | people fishing, with something on the line | ponds, rivers, fish, patience |
| Settled | butterflies, stopped for a moment | butterflies, moths, meadows, flowers |
| Errantry | knights, going somewhere on horses | castles, dragons, horses, quests |
| Seamstress | sewing machines, half way along a seam | thread, cloth, quilts, workshops |
| Moosemorning | moose, up to their knees in the morning | the north, antlers, marshes, frost |
| Listening | unicorns, stopping to listen | magic, horses, spirals, glades |
| Borrowedcow | flying saucers, each borrowing a cow | cows, fields, planets, the unlikely |
| Soot | chimney sweeps up on the ridge | roofs, towns, smoke, stoves |
| Untildark | bats hanging about until dark | caves, fruit, night, things that hang |
| Reedtip | dragonflies on the ends of reeds, over water | ponds, wings, insects, marshes |
| Notseenyou | rhinoceroses, who have not seen you | armour, horns, dust, hot places |
| Backwards | skaters, going backwards on purpose | ice, snow, sliding, scarves |
| Onlybit | mountain goats, each on the only bit there was | cliffs, rocks, ledges, balance |
| Nurserywindow | rocking horses, going, with nobody on them | toys, children, dolls, bedtime |
| Veryloud | heralds, about to be very loud | kings, castles, bands, flags |
| Masthead | airships at their masts, nosing up | balloons, flying, whales, clouds, metal |
| Lunchbreak | people on a girder, having their lunch | towers, iron, builders, bridges, heights |
| Topfloor | apes on the tops of tall buildings, and small aeroplanes | monkeys, towers, lifts, cities, climbing |
| Threehumps | sea serpents, three humps of each | deep water, snakes, monsters, caves by the sea |
| Highwire | people crossing on a wire, and a crowd under them | ropes, webs, strings, circuses, balance |
| Billfull | pelicans, each on its own post | harbours, beaches, fish, the post |
| Presentforyou | great wooden horses, with somebody looking out | insides of things, horses, wheels, secrets |
| Leafcarriers | ants with leaves a good deal bigger than they are | leaves, insects, fungus, gardens |
| Bambootime | pandas, having lunch | bears, bamboo, grass, honey |
| Longwaydown | cable cars, with the mountains a long way down | mountains, snow, valleys, ice, lines |
| Silentrunning | submarines, up for a look round | deep water, squid, whales, wrecks, secrets |
| Highwatermark | sandcastles, with a bucket and a spade | beaches, tides, stones, holidays |
| Highboard | somebody going off the high board | pools, ladders, cliffs, jumping |
| Threeriddles | sphinxes on their plinths | deserts, cats, lions, questions |
| Sideways | crabs with both claws up | shells, rock pools, claws, armour |
| Twentytofive | cockerels crowing | hens, eggs, farms, early mornings |
| Nothingtoday | somebody in a hammock between two palms | islands, sleep, palms, warm nights |
| Backbymorning | spiders in the middle of their webs | silk, thread, looms, cages |
| Stillgoing | tortoises, still going | shells, old things, slow things, races |
| Fromtheroof | fiddlers, each on the roof of a small house | villages, music, chimneys, weddings |
| Hadathought | foxes, sitting down to think | woods, hens, burrows, nights |
| Fourways | crows on signposts, with four ways to go | paths, crossroads, journeys, getting lost |
| Ladderup | fire engines with their ladders up | fires, ladders, smoke, cats in trees |
| Goingover | witches crossing the moon with a cat on the back | the moon, magic, bats, clocks at midnight |
| Rightout | swordfish, right out of the water | fish, fins, waves, anything that leaps |
| Storyontopofstory | tall carved poles of faces | faces, masks, wood, stories |
| Leaningonit | racing yachts, leaning on the wind | wind, sails, kites, rope |
| Knowsthistune | snakes in baskets, and somebody playing to them | snakes, baskets, springs, music |
| Notinthemood | rhinoceroses, looking for somebody to disagree with | grass country, armour, horns, hot places |
| Highplace | lions, each on the only high place for miles | grass country, rocks, big cats, old kings |
| Notyetthought | stegosauruses, slow to have a thought | bones, ferns, plates and spines, very old things |
| Wideopen | crocodiles, wide open, over water | swamps, rivers, teeth, anything that snaps |
| Couldifitried | ostriches, running | feathers, eggs, deserts, races |
| Whatisleft | polar bears, each on what is left of the ice | ice, cold water, seals, thaw |
| Intothewind | pipers, each on a hill in the wind | hills, music, wind, rain, sheep |
| Onemorefurrow | tractors, with the plough down | fields, hedges, harvests, engines |
| Everybodysball | seals on tubs, with everybody's ball | circuses, games, balls, seals |
| Nowherefast | rocking horses, going nowhere at a good speed | nurseries, toys, horses, attics |
| Allatsea | rubber ducks as big as ships, at sea | baths, soap, bubbles, anything that floats |
| Nottired | hippopotamuses, yawning, and not because they are tired | rivers, mud, mouths, reeds |
| Warmerbynow | mammoths, who were told it would be warmer by now | ice, wool, tusks, old bones |
| Backintheday | walruses, each on a rock, remembering the ice | cold seas, rocks, whiskers, fishing |
| Allpoints | hedgehogs, on the way to somewhere, all points | needles, thorns, bristles, gardens |
| Bothways | chameleons, each looking at two things | leaves, colours, orchids, hiding |
| Everythingup | galleons with everything up | ships, ropes, harbours, islands |
| Knockingoff | diggers at the end of the day, buckets in the air | holes, roads, tunnels, building |
| Likeitnoted | strong men with a bar over their heads | weights, balancing, carrying, muscles |
| Nextcounty | toucans, with the ends of them in the next county | birds, beaks, fruit, jungle |
| Pigsmight | pigs, flying, which settles a number of arguments | farms, wings, things that nobody believed |
| Mostofhim | pirates, each with most of himself, at sea | treasure, ships, islands, gold |
| Notcomingdown | koalas up gum trees, not coming down | trunks, branches, sleep, leaves |
| Comingdown | parachutes coming down slowly | seeds, umbrellas, falling, wind |
| Upstairsatthefront | buses with an upstairs, and somebody running | streets, shops, queues, being late |
| Timeofitslife | skeletons having the time of their lives | bones, ghosts, dances, midnight |
| Hehasgotone | kingfishers on posts, each with a fish | rivers, ponds, beaks, reeds |
| Everythingtheyown | small cars with everything they own on top | roads, luggage, engines, long journeys |
| Somewhereelse | grasshoppers, about to be somewhere else | grass, fields, insects, jumps |
| Notgettingup | people in armchairs with a book and a lamp | books, tea, evenings, dogs asleep |
| Notwhereitwasput | rabbits in top hats, not where they were put | magic, holes, ears, things that vanish |
| Apointtomake | scorpions with their tails up | deserts, stings, stones, heat |
| Comeforsomebody | helicopters at sea, each with somebody on the end of a rope | cliffs, storms, islands, rescues |
| Witheverything | ice creams with everything on them | sweets, seasides, cones, summer |
| Mostofithere | dachshunds in their coats, most of each one here already | dogs, tunnels, long things, walks |
| Leavingtown | people on motorcycles, leaving town | roads, engines, wheels, noise |
| Settingthepace | drummers with big drums, setting the pace | parades, drums, bands, hearts |
| Notafool | mice and cheese, neither of them moving | kitchens, traps, cupboards, small things |
| Armsfolded | genies out of their lamps with their arms folded | wishes, smoke, oil, treasure |
| Countingonit | bees, and the flowers that are counting on them | flowers, hives, pollen, gardens |
| Somebodywillbethere | people on the trapeze, half way between two bars | circuses, leaps, swings, vines |
| Whoareyou | caterpillars on toadstools, each with a question | leaves, fungi, smoke, woods |
| Holdstill | people taking photographs, under the cloth | weddings, eyes, light, poses |
| Bringingalamp | anglerfish, each with its own lamp | the deep, teeth, lanterns, the dark |
| Bothsides | toasters, and two that are done | kitchens, heat, bread, mornings |
| Verypatient | flytraps, and a fly that is interested | bogs, traps, insects, plants that bite |
| Wasburied | treasure chests with the lids up, and the spade | gold, digging, islands, secrets |
| Attheplugend | people at sea in the bath, with a sail up | water, bubbles, washing, boats |
| Upforamoment | moles in lamp hats, up for a moment | digging, roots, tunnels, mines |
| Straightthrough | dolphins going through hoops, over the water | rings, waves, leaping, seas |
| Inthecurl | people riding in the curl of a wave | waves, shells, spirals, the sea |
| Asagreed | people leaving cannons, as agreed | blasts, seeds, circuses, flight |
| Notfinished | ladies in horned helmets, still singing | songs, horns, theatres, echoes |
| Pulledrightback | centaurs with their bows drawn | hunts, arrows, forests, old stories |
| Aboutthemenu | lobsters standing up, with something to say | claws, reefs, dinners, armour |
| Sincethursday | sloths half way along a branch, since Thursday | trees, moss, sleep, hanging things |
| Whatisitfor | people who have just invented the wheel | wheels, caves, stones, firsts |
| Whichnumber | storks with a delivery, over the roofs | nests, eggs, wings, small towns |
| Nearlycalm | cooks with the pan on fire | kitchens, fire, heat, spice |
| Mindyourheads | people on stilts, stepping over everybody | long legs, parades, crowds, juggling |
| Lessbrass | conductors asking the brass for less | music, halls, horns, choirs |
| Verylikeher | painters with a portrait nearly done | paint, colours, studios, caves with drawings |
| Allfrill | triceratops, all frill | fossils, horns, collars, ferns |
| Goingupslowly | jellyfish going up very slowly | the sea, bells, anything that drifts |
| Doyoumind | raccoons in dustbins, who were here first | stripes, night, leavings, small thieves |
| Knewhewouldcome | geese that knew the postman would come | letters, parcels, geese, running |
| Nothingelseon | two people and a cat on a sofa, with nothing else on | front rooms, chairs, long evenings |
| Neitherletgo | people at both ends of a rope, and neither lets go | ropes, pairs, vines, cords |
| Whosnext | smiths at the anvil, and the horse who is next | iron, sparks, hammers, chains |
| Notafish | pterodactyls going over with somebody's suitcase | wings, cliffs, volcanoes, journeys |
| Fourthattempt | golfers in the sand, on the fourth attempt | sand, holes, flags, lawns, balls |
| Askmein | counts at the door, asking to be asked in | bats, night, doors, teeth, castles |
| Beingreasonable | cats talking to goldfish, very reasonably | cats, glass, bowls, tables, patience |
| Windowopen | people asleep, with the cat on the quilt | beds, dreams, windows, quiet things |
| Bounceandagain | people going past on bouncing things with ears | balls, springs, bubbles, games |
| Forthebirds | gnomes fishing in the birds' bath | gardens, ponds, mushrooms, birds |
| Heardaboutyou | llamas that have heard about you | mountains, wool, paths, loads |
| Nothingbutagull | lookouts at the masthead, with nothing in the glass but a gull | ships, masts, ropes, the sea |
| Sayinggrace | mantises saying grace, with a bee for company | insects, stems, leaves, waiting |
| Nodangeratall | dodos beside a sign for the way off | islands, eggs, lost things, birds |
| Lastoneforthebus | the last one of all, waiting for the last bus | bones, late things, queues, endings |
| Nearlythrough | beavers, and trees that have nearly made up their minds | wood, rivers, dams, teeth |
| Tenpaces | people walking ten paces, with a cat between them | pairs, quarrels, mirrors, hats |
| Allofithis | somebody's washing, a cat and a basket | cloth, things hung up, lines |
| Homewiththeshopping | beetles rolling home with it | insects, balls, soil, anything that rolls |
| Whichwayisit | mummies looking for the bathroom | tombs, wrapped things, doors, long sleeps |
| Hasallday | vultures on bare trees, who have all day | bare branches, bones, deserts, thorns |
| Perfectlysafe | lifeguards on their chairs, and one or two fins | the sea, beaches, reefs, fins |
| Holdeverything | policemen holding everything up for ducks | roads, queues, ducks, bridges |
| Sittinginfront | trombones, and the people who sit in front of them | music, horns, pipes, noise, theatres |
| Hundredandfour | sheep going over a gate, being counted | sleep, wool, flocks, gates, counting |
| Nothingbutcoppers | people listening to the sand, and what is under it | buried things, sand, coins, hunting |
| Aboutthirtythousand | anteaters, and what they have come for | ants, nests, mounds, long noses |
| Verycarefulnow | bulls among the china, being careful | horns, cups, shelves, anything that breaks |
| Alwaysasurprise | somebody on a spring out of every box | boxes, springs, toys, jumps |
| Quarterpast | clocks with somebody in, coming out to say so | clocks, birds, small houses, noise |
| Theyallwenthome | skunks with their tails up, and everybody leaving | smells, tails, stripes, running |
| Hedoeswave | somebody large in the snow, waving | snow, ice, mountains, fur |
| Itisntmine | hens on an egg that can't be theirs | eggs, nests, spots, birds |
| Hewentthatway | people with a magnifying glass, and footprints | mysteries, feet, lenses, streets |
| Thatsnotoneofus | bowling pins, and what they have just noticed | balls, rows, things that roll, things that stand still |
| Onthree | people with a tree each, about to let go of it | heavy things, thistles, lifts, trunks |
| Afteryounow | two very large people being polite to one another | pairs, big round things, pushing |
| Thelastoneup | people up ladders after the last apple, and pigs who can wait | fruit, ladders, heights, birds |
| Itsnottheweight | elephants and mice on seesaws, and the mice winning | small things, heavy things, balance |
| Didyouhearthat | cows who have looked round to see who that is | meadows, milk, barns, grass |
| Fifteenlove | people serving, and dogs who have the ball | strings, nets, balls, dogs |
| Hornsforeverything | people with horns on, blowing one, and their ships | ships, dragons, the north, shields |
| Firstprizeagain | people bringing the marrow home | gardens, leaves, growing things, wheelbarrows |
| Notrealatall | clockwork mice, and cats who have been had | cats, wheels, toys, winding |
| Tophalfopen | a horse at the top half of its door, and somebody who has brought the wrong thing | stables, hay, doors, horses |
| Heknowstheway | somebody being taken for a walk by a dog who knows the way | dogs, runs, long bodies, spots |
| Everyothersunday | a bear in a small tin bath, and somebody with a brush | bubbles, fur, water, big round things |
| Donotletgo | two otters asleep on their backs, holding hands so as not to wake up somewhere else | rivers, kelp, pairs, things that float |
| Betteruphere | a goat on the roof of a car, where the view is better | horns, climbs, wheels, roads |
| Alongwaydown | a giraffe having a drink, which takes some arranging | spots, long legs, long necks, heat |
| Notinservice | a moose in a bus shelter, who will not be getting the bus | antlers, rain, roads, waiting |
| Laidthismorning | a hen on a bicycle, with this morning's in the basket | eggs, wheels, nests, feathers |
| Saysitagain | a parrot who has said it again, and the vicar, who has heard it | beaks, bright feathers, perches, cages |
| Nobodyelsesturn | an ape on a tyre, and nobody else's turn | branches, rings, ropes, long arms |
| Onetoplease | three raccoons in one long coat, buying one ticket | coats, tickets, bins, being somebody else |
| Mindthebannister | people who are getting a piano upstairs | music, stairs, heavy things, houses |
| Brisk | people with umbrellas, and what the wind thinks of umbrellas | wind, rain, hats, clouds |
| Noneofyourbusiness | hens with a suitcase, who are not going to be asked why | roads, birds, bags, leaving |
| Theycantseeme | ostriches who think nobody can see them, and somebody who can | deserts, hiding, sand, lions |
| Didntfeelathing | somebody in two halves, and quite comfortable | magic, halves, saws, stages |
| Hehasntgotalicence | somebody pushing the car, and the dog who is driving it | roads, dogs, wheels, breaking down |
| Inorderoftail | cats at the fishmonger's, who were here first | fish, cats, shops, queues |
| Itwasntverysteep | a pram that has gone on ahead, and somebody who had only stopped for a minute | hills, wheels, children, running |
| Undertheotherarm | a crocodile in bed, and a nurse who is being careful about the thermometer | beds, teeth, being poorly, rivers |
| Halfwayisfar | a bear most of the way through somebody's house | bears, honey, caves, tight places |
| Hewasageneral | a general in bronze, and those who have come to sit on him | statues, birds, stone, squares |
| Readyornotthen | an elephant behind a tree, and somebody who is counting | trees, trunks, hiding, woods |
| Theywillallwantone | somebody with soup, and the waiter, and what is in the soup | suppers, flies, kitchens, shops |
| Sheissittingstill | a cow out in a rowing boat, and somebody who is rowing | rivers, lakes, boats, cows |
| Heisverygoodreally | a mouse taking an elephant for a walk | mice, trunks, walks, large and small |
| Onlyuptoyourknees | a shark in the paddling pool | teeth, fins, water, summer |
| Hebroughtflowers | a fox at the henhouse, with flowers | hens, foxes, flowers, doors |
| Dontreaditout | a hippopotamus on the scales, who would rather not see | weights, numbers, balance, heavy things |
| Downabitleftabit | a knight being let down on to his horse | lifting, ropes, horses, castles |
| Justcameinformilk | a rhinoceros in a shopping trolley, and a lady who came in for milk | shops, wheels, heavy things, queues |
| Thatisabigone | a fish out fishing, and what it has caught | fish, hooks, water, the wrong way round |
| Backbackhesaid | a lion with a chair, and somebody up on the stool | circuses, manes, teeth, bravery |
| Rightthroughthemiddle | an octopus in goal, and somebody who has put the ball down | games, many arms, balls, nets |
| Notoverinthestalls | a pig at the opera, on the high note, and the hen who is conducting | music, pigs, hens, loud things |
| Askingforafriend | a cat burglar on the ladder, and the dog who is holding it | night, cats, houses, ladders |
| Slowlyatfirst | a snake with a flute, and the gentleman in the basket | snakes, music, baskets, coils |
| Doyouneedahand | a dragon doing the candles on somebody's cake | dragons, fire, birthdays, cakes |
| Notthefishone | a van with ices, and the penguins, who have been here for some time | ice, penguins, waiting, summer |
| Loweryet | a giraffe going under the bar, and the two who are holding it | long necks, dancing, low places, bending |
| Ithoughtitwasfifty | a tortoise who has been going a little fast, and a policeman with his notebook out | tortoises, roads, races, being in a hurry |
| Notbythehair | a wolf, quite out of breath, and a house that turns out to be brick | wolves, bricks, wind, front doors |
| Hewastoldawallaby | a kangaroo with the gloves on, and somebody who had been told it was a wallaby | kangaroos, boxing, rings, surprises |
| Itisforthewinter | a squirrel at the bank, paying in | nuts, acorns, shops, saving up |
| Onlyresting | a vulture with a napkin on, and somebody who is only having a rest | deserts, bones, big birds, lying down |
| Itwasthisbig | a spider on the rug, and two people up on the one chair | spiders, webs, rooms, chairs |
| Justtheonemore | a camel with everything on, and somebody who has one more straw | camels, dunes, loads, piles |
| Shehasbeenreadysincesix | a peacock at the glass, and the hen, who has been ready since six | feathers, mirrors, hens, getting dressed |
| Twittwoisfour | an owl with a blackboard, and three mice getting it all down | owls, mice, schools, numbers |
| Notontheboilnow | a lobster in charge of the pan, and the cook, up on the table | lobsters, kitchens, claws, steam |
| Itisagoodslide | a hippopotamus at the top of the slide, and those who were going to be next | playgrounds, slopes, heavy things, high places |
| Madamorderedthefish | a penguin with a tray, and a seal who has ordered | penguins, seals, fish, dinners out |
| Justbehindtheears | an elephant with the hose on, and somebody who brought an umbrella | elephants, water, rain, washing |
| Itranatme | a ghost up on a chair, and the mouse | ghosts, mice, chairs, frights |
| Andhowdidthatmakeyoufeel | a horse on the couch, and an owl who is writing it down | horses, owls, chairs, talking |
| Donotlookround | two swans who have only just met, and a man in a boat looking the other way | swans, lakes, boats, sweethearts |
| Shecomesdowneventually | a cow on the trampoline, and somebody who has come to do the milking | cows, jumping, milk, springs |
| Andthenthemouse | an enormous turnip, and all of those who are pulling | roots, vegetables, gardens, pulling together |
| Hehashadthecake | a tiger who came for tea, and the small girl who is pouring | tigers, cakes, tables, guests |
| Atouchoffthetop | somebody in the chair, and a monkey with the scissors | monkeys, hair, barbers, chairs |
| Allintogether | two mice with a rope, which is a snake, and a hen who is skipping | snakes, ropes, games, jumping |
| Hehastakenhisshoesoff | an elephant on tiptoe, and a mouse who is asleep | beds, night, large quiet things, mice |
| Justacheckup | a vampire at the dentist's | bats, teeth, fangs, chairs |
| Rightoverleft | two giraffes who have got into a knot, and a sailor who is thinking | long necks, knots, ropes, vines |
| Howmuchisthebigone | a hedgehog who would like a balloon, and the man who sells them, who has seen him | spines, thorns, balloons, fairs |
| Ithastolookright | a bull at the ironing, with the cloth for tonight | cattle, cloth, horns, housework |
| Fillherup | a snail at the pump, filling up | snails, shells, roads, spirals |
| Nearlygotone | a machine with a claw, and a bear who has nearly got one | claws, bears, prizes, things in boxes |
| Fortymorepages | somebody reading in the street, by the light of a fish | deep water, lamps, fish, books |
| Hehasseenyou | a wolf up on a hill, howling at a street lamp, and the moon, which has seen | wolves, dogs, moons, hills |
| Lastcollection | a crocodile who is standing in for the letterbox, and somebody with a letter | crocodiles, letters, teeth, parcels |
| Itsaideverytenminutes | a whale at the bus stop, and an old lady who was there before him | whales, waiting, queues, being late |
| Itisnotaboutsize | a tug of war between an elephant and a mouse, and the mouse has got it | elephants, mice, ropes, being small |
| Itwilltakethetuba | a crocodile who is being the bridge, and the band going over | bridges, music, drums, dances |
| Seehowyoulikeit | a butterfly with a net, and a man with nowhere to go | butterflies, moths, flowers, being caught |
| Allinone | penguins stood up like skittles, and an armadillo who is on his way | balls, games, rolling, knocking things down |
| Hecameoverfaint | a hippopotamus who came over faint, and the two mice with the stretcher | bones, beds, being unwell, being carried |
| Hassomebodyseenit | an elephant who has sat down on it, and somebody who is asking if anyone has seen his hat | elephants, hats, things lost, questions |
| Ifyouwouldntmind | a gorilla who is holding the wool, and a grandmother who is getting through it | wool, threads, apes, knitting |
| Weleftonmonday | somebody taking a snail out for a walk, and not being hurried | snails, dogs, slow things, gardens |
| Heonlynodded | a giraffe at the auction, who only nodded, and the vase he has bought | long necks, vases, towns, mistakes |
| Thepoolisclosed | a hippopotamus on the diving board, and those who are getting out | water, pools, large things, jumping |
| Therearepeoplewaiting | a rhinoceros outside a very small hut, and somebody in no hurry | horns, huts, waiting, moons |
| Hewasupitatthetime | a snake who has swallowed a ladder, and the man who was up it | snakes, ladders, orchards, swallowing |
| Fiveontheway | a hen on a motorcycle, and the eggs in the sidecar | eggs, wheels, roads, nests |
| Theysaiditwasfair | the sack race, and the kangaroo, who was told that it would be fair | jumping, races, sacks, sports |
| Itcountsasone | a duck in the egg and spoon race, and the egg, which has hatched | eggs, ducks, races, hatching |
| Mindthepaintwork | a duck who has taken the liner in tow | ducks, ships, harbours, seas |
| Justthechimneyplease | an elephant on the end of a crane, for knocking down one small house | cranes, ruins, elephants, building |
| Maybejustholdhands | a hedgehog and a cactus on a bench, who would like to sit closer | spines, thorns, deserts, evenings |
| Itistheonlysize | an elephant on a very small bicycle, and the mouse it belongs to | wheels, elephants, roads, borrowing |
| Playsomethingsoft | a mouse at the piano, which is a crocodile | teeth, music, crocodiles, nerve |
| Campsitewithaview | a camel with a tent pitched between her humps | deserts, tents, humps, journeys |
| Afteryouandyou | an octopus on point duty, and a car each way | many arms, roads, crossings, rules |
| Theyhadbeenasleep | two bats on the washing line, among the socks | bats, hanging things, washing, wind |
| Notthesofathistime | a lion and his scratching post | lions, claws, manes, evenings in |
| Andpullandpull | a bear rowing, and the salmon who is telling him when | rivers, boats, bears, fish |
| Thatisthelastplate | a seal bringing in the washing up, all of it at once | plates, balance, seals, kitchens |
| Itusedtobequiet | a frog on a lily leaf, with a motor on it | ponds, lilies, frogs, hurry |
| Itisraininghere | a whale under an umbrella, who is making all of the rain | rain, whales, umbrellas, seas |
| Blackboard | sums and drawings in chalk | puzzles, physics, chance |
| Blueprint | a drawing office's sheet | inventions, bridges, machines, anything about to be built |
| Circuitboard | tracks, pads and chips | computers, tape, telephones, rules that run by themselves |
| Starchart | the stars and the lines between them | navigation, astronomers, long journeys |
| Tiles | a tiled wall, a few with a pattern on | kitchens, baths, laundries, shops |
| Patchwork | a quilt, and the stitches that hold it | sewing, clothes, games in the house |
| Letter | a long letter in one hand | posted things, crosswords, passports, genes |
| Controlroom | dials, lamps, screens and sliders | experiments, reactors, launches |

**The last fourteen are lit by four things the shared sky has never had**: curtains, sister cells, shafts and currents
(`HyperSeaSkybox.shader`, 2026-12-26). Each is one `_...Strength` number, 0 in the shared sky, so nothing else in the game changed:
drawn before and after, the shared sky is the same to the last texel. They mix with the older numbers, so a new sky may be a few
sisters over a Horizon, or shafts through a Murk. Kept from trying them in the game:

- **Under half strength.** At 1.0 every one was beautiful alone and drowned the world in front of it. Aurora is 0.42, Currents 0.32.
- **A sky with a thing in it needs a wall you see through.** Elder behind Cilia is the best sky there is; behind Mudflat it is a stain.
- **Look for twins.** `cell_parts.py twins` names the cells that wear the same nucleus, wall and sky as another. Two parts that suit a subject suit its neighbours too, so a family dressed in one sitting comes out alike: change at least the sky and one more for each.
- **A sky can be a near thing.** The shader stands four rows of tree trunks round the cell (`_TrunkStrength`, `_TrunkCount`, `_TrunkWidth`, `_TrunkSeed`), or makes the sky the inside of a cave with one to seven openings (`_RockStrength`, `_RockCount`, `_RockOpen`, `_RockSeed`, `_RockDirection`). They cover whatever else the sky draws, hills included, so a mouth of rock with a lake beyond it is two lines. Point the first opening where the cell is open. The trunks are the better of the two in play: they stand behind any cell that is open, forest or not. The rock suits a cell with gaps in it; a cell that is itself a cave hides it. Behind the trunks use a wall of small things, never one of level lines.
- **A horizon turns a cell into a place.** The sky shader draws far hills (`_RidgeStrength`, `_RidgeHeight`, `_RidgeRise`, `_RidgeScale`, and `_RidgeMirror` for still water below) and rings of light round one point (`_HaloStrength`, `_HaloCount`, `_HaloSize`, `_HaloWidth`, `_HaloDirection`). Both cost one test when off. Put them behind a subject that stands on the ground; a microscopic cell or a deep-sea one loses by them.
- **A sky can be a built place.** Streets of roofs with lit windows (`_Town...`), a tent roof of striped cloth (`_Canvas...`) and
  stage curtains (`_Drape...`), 2026-12-26. Keep the windows dim: at 0.4 they are the brightest thing in the cell, at 0.17 they are a town.
- **Rows make a room.** Shelves (`_Shelf...`), arches (`_Arch...`) and the sea (`_Sea...`), 2026-12-26: one shape drawn small and many
  times, in rows that bend round the cell, reads at once and leaves the middle to the world. A few warm ones among the many (a gilt
  spine, a jar alight) do more than making them all brighter. A thick wall (Columns, Masonry, Tracery) hides all of it.
- **One near thing beats a pattern in a sky.** A single world (`_Globe...`) filling a third of the view gives the pilot a direction to fly by and leaves the rest of
  the sky dark for the prisms. Keep its day side dimmer than the prisms' faces: 0.6 for one that fills half the sky, 0.8 for one that does not.
- **A room is a frame for another sky.** The windows (`_Pane...`: square, arched or round, curtained or bare, up to six storeys) are clear, so any far sky
  stands behind them: the sea, a wood, a town, mountains, a moon. Two parts that were each worn out make a new place together. Never wear the
  Casements or Columns walls in front of one, and set a moon low, or a curtain hides it, 2026-12-27.
- **A pipe gives a sky two ends.** The passage (`_Pipe...`) has real depth: rings crowd together toward a small round piece of far sky, so a pilot always
  knows which way is out. One part makes brick, staves, iron, flesh, earth, a gun and a hollow tree, by how it is ringed, ribbed and roughened;
  stood upright it is a well, 2026-12-27.
- **A long chain of `else if` in a shader breaks without a word.** Each one is an `if` inside an `else`. With 86 outlines in one chain every sky from the
  78th on came out blank and washed over in the game, though it compiled and the offline pictures were right. The outlines now stand sixteen to a function
  (`standPart0` on); when the last is full, start another, 2026-12-27.
- **A row along the horizon names the country.** Three hundred and sixty-four outlines (`_Stand...`, `_StandKind` picks one) stand dark against a band of light, a near row and
  a far one. An outline is read at once, from any distance, through prisms and a line wall, and says where the cell is without taking room from it. The best
  value of anything in the sky so far. To draw another, add its shape to the last `standPart` as distances to a few lines and ovals: ten lines, no new number,
  2026-12-27. Things a pilot could hold (a teapot, a chessman, a candle) read as well as trees do, and make the pilot small. Write a comparison and never `step()`:
  `sky_proof.py` does not know it.
- **A sky need not be a place.** A thing about sums or sewing or posting a letter has no country, so its sky is a surface (`_Page...`, `_PageKind` picks one of
  eight), one sheet all the way round. It is a net of thin lines, so give it a wall of a few solid things (Owls, Keys, Puzzle, Planets, Slices) and never a second
  copy of itself: Script before a Letter, Circuit before a Circuitboard and Constellation before a Starchart are each a tangle. Pale lines on a dark sheet; at full
  strength the Patchwork outshone the prisms and stands at 0.55, 2026-12-27.
- **A generic sky is a sky nobody chose.** 535 open cells shared seventeen soft skies (Dawn alone was on 130). Listing each beside its first line of
  story and asking "where is this?" gave most of them a better one in one sitting. `list` counts wearers: past 60, stop reaching for it, 2026-12-27.
- **Scale tells you how big you are.** Grass (`_Grass...`) higher than the cell makes a beetle of the pilot; cloud tops (`_Cloud...`)
  below the horizon make a bird of them; a wheel (`_Wheel...`) wider than the view puts them inside the watch, 2026-12-26.
- **A generic wall is a wall nobody chose.** Ask what would hang on the walls of this place (washing, ladders, fiddles, horseshoes) and draw that
  before reaching for strata or ripples again: a flat piece of 15 thin bars, hung level in crowds or rows, takes ten lines, 2026-12-27.
- **Lines before lines are a tangle.** Currents, Marbling and Barometer never go behind a wall that is lines itself (Strata, Contours,
  Swirl, Filings, Labyrinths, Orbits, Score, Ripples). Put them behind solid shapes or a net.
- **What they cost.** The shader run as C++ on a processor, the shared sky being 1.00: Nursery 0.77, Abyss 0.83, Elder 0.87, Shafts 0.88,
  Currents 1.09, Aurora 1.23. No graphics card has been timed.
- **They are lost on a cell that is a room.** Where the prisms themselves close the cell (most caves) no sky shows; leave it alone.
- **A sister cell is a ball**: rim, veins on the near side and the far, a nucleus lit from the core's side. Never a disc.

A change to the shader is made in three places: the shader, `Port/src/CosmicShore.Render/HyperSeaSkyboxGlsl.cs` with the names in
`SkyboxPass.cs` (the game without Unity), and `cell_kit/sky_look.py` (the kit's pictures). `python3 Tools/Build/cell_kit/sky_proof.py
--since <commit>` compiles the shipped HLSL, draws every sky with it and with the kit, and says where they part. A new thing in the
sky also needs its line in `SkyPassage.Features`, or a voyage will make it jump.

**One sky, one variant (2026-12-28).** The shader once compiled every drawing and every piece of scenery into one program; at 314
drawings Unity's compiler timed out and every sky in the game was magenta. Now a sky compiles only what its material's keywords
name (`_SKY_HEAVENS`, `_SKY_LAND`, `_SKY_SEA`, `_SKY_ROOMS`, and `_SKY_STAND_<part>` with `_SKY_SLOT_<n>` for the one drawing), about
3.5 s each in Microsoft's compiler, 24 s for the busiest. The kit writes the keywords from the sky's numbers. A new drawing goes into the last part and
raises the last kind on that part's `_SKY_STAND_` line; a part holds 16, then a new part needs its own line and its keyword in the
`#pragma`. `python3 Tools/Build/check_sky_shader.py` (a ship gate) says what is missing, `--write` puts the keywords on the materials.
In the editor, changing a sky's numbers by hand in the inspector does not change its keywords: run `--write` after.
Scenery is worked out before the open sky, and the open sky only where it still shows.

The sky is the strongest of the four: it fills everything the world leaves open. It is `CellConfigDataSO.Sky`, a material of the
game's own sky shader with other numbers, shown by `PlatformRenderApplier.ShowCellSky`. A cell sets
it itself only when it is the scene's own, never as a satellite (a preview, a world on a route). A tier that draws the baked
sky (web, low phones) keeps the baked one.

**On a voyage** (and the Arkway) the corridor shows it: `CellConveyor` knows which world the camera is in, so each world's
sky comes up as you cross its wall and the scene's own returns in the open water between. The crossing runs from 1.15 to 0.75
of the membrane radius (`SkyPassage`). What two skies lay alike is mixed all the way; what they lay differently goes down,
changes in the dark and comes up as the new one. So a sky that moves one thing (Nursery's clouds) crosses more gently than
one that moves everything (River), and a world with no sky of its own changes nothing.

The kit's pictures draw it too; `python3 Tools/Build/cell_kit/sky.py [Name ...]` photographs skies in the real game in about a
minute, one boot for all of them. New numbers in `parts/skies.py` need no asset and no build to be tried.

## Rules a part may not change

- **The nucleus is the control zone.** `Cell` reads its radius from the renderer's bounds, so every nucleus mesh has bounds of
  exactly one unit and its prefab the scale 391.911. At least 0.40 of the lines through it must be clear, because pilots lay
  prisms inside it.
- **The membrane stands at 1,200.** It has no collider. `CapsuleMembrane` draws one small mesh many times; its places, sizes
  and motion are baked in `Assets/_SO_Assets/Cell Data/CellParts`. `subdivisions: 3` in the prefabs is part of the bake's
  signature and stops a low quality tier from trimming the pieces. It is not a count.
- **A mote's +z points at the crystal**, which is how a pilot finds it (`SnowChanger.ShardLaw`). Draw a front, and draw it at the
  size it has at the wall; `shards.mesh` takes the stretch back out.
- **A sky keeps every colour** of the shared one, or a colour set would not repaint it. Keep `_StarBaseProb` low and
  `_GalacticWidth` under 0.15: they decide what a sky costs.
- **No up**, as everywhere in a cell. A nucleus whose nature is one body (Bud, Peel) may have an axis.
- **Colours** are ones the game already draws with, to the digit, so every colour set repaints them. The nucleus keeps its face
  colour bright because `NucleusControlTint` paints the holder's colour there.

- **A wall somebody drew has to be light enough to read.** Until 2026-12-27 every wall wore the same near-black blue, right for one that covers everything
  (Honeycomb, Masonry) and wrong for owls, trams and teapots, which nobody could see. `PICTURES` wear `CellPartPicture`, a step lighter; a new thin wall joins it
  by being in `QUIET`. Look at a wall in the real game before saying it is done: the offline sheet shows it far brighter than it is.
- **A wall can be one long picture that goes round**, as in `parts/friezes.py`. The piece is drawn at the wall's radius instead of about its own middle, and its
  place is on the pole, so turning it carries it along the wall: a train, a caravan, a sea serpent. Six or eight copies close the band, five bands fill the wall,
  each smaller as it stands higher. `LOOPS` gives the seconds of one round; between 120 and 360 reads as walking pace. Draw what travels with a ground line that
  is the same all along, so only the figures seem to move.
- **A wall can have real depth**, as in `parts/dioramas.py`: a toy theatre in three layers, the front one near the wall's own radius and the back one a
  sixth further out (the kit holds a wall to 1,050 to 1,400). Every figure is cut out of card: its outline is drawn and its inside filled, so the front hides
  the back, and the layers slide past one another as the pilot flies. Compose it like a stage: something tall and near at the sides, the joke in the
  middle layer, one large plain thing at the back, and a gap in the front to see it through. `stage` stands each cut-out ten units in front of whatever
  it overlaps; less than that and the outline behind shows through. A broad face turned to the pilot takes the material's first colour, and goes over
  to the second as he moves off to the side: painted like the other walls the first twelve came out as pale blank shapes with their lines lost (flown,
  2026-12-28). So card has a material of its own, ink for both, and its lines are lit by their normals: `lines` marks them, `mesh_asset` turns those
  normals out of the cell, and the material's fresnel then paints them in full rim colour from anywhere inside. Its ground is filled, so it covers the lower sky: give it a quiet sky and a cell whose middle is low.
- **A wall can be one tall picture, floor to roof**, as in `parts/murals.py`, `parts/storeys.py`, `parts/cutaways.py`, `parts/crosssections.py`, `parts/insides.py`, `parts/outsides.py` and `parts/whereabouts.py`: `tall` lays a drawing 2,000 units high on the ball itself, four to six times round. A
  beanstalk, the whole depth of the sea, a gorilla on a tower. It stands still and has one subject, so give it to a cell with open sky (`covered` under 60%).
- **The tall pictures told soonest hold one big thing** a person can name, floor to roof (a kraken, an owl, a hand), with small people doing something to it. A busy
  scene with no big shape turns to texture. Between 60% and 78% `covered` it shows in part; over 78% it is lost. Never put a line wall in front of a line sky.
  The same goes for a drawn horizon behind a tall drawn wall: both want the middle of the view, and the eye gets neither. Two cells flown both ways were each
  better with a quiet sky behind the wall (2026-12-28). Keep the drawn horizon for a cell whose wall is open work (a net, ribs, rings).
- **Look at a new part in the cells that hide it least**, in two of them. Cells chosen by story alone hid about a dozen walls of one set (2026-12-27).
- **A thing cut open is the best tall picture**: flats with the front off, a mountain cut in half, a clock tower with one wall gone. Every room or shelf
  is a small scene, so the wall goes on giving from near as well as far. Leave the middle of a net or a web open for whoever lives there, and leave out
  the leaves behind an animal: a line figure on other lines is lost.
- **A wall's piece turns but cannot travel**: its place is fixed and its turn is baked at 24 keys in a 12 second loop. So a moving wall is made of
  things that swing, tip, slew, spin or look, at most six swings in a loop. One cause for the whole wall (one wind, one sun, one thing to watch) reads better than
  a cause for each piece. Pieces of 100 to 250 units read from the core; at half that they were specks. A piece that swings out of the wall must stay inside
  1,050 to 1,400 at every phase; `write` checks only the first.

## Add one

1. Add a function and its name to `parts/nuclei.py` (`parts/places.py` for a place or a made thing, `parts/wild.py` for one out of nature, `parts/working.py` when it moves), `parts/walls.py` (`parts/crowds.py` for a crowd of one thing with a name, `parts/moving_walls.py` when every piece moves by itself) or `parts/shards.py`, and a line to `ABOUT` in
   `cell_parts.py`. `parts/mesh.py` has the tools: tubes, spikes, sheets, slabs, a Voronoi net on the ball, a labyrinth
   (`fingerprint`), its contour lines, a surface from any field (`nets`).
2. `cell_parts.py look <Name>` until it is good. `cell_parts.py write`, which refuses a shape with a loose edge, one that is
   inside out, one over its triangle budget, or a nucleus nobody can see into.
3. Put it on a cell and see it in the real game, which Amoebius plays without Unity (`/cell-maker`, "See it in the real game").

## What the pictures taught

- **Judge colour in the game, form in the kit.** The kit's pictures have no bloom or grading. Three colourings that looked right
  there came out as pale blobs in the game; one look at the real game settled it. Dark faces with a bright rim read best.
- **A wall is a backdrop.** It fills the view behind everything, so with the cage's own blues it crowded the world out. Dark all
  through, with bare sky left between its clusters, it puts the world in front again.
- **Solid beats see-through.** Drawn at the old cage's tenth opacity, a nucleus made of many parts is fog.
- **Facets carry a shape, smooth skin hides it**, but the saw teeth a grid leaves must be eased out first (`mesh.smooth`).
- **One field for the whole wall.** `thicket` says where it is thick and where it opens, `current` which way things lie. A wall
  that obeys both reads as one place (Kelp, Shoal, Plumage); pieces turned at random read as confetti.
- **A wall must open.** One with no holes is a lid: the sky, the nebulae and the sense of depth go with it.
- **Dress a whole batch at once, country first.** 170 animal cells arrived in a dozen soft skies and made twelve twins (2026-12-27). Written out as one table, a line a cell with its sky, wall and
  motes, they were dressed in one sitting with four twins left to fix: the table shows a repeat that a cell at a time hides.
- **Look for the weather everybody wears.** On 2026-12-27 eight plain motes (Snowflake, Drop, Feather, Petal, Ash, Leaf, Splinter, Grain) drifted in 1,095 cells. Keep the plain mote as the
  weather and pair it with the one thing the cell's story has in it: a boat yard's drops carry anchors, a stone forest's sand carries ammonites. The pair costs one draw call.
- **A mote is a silhouette, and it shows its side.** One outline of about twenty points, cut out and stood up (`side`, `flat` and `clipped` in `parts/sundries.py`, 4 n - 4 triangles for n points),
  says elephant sooner than a body built of boxes at the same cost. A mote faces the crystal and so does the pilot, so an animal left alone shows its tail: `abeam` turns it to show its side, and
  `facing` hangs a flat thing up like a sign. 2026-12-27.
- **Every mote is posed for a pilot looking at the core.** A mote faces the crystal, and so, most of the time, does whoever is flying. Drawn front along +z and left like that, a fish shows its tail, a
  coin its edge and a candle its foot: seen that way, hardly one of the first 198 could be named. `parts/shards.py` now poses them all from six lists: `STAND` (on end, like a sign), `TOPPLE` (the same,
  the other way up), `ABEAM` (its side), `EDGE` (drawn flat, known from the side), `SOAR` (climbing, both wings seen) and `FALL` (blown off something). Keep drawing front along +z, add the name to
  one of the lists, and look at it from BEHIND, 20 degrees off, before you call it done. 2026-12-27.
- **A mote is a speck from more than a few hundred units off (judged by eye in pictures from the game).** Named shapes (swallows, paper cranes, kites: `parts/flotsam.py`) read as themselves only near by, and from its side: the ones straight ahead show the pilot their narrow end. So the common mote sets the
  weather of the cell, and the rare one is a reward for flying close. Give it one wide flat outline (wings, a pan, a kite); a thin or lumpy shape stays a speck.
- **A mote can be a known thing.** Quavers, paper planes and shells were read at once in the game, at a few units long; a
  mote of the world's own subject says more than a neutral chip.
- **Motion is a wave that crosses the wall**, not each piece shaking by itself: near pieces lean nearly alike.
- **A material colour is stored as the eye sees it.** Convert it to linear before giving it to the kit's renderer.

- **A wheel may stand up.** A part turns about any axle through the core, not only the upright one, so a big wheel, a hamster's wheel, a paddle steamer and a
  log all work: `rolls` in `parts/fairground.py`. An open wheel seen from the side leaves the core in plain sight (0.8 of the views), and it is known at once.
- **Turn a piece with `yaw`, never with a matrix typed by hand.** A mirrored matrix (determinant -1) puts a piece in the right place inside out. The inside-out test in `cell_parts.py` adds up the whole nucleus, so a few mirrored bricks or fins
  pass it: add up the volume of each connected piece when in doubt.
- **Put one thing in the middle and send its company round it.** Bees and a hive, swifts and a church tower, vultures and a cactus: `parts/processions.py`, `parts/roundabouts.py`, `parts/callers.py`, `parts/fairground.py`, `parts/pastimes.py` and `parts/visitors.py`
  draws one figure, and `troop` stands a row of them on a circle, facing the way they go, tipped and banked, as one moving part. Two or three rows at
  different speeds and leans fill the ball; a single flat row leaves it a disc. 2026-12-27.
- **Keep the head in the clear.** A rhinoceros was a barrel on legs until the people at its nose were moved to its tail: the head and the one thing that names the animal (a horn, a trunk, a neck) need
  empty air round them from every side. Draw a new nucleus from three angles, a third of a turn apart, before it goes in, and move whoever stands before the head. One long straight thing pointing up reads as a cannon: open
  the jaws, bend the neck, let the legs hang. 2026-12-28.
- **Look at the whole set side by side now and then.** All 158 nuclei on four sheets took a minute, and four of the early ones (Masks, Moon, Clutch, Coral) stood out as
  tangles of lines. Drawn again as solid things (`parts/redrawn.py`), they changed 170 cells without touching one of them. 2026-12-27.
- **Never leave a default on.** 237 landscapes came in with Peel at the middle and one of a few walls and skies, and 87 of those cells wore the same three
  parts as another cell. Dressing them was one table of 237 lines (cell, sky, wall, motes, nucleus), written country first, checked by script, and applied in one go. 2026-12-27.
- **Things people put up read as fast as trees do.** Bridges, castles, chimneys, a viaduct: the outline has to be told apart at a hundred pixels, so give each
  one thing nothing else has (the hangers of a bridge, the notches of a keep, the hump of a camel) and leave the rest plain.
- **A row that meets itself.** The viaduct's arches are exactly one place wide (`_StandTall` = 6.2832 / `_StandCount`, evenly spaced, no far row), so the deck
  runs all the way round the sky without a join. A wall, a hedge or a fence can be drawn the same way.
- **Write a new outline once.** The sixteen were written as plain sums and turned into the shader's two copies and `sky_look.py` by a script; `sky_proof.py`
  then found the one slip (an exponential that ran away under the ground), which would have been black holes in the sky on a real card.
