Shader "CosmicShore/HyperSeaSkybox"
{
    Properties
    {
        [Header(Base Atmosphere)]
        _DeepColor ("Deep Space Color", Color) = (0.01, 0.005, 0.03, 1)
        _AmbientColor ("Ambient Glow Color", Color) = (0.04, 0.025, 0.07, 1)
        _AmbientStrength ("Ambient Glow Strength", Range(0, 0.5)) = 0.12

        [Header(Galactic Plane)]
        _GalacticNormal ("Galactic Plane Normal", Vector) = (0.1, 1.0, 0.15, 0)
        _GalacticColor ("Galactic Plane Color", Color) = (0.45, 0.4, 0.32, 1)
        [HDR]_GalacticEmission ("Galactic Emission Boost", Color) = (0.6, 0.5, 0.35, 1)
        _GalacticBrightness ("Galactic Brightness", Range(0, 5)) = 1.4
        _GalacticWidth ("Galactic Width", Range(0.02, 0.8)) = 0.18
        _GalacticNoiseScale ("Galactic Noise Scale", Range(0.5, 15)) = 4.0
        _GalacticNoiseStrength ("Galactic Edge Noise", Range(0, 1)) = 0.45

        [Header(Star Field)]
        _StarDensity ("Star Density", Range(20, 200)) = 80
        _StarBrightness ("Star Brightness", Range(0, 5)) = 2.5
        _StarBaseProb ("Star Base Probability", Range(0, 1)) = 0.25
        _StarGalacticBoost ("Star Galactic Plane Boost", Range(0, 1)) = 0.35
        _StarConcentration ("Star Galactic Concentration", Range(0, 100)) = 1.2
        _TwinkleSpeed ("Twinkle Speed", Range(0, 5)) = 1.5
        // The star temperature ramp, hot to cool (Docs/VesselModels/COLOR_TRACE.md: every colour the sky draws is a
        // material colour the worn colour set repaints). Stored sRGB like every Color property; Unity linearizes them
        // to the ramp's old constants (0.65, 0.75, 1), (1, 0.95, 0.88), (1, 0.78, 0.4), (1, 0.45, 0.25).
        _StarColorHot ("Star Colour Hot (blue-white)", Color) = (0.82665706, 0.88082502, 1, 1)
        _StarColorWhite ("Star Colour White", Color) = (1, 0.9776916, 0.9452769, 1)
        _StarColorWarm ("Star Colour Warm (yellow)", Color) = (1, 0.8962439, 0.6651851, 1)
        _StarColorCool ("Star Colour Cool (red-orange)", Color) = (1, 0.7014107, 0.5370987, 1)

        [Header(Nebulae)]
        [HDR]_NebulaColor1 ("Nebula Color 1 (Rose)", Color) = (0.5, 0.06, 0.3, 1)
        [HDR]_NebulaColor2 ("Nebula Color 2 (Teal)", Color) = (0.06, 0.35, 0.45, 1)
        [HDR]_NebulaColor3 ("Nebula Color 3 (Violet)", Color) = (0.2, 0.06, 0.4, 1)
        _NebulaStrength ("Nebula Strength", Range(0, 2)) = 0.55
        _NebulaScale ("Nebula Scale", Range(0.5, 10)) = 2.5

        [Header(Dust Lanes)]
        _DustStrength ("Dust Strength", Range(0, 1)) = 0.45
        _DustScale ("Dust Scale", Range(0.5, 10)) = 2.0

        [Header(Galactic Core)]
        _CoreDirection ("Core Direction", Vector) = (1.0, -0.1, 0.3, 0)
        [HDR]_CoreColor ("Core Color", Color) = (1.0, 0.85, 0.5, 1)
        _CoreBrightness ("Core Brightness", Range(0, 15)) = 5.0
        _CoreSize ("Core Size", Range(0.01, 0.3)) = 0.1
        _CoreHaloSize ("Core Halo Size", Range(0.05, 1.0)) = 0.35
        [HDR]_CoreHaloColor ("Core Halo Color", Color) = (0.5, 0.3, 0.15, 1)

        [Header(Andromeda)]
        _AndromedaDirection ("Andromeda Direction", Vector) = (-0.5, 0.35, 0.8, 0)
        [HDR]_AndromedaDiskColor ("Disk Color", Color) = (0.3, 0.35, 0.55, 1)
        [HDR]_AndromedaNucleusColor ("Nucleus Color", Color) = (0.6, 0.55, 0.4, 1)
        _AndromedaBrightness ("Brightness", Range(0, 3)) = 1.0
        _AndromedaSize ("Angular Size", Range(0.02, 0.4)) = 0.1

        [Header(Cellular Overlay)]
        _CellOverlayStrength ("Cell Overlay Strength", Range(0, 0.5)) = 0.12
        _CellOverlayScale ("Cell Overlay Scale", Range(1, 40)) = 8.0
        _CellOverlayColor ("Cell Overlay Color", Color) = (0.14, 0.21, 0.62, 1)
        _CellEdgeSharpness ("Cell Edge Sharpness", Range(1, 20)) = 8.0

        [Header(Membrane Atmosphere Bridge)]
        _AtmosphereColor ("Atmosphere Color", Color) = (0.02, 0.04, 0.18, 1)
        _AtmosphereStrength ("Atmosphere Strength", Range(0, 1)) = 0.25
        _AtmosphereHeight ("Atmosphere Height Bias", Range(-1, 1)) = -0.3
        _AtmosphereFalloff ("Atmosphere Falloff", Range(0.5, 8)) = 2.5

        // Twenty-two things only a cell's own sky lights (Docs/CELL_PARTS.md). Each is off at a strength of 0, and then costs one test.
        // They draw in colours the sky already has, so a colour set repaints them with the rest.
        [Header(Curtains)]
        _CurtainStrength ("Curtain Strength", Range(0, 3)) = 0
        _CurtainScale ("Curtain Folds", Range(0.5, 12)) = 3.0
        _CurtainHeight ("Curtain Hem Height", Range(-1, 1)) = 0.05

        [Header(Sister Cells)]
        _SisterDirection ("First Sister Direction", Vector) = (0.6, 0.3, 0.7, 0)
        _SisterStrength ("Sister Strength", Range(0, 3)) = 0
        _SisterCount ("Sister Count", Range(1, 8)) = 5
        _SisterSize ("Sister Angular Size", Range(0.02, 0.95)) = 0.2
        _SisterSeed ("Sister Seed", Range(0, 100)) = 0
        _SisterVeins ("Sister Vein Fineness", Range(1, 12)) = 4.5

        [Header(Shafts Of Light)]
        _ShaftDirection ("Shaft Source Direction", Vector) = (0.2, 1.0, 0.1, 0)
        _ShaftStrength ("Shaft Strength", Range(0, 3)) = 0
        _ShaftScale ("Shaft Fineness", Range(1, 20)) = 6.0
        _ShaftFalloff ("Shaft Falloff", Range(0.5, 8)) = 2.0

        [Header(Currents)]
        _CurrentStrength ("Current Line Strength", Range(0, 2)) = 0
        _CurrentScale ("Current Scale", Range(0.3, 6)) = 1.2
        _CurrentLines ("Current Lines", Range(2, 40)) = 14
        _CurrentWidth ("Current Line Width (radians)", Range(0.0005, 0.02)) = 0.003

        [Header(Far Hills)]
        _RidgeStrength ("Hills Strength", Range(0, 3)) = 0
        _RidgeHeight ("Hills Horizon Height", Range(-1, 1)) = -0.1
        _RidgeRise ("Hills Rise", Range(0.01, 0.6)) = 0.12
        _RidgeScale ("Hills Fineness", Range(0.5, 20)) = 3.0
        _RidgeMirror ("Hills In Still Water Below", Range(0, 1)) = 0

        [Header(Tree Trunks)]
        _TrunkStrength ("Trunks Strength", Range(0, 3)) = 0
        _TrunkCount ("Trunks In The Nearest Row", Range(3, 60)) = 12
        _TrunkWidth ("Trunks Thickness", Range(0.1, 1.5)) = 0.8
        _TrunkSeed ("Trunks Seed", Range(0, 50)) = 1

        [Header(Rock With Openings)]
        _RockDirection ("First Opening Direction", Vector) = (-0.6, 0.35, 0.7, 0)
        _RockStrength ("Rock Strength", Range(0, 3)) = 0
        _RockCount ("Rock Openings", Range(1, 7)) = 1
        _RockOpen ("First Opening Radius (radians)", Range(0.05, 2)) = 0.6
        _RockSeed ("Rock Seed", Range(0, 50)) = 1

        [Header(Rooftops)]
        _TownStrength ("Rooftops Strength", Range(0, 3)) = 0
        _TownCount ("Houses In The Nearest Street", Range(6, 90)) = 26
        _TownRise ("Houses Height", Range(0.02, 1.5)) = 0.2
        _TownHeight ("Rooftops Horizon Height", Range(-1, 1)) = -0.1
        _TownRoof ("Roof Pitch (0 is flat, no chimneys)", Range(0, 1.5)) = 1
        _TownLit ("Share Of Windows Lit", Range(0.01, 1)) = 0.35
        _TownSeed ("Rooftops Seed", Range(0, 50)) = 1

        [Header(Tent Roof)]
        _CanvasDirection ("Tent Hub Direction", Vector) = (0, 1, 0, 0)
        _CanvasStrength ("Tent Strength", Range(0, 3)) = 0
        _CanvasCount ("Tent Stripes", Range(4, 80)) = 28
        _CanvasReach ("Tent Hem (radians from the hub)", Range(0.2, 3)) = 1.3

        [Header(Stage Curtains)]
        _DrapeDirection ("Stage Direction", Vector) = (-0.6, 0, 0.7, 0)
        _DrapeStrength ("Curtains Strength", Range(0, 3)) = 0
        _DrapeCount ("Folds To A Radian", Range(1, 30)) = 7
        _DrapeOpen ("Stage Half Width (radians)", Range(0.1, 3)) = 0.9

        [Header(Open Sea)]
        _SeaDirection ("Road Of Light Direction", Vector) = (-0.6, 0, 0.7, 0)
        _SeaStrength ("Sea Strength", Range(0, 3)) = 0
        _SeaHeight ("Sea Horizon Height", Range(-1, 1)) = -0.1
        _SeaRise ("Swell Height (0 is a calm)", Range(0, 1)) = 0
        _SeaScale ("Wave Scale", Range(0.2, 12)) = 3
        _SeaGlint ("Road Of Light Strength", Range(0, 2)) = 0.6

        [Header(Arches)]
        _ArchStrength ("Arches Strength", Range(0, 3)) = 0
        _ArchCount ("Arches In The Nearest Arcade", Range(5, 60)) = 16
        _ArchRise ("Storey Height", Range(0.1, 2)) = 0.6
        _ArchTiers ("Storeys", Range(1, 12)) = 1
        _ArchHeight ("Arches Floor Height", Range(-2, 1)) = -0.2
        _ArchMirror ("Standing In Water", Range(0, 1)) = 0

        [Header(Shelves)]
        _ShelfStrength ("Shelves Strength", Range(0, 3)) = 0
        _ShelfCount ("Things Right Round A Shelf", Range(24, 360)) = 168
        _ShelfRise ("Shelf Height", Range(0.05, 1)) = 0.2
        _ShelfTop ("Shelves Top", Range(-0.5, 8)) = 1.1
        _ShelfJars ("Jars (0 is books)", Range(0, 1)) = 0
        _ShelfSeed ("Shelves Seed", Range(0, 50)) = 1

        [Header(Clouds)]
        _CloudDirection ("Lit From", Vector) = (-0.6, 0.3, 0.7, 0)
        _CloudStrength ("Clouds Strength", Range(0, 3)) = 0
        _CloudHeight ("Clouds Floor Height", Range(-1, 1)) = -0.25
        _CloudRise ("Clouds Height", Range(0.02, 2)) = 0.3
        _CloudScale ("Clouds Scale", Range(0.5, 10)) = 3
        _CloudGlow ("Light Along The Tops", Range(0, 2)) = 0.35

        [Header(Wheels)]
        _WheelDirection ("First Wheel Direction", Vector) = (-0.6, 0.1, 0.7, 0)
        _WheelStrength ("Wheels Strength", Range(0, 3)) = 0
        _WheelCount ("Wheels", Range(1, 9)) = 9
        _WheelSize ("First Wheel Size (radians)", Range(0.1, 1.5)) = 0.8
        _WheelFace ("Clock Faces (0 is toothed wheels)", Range(0, 1)) = 0
        _WheelSeed ("Wheels Seed", Range(0, 50)) = 1

        [Header(Tall Grass)]
        _GrassStrength ("Grass Strength", Range(0, 3)) = 0
        _GrassCount ("Blades In The Nearest Stand", Range(8, 160)) = 46
        _GrassRise ("Grass Height", Range(0.1, 4)) = 1
        _GrassHeight ("Ground Height", Range(-2, 1)) = -0.5
        _GrassLean ("Grass Lean", Range(0, 1.4)) = 1.2
        _GrassBloom ("Share In Flower", Range(0, 1)) = 0
        _GrassSeed ("Grass Seed", Range(0, 50)) = 1

        [Header(A World)]
        _GlobeDirection ("World Direction", Vector) = (-0.6, 0.15, 0.7, 0)
        _GlobeLight ("Lit From", Vector) = (0.6, 0.4, -0.4, 0)
        _GlobePole ("World Pole", Vector) = (0.35, 0.9, 0.25, 0)
        _GlobeStrength ("World Strength", Range(0, 3)) = 0
        _GlobeSize ("World Size (radians)", Range(0.05, 1.5)) = 0.45
        _GlobeBands ("Bands Of A Giant", Range(4, 60)) = 17
        _GlobeStone ("A Moon (0 is a banded giant)", Range(0, 1)) = 0
        _GlobeWarm ("Warm Light On Its Day Side", Range(0, 1)) = 0.12
        _GlobeRing ("Rings", Range(0, 1)) = 0
        _GlobeCrown ("Sun Behind It", Range(0, 2)) = 0

        [Header(A Room With Windows)]
        _PaneStrength ("Room Strength", Range(0, 3)) = 0
        _PaneCount ("Windows Round", Range(3, 32)) = 8
        _PaneRise ("Storey Height", Range(0.2, 3)) = 1.0
        _PaneHeight ("Sill Height", Range(-1, 1)) = -0.25
        _PaneWidth ("Window Width (of its share of the wall)", Range(0.1, 1)) = 0.5
        _PaneTall ("Window Height (of its storey)", Range(0.1, 1)) = 0.8
        _PaneTiers ("Storeys", Range(1, 6)) = 1
        _PaneShape ("Square 0, Arched 1, Round 2", Range(0, 2)) = 0
        _PaneBars ("Panes Across", Range(1, 6)) = 2
        _PanePaper ("Wallpaper", Range(0, 1)) = 1
        _PaneCloth ("Curtains", Range(0, 1)) = 0
        _PaneRoof ("Ceiling (0 is open to the sky)", Range(0, 1)) = 1

        [Header(The Inside Of A Pipe)]
        _PipeDirection ("Pipe Runs Toward", Vector) = (-0.6, 0.1, 0.7, 0)
        _PipeStrength ("Pipe Strength", Range(0, 3)) = 0
        _PipeRings ("Rings To A Radius", Range(0.1, 8)) = 2.5
        _PipeStaves ("Staves Round", Range(1, 40)) = 16
        _PipeBond ("Laid Like Brick", Range(0, 1)) = 0
        _PipeTwist ("Rifling", Range(-4, 4)) = 0
        _PipeRibs ("Ribs", Range(0, 1)) = 0
        _PipeRough ("Rough", Range(0, 2)) = 0.4
        _PipeSeams ("Seams", Range(0, 2)) = 1
        _PipeLong ("Length (in its radii)", Range(1.5, 20)) = 7
        _PipeWarm ("Warm Light At The Far End", Range(0, 1)) = 0
        _PipeWater ("Water Level Below The Middle (1 is dry)", Range(0.1, 1)) = 1

        [Header(Things Standing Along The Horizon)]
        _StandDirection ("Light Behind Them From", Vector) = (-0.5, 0, 0.85, 0)
        _StandStrength ("Standing Things Strength", Range(0, 3)) = 0
        _StandHeight ("Their Horizon", Range(-1, 1)) = -0.06
        [IntRange] _StandKind ("0 Tree 1 Palm 2 Cactus 3 Pylon 4 Mill 5 Crane 6 Wheel 7 Stones 8 Ship 9 Dome 10 Dish 11 Balloon 12 Head 13 Pagoda 14 Church 15 Lighthouse 16 Rocket 17 Tent 18 Weed 19 Toadstool 20 Fir 21 Oil Pump 22 Long Neck 23 Volcano 24 Bridge 25 Pyramid 26 Turbine 27 Castle 28 Iceberg 29 Switchback 30 Bonfire 31 Colossus 32 Chimneys 33 Poplar 34 Firework 35 Camel 36 Viaduct 37 Geyser 38 Scarecrow 39 Gate 40 Sunflower 41 Candle 42 Whale's Tail 43 Chessman 44 Street Lamp 45 Dandelion Clock 46 Fan Coral 47 Parasol 48 Teapot 49 Beehive 50 Headstone 51 Cat 52 Penguin 53 Meerkat 54 Heron 55 Snowman 56 Lantern 57 Flask 58 Cello 59 Elephant 60 Tulip 61 Stalagmite 62 Stag 63 Hare 64 Owl on a Post 65 Tyrant 66 Bear 67 Frog 68 Snail 69 Books 70 Gramophone 71 Hourglass 72 Robot 73 Seahorse 74 Giraffe 75 Telephone Box 76 Steam Train 77 Arms 78 Ghost 79 Cupcake 80 Diver 81 Wool 82 Tall Clock 83 Umbrella 84 Cow 85 Swan 86 Fishing Boat 87 Dragon 88 Kangaroo 89 Wizard 90 Wishing Well 91 Grand Piano 92 Flamingo 93 Wolf 94 Tree House 95 High Bicycle 96 Peacock 97 Squirrel 98 Harpist 99 Carousel 100 Astronaut 101 Mermaid 102 Walking House 103 Juggler 104 Lamplighter 105 Gondola 106 Ballerina 107 Octopus 108 Stargazer 109 Kite Flyer 110 Swing 111 Angler 112 Butterfly 113 Knight 114 Sewing Machine 115 Moose 116 Unicorn 117 Flying Saucer 118 Chimney Sweep 119 Hanging Bat 120 Dragonfly 121 Rhinoceros 122 Skater 123 Goat on a Rock 124 Rocking Horse 125 Herald 126 Airship 127 Lunch on a Girder 128 Ape on a Tower 129 Sea Serpent 130 Wire Walker 131 Pelican 132 Wooden Horse 133 Leafcutter Ant 134 Panda 135 Cable Car 136 Submarine 137 Sandcastle 138 High Diver 139 Sphinx 140 Crab 141 Cockerel 142 Hammock 143 Spider in a Web 144 Tortoise 145 Fiddler on the Roof 146 Fox 147 Crow on a Signpost 148 Fire Engine 149 Witch 150 Swordfish 151 Pole of Faces 152 Racing Yacht 153 Snake in a Basket 154 Rhinoceros 155 Lion on a Rock 156 Stegosaurus 157 Crocodile 158 Ostrich 159 Polar Bear 160 Piper 161 Tractor 162 Seal with a Ball 163 Rocking Horse 164 Rubber Duck 165 Hippopotamus 166 Mammoth 167 Walrus 168 Hedgehog 169 Chameleon 170 Galleon 171 Digger 172 Strong Man 173 Toucan 174 Flying Pig 175 Pirate 176 Koala 177 Parachutist 178 Bus 179 Skeleton 180 Kingfisher 181 Laden Car 182 Grasshopper 183 Reader 184 Rabbit in a Hat 185 Scorpion 186 Helicopter 187 Ice Cream 188 Dachshund 189 Motorcyclist 190 Drummer 191 Mouse and Cheese 192 Genie 193 Bee and Flower 194 Trapeze 195 Caterpillar 196 Photographer 197 Anglerfish 198 Toaster 199 Flytrap 200 Treasure Chest 201 Bath 202 Mole 203 Dolphin 204 Surfer 205 Cannon 206 Opera Singer 207 Centaur 208 Lobster 209 Sloth 210 First Wheel 211 Stork 212 Cook 213 Stilt Walker 214 Conductor 215 Painter 216 Triceratops 217 Jellyfish 218 Raccoon 219 Goose 220 Sofa 221 Tug Of War 222 Smith 223 Pterodactyl 224 Golfer 225 Count 226 Cat And Goldfish 227 Sleeper 228 Space Hopper 229 Gnome 230 Llama 231 Lookout 232 Mantis 233 Dodo 234 Reaper 235 Beaver 236 Duellists 237 Washing Line 238 Dung Beetle 239 Mummy 240 Vulture 241 Lifeguard 242 Policeman 243 Trombone 244 Counted Sheep 245 Metal Detector 246 Anteater 247 Bull 248 Jack In The Box 249 Cuckoo Clock 250 Skunk 251 Yeti 252 Hen 253 Detective 254 Bowling Pins 255 Caber 256 Sumo 257 Apple Picker 258 Seesaw 259 Cow 260 Tennis 261 Viking 262 Marrow 263 Clockwork Mouse 264 Stable Door 265 Dog Walk 266 Bath 267 Otters 268 Goat Car 269 Giraffe Drink 270 Bus Shelter 271 Hen Bicycle 272 Vicar 273 Tyre 274 Raccoon Coat 275 Piano Upstairs 276 Umbrella Wind 277 Hen Suitcase 278 Ostrich Sand 279 In Halves 280 Pushed Car 281 Fishmonger 282 Pram 283 Crocodile Nurse 284 Bear Stuck 285 General 286 Hide And Seek 287 Waiter 288 Cow Boat 289 Mouse Walk 290 Paddling Pool 291 Fox Flowers 292 Hippo Scales 293 Knight Hoist 294 Trolley 295 Fish Fishing 296 Lion Chair 297 Goalkeeper 298 Pig Opera 299 Cat Burglar 300 Snake Flute 301 Dragon Candles 302 Ice Cream Van 303 Limbo 304 Speeding Tortoise 305 Wolf Brick 306 Kangaroo Boxing 307 Squirrel Bank 308 Vulture 309 Spider Rug 310 Camel Straw 311 Peacock Glass 312 Owl School 313 Lobster Pan 314 Hippo Slide 315 Penguin Waiter 316 Elephant Hose 317 Ghost Mouse 318 Horse Couch 319 Two Swans 320 Cow Trampoline 321 Turnip 322 Tiger Tea 323 Monkey Barber 324 Skipping Snake 325 Tiptoe 326 Vampire Dentist 327 Giraffe Knot 328 Hedgehog Balloons 329 Bull Ironing 330 Snail Pump 331 Claw Machine 332 Reading Fish 333 Wolf Lamp 334 Crocodile Letterbox 335 Whale Bus 336 Tug Of War 337 Crocodile Bridge 338 Butterfly Net 339 Skittles 340 Stretcher 341 Hat Lost 342 Holding Wool 343 Snail Walk 344 Auction Giraffe 345 Diving Hippo 346 Rhino Hut 347 Ladder Snake 348 Motorcycle Hen 349 Sack Race 350 Egg And Spoon 351 Duck Liner 352 Elephant Crane 353 Hedgehog Cactus 354 Elephant Bicycle 355 Crocodile Piano 356 Camel Tent 357 Octopus Traffic 358 Bats Pegged 359 Lion Scratching 360 Bear Rowing 361 Seal Dishes 362 Frog Motor 363 Whale Umbrella", Range(0, 363)) = 0
        _StandCount ("Places Round The Sky", Range(2, 40)) = 12
        _StandTall ("How Tall", Range(0.05, 2)) = 0.4
        _StandFar ("Smaller Ones Farther Off", Range(0, 1)) = 1
        _StandEven ("Evenly Spaced", Range(0, 1)) = 0
        _StandFull ("Every Place Taken", Range(0, 1)) = 0.5
        _StandGlow ("Light Behind Them", Range(0, 2)) = 1
        _StandWarm ("How Warm That Light Is", Range(0, 2)) = 0.5
        _StandGround ("Ground Under Them", Range(0, 1)) = 1
        _StandLamps ("Their Lamps", Range(0, 2)) = 0
        _StandSeed ("Seed", Range(0, 50)) = 3

        [Header(A Sky That Is A Surface)]
        _PageStrength ("Surface Strength", Range(0, 3)) = 0
        _PageHeight ("Middle Height", Range(-1, 1)) = 0
        [IntRange] _PageKind ("0 Blackboard 1 Blueprint 2 Circuit 3 Star Chart 4 Tiles 5 Patchwork 6 Letter 7 Control Room", Range(0, 7)) = 0
        _PageCount ("Squares Round The Sky", Range(4, 160)) = 14
        _PageTall ("How Far It Goes Up And Down", Range(0.1, 8)) = 1.6
        _PageWarm ("Warm Light On It", Range(0, 2)) = 1
        _PageSeed ("Seed", Range(0, 50)) = 3

        [Header(Rings Of Light)]
        _HaloDirection ("Rings Centre Direction", Vector) = (0.4, 0.5, 0.75, 0)
        _HaloStrength ("Rings Strength", Range(0, 3)) = 0
        _HaloCount ("Rings Count", Range(1, 40)) = 1
        _HaloSize ("Outermost Ring Radius (radians)", Range(0.02, 3)) = 0.4
        _HaloWidth ("Ring Line Width (radians)", Range(0.0005, 0.05)) = 0.004

        [Header(Animation)]
        _DriftSpeed ("Drift Speed", Range(0, 0.1)) = 0.008
    }

    // ================================================================
    // SHARED HLSL INCLUDE (inlined via CGINCLUDE)
    // Both SubShaders use the same procedural generation logic.
    // ================================================================

    CGINCLUDE

    #include "UnityCG.cginc"

    // ---- Properties ----
    half4 _DeepColor;
    half4 _AmbientColor;
    half _AmbientStrength;

    float4 _GalacticNormal;
    half4 _GalacticColor;
    half4 _GalacticEmission;
    half _GalacticBrightness;
    half _GalacticWidth;
    half _GalacticNoiseScale;
    half _GalacticNoiseStrength;

    half _StarDensity;
    half _StarBrightness;
    half _StarBaseProb;
    half _StarGalacticBoost;
    half _StarConcentration;
    half _TwinkleSpeed;
    half4 _StarColorHot;
    half4 _StarColorWhite;
    half4 _StarColorWarm;
    half4 _StarColorCool;

    half4 _NebulaColor1;
    half4 _NebulaColor2;
    half4 _NebulaColor3;
    half _NebulaStrength;
    half _NebulaScale;

    half _DustStrength;
    half _DustScale;

    float4 _CoreDirection;
    half4 _CoreColor;
    half _CoreBrightness;
    half _CoreSize;
    half _CoreHaloSize;
    half4 _CoreHaloColor;

    float4 _AndromedaDirection;
    half4 _AndromedaDiskColor;
    half4 _AndromedaNucleusColor;
    half _AndromedaBrightness;
    half _AndromedaSize;

    half _CellOverlayStrength;
    // A GLOBAL, not a material property: 1 while a 2D camera renders (TwoDCameraSky), 0 for every other camera.
    // A 2D camera slides and zooms across a plane while the sky only follows rotation, so the cell net would sit
    // magnified and glued to its screen (Garrett, 2026-10-25: "doing something weird with the voroni effect").
    // Unset it reads 0, so the sky looks exactly as authored everywhere else.
    half _SkyCellOverlaySuppress;
    half _CellOverlayScale;
    half4 _CellOverlayColor;
    half _CellEdgeSharpness;

    half4 _AtmosphereColor;
    half _AtmosphereStrength;
    half _AtmosphereHeight;
    half _AtmosphereFalloff;

    half _CurtainStrength;
    half _CurtainScale;
    half _CurtainHeight;

    float4 _SisterDirection;
    half _SisterStrength;
    half _SisterCount;
    half _SisterSize;
    float _SisterSeed;
    half _SisterVeins;

    float4 _ShaftDirection;
    half _ShaftStrength;
    half _ShaftScale;
    half _ShaftFalloff;

    half _CurrentStrength;
    half _CurrentScale;
    half _CurrentLines;
    half _CurrentWidth;

    half _RidgeStrength;
    half _RidgeHeight;
    half _RidgeRise;
    half _RidgeScale;
    half _RidgeMirror;

    float4 _HaloDirection;
    half _HaloStrength;
    half _HaloCount;
    half _HaloSize;
    half _HaloWidth;

    float _TrunkStrength;
    float _TrunkCount;
    float _TrunkWidth;
    float _TrunkSeed;
    float _RockStrength;
    float _RockCount;
    float _RockOpen;
    float _RockSeed;
    float4 _RockDirection;
    float _TownStrength;
    float _TownCount;
    float _TownRise;
    float _TownHeight;
    float _TownRoof;
    float _TownLit;
    float _TownSeed;
    float _CanvasStrength;
    float _CanvasCount;
    float _CanvasReach;
    float _DrapeStrength;
    float _DrapeCount;
    float _DrapeOpen;
    float4 _CanvasDirection;
    float4 _DrapeDirection;
    float _ShelfStrength;
    float _ShelfCount;
    float _ShelfRise;
    float _ShelfTop;
    float _ShelfJars;
    float _ShelfSeed;
    float _ArchStrength;
    float _ArchCount;
    float _ArchRise;
    float _ArchTiers;
    float _ArchHeight;
    float _ArchMirror;
    float _SeaStrength;
    float _SeaHeight;
    float _SeaRise;
    float _SeaScale;
    float _SeaGlint;
    float4 _SeaDirection;
    float _CloudStrength;
    float _CloudHeight;
    float _CloudRise;
    float _CloudScale;
    float _CloudGlow;
    float _WheelStrength;
    float _WheelCount;
    float _WheelSize;
    float _WheelFace;
    float _WheelSeed;
    float _GrassStrength;
    float _GrassCount;
    float _GrassRise;
    float _GrassHeight;
    float _GrassLean;
    float _GrassBloom;
    float _GrassSeed;
    float4 _CloudDirection;
    float4 _WheelDirection;
    float _PageStrength;
    float _PageHeight;
    float _PageKind;
    float _PageCount;
    float _PageTall;
    float _PageWarm;
    float _PageSeed;
    float _StandStrength;
    float _StandHeight;
    float _StandKind;
    float _StandCount;
    float _StandTall;
    float _StandFar;
    float _StandEven;
    float _StandFull;
    float _StandGlow;
    float _StandWarm;
    float _StandGround;
    float _StandLamps;
    float _StandSeed;
    float4 _StandDirection;
    float _PipeStrength;
    float _PipeRings;
    float _PipeStaves;
    float _PipeBond;
    float _PipeTwist;
    float _PipeRibs;
    float _PipeRough;
    float _PipeSeams;
    float _PipeLong;
    float _PipeWarm;
    float _PipeWater;
    float4 _PipeDirection;
    float _PaneStrength;
    float _PaneCount;
    float _PaneRise;
    float _PaneHeight;
    float _PaneWidth;
    float _PaneTall;
    float _PaneTiers;
    float _PaneShape;
    float _PaneBars;
    float _PanePaper;
    float _PaneCloth;
    float _PaneRoof;
    float _GlobeStrength;
    float _GlobeSize;
    float _GlobeBands;
    float _GlobeStone;
    float _GlobeWarm;
    float _GlobeRing;
    float _GlobeCrown;
    float4 _GlobeDirection;
    float4 _GlobeLight;
    float4 _GlobePole;

    half _DriftSpeed;

    // ---- Structs ----
    struct appdata
    {
        float4 vertex : POSITION;
    };

    struct v2f
    {
        float4 pos : SV_POSITION;
        float3 viewDir : TEXCOORD0;
    };

    // ================================================================
    // NOISE TOOLKIT
    // Hash Without Sin - robust, portable hash functions
    // ================================================================

    float hash31(float3 p)
    {
        p = frac(p * float3(0.1031, 0.1030, 0.0973));
        p += dot(p, p.yxz + 33.33);
        return frac((p.x + p.y) * p.z);
    }

    float3 hash33(float3 p)
    {
        p = frac(p * float3(0.1031, 0.1030, 0.0973));
        p += dot(p, p.yxz + 33.33);
        return frac(float3(
            (p.x + p.y) * p.z,
            (p.x + p.z) * p.y,
            (p.y + p.z) * p.x
        ));
    }

    // 3D value noise
    float valueNoise(float3 p)
    {
        float3 i = floor(p);
        float3 f = frac(p);
        f = f * f * (3.0 - 2.0 * f);

        float n000 = hash31(i);
        float n100 = hash31(i + float3(1, 0, 0));
        float n010 = hash31(i + float3(0, 1, 0));
        float n110 = hash31(i + float3(1, 1, 0));
        float n001 = hash31(i + float3(0, 0, 1));
        float n101 = hash31(i + float3(1, 0, 1));
        float n011 = hash31(i + float3(0, 1, 1));
        float n111 = hash31(i + float3(1, 1, 1));

        return lerp(
            lerp(lerp(n000, n100, f.x), lerp(n010, n110, f.x), f.y),
            lerp(lerp(n001, n101, f.x), lerp(n011, n111, f.x), f.y),
            f.z
        );
    }

    // Fractal Brownian Motion - 3 octaves (dust, atmosphere)
    float fbm3(float3 p)
    {
        float v = 0.0;
        float a = 0.5;
        float3 shift = float3(100.0, 0.0, 0.0);

        for (int idx = 0; idx < 3; idx++)
        {
            v += a * valueNoise(p);
            p = p * 2.0 + shift;
            a *= 0.5;
        }
        return v;
    }

    // Fractal Brownian Motion - 4 octaves (nebulae)
    float fbm4(float3 p)
    {
        float v = 0.0;
        float a = 0.5;
        float3 shift = float3(100.0, 0.0, 0.0);

        for (int idx = 0; idx < 4; idx++)
        {
            v += a * valueNoise(p);
            p = p * 2.0 + shift;
            a *= 0.5;
        }
        return v;
    }

    // ================================================================
    // STAR COLOR from temperature hash (branchless)
    // Blue-white -> White -> Yellow -> Red-orange
    // ================================================================

    half3 starColor(float temp)
    {
        half3 blue   = _StarColorHot.rgb;
        half3 white  = _StarColorWhite.rgb;
        half3 yellow = _StarColorWarm.rgb;
        half3 red    = _StarColorCool.rgb;

        half3 col = lerp(blue, white, saturate(temp * 2.5));
        col = lerp(col, yellow, saturate((temp - 0.5) * 3.5));
        col = lerp(col, red, saturate((temp - 0.82) * 5.5));
        return col;
    }

    // ================================================================
    // STAR FIELD - Hubble Ultra Deep Field style
    // Every object has unique structure: no plain points.
    // Foreground stars with spikes, edge-on/face-on/irregular galaxies
    // ================================================================

    half3 computeStars(float3 dir, float time)
    {
        half3 result = 0;
        float3 galNorm = normalize(_GalacticNormal.xyz);

        float scale = _StarDensity;
        // pow(1 - galDist, c) <= 1 for c >= 0, so no cell's probability exceeds base + max(boost, 0): a hash above
        // that bound (with a margin for a GPU pow a hair over 1) is rejected by the exact test below too. Skipping
        // it first saves the normalize, dot and pow of the ~97 % of cells that are empty.
        float maxProbability = (_StarBaseProb + max(_StarGalacticBoost, 0.0)) * 1.0001 + 1e-6;
        float3 p = dir * scale;
        float3 id = floor(p);
        float3 f = frac(p) - 0.5;

        for (int x = -1; x <= 1; x++)
        for (int y = -1; y <= 1; y++)
        for (int z = -1; z <= 1; z++)
        {
            float3 neighbor = float3(x, y, z);
            float3 cellId = id + neighbor;

            // Hash for object existence
            float h = hash31(cellId);
            if (_StarConcentration >= 0.0 && h > maxProbability)
                continue;

            // Increase probability near galactic plane
            float3 cellDir = normalize((cellId + 0.5) / scale);
            float galDist = abs(dot(cellDir, galNorm));
            float probability = _StarBaseProb + _StarGalacticBoost * pow(1.0 - galDist, _StarConcentration);

            if (h > probability)
                continue;

            // Object position within cell
            float3 offset = hash33(cellId) - 0.5;
            float3 starPos = neighbor + offset - f;
            float dist = length(starPos);

            // Per-object hashes for type, shape, orientation
            float typeHash = hash31(cellId + 73.7);
            float sizeHash = hash31(cellId + 191.3);
            float temp = hash31(cellId + 127.1);
            float3 orient = normalize(hash33(cellId + 53.0) - 0.5);

            float obj = 0;
            half3 col = half3(0, 0, 0);

            // Decompose starPos into components along orient axis
            float along = dot(starPos, orient);
            float3 perpVec = starPos - along * orient;
            float perp = length(perpVec);

            if (typeHash < 0.15)
            {
                // ---- Foreground star with diffraction spikes ----
                float tightness = 600.0 + sizeHash * 800.0;
                obj = exp(-dist * dist * tightness);

                // Four-point diffraction cross
                float3 spikeA = normalize(cross(orient, float3(0.17, 1.0, 0.31)));
                float3 spikeB = normalize(cross(orient, spikeA));
                float dA = length(cross(starPos, spikeA));
                float dB = length(cross(starPos, spikeB));
                float spikes = exp(-dA * dA * 3000.0) + exp(-dB * dB * 3000.0);
                spikes *= exp(-dist * 12.0);
                obj += spikes * 0.35;

                col = starColor(temp);
            }
            else if (typeHash < 0.40)
            {
                // ---- Edge-on galaxy (elongated streak with central bulge) ----
                float elongation = 3.0 + sizeHash * 5.0;
                float spread = 10.0 + sizeHash * 8.0;
                float streak = exp(-(along * along * spread / elongation
                                   + perp * perp * spread * elongation));
                // Central bulge brighter than the arms
                float bulge = exp(-dist * dist * spread * 2.0) * 0.5;
                obj = streak + bulge;

                col = starColor(temp * 0.6 + 0.2);
            }
            else if (typeHash < 0.60)
            {
                // ---- Face-on galaxy (disk + bright nucleus + arm hint) ----
                float spread = 6.0 + sizeHash * 6.0;
                float diskFalloff = exp(-dist * dist * spread);
                float nucleus = exp(-dist * dist * spread * 8.0);

                // Hint of spiral structure via angular variation
                float3 perpDir = normalize(perpVec + 0.001);
                float3 secondAxis = normalize(cross(orient, perpDir));
                float armAngle = atan2(dot(starPos, secondAxis), dot(starPos, perpDir));
                float armPattern = sin(armAngle * 2.0 + dist * spread * 0.8) * 0.3 + 0.7;

                obj = diskFalloff * armPattern * 0.4 + nucleus * 0.7;

                col = starColor(temp * 0.5 + 0.25);
            }
            else if (typeHash < 0.78)
            {
                // ---- Irregular / interacting galaxy (asymmetric blob) ----
                // Offset the center slightly for asymmetry
                float3 asymOffset = (hash33(cellId + 97.3) - 0.5) * 0.15;
                float3 asymPos = starPos + asymOffset;
                float asymDist = length(asymPos);

                float spread = 8.0 + sizeHash * 12.0;
                float blob = exp(-asymDist * asymDist * spread);

                // Secondary knot (interacting companion)
                float3 knot = starPos - asymOffset * 2.0;
                float knotDist = length(knot);
                blob += exp(-knotDist * knotDist * spread * 3.0) * 0.4;

                col = starColor(temp * 0.7 + 0.15);
                obj = blob;
            }
            else
            {
                // ---- Faint elongated smudge (distant unresolved galaxy) ----
                float elongation = 1.5 + sizeHash * 3.0;
                float spread = 12.0 + sizeHash * 16.0;
                obj = exp(-(along * along * spread / elongation
                          + perp * perp * spread * elongation));

                // Slight central brightening
                obj += exp(-dist * dist * spread * 3.0) * 0.3;

                col = starColor(temp * 0.4 + 0.3);
            }

            // Twinkle only for foreground stars - galaxies are steady
            float twinkle = (typeHash < 0.15)
                ? sin(time * _TwinkleSpeed + h * 80.0) * 0.25 + 0.75
                : 1.0;

            // Wide brightness range - most objects are faint
            float brightness = 0.15 + h * h * 3.0;

            result += obj * col * brightness * twinkle * _StarBrightness;
        }

        return result;
    }

    // ================================================================
    // GALACTIC PLANE
    // Bright milky band with noise-modulated edges
    // ================================================================

    half3 computeGalacticPlane(float3 dir, float time)
    {
        float3 galNorm = normalize(_GalacticNormal.xyz);
        float dist = abs(dot(dir, galNorm));

        // Noise-modulated width
        float edgeNoise = valueNoise(dir * _GalacticNoiseScale + time * _DriftSpeed * 0.5);
        float width = _GalacticWidth * (1.0 + (edgeNoise - 0.5) * _GalacticNoiseStrength);

        // Gaussian band
        float band = exp(-dist * dist / (2.0 * width * width));
        // Far off the plane the band is under a millionth of its brightness: nothing a screen can show.
        if (band < 1e-6) return half3(0.0, 0.0, 0.0);

        // Internal particulate structure
        float detail = fbm3(dir * 10.0 + time * _DriftSpeed * 0.2);
        band *= (0.6 + 0.4 * detail);

        // Brighter core strip within the band
        float coreStrip = exp(-dist * dist / (2.0 * (width * 0.3) * (width * 0.3)));
        half3 bandColor = lerp(_GalacticColor.rgb, _GalacticEmission.rgb, coreStrip);

        return band * bandColor * _GalacticBrightness;
    }

    // ================================================================
    // NEBULAE
    // Domain-warped clouds with large-scale directional variation
    // Each direction in the sky has unique character
    // ================================================================

    half3 computeNebulae(float3 dir, float time)
    {
        float3 p = dir * _NebulaScale;
        float drift = time * _DriftSpeed;

        // Large-scale directional mask - breaks uniform tiling,
        // creates nebula-rich regions and vast dark voids
        float regionNoise = valueNoise(dir * 1.3 + float3(42.0, 17.0, 91.0));
        float regionMask = smoothstep(0.3, 0.7, regionNoise);
        // In a void everything below is multiplied by exactly 0: skip its fifteen noise reads.
        if (regionMask <= 0.0) return half3(0.0, 0.0, 0.0);

        // Domain warping - organic flowing shapes instead of blobby camo
        float3 warp = float3(
            valueNoise(p * 1.5 + float3(drift * 0.2, 0, 0)),
            valueNoise(p * 1.5 + float3(5.2, 1.3 + drift * 0.15, 0)),
            valueNoise(p * 1.5 + float3(2.1, 0, 7.8))
        );
        float3 wp = p + (warp - 0.5) * 1.4;

        // Three warped noise fields at different scales & offsets
        float n1 = fbm4(wp * 2.0 + float3(drift, 0, 0));
        float n2 = fbm4(wp * 2.5 + float3(5.2, 1.3 + drift * 0.7, 9.1));
        float n3 = fbm4(wp * 3.0 + float3(3.7, 8.4, 2.6 + drift * 1.3));

        // Wide smoothstep + square curve: dense bright cores with long
        // wispy tails that gradually fade into darkness (no hard edges)
        float c1 = smoothstep(0.28, 0.88, n1);
        c1 *= c1;
        float c2 = smoothstep(0.30, 0.90, n2);
        c2 *= c2;
        float c3 = smoothstep(0.29, 0.89, n3);
        c3 *= c3;

        // Brightness variation within each cloud - creates illusion of
        // variable depth: bright hot-spots read as closer/denser,
        // dim regions recede into the background
        float depth1 = valueNoise(wp * 4.5 + float3(11.3, 0, drift * 0.3));
        float depth2 = valueNoise(wp * 5.0 + float3(0, 13.7, drift * 0.25));
        float depth3 = valueNoise(wp * 5.5 + float3(0, drift * 0.2, 15.1));
        c1 *= 0.3 + depth1 * 1.0;
        c2 *= 0.3 + depth2 * 1.0;
        c3 *= 0.3 + depth3 * 1.0;

        half3 color = c1 * _NebulaColor1.rgb
                    + c2 * _NebulaColor2.rgb
                    + c3 * _NebulaColor3.rgb;

        // Apply large-scale modulation - some sky regions are rich, others void
        color *= regionMask;

        return color * _NebulaStrength;
    }

    // ================================================================
    // DUST LANES
    // Dark filaments that occlude light, concentrated near galactic plane
    // ================================================================

    float computeDust(float3 dir, float time)
    {
        float3 galNorm = normalize(_GalacticNormal.xyz);

        // Dust concentrates near galactic plane. Off the band the mask is exactly 0 and the occlusion below is
        // exactly 1, so skip the fbm (exact; about 88 % of the sky).
        float galDist = abs(dot(dir, galNorm));
        float galMask = 1.0 - smoothstep(0.0, _GalacticWidth * 2.5, galDist);
        if (galMask <= 0.0) return 1.0;

        float3 p = dir * _DustScale;
        float drift = time * _DriftSpeed * 0.3;

        float dust = fbm3(p * 1.8 + float3(0, drift, 0));
        dust = smoothstep(0.3, 0.7, dust);

        float occlusion = 1.0 - dust * _DustStrength * galMask;
        return max(occlusion, 0.25);
    }

    // ================================================================
    // GALACTIC CORE
    // Brightness enhancement graded into the galactic plane
    // ================================================================

    half3 computeCore(float3 dir)
    {
        float3 coreDir = normalize(_CoreDirection.xyz);
        float3 galNorm = normalize(_GalacticNormal.xyz);
        float coreDot = dot(dir, coreDir);

        // Core only exists on the galactic plane - not a standalone circle
        float galDist = abs(dot(dir, galNorm));
        float onPlane = exp(-galDist * galDist / (2.0 * _GalacticWidth * _GalacticWidth));

        // Tight inner brightening
        float inner = smoothstep(1.0 - _CoreSize, 1.0, coreDot);
        inner *= inner * onPlane;

        // Broader glow, also constrained to the plane
        float halo = smoothstep(1.0 - _CoreHaloSize, 1.0, coreDot);
        halo *= onPlane;
        // Exact early-out: outside both caps every term below is 0 * finite (about 85 % of the sky).
        if (inner <= 0.0 && halo <= 0.0) return half3(0.0, 0.0, 0.0);

        // Particulate structure in the halo
        float rayNoise = valueNoise(dir * 8.0 + coreDir * 3.0);
        halo *= (0.6 + 0.4 * rayNoise);

        half3 color = inner * _CoreColor.rgb * _CoreBrightness
                    + halo * _CoreHaloColor.rgb * (_CoreBrightness * 0.25);

        return color;
    }

    // ================================================================
    // ANDROMEDA GALAXY - computed inline
    // Inclined elliptical disk with spiral arms and dust lane.
    // ================================================================

    half3 computeAndromeda(float3 dir)
    {
        float3 androDir = normalize(_AndromedaDirection.xyz);
        float3 up = normalize(cross(androDir, float3(0.13, 1.0, 0.24)));
        float3 right = normalize(cross(up, androDir));

        float u = dot(dir, right);
        float v = dot(dir, up);
        float w = dot(dir, androDir);

        // Only compute for pixels roughly facing Andromeda
        float facing = saturate((w - 0.7) * 5.0);
        if (facing < 0.001) return 0;

        // Inclined elliptical disk (~77 deg tilt)
        float eu = u;
        float ev = v * 3.2;
        float r2 = eu * eu + ev * ev;
        float size2 = _AndromedaSize * _AndromedaSize;

        // Outer disk with smooth falloff
        float disk = exp(-r2 / (size2 * 0.25));

        // Bright compact nucleus
        float nucleus = exp(-r2 / (size2 * 0.008));

        // Spiral arms via log-spiral coordinates
        float r = sqrt(r2);
        float spiralPhase = atan2(ev, eu) * 2.0 + r * 15.0 / _AndromedaSize;
        float spiral = valueNoise(float3(
            sin(spiralPhase),
            cos(spiralPhase),
            r * 10.0 / _AndromedaSize + 3.7
        ));
        disk *= (0.4 + spiral * 0.6);

        // Dust lane across the minor axis
        float dustLane = 1.0 - 0.35 * exp(-ev * ev / (size2 * 0.003));
        disk *= dustLane;

        half3 color = disk * _AndromedaDiskColor.rgb
                    + nucleus * _AndromedaNucleusColor.rgb;

        return color * _AndromedaBrightness * facing;
    }

    // ================================================================
    // CELLULAR OVERLAY
    // Voronoi cell pattern projected onto the sky sphere - echoes the
    // membrane's faceted geometric language at low opacity.
    // Uses 3D Voronoi so the pattern is seamless on the sphere.
    // ================================================================

    half3 computeCellOverlay(float3 dir, float time)
    {
        half strength = _CellOverlayStrength * saturate(1.0 - _SkyCellOverlaySuppress);
        if (strength < 0.001) return 0;

        float3 p = dir * _CellOverlayScale;
        float3 drift = float3(time * _DriftSpeed * 0.3, 0, time * _DriftSpeed * 0.2);
        p += drift;

        float3 i = floor(p);
        float3 f = frac(p);

        float minDist1 = 10.0;
        float minDist2 = 10.0;

        // 3D Voronoi - find two nearest cell centers
        for (int x = -1; x <= 1; x++)
        for (int y = -1; y <= 1; y++)
        for (int z = -1; z <= 1; z++)
        {
            float3 neighbor = float3(x, y, z);
            float3 cellCenter = hash33(i + neighbor);
            float3 diff = neighbor + cellCenter - f;
            float d = dot(diff, diff);

            if (d < minDist1)
            {
                minDist2 = minDist1;
                minDist1 = d;
            }
            else if (d < minDist2)
            {
                minDist2 = d;
            }
        }

        minDist1 = sqrt(minDist1);
        minDist2 = sqrt(minDist2);

        // Edge detection: where two cells are nearly equidistant
        float edge = 1.0 - smoothstep(0.0, 1.0 / _CellEdgeSharpness, minDist2 - minDist1);

        // Subtle interior gradient for depth
        float interior = smoothstep(0.0, 0.5, minDist1) * 0.15;

        float pattern = edge + interior;
        return pattern * _CellOverlayColor.rgb * strength;
    }

    // ================================================================
    // MEMBRANE ATMOSPHERE BRIDGE
    // A directional atmospheric haze that uses the membrane's palette
    // to create visual continuity between the geometric cell boundary
    // and the photorealistic deep space.
    // ================================================================

    half3 computeAtmosphereBridge(float3 dir)
    {
        if (_AtmosphereStrength < 0.001) return 0;

        // Hemisphere bias - thicker atmosphere in one direction
        // (typically below the galactic plane, toward where the membrane sits)
        float heightFactor = dot(dir, float3(0, 1, 0));
        float biasedHeight = heightFactor - _AtmosphereHeight;

        // Exponential falloff from the bias direction
        float atmo = exp(-abs(biasedHeight) * _AtmosphereFalloff);

        // Add noise so it feels organic, not a clean gradient
        float noiseVal = valueNoise(dir * 3.0 + float3(17.3, 0, 41.7));
        atmo *= (0.7 + 0.3 * noiseVal);

        return _AtmosphereColor.rgb * atmo * _AtmosphereStrength;
    }

    // ================================================================
    // AMBIENT ATMOSPHERE
    // Subtle living glow - the "translucent medium" feel
    // ================================================================

    half3 computeAmbient(float3 dir, float time)
    {
        half3 base = _DeepColor.rgb;

        // Gentle animated ambient variation
        float ambientNoise = valueNoise(dir * 2.5 + time * _DriftSpeed * 1.5);
        half3 ambient = _AmbientColor.rgb * _AmbientStrength * (0.5 + ambientNoise * 0.5);

        // Slightly brighter near galactic plane
        float3 galNorm = normalize(_GalacticNormal.xyz);
        float galDist = abs(dot(dir, galNorm));
        float galGlow = (1.0 - galDist) * 0.04;

        return base + ambient + galGlow * _AmbientColor.rgb;
    }

    // ================================================================
    // CURTAINS
    // Light hung in folds round the sky: a hem that wavers, a sharp lower edge, and rays that climb and fade from it.
    // Two of them, one behind the other, so the folds pass across each other as they drift.
    // ================================================================

    half3 computeCurtains(float3 dir, float time)
    {
        if (_CurtainStrength < 0.001) return half3(0.0, 0.0, 0.0);
        float wide = max(length(float3(dir.x, 0.0, dir.z)), 1e-4);
        half3 color = half3(0.0, 0.0, 0.0);
        for (float k = 0.0; k < 2.0; k += 1.0)
        {
            float3 ring = float3(dir.x / wide, 4.7 + 9.1 * k, dir.z / wide);
            float hem = _CurtainHeight + 0.16 * k + 0.55 * (valueNoise(ring * 1.7 + time * _DriftSpeed * 0.4) - 0.5)
                      + 0.10 * (valueNoise(ring * _CurtainScale * 2.0) - 0.5);
            float above = dir.y - hem;
            if (above <= 0.0) continue;
            // Where the cloth turns edge on it is bright, where it faces us it is thin
            float fold = valueNoise(ring * _CurtainScale + time * _DriftSpeed);
            fold = 0.12 + 1.5 * fold * fold;
            float ray = valueNoise(ring * _CurtainScale * 9.0 + float3(0.0, 0.0, time * _DriftSpeed * 2.0));
            float tall = 0.16 + 0.42 * valueNoise(ring * _CurtainScale * 1.6 + 31.0);
            float light = smoothstep(0.0, 0.035, above) * exp(-above / tall) * fold * (0.45 + 0.9 * ray * ray);
            half3 hue = lerp(_NebulaColor2.rgb, _NebulaColor3.rgb, saturate(above / tall * 0.55));
            color += hue * light * (1.0 - 0.45 * k);
        }
        return color * _CurtainStrength;
    }

    // ================================================================
    // SISTER CELLS
    // Other cells, far off in the same sea: balls with a wall you see through, veins on the near side and the far, and a
    // nucleus alight inside. rgb is their light, a is how much of the sky behind still shows.
    // ================================================================

    half4 computeSisters(float3 dir)
    {
        if (_SisterStrength < 0.001) return half4(0.0, 0.0, 0.0, 1.0);
        half3 light = half3(0.0, 0.0, 0.0);
        float show = 1.0;
        float3 lamp = normalize(_CoreDirection.xyz);
        for (float k = 0.0; k < 8.0; k += 1.0)
        {
            if (k >= _SisterCount) break;
            float3 at = k < 0.5 ? _SisterDirection.xyz : hash33(float3(k * 3.1 + 1.0, _SisterSeed + 2.0, k * 1.7 + 5.0)) - 0.5;
            at = normalize(at);
            float along = dot(dir, at);
            if (along <= 0.0) continue;
            float size = _SisterSize * (k < 0.5 ? 1.0 : 0.22 + 0.55 * hash31(float3(k * 5.3 + 2.0, 7.0, _SisterSeed + 3.0)));
            float3 off = (dir - at * along) / size;
            float r2 = dot(off, off);
            // A breath of light round the wall, gone within half a radius
            float glow = exp(-max(sqrt(r2) - 1.0, 0.0) * 9.0) * 0.07 * smoothstep(0.0, 0.35, along);
            if (r2 >= 1.0)
            {
                light += _CellOverlayColor.rgb * glow * _SisterStrength * show;
                continue;
            }
            float z = sqrt(1.0 - r2);
            float3 front = off - at * z;
            float3 back = off + at * z;
            float rim = 1.0 - z;
            rim *= rim;
            float sunlit = 0.25 + 0.75 * saturate(dot(front, lamp) * 0.5 + 0.5);
            float veinNear = 1.0 - smoothstep(0.0, 0.038, abs(valueNoise(front * _SisterVeins + k * 7.0) - 0.5));
            float veinFar = 1.0 - smoothstep(0.0, 0.038, abs(valueNoise(back * _SisterVeins + k * 7.0) - 0.5));
            half3 body = _CellOverlayColor.rgb * (0.05 + 1.05 * rim) * sunlit
                       + _NebulaColor3.rgb * (0.50 * veinNear * sunlit + 0.16 * veinFar);
            // The nucleus is a ball too: bright on the side the light comes from
            float3 seat = off - cross(at, lamp) * 0.16;
            float n2 = dot(seat, seat) / 0.07;
            float bulge = sqrt(saturate(1.0 - n2));
            float facing = saturate(dot(seat / 0.265 - at * bulge, lamp) * 0.6 + 0.4);
            body += _CoreHaloColor.rgb * ((n2 < 1.0 ? 1.0 : 0.0) * (0.03 + 0.50 * facing * facing + 0.10 * (1.0 - bulge)) + 0.05 * exp(-n2 * 0.6));
            float edge = 1.0 - smoothstep(0.97, 1.0, r2);
            light += body * edge * _SisterStrength * show;
            show *= 1.0 - edge * (0.62 + 0.30 * rim);
        }
        return half4(light, show);
    }

    // ================================================================
    // SHAFTS OF LIGHT
    // Beams that fan from one place in the sky and lose themselves on the way, as light does coming down through water.
    // ================================================================

    half3 computeShafts(float3 dir, float time)
    {
        if (_ShaftStrength < 0.001) return half3(0.0, 0.0, 0.0);
        float3 source = normalize(_ShaftDirection.xyz);
        float along = dot(dir, source);
        float3 side = dir - source * along;
        float reached = length(side);
        side = side / max(reached, 1e-4);
        float drift = time * _DriftSpeed;
        float wide = valueNoise(side * _ShaftScale + drift * 0.6);
        float fine = valueNoise(side * _ShaftScale * 2.7 + float3(9.0, drift, 4.0));
        float beam = smoothstep(0.38, 0.95, wide * 0.65 + fine * 0.45);
        // At the source every beam runs together into one soft light
        beam = lerp(0.55, beam, smoothstep(0.02, 0.35, reached));
        float reach = exp((along - 1.0) * _ShaftFalloff);
        float mouth = exp((along - 1.0) * 26.0);
        return (_NebulaColor2.rgb * beam * reach + _GalacticEmission.rgb * mouth * 0.35) * _ShaftStrength;
    }

    // ================================================================
    // CURRENTS
    // The lines a chart draws where water runs level: one fine line for each step of a slow swell, close where it is
    // steep and wide where it is calm. As thin at the horizon as overhead, whatever the screen.
    // ================================================================

    float currentLevel(float3 dir, float drift)
    {
        float3 p = dir * _CurrentScale;
        float3 bend = float3(valueNoise(p * 1.3 + float3(3.1, drift, 0.0)), valueNoise(p * 1.3 + float3(0.0, 8.7, drift)),
                             valueNoise(p * 1.3 + float3(drift, 0.0, 5.9)));
        return valueNoise(p + (bend - 0.5) * 1.8 + 13.0) * _CurrentLines;
    }

    half3 computeCurrents(float3 dir, float time)
    {
        if (_CurrentStrength < 0.001) return half3(0.0, 0.0, 0.0);
        float drift = time * _DriftSpeed * 0.25;
        // How fast the level climbs, measured a hair to either side: it turns a height into a distance across the sky
        float3 u = normalize(cross(dir, abs(dir.y) < 0.9 ? float3(0.0, 1.0, 0.0) : float3(1.0, 0.0, 0.0)));
        float level = currentLevel(dir, drift);
        float eastward = currentLevel(dir + u * 0.004, drift) - level;
        float northward = currentLevel(dir + cross(dir, u) * 0.004, drift) - level;
        float steep = sqrt(eastward * eastward + northward * northward) * 250.0;
        float away = abs(frac(level) - 0.5) / max(steep, 1e-3);
        float ink = 1.0 - smoothstep(_CurrentWidth, _CurrentWidth * 2.2, away);
        // Every fourth line is drawn heavier, and calm water is left blank
        float heavy = frac(floor(level) * 0.25) < 0.1 ? 1.0 : 0.45;
        ink *= heavy * smoothstep(0.3, 5.0, steep);
        half3 hue = lerp(_CellOverlayColor.rgb, _NebulaColor2.rgb, saturate(level / _CurrentLines));
        return hue * ink * _CurrentStrength;
    }

    // ================================================================
    // FAR HILLS
    // Four ranges of hills one behind another along a level horizon, each with light along its crest, and still water under
    // them that holds them upside down when it is wanted. rgb is their light, a is how much of the sky behind still shows.
    // ================================================================

    float crestLine(float3 p)
    {
        float a = 1.0 - abs(2.0 * valueNoise(p) - 1.0);
        float b = 1.0 - abs(2.0 * valueNoise(p * 2.1 + 31.0) - 1.0);
        float c = 1.0 - abs(2.0 * valueNoise(p * 4.7 + 57.0) - 1.0);
        return a * 0.6 + b * 0.28 + c * 0.12;
    }

    half4 computeRidges(float3 dir)
    {
        if (_RidgeStrength < 0.001) return half4(0.0, 0.0, 0.0, 1.0);
        float up = dir.y - _RidgeHeight;
        // No crest is higher than this, so most of the sky stops here
        if (up > _RidgeRise * 1.7) return half4(0.0, 0.0, 0.0, 1.0);
        float water = up < 0.0 && _RidgeMirror > 0.001 ? 1.0 : 0.0;
        if (water > 0.5) up = -up + (valueNoise(dir * float3(9.0, 130.0, 9.0)) - 0.5) * 0.10 * _RidgeRise;
        float3 around = float3(dir.x, 0.0, dir.z) / max(length(float3(dir.x, 0.0, dir.z)), 1e-4) * _RidgeScale;
        half3 light = half3(0.0, 0.0, 0.0);
        float show = 1.0;
        // The nearest range first
        for (float k = 0.0; k < 4.0; k += 1.0)
        {
            float away = k / 3.0;
            float crest = _RidgeRise * (0.05 + 0.62 * away + (1.0 - 0.35 * away) * crestLine(around * (1.0 + 0.45 * k) + k * 17.0)) - _RidgeRise * 0.25 * (1.0 - away);
            float below = crest - up;
            float cover = smoothstep(-0.0012, 0.0012, below);
            float rim = exp(-max(below, 0.0) / (0.05 * _RidgeRise));
            half3 body = _CellOverlayColor.rgb * (0.02 + 0.16 * away * away + rim * (0.16 + 0.34 * away)) * exp(-max(below, 0.0) * 5.0);
            light += body * cover * show;
            show *= 1.0 - cover;
        }
        if (water > 0.5)
        {
            // The water holds them fainter, and more so the nearer it is
            float hold = _RidgeMirror * exp(-up * 2.5);
            light *= hold;
            show = lerp(0.45, show, _RidgeMirror);
        }
        return half4(light * _RidgeStrength, lerp(1.0, show, saturate(_RidgeStrength)));
    }

    // ================================================================
    // RINGS OF LIGHT
    // One ring round a place in the sky, as ice puts round a moon, or many inside one another, as on a pond.
    // ================================================================

    half3 computeHalos(float3 dir)
    {
        if (_HaloStrength < 0.001) return half3(0.0, 0.0, 0.0);
        float from = acos(max(-1.0, min(1.0, dot(dir, normalize(_HaloDirection.xyz)))));
        if (from > _HaloSize + _HaloWidth * 30.0) return half3(0.0, 0.0, 0.0);
        float gap = _HaloSize / _HaloCount;
        float ring = max(1.0, min(_HaloCount, floor(from / gap + 0.5)));
        float away = abs(from - ring * gap);
        float ink = 1.0 - smoothstep(_HaloWidth, _HaloWidth * 2.4, away) + 0.22 * exp(-away / (_HaloWidth * 6.0));
        float outward = (ring - 1.0) / max(_HaloCount - 1.0, 1.0);
        ink *= (0.45 + 0.75 * valueNoise(dir * 5.0 + ring * 7.0)) * (1.25 - 0.75 * outward);
        return lerp(_CoreHaloColor.rgb, _CellOverlayColor.rgb, saturate(outward * 1.4 - 0.4)) * ink * _HaloStrength;
    }

    // ================================================================
    // TREE TRUNKS
    // Four rows of trunks standing round the cell one behind another, drawing together overhead as trunks do when you look up.
    // rgb is their light, a is how much of the sky behind still shows.
    // ================================================================

    half4 computeTrunks(float3 dir)
    {
        if (_TrunkStrength < 0.001) return half4(0.0, 0.0, 0.0, 1.0);
        float level = length(float3(dir.x, 0.0, dir.z));
        if (level < 0.10) return half4(0.0, 0.0, 0.0, 1.0);
        float around = atan2(dir.z, dir.x) / 6.2831853 + 0.5;
        float open = smoothstep(0.10, 0.45, level);
        float roots = 1.0 + 0.7 * smoothstep(0.15, 0.75, -dir.y);
        half3 light = half3(0.0, 0.0, 0.0);
        float show = 1.0;
        // The nearest row first
        for (float k = 0.0; k < 4.0; k += 1.0)
        {
            float away = k / 3.0;
            float many = floor(_TrunkCount * (1.0 + 0.7 * k) + 0.5);
            float p = around * many + (valueNoise(dir * float3(1.5, 4.0, 1.5) + k * 11.0) - 0.5) * min(0.30, many * 0.013);
            float id = floor(p);
            float tree = id - many * floor(id / many);
            float grown = hash31(float3(tree + 0.5, k * 3.0 + _TrunkSeed, 5.0));
            float thick = _TrunkWidth * (0.10 + 0.16 * hash31(float3(tree + 0.5, k * 3.0 + _TrunkSeed, 9.0))) * roots;
            float off = p - id - 0.5 - (hash31(float3(tree + 0.5, k * 3.0 + _TrunkSeed, 13.0)) - 0.5) * 0.36;
            float soft = 0.0003 * many / level;
            float cover = (1.0 - smoothstep(thick - soft, thick + soft, abs(off))) * open;
            if (grown < 0.22) cover = 0.0;
            float side = max(thick - off, 0.0) / thick;
            float bark = valueNoise(float3(tree * 7.0 + off / thick * 3.0, dir.y / level * 9.0, k * 5.0));
            half3 body = _CellOverlayColor.rgb * (0.015 + 0.07 * away * away + exp(-side * 5.0) * (0.12 + 0.30 * away) + 0.05 * bark * bark);
            light += body * cover * show;
            show *= 1.0 - cover;
        }
        return half4(light * _TrunkStrength, lerp(1.0, show, saturate(_TrunkStrength)));
    }

    // ================================================================
    // ROCK WITH OPENINGS
    // The whole sky is the inside of a cave but for one mouth, or several, that the sky shows through.
    // rgb is the rock's light, a is how much of the sky behind still shows.
    // ================================================================

    half4 computeRock(float3 dir)
    {
        if (_RockStrength < 0.001) return half4(0.0, 0.0, 0.0, 1.0);
        float deep = 10.0;
        for (float k = 0.0; k < 7.0; k += 1.0)
        {
            if (k >= _RockCount) break;
            float3 at = k < 0.5 ? _RockDirection.xyz : hash33(float3(k * 2.3 + 1.0, _RockSeed + 4.0, k * 1.9 + 3.0)) - 0.5;
            float size = _RockOpen * (k < 0.5 ? 1.0 : 0.35 + 0.55 * hash31(float3(k * 4.1 + 2.0, 6.0, _RockSeed + 1.0)));
            deep = min(deep, acos(max(-1.0, min(1.0, dot(dir, normalize(at))))) - size);
        }
        // The broken edge
        deep += ((valueNoise(dir * 3.2 + _RockSeed) - 0.5) * 0.9 + (valueNoise(dir * 8.0 + 9.0) - 0.5) * 0.36 + (valueNoise(dir * 23.0 + 5.0) - 0.5) * 0.10) * min(_RockOpen, 0.6);
        float cover = smoothstep(0.0, 0.006, deep);
        if (cover < 0.001) return half4(0.0, 0.0, 0.0, 1.0);
        // Beds of rock, lit from the opening and dark away from it
        float bed = 1.0 - abs(2.0 * valueNoise(dir * float3(5.0, 19.0, 5.0) + (valueNoise(dir * 4.0) - 0.5) * 5.0) - 1.0);
        float near = exp(-max(deep, 0.0) * 3.2);
        half3 body = _CellOverlayColor.rgb * (0.012 + 0.03 * bed * bed + near * (0.03 + 0.26 * bed * bed * bed) + 0.55 * exp(-max(deep, 0.0) * 45.0));
        return half4(body * cover * _RockStrength, 1.0 - cover * saturate(_RockStrength));
    }

    // ================================================================
    // ROOFTOPS
    // Three streets of houses one behind another right round, gabled or flat, with chimneys and some of the windows lit.
    // rgb is their light, a is how much of the sky behind still shows.
    // ================================================================

    half4 computeTown(float3 dir)
    {
        if (_TownStrength < 0.001) return half4(0.0, 0.0, 0.0, 1.0);
        float level = max(length(float3(dir.x, 0.0, dir.z)), 0.02);
        float slope = dir.y / level - _TownHeight;
        // No roof is higher than this, so most of the sky stops here
        if (slope > _TownRise * 1.4 + 6.0 / _TownCount) return half4(0.0, 0.0, 0.0, 1.0);
        float around = atan2(dir.z, dir.x) / 6.2831853 + 0.5;
        half3 light = half3(0.0, 0.0, 0.0);
        float show = 1.0;
        // The nearest street first
        for (float k = 0.0; k < 3.0; k += 1.0)
        {
            float away = k / 2.0;
            float many = floor(_TownCount * (1.0 + 0.6 * k) + 0.5);
            float lot = 6.2831853 / many;
            float p = around * many;
            float id = floor(p);
            float x = p - id - 0.5;
            float house = id - many * floor(id / many) + 0.5;
            float row = k * 3.0 + _TownSeed;
            float tall = hash31(float3(house, row, 5.0));
            float broad = 0.43 + 0.07 * hash31(float3(house, row, 9.0));
            float kind = hash31(float3(house, row, 13.0));
            float wall = _TownRise * (0.25 + 0.75 * tall) * (0.65 + 0.70 * away);
            float roof = _TownRoof * lot * (kind < 0.2 ? 0.0 : 0.45 + 0.35 * kind);
            float top = wall + roof * max(1.0 - abs(x) / broad, 0.0);
            float softX = 0.0004 * many / level;
            float softY = 0.0008;
            float cover = (1.0 - smoothstep(broad - softX, broad + softX, abs(x))) * (1.0 - smoothstep(top - softY, top + softY, slope));
            float stack = abs(x - (kind - 0.5) * 0.7);
            float pot = wall + (roof + 0.10 * lot) * min(_TownRoof, 1.0);
            cover = max(cover, (1.0 - smoothstep(0.05 - softX, 0.05 + softX, stack)) * (1.0 - smoothstep(pot - softY, pot + softY, slope)) * (_TownRoof > 0.01 ? 1.0 : 0.0));
            // Windows, in floors counted down from the eaves
            float across = floor(2.0 + 2.99 * hash31(float3(house, row, 17.0)));
            float u = (x / broad * 0.5 + 0.5) * across;
            float v = (wall - slope) / (2.0 * broad * lot / across * 1.25);
            float lamp = hash31(float3(house + 31.0 * floor(u), row, floor(v) + 21.0));
            float softU = softX * across;
            float pane = (1.0 - smoothstep(0.22 - softU, 0.22 + softU, abs(u - floor(u) - 0.5))) * (1.0 - smoothstep(0.26 - softU, 0.26 + softU, abs(v - floor(v) - 0.5)));
            float glow = v > 0.0 && lamp < _TownLit ? pane * (0.35 + 0.65 * lamp / _TownLit) * smoothstep(-2.0 * _TownRise - 0.02, -0.4 * _TownRise, slope) * (1.0 - 0.45 * away) : 0.0;
            float rim = exp(-max(top - slope, 0.0) / (0.05 * lot));
            float fall = exp(min(slope, 0.0) * 2.5);
            half3 body = _CellOverlayColor.rgb * (0.02 + 0.10 * away * away + rim * (0.16 + 0.26 * away)) * fall + _CoreColor.rgb * glow * 0.17;
            light += body * cover * show;
            show *= 1.0 - cover;
        }
        return half4(light * _TownStrength, lerp(1.0, show, saturate(_TownStrength)));
    }

    // ================================================================
    // A TENT ROOF
    // Striped canvas from a hub to a scalloped hem, the sky going on beyond the hem.
    // rgb is its light, a is how much of the sky behind still shows.
    // ================================================================

    half4 computeCanvas(float3 dir)
    {
        if (_CanvasStrength < 0.001) return half4(0.0, 0.0, 0.0, 1.0);
        float3 hub = normalize(_CanvasDirection.xyz);
        float far = acos(max(-1.0, min(1.0, dot(dir, hub))));
        if (far > _CanvasReach + 0.06) return half4(0.0, 0.0, 0.0, 1.0);
        float3 side = normalize(cross(hub, abs(hub.y) < 0.9 ? float3(0.0, 1.0, 0.0) : float3(1.0, 0.0, 0.0)));
        float3 other = cross(hub, side);
        float many = 2.0 * floor(_CanvasCount * 0.5 + 0.5);
        float p = (atan2(dot(dir, other), dot(dir, side)) / 6.2831853 + 0.5) * many;
        float id = floor(p);
        float f = p - id;
        float pale = id - 2.0 * floor(id * 0.5);
        float swell = 4.0 * f * (1.0 - f);
        float hem = _CanvasReach - 0.05 + 0.10 * sqrt(max(swell, 0.0)) * 0.5;
        float cover = 1.0 - smoothstep(hem - 0.002, hem + 0.002, far);
        float seam = exp(-min(f, 1.0 - f) * 6.2831853 / many * sin(min(far, 1.5707)) * 160.0);
        float border = exp(-abs(far - _CanvasReach + 0.15) * 220.0) + exp(-max(hem - far, 0.0) * 220.0);
        float lit = 0.30 + 0.70 * exp(-far * 1.4);
        float cloth = (0.03 + 0.20 * pale) * (0.55 + 0.45 * swell) * lit + (0.16 * seam + 0.30 * border) * lit;
        cloth *= smoothstep(0.02, 0.05, far);
        return half4(_CellOverlayColor.rgb * cloth * cover * _CanvasStrength, 1.0 - cover * saturate(_CanvasStrength));
    }

    // ================================================================
    // STAGE CURTAINS
    // Two heavy drapes tied back from one opening, a fringed pelmet over it, and the sky on the stage between them.
    // rgb is their light, a is how much of the sky behind still shows.
    // ================================================================

    half4 computeDrapes(float3 dir)
    {
        if (_DrapeStrength < 0.001) return half4(0.0, 0.0, 0.0, 1.0);
        float3 way = float3(_DrapeDirection.x, 0.0, _DrapeDirection.z) / max(length(float3(_DrapeDirection.x, 0.0, _DrapeDirection.z)), 1e-4);
        float level = max(length(float3(dir.x, 0.0, dir.z)), 0.02);
        float aside = atan2(dir.z * way.x - dir.x * way.z, dir.x * way.x + dir.z * way.z);
        float slope = dir.y / level;
        float gap = _DrapeOpen * (slope > -0.25 ? 1.0 - 0.80 * smoothstep(-0.25, 0.95, slope) : 1.0 - 0.22 * smoothstep(0.25, 0.6, -slope));
        float inside = abs(aside) - gap;
        float cover = smoothstep(-0.002, 0.002, inside);
        float q = (abs(aside) - gap * 0.7 * exp(-max(inside, 0.0) * 1.3)) * _DrapeCount + (valueNoise(dir * 2.2 + 7.0) - 0.5) * 1.6;
        float fold = 0.5 + 0.5 * sin(q * 6.2831853);
        float cloth = 0.02 + 0.24 * fold * fold * fold + 0.45 * exp(-max(inside, 0.0) * 90.0);
        // The tie that holds each one back
        cloth += 0.45 * exp(-abs(slope + 0.25 + 0.5 * max(inside, 0.0)) * 70.0) * (1.0 - smoothstep(0.22, 0.30, inside));
        cloth *= 0.25 + 0.75 * exp(-max(inside, 0.0) * 1.1);
        float hem = 0.66 - 0.05 * abs(sin(aside * 9.0));
        float over = smoothstep(hem - 0.002, hem + 0.002, slope);
        float swag = 0.5 + 0.5 * sin(aside * 90.0);
        float pelmet = (0.03 + 0.10 * swag * swag + 0.45 * exp(-max(slope - hem, 0.0) * 60.0)) * exp(-max(slope - hem, 0.0) * 1.2) * (0.30 + 0.70 * exp(-abs(aside) * 0.8));
        cloth = lerp(cloth, pelmet, over);
        cover = max(cover, over);
        // The boards of the stage
        float boards = smoothstep(0.90, 0.904, -slope);
        cloth = lerp(cloth, 0.010 + 0.14 * exp(min(slope + 0.90, 0.0) * 40.0) * exp(-abs(aside)), boards);
        cover = max(cover, boards);
        return half4(_CellOverlayColor.rgb * cloth * cover * _DrapeStrength, 1.0 - cover * saturate(_DrapeStrength));
    }

    // ================================================================
    // THE OPEN SEA
    // Water to the skyline with a road of light on it, and, with a rise, great swells one before another.
    // rgb is its light, a is how much of the sky behind still shows.
    // ================================================================

    half4 computeSea(float3 dir)
    {
        if (_SeaStrength < 0.001) return half4(0.0, 0.0, 0.0, 1.0);
        float level = max(length(float3(dir.x, 0.0, dir.z)), 0.02);
        float u = _SeaHeight - dir.y / level;
        if (u < -0.002 - _SeaRise) return half4(0.0, 0.0, 0.0, 1.0);
        float3 flatly = float3(dir.x, 0.0, dir.z) / level;
        float3 way = float3(_SeaDirection.x, 0.0, _SeaDirection.z) / max(length(float3(_SeaDirection.x, 0.0, _SeaDirection.z)), 1e-4);
        float down = max(u, 0.0);
        float away = 1.0 / (down + 0.02);
        float3 p = flatly * (away * _SeaScale);
        float aside = (p.x * way.z - p.z * way.x) * 0.45;
        float ahead = p.x * way.x + p.z * way.z;
        // Three sizes of wave, each left out where it would be finer than the eye
        float wave = 0.0;
        for (float i = 0.0; i < 3.0; i += 1.0)
        {
            float s = i < 0.5 ? 1.0 : (i < 1.5 ? 2.7 : 6.9);
            float n = 1.0 - abs(2.0 * valueNoise(float3(aside * s, 1.0 + 4.0 * i, ahead * s)) - 1.0);
            float keep = 1.0 - smoothstep(6.0, 30.0, away * _SeaScale * s);
            wave += (i < 0.5 ? 0.55 : (i < 1.5 ? 0.30 : 0.15)) * (n * keep + 0.45 * (1.0 - keep));
        }
        float crest = wave * wave * wave * wave;
        float facing = dot(flatly, way);
        float path = exp(-(1.0 - facing) * (14.0 + 60.0 * exp(-down * 6.0)));
        float fade = exp(-down * 0.9);
        float cool = 0.012 + (0.60 * crest + 0.04 * exp(-down * 14.0)) * fade + 0.22 * exp(-down / 0.003);
        float warm = _SeaGlint * path * (smoothstep(0.42, 0.72, wave) * 0.55 + 0.05) * fade;
        float cover = smoothstep(-0.0008, 0.0008, u);
        half3 light = (_CellOverlayColor.rgb * cool + _CoreColor.rgb * warm) * cover;
        float show = 1.0 - cover;
        if (_SeaRise > 0.001)
        {
            // The furthest swell first
            for (float k = 0.0; k < 4.0; k += 1.0)
            {
                float hump = 1.0 - abs(2.0 * valueNoise(flatly * (6.5 - 1.2 * k) + 3.0 + 7.0 * k) - 1.0);
                hump = 0.75 * hump * hump + 0.25 * valueNoise(flatly * (17.0 - 3.0 * k) + 11.0 * k);
                float deep = _SeaRise * (hump * (0.55 + 0.25 * k) - 0.225 * k * k) + u;
                float over = smoothstep(-0.0008, 0.0008, deep);
                deep = max(deep, 0.0);
                float torn = 1.0 - abs(2.0 * valueNoise(float3(flatly.x * 16.0, deep * 34.0 - hump * 9.0, flatly.z * 16.0) + 5.0 * k) - 1.0);
                float spray = torn * torn * torn;
                spray *= spray;
                float foam = 0.012 + 0.03 * k * exp(-deep * 6.0) + 0.34 * exp(-deep / 0.004) + 0.26 * spray * exp(-deep * 7.0) + 0.18 * hump * exp(-deep * 26.0);
                float gold = _SeaGlint * exp(-(1.0 - facing) * 5.0) * (0.45 * exp(-deep / 0.004) + 0.22 * spray * exp(-deep * 9.0));
                light = light * (1.0 - over) + (_CellOverlayColor.rgb * foam + _CoreColor.rgb * gold) * over;
                show *= 1.0 - over;
            }
        }
        return half4(light * _SeaStrength, lerp(1.0, show, saturate(_SeaStrength)));
    }

    // ================================================================
    // ARCHES
    // Three arcades one behind another right round, in as many storeys as asked, on a floor or in still water.
    // rgb is their light, a is how much of the sky behind still shows.
    // ================================================================

    half4 computeArches(float3 dir)
    {
        if (_ArchStrength < 0.001) return half4(0.0, 0.0, 0.0, 1.0);
        float level = max(length(float3(dir.x, 0.0, dir.z)), 0.02);
        float slope = dir.y / level - _ArchHeight;
        float deep = slope < 0.0 ? 1.0 - 0.55 * _ArchMirror : 1.0;
        slope = _ArchMirror > 0.01 ? abs(slope) : slope;
        float around = atan2(dir.z, dir.x) / 6.2831853 + 0.5;
        float light = 0.0;
        float show = 1.0;
        // The nearest arcade first
        for (float k = 0.0; k < 3.0; k += 1.0)
        {
            float far = k / 2.0;
            float many = floor(_ArchCount * (1.0 + 0.6 * k) + 0.5);
            float lot = 6.2831853 / many;
            float rise = _ArchRise * (1.0 - 0.30 * far);
            float p = around * many + 0.5 * k;
            float x = (p - floor(p) - 0.5) * lot;
            float row = floor(slope / rise);
            float y = slope - row * rise;
            float wide = 0.36 * lot;
            float up = max(y - max(rise - wide - 0.16 * lot, 0.1 * rise), 0.0);
            // How far outside the opening of its arch
            float outside = sqrt(x * x + up * up) - wide;
            float wall = smoothstep(-0.0008, 0.0008, outside) * (1.0 - smoothstep(_ArchTiers * rise - 0.0008, _ArchTiers * rise + 0.0008, slope)) * (row < 0.0 ? 0.0 : 1.0);
            float rim = exp(-max(outside, 0.0) / (0.012 * lot + 0.0015));
            float band = exp(-abs(outside - 0.085 * lot) / (0.006 * lot + 0.001));
            float stone = atan2(up, x + 1e-6) * 4.7746483;
            float joint = up > 0.0 && outside < 0.085 * lot ? exp(-abs(stone - floor(stone + 0.5)) * 0.2 * wide / 0.0015) : 0.0;
            float ledge = exp(-min(y, abs(rise - y)) / 0.0035);
            float body = 0.012 + 0.07 * far * far + rim * (0.42 + 0.10 * far) + (0.20 * band + 0.14 * joint + 0.26 * ledge) * (1.0 - 0.4 * far);
            light += body * wall * show * exp(-abs(slope) * 0.8);
            show *= 1.0 - wall;
        }
        // The floor, where there is no water to see it all again in
        float ground = 1.0 - smoothstep(-0.0008, 0.0008, slope);
        float down = max(-slope, 0.0);
        light += ground * show * (0.010 + 0.30 * exp(-down * 160.0) + 0.05 * exp(-down * 5.0));
        show *= 1.0 - ground;
        return half4(_CellOverlayColor.rgb * light * deep * _ArchStrength, lerp(1.0, show * deep, saturate(_ArchStrength)));
    }

    // ================================================================
    // SHELVES
    // Cases of shelves right round and up to a top, full of books or of jars, the sky going on over them.
    // rgb is their light, a is how much of the sky behind still shows.
    // ================================================================

    half4 computeShelves(float3 dir)
    {
        if (_ShelfStrength < 0.001) return half4(0.0, 0.0, 0.0, 1.0);
        float level = max(length(float3(dir.x, 0.0, dir.z)), 0.02);
        float slope = dir.y / level;
        if (slope > _ShelfTop + 0.05) return half4(0.0, 0.0, 0.0, 1.0);
        float many = 12.0 * floor(_ShelfCount / 12.0 + 0.5);
        float lot = 6.2831853 / many;
        float p = (atan2(dir.z, dir.x) / 6.2831853 + 0.5) * many;
        float q = (_ShelfTop - slope) / _ShelfRise;
        float spot = floor(p);
        float row = floor(q);
        float x = p - spot - 0.5;
        float y = 1.0 - (q - row);
        float stall = floor(spot / 12.0);
        float softX = 0.0004 / lot / level;
        float softY = 0.0008 / _ShelfRise;
        // What stands on the shelf: a book, or a jar with its lid
        float tall = (0.52 + 0.33 * hash31(float3(spot + 0.5, row + _ShelfSeed, 3.0))) * (1.0 - 0.20 * _ShelfJars);
        float broad = 0.36 + 0.13 * hash31(float3(spot + 0.5, row + _ShelfSeed, 7.0)) - 0.05 * _ShelfJars;
        float neck = max(broad * (1.0 - _ShelfJars * (0.34 * smoothstep(tall - 0.20, tall - 0.12, y) - 0.12 * smoothstep(tall - 0.10, tall - 0.09, y))), 0.05);
        float some = hash31(float3(spot + 0.5, row + _ShelfSeed, 11.0)) < 0.90 - 0.18 * _ShelfJars ? 1.0 : 0.0;
        float thing = some * (1.0 - smoothstep(neck - softX, neck + softX, abs(x))) * (1.0 - smoothstep(tall - softY, tall + softY, y));
        float edge = exp(-max(neck - abs(x), 0.0) * lot * level / 0.0022) + exp(-max(tall - y, 0.0) * _ShelfRise / 0.0022);
        float band = exp(-abs(y - tall * (0.22 + 0.5 * hash31(float3(spot + 0.5, row + _ShelfSeed, 17.0)))) * _ShelfRise / 0.0020);
        // The wood: a board under each row and an upright at each end of a case
        float board = exp(-min(y, 1.0 - y) * _ShelfRise / 0.006);
        float post = exp(-max(min(p - 12.0 * stall, 12.0 * stall + 12.0 - p) - 0.10, 0.0) * lot * level / 0.003);
        float fall = exp(-abs(slope) * 0.9) * (0.45 + 0.55 * hash31(float3(stall + 0.5, row + _ShelfSeed, 23.0)));
        float pale = hash31(float3(spot + 0.5, row + _ShelfSeed, 29.0));
        float gilt = hash31(float3(spot + 0.5, row + _ShelfSeed, 31.0));
        float ink = thing * (0.03 + 0.26 * pale * pale + 0.28 * edge + 0.24 * band * (1.0 - _ShelfJars)) + 0.30 * max(board, post);
        float wide = x / 0.30;
        float high = (y - 0.30) / 0.22;
        float jar = gilt < 0.22 ? exp(-(wide * wide + high * high) * 1.6) * 0.26 : 0.0;
        float book = gilt < 0.14 ? 0.035 + 0.10 * band : 0.0;
        float warm = thing * lerp(book, jar, _ShelfJars);
        float cover = 1.0 - smoothstep(_ShelfTop - 0.001, _ShelfTop + 0.001, slope);
        half3 body = _CellOverlayColor.rgb * (0.006 + ink * fall) + _CoreColor.rgb * (warm * fall);
        return half4(body * cover * _ShelfStrength, 1.0 - cover * saturate(_ShelfStrength));
    }

    // ================================================================
    // CLOUDS
    // Four banks of heaped cloud one behind another, lit along their tops from one side.
    // rgb is their light, a is how much of the sky behind still shows.
    // ================================================================

    half4 computeClouds(float3 dir)
    {
        if (_CloudStrength < 0.001) return half4(0.0, 0.0, 0.0, 1.0);
        float level = max(length(float3(dir.x, 0.0, dir.z)), 0.02);
        float u = _CloudHeight - dir.y / level;
        float rise = max(_CloudRise, 0.01);
        if (u < -0.01 - 1.1 * rise) return half4(0.0, 0.0, 0.0, 1.0);
        float3 flatly = float3(dir.x, 0.0, dir.z) / level;
        float lit = exp((dot(dir, normalize(_CloudDirection.xyz)) - 1.0) * 2.2);
        half3 light = half3(0.0, 0.0, 0.0);
        float show = 1.0;
        // The nearest bank first
        for (float k = 0.0; k < 4.0; k += 1.0)
        {
            float far = 1.0 - k / 3.0;
            float size = _CloudScale * (1.0 + 0.55 * k);
            float heap = valueNoise(flatly * (size * 0.55) + 13.0 * k + 2.0);
            float puff = abs(2.0 * valueNoise(float3(flatly.x * 1.7, u * 1.1, flatly.z * 1.7) * size + 5.0 * k) - 1.0);
            float curl = abs(2.0 * valueNoise(float3(flatly.x * 4.6, u * 3.4, flatly.z * 4.6) * size + 9.0 * k) - 1.0);
            float wisp = abs(2.0 * valueNoise(float3(flatly.x * 11.0, u * 9.0, flatly.z * 11.0) * size + 3.0 * k) - 1.0);
            float deep = rise * (1.25 * smoothstep(0.25, 0.85, heap) - 0.72 * far + 0.30 * puff + 0.13 * curl + 0.05 * wisp - 0.25) + u;
            float cover = smoothstep(0.0, 0.012 + 0.02 * rise, deep);
            deep = max(deep, 0.0) / rise;
            float edge = exp(-deep * 9.0);
            float bulge = 0.35 + 0.65 * (0.55 * puff + 0.30 * curl + 0.15 * wisp);
            float cool = bulge * (0.03 + 0.10 * (1.0 - far) + 0.34 * edge * (0.35 + 0.65 * lit)) * exp(-deep * 0.5);
            float warm = _CloudGlow * lit * lit * bulge * bulge * (0.10 + 0.55 * edge);
            light += (_CellOverlayColor.rgb * cool + _CoreColor.rgb * warm) * (cover * show);
            show *= 1.0 - cover;
        }
        return half4(light * _CloudStrength, lerp(1.0, show, saturate(_CloudStrength)));
    }

    // ================================================================
    // WHEELS
    // Great toothed wheels turning before one another, or the faces of clocks.
    // rgb is their light, a is how much of the sky behind still shows.
    // ================================================================

    float wheelHand(float at, float far, float len, float wide, float fine)
    {
        float body = 1.0 - smoothstep(wide - fine, wide + fine, abs(sin(at)) * far * (1.0 + 1.5 * far / len));
        return cos(at) > 0.0 ? body * (1.0 - smoothstep(len - fine, len + fine, far)) : 0.0;
    }

    half4 computeWheels(float3 dir, float time)
    {
        if (_WheelStrength < 0.001) return half4(0.0, 0.0, 0.0, 1.0);
        float ink = 0.0;
        float warm = 0.0;
        float show = 1.0;
        // The nearest wheel first
        for (float k = 0.0; k < 9.0; k += 1.0)
        {
            if (k >= _WheelCount) break;
            float3 roll = hash33(float3(k * 2.3 + 1.0, _WheelSeed + 4.0, k * 1.9 + 3.0));
            float3 at = normalize(k < 0.5 ? _WheelDirection.xyz : roll - 0.5);
            float size = _WheelSize * (k < 0.5 ? 1.0 : 0.30 + 0.60 * hash31(float3(k * 4.1 + 2.0, 6.0, _WheelSeed + 1.0)));
            float far = acos(max(-1.0, min(1.0, dot(dir, at)))) / size;
            if (far > 1.1) continue;
            float3 side = normalize(cross(at, abs(at.y) < 0.9 ? float3(0.0, 1.0, 0.0) : float3(1.0, 0.0, 0.0)));
            float turn = atan2(dot(dir, cross(side, at)), dot(dir, side) + 1e-7);
            float fine = 0.0012 / size;
            // Each turns against the one before it, the small ones faster
            float spin = turn + time * 0.02 * (k - 2.0 * floor(k * 0.5) < 0.5 ? 1.0 : -1.0) / size;
            float t = spin / 6.2831853 * floor(14.5 + 60.0 * size);
            float saw = abs(t - floor(t) - 0.5) * 2.0;
            float rim = 0.92 + 0.08 * smoothstep(0.35, 0.65, saw) * (1.0 - _WheelFace);
            float arms = floor(4.0 + 3.99 * roll.y);
            float q = spin / 6.2831853 * arms;
            q = abs(q - floor(q) - 0.5) * 6.2831853 / arms;
            float spoke = 1.0 - smoothstep(0.045 - fine, 0.045 + fine, abs(sin(min(q, 1.5707))) * far);
            float body = 1.0 - smoothstep(rim - fine, rim + fine, far);
            float gear = max(max(smoothstep(0.74 - fine, 0.74 + fine, far), 1.0 - smoothstep(0.20 - fine, 0.20 + fine, far)), spoke) * smoothstep(0.07 - fine, 0.07 + fine, far);
            float cut = 0.40 * exp(-abs(far - rim) * size / 0.004) + 0.30 * exp(-abs(far - 0.74) * size / 0.003) + 0.26 * exp(-abs(far - 0.20) * size / 0.003)
                + 0.26 * exp(-abs(far - 0.07) * size / 0.002) + 0.12 * exp(-abs(far - 0.83) * size / 0.002);
            float gearInk = (0.035 + 0.05 * (1.0 - far) + cut) * gear;
            // A clock's face: twelve strokes, sixty dots and two hands
            float h = turn / 6.2831853 * 12.0;
            h = abs(h - floor(h) - 0.5) * 0.5235988 * far;
            float g = turn / 6.2831853 * 60.0 + 0.5;
            g = abs(g - floor(g) - 0.5) * 0.10471976 * far;
            float a = floor(roll.x * 144.0) / 144.0 * 6.2831853 + time * 0.0087;
            float marks = far > 0.70 && far < 0.84 ? 1.0 - smoothstep(0.018 - fine, 0.018 + fine, h) : (far > 0.875 && far < 0.90 ? 1.0 - smoothstep(0.005, 0.005 + fine, g) : 0.0);
            float hands = max(max(wheelHand(turn - a * 12.0, far, 0.74, 0.030, fine), wheelHand(turn - a, far, 0.48, 0.045, fine)), 1.0 - smoothstep(0.05 - fine, 0.05 + fine, far));
            float faceInk = 0.02 + 0.03 * exp(-far * 2.0) + 0.40 * exp(-abs(far - rim) * size / 0.005) + 0.22 * exp(-abs(far - 0.92) * size / 0.002);
            ink += lerp(gearInk, faceInk * (1.0 - max(marks, hands)), _WheelFace) * body * show;
            warm += _WheelFace * body * show * (0.16 * marks + 0.20 * hands);
            show *= 1.0 - body * lerp(gear, 1.0, _WheelFace);
        }
        return half4((_CellOverlayColor.rgb * ink + _CoreColor.rgb * warm) * _WheelStrength, lerp(1.0, show, saturate(_WheelStrength)));
    }

    // ================================================================
    // TALL GRASS
    // Three stands of blades one behind another right round, seen from down among them, some with a flower.
    // rgb is their light, a is how much of the sky behind still shows.
    // ================================================================

    half4 computeGrass(float3 dir, float time)
    {
        if (_GrassStrength < 0.001) return half4(0.0, 0.0, 0.0, 1.0);
        float level = max(length(float3(dir.x, 0.0, dir.z)), 0.02);
        float slope = dir.y / level - _GrassHeight;
        if (slope > 1.35 * _GrassRise) return half4(0.0, 0.0, 0.0, 1.0);
        float around = atan2(dir.z, dir.x) / 6.2831853 + 0.5;
        float cool = 0.0;
        float warm = 0.0;
        float show = 1.0;
        // The nearest stand first
        for (float k = 0.0; k < 3.0; k += 1.0)
        {
            float far = k / 2.0;
            float many = floor(_GrassCount * (1.0 + 0.9 * k) + 0.5);
            float lot = 6.2831853 / many;
            float p = around * many;
            float spot = floor(p);
            float soft = 0.0006 / lot / level;
            float row = k * 3.0 + _GrassSeed;
            // A blade leans over its neighbours
            for (float n = -1.0; n < 1.5; n += 1.0)
            {
                float blade = spot + n - many * floor((spot + n) / many) + 0.5;
                float tall = _GrassRise * (0.35 + 0.65 * hash31(float3(blade, row, 5.0))) * (1.0 - 0.30 * far);
                float t = max(slope / tall, 0.0);
                float lean = (hash31(float3(blade, row, 9.0)) - 0.5) * 2.0 * _GrassLean + 0.10 * sin(time * 0.7 + blade * 1.7);
                float x = p - spot - 0.5 - n - (hash31(float3(blade, row, 13.0)) - 0.5) * 0.6 - lean * t * t;
                float bloom = hash31(float3(blade, row, 17.0)) < _GrassBloom ? 1.0 : 0.0;
                float wide = max((0.15 + 0.10 * hash31(float3(blade, row, 21.0))) * (1.0 - 0.65 * bloom) * (1.0 - t * t * (1.0 - 0.6 * bloom)), 0.0);
                float cover = t < 1.0 ? 1.0 - smoothstep(wide - soft, wide + soft, abs(x)) : 0.0;
                float ink = 0.02 + 0.05 * far + 0.22 * exp(-max(wide - abs(x), 0.0) * lot * level / 0.0016) + 0.10 * exp(-abs(x) * lot * level / 0.0016);
                ink *= 0.12 + 0.88 * min(t, 1.0);
                // The flower: petals round an eye
                float across = x * lot;
                float up = slope - tall;
                float r = sqrt(across * across + up * up) / (lot * (0.42 + 0.30 * hash31(float3(blade, row, 25.0))));
                float petal = 0.72 + 0.28 * abs(cos(atan2(up, across + 1e-6) * 2.5 + 6.0 * hash31(float3(blade, row, 29.0))));
                float head = bloom * (1.0 - smoothstep(petal - 0.03, petal + 0.03, r));
                float hue = (0.015 + 0.07 * exp(-abs(r - petal) * 9.0) + 0.025 * r) * head * (1.0 - 0.45 * far);
                cool += (ink * cover * (1.0 - head) + 0.25 * hue) * show;
                warm += (hue + 0.18 * exp(-r * r * 22.0) * head) * show;
                show *= 1.0 - max(cover, head);
            }
        }
        // The ground they stand in
        float ground = 1.0 - smoothstep(-0.05 * _GrassRise, 0.12 * _GrassRise, slope);
        cool += ground * show * 0.008;
        show *= 1.0 - ground;
        return half4((_CellOverlayColor.rgb * cool + _CoreColor.rgb * warm) * _GrassStrength, lerp(1.0, show, saturate(_GrassStrength)));
    }

    // ================================================================
    // A WORLD
    // One near world: a banded giant with or without its rings, a moon with its craters, or a dark disc with the sun behind it.
    // rgb is its light, a is how much of the sky behind still shows.
    // ================================================================

    half4 computeGlobe(float3 dir)
    {
        if (_GlobeStrength < 0.001) return half4(0.0, 0.0, 0.0, 1.0);
        float3 at = normalize(_GlobeDirection.xyz);
        float toward = dot(dir, at);
        if (toward <= 0.0) return half4(0.0, 0.0, 0.0, 1.0);
        float3 lamp = normalize(_GlobeLight.xyz);
        float3 pole = normalize(_GlobePole.xyz);
        float reach = sin(_GlobeSize);
        // Across the disc, 1 at its limb
        float3 flatly = (dir - toward * at) / reach;
        float r = length(flatly);
        float fine = 0.0012 / reach;
        float disc = 1.0 - smoothstep(1.0 - fine, 1.0 + fine, r);
        float cool = 0.0;
        float warm = 0.0;
        if (disc > 0.0)
        {
            float3 n = flatly - at * sqrt(max(1.0 - r * r, 0.0));
            float day = smoothstep(-0.06, 0.55, dot(n, lamp));
            float face = 0.0;
            if (_GlobeStone < 0.5)
            {
                float h = dot(n, pole);
                float stir = valueNoise(n * 3.1 + 7.0) - 0.5;
                float curl = valueNoise(float3(n.x * 5.0, h * 21.0, n.z * 5.0) + 3.0) - 0.5;
                face = 0.5 + 0.5 * sin(h * _GlobeBands + 1.6 * stir + 1.9 * curl);
                face *= 0.72 + 0.28 * sin(h * _GlobeBands * 2.7 + 2.0 * curl);
            }
            else
            {
                face = 0.42 + 0.58 * smoothstep(0.42, 0.62, valueNoise(n * 2.3 + 11.0) * 0.7 + valueNoise(n * 6.1 + 5.0) * 0.3);
                face *= 0.80 + 0.20 * valueNoise(n * 26.0 + 9.0);
                // Its craters, each lit on the side that faces the sun
                for (float k = 0.0; k < 40.0; k += 1.0)
                {
                    float y = 1.0 - (k + 0.5) / 20.0;
                    float roll = k * 0.7548777;
                    roll -= floor(roll);
                    float wide = 0.07 + 0.26 * roll * roll * roll;
                    float3 off = n - float3(sqrt(1.0 - y * y) * cos(k * 2.3999632), y, sqrt(1.0 - y * y) * sin(k * 2.3999632));
                    float away = length(off) / wide;
                    if (away > 1.5) continue;
                    float lean = dot(off, lamp) / max(away * wide, 1e-4);
                    float rim = exp(-(away - 0.92) * (away - 0.92) / 0.0169);
                    face *= (1.0 - 0.45 * (1.0 - smoothstep(0.60, 0.95, away))) * (1.0 + rim * (0.30 + 1.3 * lean * (2.0 * smoothstep(0.75, 1.0, away) - 1.0)));
                }
            }
            float limb = exp(-(1.0 - min(r, 1.0)) * 26.0);
            cool = disc * (face * day * 0.42 + 0.012 + limb * (0.10 + 0.50 * day));
            warm = disc * face * day * day * _GlobeWarm;
        }
        float hidden = disc;
        // Its rings, in the plane of its equator
        if (_GlobeRing > 0.001)
        {
            float tilt = dot(at, pole);
            tilt = abs(tilt) > 0.02 ? tilt : 0.02;
            float beyond = dot(flatly, pole) / tilt;
            float3 q = flatly - at * beyond;
            float w = length(q);
            float gap = 0.55 + 0.45 * sin(w * 31.0) * sin(w * 13.0 + 1.0);
            float ring = smoothstep(1.32, 1.36, w) * (1.0 - smoothstep(2.28, 2.34, w)) * (1.0 - exp(-(w - 1.93) * (w - 1.93) / 0.001225)) * (0.30 + 0.70 * gap);
            float along = dot(q, lamp);
            float shade = along < 0.0 ? smoothstep(0.92, 1.04, length(q - along * lamp)) : 1.0;
            ring *= (beyond > 0.0 ? 1.0 : 1.0 - disc) * _GlobeRing;
            cool = cool * (1.0 - 0.85 * ring) + ring * (0.05 + 0.40 * shade);
            warm = warm * (1.0 - 0.85 * ring) + ring * shade * 0.35 * _GlobeWarm;
            hidden = 1.0 - (1.0 - hidden) * (1.0 - 0.80 * ring);
        }
        // The sun behind it
        if (_GlobeCrown > 0.001)
        {
            float outside = max(r - 1.0, 0.0);
            float3 way = flatly / max(r, 1e-4);
            float ray = valueNoise(way * 3.3 + 4.0) * 0.6 + valueNoise(way * 11.0 + 8.0) * 0.4;
            float crown = (1.0 - disc) * (0.55 * exp(-outside * 9.0) + 0.50 * exp(-outside / (0.10 + 1.5 * ray * ray * ray)) * ray);
            warm += _GlobeCrown * (crown + exp(-(r - 1.0) * (r - 1.0) / 0.000144) * 0.8);
        }
        return half4((_CellOverlayColor.rgb * cool + _CoreColor.rgb * warm) * _GlobeStrength, 1.0 - hidden * saturate(_GlobeStrength));
    }

    // ================================================================
    // A ROOM WITH WINDOWS
    // A papered wall right round, with windows in it: square, arched or round, in one storey or several, curtained or not.
    // The rest of the sky is what is seen through the glass. rgb is its light, a is how much of the sky behind still shows.
    // ================================================================

    half4 computePanes(float3 dir)
    {
        if (_PaneStrength < 0.001) return half4(0.0, 0.0, 0.0, 1.0);
        float level = max(sqrt(dir.x * dir.x + dir.z * dir.z), 0.02);
        float slope = dir.y / level - _PaneHeight;
        float many = floor(_PaneCount + 0.5);
        float lot = 6.2831853 / many;
        float rise = _PaneRise;
        float p = (atan2(dir.z, dir.x) / 6.2831853 + 0.5) * many;
        float x = (p - floor(p) - 0.5) * lot;
        float y = slope - min(max(floor(slope / rise), 0.0), max(_PaneTiers - 1.0, 0.0)) * rise;
        float wing = 0.5 * lot * _PaneWidth;
        float tall = rise * _PaneTall;
        // How far outside this window
        float arch = max(y - (tall - wing), 0.0);
        float beside;
        if (_PaneShape < 0.5) beside = max(abs(x) - wing, max(-y, y - tall));
        else if (_PaneShape < 1.5) beside = max(sqrt(x * x + arch * arch) - wing, -y);
        else beside = sqrt(x * x + (y - 0.5 * tall) * (y - 0.5 * tall)) - min(wing, 0.5 * tall);
        float soft = 0.0008;
        float glass = 1.0 - smoothstep(-soft, soft, beside);
        // Its bars
        float pane = 2.0 * wing / _PaneBars;
        float a = (x + wing) / pane;
        float b = y / (pane * 1.35);
        float bar = 9.0;
        if (_PaneBars > 1.5) bar = min(abs(a - min(max(floor(a + 0.5), 1.0), _PaneBars - 1.0)) * pane, abs(b - max(floor(b + 0.5), 1.0)) * pane * 1.35);
        float thick = 0.0022 + 0.020 * pane;
        float bars = (1.0 - smoothstep(thick - soft, thick + soft, bar)) * glass;
        // Curtains, tied back a third of the way up
        float at = y / tall;
        float gather = at >= 0.34 ? 0.50 - 0.42 * smoothstep(0.0, 1.0, (at - 0.34) / 0.60) : 0.50 + 0.30 * smoothstep(0.0, 1.0, (0.34 - at) / 0.34);
        float s = abs(x) / wing;
        float t = (s - gather) / (1.16 - gather);
        float cloth = _PaneCloth * smoothstep(0.0, 0.02, t) * (1.0 - smoothstep(1.14, 1.16, s)) * (at > -0.05 && at < 1.04 ? 1.0 : 0.0);
        float fold = 0.5 + 0.5 * sin(t * 22.0);
        float weave = (0.006 + 0.036 * fold * fold + 0.036 * exp(-max(t, 0.0) * 16.0)) * (0.45 + 0.55 * saturate(1.0 - at)) + 0.07 * exp(-(at - 0.34) * (at - 0.34) / 0.000256);
        // The wall: paper above the rail, panels under it
        float q = p * 8.0;
        float figure = lot / 8.0;
        float across = q - floor(q) - 0.5;
        float odd = floor(q) - 2.0 * floor(floor(q) * 0.5);
        float v = slope / figure + 0.5 * odd;
        v = v - floor(v) - 0.5;
        float r = sqrt(across * across + v * v);
        float leaf = 0.24 + 0.09 * cos(4.0 * atan2(v, across + 1e-6));
        float paper = 0.26 * exp(-abs(r - leaf) * figure / 0.0014) + 0.18 * exp(-r * r * 160.0) + 0.12 * exp(-abs(abs(across) - 0.40) * figure / 0.0012);
        paper *= _PanePaper * (slope > -0.10 * rise ? 1.0 : 0.0);
        float lit = exp(-max(beside, 0.0) / (0.30 * wing));
        float rim = exp(-max(beside, 0.0) / 0.0016) + 0.6 * exp(-abs(beside - 0.12 * wing) / 0.0014);
        float rail = exp(-abs(slope + 0.10 * rise) / 0.0018) + 0.6 * exp(-abs(slope + 0.13 * rise) / 0.0014);
        float panel = max(abs(x) - 0.40 * lot, abs(slope + 0.13 * rise + 0.24) - 0.18);
        panel = exp(-abs(panel) / 0.0018) * (slope < -0.13 * rise ? 1.0 : 0.0);
        float top = max(_PaneTiers, 1.0) * rise;
        float wall = 0.010 + 0.05 * lit + paper * (0.5 + 0.5 * lit) + 0.55 * rim + 0.40 * rail + 0.24 * panel + 0.22 * exp(-abs(slope - top) / 0.002);
        // Boards under it, and beams over it or the open sky
        float foot = -0.13 * rise - 0.48;
        float ground = 1.0 - smoothstep(-soft, soft, slope - foot);
        float above = smoothstep(-soft, soft, slope - top);
        float board = dir.x * abs(foot + _PaneHeight) / max(abs(dir.y), 1e-3) * 9.0;
        float grain = hash31(float3(floor(board), 3.0, 7.0));
        float sheen = exp(-abs(slope - foot) * 2.2) * exp(-s * s * 1.2);
        float boards = 0.012 + 0.030 * grain + 0.07 * exp(-abs(board - floor(board + 0.5)) / 0.03) + 0.16 * sheen * (0.5 + 0.5 * grain);
        float joist = dir.x * min(top / max(abs(dir.y), 1e-3), 40.0) * 2.0;
        joist = abs(joist - floor(joist) - 0.5);
        float beams = 0.008 + 0.05 * smoothstep(0.34, 0.36, joist) + 0.12 * exp(-abs(joist - 0.35) / 0.02);
        float side = (1.0 - ground) * (1.0 - above);
        glass *= side;
        bars *= side;
        cloth *= side;
        float shine = 0.010 + 0.03 * smoothstep(0.80, 1.0, sin((x + y) / wing * 2.6 + floor(p) * 1.7));
        float cool = (wall * side + boards * ground) * (1.0 - glass) + (0.02 + 0.45 * exp(-abs(bar - thick) / 0.0012)) * bars + shine * (glass - bars);
        cool = cool * (1.0 - cloth) + 0.05 * fold * cloth + beams * above * _PaneRoof;
        float seen = (glass - bars) * (1.0 - cloth) + above * (1.0 - _PaneRoof);
        return half4((_CellOverlayColor.rgb * cool + _CoreColor.rgb * weave * cloth) * _PaneStrength, 1.0 + (seen - 1.0) * saturate(_PaneStrength));
    }

    // ================================================================
    // THE INSIDE OF A PIPE
    // A round passage seen from its middle: brick, staves, rings, ribs or bare earth, dry or with water lying in it, straight or rifled.
    // The far sky shows at both ends. rgb is its light, a is how much of the sky behind still shows.
    // ================================================================

    half4 computePipe(float3 dir)
    {
        if (_PipeStrength < 0.001) return half4(0.0, 0.0, 0.0, 1.0);
        float3 axis = normalize(_PipeDirection.xyz);
        float3 beside = normalize(cross(axis, abs(axis.y) < 0.9 ? float3(0.0, 1.0, 0.0) : float3(1.0, 0.0, 0.0)));
        float3 over = cross(beside, axis);
        float c = dot(dir, axis);
        float s = sqrt(max(1.0 - c * c, 1e-6));
        // How far along the wall is, in the pipe's own radii, and where round it
        float z = c / s;
        float px = dot(dir, beside) / s;
        float py = dot(dir, over) / s;
        // Water lying in the bottom shows the roof again
        float wet = py < -_PipeWater && _PipeWater < 0.999 ? 1.0 : 0.0;
        float brim = _PipeWater < 0.999 ? exp(-abs(py + _PipeWater) / 0.006) : 0.0;
        float down = _PipeWater / max(-py, 1e-3);
        float ripple = wet > 0.5 ? valueNoise(float3(px * down * 5.0, z * down * 2.2, 3.0)) - 0.5 : 0.0;
        if (wet > 0.5) py = -2.0 * _PipeWater - py + 0.10 * ripple;
        float many = floor(_PipeStaves + 0.5);
        float v = z * _PipeRings;
        float row = floor(v);
        float u = (atan2(px, py + 1e-6) / 6.2831853 + 0.5) * many + 0.5 * _PipeBond * (row - 2.0 * floor(row * 0.5)) + _PipeTwist * z;
        u -= many * floor(u / many);
        // An angle on the wall shrinks so with distance
        float close = 1.0 / (1.0 + z * z);
        float keep = exp(-abs(z) * _PipeRings * 0.10);
        float ring = abs(v - floor(v + 0.5)) / _PipeRings * close;
        float stave = abs(u - floor(u + 0.5)) / many * 6.2831853 * s;
        float seam = exp(-ring / 0.0022) * keep + (many > 1.5 ? 0.8 * exp(-stave / 0.0022) * (0.25 + 0.75 * exp(-abs(z) * 0.25)) : 0.0);
        float tone = 0.5 + (hash31(float3(floor(u), row, 5.0)) - 0.5) * keep;
        float swell = 0.5 - 0.5 * cos((v - floor(v + 0.5)) * 6.2831853);
        swell = 1.0 + _PipeRibs * (swell * swell * 1.6 - 0.8) * keep;
        float rough = valueNoise(float3(px * 3.0, py * 3.0, z * 1.6)) * 0.6 + valueNoise(float3(px * 9.0, py * 9.0, z * 4.5)) * 0.4;
        rough = max(1.0 + _PipeRough * (rough - 0.5) * 2.4 * exp(-abs(z) * 0.10), 0.0);
        // The light that comes in at its two ends
        float far = exp(-max(_PipeLong - z, 0.0) * 4.5 / _PipeLong);
        float back = exp(-max(_PipeLong + z, 0.0) * 4.5 / _PipeLong);
        float glow = 0.020 + 0.022 * exp(-z * z * 0.6);
        float cool = (glow * (0.2 + 1.6 * tone) + (0.26 * far + 0.12 * back) * (0.6 + 0.8 * tone)) * swell * rough
                   + 0.34 * _PipeSeams * seam * (0.35 + far + 0.5 * exp(-z * z * 0.25));
        float warm = _PipeWarm * (0.34 * far * far * rough * swell * (0.6 + 0.8 * tone) + 0.10 * exp(-max(_PipeLong - z, 0.0) * 0.16) * seam * _PipeSeams);
        float dim = 1.0 - wet * (0.45 + 0.25 * exp(-abs(z * down)));
        cool = cool * dim + 0.30 * brim * (0.3 + 0.7 * close) + wet * smoothstep(0.10, 0.34, ripple) * (0.03 + 0.30 * far);
        warm *= dim;
        float open = smoothstep(_PipeLong - 0.15, _PipeLong + 0.15, abs(z));
        return half4((_CellOverlayColor.rgb * cool + _CoreColor.rgb * warm) * (_PipeStrength * (1.0 - open)), 1.0 + (open - 1.0) * saturate(_PipeStrength));
    }

    // ================================================================
    // THINGS STANDING ALONG THE HORIZON
    // One kind of thing, over and over, far ones and near ones, dark against the light behind them: trees, cactuses, pylons, mills, cranes,
    // wheels, stones, ships, domes, dishes, balloons. rgb is the light, a is how much of the sky behind still shows.
    // ================================================================

    // How far a point is from the line between two others
    float standLine(float x, float y, float ax, float ay, float bx, float by)
    {
        float ux = bx - ax;
        float uy = by - ay;
        float t = saturate(((x - ax) * ux + (y - ay) * uy) / max(ux * ux + uy * uy, 1e-6));
        float px = x - ax - ux * t;
        float py = y - ay - uy * t;
        return sqrt(px * px + py * py);
    }

    // How far outside an oval a point is, near enough
    float standOval(float x, float y, float w, float h)
    {
        float q = sqrt((x / w) * (x / w) + (y / h) * (y / h));
        float gx = x / w / w;
        float gy = y / h / h;
        return (q - 1.0) * q / max(sqrt(gx * gx + gy * gy), 1e-3);
    }

    // x: how far outside one standing thing a point is, the thing being one tall. y: its lamps. a and b make each one differ.
    // Sixteen to a part: an else-if is an if inside an else, and past about seventy deep a compiler gives up without a word
    float3 standPart0(float kind, float x, float y, float a, float b)
    {
        float s = abs(x);
        float d = 9.0;
        float lamp = 0.0;
        if (kind < 0.5)
        {
            // A tree with a flat top
            float lean = (a - 0.5) * 0.24;
            d = min(standOval(x - lean, y - 0.80, 0.46, y > 0.80 ? 0.13 : 0.045), standOval(x - lean * 2.0 - 0.10, y - 0.90, 0.25, y > 0.90 ? 0.10 : 0.04));
            d += 0.011 * sin(x * 47.0 + a * 40.0) * sin(y * 31.0 + b * 30.0);
            d = min(d, standLine(x, y, 0.0, 0.0, lean * 0.4, 0.42) - 0.030);
            d = min(d, standLine(x, y, lean * 0.4, 0.42, lean - 0.32, 0.82) - 0.014);
            d = min(d, standLine(x, y, lean * 0.4, 0.42, lean + 0.28, 0.82) - 0.014);
            d = min(d, standLine(x, y, lean * 0.4, 0.42, lean + 0.02, 0.82) - 0.012);
        }
        else if (kind < 1.5)
        {
            // A palm. Each leaf hangs over at its end
            float lean = (a - 0.5) * 0.7;
            d = max(abs(x - lean * y * y) - 0.022 - 0.012 * (1.0 - y), max(y - 0.80, -y));
            float px = x - lean * 0.64;
            float py = y - 0.80;
            float r = sqrt(px * px + py * py);
            float turn = atan2(px, py + r * r * 1.6 + 1e-6) * 11.0 / 6.2831853 + b;
            float leaf = abs(turn - floor(turn + 0.5)) / 11.0 * 6.2831853 * r - 0.035 * max(1.0 - (r / 0.36) * (r / 0.36), 0.0);
            d = min(d, max(leaf, r - 0.36));
        }
        else if (kind < 2.5)
        {
            // A cactus with its arms up
            float ya = 0.28 + 0.22 * a;
            float yb = 0.30 + 0.24 * b;
            d = standLine(x, y, 0.0, 0.0, 0.0, 0.94) - 0.062;
            d = min(d, min(standLine(x, y, 0.0, ya, -0.20, ya), standLine(x, y, -0.20, ya, -0.20, ya + 0.20 + 0.22 * b)) - 0.042);
            if (b > 0.3) d = min(d, min(standLine(x, y, 0.0, yb, 0.19, yb), standLine(x, y, 0.19, yb, 0.19, yb + 0.16 + 0.24 * a)) - 0.040);
        }
        else if (kind < 3.5)
        {
            // A pylon, laced between its legs
            float wide = 0.13 * (1.0 - y) * (1.0 - y) + 0.022;
            float v = y * 9.0 * (0.6 + 0.4 * y);
            float zig = abs(v - floor(v) - 0.5) * 2.0;
            d = max(min(abs(s - wide), abs(s - wide * zig) * 0.55) - 0.006, max(y - 1.0, -y));
            d = min(d, min(standLine(s, y, 0.0, 0.62, 0.20, 0.62), standLine(s, y, 0.0, 0.67, 0.20, 0.62)) - 0.006);
            d = min(d, min(standLine(s, y, 0.0, 0.76, 0.25, 0.76), standLine(s, y, 0.0, 0.81, 0.25, 0.76)) - 0.006);
            d = min(d, min(standLine(s, y, 0.0, 0.90, 0.17, 0.90), standLine(s, y, 0.0, 0.95, 0.17, 0.90)) - 0.006);
            lamp = exp(-sqrt(x * x + (y - 1.01) * (y - 1.01)) / 0.012);
        }
        else if (kind < 4.5)
        {
            // A windmill
            float q = y - 0.62;
            d = min(max(s - 0.13 + 0.07 * y, max(q, -y)), sqrt(x * x + q * q) - 0.085);
            float t = (a - 0.5) * 1.5;
            float px = x * cos(t) - q * sin(t);
            float py = x * sin(t) + q * cos(t);
            float along = max(abs(px), abs(py));
            float off = abs(px) > abs(py) ? (px > 0.0 ? py : -py) : (py > 0.0 ? -px : px);
            float slat = along * 18.0;
            float grid = min(abs(off - 0.035), abs(slat - floor(slat) - 0.5) / 18.0);
            float sail = max(max(max(abs(off - 0.035) - 0.035, along - 0.42), 0.09 - along), 0.008 - grid);
            d = min(d, min(sail, max(abs(off) - 0.008, along - 0.43)));
            lamp = b > 0.4 ? exp(-max(max(s / 0.026, abs(y - 0.27) / 0.034) - 1.0, 0.0) * 3.0) : 0.0;
        }
        else if (kind < 5.5)
        {
            // A crane on a quay
            if (a <= 0.5) x = -x;
            float tip = 0.56 + 0.30 * b;
            float drop = 0.16 + 0.3 * a;
            d = max(min(abs(x + 0.10), abs(x - 0.10)) - 0.011, max(y - 0.56, -y));
            d = min(d, min(standLine(x, y, -0.10, 0.30, 0.10, 0.30), standLine(x, y, -0.10, 0.02, 0.10, 0.30)) - 0.007);
            d = min(d, standLine(x, y, -0.26, 0.56, 0.12, 0.56) - 0.020);
            d = min(d, standLine(x, y, 0.10, 0.57, 0.52, tip) - 0.011);
            d = min(d, standLine(x, y, -0.02, 0.56, 0.02, 0.96) - 0.010);
            d = min(d, min(standLine(x, y, 0.02, 0.96, 0.50, tip), standLine(x, y, 0.02, 0.96, -0.24, 0.57)) - 0.004);
            d = min(d, min(standLine(x, y, 0.42, tip - 0.05, 0.42, drop) - 0.003, max(abs(x - 0.42) - 0.050, abs(y - drop) - 0.026)));
            lamp = exp(-min(sqrt((x - 0.52) * (x - 0.52) + (y - tip) * (y - tip)), sqrt((x + 0.02) * (x + 0.02) + (y - 0.50) * (y - 0.50))) / 0.013);
        }
        else if (kind < 6.5)
        {
            // A big wheel
            float q = y - 0.54;
            float r = sqrt(x * x + q * q);
            float t = atan2(x, q + 1e-6) / 6.2831853 * 16.0 + a;
            float f = abs(t - floor(t + 0.5)) / 16.0 * 6.2831853;
            d = min(min(abs(r - 0.42), abs(r - 0.37)) - 0.006, max(f * r - 0.0035, r - 0.42));
            d = min(d, min(standLine(s, y, 0.0, 0.54, 0.20, 0.0) - 0.013, r - 0.030));
            float car = sqrt(f * f * 0.1764 + (r - 0.445) * (r - 0.445));
            d = min(d, car - 0.026);
            float g = (t * 3.0 - floor(t * 3.0 + 0.5)) / 48.0 * 6.2831853 * 0.395;
            lamp = exp(-sqrt(g * g + (r - 0.395) * (r - 0.395)) / 0.009) + 0.5 * exp(-max(car - 0.018, 0.0) / 0.007);
        }
        else if (kind < 7.5)
        {
            // Two stones and the one across them, or one stone by itself
            d = max(abs(s - 0.21 - 0.03 * a * (1.0 - y)) - 0.085 - 0.02 * (1.0 - y), max(y - 0.80, -y));
            d = b > 0.35 ? min(d, max(s - 0.36, abs(y - 0.885) - 0.075)) : max(d, (a > 0.5 ? x : -x) - 0.05);
            d += 0.012 * sin(x * 21.0 + a * 30.0) * sin(y * 15.0 + b * 20.0);
        }
        else if (kind < 8.5)
        {
            // A ship under sail
            if (a <= 0.5) x = -x;
            d = max(abs(y - 0.055 - 0.10 * x * x) - 0.050, abs(x) - 0.40 - 0.5 * (y - 0.05));
            d = min(d, standLine(x, y, 0.40, 0.12, 0.62, 0.22) - 0.006);
            for (float c = -1.0; c < 1.5; c += 1.0)
            {
                float mast = c < -0.5 ? -0.25 : (c < 0.5 ? 0.02 : 0.26);
                float tall = c < -0.5 ? 0.78 : (c < 0.5 ? 1.0 : 0.84);
                d = min(d, standLine(x, y, mast, 0.08, mast, tall) - 0.006);
                for (float e = 0.0; e < 2.5; e += 1.0)
                {
                    float low = (e < 0.5 ? 0.16 : (e < 1.5 ? 0.45 : 0.69)) * tall;
                    float high = (e < 0.5 ? 0.42 : (e < 1.5 ? 0.66 : 0.86)) * tall;
                    float w = (e < 0.5 ? 0.125 : (e < 1.5 ? 0.105 : 0.080)) * tall;
                    float t = saturate((y - low) / (high - low));
                    d = min(d, max(abs(x - mast - 0.045 * sin(t * 3.14159)) - w * (1.0 - 0.18 * t), abs(y - 0.5 * (low + high)) - 0.5 * (high - low)));
                }
            }
            d = min(d, min(standLine(x, y, 0.27, 0.80, 0.60, 0.21), standLine(x, y, 0.27, 0.56, 0.50, 0.17)) - 0.003);
            lamp = exp(-sqrt((x + 0.40) * (x + 0.40) + (y - 0.16) * (y - 0.16)) / 0.012);
        }
        else if (kind < 9.5)
        {
            // An onion dome, its tower and the house it stands on
            float w = 0.10 + 0.05 * a;
            float t = saturate((y - 0.57) / 0.30);
            d = min(max(s - w, max(y - 0.56, -y)), max(s - w - 0.03, abs(y - 0.56) - 0.014));
            d = min(d, max(s - w * (0.78 + 3.3 * t * (1.0 - t) * (1.0 - t)) * sqrt(max(1.0 - pow(max(t, 1e-6), 1.6), 0.0)), max(y - 0.87, 0.57 - y)));
            d = min(d, standLine(x, y, 0.0, 0.84, 0.0, 1.0) - 0.005);
            d = min(d, max(s - 0.30 - 0.12 * b, max(y - 0.20 - 0.12 * b, -y)));
            lamp = exp(-max(max(s / 0.022, abs(y - 0.45) / 0.045) - 1.0, 0.0) * 3.0);
        }
        else if (kind < 10.5)
        {
            // A dish that listens
            d = min(standLine(s, y, 0.0, 0.50, 0.20, 0.0) - 0.012, standLine(s, y, 0.0, 0.18, 0.13, 0.18) - 0.008);
            float t = 0.5 + 0.5 * a;
            float px = x * cos(t) - (y - 0.54) * sin(t);
            float py = x * sin(t) + (y - 0.54) * cos(t);
            float p = abs(px);
            d = min(d, max(abs(py - px * px + 0.02) - 0.022 * (1.2 - 2.4 * p), p - 0.42));
            d = min(d, standLine(p, py, 0.26, 0.06, 0.0, 0.40) - 0.005);
            d = min(d, sqrt(px * px + (py - 0.40) * (py - 0.40)) - 0.022);
            lamp = exp(-sqrt(px * px + (py - 0.43) * (py - 0.43)) / 0.010);
        }
        else if (kind < 11.5)
        {
            // A balloon, some way up, lit from inside
            y -= 0.95 * b;
            float q = y - 0.30;
            float wide = 0.6 * 0.150 * sqrt(max(1.0 - (q / 0.21) * (q / 0.21), 0.0)) + 0.4 * max(0.150 + q * 0.62, 0.0);
            float gore = 1.0;
            d = max(s - wide, -q - 0.19);
            if (q > 0.0)
            {
                wide = 0.150;
                d = sqrt(x * x + q * q) - 0.150;
                gore = 0.150 / sqrt(max(0.0225 - q * q, 1e-4));
            }
            float seam = abs(sin(x / max(wide, 0.02) * gore * 5.0));
            lamp = (d < 0.0 ? (0.10 + 0.55 * exp(-max(q + 0.20, 0.0) / 0.11)) * (0.45 + 0.55 * min(seam * 1.5, 1.0)) : 0.0) + exp(-sqrt(x * x + (y - 0.105) * (y - 0.105)) / 0.012);
            d = min(d, min(max(s - 0.024, abs(y - 0.055) - 0.020), max(abs(s - 0.022) - 0.002, abs(y - 0.095) - 0.024)));
        }
        else if (kind < 12.5)
        {
            // A great stone head
            if (a <= 0.5) x = -x;
            x -= 0.02;
            d = max(max(-x - 0.13 - 0.04 * y, x - 0.15 + 0.10 * abs(y - 0.62)), max(y - 0.96 - 0.12 * x, 0.18 - y));
            d = min(d, max(standOval(x + 0.01, y - 0.04, 0.24, 0.24), -y));
            d = min(d, standLine(x, y, 0.10, 0.80, 0.19, 0.79) - 0.030);
            d = min(d, min(standLine(x, y, 0.13, 0.74, 0.24, 0.52) - 0.026, standLine(x, y, 0.12, 0.50, 0.22, 0.51) - 0.022));
            d = min(d, min(standLine(x, y, 0.10, 0.415, 0.19, 0.42) - 0.024, standLine(x, y, 0.06, 0.32, 0.18, 0.31) - 0.040));
        }
        else if (kind < 13.5)
        {
            // A pagoda, five roofs of it
            float k = min(max(floor(y / 0.17), 0.0), 4.0);
            float t = y - k * 0.17;
            float w = 0.20 - 0.026 * k;
            float eave = max(s - w * 0.55, 0.0);
            d = max(s - w * 0.62, max(y - 0.86, -y));
            if (y < 0.88) d = min(d, max(abs(t - 0.125 - 0.55 * eave * eave / w) - 0.022 * max(1.5 - s / w, 0.25), s - w * 1.28));
            d = min(d, standLine(x, y, 0.0, 0.84, 0.0, 1.0) - 0.008);
            if (y < 0.84 && b > 0.25) lamp = exp(-max(max(abs(s - 0.045) / 0.018, abs(t - 0.055) / 0.026) - 1.0, 0.0) * 3.0);
        }
        else if (kind < 14.5)
        {
            // A church
            if (a <= 0.5) x = -x;
            float p = abs(x + 0.20);
            float n = x - 0.07;
            d = max(p - 0.075, max(y - 0.56, -y));
            d = min(d, max((p - 0.088 * (0.98 - y) / 0.42) * 0.95, max(y - 0.98, 0.55 - y)));
            d = min(d, max(abs(n) - 0.22, max(y - 0.22, -y)));
            d = min(d, max(max(abs(n) - 0.24 + 0.25 * (y - 0.22), y - 0.36), 0.21 - y));
            d = min(d, min(standLine(x, y, -0.20, 0.96, -0.20, 1.06), standLine(x, y, -0.225, 1.03, -0.175, 1.03)) - 0.005);
            float q = abs(n / 0.11 - min(max(floor(n / 0.11 + 0.5), -1.0), 1.0)) * 0.11;
            if (b > 0.35) lamp = exp(-max(max(q / 0.017, abs(y - 0.12) / 0.045) - 1.0, 0.0) * 3.0);
        }
        else if (kind < 15.5)
        {
            // A lighthouse on its rock
            d = max(s - 0.075 + 0.035 * y, max(y - 0.80, -y));
            d = max(d, 0.004 - abs(abs(y - 0.42) - 0.12));
            d = min(d, min(max(s - 0.075, abs(y - 0.80) - 0.012), max(s - 0.036, abs(y - 0.86) - 0.055)));
            d = min(d, max(s - 0.060 * (0.99 - y) / 0.08, max(y - 0.99, 0.91 - y)));
            d = min(d, standOval(x - 0.05 * (a - 0.5), y, 0.30, 0.10) + 0.012 * sin(x * 40.0 + a * 9.0));
            float beam = abs(y - 0.86 - (b - 0.5) * 0.16 * s) / (0.012 + 0.10 * s);
            lamp = exp(-sqrt(x * x + (y - 0.86) * (y - 0.86)) / 0.025) + 0.34 * exp(-beam * beam) * exp(-s * 1.8) * (1.0 - smoothstep(0.45, 0.92, s)) * (x * (a - 0.5) > 0.0 ? 1.0 : 0.25);
        }
        return float3(d, lamp, 0.0);
    }

    float3 standPart1(float kind, float x, float y, float a, float b)
    {
        float s = abs(x);
        float d = 9.0;
        float lamp = 0.0;
        if (kind < 16.5)
        {
            // A rocket and its tower
            float nose = max(y - 0.72, 0.0) / 0.24;
            d = max(s - 0.060 * sqrt(max(1.0 - nose * nose, 0.0)), max(y - 0.96, 0.07 - y));
            d = min(d, max(s - 0.060 - 0.55 * max(0.24 - y, 0.0), max(y - 0.24, 0.05 - y)));
            float n = x - 0.21;
            float zig = abs(y * 8.0 - floor(y * 8.0) - 0.5) * 0.18 - 0.045;
            d = min(d, max(min(abs(abs(n) - 0.045), abs(n - zig) * 0.75) - 0.005, max(y - 0.90, -y)));
            float k = min(max(floor(y / 0.22 + 0.5), 1.0), 3.0) * 0.22;
            d = min(d, min(standLine(x, y, 0.05, k, 0.17, k) - 0.007, max(abs(x - 0.06) - 0.30, abs(y - 0.02) - 0.022)));
            lamp = exp(-sqrt(n * n + (y - 0.92) * (y - 0.92)) / 0.012) + 0.7 * exp(-sqrt((s - 0.02) * (s - 0.02) + (y - 0.05) * (y - 0.05)) / 0.030);
        }
        else if (kind < 17.5)
        {
            // A tent of skins, a fire inside
            d = max((s - 0.46 * (0.88 - y)) * 0.9, max(y - 0.84, -y));
            d = min(d, min(standLine(s, y, 0.0, 0.88, 0.10, 1.06), standLine(x, y, 0.02, 0.84, 0.03, 1.10)) - 0.006);
            float door = max(s - 0.11 * (1.0 - y / 0.42), max(y - 0.42, -y));
            if (d < 0.0) lamp = 0.10 * exp(-y / 0.45) + 0.12 * exp(-abs(abs(y - 0.50) - 0.06) / 0.008) + 0.85 * exp(-max(door, 0.0) / 0.012);
        }
        else if (kind < 18.5)
        {
            // Weed, taller than anything
            float bend = 0.07 * sin(y * 5.0 + a * 6.0) * y;
            for (float k = -1.0; k < 1.5; k += 1.0)
            {
                float px = x - k * 0.13 * (0.5 + 0.5 * y) - bend * (1.0 + 0.4 * k);
                float f = y * 13.0 + k * 0.4;
                float t = f - floor(f);
                float beside = px * (floor(f) - 2.0 * floor(floor(f) / 2.0) > 0.5 ? 1.0 : -1.0);
                float strand = abs(px) - 0.006;
                if (beside > 0.0 && beside < 0.11) strand = min(strand, abs(t - 0.30 - 5.0 * beside) / 13.0 * 0.5 - 0.013 * max(1.0 - abs(beside - 0.055) / 0.055, 0.0));
                d = min(d, max(strand, y - (k < -0.5 ? 0.78 : (k < 0.5 ? 1.0 : 0.62))));
            }
        }
        else if (kind < 19.5)
        {
            // Toadstools as tall as trees
            for (float k = 0.0; k < 2.5; k += 1.0)
            {
                float tall = k < 0.5 ? 1.0 : (k < 1.5 ? 0.55 + 0.15 * b : 0.40 + 0.15 * a);
                float q = (x - (k < 0.5 ? -0.10 + 0.1 * a : (k < 1.5 ? 0.22 : -0.34))) / tall;
                float r = y / tall;
                float foot = 1.0 - r;
                float stem = max(abs(q - 0.05 * sin(r * 3.0 + a * 6.0)) - 0.040 - 0.03 * foot * foot * foot, max(r - 0.80, -r));
                float cap = max(standOval(q - 0.02, r - 0.70, 0.33, 0.28), 0.70 + 0.35 * (q - 0.02) * (q - 0.02) - r);
                d = min(d, min(stem, cap) * tall);
            }
            float gill = abs(x + 0.08 - 0.1 * a);
            lamp = 0.5 * exp(-abs(y - 0.69 - 0.3 * gill * gill) / 0.014) * (1.0 - smoothstep(0.20, 0.29, gill));
        }
        else if (kind < 20.5)
        {
            // A fir
            float t = y * 6.0 * (1.25 - 0.25 * y);
            float w = 0.27 * (1.0 - y) * (0.72 + 0.42 * (1.0 - t + floor(t))) + 0.004 + 0.012 * sin(y * 60.0 + a * 20.0);
            d = min(max((s - w) * 0.85, max(y - 1.0, 0.08 - y)), max(s - 0.022, abs(y - 0.05) - 0.05));
        }
        else if (kind < 21.5)
        {
            // A pump that nods over an oil well
            if (a <= 0.5) x = -x;
            float t = (b - 0.5) * 0.5;
            float px = x * cos(t) + (y - 0.70) * sin(t);
            float py = (y - 0.70) * cos(t) - x * sin(t);
            d = standLine(px, py, -0.36, 0.0, 0.36, 0.0) - 0.024;
            d = min(d, max(abs(sqrt((px - 0.02) * (px - 0.02) + py * py) - 0.40) - 0.030, max(0.30 - px, abs(py) - 0.16)));
            d = min(d, min(standLine(x, y, 0.0, 0.70, -0.14, 0.0), standLine(x, y, 0.0, 0.70, 0.12, 0.0)) - 0.014);
            d = min(d, standLine(x, y, 0.43, 0.60 + 0.4 * sin(t), 0.43, 0.0) - 0.005);
            d = min(d, standLine(x, y, -0.34 * cos(t), 0.70 - 0.34 * sin(t), -0.30, 0.20) - 0.009);
            d = min(d, min(sqrt((x + 0.33) * (x + 0.33) + (y - 0.17) * (y - 0.17)) - 0.085, max(abs(x + 0.06) - 0.42, abs(y - 0.02) - 0.022)));
            lamp = exp(-sqrt(x * x + (y - 0.76) * (y - 0.76)) / 0.012);
        }
        else if (kind < 22.5)
        {
            // Something with a very long neck
            if (a <= 0.5) x = -x;
            float t = saturate((x - 0.14) / 0.36);
            float lean = 3.6 * t * (1.0 - t);
            d = min(standOval(x + 0.02, y - 0.40, 0.25, 0.145), standOval(x - 0.53, y - 0.835 - 0.08 * b, 0.062, 0.030));
            if (x > 0.10 && x < 0.50) d = min(d, abs(y - 0.44 - (0.40 + 0.08 * b) * t * t * (3.0 - 2.0 * t)) / sqrt(1.0 + lean * lean) - 0.060 + 0.034 * t);
            float back = saturate((-x - 0.16) / 0.50);
            if (x < -0.12 && x > -0.66) d = min(d, abs(y - 0.40 + 0.24 * back * (1.6 - back)) - 0.075 * pow(max(1.0 - back, 1e-6), 1.5) - 0.004);
            d = min(d, min(standLine(x, y, -0.15, 0.36, -0.17, 0.0), standLine(x, y, 0.13, 0.36, 0.15, 0.0)) - 0.034);
            d = min(d, min(standLine(x, y, -0.09, 0.32, -0.06, 0.0), standLine(x, y, 0.08, 0.32, 0.04, 0.0)) - 0.028);
        }
        else if (kind < 23.5)
        {
            // A mountain that is awake
            float over = max(y - 0.62, 0.0);
            d = max((s - 0.09 - 0.62 * pow(max(1.0 - y / 0.62, 1e-6), 1.7)) * 0.7, max(y - 0.62 + 0.03 * cos(x * 40.0 + a * 9.0), -y)) + 0.006 * sin(x * 50.0 + a * 30.0) * sin(y * 40.0);
            lamp = 0.8 * exp(-sqrt(x * x / 6.25 + (y - 0.62) * (y - 0.62)) / 0.022);
            if (y < 0.60) lamp += 0.8 * exp(-abs(x - 0.05 * sin(y * 14.0 + a * 9.0) - (a - 0.5) * 0.5 * (0.62 - y)) / 0.007) * exp(-(0.60 - y) * 3.0);
            else
            {
                float px = x - 0.12 * over * (1.0 + b);
                float across = px / (0.05 + 0.42 * over);
                float cloud = valueNoise(float3(px * 9.0, y * 9.0, 7.0 * a)) * 0.6 + valueNoise(float3(px * 24.0, y * 24.0, 9.0 * b)) * 0.4;
                lamp += 0.65 * exp(-across * across) * smoothstep(0.30, 0.62, cloud) * exp(-over * 3.4);
            }
        }
        else if (kind < 24.5)
        {
            // A bridge hung between two towers
            float q = abs(s - 0.80);
            float sag = 0.30 + 0.68 * min((s / 0.80) * (s / 0.80), 1.0);
            float hang = max(1.0 - max(s - 0.80, 0.0) / 0.85, 0.0);
            float rope = sag * (1.0 - (s >= 0.80 ? 1.0 : 0.0)) + (0.22 + 0.76 * hang * hang) * (s >= 0.80 ? 1.0 : 0.0);
            d = max(min(abs(q - 0.035) - 0.016, max(q - 0.045, abs(abs(y - 0.63) - 0.22) - 0.014)), max(y - 1.0, -y));
            d = min(d, max(abs(y - 0.22) - 0.020, s - 1.75));
            d = min(d, max(abs(y - rope) * 0.6 - 0.005, s - 1.65));
            float p = s * 14.0;
            d = min(d, max(max(abs(p - floor(p) - 0.5) / 14.0 - 0.0025, max(y - rope, 0.22 - y)), s - 1.60));
            float u = s * 6.0;
            lamp = exp(-sqrt((u - floor(u) - 0.5) * (u - floor(u) - 0.5) / 36.0 + (y - 0.26) * (y - 0.26)) / 0.011) * (1.0 - (s >= 1.75 ? 1.0 : 0.0)) + exp(-sqrt(q * q + (y - 1.02) * (y - 1.02)) / 0.013);
        }
        else if (kind < 25.5)
        {
            // Pyramids, a great one and its small one
            x = x * (a > 0.5 ? 1.0 : -1.0);
            s = abs(x);
            float t = x - 0.95;
            float one = max((s - 0.80 * (1.0 - y)) * 0.78, -y);
            float two = max((abs(t) - 0.80 * (0.42 + 0.2 * b - y)) * 0.78, -y);
            d = min(one, two) + 0.004 * sin(y * 95.0) + 0.003 * sin(x * 60.0 + y * 40.0);
            float edge = x - 0.26 * (1.0 - y);
            float row = abs(y * 16.0 - floor(y * 16.0) - 0.5);
            lamp = (1.0 - (one >= -0.004 ? 1.0 : 0.0)) * (edge >= 0.0 ? 1.0 : 0.0) * (0.16 + 0.10 * row) + (1.0 - (two >= -0.004 ? 1.0 : 0.0)) * (t - 0.26 * (0.42 + 0.2 * b - y) >= 0.0 ? 1.0 : 0.0) * (0.12 + 0.08 * row);
        }
        else if (kind < 26.5)
        {
            // A tall mast and its three blades
            float t = a * 2.0944;
            float q = y - 0.70;
            d = max(abs(x) - 0.012 - 0.012 * (1.0 - y), max(y - 0.70, -y));
            d = min(d, standLine(x, q, 0.0, 0.0, 0.30 * sin(t), 0.30 * cos(t)) - 0.020 + 0.045 * sqrt(x * x + q * q));
            d = min(d, standLine(x, q, 0.0, 0.0, 0.30 * sin(t + 2.0944), 0.30 * cos(t + 2.0944)) - 0.020 + 0.045 * sqrt(x * x + q * q));
            d = min(d, standLine(x, q, 0.0, 0.0, 0.30 * sin(t + 4.1888), 0.30 * cos(t + 4.1888)) - 0.020 + 0.045 * sqrt(x * x + q * q));
            d = min(d, sqrt(x * x + q * q) - 0.024);
            lamp = exp(-sqrt(x * x + (q - 0.03) * (q - 0.03)) / 0.013);
        }
        else if (kind < 27.5)
        {
            // A castle on its hill
            x = x * (a > 0.5 ? 1.0 : -1.0);
            s = abs(x);
            float notch = 0.020 * (x * 14.0 - floor(x * 14.0) >= 0.5 ? 1.0 : 0.0);
            d = max(s - 0.42, max(y - 0.44 - notch, -y));
            d = min(d, max(abs(x + 0.10) - 0.13, max(y - 0.70 - notch, -y)));
            d = min(d, max(abs(s - 0.42) - 0.060, max(y - 0.58, -y)));
            d = min(d, max((abs(s - 0.42) - 0.085 * (0.80 - y) / 0.22) * 0.9, 0.57 - y));
            d = min(d, max(abs(x - 0.16) - 0.050, max(y - 0.80, -y)));
            d = min(d, max((abs(x - 0.16) - 0.075 * (1.02 - y) / 0.23) * 0.9, 0.79 - y));
            d = min(d, max(max(abs(x + 0.045) - 0.050, abs(y - 0.90) - 0.026), (x + 0.045) * 0.4 + abs(y - 0.90) - 0.030));
            d = min(d, standLine(x, y, -0.10, 0.68, -0.10, 0.93) - 0.005);
            d = min(d, standOval(x, y - 0.0, 0.85, 0.17) + 0.012 * sin(x * 23.0 + b * 9.0));
            float u = x * 9.0;
            float v = y * 7.0;
            lamp = exp(-max(max(abs(u - floor(u) - 0.5) / 9.0 / 0.012, abs(v - floor(v) - 0.5) / 7.0 / 0.020) - 1.0, 0.0) * 3.0) * (sin(floor(u) * 12.9 + floor(v) * 78.2 + b * 40.0) >= 0.45 ? 1.0 : 0.0) * (1.0 - (y >= 0.60 ? 1.0 : 0.0)) * (y >= 0.20 ? 1.0 : 0.0) * (1.0 - (s >= 0.42 ? 1.0 : 0.0));
        }
        else if (kind < 28.5)
        {
            // An iceberg, lit from somewhere inside
            x = x * (a > 0.5 ? 1.0 : -1.0);
            float top = 0.93 - 1.9 * abs(x + 0.10) * (-0.10 >= x ? 1.0 : 0.0) - 0.95 * (x + 0.10) * (x >= -0.10 ? 1.0 : 0.0);
            float back = 0.60 - 1.25 * abs(x - 0.36);
            top = max(max(top, back), 0.20 - 0.30 * max(abs(x) - 0.45, 0.0) - 3.0 * max(abs(x) - 0.72, 0.0));
            d = max((y - top) * 0.55, -y) + 0.014 * abs(sin(x * 17.0 + a * 20.0)) + 0.006 * sin(x * 60.0 + y * 25.0);
            float crack = min(abs(x + 0.10 - 0.33 * (0.93 - y) + 0.02 * sin(y * 30.0)), abs(x - 0.36 + 0.28 * (0.60 - y)));
            float band = abs(y - 0.24 - 0.10 * x - 0.03 * sin(x * 9.0 + b * 9.0));
            lamp = (1.0 - (d >= -0.004 ? 1.0 : 0.0)) * (0.08 + 0.30 * exp(-crack / 0.02) + 0.22 * exp(-max(y, 0.0) / 0.10) + 0.18 * exp(-band / 0.012));
        }
        else if (kind < 29.5)
        {
            // A switchback, all hills and trestles
            float track = 0.50 + 0.40 * cos(x * 4.2 + 0.7) * exp(-0.35 * (x + 1.0) * (x >= -1.0 ? 1.0 : 0.0)) + 0.05 * sin(x * 9.0 + a * 6.0);
            track = track * (1.0 - smoothstep(1.15, 1.50, s)) + 0.03;
            d = max(abs(y - track) * 0.55 - 0.012, s - 1.50);
            float u = x * 9.0;
            float v = y * 9.0;
            float post = abs(u - floor(u) - 0.5) / 9.0 - 0.004;
            float cross = min(abs(u - floor(u) - v + floor(v)), abs(u - floor(u) + v - floor(v) - 1.0)) / 9.0 * 0.7 - 0.0028;
            d = min(d, max(max(min(post, cross), y - track), s - 1.45));
            float c = x - 0.45 + 0.9 * b;
            d = min(d, max(abs(c) - 0.16, abs(y - track - 0.045) - 0.025 - 0.010 * sin(c * 60.0)));
            float w = x * 12.0;
            lamp = exp(-sqrt((w - floor(w) - 0.5) * (w - floor(w) - 0.5) / 144.0 + (y - track - 0.012) * (y - track - 0.012)) / 0.010) * (1.0 - (s >= 1.46 ? 1.0 : 0.0));
        }
        else if (kind < 30.5)
        {
            // A bonfire, and people round it
            float stick = min(standLine(x, y, -0.24, 0.0, 0.06, 0.34), standLine(x, y, 0.24, 0.0, -0.06, 0.34)) - 0.016;
            stick = min(stick, min(standLine(x, y, -0.13, 0.0, 0.03, 0.38), standLine(x, y, 0.13, 0.0, -0.04, 0.36)) - 0.014);
            float f = s - 0.62;
            float g = f - 0.20;
            float man = min(min(standLine(f, y, 0.0, 0.10, 0.0, 0.17) - 0.026, sqrt(f * f + (y - 0.225) * (y - 0.225)) - 0.022), min(standLine(f, y, -0.012, 0.10, -0.025, 0.0), standLine(f, y, 0.012, 0.10, 0.025, 0.0)) - 0.010);
            man = min(man, standLine(f, y, 0.0, 0.17, -0.055, 0.24) - 0.008);
            man = min(man, min(min(standLine(g, y, 0.0, 0.08, 0.0, 0.13) - 0.022, sqrt(g * g + (y - 0.175) * (y - 0.175)) - 0.019), standLine(g, y, 0.0, 0.08, 0.0, 0.0) - 0.016));
            d = min(stick, man);
            float sway = x + 0.05 * sin(y * 9.0 + a * 20.0) * y;
            float wide = 0.27 * (1.0 - 0.95 * y) * (0.55 + 0.9 * sqrt(max(y, 0.0) + 0.02)) + 0.09 * (valueNoise(float3(x * 8.0, y * 5.0, 9.0 * a)) - 0.5);
            float torn = valueNoise(float3(x * 13.0, y * 6.0 + 3.0 * b, 5.0)) - 0.75 * y;
            float fire = smoothstep(0.0, 0.07, wide - abs(sway)) * smoothstep(0.02, 0.30, torn) * (y >= 0.0 ? 1.0 : 0.0);
            lamp = fire * (1.15 - 0.75 * y) + 0.16 * exp(-sqrt(x * x + (y - 0.25) * (y - 0.25)) / 0.26);
        }
        else if (kind < 31.5)
        {
            // A giant in stone, one arm up
            x = x * (a > 0.5 ? 1.0 : -1.0);
            s = abs(x);
            d = max(s - 0.17, max(y - 0.16, -y));
            d = min(d, max(s - 0.20, abs(y - 0.165) - 0.014));
            d = min(d, min(standLine(x, y, -0.030, 0.46, -0.050, 0.18), standLine(x, y, 0.030, 0.46, 0.055, 0.18)) - 0.028);
            d = min(d, max(s - 0.062 - 0.05 * max(y - 0.44, 0.0), max(y - 0.70, 0.40 - y)));
            d = min(d, sqrt(x * x + (y - 0.765) * (y - 0.765)) - 0.038);
            d = min(d, standLine(x, y, 0.0, 0.66, 0.0, 0.76) - 0.022);
            d = min(d, standLine(x, y, -0.055, 0.685, 0.055, 0.685) - 0.026);
            d = min(d, min(standLine(x, y, 0.065, 0.68, 0.125, 0.80), standLine(x, y, 0.125, 0.80, 0.105, 0.95)) - 0.019);
            d = min(d, min(standLine(x, y, -0.065, 0.68, -0.130, 0.56), standLine(x, y, -0.130, 0.56, -0.085, 0.46)) - 0.018);
            d = min(d, max(max(-0.040 - x - 0.30 * (0.70 - y), x - 0.02), max(y - 0.70, 0.22 - y)));
            d = min(d, max(abs(x - 0.105) - 0.022, abs(y - 0.965) - 0.012));
            lamp = exp(-sqrt((x - 0.105) * (x - 0.105) * 2.0 + (y - 1.01) * (y - 1.01)) / 0.024) * (0.4 + b);
        }
        return float3(d, lamp, 0.0);
    }

    float3 standPart2(float kind, float x, float y, float a, float b)
    {
        float s = abs(x);
        float d = 9.0;
        float lamp = 0.0;
        if (kind < 32.5)
        {
            // A mill with its chimneys going
            x = x * (a > 0.5 ? 1.0 : -1.0);
            float u = x * 7.0;
            float saw = 0.24 + 0.09 * (u - floor(u));
            d = max(max(-0.62 - x, x - 0.30), max(y - saw, -y));
            d = min(d, max(abs(x - 0.40) - 0.045 + 0.018 * y, max(y - 0.98, -y)));
            d = min(d, max(abs(x - 0.55) - 0.042 + 0.018 * y, max(y - 0.78, -y)));
            d = min(d, min(max(abs(x - 0.40) - 0.036, abs(y - 0.96) - 0.012), max(abs(x - 0.55) - 0.036, abs(y - 0.76) - 0.012)));
            float over = max(y - 0.98, 0.0);
            float px = (x - 0.40 - 0.7 * over) / (0.03 + 0.35 * over);
            float low = max(y - 0.78, 0.0);
            float qx = (x - 0.55 - 0.65 * low) / (0.03 + 0.32 * low);
            float cloud = smoothstep(0.32, 0.60, valueNoise(float3(x * 9.0 - y * 7.0, y * 12.0, 7.0 * a)));
            lamp = 0.36 * cloud * (exp(-px * px) * (y >= 0.98 ? 1.0 : 0.0) * exp(-over * 5.0) + exp(-qx * qx) * (y >= 0.78 ? 1.0 : 0.0) * exp(-low * 5.0));
            float v = y * 11.0;
            float w = x * 14.0;
            lamp = lamp + exp(-max(max(abs(w - floor(w) - 0.5) / 14.0 / 0.018, abs(v - floor(v) - 0.5) / 11.0 / 0.022) - 1.0, 0.0) * 3.0) * (sin(floor(w) * 12.9 + floor(v) * 78.2 + b * 40.0) >= 0.1 ? 1.0 : 0.0) * (1.0 - (y >= 0.182 ? 1.0 : 0.0)) * (x >= -0.57 ? 1.0 : 0.0) * (1.0 - (x >= 0.28 ? 1.0 : 0.0));
        }
        else if (kind < 33.5)
        {
            // A poplar, straight up
            float lean = 0.03 * sin(y * 3.0 + a * 6.0);
            float q = saturate(y / 1.0);
            float wide = 0.125 * sqrt(max(q * (1.0 - q) * 4.0, 0.0)) * (1.12 - 0.55 * q);
            d = max(abs(x - lean) - wide - 0.012 * sin(y * 55.0 + a * 40.0) * sin(x * 70.0) - 0.008 * sin(y * 23.0 + b * 9.0), max(y - 1.0, 0.07 - y)) * 0.9;
            d = min(d, max(abs(x) - 0.014, max(y - 0.2, -y)));
        }
        else if (kind < 34.5)
        {
            // A firework, open
            float q = y - 0.45 - 0.75 * b;
            float r = sqrt(x * x + q * q);
            float big = 0.30 + 0.14 * a;
            float turn = atan2(x, q + 0.0001) / 6.2831853;
            float u = turn * 22.0 + a;
            float v = turn * 13.0 + b;
            float f = abs(u - floor(u) - 0.5) / 22.0 * 6.2831853 * r;
            float g = abs(v - floor(v) - 0.5) / 13.0 * 6.2831853 * r;
            float fall = q + 0.5 * r * r;
            float far = sqrt(x * x + fall * fall);
            lamp = exp(-f / 0.0045) * smoothstep(0.12 * big, big, r) * (1.0 - smoothstep(0.93 * big, big, r)) * 0.8 + 1.2 * exp(-sqrt(f * f + (r - big) * (r - big)) / 0.012);
            lamp = lamp + 0.7 * exp(-g / 0.004) * (1.0 - smoothstep(0.40 * big, 0.55 * big, r)) + 0.20 * exp(-r / 0.13);
            lamp = lamp + 0.35 * exp(-abs(x - 0.03 * sin(y * 9.0)) / 0.004) * (y >= 0.0 ? 1.0 : 0.0) * (1.0 - (q >= 0.0 ? 1.0 : 0.0)) * saturate(y * 1.2);
        }
        else if (kind < 35.5)
        {
            // A camel, one of a string of them
            float t = 0.05 * sin(a * 20.0);
            d = standOval(x, y - 0.58, 0.27, 0.120);
            float hump = (x + 0.02) / 0.17;
            d = min(d, max((y - 0.62 - 0.24 * exp(-hump * hump * 1.6)) * 0.75, max(abs(x + 0.02) - 0.25, 0.56 - y)));
            d = min(d, min(standLine(x, y, 0.20, 0.58, 0.35, 0.51) - 0.062, min(standLine(x, y, 0.35, 0.50, 0.42, 0.62) - 0.044, standLine(x, y, 0.42, 0.62, 0.43, 0.85) - 0.031)));
            d = min(d, min(standOval(x - 0.49, y - 0.86, 0.085, 0.034), standLine(x, y, 0.43, 0.88, 0.425, 0.93) - 0.010));
            d = min(d, min(standLine(x, y, 0.19, 0.54, 0.20 + t, 0.28), standLine(x, y, 0.20 + t, 0.28, 0.17 + 2.0 * t, 0.0)) - 0.022);
            d = min(d, min(standLine(x, y, 0.13, 0.54, 0.13 - t, 0.28), standLine(x, y, 0.13 - t, 0.28, 0.08 - 2.0 * t, 0.0)) - 0.020);
            d = min(d, min(standLine(x, y, -0.20, 0.56, -0.17 + t, 0.28), standLine(x, y, -0.17 + t, 0.28, -0.22 + 2.0 * t, 0.0)) - 0.022);
            d = min(d, min(standLine(x, y, -0.13, 0.54, -0.10 - t, 0.28), standLine(x, y, -0.10 - t, 0.28, -0.14 - 2.0 * t, 0.0)) - 0.020);
            d = min(d, min(standLine(x, y, -0.26, 0.60, -0.30, 0.38) - 0.008, max(abs(abs(x + 0.02) - 0.13) - 0.055, abs(y - 0.60) - 0.075)));
            lamp = exp(-sqrt((x + 0.02) * (x + 0.02) + (y - 0.93) * (y - 0.93)) / 0.014) * (b >= 0.72 ? 1.0 : 0.0);
        }
        else if (kind < 36.5)
        {
            // A viaduct, and now and then a train
            float arch = max(sqrt(x * x + max(y - 0.52, 0.0) * max(y - 0.52, 0.0)) - 0.375, y - 0.90);
            d = max(0.0 - arch, max(y - 0.96, -y));
            d = min(d, max(s - 0.6, abs(y - 0.965) - 0.018));
            d = min(d, max(abs(s - 0.5) - 0.150, abs(y - 0.50) - 0.012));
            float train = (b >= 0.60 ? 1.0 : 0.0);
            d = min(d, max(max(s - 0.485, abs(y - 1.055) - 0.050), 9.0 * (1.0 - train)));
            float w = x * 7.0;
            lamp = train * exp(-max(max(abs(w - floor(w) - 0.5) / 7.0 / 0.042, abs(y - 1.068) / 0.018) - 1.0, 0.0) * 3.0) * (1.0 - (s >= 0.44 ? 1.0 : 0.0));
        }
        else if (kind < 37.5)
        {
            // Hot water going up
            float over = max(y - 0.02, 0.0);
            float wide = 0.030 + 0.16 * over * over + 0.20 * smoothstep(0.55, 1.0, y) * (0.6 + 0.4 * b);
            float px = (x - 0.10 * over * over * (a - 0.5)) / wide;
            float tall = 1.0 - 0.45 * px * px * 0.5;
            float torn = valueNoise(float3(x * 15.0, y * 7.0, 9.0 * a)) * 0.55 + valueNoise(float3(x * 34.0, y * 17.0, 7.0 * b)) * 0.45;
            lamp = exp(-px * px) * smoothstep(0.05, 0.62, torn + 0.30 * (1.0 - y)) * (y >= 0.0 ? 1.0 : 0.0) * (1.0 - smoothstep(tall * 0.80, tall * 1.12, y)) * (1.05 - 0.45 * y);
            lamp = lamp + 0.30 * exp(-abs(x) / 0.12) * exp(-over / 0.05) * (y >= 0.0 ? 1.0 : 0.0);
            d = standOval(x, y, 0.34, 0.055) + 0.010 * sin(x * 33.0 + a * 9.0);
        }
        else if (kind < 38.5)
        {
            // A scarecrow, not managing it
            float t = 0.12 * (a - 0.5);
            x = x - t * y;
            s = abs(x);
            d = max(s - 0.013, max(y - 0.92, -y));
            d = min(d, standLine(x, y, -0.34, 0.66, 0.34, 0.68) - 0.011);
            float rag = 0.030 * abs(sin(x * 30.0 + b * 9.0));
            d = min(d, max(s - 0.10 - 0.10 * (0.70 - y), max(y - 0.71, 0.34 + rag - y)));
            d = min(d, max(max(s - 0.30, 0.08 - s), max(y - 0.71, 0.58 + rag - y)));
            d = min(d, sqrt(x * x + (y - 0.80) * (y - 0.80)) - 0.066);
            d = min(d, max(s - 0.150, abs(y - 0.865 + 0.03 * s) - 0.011));
            d = min(d, max(s - 0.072 + 0.10 * (y - 0.87), max(y - 0.97, 0.86 - y)));
            float p = x - 0.27;
            d = min(d, min(standOval(p, y - 0.735, 0.052, 0.027), min(sqrt((p - 0.045) * (p - 0.045) + (y - 0.765) * (y - 0.765)) - 0.020, standLine(p, y, -0.04, 0.73, -0.10, 0.70) - 0.009)));
            d = min(d, min(standLine(s, y, 0.34, 0.67, 0.385, 0.69), standLine(s, y, 0.34, 0.67, 0.375, 0.64)) - 0.005);
        }
        else if (kind < 39.5)
        {
            // A gate with nothing on either side of it
            d = max(abs(s - 0.30 + 0.05 * y) - 0.030, max(y - 0.90, -y));
            d = min(d, max(s - 0.38, abs(y - 0.70) - 0.022));
            d = min(d, max(s - 0.45, abs(y - 0.885 - 0.10 * s * s) - 0.020));
            d = min(d, max(s - 0.52 + 0.3 * (0.94 - y), abs(y - 0.94 - 0.14 * s * s) - 0.030));
            d = min(d, max(s - 0.028, abs(y - 0.79) - 0.075));
            d = min(d, max(abs(s - 0.30) - 0.048, max(y - 0.05, -y)));
            lamp = exp(-max(max(abs(s - 0.17) / 0.024, abs(y - 0.61) / 0.036) - 1.0, 0.0) * 2.5) * (b >= 0.35 ? 1.0 : 0.0);
            d = min(d, max(abs(s - 0.17) - 0.004, abs(y - 0.665) - 0.03));
        }
        else if (kind < 40.5)
        {
            // A sunflower, its face to you
            float t = 0.10 * (a - 0.5);
            float px = x - t;
            float py = y - 0.80;
            float r = sqrt(px * px + py * py);
            float turn = atan2(py, px);
            d = min(standLine(x, y, 0.0, 0.0, 0.6 * t, 0.40), standLine(x, y, 0.6 * t, 0.40, t, 0.72)) - 0.013;
            d = min(d, r - 0.140 - 0.045 * abs(cos(turn * 8.0 + a * 6.0)));
            d = min(d, standOval(x - 0.10, y - 0.36 - 0.35 * (x - 0.10), 0.100, 0.034));
            d = min(d, standOval(x + 0.09, y - 0.22 + 0.35 * (x + 0.09), 0.095, 0.032));
            lamp = 0.85 * exp(-abs(r - 0.150) / 0.018) * (0.25 + 0.75 * abs(cos(turn * 8.0 + a * 6.0))) + 0.30 * exp(-abs(r - 0.085) / 0.010);
        }
        else if (kind < 41.5)
        {
            // A candle that has been burning for some time
            float high = 0.62 - 0.26 * a;
            d = max(s - 0.075, max(y - high - 0.020 * sin(x * 70.0 + b * 9.0), -y));
            d = min(d, max(abs(x - 0.062) - 0.017, max(y - high, high - 0.17 - 0.10 * b - y)));
            d = min(d, max(abs(x + 0.055) - 0.015, max(y - high, high - 0.09 - 0.12 * a - y)));
            d = min(d, min(standOval(x, y - 0.030, 0.170, 0.034), standOval(x - 0.19, y - 0.05, 0.045, 0.040)));
            d = min(d, max(s - 0.005, abs(y - high - 0.035) - 0.035));
            float py = y - high - 0.115;
            float px = x - 0.018 * sin(9.0 * b) * (py + 0.06) / 0.1;
            float wide = 0.032 * saturate(1.0 - py / 0.090) * saturate((py + 0.070) / 0.045);
            lamp = 1.2 * exp(-max(abs(px) - wide, 0.0) / 0.008) * (0.080 >= abs(py - 0.010) ? 1.0 : 0.0) + 0.30 * exp(-sqrt(x * x + py * py) / 0.060);
        }
        else if (kind < 42.5)
        {
            // A whale going down
            float t = 0.16 * (a - 0.5);
            float p = abs(x - t * y);
            d = max(p - 0.040 - 0.16 * saturate(1.0 - y / 0.62) * saturate(1.0 - y / 0.62), max(y - 0.70, -y));
            d = min(d, standLine(p, y, 0.0, 0.67, 0.24, 0.84) - 0.075 + 0.10 * p);
            d = min(d, standLine(p, y, 0.24, 0.84, 0.45, 0.83) - 0.052 + 0.115 * (p - 0.24) / 0.5);
            d = min(d, standLine(p, y, 0.45, 0.83, 0.50, 0.78) - 0.006);
            lamp = 0.8 * exp(-abs(y - 0.010) / 0.012) * exp(-max(p - 0.20, 0.0) / 0.10) * (y >= 0.0 ? 1.0 : 0.0);
        }
        else if (kind < 43.5)
        {
            // Chessmen, left where they were
            d = max(s - 0.060 - 0.13 * saturate(1.0 - y / 0.55) * saturate(1.0 - y / 0.55), max(y - 0.68, -y));
            d = min(d, max(s - 0.215, abs(y - 0.040) - 0.040));
            d = min(d, max(s - 0.170, abs(y - 0.110) - 0.016));
            d = min(d, max(s - 0.115, abs(y - 0.665) - 0.020));
            float pawn = sqrt(x * x + (y - 0.775) * (y - 0.775)) - 0.105;
            float king = min(max(s - 0.075 - 0.35 * (y - 0.70), abs(y - 0.770) - 0.090), min(max(s - 0.014, abs(y - 0.925) - 0.075), max(s - 0.046, abs(y - 0.940) - 0.014)));
            float tower = max(s - 0.112, max(y - 0.785 - 0.055 * saturate(4.0 * cos(x * 58.0) + 0.5), 0.680 - y));
            d = min(d, a < 0.45 ? pawn : (a < 0.75 ? king : tower));
        }
        else if (kind < 44.5)
        {
            // A street lamp, lit
            d = max(s - 0.011, max(y - 0.80, -y));
            d = min(d, min(max(s - 0.030, abs(y - 0.070) - 0.070), max(s - 0.020, abs(y - 0.180) - 0.012)));
            d = min(d, max(s - 0.075, abs(y - 0.735) - 0.006));
            d = min(d, max(abs(s - 0.040 - 0.28 * (y - 0.80)) - 0.004, abs(y - 0.855) - 0.055));
            d = min(d, max(s - 0.068 + 1.1 * (y - 0.912), max(y - 0.970, 0.910 - y)));
            d = min(d, max(s - 0.005, abs(y - 0.975) - 0.020));
            float py = y - 0.850;
            float r = sqrt(x * x + py * py);
            lamp = 1.2 * exp(-r / 0.022) + 0.28 * exp(-r / 0.110);
        }
        else if (kind < 45.5)
        {
            // A dandelion clock, some of it gone
            float t = 0.16 * (a - 0.5);
            float px = x - t;
            float py = y - 0.79;
            float r = sqrt(px * px + py * py);
            float turn = atan2(py, px);
            d = min(standLine(x, y, 0.0, 0.0, 0.3 * t, 0.42), standLine(x, y, 0.3 * t, 0.42, t, 0.77)) - 0.009;
            d = min(d, r - 0.026);
            float left = saturate(1.0 - 2.2 * saturate(cos(turn - 0.6) - 1.35 + 0.9 * b));
            float spoke = abs(cos(turn * 9.0));
            lamp = left * (0.55 * exp(-abs(r - 0.165) / 0.016) * (0.30 + 0.70 * spoke) + 0.22 * (0.165 >= r ? 1.0 : 0.0) * smoothstep(0.90, 1.0, spoke) + 0.10 * exp(-r / 0.12));
            px = x - t - 0.24 - 0.10 * b;
            py = y - 0.90 - 0.08 * a;
            lamp = lamp + 0.6 * exp(-abs(sqrt(px * px + py * py) - 0.022) / 0.006) * (py >= -0.004 ? 1.0 : 0.0) + 0.4 * exp(-standLine(px, py, 0.0, 0.0, -0.010, -0.055) / 0.004);
        }
        else if (kind < 46.5)
        {
            // A fan of coral
            float p = abs(x - 0.03 * sin(y * 9.0 + a * 6.0));
            d = standLine(p, y, 0.0, 0.0, 0.0, 0.34) - 0.030 + 0.030 * y;
            d = min(d, standLine(p, y, 0.0, 0.18, 0.24, 0.50) - 0.022 + 0.020 * p);
            d = min(d, standLine(p, y, 0.0, 0.34, 0.11, 0.68) - 0.017);
            d = min(d, min(standLine(p, y, 0.24, 0.50, 0.42, 0.62), standLine(p, y, 0.24, 0.50, 0.29, 0.80)) - 0.014);
            d = min(d, min(standLine(p, y, 0.14, 0.37, 0.41, 0.40), standLine(p, y, 0.33, 0.56, 0.41, 0.75)) - 0.012);
            d = min(d, min(standLine(p, y, 0.11, 0.68, 0.18, 0.93), standLine(p, y, 0.11, 0.68, 0.03, 0.96)) - 0.012);
            d = min(d, min(standLine(p, y, 0.26, 0.62, 0.19, 0.76), standLine(p, y, 0.055, 0.51, 0.01, 0.66)) - 0.010);
            d = d + 0.006 * sin(x * 90.0) * sin(y * 90.0);
            lamp = 0.5 * exp(-sqrt((p - 0.42) * (p - 0.42) + (y - 0.62) * (y - 0.62)) / 0.012) + 0.5 * exp(-sqrt((p - 0.18) * (p - 0.18) + (y - 0.93) * (y - 0.93)) / 0.012);
        }
        else if (kind < 47.5)
        {
            // A parasol, and somebody's chair
            float t = 0.30 * (a - 0.5);
            float p = x - t * (y - 0.1);
            float q = y + t * p;
            d = max(abs(p) - 0.009, max(q - 0.93, -y));
            float rib = p / 0.115;
            float hang = 0.030 * abs(sin(rib * 3.14159));
            d = min(d, max(standOval(p, q - 0.60, 0.345, 0.310), 0.63 - hang - q));
            d = min(d, sqrt(p * p + (q - 0.935) * (q - 0.935)) - 0.014);
            float c = x - 0.30;
            d = min(d, min(standLine(c, y, -0.13, 0.0, 0.10, 0.30), standLine(c, y, 0.07, 0.0, -0.12, 0.17)) - 0.007);
            d = min(d, min(standLine(c, y, -0.12, 0.17, -0.03, 0.09), standLine(c, y, -0.03, 0.09, 0.10, 0.30)) - 0.011);
            lamp = 0.35 * (0.0 >= max(standOval(p, q - 0.60, 0.330, 0.295), 0.645 - hang - q) ? 1.0 : 0.0) * (frac(rib * 0.5 + 0.25) >= 0.5 ? 1.0 : 0.0);
        }
        return float3(d, lamp, 0.0);
    }

    float3 standPart3(float kind, float x, float y, float a, float b)
    {
        float s = abs(x);
        float d = 9.0;
        float lamp = 0.0;
        if (kind < 48.5)
        {
            // A teapot, just made
            d = max(standOval(x, y - 0.33, 0.300, 0.270), 0.06 - y);
            d = min(d, max(s - 0.170, abs(y - 0.055) - 0.030));
            d = min(d, max(standOval(x, y - 0.585, 0.150, 0.060), 0.585 - y));
            d = min(d, sqrt(x * x + (y - 0.675) * (y - 0.675)) - 0.030);
            d = min(d, min(standLine(x, y, 0.24, 0.26, 0.40, 0.40) - 0.045, standLine(x, y, 0.40, 0.40, 0.47, 0.60) - 0.028));
            float px = x + 0.33;
            float py = y - 0.36;
            d = min(d, abs(sqrt(px * px + 0.75 * py * py) - 0.130) - 0.022);
            float over = max(y - 0.62, 0.0);
            float reel = x - 0.485 - 0.035 * sin(y * 24.0 + a * 9.0) * saturate(over * 6.0);
            lamp = 0.55 * exp(-reel * reel / (0.00012 + 0.004 * over)) * (y >= 0.62 ? 1.0 : 0.0) * saturate(1.0 - over / 0.42);
            lamp = lamp + 0.40 * exp(-abs(y - 0.34 - 0.03 * sin(x * 42.0)) / 0.008) * (0.0 >= standOval(x, y - 0.33, 0.285, 0.255) ? 1.0 : 0.0);
        }
        else if (kind < 49.5)
        {
            // A straw hive on its bench
            d = max(standOval(x, y - 0.30, 0.270 + 0.012 * sin(y * 70.0), 0.560), 0.26 - y);
            d = min(d, max(s - 0.360, abs(y - 0.235) - 0.022));
            d = min(d, max(abs(s - 0.280 - 0.10 * (0.22 - y)) - 0.017, max(y - 0.22, -y)));
            d = min(d, standLine(x, y, 0.0, 0.84, 0.0, 0.89) - 0.018);
            float py = max(y - 0.30, 0.0);
            lamp = 0.9 * exp(-max(sqrt(x * x + py * py) - 0.036, 0.0) / 0.007) * (y >= 0.262 ? 1.0 : 0.0);
            float px = x - 0.36 - 0.10 * sin(a * 31.0);
            py = y - 0.62 - 0.16 * sin(b * 27.0);
            lamp = lamp + 0.6 * exp(-sqrt(px * px + py * py) / 0.009);
            px = x + 0.38 + 0.08 * sin(b * 41.0);
            py = y - 0.48 - 0.20 * sin(a * 19.0);
            lamp = lamp + 0.6 * exp(-sqrt(px * px + py * py) / 0.009);
        }
        else if (kind < 50.5)
        {
            // A headstone, and not a straight one
            float t = 0.22 * (a - 0.5);
            float p = x - t * y;
            float q = y + t * x;
            float pa = abs(p);
            float stone = max(sqrt(p * p + max(q - 0.52, 0.0) * max(q - 0.52, 0.0)) - 0.230, -y);
            float cross = min(max(pa - 0.050, max(q - 0.96, -y)), max(pa - 0.215, abs(q - 0.700) - 0.048));
            cross = min(cross, abs(sqrt(p * p + (q - 0.700) * (q - 0.700)) - 0.140) - 0.022);
            cross = min(cross, max(pa - 0.150, max(q - 0.140, -y)));
            d = b < 0.55 ? stone : cross;
            d = min(d, standOval(x - 0.03, y, 0.360, 0.050 + 0.02 * a));
            lamp = 0.9 * exp(-sqrt((x - 0.27) * (x - 0.27) + (y - 0.105) * (y - 0.105)) / 0.013) * (a >= 0.62 ? 1.0 : 0.0);
        }
        else if (kind < 51.5)
        {
            // A cat sitting up with its back to nobody
            float p = b < 0.5 ? x : -x;
            d = max(standOval(x, y - 0.27, 0.190, 0.320), -y);
            d = min(d, max(s - 0.105, abs(y - 0.50) - 0.10));
            d = min(d, standOval(x, y - 0.690, 0.140, 0.115));
            d = min(d, standLine(s, y, 0.080, 0.740, 0.112, 0.870) - 0.040 + 0.24 * max(y - 0.740, 0.0));
            d = min(d, min(standLine(p, y, 0.12, 0.030, 0.33, 0.040) - 0.030, standLine(p, y, 0.33, 0.040, 0.42, 0.150) - 0.027));
            d = min(d, min(standLine(p, y, 0.42, 0.150, 0.41, 0.270) - 0.024, standLine(p, y, 0.41, 0.270, 0.34, 0.310) - 0.020));
            lamp = 1.0 * exp(-max(standOval(s - 0.055, y - 0.700, 0.026, 0.017), 0.0) / 0.006) * (a >= 0.25 ? 1.0 : 0.0);
        }
        else if (kind < 52.5)
        {
            // A penguin, waiting
            float p = b < 0.5 ? x : -x;
            d = max(standOval(x, y - 0.38, 0.185, 0.410), -y);
            d = min(d, standOval(p - 0.010, y - 0.810, 0.098, 0.105));
            d = min(d, standLine(p, y, 0.070, 0.820, 0.200, 0.790) - 0.024 + 0.090 * max(p - 0.070, 0.0));
            d = min(d, standLine(s, y, 0.165, 0.590, 0.265, 0.300) - 0.030 + 0.050 * max(0.590 - y, 0.0));
            d = min(d, standOval(s - 0.090, y - 0.016, 0.090, 0.026));
            lamp = 0.42 * (0.0 >= standOval(p - 0.030, y - 0.350, 0.120, 0.290) ? 1.0 : 0.0) + 0.55 * (0.0 >= standOval(p - 0.045, y - 0.700, 0.050, 0.030) ? 1.0 : 0.0);
        }
        else if (kind < 53.5)
        {
            // A meerkat, whose turn it is
            float p = b < 0.5 ? x : -x;
            d = min(standLine(x, y, 0.0, 0.200, 0.0, 0.420) - 0.115, standLine(x, y, 0.0, 0.420, 0.0, 0.740) - 0.078);
            d = min(d, standOval(p - 0.010, y - 0.810, 0.118, 0.098));
            d = min(d, standLine(p, y, 0.070, 0.785, 0.150, 0.765) - 0.042 + 0.200 * max(p - 0.070, 0.0));
            d = min(d, standOval(s - 0.108, y - 0.850, 0.030, 0.030));
            d = min(d, standLine(s, y, 0.055, 0.150, 0.092, 0.010) - 0.038);
            d = min(d, min(standLine(p, y, 0.060, 0.610, 0.150, 0.500), standLine(p, y, 0.150, 0.500, 0.165, 0.420)) - 0.024);
            d = min(d, min(standLine(p, y, -0.060, 0.110, -0.220, 0.020), standLine(p, y, -0.220, 0.020, -0.400, 0.030)) - 0.017);
            lamp = 0.9 * exp(-max(sqrt((p - 0.062) * (p - 0.062) + (y - 0.825) * (y - 0.825)) - 0.012, 0.0) / 0.006) + 0.30 * (0.0 >= standOval(p - 0.045, y - 0.440, 0.050, 0.190) ? 1.0 : 0.0);
        }
        else if (kind < 54.5)
        {
            // A heron who has not moved since breakfast
            float p = b < 0.5 ? x : -x;
            d = min(standLine(p, y, -0.010, 0.0, 0.0, 0.400), standLine(p, y, 0.050, 0.0, 0.040, 0.400)) - 0.009;
            d = min(d, standOval(p + 0.030, y - 0.460 - 0.300 * p, 0.215, 0.088));
            d = min(d, standLine(p, y, -0.180, 0.400, -0.310, 0.310) - 0.024);
            d = min(d, min(standLine(p, y, 0.130, 0.500, 0.215, 0.620) - 0.034, standLine(p, y, 0.215, 0.620, 0.120, 0.740) - 0.026));
            d = min(d, standLine(p, y, 0.120, 0.740, 0.165, 0.880) - 0.023);
            d = min(d, standOval(p - 0.195, y - 0.895, 0.058, 0.032));
            d = min(d, standLine(p, y, 0.240, 0.895, 0.440, 0.865) - 0.015 + 0.050 * max(p - 0.240, 0.0));
            d = min(d, standLine(p, y, 0.160, 0.915, 0.030, 0.900) - 0.007);
            lamp = 0.8 * exp(-max(sqrt((p - 0.212) * (p - 0.212) + (y - 0.902) * (y - 0.902)) - 0.006, 0.0) / 0.005) + 0.5 * exp(-abs(y - 0.012) / 0.007) * exp(-max(s - 0.10, 0.0) / 0.12);
        }
        else if (kind < 55.5)
        {
            // A snowman, in somebody's good hat
            float p = b < 0.5 ? x : -x;
            d = max(sqrt(x * x + (y - 0.200) * (y - 0.200)) - 0.235, -y);
            d = min(d, sqrt(x * x + (y - 0.530) * (y - 0.530)) - 0.165);
            d = min(d, sqrt(x * x + (y - 0.765) * (y - 0.765)) - 0.112);
            d = min(d, min(max(s - 0.092, abs(y - 0.925) - 0.060), max(s - 0.158, abs(y - 0.862) - 0.012)));
            d = min(d, min(standLine(s, y, 0.130, 0.560, 0.360, 0.690), min(standLine(s, y, 0.300, 0.655, 0.330, 0.745), standLine(s, y, 0.300, 0.655, 0.390, 0.640))) - 0.009);
            lamp = 0.9 * exp(-max(standLine(p, y, 0.0, 0.760, 0.135, 0.745) - 0.018 + 0.110 * max(p, 0.0), 0.0) / 0.006);
            lamp = lamp + 0.55 * exp(-max(sqrt((s - 0.040) * (s - 0.040) + (y - 0.800) * (y - 0.800)) - 0.008, 0.0) / 0.005);
            lamp = lamp + 0.45 * exp(-max(max(s - 0.110, abs(y - 0.665 - 0.020 * cos(x * 20.0)) - 0.018), 0.0) / 0.005) + 0.45 * exp(-max(standLine(p, y, 0.065, 0.660, 0.095, 0.500) - 0.018, 0.0) / 0.005);
        }
        else if (kind < 56.5)
        {
            // A pumpkin with a candle in it
            d = min(standOval(x, y - 0.300, 0.160, 0.300), standOval(s - 0.130, y - 0.290, 0.185, 0.280));
            d = min(d, standOval(s - 0.235, y - 0.270, 0.150, 0.235));
            d = max(d, -y);
            d = min(d, min(standLine(x, y, 0.0, 0.560, 0.030, 0.680) - 0.034, standLine(x, y, 0.030, 0.680, 0.100, 0.720) - 0.026));
            float eyes = max(abs(s - 0.140) - 0.75 * (0.460 - y), 0.330 - y);
            float nose = max(s - 0.65 * (0.320 - y), 0.265 - y);
            float grin = max(abs(y - 0.115 - 1.5 * x * x) - 0.045 * saturate(1.0 - s / 0.270) - 0.012 * cos(x * 62.0), s - 0.260);
            float face = min(min(eyes, nose), grin);
            lamp = 1.15 * exp(-max(face, 0.0) / 0.007) + 0.22 * exp(-max(face, 0.0) / 0.060);
        }
        else if (kind < 57.5)
        {
            // A flask of something that has started
            float cone = max(s - 0.050 - 0.40 * saturate(1.0 - y / 0.620) * 0.620, max(y - 0.860, 0.012 - y));
            float bulb = min(max(sqrt(x * x + (y - 0.290) * (y - 0.290)) - 0.265, 0.020 - y), max(s - 0.050, abs(y - 0.680) - 0.180));
            float glass = b < 0.5 ? cone : bulb;
            d = max(glass, -glass - 0.022);
            d = min(d, max(s - 0.075, abs(y - 0.865) - 0.014));
            float level = 0.250 + 0.120 * a + 0.010 * sin(x * 40.0);
            float inside = saturate((-glass - 0.030) / 0.010);
            lamp = inside * (y < level ? 0.42 + 0.35 * exp(-max(level - y, 0.0) / 0.030) : 0.0);
            float px = x - 0.055;
            float py = y - level + 0.080;
            lamp = lamp + 0.6 * inside * exp(-abs(sqrt(px * px + py * py) - 0.032) / 0.006);
            px = x + 0.080;
            py = y - level + 0.140;
            lamp = lamp + 0.6 * inside * exp(-abs(sqrt(px * px + py * py) - 0.022) / 0.006);
            px = x - 0.040 * sin(a * 19.0);
            py = y - 0.940;
            lamp = lamp + 0.7 * exp(-abs(sqrt(px * px + py * py) - 0.024) / 0.006);
        }
        else if (kind < 58.5)
        {
            // A cello, left on its spike
            float p = b < 0.5 ? x : -x;
            d = min(standOval(x, y - 0.235, 0.205, 0.180), standOval(x, y - 0.520, 0.160, 0.140));
            d = min(d, max(s - 0.112, abs(y - 0.380) - 0.110));
            d = min(d, max(s - 0.020, abs(y - 0.760) - 0.150));
            d = min(d, sqrt((p - 0.012) * (p - 0.012) + (y - 0.935) * (y - 0.935)) - 0.034);
            d = min(d, min(max(s - 0.075, abs(y - 0.862) - 0.008), max(s - 0.068, abs(y - 0.895) - 0.008)));
            d = min(d, max(s - 0.007, abs(y - 0.035) - 0.035));
            d = min(d, standLine(p, y, 0.330, 0.020, 0.250, 0.800) - 0.008);
            lamp = 0.65 * exp(-max(standLine(s, y, 0.090, 0.300, 0.072, 0.430) - 0.005, 0.0) / 0.005);
            lamp = lamp + 0.50 * exp(-abs(s - 0.010) / 0.004) * (0.340 >= abs(y - 0.560) ? 1.0 : 0.0) + 0.45 * exp(-max(max(s - 0.050, abs(y - 0.345) - 0.006), 0.0) / 0.004);
        }
        else if (kind < 59.5)
        {
            // An elephant, going the same way as you
            float p = b < 0.5 ? x : -x;
            d = standOval(p + 0.080, y - 0.560, 0.285, 0.225);
            d = min(d, standOval(p - 0.205, y - 0.640, 0.140, 0.150));
            d = min(d, max(abs(abs(p + 0.080) - 0.175) - 0.058, max(y - 0.500, -y)));
            d = min(d, max(abs(abs(p + 0.060) - 0.095) - 0.045, max(y - 0.450, 0.020 - y)));
            d = min(d, min(standLine(p, y, 0.300, 0.600, 0.375, 0.380) - 0.050, standLine(p, y, 0.375, 0.380, 0.385, 0.160) - 0.034));
            d = min(d, standLine(p, y, 0.385, 0.160, 0.450, 0.110) - 0.024);
            d = min(d, min(standLine(p, y, -0.350, 0.620, -0.395, 0.350) - 0.011, standOval(p + 0.397, y - 0.335, 0.018, 0.032)));
            lamp = 0.55 * exp(-abs(standOval(p - 0.110, y - 0.610, 0.105, 0.150)) / 0.008);
            lamp = lamp + 0.80 * exp(-max(standLine(p, y, 0.300, 0.520, 0.440, 0.470) - 0.012, 0.0) / 0.005) + 0.7 * exp(-max(sqrt((p - 0.255) * (p - 0.255) + (y - 0.680) * (y - 0.680)) - 0.008, 0.0) / 0.005);
        }
        else if (kind < 60.5)
        {
            // A tulip, a day from open
            float t = 0.12 * (a - 0.5);
            float px = x - t;
            d = min(standLine(x, y, 0.0, 0.0, 0.3 * t, 0.36), standLine(x, y, 0.3 * t, 0.36, t, 0.66)) - 0.013;
            d = min(d, max(standOval(px, y - 0.790, 0.150, 0.190), y - 0.880 - 0.075 * abs(cos(px * 21.0))));
            d = min(d, standOval(x - 0.080 - 0.24 * y, y - 0.230, 0.036, 0.250));
            d = min(d, standOval(x + 0.070 + 0.20 * y, y - 0.190, 0.034, 0.210));
            lamp = (0.0 >= standOval(px, y - 0.790, 0.138, 0.178) ? 1.0 : 0.0) * (0.55 * exp(-abs(abs(px) - 0.075 * sin(saturate((y - 0.600) / 0.340) * 2.6)) / 0.008) + 0.12);
            lamp = lamp * (0.880 + 0.075 * abs(cos(px * 21.0)) >= y ? 1.0 : 0.0);
        }
        else if (kind < 61.5)
        {
            // A stalagmite, and the next drop
            float high = 0.50 + 0.32 * a;
            float rise = saturate(1.0 - y / high);
            d = max(s - 0.022 - 0.050 * rise - 0.055 * rise * rise * rise * rise + 0.006 * sin(y * 42.0 + b * 6.0), max(y - high, -y));
            float px = abs(x - 0.200 + 0.40 * (b >= 0.5 ? 1.0 : 0.0));
            float low = high * 0.52;
            float slope = saturate(1.0 - y / low);
            d = min(d, max(px - 0.016 - 0.030 * slope - 0.045 * slope * slope * slope + 0.005 * sin(y * 60.0), max(y - low, -y)));
            d = min(d, sqrt(x * x + 1.6 * (y - high) * (y - high)) - 0.024);
            float py = y - high - 0.110;
            lamp = 1.0 * exp(-max(sqrt(x * x + py * py) - 0.011, 0.0) / 0.007) + 0.8 * exp(-max(standLine(x, y, 0.0, high + 0.110, 0.0, high + 0.155) - 0.004, 0.0) / 0.005);
            lamp = lamp + 0.45 * exp(-abs(y - 0.008) / 0.006) * exp(-max(s - 0.12, 0.0) / 0.07) + 0.35 * exp(-max(sqrt(x * x + (y - high) * (y - high)) - 0.020, 0.0) / 0.012);
        }
        else if (kind < 62.5)
        {
            // A stag, listening
            float p = b < 0.5 ? x : -x;
            d = standOval(p + 0.050, y - 0.430, 0.235, 0.110);
            d = min(d, min(standLine(p, y, 0.110, 0.360, 0.120, 0.010), standLine(p, y, 0.165, 0.380, 0.200, 0.010)) - 0.018);
            d = min(d, min(standLine(p, y, -0.215, 0.360, -0.250, 0.190), standLine(p, y, -0.250, 0.190, -0.215, 0.010)) - 0.018);
            d = min(d, min(standLine(p, y, -0.165, 0.340, -0.180, 0.190), standLine(p, y, -0.180, 0.190, -0.150, 0.010)) - 0.018);
            d = min(d, standLine(p, y, 0.130, 0.460, 0.225, 0.640) - 0.058 + 0.110 * max(y - 0.460, 0.0));
            d = min(d, standLine(p, y, 0.220, 0.665, 0.335, 0.620) - 0.040 + 0.100 * max(p - 0.220, 0.0));
            d = min(d, standLine(p, y, 0.200, 0.690, 0.120, 0.710) - 0.017);
            d = min(d, min(standLine(p, y, 0.225, 0.690, 0.150, 0.800), standLine(p, y, 0.150, 0.800, 0.170, 0.970)) - 0.011);
            d = min(d, min(standLine(p, y, 0.150, 0.800, 0.060, 0.900), standLine(p, y, 0.200, 0.730, 0.265, 0.800)) - 0.009);
            d = min(d, min(standLine(p, y, 0.240, 0.690, 0.310, 0.790), standLine(p, y, 0.310, 0.790, 0.290, 0.980)) - 0.011);
            d = min(d, min(standLine(p, y, 0.310, 0.790, 0.400, 0.900), standLine(p, y, 0.300, 0.870, 0.355, 0.960)) - 0.009);
            d = min(d, standLine(p, y, -0.275, 0.460, -0.315, 0.400) - 0.020);
            lamp = 0.8 * exp(-max(sqrt((p - 0.255) * (p - 0.255) + (y - 0.660) * (y - 0.660)) - 0.008, 0.0) / 0.006);
        }
        else if (kind < 63.5)
        {
            // A hare, sitting up to see who that is
            float p = b < 0.5 ? x : -x;
            d = max(standOval(p + 0.050, y - 0.230, 0.190, 0.245), -y);
            d = min(d, standLine(p, y, 0.030, 0.300, 0.080, 0.500) - 0.092);
            d = min(d, standOval(p - 0.115, y - 0.610, 0.112, 0.088));
            d = min(d, max(standOval(p - 0.050 + 0.200 * (y - 0.830), y - 0.830, 0.032, 0.175), 0.660 - y));
            d = min(d, max(standOval(p - 0.115 - 0.080 * (y - 0.830), y - 0.830, 0.032, 0.175), 0.660 - y));
            d = min(d, sqrt((p + 0.245) * (p + 0.245) + (y - 0.100) * (y - 0.100)) - 0.055);
            d = min(d, standLine(p, y, 0.090, 0.400, 0.150, 0.030) - 0.032);
            d = min(d, max(standOval(p - 0.060, y - 0.030, 0.170, 0.040), -y));
            lamp = 0.8 * exp(-max(sqrt((p - 0.150) * (p - 0.150) + (y - 0.630) * (y - 0.630)) - 0.012, 0.0) / 0.006) + 0.22 * (0.0 >= standOval(p + 0.050 - 0.040 + 0.200 * (y - 0.830) - 0.060, y - 0.830, 0.014, 0.130) ? 1.0 : 0.0);
        }
        return float3(d, lamp, 0.0);
    }

    float3 standPart4(float kind, float x, float y, float a, float b)
    {
        float s = abs(x);
        float d = 9.0;
        float lamp = 0.0;
        if (kind < 64.5)
        {
            // An owl on a post, who has the rest of the night
            d = max(s - 0.050 - 0.012 * sin(y * 31.0), abs(y - 0.200) - 0.200);
            d = min(d, standOval(x, y - 0.620, 0.150, 0.235));
            d = min(d, standOval(x, y - 0.820, 0.150, 0.115));
            d = min(d, standLine(s, y, 0.080, 0.860, 0.140, 0.965) - 0.030 + 0.200 * max(y - 0.860, 0.0));
            d = min(d, max(s - 0.055, abs(y - 0.350) - 0.080));
            float eye = sqrt((s - 0.062) * (s - 0.062) + (y - 0.830) * (y - 0.830));
            lamp = 1.0 * exp(-abs(eye - 0.038) / 0.006) * (a >= 0.15 ? 1.0 : 0.0) + 0.7 * exp(-max(eye - 0.016, 0.0) / 0.006) * (a >= 0.15 ? 1.0 : 0.0);
            lamp = lamp + 0.6 * exp(-max(max(s - 0.5 * (y - 0.745), y - 0.790), 0.0) / 0.005) + 0.20 * (sin(y * 62.0 + 6.0 * cos(x * 40.0)) >= 0.55 ? 1.0 : 0.0) * (0.0 >= standOval(x, y - 0.600, 0.095, 0.165) ? 1.0 : 0.0);
        }
        else if (kind < 65.5)
        {
            // A tyrant lizard, out late
            float p = b < 0.5 ? x : -x;
            d = standOval(p + 0.020 , y - 0.520 - 0.250 * p, 0.215, 0.120);
            d = min(d, standLine(p, y, -0.150, 0.500, -0.520, 0.560) - 0.075 - 0.170 * min(p + 0.150, 0.0));
            d = min(d, standLine(p, y, 0.120, 0.580, 0.225, 0.780) - 0.075);
            d = min(d, standLine(p, y, 0.210, 0.860, 0.400, 0.850) - 0.060 + 0.050 * max(p - 0.210, 0.0));
            d = min(d, standLine(p, y, 0.210, 0.790, 0.375, 0.725) - 0.028);
            d = min(d, min(standLine(p, y, 0.150, 0.560, 0.235, 0.520), standLine(p, y, 0.235, 0.520, 0.255, 0.460)) - 0.014);
            d = min(d, min(standLine(p, y, -0.040, 0.470, 0.060, 0.300) - 0.070, standLine(p, y, 0.060, 0.300, -0.030, 0.130) - 0.036));
            d = min(d, min(standLine(p, y, -0.030, 0.130, 0.020, 0.020), standLine(p, y, 0.000, 0.020, 0.110, 0.018)) - 0.022);
            d = min(d, min(standLine(p, y, -0.120, 0.450, -0.150, 0.260) - 0.055, standLine(p, y, -0.150, 0.260, -0.230, 0.130) - 0.030));
            d = min(d, min(standLine(p, y, -0.230, 0.130, -0.190, 0.020), standLine(p, y, -0.200, 0.020, -0.100, 0.018)) - 0.020);
            lamp = 1.0 * exp(-max(sqrt((p - 0.265) * (p - 0.265) + (y - 0.875) * (y - 0.875)) - 0.011, 0.0) / 0.006);
        }
        else if (kind < 66.5)
        {
            // A bear, standing up to be sure
            d = max(standOval(x, y - 0.360, 0.235, 0.330), 0.090 - y);
            d = min(d, standOval(x, y - 0.620, 0.170, 0.190));
            d = min(d, standOval(x, y - 0.840, 0.130, 0.118));
            d = min(d, sqrt((s - 0.105) * (s - 0.105) + (y - 0.935) * (y - 0.935)) - 0.044);
            d = min(d, standLine(s, y, 0.120, 0.200, 0.135, 0.040) - 0.078);
            d = max(d, -y);
            d = min(d, standLine(s, y, 0.150, 0.660, 0.265, 0.420) - 0.055);
            lamp = 0.8 * exp(-max(sqrt((s - 0.045) * (s - 0.045) + (y - 0.865) * (y - 0.865)) - 0.009, 0.0) / 0.006) + 0.30 * (0.0 >= standOval(x, y - 0.800, 0.058, 0.044) ? 1.0 : 0.0);
            lamp = lamp + 0.5 * exp(-max(standOval(x, y - 0.820, 0.022, 0.013), 0.0) / 0.005) + 0.20 * (0.0 >= standOval(x, y - 0.420, 0.120, 0.180) ? 1.0 : 0.0);
        }
        else if (kind < 67.5)
        {
            // A frog, about to say something
            d = max(standOval(x, y - 0.330, 0.285, 0.300), -y);
            d = min(d, standOval(x, y - 0.600, 0.275, 0.165));
            d = min(d, sqrt((s - 0.160) * (s - 0.160) + (y - 0.760) * (y - 0.760)) - 0.092);
            d = min(d, max(standOval(s - 0.300, y - 0.170, 0.150, 0.190), -y));
            d = min(d, standLine(s, y, 0.170, 0.300, 0.150, 0.030) - 0.038);
            d = min(d, min(standLine(s, y, 0.300, 0.020, 0.480, 0.018), standLine(s, y, 0.150, 0.020, 0.230, 0.018)) - 0.020);
            float eye = sqrt((s - 0.160) * (s - 0.160) + (y - 0.765) * (y - 0.765));
            lamp = 0.9 * exp(-abs(eye - 0.056) / 0.007) + 0.6 * exp(-max(standOval(s - 0.160, y - 0.765, 0.036, 0.012), 0.0) / 0.005);
            lamp = lamp + 0.6 * exp(-abs(y - 0.560 - 0.9 * x * x) / 0.006) * (0.225 >= s ? 1.0 : 0.0) + 0.18 * (0.0 >= standOval(x, y - 0.360, 0.150, 0.150 + 0.030 * a) ? 1.0 : 0.0);
        }
        else if (kind < 68.5)
        {
            // A snail, nearly there
            float p = b < 0.5 ? x : -x;
            float ex = p + 0.070;
            float ey = y - 0.440;
            float gone = sqrt(ex * ex + ey * ey);
            d = gone - 0.330;
            d = min(d, max(standLine(p, y, -0.420, 0.030, 0.330, 0.045) - 0.050, -y));
            d = min(d, standLine(p, y, 0.300, 0.080, 0.390, 0.330) - 0.062);
            d = min(d, min(standLine(p, y, 0.380, 0.370, 0.350, 0.560), standLine(p, y, 0.410, 0.370, 0.470, 0.540)) - 0.010);
            d = min(d, min(sqrt((p - 0.350) * (p - 0.350) + (y - 0.570) * (y - 0.570)), sqrt((p - 0.472) * (p - 0.472) + (y - 0.550) * (y - 0.550))) - 0.024);
            float coil = gone / 0.095 - atan2(ey, ex + 0.00001) / 6.2831853;
            lamp = 0.8 * exp(-abs(frac(coil) - 0.5) / 0.070) * (0.300 >= gone ? 1.0 : 0.0);
        }
        else if (kind < 69.5)
        {
            // A pile of books, still being read
            float shelf = floor(y / 0.105);
            float jut = sin(shelf * 2.7 + a * 19.0);
            float broad = 0.225 + 0.050 * sin(shelf * 4.1 + b * 23.0) - 0.008 * shelf;
            float bx = x - 0.045 * jut;
            float rise = y - (shelf + 0.5) * 0.105;
            d = max(abs(bx) - broad, abs(rise) - 0.046);
            d = max(d, max(y - 0.840, -y));
            d = min(d, max(max(abs(x) - 0.130, y - 0.945 + 0.30 * abs(x) * abs(x) * 4.0), 0.835 - y));
            lamp = 0.45 * (0.026 >= abs(rise) ? 1.0 : 0.0) * (abs(bx) >= broad - 0.028 ? 1.0 : 0.0) * (broad - 0.006 >= abs(bx) ? 1.0 : 0.0) * (0.835 >= y ? 1.0 : 0.0) * (y >= 0.0 ? 1.0 : 0.0);
            lamp = lamp + 0.65 * exp(-abs(abs(bx + 0.060 * jut) - 0.050) / 0.004) * (0.036 >= abs(rise) ? 1.0 : 0.0) * (0.835 >= y ? 1.0 : 0.0) * (y >= 0.0 ? 1.0 : 0.0);
            lamp = lamp + 0.5 * exp(-max(abs(x) - 0.004, 0.0) / 0.004) * (y >= 0.845 ? 1.0 : 0.0) * (0.940 >= y ? 1.0 : 0.0);
        }
        else if (kind < 70.5)
        {
            // A gramophone, wound up
            float p = b < 0.5 ? x : -x;
            d = max(abs(p + 0.030) - 0.235, abs(y - 0.120) - 0.095);
            d = min(d, max(abs(p + 0.030) - 0.275, abs(y - 0.022) - 0.022));
            d = min(d, max(abs(p + 0.060) - 0.170, abs(y - 0.232) - 0.010));
            d = min(d, min(standLine(p, y, -0.215, 0.215, -0.240, 0.400), standLine(p, y, -0.240, 0.400, -0.130, 0.440)) - 0.022);
            float t = saturate((p + 0.130 + y - 0.440) / 0.720);
            float off = abs((y - 0.440) - (p + 0.130)) * 0.7071;
            d = min(d, max(off - 0.022 - 0.330 * t * t, max(-(p + 0.130 + y - 0.440), (p + 0.130 + y - 0.440) - 0.720 - 0.5 * off * off) * 0.7071));
            d = min(d, min(standLine(p, y, 0.205, 0.130, 0.290, 0.130), standLine(p, y, 0.290, 0.130, 0.290, 0.060)) - 0.010);
            lamp = 0.6 * exp(-abs(sin(3.1415927 * (off / (0.022 + 0.330 * t * t)) * 1.5)) / 0.110) * (0.022 + 0.330 * t * t >= off ? 1.0 : 0.0) * (t >= 0.10 ? 1.0 : 0.0) * (0.700 >= p + 0.130 + y - 0.440 ? 1.0 : 0.0);
            lamp = lamp + 0.45 * exp(-abs(max(abs(p + 0.030) - 0.190, abs(y - 0.120) - 0.055)) / 0.005);
        }
        else if (kind < 71.5)
        {
            // An hourglass, and it is running
            d = max(s - 0.270, abs(y - 0.030) - 0.030);
            d = min(d, max(s - 0.270, abs(y - 0.940) - 0.030));
            d = min(d, max(abs(s - 0.235) - 0.014, abs(y - 0.485) - 0.440));
            float q = abs(y - 0.485) / 0.425;
            float glass = 0.016 + 0.180 * smoothstep(0.02, 0.75, q);
            d = min(d, max(abs(s - glass) - 0.007, abs(y - 0.485) - 0.425));
            float left = 0.10 + 0.24 * a;
            lamp = 0.8 * (glass - 0.012 >= s ? 1.0 : 0.0) * (y >= 0.485 ? 1.0 : 0.0) * (0.485 + left + 0.25 * s >= y ? 1.0 : 0.0);
            lamp = lamp + 0.8 * (glass - 0.012 >= s ? 1.0 : 0.0) * (y >= 0.060 ? 1.0 : 0.0) * (0.060 + (0.34 - left) * (1.0 - 0.55 * s / 0.180) + 0.030 >= y ? 1.0 : 0.0);
            lamp = lamp + 0.8 * exp(-s / 0.005) * (y >= 0.060 ? 1.0 : 0.0) * (0.485 >= y ? 1.0 : 0.0);
        }
        else if (kind < 72.5)
        {
            // A robot, waiting for the next instruction
            d = max(s - 0.165, abs(y - 0.450) - 0.170);
            d = min(d, max(s - 0.140, abs(y - 0.765) - 0.095));
            d = min(d, max(s - 0.035, abs(y - 0.645) - 0.040));
            d = min(d, min(standLine(x, y, 0.0, 0.850, 0.0, 0.950) - 0.008, sqrt(x * x + (y - 0.960) * (y - 0.960)) - 0.022));
            d = min(d, max(abs(s - 0.080) - 0.045, abs(y - 0.160) - 0.130));
            d = min(d, max(abs(s - 0.095) - 0.075, abs(y - 0.025) - 0.025));
            d = min(d, min(standLine(s, y, 0.170, 0.570, 0.270, 0.440), standLine(s, y, 0.270, 0.440, 0.255, 0.300)) - 0.030);
            d = min(d, abs(sqrt((s - 0.252) * (s - 0.252) + (y - 0.235) * (y - 0.235)) - 0.040) - 0.014);
            d = min(d, max(abs(s - 0.155) - 0.016, abs(y - 0.765) - 0.034));
            lamp = 1.0 * exp(-max(max(abs(s - 0.060) - 0.026, abs(y - 0.790) - 0.020), 0.0) / 0.006) + 0.6 * (0.014 >= abs(y - 0.715) ? 1.0 : 0.0) * (0.080 >= s ? 1.0 : 0.0) * (frac(x * 32.0) >= 0.35 ? 1.0 : 0.0);
            lamp = lamp + 0.45 * exp(-abs(max(s - 0.110, abs(y - 0.470) - 0.095)) / 0.005) + 0.7 * exp(-max(sqrt((x - 0.045) * (x - 0.045) + (y - 0.500) * (y - 0.500)) - 0.018, 0.0) / 0.006) * (b >= 0.4 ? 1.0 : 0.0);
            lamp = lamp + 0.7 * exp(-max(sqrt((x + 0.045) * (x + 0.045) + (y - 0.440) * (y - 0.440)) - 0.018, 0.0) / 0.006) + 0.9 * exp(-max(sqrt(x * x + (y - 0.960) * (y - 0.960)) - 0.012, 0.0) / 0.008) * (a >= 0.5 ? 1.0 : 0.0);
        }
        else if (kind < 73.5)
        {
            // A seahorse, holding on
            float p = b < 0.5 ? x : -x;
            d = standLine(p, y, 0.100, 0.780, 0.255, 0.735) - 0.024;
            d = min(d, sqrt((p - 0.268) * (p - 0.268) + (y - 0.732) * (y - 0.732)) - 0.032);
            d = min(d, standOval(p - 0.050, y - 0.800, 0.095, 0.080));
            d = min(d, standLine(p, y, 0.000, 0.760, -0.080, 0.640) - 0.060);
            d = min(d, standOval(p + 0.020, y - 0.510, 0.130, 0.185));
            d = min(d, standLine(p, y, -0.010, 0.380, -0.060, 0.220) - 0.055 + 0.120 * max(0.380 - y, 0.0));
            d = min(d, min(standLine(p, y, -0.060, 0.220, -0.010, 0.090) - 0.034, standLine(p, y, -0.010, 0.090, 0.090, 0.060) - 0.028));
            d = min(d, min(standLine(p, y, 0.090, 0.060, 0.140, 0.130) - 0.023, standLine(p, y, 0.140, 0.130, 0.080, 0.170) - 0.018));
            d = min(d, max(standOval(p + 0.150, y - 0.500, 0.095, 0.120), -p - 0.225 - 0.012 * sin(y * 90.0)));
            d = min(d, min(standLine(p, y, 0.030, 0.860, 0.010, 0.945), standLine(p, y, 0.050, 0.860, 0.070, 0.940)) - 0.015);
            d = min(d, standLine(p, y, 0.110, 0.0, 0.110 + 0.040 * sin(y * 9.0), 0.330) - 0.012);
            lamp = 0.8 * exp(-max(sqrt((p - 0.075) * (p - 0.075) + (y - 0.815) * (y - 0.815)) - 0.013, 0.0) / 0.006) + 0.40 * exp(-abs(frac(y * 17.0 + 1.2 * p) - 0.5) / 0.090) * (0.0 >= standOval(p + 0.010, y - 0.480, 0.100, 0.200) ? 1.0 : 0.0);
        }
        else if (kind < 74.5)
        {
            // A giraffe, who saw you some time ago
            float p = b < 0.5 ? x : -x;
            d = standOval(p + 0.060, y - 0.470 - 0.250 * p, 0.180, 0.085);
            d = min(d, min(standLine(p, y, 0.075, 0.440, 0.085, 0.010), standLine(p, y, 0.115, 0.450, 0.150, 0.010)) - 0.018);
            d = min(d, min(standLine(p, y, -0.180, 0.400, -0.200, 0.010), standLine(p, y, -0.205, 0.410, -0.255, 0.010)) - 0.018);
            d = min(d, standLine(p, y, 0.080, 0.490, 0.230, 0.880) - 0.070 + 0.105 * max(y - 0.490, 0.0));
            d = min(d, standLine(p, y, 0.225, 0.900, 0.335, 0.855) - 0.036 + 0.110 * max(p - 0.225, 0.0));
            d = min(d, min(standLine(p, y, 0.215, 0.920, 0.205, 0.985), standLine(p, y, 0.240, 0.920, 0.245, 0.985)) - 0.010);
            d = min(d, standLine(p, y, 0.200, 0.910, 0.135, 0.930) - 0.013);
            d = min(d, standLine(p, y, -0.235, 0.440, -0.275, 0.270) - 0.010);
            lamp = 0.8 * exp(-max(standLine(p, y, 0.255, 0.905, 0.255, 0.905) - 0.007, 0.0) / 0.006) + 0.24 * (sin(p * 62.0 + 2.0 * sin(y * 23.0)) * sin(y * 54.0 + 2.0 * sin(p * 31.0)) >= 0.30 ? 1.0 : 0.0) * (-d >= 0.012 ? 1.0 : 0.0) * (y >= 0.380 ? 1.0 : 0.0);
        }
        else if (kind < 75.5)
        {
            // A telephone box, and it is ringing
            d = max(s - 0.190, abs(y - 0.420) - 0.420);
            d = min(d, max(s - 0.215, abs(y - 0.025) - 0.025));
            d = min(d, max(s - 0.210, abs(y - 0.850) - 0.022));
            d = min(d, max(standOval(x, y - 0.870, 0.190, 0.100), 0.860 - y));
            float q = (y - 0.110) / 0.080;
            q = q - floor(q);
            float t = x / 0.095 + 0.5;
            t = t - floor(t);
            lamp = 0.62 * (y >= 0.110 ? 1.0 : 0.0) * (0.750 >= y ? 1.0 : 0.0) * (0.142 >= s ? 1.0 : 0.0) * (q >= 0.10 ? 1.0 : 0.0) * (t >= 0.10 ? 1.0 : 0.0) + 0.95 * (0.016 >= abs(y - 0.798) ? 1.0 : 0.0) * (0.130 >= s ? 1.0 : 0.0);
            lamp = lamp * (0.45 + 0.55 * (a >= 0.25 ? 1.0 : 0.0)) * (1.0 - 0.75 * (b >= 0.55 ? 1.0 : 0.0) * (0.060 >= standLine(x, y, 0.010, 0.520, 0.010, 0.520) ? 1.0 : 0.0)) * (1.0 - 0.75 * (b >= 0.55 ? 1.0 : 0.0) * (0.0 >= max(abs(x - 0.010) - 0.070, abs(y - 0.290) - 0.180) ? 1.0 : 0.0));
        }
        else if (kind < 76.5)
        {
            // A steam train, on its way home
            d = max(max(x - 0.420, -0.300 - x), abs(y - 0.390) - 0.125);
            d = min(d, max(abs(x + 0.370) - 0.130, abs(y - 0.440) - 0.230));
            d = min(d, max(abs(x + 0.370) - 0.165, abs(y - 0.690) - 0.022));
            d = min(d, max(abs(x - 0.320) - 0.036 - 0.10 * max(y - 0.620, 0.0), abs(y - 0.600) - 0.110));
            d = min(d, max(standOval(x - 0.080, y - 0.510, 0.070, 0.090), 0.500 - y));
            d = min(d, max(standOval(x + 0.120, y - 0.510, 0.050, 0.060), 0.500 - y));
            d = min(d, max(max(x - 0.500, -0.520 - x), abs(y - 0.225) - 0.030));
            d = min(d, standLine(x, y, 0.500, 0.200, 0.590, 0.050) - 0.020);
            d = min(d, min(standLine(x, y, -0.360, 0.130, -0.360, 0.130), standLine(x, y, -0.110, 0.130, -0.110, 0.130)) - 0.125);
            d = min(d, min(standLine(x, y, 0.140, 0.130, 0.140, 0.130) - 0.125, min(standLine(x, y, 0.340, 0.075, 0.340, 0.075), standLine(x, y, 0.470, 0.075, 0.470, 0.075)) - 0.070));
            float q = 0.012 * sin(x * 41.0 + a * 9.0) + 0.012 * sin(y * 47.0);
            d = min(d, min(standLine(x, y, 0.250, 0.800, 0.250, 0.800) - 0.050, min(standLine(x, y, 0.120, 0.860, 0.120, 0.860) - 0.072, standLine(x, y, -0.060, 0.910, -0.060, 0.910) - 0.090)) + q);
            lamp = 0.9 * (0.070 >= abs(x + 0.370) ? 1.0 : 0.0) * (0.060 >= abs(y - 0.570) ? 1.0 : 0.0) + 1.1 * exp(-max(standLine(x, y, 0.440, 0.440, 0.440, 0.440) - 0.022, 0.0) / 0.014) + 0.5 * exp(-max(standLine(x, y, -0.240, 0.240, -0.500, 0.240) - 0.006, 0.0) / 0.010);
            lamp = lamp + 0.35 * exp(-abs(min(standLine(x, y, -0.360, 0.130, -0.360, 0.130), min(standLine(x, y, -0.110, 0.130, -0.110, 0.130), standLine(x, y, 0.140, 0.130, 0.140, 0.130))) - 0.085) / 0.005);
        }
        else if (kind < 77.5)
        {
            // Arms, and nobody has seen the rest
            float p = b < 0.5 ? x : -x;
            d = standLine(p, y, 0.020, -0.050, -0.060, 0.300) - 0.088 + 0.070 * max(y, 0.0);
            d = min(d, standLine(p, y, -0.060, 0.300, 0.010, 0.620) - 0.066 + 0.060 * max(y - 0.300, 0.0));
            d = min(d, standLine(p, y, 0.010, 0.620, 0.120, 0.840) - 0.046 + 0.050 * max(y - 0.620, 0.0));
            d = min(d, min(standLine(p, y, 0.120, 0.840, 0.240, 0.890) - 0.034, standLine(p, y, 0.240, 0.890, 0.330, 0.810) - 0.030));
            d = min(d, min(standLine(p, y, 0.330, 0.810, 0.310, 0.700) - 0.026, standLine(p, y, 0.310, 0.700, 0.220, 0.690) - 0.021));
            d = min(d, standLine(p, y, 0.220, 0.690, 0.205, 0.760) - 0.016);
            d = min(d, min(standLine(p, y, -0.330, -0.050, -0.360, 0.200) - 0.052, standLine(p, y, -0.360, 0.200, -0.290, 0.400) - 0.036));
            d = min(d, min(standLine(p, y, -0.290, 0.400, -0.360, 0.510) - 0.026, standLine(p, y, -0.360, 0.510, -0.430, 0.450) - 0.018));
            float q = y * 15.0;
            q = q - floor(q) - 0.5;
            float t = min(standLine(p, y, 0.055, 0.0, -0.018, 0.300), min(standLine(p, y, -0.018, 0.300, 0.045, 0.600), standLine(p, y, 0.045, 0.600, 0.145, 0.805)));
            lamp = 0.75 * exp(-max(sqrt(t * t + q * q / 225.0) - 0.011, 0.0) / 0.005);
        }
        else if (kind < 78.5)
        {
            // A ghost, not very frightening
            float t = 0.030 * sin(y * 8.0 + a * 6.0);
            d = standOval(x - t, y - 0.700, 0.215, 0.250);
            d = min(d, max(max(abs(x - t) - 0.213 - 0.090 * (0.700 - y), y - 0.700), 0.120 + 0.045 * sin(x * 33.0 + b * 6.0) - y));
            d = min(d, standLine(abs(x - t), y, 0.180, 0.560, 0.330, 0.660) - 0.044);
            float q = abs(x - t);
            lamp = 0.95 * exp(-max(standOval(q - 0.075, y - 0.760, 0.030, 0.048), 0.0) / 0.006) + 0.7 * exp(-max(standOval(x - t, y - 0.630, 0.032, 0.038 * a + 0.014), 0.0) / 0.006) + 0.16 * (-d >= 0.0 ? 1.0 : 0.0) * (y >= 0.150 ? 1.0 : 0.0);
        }
        else if (kind < 79.5)
        {
            // A cake with a cherry on it
            d = max(s - 0.200 - 0.240 * y, abs(y - 0.190) - 0.190);
            d = min(d, standOval(x, y - 0.430, 0.330, 0.105));
            d = min(d, standOval(x - 0.010, y - 0.570, 0.255, 0.100));
            d = min(d, standOval(x + 0.010, y - 0.695, 0.170, 0.090));
            d = min(d, standOval(x, y - 0.790, 0.085, 0.070));
            d = min(d, min(standLine(x, y, 0.0, 0.880, 0.0, 0.880) - 0.060, standLine(x, y, 0.010, 0.930, 0.060, 1.010) - 0.007));
            float q = x / (0.200 + 0.240 * y) * 4.5;
            q = q - floor(q) - 0.5;
            lamp = 0.40 * (0.20 >= abs(q) ? 1.0 : 0.0) * (0.325 >= y ? 1.0 : 0.0) * (y >= 0.012 ? 1.0 : 0.0) * (0.190 + 0.240 * y >= s ? 1.0 : 0.0) + 1.0 * (0.050 >= standLine(x, y, 0.0, 0.880, 0.0, 0.880) ? 1.0 : 0.0);
            q = sin(x * 47.0 + a * 40.0) * sin(y * 53.0 + b * 40.0);
            lamp = lamp + 0.55 * (q >= 0.86 ? 1.0 : 0.0) * (-d >= 0.012 ? 1.0 : 0.0) * (y >= 0.390 ? 1.0 : 0.0) * (0.780 >= y ? 1.0 : 0.0);
        }
        return float3(d, lamp, 0.0);
    }

    float3 standPart5(float kind, float x, float y, float a, float b)
    {
        float s = abs(x);
        float d = 9.0;
        float lamp = 0.0;
        if (kind < 80.5)
        {
            // A diver, on the end of a long pipe
            d = standLine(x, y, 0.0, 0.830, 0.0, 0.830) - 0.128;
            d = min(d, max(standOval(x, y - 0.660, 0.205, 0.075), 0.640 - y));
            d = min(d, max(s - 0.150, abs(y - 0.500) - 0.160));
            d = min(d, min(standLine(s, y, 0.160, 0.620, 0.260, 0.470), standLine(s, y, 0.260, 0.470, 0.270, 0.330)) - 0.042);
            d = min(d, standLine(s, y, 0.272, 0.300, 0.272, 0.300) - 0.046);
            d = min(d, standLine(s, y, 0.085, 0.350, 0.110, 0.080) - 0.060);
            d = min(d, max(max(s - 0.215, 0.040 - s), abs(y - 0.035) - 0.035));
            d = min(d, max(abs(x - 0.110 - 0.040 * sin(y * 7.0)) - 0.012 + 0.018 * max(y - 0.880, 0.0), 0.880 - y));
            float q = standLine(x, y, 0.0, 0.820, 0.0, 0.820);
            lamp = 0.8 * exp(-abs(q - 0.072) / 0.006) + 0.55 * (0.058 >= q ? 1.0 : 0.0) + 0.6 * exp(-max(standLine(s, y, 0.108, 0.850, 0.108, 0.850) - 0.010, 0.0) / 0.006) + 0.45 * exp(-abs(y - 0.655) / 0.005) * (0.180 >= s ? 1.0 : 0.0) + 0.4 * (0.020 >= abs(y - 0.470) ? 1.0 : 0.0) * (0.150 >= s ? 1.0 : 0.0);
        }
        else if (kind < 81.5)
        {
            // A ball of wool with its needles in it
            float p = b < 0.5 ? x : -x;
            d = standLine(p, y, 0.0, 0.330, 0.0, 0.330) - 0.330;
            d = min(d, min(standLine(p, y, -0.120, 0.300, 0.330, 0.930), standLine(p, y, 0.120, 0.300, -0.250, 0.980)) - 0.013);
            d = min(d, min(standLine(p, y, 0.330, 0.930, 0.330, 0.930), standLine(p, y, -0.250, 0.980, -0.250, 0.980)) - 0.030);
            d = min(d, max(abs(y - 0.022 - 0.014 * sin(p * 21.0)) - 0.010, max(p - 0.700, -p)));
            float q = standLine(p, y, -0.420, 0.760, -0.420, 0.760);
            float t = standLine(p, y, 0.560, 0.560, 0.560, 0.560);
            float u = standLine(p, y, 0.060, -0.420, 0.060, -0.420);
            float v = (0.640 >= u ? 1.0 : 0.0) * (t >= 0.500 ? 1.0 : 0.0);
            q = (v * u + (1.0 - v) * ((0.500 >= t ? 1.0 : 0.0) * t + (t >= 0.500 ? 1.0 : 0.0) * q)) * 24.0;
            q = q - floor(q) - 0.5;
            lamp = 0.62 * exp(-abs(q) / 0.13) * (0.330 - standLine(p, y, 0.0, 0.330, 0.0, 0.330) >= 0.012 ? 1.0 : 0.0);
        }
        else if (kind < 82.5)
        {
            // A tall clock, ten minutes slow
            d = max(s - 0.185, abs(y - 0.110) - 0.110);
            d = min(d, max(s - 0.205, abs(y - 0.020) - 0.020));
            d = min(d, max(s - 0.125, abs(y - 0.420) - 0.220));
            d = min(d, max(s - 0.170, abs(y - 0.760) - 0.130));
            d = min(d, max(s - 0.195, abs(y - 0.630) - 0.016));
            d = min(d, max(s - 0.195, abs(y - 0.892) - 0.016));
            d = min(d, max(y - 0.990 + 0.40 * abs(s - 0.090), max(s - 0.185, 0.890 - y)));
            d = min(d, standLine(x, y, 0.0, 0.965, 0.0, 0.965) - 0.028);
            float q = standLine(x, y, 0.0, 0.765, 0.0, 0.765);
            float t = a * 6.2831853;
            lamp = 0.62 * (0.108 >= q ? 1.0 : 0.0) * (1.0 - (0.009 >= standLine(x, y, 0.0, 0.765, 0.085 * sin(t), 0.765 + 0.085 * cos(t)) ? 1.0 : 0.0)) * (1.0 - (0.011 >= standLine(x, y, 0.0, 0.765, 0.055 * sin(t * 0.083), 0.765 + 0.055 * cos(t * 0.083)) ? 1.0 : 0.0));
            float u = 0.050 * (2.0 * b - 1.0);
            lamp = lamp + 0.45 * exp(-abs(max(s - 0.085, abs(y - 0.420) - 0.170)) / 0.005) + 0.85 * exp(-max(standLine(x, y, u, 0.330, u, 0.330) - 0.034, 0.0) / 0.006) + 0.5 * exp(-max(standLine(x, y, 0.0, 0.590, u, 0.330) - 0.003, 0.0) / 0.004);
        }
        else if (kind < 83.5)
        {
            // Somebody waiting in the rain, with an umbrella
            float p = b < 0.5 ? x : -x;
            d = max(standOval(p - 0.040, y - 0.745, 0.350, 0.225), 0.745 + 0.030 * abs(sin((p - 0.040) * 13.5)) - y);
            d = min(d, standLine(p, y, 0.040, 0.960, 0.040, 1.000) - 0.008);
            d = min(d, standLine(p, y, 0.040, 0.900, 0.090, 0.420) - 0.009);
            d = min(d, standOval(p + 0.055, y - 0.665, 0.058, 0.070));
            d = min(d, max(abs(p + 0.055) - 0.085 - 0.170 * (0.590 - y), abs(y - 0.375) - 0.215));
            d = min(d, min(standLine(p, y, 0.010, 0.540, 0.070, 0.430), standLine(p, y, 0.070, 0.430, 0.090, 0.470)) - 0.030);
            d = min(d, min(standLine(p, y, -0.100, 0.200, -0.105, 0.030), standLine(p, y, -0.010, 0.200, -0.005, 0.030)) - 0.027);
            d = min(d, min(standLine(p, y, -0.105, 0.020, -0.060, 0.018), standLine(p, y, -0.005, 0.020, 0.045, 0.018)) - 0.020);
            float q = p * 23.0 + y * 3.0 + a * 7.0;
            float t = sin(floor(q) * 12.9898 + a * 78.0) * 43.7;
            t = y * 2.6 + t;
            t = t - floor(t);
            q = q - floor(q) - 0.5;
            lamp = 0.34 * exp(-abs(q) / 0.050) * (0.20 >= t ? 1.0 : 0.0) * (0.470 >= abs(p) ? 1.0 : 0.0) * (1.05 >= y ? 1.0 : 0.0) * (d >= 0.02 ? 1.0 : 0.0) * (1.0 - (0.760 >= y ? 1.0 : 0.0) * (0.350 >= abs(p - 0.040) ? 1.0 : 0.0));
            lamp = lamp + 0.30 * exp(-abs(standOval(p - 0.040, y - 0.745, 0.140, 0.205)) / 0.006) * (y >= 0.775 ? 1.0 : 0.0);
        }
        else if (kind < 84.5)
        {
            // A cow, thinking about it
            float p = b < 0.5 ? x : -x;
            d = max(standOval(p + 0.030, y - 0.500, 0.370, 0.255), y - 0.690);
            d = min(d, max(max(p - 0.270, -0.330 - p), abs(y - 0.570) - 0.120));
            d = min(d, min(standLine(p, y, 0.200, 0.420, 0.200, 0.020), standLine(p, y, 0.120, 0.400, 0.110, 0.020)) - 0.034);
            d = min(d, min(standLine(p, y, -0.290, 0.450, -0.300, 0.020), standLine(p, y, -0.210, 0.400, -0.200, 0.020)) - 0.034);
            d = min(d, standLine(p, y, 0.250, 0.590, 0.350, 0.690) - 0.105);
            d = min(d, standLine(p, y, 0.370, 0.750, 0.480, 0.600) - 0.078 + 0.120 * max(p - 0.370, 0.0));
            d = min(d, min(standLine(p, y, 0.380, 0.820, 0.430, 0.850), standLine(p, y, 0.430, 0.850, 0.420, 0.920)) - 0.013);
            d = min(d, standLine(p, y, 0.320, 0.790, 0.230, 0.800) - 0.026);
            d = min(d, standOval(p + 0.120, y - 0.310, 0.075, 0.060));
            d = min(d, min(standLine(p, y, -0.350, 0.660, -0.400, 0.380) - 0.011, standLine(p, y, -0.402, 0.350, -0.402, 0.350) - 0.026));
            float q = standOval(p + 0.180 - 0.200 * a, y - 0.600, 0.120, 0.085) + 0.018 * sin(p * 33.0) + 0.014 * sin(y * 47.0);
            float t = standOval(p - 0.170 - 0.060 * b, y - 0.540, 0.085, 0.100) + 0.018 * sin(p * 41.0 + 2.0);
            lamp = 0.34 * (0.0 >= min(q, t) ? 1.0 : 0.0) * (-d >= 0.008 ? 1.0 : 0.0) + 0.8 * exp(-max(standLine(p, y, 0.395, 0.770, 0.395, 0.770) - 0.009, 0.0) / 0.006);
        }
        else if (kind < 85.5)
        {
            // A swan, on her own water
            float p = b < 0.5 ? x : -x;
            d = max(standOval(p + 0.080, y - 0.170, 0.370, 0.210), -y);
            d = min(d, standLine(p, y, -0.330, 0.240, -0.500, 0.360) - 0.050 - 0.200 * min(p + 0.330, 0.0));
            d = min(d, max(standOval(p + 0.130 + 0.500 * (y - 0.400), y - 0.400, 0.250, 0.170), 0.012 * sin(p * 55.0) + 0.180 - y));
            d = min(d, standLine(p, y, 0.190, 0.190, 0.310, 0.400) - 0.070 + 0.080 * max(y - 0.190, 0.0));
            d = min(d, min(standLine(p, y, 0.310, 0.400, 0.260, 0.600) - 0.048, standLine(p, y, 0.260, 0.600, 0.200, 0.760) - 0.042));
            d = min(d, min(standLine(p, y, 0.200, 0.760, 0.220, 0.880) - 0.038, standLine(p, y, 0.220, 0.880, 0.300, 0.920) - 0.038));
            d = min(d, standOval(p - 0.315, y - 0.910, 0.070, 0.050));
            d = min(d, standLine(p, y, 0.360, 0.895, 0.450, 0.850) - 0.024 + 0.120 * max(p - 0.360, 0.0));
            float q = (p + 0.500 * (y - 0.400)) * 16.0;
            q = q - floor(q) - 0.5;
            lamp = 0.8 * exp(-max(standLine(p, y, 0.335, 0.920, 0.335, 0.920) - 0.008, 0.0) / 0.006) + 0.32 * exp(-abs(q) / 0.12) * (0.0 >= standOval(p + 0.130 + 0.500 * (y - 0.400), y - 0.400, 0.220, 0.140) ? 1.0 : 0.0) + 0.5 * exp(-max(standLine(p, y, 0.370, 0.890, 0.440, 0.852) - 0.010, 0.0) / 0.005);
        }
        else if (kind < 86.5)
        {
            // Somebody fishing from a boat, by lamplight
            float p = b < 0.5 ? x : -x;
            d = max(max(standOval(p, y - 0.170, 0.520, 0.190), y - 0.170), -y);
            d = min(d, min(standLine(p, y, 0.420, 0.160, 0.530, 0.215), standLine(p, y, -0.420, 0.160, -0.510, 0.205)) - 0.020);
            d = min(d, standLine(p, y, -0.160, 0.180, -0.110, 0.400) - 0.070);
            d = min(d, standLine(p, y, -0.075, 0.500, -0.075, 0.500) - 0.052);
            d = min(d, max(abs(p + 0.075) - 0.105, abs(y - 0.540) - 0.010));
            d = min(d, max(abs(p + 0.080) - 0.052, abs(y - 0.575) - 0.032));
            d = min(d, standLine(p, y, -0.110, 0.390, 0.050, 0.330) - 0.024);
            d = min(d, standLine(p, y, -0.130, 0.200, 0.060, 0.230) - 0.036);
            d = min(d, standLine(p, y, 0.030, 0.310, 0.600, 0.820) - 0.009 + 0.008 * max(p, 0.0));
            d = min(d, standLine(p, y, 0.600, 0.820, 0.610, 0.060) - 0.003);
            d = min(d, min(standLine(p, y, -0.420, 0.160, -0.420, 0.560), standLine(p, y, -0.420, 0.560, -0.340, 0.560)) - 0.010);
            d = min(d, max(abs(p + 0.340) - 0.030, abs(y - 0.485) - 0.040));
            float q = standLine(p, y, -0.340, 0.485, -0.340, 0.485);
            lamp = 1.2 * exp(-max(q - 0.024, 0.0) / 0.020) + 0.22 * exp(-q / 0.120) + 0.7 * exp(-max(standLine(p, y, 0.610, 0.050, 0.610, 0.050) - 0.012, 0.0) / 0.006);
        }
        else if (kind < 87.5)
        {
            // A dragon, breathing out
            float p = b < 0.5 ? x : -x;
            d = max(standOval(p + 0.150, y - 0.060, 0.330, 0.260), -y);
            d = min(d, standLine(p, y, 0.000, 0.140, 0.200, 0.450) - 0.115 + 0.090 * max(y - 0.140, 0.0));
            d = min(d, standLine(p, y, 0.200, 0.450, 0.120, 0.740) - 0.078 + 0.070 * max(y - 0.450, 0.0));
            d = min(d, standLine(p, y, 0.130, 0.790, 0.330, 0.790) - 0.056 + 0.110 * max(p - 0.130, 0.0));
            d = min(d, standLine(p, y, 0.150, 0.740, 0.310, 0.680) - 0.022);
            d = min(d, min(standLine(p, y, 0.110, 0.820, -0.030, 0.950), standLine(p, y, 0.160, 0.830, 0.060, 0.990)) - 0.017 + 0.070 * max(y - 0.850, 0.0));
            d = min(d, standLine(p, y, -0.400, 0.080, -0.640, 0.170) - 0.040 - 0.110 * min(p + 0.400, 0.0) - 0.200 * max(-p - 0.600, 0.0));
            d = min(d, min(standLine(p, y, -0.080, 0.260, -0.280, 0.900) - 0.018, standLine(p, y, -0.280, 0.900, -0.660, 0.640) - 0.012));
            float q = max((p + 0.080) * 0.954 + (y - 0.260) * 0.298, 0.825 * (y - 0.900) - 0.565 * (p + 0.280));
            float t = 0.250 * (y - 0.260) * -3.350 - (p + 0.080) * 0.548 + 0.055 * abs(sin(p * 16.5 + 0.4));
            d = min(d, max(q, t));
            q = sin(y * 52.0);
            d = min(d, max(standLine(p, y, 0.060, 0.330, 0.060, 0.700) - 0.052 - 0.018 * q, 0.300 - y));
            t = max(p - 0.330, 0.0);
            float u = 0.725 + 0.012 * sin(p * 38.0 + a * 9.0);
            lamp = 0.9 * exp(-max(standLine(p, y, 0.235, 0.808, 0.235, 0.808) - 0.010, 0.0) / 0.006) + 1.3 * (a >= 0.30 ? 1.0 : 0.0) * (p >= 0.330 ? 1.0 : 0.0) * exp(-max(abs(y - u) - 0.016 - 0.260 * t, 0.0) / 0.016) * exp(-t / 0.130);
        }
        else if (kind < 88.5)
        {
            // A kangaroo with somebody in her pocket
            float p = b < 0.5 ? x : -x;
            d = standLine(p, y, -0.080, 0.280, 0.050, 0.580) - 0.140 + 0.210 * max(y - 0.300, 0.0);
            d = min(d, standOval(p + 0.075, y - 0.225, 0.155, 0.170));
            d = min(d, standLine(p, y, 0.060, 0.580, 0.140, 0.780) - 0.052);
            d = min(d, standOval(p - 0.175, y - 0.805, 0.080, 0.052));
            d = min(d, standLine(p, y, 0.200, 0.795, 0.300, 0.765) - 0.030);
            d = min(d, min(standLine(p, y, 0.130, 0.840, 0.080, 0.985), standLine(p, y, 0.165, 0.845, 0.160, 1.000)) - 0.020);
            d = min(d, min(standLine(p, y, 0.090, 0.570, 0.200, 0.470) - 0.026, standLine(p, y, 0.200, 0.470, 0.260, 0.520) - 0.018));
            d = min(d, min(standLine(p, y, -0.170, 0.150, -0.110, 0.030) - 0.038, standLine(p, y, -0.110, 0.028, 0.190, 0.024) - 0.028));
            d = min(d, min(standLine(p, y, -0.170, 0.210, -0.360, 0.070) - 0.060, standLine(p, y, -0.360, 0.065, -0.660, 0.026) - 0.036 - 0.060 * min(p + 0.360, 0.0)));
            d = min(d, min(standOval(p - 0.125, y - 0.385, 0.056, 0.044), min(standLine(p, y, 0.110, 0.410, 0.090, 0.480), standLine(p, y, 0.135, 0.415, 0.140, 0.485)) - 0.012));
            lamp = 0.8 * exp(-max(standLine(p, y, 0.195, 0.820, 0.195, 0.820) - 0.009, 0.0) / 0.006) + 0.7 * exp(-max(standLine(p, y, 0.145, 0.392, 0.145, 0.392) - 0.006, 0.0) / 0.005) + 0.45 * exp(-abs(standOval(p - 0.070, y - 0.330, 0.110, 0.080)) / 0.005) * (0.330 >= y ? 1.0 : 0.0);
        }
        else if (kind < 89.5)
        {
            // A wizard, in the middle of something
            float p = b < 0.5 ? x : -x;
            d = max(abs(p) - 0.085 - 0.250 * (0.620 - y), abs(y - 0.310) - 0.310);
            d = min(d, standLine(p, y, 0.015, 0.660, 0.015, 0.660) - 0.066);
            d = min(d, max(abs(p - 0.010) - 0.200, abs(y - 0.705) - 0.013));
            float q = p - 0.010 + 0.500 * max(y - 0.850, 0.0);
            d = min(d, max(abs(q) - 0.108 * (1.0 - (y - 0.700) / 0.330), max(0.700 - y, y - 1.030)));
            d = min(d, max(standLine(p, y, 0.050, 0.530, 0.300, 0.520) - 0.036 - 0.110 * max(p - 0.080, 0.0), p - 0.290));
            d = min(d, standLine(p, y, 0.330, 0.000, 0.330, 0.840) - 0.012);
            d = min(d, standLine(p, y, 0.330, 0.510, 0.330, 0.510) - 0.027);
            d = min(d, min(standLine(p, y, 0.330, 0.840, 0.285, 0.900), standLine(p, y, 0.330, 0.840, 0.375, 0.900)) - 0.012);
            q = standLine(p, y, 0.330, 0.920, 0.330, 0.920);
            lamp = 1.3 * exp(-max(q - 0.028, 0.0) / 0.016) + 0.30 * exp(-abs(q - 0.105 - 0.050 * a) / 0.008) * (sin((p - 0.330) * 60.0) * sin((y - 0.920) * 60.0) + 0.45 >= 0.10 ? 1.0 : 0.0);
            lamp = lamp + 0.42 * (0.075 >= abs(p - 0.045) + 0.300 * abs(y - 0.540) ? 1.0 : 0.0) * (0.620 >= y ? 1.0 : 0.0) * (y >= 0.400 ? 1.0 : 0.0) + 0.8 * (sin(p * 44.0 + a * 30.0) * sin(y * 39.0 + b * 30.0) >= 0.930 ? 1.0 : 0.0) * (-d >= 0.012 ? 1.0 : 0.0) * (0.420 >= y ? 1.0 : 0.0);
        }
        else if (kind < 90.5)
        {
            // A wishing well
            d = max(s - 0.255, abs(y - 0.140) - 0.140);
            d = min(d, max(s - 0.290, abs(y - 0.300) - 0.022));
            d = min(d, max(abs(s - 0.225) - 0.018, abs(y - 0.530) - 0.230));
            d = min(d, max(y - 0.985 + 0.640 * s, max(0.735 - y, s - 0.380)));
            d = min(d, standLine(x, y, -0.225, 0.610, 0.225, 0.610) - 0.022);
            d = min(d, min(standLine(x, y, 0.225, 0.610, 0.320, 0.610), standLine(x, y, 0.320, 0.610, 0.320, 0.530)) - 0.011);
            float u = 0.450 + 0.080 * (a - 0.5);
            d = min(d, max(s - 0.005, max(u - y, y - 0.610)));
            d = min(d, max(s - 0.044 - 0.200 * (y - u + 0.040), abs(y - u + 0.040) - 0.042));
            float q = y / 0.070;
            float t = x / 0.130 + 0.5 * floor(q) - floor(0.5 * floor(q));
            q = q - floor(q);
            t = t - floor(t);
            lamp = 0.30 * (0.275 >= y ? 1.0 : 0.0) * (0.250 >= s ? 1.0 : 0.0) * (1.0 - (q >= 0.10 ? 1.0 : 0.0) * (t >= 0.07 ? 1.0 : 0.0)) + 0.95 * exp(-max(y - 0.322, 0.0) / 0.055) * (y >= 0.322 ? 1.0 : 0.0) * (0.205 >= s ? 1.0 : 0.0);
            lamp = lamp + 0.24 * (0.20 >= abs(sin((y - 0.735) * 62.0)) ? 1.0 : 0.0) * (y >= 0.740 ? 1.0 : 0.0) * (-d >= 0.010 ? 1.0 : 0.0);
        }
        else if (kind < 91.5)
        {
            // A grand piano, and somebody who can play it
            float p = b < 0.5 ? x : -x;
            d = max(abs(p - 0.150) - 0.340, abs(y - 0.355) - 0.048);
            d = min(d, standLine(p, y, -0.140, 0.415, 0.450, 0.860) - 0.015);
            d = min(d, standLine(p, y, 0.300, 0.400, 0.300, 0.740) - 0.007);
            d = min(d, min(standLine(p, y, -0.120, 0.310, -0.130, 0.020), standLine(p, y, 0.420, 0.310, 0.430, 0.020)) - 0.021);
            d = min(d, min(standLine(p, y, 0.140, 0.310, 0.150, 0.060) - 0.010, max(abs(p - 0.140) - 0.045, abs(y - 0.050) - 0.012)));
            d = min(d, standLine(p, y, -0.080, 0.410, -0.030, 0.530) - 0.010);
            d = min(d, max(abs(p + 0.420) - 0.085, abs(y - 0.215) - 0.018));
            d = min(d, min(standLine(p, y, -0.480, 0.210, -0.495, 0.010), standLine(p, y, -0.360, 0.210, -0.345, 0.010)) - 0.011);
            d = min(d, standLine(p, y, -0.430, 0.270, -0.380, 0.520) - 0.062);
            d = min(d, standLine(p, y, -0.345, 0.655, -0.345, 0.655) - 0.056);
            d = min(d, standLine(p, y, -0.375, 0.700, -0.440, 0.640) - 0.022);
            d = min(d, min(standLine(p, y, -0.375, 0.510, -0.290, 0.410), standLine(p, y, -0.290, 0.410, -0.190, 0.425)) - 0.022);
            d = min(d, min(standLine(p, y, -0.420, 0.255, -0.260, 0.255) - 0.036, standLine(p, y, -0.255, 0.250, -0.235, 0.040) - 0.025));
            d = min(d, min(standLine(p, y, -0.235, 0.022, -0.170, 0.022) - 0.020, standLine(p, y, -0.470, 0.260, -0.540, 0.100) - 0.022));
            d = min(d, max(abs(p - 0.060) - 0.012, abs(y - 0.455) - 0.050));
            lamp = 1.2 * exp(-max(standOval(p - 0.060, y - 0.535, 0.011, 0.026), 0.0) / 0.012) + 0.7 * (0.055 >= abs(p + 0.130) ? 1.0 : 0.0) * (0.010 >= abs(y - 0.392) ? 1.0 : 0.0) + 0.4 * exp(-abs(standLine(p, y, 0.000, 0.480, 0.420, 0.795)) / 0.005);
        }
        else if (kind < 92.5)
        {
            // A flamingo, on the leg it likes
            float p = b < 0.5 ? x : -x;
            d = standLine(p, y, 0.000, 0.000, 0.010, 0.420) - 0.012;
            d = min(d, standLine(p, y, 0.000, 0.012, 0.075, 0.012) - 0.012);
            d = min(d, min(standLine(p, y, -0.020, 0.430, -0.150, 0.300), standLine(p, y, -0.150, 0.300, 0.000, 0.225)) - 0.011);
            d = min(d, standOval(p + 0.050, y - 0.510, 0.205, 0.108));
            d = min(d, standLine(p, y, -0.180, 0.520, -0.330, 0.440) - 0.036 - 0.100 * min(p + 0.180, 0.0));
            d = min(d, min(standLine(p, y, 0.090, 0.540, 0.190, 0.630) - 0.038, standLine(p, y, 0.190, 0.630, 0.190, 0.710) - 0.030));
            d = min(d, min(standLine(p, y, 0.190, 0.710, 0.080, 0.810) - 0.028, standLine(p, y, 0.080, 0.810, 0.090, 0.910) - 0.026));
            d = min(d, min(standLine(p, y, 0.090, 0.910, 0.150, 0.955) - 0.027, standLine(p, y, 0.150, 0.955, 0.205, 0.930) - 0.036));
            d = min(d, min(standLine(p, y, 0.225, 0.920, 0.275, 0.880) - 0.022, standLine(p, y, 0.275, 0.880, 0.268, 0.825) - 0.014));
            float q = (p + 0.700 * y) * 20.0;
            q = q - floor(q) - 0.5;
            lamp = 0.42 * exp(-abs(q) / 0.12) * (0.0 >= standOval(p + 0.080, y - 0.520, 0.170, 0.080) ? 1.0 : 0.0) + 0.9 * exp(-max(standLine(p, y, 0.195, 0.943, 0.195, 0.943) - 0.008, 0.0) / 0.006);
        }
        else if (kind < 93.5)
        {
            // A wolf, and what it has to say
            float p = b < 0.5 ? x : -x;
            d = standLine(p, y, -0.080, 0.180, 0.030, 0.480) - 0.145 + 0.120 * max(y - 0.180, 0.0);
            d = min(d, standOval(p + 0.110, y - 0.150, 0.165, 0.150));
            d = min(d, standLine(p, y, 0.035, 0.480, 0.070, 0.700) - 0.092 + 0.090 * max(y - 0.480, 0.0));
            d = min(d, standLine(p, y, 0.080, 0.740, 0.150, 0.830) - 0.062);
            d = min(d, min(standLine(p, y, 0.150, 0.840, 0.205, 0.970) - 0.022, standLine(p, y, 0.180, 0.810, 0.255, 0.900) - 0.017));
            d = min(d, min(standLine(p, y, 0.050, 0.780, -0.055, 0.800), standLine(p, y, 0.060, 0.750, -0.040, 0.745)) - 0.024 - 0.120 * min(p - 0.050, 0.0));
            d = min(d, min(standLine(p, y, 0.090, 0.420, 0.110, 0.030), standLine(p, y, 0.030, 0.380, 0.040, 0.030)) - 0.034);
            d = min(d, min(standLine(p, y, 0.110, 0.022, 0.150, 0.020), standLine(p, y, -0.080, 0.022, -0.020, 0.020)) - 0.022);
            d = min(d, min(standLine(p, y, -0.220, 0.070, -0.420, 0.050) - 0.052, standLine(p, y, -0.420, 0.050, -0.540, 0.090) - 0.034));
            float q = standLine(p, y, 0.240, 0.960, 0.240, 0.960);
            float t = q * 13.0 - a;
            t = t - floor(t) - 0.5;
            lamp = 0.62 * exp(-abs(t) / 0.090) * (q >= 0.055 ? 1.0 : 0.0) * exp(-q / 0.200) * (0.420 * (0.500 * (p - 0.240) + 0.866 * (y - 0.960)) >= abs(0.866 * (p - 0.240) - 0.500 * (y - 0.960)) ? 1.0 : 0.0) + 0.7 * exp(-max(standLine(p, y, 0.125, 0.825, 0.125, 0.825) - 0.008, 0.0) / 0.006);
        }
        else if (kind < 94.5)
        {
            // A house up a tree
            d = max(abs(x - 0.018 * sin(y * 8.0)) - 0.064 - 0.300 * max(0.140 - y, 0.0), abs(y - 0.250) - 0.250);
            d = min(d, max(s - 0.310, abs(y - 0.455) - 0.018));
            d = min(d, standLine(s, y, 0.050, 0.280, 0.240, 0.440) - 0.015);
            d = min(d, max(s - 0.190, abs(y - 0.590) - 0.130));
            d = min(d, max(y - 0.915 + 0.700 * s, max(0.715 - y, s - 0.255)));
            float q = 0.018 * sin(x * 43.0 + a * 9.0) + 0.018 * sin(y * 39.0 + b * 9.0);
            d = min(d, min(standLine(x, y, -0.330, 0.790, -0.330, 0.790) - 0.155, min(standLine(x, y, 0.340, 0.750, 0.340, 0.750) - 0.140, standLine(x, y, 0.220, 0.930, 0.220, 0.930) - 0.130)) + q);
            d = min(d, min(standLine(x, y, -0.170, 0.960, -0.170, 0.960) - 0.130, standLine(x, y, 0.030, 1.000, 0.030, 1.000) - 0.100) + q);
            float t = y / 0.056;
            t = t - floor(t) - 0.5;
            d = min(d, max(max(abs(x + 0.250) - 0.045, y - 0.450), min(abs(abs(x + 0.250) - 0.040) - 0.007, abs(t) * 0.056 - 0.006)));
            d = min(d, standLine(x, y, 0.280, 0.440, 0.280, 0.360) - 0.004);
            d = min(d, standLine(x, y, 0.280, 0.330, 0.280, 0.330) - 0.028);
            float u = max(abs(x - 0.085) - 0.050, abs(y - 0.610) - 0.050);
            lamp = 1.0 * (0.0 >= u ? 1.0 : 0.0) * (abs(x - 0.085) >= 0.007 ? 1.0 : 0.0) * (abs(y - 0.610) >= 0.007 ? 1.0 : 0.0) + 0.75 * (0.042 >= abs(x + 0.080) ? 1.0 : 0.0) * (0.085 >= abs(y - 0.560) ? 1.0 : 0.0) * (b >= 0.35 ? 1.0 : 0.0) + 1.1 * exp(-max(standLine(x, y, 0.280, 0.330, 0.280, 0.330) - 0.016, 0.0) / 0.012);
        }
        else if (kind < 95.5)
        {
            // Somebody in a tall hat on a taller bicycle
            float p = b < 0.5 ? x : -x;
            float q = standLine(p, y, 0.080, 0.270, 0.080, 0.270);
            d = abs(q - 0.255) - 0.013;
            float t = min(min(abs(p - 0.080), abs(y - 0.270)), 0.7071 * min(abs(p - 0.080 - y + 0.270), abs(p - 0.080 + y - 0.270)));
            d = min(d, max(t - 0.0035, q - 0.255));
            d = min(d, q - 0.024);
            d = min(d, abs(standLine(p, y, -0.370, 0.085, -0.370, 0.085) - 0.073) - 0.011);
            d = min(d, min(standLine(p, y, 0.070, 0.560, -0.200, 0.440), standLine(p, y, -0.200, 0.440, -0.370, 0.085)) - 0.013);
            d = min(d, min(standLine(p, y, 0.080, 0.270, 0.095, 0.610) - 0.011, standLine(p, y, 0.095, 0.610, 0.170, 0.640) - 0.011));
            d = min(d, standOval(p + 0.040, y - 0.565, 0.070, 0.022));
            d = min(d, min(standLine(p, y, -0.030, 0.600, 0.130, 0.480) - 0.034, standLine(p, y, 0.130, 0.480, 0.100, 0.290) - 0.024));
            d = min(d, standLine(p, y, -0.030, 0.620, 0.030, 0.800) - 0.056);
            d = min(d, min(standLine(p, y, 0.035, 0.790, 0.100, 0.690), standLine(p, y, 0.100, 0.690, 0.165, 0.655)) - 0.019);
            d = min(d, standLine(p, y, -0.060, 0.600, -0.150, 0.520) - 0.024);
            d = min(d, standLine(p, y, 0.060, 0.905, 0.060, 0.905) - 0.046);
            d = min(d, min(max(abs(p - 0.055) - 0.072, abs(y - 0.942) - 0.008), max(abs(p - 0.052) - 0.042, abs(y - 0.990) - 0.050)));
            lamp = 1.2 * exp(-max(standLine(p, y, 0.215, 0.590, 0.215, 0.590) - 0.016, 0.0) / 0.014) + 0.35 * exp(-standLine(p, y, 0.215, 0.590, 0.215, 0.590) / 0.070) + 0.5 * (0.042 >= abs(p - 0.052) ? 1.0 : 0.0) * (0.007 >= abs(y - 0.960) ? 1.0 : 0.0);
        }
        return float3(d, lamp, 0.0);
    }

    float3 standPart6(float kind, float x, float y, float a, float b)
    {
        float s = abs(x);
        float d = 9.0;
        float lamp = 0.0;
        if (kind < 96.5)
        {
            // A peacock, with everything out
            float q = standLine(x, y, 0.0, 0.330, 0.0, 0.330);
            float t = min(standLine(x, y, 0.0, 0.900, 0.0, 0.900), min(standLine(s, y, 0.218, 0.857, 0.218, 0.857), min(standLine(s, y, 0.403, 0.733, 0.403, 0.733), min(standLine(s, y, 0.527, 0.548, 0.527, 0.548), standLine(s, y, 0.570, 0.330, 0.570, 0.330)))));
            d = min(max(q - 0.570, 0.170 - y), t - 0.098);
            float u = min(standOval(x, y - 0.310, 0.105, 0.185), standLine(x, y, 0.0, 0.440, 0.0, 0.640) - 0.042);
            u = min(u, min(standLine(x, y, 0.0, 0.675, 0.0, 0.675) - 0.052, standLine(s, y, 0.0, 0.700, 0.036, 0.790) - 0.007));
            u = min(u, standLine(s, y, 0.038, 0.795, 0.038, 0.795) - 0.013);
            d = min(d, min(u, standLine(s, y, 0.042, 0.160, 0.060, 0.010) - 0.013));
            float v = min(standLine(x, y, 0.0, 0.330, 0.0, 0.900), min(standLine(s, y, 0.0, 0.330, 0.218, 0.857), min(standLine(s, y, 0.0, 0.330, 0.403, 0.733), min(standLine(s, y, 0.0, 0.330, 0.527, 0.548), standLine(s, y, 0.0, 0.330, 0.570, 0.330)))));
            lamp = (u >= 0.004 ? 1.0 : 0.0) * (0.75 * exp(-abs(t - 0.058) / 0.007) + 1.0 * (0.026 >= t ? 1.0 : 0.0) + 0.32 * exp(-v / 0.005)) + 0.60 * exp(-abs(u) / 0.006) + 0.9 * (0.008 >= standLine(s, y, 0.020, 0.682, 0.020, 0.682) ? 1.0 : 0.0);
        }
        else if (kind < 97.5)
        {
            // A squirrel with something it found
            float p = b < 0.5 ? x : -x;
            d = min(standOval(p, y - 0.260, 0.165, 0.250), standOval(p - 0.100, y - 0.610, 0.118, 0.098));
            d = min(d, standLine(p, y, 0.030, 0.420, 0.080, 0.580) - 0.085);
            d = min(d, standOval(p - 0.205, y - 0.580, 0.050, 0.040));
            d = min(d, min(standLine(p, y, 0.050, 0.690, 0.030, 0.800), standLine(p, y, 0.110, 0.690, 0.110, 0.790)) - 0.022);
            d = min(d, min(standLine(p, y, -0.110, 0.080, -0.300, 0.220) - 0.070, standLine(p, y, -0.300, 0.220, -0.350, 0.560) - 0.105));
            d = min(d, min(standLine(p, y, -0.350, 0.560, -0.290, 0.780) - 0.120, standLine(p, y, -0.290, 0.800, -0.440, 0.860) - 0.085));
            d = min(d, standLine(p, y, -0.020, 0.035, 0.190, 0.032) - 0.036);
            d = min(d, min(standLine(p, y, 0.070, 0.430, 0.170, 0.360), standLine(p, y, 0.170, 0.360, 0.240, 0.400)) - 0.026);
            float q = standOval(p - 0.265, y - 0.430, 0.044, 0.056);
            d = min(d, min(q, max(abs(p - 0.265) - 0.052, abs(y - 0.478) - 0.014)));
            lamp = 1.1 * (-0.006 >= q ? 1.0 : 0.0) * (0.462 >= y ? 1.0 : 0.0) + 0.35 * exp(-max(q, 0.0) / 0.050) + 0.9 * (0.014 >= standLine(p, y, 0.130, 0.632, 0.130, 0.632) ? 1.0 : 0.0) + 0.40 * exp(-abs(min(standLine(p, y, -0.300, 0.220, -0.350, 0.560), min(standLine(p, y, -0.350, 0.560, -0.290, 0.780), standLine(p, y, -0.290, 0.780, -0.440, 0.850)))) / 0.008);
        }
        else if (kind < 98.5)
        {
            // Somebody playing the harp
            float p = b < 0.5 ? x : -x;
            d = standLine(p, y, 0.380, 0.020, 0.380, 0.900) - 0.018;
            d = min(d, min(standLine(p, y, 0.380, 0.900, 0.240, 0.800), standLine(p, y, 0.240, 0.800, 0.040, 0.860)) - 0.022);
            d = min(d, standLine(p, y, 0.040, 0.860, 0.340, 0.050) - 0.030);
            d = min(d, min(standLine(p, y, 0.380, 0.945, 0.380, 0.945) - 0.028, max(abs(p - 0.350) - 0.090, abs(y - 0.020) - 0.020)));
            d = min(d, max(abs(p + 0.330) - 0.110, abs(y - 0.270) - 0.018));
            d = min(d, min(standLine(p, y, -0.400, 0.260, -0.430, 0.010), standLine(p, y, -0.260, 0.260, -0.240, 0.010)) - 0.011);
            d = min(d, standLine(p, y, -0.310, 0.360, -0.260, 0.600) - 0.066);
            d = min(d, min(standLine(p, y, -0.310, 0.330, -0.100, 0.320) - 0.050, standLine(p, y, -0.090, 0.310, -0.070, 0.050) - 0.040));
            d = min(d, standLine(p, y, -0.070, 0.024, 0.010, 0.022) - 0.022);
            d = min(d, min(standLine(p, y, -0.215, 0.770, -0.215, 0.770) - 0.058, standLine(p, y, -0.285, 0.810, -0.285, 0.810) - 0.034));
            d = min(d, min(standLine(p, y, -0.240, 0.610, -0.060, 0.520) - 0.024, standLine(p, y, -0.060, 0.520, 0.170, 0.640) - 0.018));
            float t = p / 0.034;
            t = t - floor(t) - 0.5;
            float u = max(max(0.920 - 2.70 * (p - 0.040) - y, y - 0.790), max(p - 0.350, 0.080 - p));
            lamp = 0.85 * (0.0 >= u ? 1.0 : 0.0) * exp(-abs(t) / 0.075) + 0.7 * exp(-max(standLine(p, y, 0.380, 0.945, 0.380, 0.945) - 0.012, 0.0) / 0.010);
        }
        else if (kind < 99.5)
        {
            // A merry-go-round, going round
            d = max(s - 0.470, abs(y - 0.050) - 0.050);
            d = min(d, max(max(y - 0.960 + 0.500 * s, 0.700 - y), s - 0.520));
            d = min(d, max(s - 0.500, abs(y - 0.680) - 0.030 - 0.012 * sin(x * 62.0)));
            d = min(d, min(max(s - 0.050, abs(y - 0.400) - 0.320), standLine(x, y, 0.0, 0.940, 0.0, 1.040) - 0.008));
            d = min(d, max(abs(x - 0.050) - 0.050, abs(y - 1.020 - 0.010 * sin(x * 50.0)) - 0.022));
            float u = x + 0.270 - 0.540 * (x >= 0.0 ? 1.0 : 0.0);
            float v = y - 0.360 - 0.050 * sin(a * 20.0 + 3.0 * (x >= 0.0 ? 1.0 : 0.0));
            d = min(d, min(max(abs(u) - 0.006, abs(y - 0.400) - 0.310), standLine(u, v, -0.070, 0.0, 0.060, 0.010) - 0.044));
            d = min(d, min(standLine(u, v, 0.070, 0.030, 0.110, 0.130) - 0.028, standLine(u, v, 0.110, 0.130, 0.170, 0.095) - 0.020));
            d = min(d, min(standLine(u, v, 0.070, -0.010, 0.150, -0.060), standLine(u, v, 0.150, -0.060, 0.120, -0.120)) - 0.013);
            d = min(d, min(standLine(u, v, -0.090, -0.010, -0.140, -0.110), standLine(u, v, -0.110, 0.020, -0.170, -0.040)) - 0.013);
            float t = x / 0.080;
            t = (t - floor(t) - 0.5) * 0.080;
            float q = x / max(1.000 - y, 0.030) * 2.6;
            q = q - floor(q);
            lamp = 1.1 * (0.490 >= s ? 1.0 : 0.0) * (exp(-max(sqrt(t * t + (y - 0.690) * (y - 0.690)) - 0.010, 0.0) / 0.006) + exp(-max(sqrt(t * t + (y - 0.080) * (y - 0.080)) - 0.008, 0.0) / 0.005)) + 0.34 * (q >= 0.5 ? 1.0 : 0.0) * (0.0 >= max(y - 0.945 + 0.500 * s, 0.725 - y) ? 1.0 : 0.0) + 0.26 * exp(-abs(y - 0.640) / 0.040) * (0.640 >= y ? 1.0 : 0.0) * max(1.0 - s / 0.420, 0.0);
        }
        else if (kind < 100.5)
        {
            // Somebody who has got as far as the moon
            d = min(standLine(x, y, 0.0, 0.820, 0.0, 0.820) - 0.130, standLine(x, y, 0.0, 0.500, 0.0, 0.600) - 0.150);
            d = min(d, max(s - 0.200, abs(y - 0.590) - 0.140));
            d = min(d, standLine(s, y, 0.080, 0.400, 0.115, 0.090) - 0.064);
            d = min(d, max(abs(s - 0.130) - 0.080, abs(y - 0.036) - 0.036));
            d = min(d, min(standLine(x, y, -0.150, 0.640, -0.310, 0.500), standLine(x, y, -0.310, 0.500, -0.290, 0.340)) - 0.048);
            d = min(d, min(standLine(x, y, 0.150, 0.640, 0.290, 0.540), standLine(x, y, 0.290, 0.540, 0.400, 0.620)) - 0.046);
            d = min(d, standLine(x, y, 0.420, 0.0, 0.420, 1.000) - 0.010);
            float q = max(abs(x - 0.570) - 0.150, abs(y - 0.890 - 0.014 * sin(x * 24.0)) - 0.095);
            d = min(d, q);
            float t = standOval(x, y - 0.825, 0.092, 0.070);
            float u = max(abs(x) - 0.070, abs(y - 0.560) - 0.045);
            lamp = 0.55 * (0.0 >= t ? 1.0 : 0.0) + 0.7 * exp(-abs(t) / 0.007) + 0.7 * (0.0 >= standOval(x + 0.035, y - 0.850, 0.022, 0.014) ? 1.0 : 0.0) + 0.55 * exp(-abs(u) / 0.005) + 1.0 * (0.014 >= standLine(s, y, 0.035, 0.560, 0.035, 0.560) ? 1.0 : 0.0) + 0.7 * (0.045 >= standLine(x, y, 0.570, 0.890, 0.570, 0.890) ? 1.0 : 0.0) + 0.45 * exp(-abs(q + 0.012) / 0.005);
        }
        else if (kind < 101.5)
        {
            // A mermaid on her rock, keeping a light
            float p = b < 0.5 ? x : -x;
            d = max(standOval(p + 0.040, y - 0.010, 0.480, 0.190 + 0.020 * sin(p * 21.0)), -y);
            d = min(d, standLine(p, y, -0.080, 0.270, 0.190, 0.280) - 0.082 + 0.120 * max(p - 0.050, 0.0));
            d = min(d, standLine(p, y, 0.190, 0.280, 0.440, 0.150) - 0.062 + 0.150 * max(p - 0.200, 0.0));
            d = min(d, min(standLine(p, y, 0.440, 0.150, 0.600, 0.290), standLine(p, y, 0.440, 0.150, 0.640, 0.130)) - 0.018 - 0.120 * max(p - 0.460, 0.0));
            d = min(d, standLine(p, y, -0.090, 0.300, -0.080, 0.560) - 0.060 + 0.030 * sin(y * 11.0));
            d = min(d, standLine(p, y, -0.075, 0.560, -0.060, 0.680) - 0.026);
            d = min(d, standOval(p + 0.050, y - 0.735, 0.056, 0.068));
            d = min(d, min(standLine(p, y, -0.090, 0.770, -0.150, 0.620) - 0.050, standLine(p, y, -0.150, 0.620, -0.190, 0.330) - 0.055 + 0.012 * sin(y * 40.0)));
            d = min(d, min(standLine(p, y, -0.060, 0.570, 0.100, 0.590) - 0.024, standLine(p, y, 0.100, 0.590, 0.180, 0.800) - 0.019));
            d = min(d, standLine(p, y, 0.180, 0.820, 0.230, 0.780) - 0.006);
            float q = max(abs(p - 0.230) - 0.038, abs(y - 0.715) - 0.050);
            d = min(d, min(q, max(y - 0.810 + 0.700 * abs(p - 0.230), 0.760 - y)));
            float t = sin((p + y) * 74.0) * sin((p - y) * 74.0);
            lamp = 1.2 * (0.0 >= max(abs(p - 0.230) - 0.026, abs(y - 0.712) - 0.036) ? 1.0 : 0.0) + 0.45 * exp(-max(q, 0.0) / 0.055) + 0.38 * (t >= 0.45 ? 1.0 : 0.0) * (-0.010 >= d ? 1.0 : 0.0) * (p >= -0.060 ? 1.0 : 0.0) * (y >= 0.215 ? 1.0 : 0.0) * (0.400 >= y ? 1.0 : 0.0);
        }
        else if (kind < 102.5)
        {
            // A house that has got up and gone for a walk
            float p = b < 0.5 ? x : -x;
            float u = p + 0.100 * (y - 0.580);
            d = max(abs(u) - 0.215, abs(y - 0.590) - 0.125);
            d = min(d, max(max(y - 1.000 + 0.900 * abs(u), 0.690 - y), abs(u) - 0.330));
            d = min(d, max(abs(u + 0.150) - 0.036, abs(y - 0.910) - 0.085));
            d = min(d, max(abs(u) - 0.250, abs(y - 0.465) - 0.014));
            d = min(d, min(standLine(p, y, -0.090, 0.460, -0.210, 0.270) - 0.034, standLine(p, y, -0.210, 0.270, -0.110, 0.030) - 0.017));
            d = min(d, min(standLine(p, y, -0.110, 0.025, 0.000, 0.012), standLine(p, y, -0.110, 0.025, -0.190, 0.012)) - 0.013);
            d = min(d, min(standLine(p, y, 0.110, 0.460, 0.110, 0.290) - 0.034, standLine(p, y, 0.110, 0.290, 0.270, 0.130) - 0.017));
            d = min(d, min(standLine(p, y, 0.270, 0.130, 0.370, 0.140), min(standLine(p, y, 0.270, 0.130, 0.330, 0.050), standLine(p, y, 0.270, 0.130, 0.220, 0.050))) - 0.012);
            float q = max(abs(u - 0.085) - 0.062, abs(y - 0.600) - 0.058);
            float t = y / 0.050;
            t = t - floor(t) - 0.5;
            lamp = 1.1 * (0.0 >= q ? 1.0 : 0.0) * (abs(u - 0.085) >= 0.007 ? 1.0 : 0.0) * (abs(y - 0.600) >= 0.007 ? 1.0 : 0.0) + 0.8 * (0.0 >= max(abs(u + 0.100) - 0.045, abs(y - 0.560) - 0.085) ? 1.0 : 0.0) + 0.9 * (0.034 >= standLine(u, y, 0.0, 0.830, 0.0, 0.830) ? 1.0 : 0.0) + 0.30 * exp(-abs(t) / 0.10) * (0.0 >= max(y - 0.975 + 0.900 * abs(u), 0.715 - y) ? 1.0 : 0.0) * (standLine(u, y, 0.0, 0.830, 0.0, 0.830) >= 0.050 ? 1.0 : 0.0);
        }
        else if (kind < 103.5)
        {
            // Somebody juggling, on one wheel
            float p = b < 0.5 ? x : -x;
            float q = standLine(p, y, 0.0, 0.165, 0.0, 0.165);
            d = min(abs(q - 0.150) - 0.013, q - 0.018);
            float t = min(min(abs(p), abs(y - 0.165)), 0.7071 * min(abs(p - y + 0.165), abs(p + y - 0.165)));
            d = min(d, max(t - 0.0035, q - 0.150));
            d = min(d, min(standLine(p, y, 0.0, 0.165, 0.0, 0.430) - 0.012, standLine(p, y, -0.060, 0.440, 0.060, 0.440) - 0.016));
            d = min(d, min(standLine(p, y, 0.0, 0.480, 0.130, 0.390) - 0.034, standLine(p, y, 0.130, 0.390, 0.070, 0.180) - 0.024));
            d = min(d, min(standLine(p, y, 0.0, 0.480, 0.080, 0.320) - 0.032, standLine(p, y, 0.080, 0.320, -0.060, 0.130) - 0.022));
            d = min(d, standLine(p, y, -0.010, 0.490, 0.0, 0.640) - 0.052);
            d = min(d, min(standLine(p, y, 0.0, 0.755, 0.0, 0.755) - 0.052, standLine(s, y, 0.020, 0.790, 0.100, 0.850) - 0.026 + 0.120 * max(s - 0.020, 0.0)));
            d = min(d, min(standLine(s, y, 0.040, 0.640, 0.160, 0.540), standLine(s, y, 0.160, 0.540, 0.260, 0.640)) - 0.020);
            float u = min(standLine(s, y, 0.300, 0.760, 0.300, 0.760), min(standLine(s, y, 0.210, 0.930, 0.210, 0.930), standLine(x, y, 0.0, 1.010, 0.0, 1.010)));
            d = min(d, u - 0.030);
            float v = abs(standLine(x, y, 0.0, 0.710, 0.0, 0.710) - 0.302);
            lamp = 1.1 * (0.026 >= u ? 1.0 : 0.0) + 0.35 * exp(-max(u - 0.026, 0.0) / 0.030) + 0.30 * exp(-v / 0.006) * (y >= 0.680 ? 1.0 : 0.0) + 0.7 * (0.012 >= standLine(s, y, 0.104, 0.853, 0.104, 0.853) ? 1.0 : 0.0) + 0.45 * (sin(y * 90.0) >= 0.0 ? 1.0 : 0.0) * (0.050 >= abs(p) ? 1.0 : 0.0) * (0.080 >= abs(y - 0.570) ? 1.0 : 0.0);
        }
        else if (kind < 104.5)
        {
            // The one who lights the lamps
            float p = b < 0.5 ? x : -x;
            d = min(standLine(p, y, 0.160, 0.0, 0.160, 0.790) - 0.014, max(abs(p - 0.160) - 0.045, abs(y - 0.040) - 0.040));
            d = min(d, min(standLine(p, y, 0.060, 0.720, 0.260, 0.720) - 0.009, max(abs(p - 0.160) - 0.030, abs(y - 0.200) - 0.012)));
            float q = max(abs(p - 0.160) - 0.050 - 0.200 * (y - 0.870), abs(y - 0.870) - 0.075);
            d = min(d, min(q, max(y - 1.030 + 0.900 * abs(p - 0.160), 0.940 - y)));
            d = min(d, standLine(p, y, 0.160, 1.040, 0.160, 1.040) - 0.014);
            d = min(d, min(standLine(p, y, -0.290, 0.0, 0.040, 0.730), standLine(p, y, -0.190, 0.0, 0.130, 0.710)) - 0.009);
            float t = y / 0.066;
            t = (t - floor(t) - 0.5) * 0.066;
            d = min(d, max(max(abs(t) - 0.006, abs(p + 0.240 - 0.448 * y) - 0.050), abs(y - 0.350) - 0.340));
            d = min(d, min(standLine(p, y, -0.170, 0.440, -0.130, 0.300), standLine(p, y, -0.130, 0.300, -0.170, 0.165)) - 0.030);
            d = min(d, standLine(p, y, -0.180, 0.460, -0.140, 0.640) - 0.056);
            d = min(d, min(standLine(p, y, -0.110, 0.755, -0.110, 0.755) - 0.048, max(abs(p + 0.095) - 0.075, abs(y - 0.785) - 0.010)));
            d = min(d, max(standOval(p + 0.115, y - 0.785, 0.055, 0.045), 0.785 - y));
            d = min(d, min(standLine(p, y, -0.140, 0.640, -0.010, 0.640) - 0.021, standLine(p, y, -0.040, 0.590, 0.110, 0.850) - 0.006));
            d = min(d, min(standLine(p, y, -0.150, 0.560, -0.040, 0.520) - 0.019, standLine(p, y, -0.180, 0.420, -0.260, 0.300) - 0.020));
            float u = standLine(p, y, 0.160, 0.870, 0.160, 0.870);
            lamp = 1.2 * (0.0 >= max(abs(p - 0.160) - 0.040 - 0.200 * (y - 0.870), abs(y - 0.870) - 0.062) ? 1.0 : 0.0) + 0.55 * exp(-max(u - 0.050, 0.0) / 0.045);
        }
        else if (kind < 105.5)
        {
            // Somebody being taken home by boat
            float p = b < 0.5 ? x : -x;
            float q = 0.110 + 0.400 * p * p;
            d = max(abs(y - q) - 0.088 + 0.090 * abs(p), abs(p) - 0.640);
            d = min(d, min(standLine(p, y, 0.610, 0.260, 0.680, 0.520) - 0.022, standLine(p, y, 0.680, 0.520, 0.750, 0.500) - 0.020));
            float t = y / 0.042;
            t = t - floor(t) - 0.5;
            d = min(d, max(max(abs(t) * 0.042 - 0.010, abs(y - 0.400) - 0.084), abs(p - 0.700) - 0.044));
            d = min(d, standLine(p, y, -0.610, 0.260, -0.700, 0.420) - 0.016);
            d = min(d, min(standLine(p, y, -0.400, 0.170, -0.370, 0.440), standLine(p, y, -0.310, 0.150, -0.350, 0.440)) - 0.029);
            d = min(d, standLine(p, y, -0.360, 0.450, -0.340, 0.640) - 0.052);
            d = min(d, min(standLine(p, y, -0.320, 0.765, -0.320, 0.765) - 0.045, max(abs(p + 0.320) - 0.085, abs(y - 0.800) - 0.009)));
            d = min(d, max(abs(p + 0.320) - 0.045, abs(y - 0.825) - 0.022));
            d = min(d, min(standLine(p, y, -0.330, 0.640, -0.190, 0.600), standLine(p, y, -0.350, 0.570, -0.250, 0.490)) - 0.021);
            d = min(d, standLine(p, y, -0.140, 0.720, -0.500, 0.000) - 0.010);
            d = min(d, min(standLine(p, y, 0.000, 0.455, 0.000, 0.455) - 0.044, standLine(p, y, 0.160, 0.440, 0.160, 0.440) - 0.042));
            d = min(d, min(standLine(p, y, 0.000, 0.230, 0.000, 0.330), standLine(p, y, 0.160, 0.230, 0.160, 0.320)) - 0.066);
            d = min(d, standLine(p, y, 0.420, 0.180, 0.420, 0.440) - 0.008);
            float u = max(abs(p - 0.420) - 0.032, abs(y - 0.480) - 0.045);
            d = min(d, u);
            float v = sin(y * 130.0);
            lamp = 1.2 * (-0.008 >= u ? 1.0 : 0.0) + 0.45 * exp(-max(u, 0.0) / 0.060) + 0.42 * (v >= 0.1 ? 1.0 : 0.0) * (0.046 >= standLine(p, y, -0.360, 0.460, -0.340, 0.630) ? 1.0 : 0.0) + 0.5 * exp(-abs(y - q - 0.045) / 0.005) * (0.560 >= abs(p) ? 1.0 : 0.0);
        }
        else if (kind < 106.5)
        {
            // A dancer, on the tip of one toe
            float p = b < 0.5 ? x : -x;
            d = min(standLine(p, y, 0.0, 0.050, 0.004, 0.420) - 0.012 - 0.040 * max(y - 0.050, 0.0), standLine(p, y, 0.0, 0.004, 0.0, 0.060) - 0.010);
            d = min(d, min(standLine(p, y, 0.0, 0.440, -0.240, 0.540) - 0.026, standLine(p, y, -0.240, 0.540, -0.500, 0.690) - 0.015));
            float q = min(standOval(p, y - 0.470 + 0.180 * p, 0.235, 0.034), standOval(p, y - 0.440 + 0.180 * p, 0.180, 0.034));
            d = min(d, q);
            d = min(d, standLine(p, y, 0.004, 0.470, 0.030, 0.640) - 0.034 - 0.060 * max(y - 0.530, 0.0));
            d = min(d, min(standLine(p, y, 0.034, 0.660, 0.046, 0.730) - 0.014, standOval(p - 0.056, y - 0.780, 0.040, 0.050)));
            d = min(d, standLine(p, y, 0.014, 0.832, 0.014, 0.832) - 0.026);
            d = min(d, min(standLine(p, y, 0.045, 0.665, 0.190, 0.740), standLine(p, y, 0.190, 0.740, 0.330, 0.880)) - 0.014);
            d = min(d, min(standLine(p, y, 0.015, 0.665, -0.150, 0.730), standLine(p, y, -0.150, 0.730, -0.310, 0.710)) - 0.013);
            float t = p / 0.036;
            t = t - floor(t) - 0.5;
            lamp = 0.8 * (0.004 >= q ? 1.0 : 0.0) * exp(-abs(t) / 0.13) + 0.45 * exp(-max(standOval(p, y, 0.260, 0.014), 0.0) / 0.028) + 0.8 * (0.009 >= standLine(p, y, 0.030, 0.822, 0.030, 0.822) ? 1.0 : 0.0);
        }
        else if (kind < 107.5)
        {
            // An octopus, up on its arms to look round
            d = min(standOval(x + 0.020, y - 0.720, 0.190, 0.240), standOval(x, y - 0.500, 0.135, 0.110));
            d = min(d, min(standLine(s, y, 0.090, 0.480, 0.240, 0.350) - 0.040, min(standLine(s, y, 0.240, 0.350, 0.400, 0.400) - 0.029, min(standLine(s, y, 0.400, 0.400, 0.470, 0.540) - 0.020, standLine(s, y, 0.470, 0.540, 0.410, 0.620) - 0.013))));
            d = min(d, min(standLine(s, y, 0.070, 0.440, 0.190, 0.210) - 0.040, min(standLine(s, y, 0.190, 0.210, 0.380, 0.120) - 0.029, min(standLine(s, y, 0.380, 0.120, 0.520, 0.170) - 0.020, standLine(s, y, 0.520, 0.170, 0.510, 0.260) - 0.013))));
            d = min(d, min(standLine(s, y, 0.035, 0.430, 0.070, 0.180) - 0.036, min(standLine(s, y, 0.070, 0.180, 0.170, 0.030) - 0.027, standLine(s, y, 0.170, 0.030, 0.340, 0.018) - 0.017)));
            float q = standOval(s - 0.085, y - 0.560, 0.036, 0.028);
            float t = min(min(standLine(s, y, 0.240, 0.350, 0.400, 0.400), standLine(s, y, 0.400, 0.400, 0.470, 0.540)), min(standLine(s, y, 0.190, 0.210, 0.380, 0.120), min(standLine(s, y, 0.380, 0.120, 0.520, 0.170), standLine(s, y, 0.070, 0.180, 0.170, 0.030))));
            float v = (s + 0.35 * y) / 0.032;
            v = v - floor(v) - 0.5;
            lamp = 1.2 * (0.0 >= q ? 1.0 : 0.0) * (abs(y - 0.560) >= 0.006 ? 1.0 : 0.0) + 0.4 * exp(-max(q, 0.0) / 0.020) + 0.75 * (0.011 >= t ? 1.0 : 0.0) * (0.26 >= abs(v) ? 1.0 : 0.0) + 0.30 * (sin(x * 58.0) * sin(y * 58.0) >= 0.80 ? 1.0 : 0.0) * (y >= 0.640 ? 1.0 : 0.0) * (-0.030 >= d ? 1.0 : 0.0);
        }
        else if (kind < 108.5)
        {
            // Somebody looking at the stars, through the proper thing
            float p = b < 0.5 ? x : -x;
            d = min(standLine(p, y, 0.010, 0.670, 0.300, 0.890) - 0.034, standLine(p, y, 0.250, 0.852, 0.390, 0.958) - 0.052);
            d = min(d, standLine(p, y, 0.010, 0.670, -0.055, 0.620) - 0.017);
            d = min(d, min(standLine(p, y, 0.130, 0.740, -0.030, 0.0), min(standLine(p, y, 0.130, 0.740, 0.150, 0.0), standLine(p, y, 0.130, 0.740, 0.330, 0.0))) - 0.011);
            d = min(d, standLine(p, y, 0.050, 0.350, 0.230, 0.350) - 0.007);
            d = min(d, min(standLine(p, y, -0.250, 0.360, -0.340, 0.020), standLine(p, y, -0.230, 0.360, -0.200, 0.020)) - 0.032);
            d = min(d, min(standLine(p, y, -0.340, 0.020, -0.290, 0.018), standLine(p, y, -0.200, 0.020, -0.150, 0.018)) - 0.018);
            d = min(d, standLine(p, y, -0.250, 0.370, -0.215, 0.540) - 0.060 - 0.080 * max(0.480 - y, 0.0));
            d = min(d, min(standLine(p, y, -0.130, 0.655, -0.130, 0.655) - 0.055, standLine(p, y, -0.200, 0.560, -0.145, 0.630) - 0.022));
            d = min(d, min(standLine(p, y, -0.120, 0.712, -0.180, 0.700) - 0.026, standLine(p, y, -0.110, 0.700, -0.055, 0.690) - 0.009));
            d = min(d, min(standLine(p, y, -0.190, 0.530, -0.090, 0.450), standLine(p, y, -0.090, 0.450, 0.010, 0.620)) - 0.021);
            float q = min(standLine(p, y, 0.560, 1.020, 0.560, 1.020), min(standLine(p, y, 0.480, 0.800, 0.480, 0.800), min(standLine(p, y, 0.360, 1.080, 0.360, 1.080), standLine(p, y, 0.130, 1.040, 0.130, 1.040))));
            float t = standLine(p, y, 0.428, 0.930, 0.368, 1.010);
            d = min(d, q - 0.011);
            lamp = 1.1 * (0.012 >= q ? 1.0 : 0.0) + 0.55 * exp(-max(q, 0.0) / 0.022) + 1.0 * exp(-max(t - 0.004, 0.0) / 0.008);
        }
        else if (kind < 109.5)
        {
            // Somebody flying a kite
            float p = b < 0.5 ? x : -x;
            d = min(standLine(p, y, -0.400, 0.240, -0.310, 0.130), min(standLine(p, y, -0.310, 0.130, -0.330, 0.016), standLine(p, y, -0.330, 0.016, -0.280, 0.016))) - 0.024;
            d = min(d, min(standLine(p, y, -0.410, 0.240, -0.460, 0.120), standLine(p, y, -0.460, 0.120, -0.580, 0.090)) - 0.024);
            d = min(d, standLine(p, y, -0.405, 0.260, -0.385, 0.390) - 0.048);
            d = min(d, min(standLine(p, y, -0.360, 0.500, -0.360, 0.500) - 0.054, standLine(p, y, -0.400, 0.520, -0.480, 0.500) - 0.017));
            d = min(d, min(standLine(p, y, -0.370, 0.400, -0.270, 0.430), standLine(p, y, -0.270, 0.430, -0.200, 0.520)) - 0.018);
            d = min(d, min(standLine(p, y, -0.400, 0.390, -0.490, 0.340), standLine(p, y, -0.490, 0.340, -0.540, 0.400)) - 0.017);
            d = min(d, min(standLine(p, y, -0.200, 0.520, 0.060, 0.660), standLine(p, y, 0.060, 0.660, 0.290, 0.880)) - 0.0045);
            float u = 0.707 * (p - 0.330 + y - 0.920);
            float v = 0.707 * (y - 0.920 - p + 0.330);
            float q = (abs(v) * 1.25 + max(u, -0.62 * u) * 1.25 - 0.165) * 0.62;
            d = min(d, q);
            float t = min(standLine(p, y, 0.200, 0.790, 0.300, 0.680), min(standLine(p, y, 0.300, 0.680, 0.240, 0.580), min(standLine(p, y, 0.240, 0.580, 0.350, 0.480), standLine(p, y, 0.350, 0.480, 0.320, 0.390))));
            d = min(d, t - 0.005);
            t = min(standLine(p, y, 0.300, 0.680, 0.300, 0.680), min(standLine(p, y, 0.240, 0.580, 0.240, 0.580), min(standLine(p, y, 0.350, 0.480, 0.350, 0.480), standLine(p, y, 0.320, 0.390, 0.320, 0.390))));
            d = min(d, t - 0.024);
            lamp = 0.9 * (0.0 >= q ? 1.0 : 0.0) * (exp(-abs(u) / 0.006) + exp(-abs(v) / 0.006)) + 0.7 * exp(-abs(q + 0.006) / 0.005) + 0.9 * (0.016 >= t ? 1.0 : 0.0);
        }
        else if (kind < 110.5)
        {
            // Somebody on a swing, at the top of it
            float p = b < 0.5 ? x : -x;
            d = min(standLine(p, y, 0.340, 0.0, 0.310, 0.640) - 0.050 - 0.120 * max(0.150 - y, 0.0), standLine(p, y, 0.310, 0.600, -0.260, 0.760) - 0.024);
            d = min(d, standLine(p, y, 0.310, 0.560, 0.500, 0.760) - 0.026);
            float q = min(min(standLine(p, y, 0.060, 0.920, 0.060, 0.920) - 0.150, standLine(p, y, 0.300, 0.980, 0.300, 0.980) - 0.170), min(standLine(p, y, 0.520, 0.850, 0.520, 0.850) - 0.140, standLine(p, y, -0.180, 0.860, -0.180, 0.860) - 0.115));
            q = q + 0.010 * sin(p * 60.0) * sin(y * 60.0);
            d = min(d, q);
            d = min(d, min(standLine(p, y, -0.020, 0.700, -0.265, 0.235), standLine(p, y, -0.110, 0.720, -0.375, 0.255)) - 0.0055);
            d = min(d, standLine(p, y, -0.240, 0.222, -0.400, 0.252) - 0.014);
            d = min(d, standLine(p, y, -0.310, 0.290, -0.275, 0.450) - 0.048);
            d = min(d, min(standLine(p, y, -0.262, 0.575, -0.262, 0.575) - 0.054, min(standLine(p, y, -0.225, 0.590, -0.130, 0.560) - 0.022, standLine(p, y, -0.130, 0.560, -0.080, 0.490) - 0.014)));
            d = min(d, min(standLine(p, y, -0.330, 0.280, -0.480, 0.300), standLine(p, y, -0.480, 0.300, -0.570, 0.190)) - 0.028);
            d = min(d, standLine(p, y, -0.570, 0.185, -0.610, 0.215) - 0.018);
            d = min(d, min(standLine(p, y, -0.290, 0.440, -0.350, 0.360), standLine(p, y, -0.350, 0.360, -0.290, 0.400)) - 0.018);
            float t = sin(p * 43.0 + 1.0) * sin(y * 47.0);
            lamp = 0.9 * (t >= 0.86 ? 1.0 : 0.0) * (-0.020 >= q ? 1.0 : 0.0) + 0.7 * (0.013 >= standLine(p, y, -0.200, 0.600, -0.200, 0.600) ? 1.0 : 0.0) + 0.40 * exp(-max(standLine(p, y, 0.100, 0.660, 0.100, 0.660), 0.0) / 0.030);
        }
        else if (kind < 111.5)
        {
            // Somebody fishing, and something on the line
            float p = b < 0.5 ? x : -x;
            d = max(abs(p + 0.330) - 0.330, abs(y - 0.250) - 0.016);
            float t = min(abs(p + 0.040), min(abs(p + 0.330), abs(p + 0.620)));
            d = min(d, max(t - 0.018, abs(y - 0.120) - 0.140));
            d = min(d, standLine(p, y, -0.140, 0.320, -0.170, 0.520) - 0.056);
            d = min(d, min(standLine(p, y, -0.130, 0.300, 0.020, 0.300), standLine(p, y, 0.020, 0.300, 0.030, 0.130)) - 0.032);
            d = min(d, standLine(p, y, 0.030, 0.120, 0.080, 0.110) - 0.022);
            d = min(d, min(standLine(p, y, -0.140, 0.635, -0.140, 0.635) - 0.050, max(abs(p + 0.130) - 0.095, abs(y - 0.672) - 0.010)));
            d = min(d, max(abs(p + 0.140) - 0.048, abs(y - 0.700) - 0.030));
            d = min(d, min(standLine(p, y, -0.150, 0.530, -0.060, 0.430), standLine(p, y, -0.060, 0.430, 0.040, 0.470)) - 0.020);
            d = min(d, min(standLine(p, y, -0.010, 0.440, 0.300, 0.800), standLine(p, y, 0.300, 0.800, 0.480, 0.880)) - 0.007);
            d = min(d, standLine(p, y, 0.480, 0.880, 0.480, 0.560) - 0.004);
            float q = min(standOval(p - 0.480, y - 0.470, 0.044, 0.092), max(abs(p - 0.480) - 0.010 - 0.80 * max(0.400 - y, 0.0), abs(y - 0.355) - 0.040));
            d = min(d, q);
            float u = max(abs(p + 0.420) - 0.034, abs(y - 0.325) - 0.046);
            d = min(d, min(u, max(abs(p + 0.420) - 0.018, abs(y - 0.385) - 0.018)));
            lamp = 1.2 * (-0.010 >= u ? 1.0 : 0.0) + 0.50 * exp(-max(u, 0.0) / 0.050) + 0.9 * (0.009 >= standLine(p, y, 0.462, 0.520, 0.462, 0.520) ? 1.0 : 0.0) + 0.45 * (sin(y * 150.0) >= 0.2 ? 1.0 : 0.0) * (-0.008 >= q ? 1.0 : 0.0) * (0.490 >= y ? 1.0 : 0.0);
        }
        return float3(d, lamp, 0.0);
    }

    float3 standPart7(float kind, float x, float y, float a, float b)
    {
        float s = abs(x);
        float d = 9.0;
        float lamp = 0.0;
        if (kind < 112.5)
        {
            // A butterfly, stopped for a moment
            float q = standLine(s, y, 0.050, 0.580, 0.400, 0.800) - 0.030 - 0.300 * min(s, 0.440);
            q = q + 0.010 * sin(y * 40.0 + s * 20.0) * (s >= 0.300 ? 1.0 : 0.0);
            float t = min(standLine(s, y, 0.040, 0.500, 0.230, 0.330) - 0.030 - 0.420 * min(s, 0.240), standLine(s, y, 0.260, 0.260, 0.310, 0.130) - 0.020);
            d = min(q, t);
            d = min(d, min(standLine(x, y, 0.0, 0.330, 0.0, 0.640) - 0.024, standLine(x, y, 0.0, 0.680, 0.0, 0.680) - 0.030));
            d = min(d, min(standLine(s, y, 0.010, 0.700, 0.060, 0.880), standLine(s, y, 0.060, 0.880, 0.130, 0.960)) - 0.006);
            d = min(d, standLine(s, y, 0.135, 0.965, 0.135, 0.965) - 0.014);
            d = min(d, standLine(x, y, 0.0, 0.340, 0.030, 0.0) - 0.009);
            float u = standLine(s, y, 0.370, 0.790, 0.370, 0.790);
            float v = standLine(s, y, 0.225, 0.320, 0.225, 0.320);
            lamp = 1.1 * (0.028 >= u ? 1.0 : 0.0) + 0.8 * exp(-abs(u - 0.062) / 0.007) + 1.0 * (0.020 >= v ? 1.0 : 0.0) + 0.7 * exp(-abs(v - 0.045) / 0.006) + 0.45 * exp(-abs(min(q, t) + 0.016) / 0.005) * (s >= 0.040 ? 1.0 : 0.0);
        }
        else if (kind < 113.5)
        {
            // A knight, going somewhere on a horse
            float p = b < 0.5 ? x : -x;
            d = min(standOval(p + 0.010, y - 0.430, 0.250, 0.105), standOval(p + 0.180, y - 0.450, 0.110, 0.110));
            d = min(d, min(standLine(p, y, 0.180, 0.480, 0.310, 0.700) - 0.062, standLine(p, y, 0.320, 0.720, 0.440, 0.610) - 0.038));
            d = min(d, standLine(p, y, 0.300, 0.760, 0.300, 0.810) - 0.013);
            d = min(d, min(standLine(p, y, 0.180, 0.390, 0.310, 0.300), standLine(p, y, 0.310, 0.300, 0.270, 0.170)) - 0.026);
            d = min(d, standLine(p, y, 0.150, 0.360, 0.150, 0.018) - 0.025);
            d = min(d, min(standLine(p, y, -0.210, 0.390, -0.260, 0.200), standLine(p, y, -0.260, 0.200, -0.220, 0.018)) - 0.026);
            d = min(d, min(standLine(p, y, -0.180, 0.380, -0.110, 0.210), standLine(p, y, -0.110, 0.210, -0.150, 0.018)) - 0.026);
            d = min(d, min(standLine(p, y, -0.270, 0.500, -0.370, 0.440), standLine(p, y, -0.370, 0.440, -0.390, 0.220)) - 0.026);
            d = min(d, standLine(p, y, -0.020, 0.540, -0.010, 0.730) - 0.055);
            d = min(d, max(standOval(p, y - 0.850, 0.052, 0.070), 0.790 - y));
            d = min(d, min(standLine(p, y, -0.010, 0.920, -0.080, 0.970) - 0.018, standLine(p, y, -0.080, 0.970, -0.170, 0.900) - 0.024));
            d = min(d, min(standLine(p, y, 0.000, 0.540, 0.080, 0.400), standLine(p, y, 0.080, 0.400, 0.050, 0.260)) - 0.030);
            d = min(d, min(standLine(p, y, 0.000, 0.720, 0.060, 0.600), standLine(p, y, 0.060, 0.600, 0.140, 0.640)) - 0.022);
            d = min(d, standLine(p, y, 0.120, 0.340, 0.150, 1.150) - 0.009);
            float q = max(max(p - 0.145, -p - 0.120), abs(y - 1.060 - 0.012 * sin(p * 40.0)) - 0.055 - 0.120 * p);
            d = min(d, q);
            lamp = 1.0 * (0.0 >= max(abs(p - 0.030) - 0.028, abs(y - 0.850) - 0.007) ? 1.0 : 0.0) + 0.6 * exp(-abs(q + 0.012) / 0.006) + 0.40 * exp(-abs(y - 0.460 - 0.050 * p) / 0.005) * (0.200 >= abs(p) ? 1.0 : 0.0) + 0.7 * (0.009 >= standLine(p, y, 0.350, 0.710, 0.350, 0.710) ? 1.0 : 0.0);
        }
        else if (kind < 114.5)
        {
            // A sewing machine, half way along a seam
            float p = b < 0.5 ? x : -x;
            d = max(abs(p) - 0.480, abs(y - 0.075) - 0.075);
            d = min(d, max(abs(p - 0.260) - 0.075 - 0.150 * abs(y - 0.380), abs(y - 0.340) - 0.220));
            d = min(d, standLine(p, y, -0.250, 0.620, 0.260, 0.620) - 0.080 - 0.020 * sin(p * 6.0));
            d = min(d, max(abs(p + 0.270) - 0.062, abs(y - 0.500) - 0.120));
            d = min(d, min(standLine(p, y, -0.270, 0.400, -0.270, 0.170) - 0.008, standLine(p, y, -0.300, 0.185, -0.235, 0.185) - 0.010));
            float q = standLine(p, y, 0.430, 0.620, 0.430, 0.620);
            d = min(d, min(max(q - 0.110, 0.070 - q), min(q - 0.030, standLine(p, y, 0.330, 0.620, 0.430, 0.620) - 0.018)));
            d = min(d, min(max(abs(p - 0.120) - 0.034, abs(y - 0.780) - 0.052), max(abs(p - 0.120) - 0.050, abs(abs(y - 0.780) - 0.056) - 0.008)));
            d = min(d, min(standLine(p, y, 0.120, 0.820, -0.200, 0.740), standLine(p, y, -0.200, 0.740, -0.270, 0.400)) - 0.0045);
            float t = 0.165 + 0.018 * sin(p * 22.0) - 0.900 * max(-p - 0.440, 0.0);
            d = min(d, max(abs(y - t) - 0.020, max(p - 0.060, -p - 0.600)));
            float v = p / 0.050;
            v = v - floor(v) - 0.5;
            lamp = 0.8 * exp(-abs(y - 0.620 - 0.026 * sin(p * 46.0)) / 0.007) * (0.200 >= abs(p) ? 1.0 : 0.0) + 1.0 * (0.28 >= abs(v) ? 1.0 : 0.0) * exp(-abs(y - t) / 0.006) * (0.050 >= p ? 1.0 : 0.0) * (p >= -0.590 ? 1.0 : 0.0) + 0.55 * exp(-max(standLine(p, y, -0.270, 0.220, -0.270, 0.220), 0.0) / 0.045) + 0.4 * (sin(y * 190.0) >= 0.0 ? 1.0 : 0.0) * (0.0 >= max(abs(p - 0.120) - 0.028, abs(y - 0.780) - 0.046) ? 1.0 : 0.0);
        }
        else if (kind < 115.5)
        {
            // A moose, up to its knees in the morning
            float p = b < 0.5 ? x : -x;
            d = min(standOval(p + 0.100, y - 0.500, 0.270, 0.135), standOval(p - 0.060, y - 0.560, 0.150, 0.150));
            d = min(d, min(standLine(p, y, 0.120, 0.600, 0.310, 0.630) - 0.075, standLine(p, y, 0.330, 0.630, 0.510, 0.500) - 0.046));
            d = min(d, min(standLine(p, y, 0.520, 0.490, 0.520, 0.490) - 0.054, standLine(p, y, 0.330, 0.560, 0.330, 0.470) - 0.018));
            d = min(d, min(standLine(p, y, 0.120, 0.460, 0.130, 0.220) - 0.034, standLine(p, y, 0.130, 0.220, 0.120, 0.0) - 0.020));
            d = min(d, min(standLine(p, y, 0.030, 0.440, 0.010, 0.220) - 0.032, standLine(p, y, 0.010, 0.220, 0.020, 0.0) - 0.020));
            d = min(d, min(standLine(p, y, -0.280, 0.460, -0.320, 0.230) - 0.038, standLine(p, y, -0.320, 0.230, -0.290, 0.0) - 0.020));
            d = min(d, min(standLine(p, y, -0.220, 0.440, -0.210, 0.230) - 0.034, standLine(p, y, -0.210, 0.230, -0.190, 0.0) - 0.020));
            d = min(d, min(standLine(p, y, -0.350, 0.540, -0.390, 0.480), standLine(p, y, 0.250, 0.700, 0.190, 0.740)) - 0.020);
            float u = abs(p - 0.310);
            d = min(d, standLine(u, y, 0.020, 0.690, 0.110, 0.800) - 0.020);
            float q = standLine(u, y, 0.130, 0.830, 0.290, 0.940) - 0.052;
            d = min(d, q);
            float t = min(min(standLine(u, y, 0.110, 0.850, 0.090, 0.980), standLine(u, y, 0.170, 0.890, 0.160, 1.040)), min(standLine(u, y, 0.230, 0.930, 0.240, 1.080), standLine(u, y, 0.290, 0.950, 0.350, 1.060)));
            d = min(d, t - 0.015);
            lamp = 0.55 * exp(-abs(q + 0.010) / 0.007) + 0.75 * exp(-max(t - 0.003, 0.0) / 0.006) + 0.9 * (0.011 >= standLine(p, y, 0.350, 0.655, 0.350, 0.655) ? 1.0 : 0.0) + 0.35 * exp(-max(y, 0.0) / 0.050) * (0.450 >= abs(p + 0.080) ? 1.0 : 0.0);
        }
        else if (kind < 116.5)
        {
            // A unicorn, stopping to listen
            float p = b < 0.5 ? x : -x;
            d = min(standOval(p + 0.060, y - 0.460, 0.235, 0.105), standOval(p - 0.110, y - 0.490, 0.115, 0.115));
            d = min(d, min(standLine(p, y, 0.140, 0.520, 0.275, 0.760) - 0.058 + 0.050 * max(y - 0.560, 0.0), standLine(p, y, 0.290, 0.785, 0.420, 0.690) - 0.034));
            d = min(d, min(standLine(p, y, 0.262, 0.810, 0.250, 0.870) - 0.012, standLine(p, y, 0.330, 0.800, 0.450, 1.020) - 0.010 + 0.030 * max(y - 0.800, 0.0)));
            d = min(d, min(standLine(p, y, 0.140, 0.430, 0.150, 0.210) - 0.026, standLine(p, y, 0.150, 0.210, 0.140, 0.0) - 0.016));
            d = min(d, min(standLine(p, y, 0.170, 0.440, 0.300, 0.320) - 0.024, standLine(p, y, 0.300, 0.320, 0.250, 0.170) - 0.015));
            d = min(d, min(standLine(p, y, -0.230, 0.420, -0.270, 0.220) - 0.028, standLine(p, y, -0.270, 0.220, -0.240, 0.0) - 0.016));
            d = min(d, min(standLine(p, y, -0.180, 0.420, -0.170, 0.220) - 0.026, standLine(p, y, -0.170, 0.220, -0.150, 0.0) - 0.016));
            float q = min(standLine(p, y, -0.280, 0.520, -0.400, 0.430), standLine(p, y, -0.400, 0.430, -0.410, 0.180)) - 0.030 - 0.020 * sin(y * 16.0);
            float t = min(standLine(p, y, 0.235, 0.830, 0.130, 0.680), standLine(p, y, 0.130, 0.680, 0.020, 0.560)) - 0.030 - 0.014 * sin(y * 60.0);
            d = min(d, min(q, t));
            float v = (y + 0.5 * p) / 0.034;
            v = v - floor(v) - 0.5;
            lamp = 1.2 * exp(-max(standLine(p, y, 0.335, 0.810, 0.450, 1.020) - 0.004, 0.0) / 0.008) * (v >= -0.24 ? 1.0 : 0.0) + 0.6 * exp(-abs(q + 0.012) / 0.006) + 0.6 * exp(-abs(t + 0.012) / 0.006) + 0.9 * (0.009 >= standLine(p, y, 0.312, 0.772, 0.312, 0.772) ? 1.0 : 0.0);
        }
        else if (kind < 117.5)
        {
            // A flying saucer, borrowing a cow
            float q = max(standOval(x, y - 0.900, 0.420, 0.075), -9.0);
            d = min(q, max(standOval(x, y - 0.930, 0.170, 0.150), 0.930 - y));
            d = min(d, max(standOval(x, y - 0.850, 0.170, 0.060), y - 0.860));
            d = min(d, min(standLine(s, y, 0.0, 1.070, 0.0, 1.140) - 0.006, standLine(x, y, 0.0, 1.150, 0.0, 1.150) - 0.016));
            d = min(d, min(standOval(x, y - 0.360, 0.120, 0.058), standOval(x - 0.140, y - 0.390, 0.046, 0.036)));
            d = min(d, min(min(standLine(x, y, -0.085, 0.340, -0.120, 0.250), standLine(x, y, -0.060, 0.340, -0.050, 0.240)), min(standLine(x, y, 0.070, 0.340, 0.050, 0.240), standLine(x, y, 0.090, 0.350, 0.130, 0.260))) - 0.012);
            d = min(d, standLine(x, y, -0.115, 0.385, -0.190, 0.430) - 0.007);
            float t = s - 0.120 - 0.260 * (0.830 - y);
            float v = x / 0.120;
            v = v - floor(v) - 0.5;
            lamp = 0.30 * (0.0 >= t ? 1.0 : 0.0) * (0.820 >= y ? 1.0 : 0.0) * (y >= 0.0 ? 1.0 : 0.0) * (d >= 0.0 ? 1.0 : 0.0) + 0.7 * exp(-abs(t) / 0.008) * (0.820 >= y ? 1.0 : 0.0) * (y >= 0.0 ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(v) * 0.120 - 0.018, abs(y - 0.900) - 0.018) ? 1.0 : 0.0) * (0.360 >= s ? 1.0 : 0.0) + 0.55 * (0.0 >= standOval(x, y - 0.950, 0.130, 0.100) ? 1.0 : 0.0) * (y >= 0.960 ? 1.0 : 0.0);
            d = max(d, -9.0 + 0.0 * t);
        }
        else if (kind < 118.5)
        {
            // A chimney sweep, on the ridge
            float p = b < 0.5 ? x : -x;
            d = max(abs(y - 0.090) - 0.090, abs(p) - 0.460 + 1.2 * y);
            d = min(d, max(abs(p + 0.230) - 0.070, abs(y - 0.230) - 0.190));
            d = min(d, min(max(abs(p + 0.230) - 0.085, abs(y - 0.420) - 0.018), max(abs(p + 0.230) - 0.036, abs(y - 0.470) - 0.050)));
            d = min(d, min(standLine(p, y, 0.020, 0.480, -0.020, 0.180) - 0.024, standLine(p, y, 0.050, 0.480, 0.110, 0.180) - 0.024));
            d = min(d, standLine(p, y, 0.040, 0.500, 0.050, 0.680) - 0.046);
            d = min(d, min(standLine(p, y, 0.060, 0.800, 0.060, 0.800) - 0.044, max(abs(p - 0.066) - 0.036, abs(y - 0.870) - 0.044)));
            d = min(d, standLine(p, y, 0.010, 0.840, 0.120, 0.835) - 0.009);
            d = min(d, min(standLine(p, y, 0.070, 0.700, 0.190, 0.640), standLine(p, y, 0.190, 0.640, 0.230, 0.760)) - 0.017);
            d = min(d, min(standLine(p, y, 0.030, 0.700, -0.060, 0.600), standLine(p, y, -0.060, 0.600, 0.010, 0.520)) - 0.016);
            d = min(d, standLine(p, y, 0.150, 0.380, 0.350, 1.130) - 0.008);
            float q = standLine(p, y, 0.350, 1.130, 0.350, 1.130);
            float t = min(min(standLine(p, y, 0.210, 1.130, 0.490, 1.130), standLine(p, y, 0.350, 0.990, 0.350, 1.270)), min(standLine(p, y, 0.250, 1.030, 0.450, 1.230), standLine(p, y, 0.250, 1.230, 0.450, 1.030)));
            d = min(d, min(t - 0.010, q - 0.040));
            lamp = 0.9 * (q >= 0.105 ? 1.0 : 0.0) * (0.014 >= t ? 1.0 : 0.0) + 0.8 * exp(-max(max(abs(p + 0.230) - 0.036, abs(y - 0.530) - 0.004), 0.0) / 0.022) + 0.5 * (0.0 >= max(abs(p - 0.066) - 0.036, abs(y - 0.842) - 0.007) ? 1.0 : 0.0) + 0.45 * exp(-abs(abs(y - 0.090) - 0.040) / 0.005) * (0.0 >= abs(p) - 0.440 + 1.2 * y ? 1.0 : 0.0);
        }
        else if (kind < 119.5)
        {
            // A bat, hanging about until dark
            d = min(standLine(x, y, -0.560, 1.060, 0.560, 1.100) - 0.024 - 0.010 * sin(x * 9.0), standLine(x, y, 0.260, 1.090, 0.380, 1.200) - 0.013);
            d = min(d, min(standLine(x, y, -0.620, 0.0, -0.550, 1.060) - 0.034, standLine(x, y, -0.570, 0.900, -0.480, 1.240) - 0.018));
            d = min(d, min(standLine(x, y, -0.300, 1.070, -0.360, 0.980) - 0.010, standLine(s, y, 0.035, 1.060, 0.030, 0.940) - 0.011));
            d = min(d, standOval(x, y - 0.760, 0.086, 0.200));
            float q = max(standOval(s - 0.090, y - 0.700, 0.150, 0.300), 0.440 + 0.060 * abs(sin(s * 34.0)) - y);
            d = min(d, q);
            d = min(d, min(standOval(x, y - 0.500, 0.072, 0.080), standOval(s - 0.056, y - 0.410, 0.026 , 0.060)));
            float t = min(standLine(s, y, 0.070, 0.930, 0.150, 0.480), standLine(s, y, 0.080, 0.940, 0.215, 0.560));
            lamp = 0.75 * exp(-max(t - 0.002, 0.0) / 0.006) * (0.0 >= q ? 1.0 : 0.0) + 1.2 * (0.013 >= standLine(s, y, 0.030, 0.488, 0.030, 0.488) ? 1.0 : 0.0) + 0.5 * exp(-abs(standOval(x, y - 0.760, 0.070, 0.180)) / 0.05) * (sin(y * 90.0) >= 0.6 ? 1.0 : 0.0) * (0.0 >= standOval(x, y - 0.760, 0.070, 0.180) ? 1.0 : 0.0) + 0.4 * (0.0 >= max(s - 0.008, abs(y - 0.455) - 0.004) ? 1.0 : 0.0);
        }
        else if (kind < 120.5)
        {
            // A dragonfly, on the end of a reed
            float p = b < 0.5 ? x : -x;
            d = min(standLine(p, y, -0.060, 0.0, 0.010, 0.640) - 0.010, standLine(p, y, 0.130, 0.0, 0.220, 0.420) - 0.009);
            d = min(d, min(standLine(p, y, 0.224, 0.440, 0.244, 0.560) - 0.024, standLine(p, y, -0.180, 0.0, -0.300, 0.340) - 0.008));
            d = min(d, min(standOval(p - 0.040, y - 0.720, 0.085, 0.052), standLine(p, y, 0.140, 0.735, 0.140, 0.735) - 0.044));
            d = min(d, min(standLine(p, y, -0.020, 0.710, -0.260, 0.640), standLine(p, y, -0.260, 0.640, -0.460, 0.560)) - 0.017);
            d = min(d, min(standLine(p, y, 0.060, 0.690, 0.010, 0.620), standLine(p, y, 0.090, 0.690, 0.060, 0.600)) - 0.006);
            a = p - 0.030;
            b = y - 0.750;
            float q = min(standOval(a * 0.500 + b * 0.866 - 0.260, b * 0.500 - a * 0.866, 0.260, 0.052), standOval(-a * 0.500 + b * 0.866 - 0.250, b * 0.500 + a * 0.866, 0.250, 0.056));
            q = min(q, standOval(b * 0.985 - a * 0.174 - 0.290, a * 0.985 + b * 0.174, 0.270, 0.040));
            d = min(d, q);
            float t = p * 1.3 + y;
            float v = t / 0.050;
            v = v - floor(v) - 0.5;
            lamp = 0.8 * exp(-abs(q) / 0.006) + 0.35 * (0.0 >= q ? 1.0 : 0.0) * (abs(v) >= 0.38 ? 1.0 : 0.0) + 1.1 * (0.020 >= standLine(p, y, 0.156, 0.745, 0.156, 0.745) ? 1.0 : 0.0) + 0.7 * (0.010 >= min(standLine(p, y, -0.020, 0.710, -0.260, 0.640), standLine(p, y, -0.260, 0.640, -0.460, 0.560)) ? 1.0 : 0.0) * (v >= 0.0 ? 1.0 : 0.0);
        }
        else if (kind < 121.5)
        {
            // A rhinoceros, who has not seen you
            float p = b < 0.5 ? x : -x;
            d = min(standOval(p + 0.120, y - 0.400, 0.330, 0.190), standOval(p - 0.120, y - 0.440, 0.180, 0.180));
            d = min(d, min(standLine(p, y, 0.220, 0.470, 0.420, 0.360) - 0.100 + 0.120 * max(p - 0.300, 0.0), standOval(p - 0.480, y - 0.300, 0.075, 0.062)));
            d = min(d, standLine(p, y, 0.500, 0.340, 0.600, 0.620) - 0.042 + 0.130 * max(y - 0.340, 0.0));
            d = min(d, standLine(p, y, 0.420, 0.420, 0.450, 0.560) - 0.030 + 0.150 * max(y - 0.420, 0.0));
            d = min(d, min(standOval(p - 0.250, y - 0.620, 0.026, 0.066), standOval(p - 0.310, y - 0.610, 0.024, 0.062)));
            d = min(d, min(standLine(p, y, 0.140, 0.360, 0.150, 0.030), standLine(p, y, 0.040, 0.330, 0.030, 0.030)) - 0.052);
            d = min(d, min(standLine(p, y, -0.340, 0.360, -0.350, 0.030), standLine(p, y, -0.230, 0.330, -0.230, 0.030)) - 0.056);
            d = min(d, standLine(p, y, -0.440, 0.450, -0.480, 0.260) - 0.013);
            d = min(d, min(min(standOval(p + 0.080, y - 0.640, 0.044, 0.022), standLine(p, y, -0.036, 0.660, -0.036, 0.660) - 0.016), standLine(p, y, -0.020, 0.660, 0.006, 0.650) - 0.005));
            float q = min(abs(standLine(p, y, 0.030, 0.560, 0.060, 0.260) - 0.030), abs(standLine(p, y, -0.220, 0.560, -0.240, 0.270) - 0.030));
            lamp = 0.45 * exp(-q / 0.006) * (-0.010 >= d ? 1.0 : 0.0) + 0.9 * (0.011 >= standLine(p, y, 0.375, 0.405, 0.375, 0.405) ? 1.0 : 0.0) + 0.8 * exp(-max(standLine(p, y, 0.520, 0.390, 0.600, 0.610) - 0.004, 0.0) / 0.010) + 0.35 * exp(-max(y, 0.0) / 0.040) * (0.420 >= abs(p + 0.080) ? 1.0 : 0.0);
        }
        else if (kind < 122.5)
        {
            // A skater, going backwards on purpose
            float p = b < 0.5 ? x : -x;
            d = min(standLine(p, y, 0.0, 0.440, 0.030, 0.240) - 0.034, standLine(p, y, 0.030, 0.240, -0.010, 0.050) - 0.022);
            d = min(d, min(standLine(p, y, -0.080, 0.016, 0.080, 0.016) - 0.006, standLine(p, y, -0.010, 0.020, 0.0, 0.050) - 0.022));
            d = min(d, min(standLine(p, y, 0.010, 0.460, -0.250, 0.500) - 0.034, standLine(p, y, -0.250, 0.500, -0.480, 0.620) - 0.021));
            d = min(d, min(standLine(p, y, -0.480, 0.620, -0.510, 0.660) - 0.022, standLine(p, y, -0.550, 0.600, -0.500, 0.720) - 0.006));
            float q = max(standOval(p, y - 0.440, 0.150, 0.085), y - 0.480 - 0.4 * p);
            d = min(d, q);
            d = min(d, standLine(p, y, 0.010, 0.470, 0.130, 0.660) - 0.046);
            d = min(d, min(standLine(p, y, 0.200, 0.790, 0.200, 0.790) - 0.046, standLine(p, y, 0.150, 0.690, 0.180, 0.750) - 0.018));
            d = min(d, min(standLine(p, y, 0.140, 0.680, 0.320, 0.640), standLine(p, y, 0.320, 0.640, 0.500, 0.720)) - 0.015);
            d = min(d, min(standLine(p, y, 0.110, 0.680, -0.060, 0.780), standLine(p, y, -0.060, 0.780, -0.200, 0.920)) - 0.015);
            float t = min(standLine(p, y, 0.150, 0.730, 0.0, 0.700), standLine(p, y, 0.0, 0.700, -0.180, 0.760)) - 0.016 - 0.008 * sin(p * 30.0);
            d = min(d, t);
            float v = p / 0.030;
            v = v - floor(v) - 0.5;
            lamp = 0.8 * (0.0 >= t ? 1.0 : 0.0) * (v >= 0.0 ? 1.0 : 0.0) + 0.6 * exp(-abs(q) / 0.006) + 1.0 * exp(-max(standLine(p, y, -0.080, 0.016, 0.080, 0.016) - 0.002, 0.0) / 0.006) + 0.6 * exp(-abs(standOval(p - 0.200, y - 0.0, 0.420, 0.016)) / 0.004);
        }
        else if (kind < 123.5)
        {
            // A mountain goat, on the only bit there was
            float p = b < 0.5 ? x : -x;
            d = max(standLine(p, y, 0.0, -0.200, 0.0, 0.300) - 0.170 + 0.260 * (y - 0.050) + 0.016 * sin(y * 40.0 + p * 14.0), y - 0.400);
            float q = y - 0.340;
            d = min(d, min(standOval(p + 0.010, q - 0.340, 0.180, 0.105), standOval(p - 0.120, q - 0.380, 0.090, 0.110)));
            d = min(d, min(standLine(p, y, 0.150, 0.760, 0.210, 0.890) - 0.052, standLine(p, y, 0.225, 0.900, 0.310, 0.850) - 0.034));
            d = min(d, standLine(p, y, 0.290, 0.820, 0.270, 0.740) - 0.016 + 0.060 * max(0.800 - y, 0.0));
            d = min(d, min(standLine(p, y, 0.215, 0.940, 0.150, 1.080), standLine(p, y, 0.150, 1.080, 0.020, 1.110)) - 0.019 + 0.050 * max(0.140 - p, 0.0));
            d = min(d, min(standLine(p, y, 0.110, 0.640, 0.070, 0.410), standLine(p, y, 0.150, 0.640, 0.110, 0.410)) - 0.017);
            d = min(d, min(standLine(p, y, -0.120, 0.640, -0.040, 0.410), standLine(p, y, -0.150, 0.640, -0.080, 0.410)) - 0.017);
            d = min(d, standLine(p, y, -0.180, 0.730, -0.230, 0.780) - 0.016);
            float t = min(standLine(p, y, 0.215, 0.940, 0.150, 1.080), standLine(p, y, 0.150, 1.080, 0.020, 1.110));
            float v = (y - p) / 0.034;
            v = v - floor(v) - 0.5;
            lamp = 0.8 * (0.012 >= t ? 1.0 : 0.0) * (v >= 0.0 ? 1.0 : 0.0) + 0.9 * (0.009 >= standLine(p, y, 0.240, 0.910, 0.240, 0.910) ? 1.0 : 0.0) + 0.5 * exp(-abs(y - 0.394) / 0.006) * (0.130 >= abs(p) ? 1.0 : 0.0) + 0.30 * (sin(y * 34.0 + p * 60.0) >= 0.70 ? 1.0 : 0.0) * (-0.020 >= d ? 1.0 : 0.0) * (0.360 >= y ? 1.0 : 0.0);
        }
        else if (kind < 124.5)
        {
            // A rocking horse, with nobody on it, going
            float p = b < 0.5 ? x : -x;
            a = y + 0.12 * p;
            d = min(abs(standLine(p, a, 0.0, 0.760, 0.0, 0.760) - 0.700) - 0.018, 9.0);
            d = max(d, max(abs(p) - 0.500, a - 0.300));
            d = min(d, min(standOval(p + 0.020, a - 0.440, 0.220, 0.105), standOval(p - 0.130, a - 0.470, 0.090, 0.115)));
            d = min(d, min(standLine(p, a, 0.140, 0.500, 0.230, 0.720) - 0.056, standLine(p, a, 0.250, 0.730, 0.350, 0.640) - 0.040));
            d = min(d, min(standLine(p, a, 0.215, 0.780, 0.200, 0.840) - 0.014, standLine(p, a, -0.230, 0.480, -0.340, 0.330) - 0.034));
            d = min(d, min(standLine(p, a, 0.160, 0.400, 0.370, 0.190), standLine(p, a, 0.120, 0.400, 0.250, 0.130)) - 0.024);
            d = min(d, min(standLine(p, a, -0.170, 0.400, -0.350, 0.190), standLine(p, a, -0.130, 0.400, -0.240, 0.130)) - 0.024);
            float q = max(abs(p + 0.020) - 0.075, abs(a - 0.500) - 0.075);
            d = min(d, min(q, standLine(p, a, -0.090, 0.560, -0.110, 0.620) - 0.016));
            float t = min(standLine(p, a, 0.180, 0.800, 0.090, 0.640), standLine(p, a, 0.090, 0.640, 0.080, 0.560)) - 0.026 - 0.012 * sin(a * 70.0);
            d = min(d, t);
            lamp = 0.7 * exp(-abs(q + 0.014) / 0.006) + 0.6 * exp(-abs(t + 0.012) / 0.006) + 0.9 * (0.010 >= standLine(p, a, 0.275, 0.725, 0.275, 0.725) ? 1.0 : 0.0) + 0.7 * (0.0 >= max(abs(standLine(p, a, 0.0, 0.760, 0.0, 0.760) - 0.700) - 0.006, max(abs(p) - 0.470, a - 0.300)) ? 1.0 : 0.0) + 0.5 * (sin(p * 120.0) >= 0.0 ? 1.0 : 0.0) * (0.006 >= standLine(p, a, 0.260, 0.650, 0.110, 0.540) ? 1.0 : 0.0);
        }
        else if (kind < 125.5)
        {
            // A herald, about to be very loud
            float p = b < 0.5 ? x : -x;
            d = min(standLine(p, y, -0.080, 0.430, -0.110, 0.050) - 0.032, standLine(p, y, -0.010, 0.430, 0.050, 0.050) - 0.032);
            d = min(d, min(standLine(p, y, -0.110, 0.030, -0.050, 0.026), standLine(p, y, 0.050, 0.030, 0.110, 0.026)) - 0.024);
            float q = max(abs(p + 0.040) - 0.090 - 0.120 * max(0.620 - y, 0.0), abs(y - 0.540) - 0.160);
            d = min(d, q);
            d = min(d, min(standLine(p, y, -0.020, 0.800, -0.020, 0.800) - 0.052, max(standOval(p + 0.030, y - 0.850, 0.090, 0.040), 0.838 - y)));
            d = min(d, min(standLine(p, y, -0.080, 0.870, -0.170, 0.940), standLine(p, y, -0.170, 0.940, -0.240, 0.900)) - 0.018);
            d = min(d, min(standLine(p, y, 0.010, 0.670, 0.130, 0.690), standLine(p, y, 0.130, 0.690, 0.160, 0.810)) - 0.020);
            d = min(d, min(standLine(p, y, -0.110, 0.670, -0.180, 0.540), standLine(p, y, -0.180, 0.540, -0.090, 0.460)) - 0.020);
            d = min(d, standLine(p, y, 0.030, 0.790, 0.560, 0.900) - 0.009 - 0.300 * max(p - 0.460, 0.0));
            float t = y - 0.795 - 0.207 * (p - 0.050);
            float v = max(abs(p - 0.300) - 0.105, abs(t + 0.170 + 0.012 * sin(p * 40.0)) - 0.150);
            d = min(d, v);
            lamp = 0.8 * exp(-abs(v + 0.014) / 0.006) + 0.9 * (0.040 >= standLine(p, t, 0.300, -0.170, 0.300, -0.170) ? 1.0 : 0.0) + 0.7 * exp(-max(standLine(p, y, 0.050, 0.794, 0.540, 0.896) - 0.002, 0.0) / 0.005) + 0.6 * (0.004 >= abs(q + 0.016) ? 1.0 : 0.0) + 0.6 * (0.0 >= max(abs(p + 0.040) - 0.012, abs(y - 0.540) - 0.140) ? 1.0 : 0.0) + 0.6 * (0.0 >= max(abs(y - 0.600) - 0.012, abs(p + 0.040) - 0.080) ? 1.0 : 0.0);
        }
        else if (kind < 126.5)
        {
            // An airship, nosing up to its mast
            float p = b < 0.5 ? x : -x;
            d = min(standOval(p + 0.080, y - 0.880, 0.460, 0.150), standOval(p + 0.080, y - 0.880, 0.300, 0.168));
            d = min(d, min(standLine(p, y, -0.440, 0.880, -0.580, 1.050) - 0.034, standLine(p, y, -0.440, 0.880, -0.580, 0.710) - 0.034));
            d = min(d, min(standLine(p, y, -0.500, 0.880, -0.620, 0.880) - 0.026, max(abs(p + 0.060) - 0.150, abs(y - 0.680) - 0.040)));
            d = min(d, min(standLine(p, y, -0.180, 0.720, -0.200, 0.760), standLine(p, y, 0.060, 0.720, 0.080, 0.760)) - 0.010);
            d = min(d, min(standLine(p, y, 0.520, 0.0, 0.460, 0.880), standLine(p, y, 0.400, 0.0, 0.460, 0.880)) - 0.012);
            float q = abs(y - 0.180 * floor(y / 0.180) - 0.090);
            d = min(d, max(max(q - 0.007, abs(p - 0.460) - 0.062 * (1.000 - y)), y - 0.800));
            float v = (p + 0.060) / 0.050;
            v = v - floor(v) - 0.5;
            float t = standOval(p + 0.080, y - 0.880, 0.460, 0.150);
            lamp = 1.2 * (0.0 >= max(max(abs(v) * 0.050 - 0.015, abs(y - 0.684) - 0.015), abs(p + 0.060) - 0.130) ? 1.0 : 0.0) + 0.45 * exp(-abs(y - 0.880 - 0.090 * sqrt(max(1.0 - (p + 0.080) * (p + 0.080) / 0.212, 0.0))) / 0.006) * (0.0 >= t ? 1.0 : 0.0) + 0.45 * exp(-abs(y - 0.880 + 0.050 * sqrt(max(1.0 - (p + 0.080) * (p + 0.080) / 0.212, 0.0))) / 0.006) * (0.0 >= t ? 1.0 : 0.0) + 1.0 * exp(-standLine(p, y, 0.460, 0.900, 0.460, 0.900) / 0.030);
        }
        else if (kind < 127.5)
        {
            // Four people having their lunch on a girder
            d = max(abs(x) - 0.600, abs(abs(y - 0.560) - 0.030) - 0.010);
            float q = (x + 0.600) / 0.100;
            q = abs(q - floor(q) - 0.5) * 0.100;
            d = min(d, max(max(abs(q - 0.050 + (y - 0.530) * 0.830) - 0.008, abs(y - 0.560) - 0.030), s - 0.600));
            float v = abs(abs(s - 0.280) - 0.140);
            float t = min(standLine(v, y, 0.0, 0.640, 0.0, 0.780) - 0.044, standLine(v, y, 0.0, 0.885, 0.0, 0.885) - 0.038);
            t = min(t, min(max(v - 0.050, abs(y - 0.914) - 0.012), standLine(v, y, 0.040, 0.760, 0.066, 0.660) - 0.015));
            t = min(t, min(standLine(v, y, 0.020, 0.620, 0.026, 0.430) - 0.017, standLine(v, y, 0.026, 0.420, 0.044, 0.412) - 0.014));
            d = min(d, min(t, min(standLine(s, y, 0.560, 0.590, 0.0, 1.220) - 0.006, standLine(x, y, 0.0, 1.230, 0.0, 1.230) - 0.024)));
            q = x / 0.110;
            v = q - floor(q) - 0.5;
            q = 0.130 + 0.070 * sin(floor(q) * 2.300) + 0.040 * sin(floor(q) * 5.100);
            d = min(d, max(max(abs(v) * 0.110 - 0.050, y - q), s - 0.600));
            a = y / 0.036;
            a = a - floor(a) - 0.5;
            v = x / 0.0275;
            v = v - floor(v) - 0.5;
            lamp = 0.9 * (0.0 >= max(max(abs(v) * 0.0275 - 0.006, abs(a) * 0.036 - 0.009), y - q + 0.014) ? 1.0 : 0.0) * (0.0 >= d ? 1.0 : 0.0) * (0.300 >= y ? 1.0 : 0.0) * (sin(floor(x / 0.0275) * 3.700 + floor(y / 0.036) * 2.900) >= 0.0 ? 1.0 : 0.0) + 0.8 * (0.0 >= max(abs(abs(abs(s - 0.280) - 0.140) - 0.066) - 0.016, abs(y - 0.640) - 0.012) ? 1.0 : 0.0) + 0.8 * exp(-standLine(x, y, 0.0, 1.230, 0.0, 1.230) / 0.030);
        }
        return float3(d, lamp, 0.0);
    }

    float3 standPart8(float kind, float x, float y, float a, float b)
    {
        float s = abs(x);
        float d = 9.0;
        float lamp = 0.0;
        if (kind < 128.5)
        {
            // An ape, at the top of a tall building
            float p = b < 0.5 ? x : -x;
            d = min(max(s - 0.200, y - 0.420), max(s - 0.145, y - 0.640));
            d = min(d, min(max(s - 0.095, y - 0.780), standLine(x, y, 0.0, 0.780, 0.0, 1.000) - 0.014));
            float q = min(standOval(p - 0.010, y - 0.920, 0.115, 0.145), min(standLine(p, y, 0.040, 1.105, 0.040, 1.105) - 0.062, standLine(p, y, 0.070, 1.085, 0.070, 1.085) - 0.044));
            q = min(q, min(standLine(p, y, 0.080, 1.010, 0.230, 1.060) - 0.040, standLine(p, y, 0.230, 1.060, 0.250, 1.260) - 0.032));
            q = min(q, min(standLine(p, y, -0.070, 1.000, -0.200, 0.880) - 0.040, standLine(p, y, -0.200, 0.880, -0.130, 0.740) - 0.032));
            q = min(q, min(standLine(p, y, -0.050, 0.840, -0.110, 0.700) - 0.040, standLine(p, y, 0.060, 0.840, 0.130, 0.700) - 0.040));
            d = min(d, q);
            float t = min(min(standLine(p, y, 0.420, 1.120, 0.600, 1.150) - 0.016, standLine(p, y, 0.460, 1.170, 0.480, 1.080) - 0.008), min(standLine(p, y, 0.600, 1.150, 0.602, 1.200) - 0.010, standLine(p, y, 0.410, 1.160, 0.408, 1.080) - 0.005));
            t = min(t, min(min(standLine(p, y, -0.400, 0.860, -0.560, 0.880) - 0.014, standLine(p, y, -0.430, 0.905, -0.442, 0.825) - 0.007), standLine(p, y, -0.560, 0.880, -0.562, 0.925) - 0.009));
            d = min(d, t);
            a = y / 0.056;
            a = a - floor(a) - 0.5;
            float v = x / 0.047;
            v = v - floor(v) - 0.5;
            lamp = 0.9 * (0.0 >= max(abs(v) * 0.047 - 0.011, abs(a) * 0.056 - 0.016) ? 1.0 : 0.0) * (-0.008 >= d ? 1.0 : 0.0) * (q >= 0.006 ? 1.0 : 0.0) * (0.760 >= y ? 1.0 : 0.0) * (sin(floor(x / 0.047) * 3.100 + floor(y / 0.056) * 2.300) >= -0.300 ? 1.0 : 0.0) + 1.1 * (0.010 >= min(standLine(p, y, 0.046, 1.118, 0.046, 1.118), standLine(p, y, 0.084, 1.116, 0.084, 1.116)) ? 1.0 : 0.0) + 0.6 * (0.004 >= abs(standOval(p - 0.050, y - 0.960, 0.060, 0.070)) ? 1.0 : 0.0) + 0.5 * exp(-abs(q + 0.010) / 0.005);
        }
        else if (kind < 129.5)
        {
            // A sea serpent, three humps of it
            float p = b < 0.5 ? x : -x;
            float q = min(abs(standLine(p, y, -0.020, -0.020, -0.020, -0.020) - 0.170) - 0.050, abs(standLine(p, y, -0.330, -0.030, -0.330, -0.030) - 0.120) - 0.038);
            q = min(q, min(standLine(p, y, 0.250, -0.050, 0.235, 0.300) - 0.056, standLine(p, y, 0.235, 0.300, 0.300, 0.600) - 0.050));
            q = min(q, standLine(p, y, 0.300, 0.600, 0.360, 0.740) - 0.046);
            d = min(q, min(standOval(p - 0.450, y - 0.775, 0.130, 0.050), standOval(p - 0.380, y - 0.800, 0.075, 0.062)));
            d = min(d, standLine(p, y, 0.420, 0.735, 0.550, 0.700) - 0.016);
            d = min(d, min(standLine(p, y, 0.350, 0.840, 0.290, 0.930), standLine(p, y, 0.400, 0.850, 0.370, 0.950)) - 0.012);
            d = min(d, min(standLine(p, y, -0.500, -0.050, -0.560, 0.190) - 0.020, min(standLine(p, y, -0.560, 0.190, -0.640, 0.250), standLine(p, y, -0.560, 0.190, -0.520, 0.280)) - 0.018));
            float t = 0.024 * abs(sin(y * 26.0)) + 0.012;
            d = min(d, min(standLine(p, y, 0.180, 0.080, 0.165, 0.300), standLine(p, y, 0.165, 0.300, 0.245, 0.640)) - t);
            d = min(d, max(abs(standLine(p, y, -0.020, -0.020, -0.020, -0.020) - 0.225) - 0.020 * abs(sin(p * 40.0)), -y));
            lamp = 1.2 * (0.013 >= standLine(p, y, 0.400, 0.812, 0.400, 0.812) ? 1.0 : 0.0) + 0.6 * (sin(y * 48.0 + 5.0 * p) >= 0.55 ? 1.0 : 0.0) * (-0.012 >= q ? 1.0 : 0.0) + 0.5 * exp(-abs(q + 0.010) / 0.005) + 0.4 * (0.050 >= abs(p - 0.500) ? 1.0 : 0.0) * (0.004 >= abs(y - 0.745) ? 1.0 : 0.0);
        }
        else if (kind < 130.5)
        {
            // Somebody crossing on a wire
            float p = b < 0.5 ? x : -x;
            float q = 0.640 + 0.140 * x * x;
            d = max(abs(y - q) - 0.006, s - 0.580);
            d = min(d, min(standLine(s, y, 0.580, 0.0, 0.580, 0.760) - 0.018, standLine(s, y, 0.580, 0.690, 0.640, 0.0) - 0.006));
            d = min(d, max(abs(s - 0.580) - 0.070, abs(y - 0.690) - 0.012));
            d = min(d, min(standLine(p, y, 0.0, 0.840, 0.070, 0.655) - 0.020, standLine(p, y, -0.010, 0.840, -0.070, 0.655) - 0.020));
            d = min(d, min(standLine(p, y, 0.0, 0.850, 0.010, 0.990) - 0.040, standLine(p, y, 0.020, 1.095, 0.020, 1.095) - 0.042));
            d = min(d, max(standOval(p, y - 0.850, 0.085, 0.060), 0.830 - y));
            d = min(d, min(standLine(s, y, 0.030, 0.990, 0.140, 0.920) - 0.015, standLine(p, y, -0.440, 0.880, 0.440, 0.960) - 0.008));
            float t = x / 0.090;
            t = (t - floor(t) - 0.5) * 0.090;
            float v = 0.060 + 0.020 * sin(floor(x / 0.090) * 4.100);
            d = min(d, max(min(standLine(t, y, 0.0, v + 0.050, 0.0, v + 0.050) - 0.026, standOval(t, y, 0.042, v + 0.010)), s - 0.560));
            q = x / 0.080;
            q = (q - floor(q) - 0.5) * 0.080;
            lamp = 1.1 * exp(-standLine(q, y, 0.0, 0.612 + 0.140 * x * x, 0.0, 0.612 + 0.140 * x * x) / 0.012) * (0.560 >= s ? 1.0 : 0.0) + 1.0 * exp(-standLine(s, y, 0.580, 0.790, 0.580, 0.790) / 0.022) + 0.5 * (0.0 >= max(abs(p) - 0.036, abs(y - 0.930) - 0.005) ? 1.0 : 0.0) + 0.5 * (0.0 >= max(abs(p) - 0.036, abs(y - 0.960) - 0.005) ? 1.0 : 0.0);
        }
        else if (kind < 131.5)
        {
            // A pelican, on its own post
            float p = b < 0.5 ? x : -x;
            d = min(max(abs(p + 0.020) - 0.044, y - 0.420), max(abs(p + 0.020) - 0.058, abs(y - 0.425) - 0.016));
            d = min(d, max(abs(p - 0.400) - 0.034, y - 0.230));
            d = min(d, max(abs(p + 0.400) - 0.036, y - 0.300));
            d = min(d, min(standLine(p, y, -0.020, 0.440, -0.010, 0.520), standLine(p, y, 0.030, 0.440, 0.020, 0.520)) - 0.012);
            float q = min(standOval(p + 0.030, y - 0.620, 0.180, 0.115), standLine(p, y, -0.160, 0.620, -0.290, 0.560) - 0.030);
            d = min(d, q);
            d = min(d, min(standLine(p, y, 0.100, 0.650, 0.170, 0.780) - 0.044, standLine(p, y, 0.170, 0.780, 0.090, 0.900) - 0.034));
            d = min(d, min(standLine(p, y, 0.090, 0.900, 0.130, 0.985) - 0.034, standOval(p - 0.150, y - 0.995, 0.066, 0.052)));
            float t = min(standLine(p, y, 0.180, 1.000, 0.500, 0.830) - 0.014, max(standOval(p - 0.310, y - 0.880, 0.150, 0.080), y + 0.530 * p - 1.092));
            d = min(d, min(t, standLine(p, y, 0.110, 1.030, 0.050, 1.060) - 0.012));
            lamp = 1.2 * (0.010 >= standLine(p, y, 0.158, 1.006, 0.158, 1.006) ? 1.0 : 0.0) + 0.6 * exp(-abs(y + 0.530 * p - 1.080) / 0.005) * (0.004 >= t ? 1.0 : 0.0) * (p >= 0.200 ? 1.0 : 0.0) + 0.55 * (sin(p * 60.0 + y * 34.0) >= 0.45 ? 1.0 : 0.0) * (0.0 >= standOval(p + 0.080, y - 0.610, 0.130, 0.070) ? 1.0 : 0.0) + 0.30 * (-0.008 >= t ? 1.0 : 0.0) + 0.9 * exp(-standLine(p, y, 0.400, 0.270, 0.400, 0.270) / 0.026);
        }
        else if (kind < 132.5)
        {
            // A wooden horse, left outside as a present
            float p = b < 0.5 ? x : -x;
            d = min(max(abs(p) - 0.380, abs(y - 0.160) - 0.030), abs(standLine(s, y, 0.270, 0.085, 0.270, 0.085)) - 0.085);
            d = min(d, max(abs(abs(p + 0.020) - 0.200) - 0.050, abs(y - 0.320) - 0.170));
            d = min(d, max(max(abs(p + 0.020) - 0.290, abs(y - 0.590) - 0.150), abs(p + 0.020) + abs(y - 0.590) - 0.390));
            d = min(d, min(standLine(p, y, 0.180, 0.640, 0.300, 0.940) - 0.080, standLine(p, y, 0.320, 0.990, 0.480, 0.880) - 0.052));
            d = min(d, min(standLine(p, y, 0.290, 1.020, 0.275, 1.110) - 0.020, standLine(p, y, 0.330, 1.030, 0.335, 1.115) - 0.018));
            d = min(d, min(standLine(p, y, -0.290, 0.680, -0.390, 0.600), standLine(p, y, -0.390, 0.600, -0.410, 0.330)) - 0.030);
            d = min(d, standLine(p, y, 0.100, 0.780, 0.220, 1.040) - 0.022 - 0.016 * sin(y * 62.0));
            float q = max(abs(p + 0.030) - 0.062, abs(y - 0.570) - 0.062);
            d = min(d, max(min(abs(abs(p + 0.030) - 0.034) - 0.005, max(abs(y / 0.056 - floor(y / 0.056) - 0.5) * 0.056 - 0.005, abs(p + 0.030) - 0.034)), abs(y - 0.350) - 0.160));
            float v = y / 0.060;
            v = abs(v - floor(v) - 0.5) * 0.060;
            lamp = 1.1 * (0.0 >= q ? 1.0 : 0.0) * (standLine(p, y, -0.052, 0.560, -0.052, 0.560) >= 0.016 ? 1.0 : 0.0) * (standLine(p, y, -0.004, 0.560, -0.004, 0.560) >= 0.016 ? 1.0 : 0.0) + 0.45 * (v >= 0.026 ? 1.0 : 0.0) * (0.0 >= max(abs(p + 0.020) - 0.280, abs(y - 0.590) - 0.140) ? 1.0 : 0.0) * (q >= 0.010 ? 1.0 : 0.0) + 1.0 * (0.012 >= standLine(p, y, 0.350, 0.990, 0.350, 0.990) ? 1.0 : 0.0) + 0.6 * exp(-abs(standLine(s, y, 0.270, 0.085, 0.270, 0.085) - 0.052) / 0.006);
        }
        else if (kind < 133.5)
        {
            // An ant, with a leaf a good deal bigger than it is
            float p = b < 0.5 ? x : -x;
            d = min(standOval(p + 0.300, y - 0.300, 0.150, 0.105), standOval(p + 0.060, y - 0.300, 0.110, 0.052));
            d = min(d, min(standOval(p - 0.140, y - 0.330, 0.095, 0.078), standLine(p, y, -0.180, 0.290, -0.120, 0.300) - 0.022));
            d = min(d, min(standLine(p, y, -0.130, 0.300, -0.250, 0.470), standLine(p, y, -0.250, 0.470, -0.330, 0.0)) - 0.013);
            d = min(d, min(standLine(p, y, -0.060, 0.290, -0.110, 0.150), standLine(p, y, -0.110, 0.150, -0.140, 0.0)) - 0.013);
            d = min(d, min(standLine(p, y, 0.0, 0.290, 0.110, 0.180), standLine(p, y, 0.110, 0.180, 0.100, 0.0)) - 0.013);
            d = min(d, min(standLine(p, y, 0.180, 0.390, 0.330, 0.460), standLine(p, y, 0.330, 0.460, 0.440, 0.360)) - 0.009);
            d = min(d, min(standLine(p, y, 0.200, 0.300, 0.270, 0.330), standLine(p, y, 0.270, 0.330, 0.250, 0.400)) - 0.014);
            float q = max(standLine(p, y, -0.180, 0.560, -0.180, 0.560) - 0.430, standLine(p, y, 0.060, 1.030, 0.060, 1.030) - 0.430);
            q = q + max(0.020 * sin(p * 60.0), 0.0);
            d = min(d, min(q, standLine(p, y, 0.220, 0.660, 0.255, 0.390) - 0.012));
            float t = standLine(p, y, -0.380, 0.950, 0.240, 0.640);
            float v = p * 0.450 + y * 0.900 - 0.690;
            v = (v + 1.400 * abs(v) + p * 0.900 - y * 0.450) / 0.085;
            v = abs(v - floor(v) - 0.5) * 0.085;
            lamp = 0.9 * (0.007 >= t ? 1.0 : 0.0) * (0.0 >= q ? 1.0 : 0.0) + 0.5 * (0.005 >= v ? 1.0 : 0.0) * (-0.014 >= q ? 1.0 : 0.0) + 0.5 * exp(-abs(q + 0.010) / 0.005) + 1.1 * (0.013 >= standLine(p, y, 0.165, 0.350, 0.165, 0.350) ? 1.0 : 0.0) + 0.45 * (sin(p * 70.0) >= 0.60 ? 1.0 : 0.0) * (-0.012 >= standOval(p + 0.300, y - 0.300, 0.150, 0.105) ? 1.0 : 0.0);
        }
        else if (kind < 134.5)
        {
            // A panda, with lunch
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(x, y - 0.300, 0.240, 0.290), standOval(x, y - 0.720, 0.185, 0.155));
            d = min(q, standLine(s, y, 0.145, 0.860, 0.145, 0.860) - 0.056);
            float t = min(standLine(s, y, 0.130, 0.120, 0.290, 0.110) - 0.074, standLine(s, y, 0.320, 0.150, 0.320, 0.150) - 0.070);
            t = min(t, min(standLine(p, y, 0.190, 0.460, 0.290, 0.380), standLine(p, y, 0.290, 0.380, 0.200, 0.560)) - 0.050);
            t = min(t, standLine(p, y, -0.190, 0.460, -0.060, 0.340) - 0.050);
            d = min(d, t);
            float v = min(standLine(p, y, 0.120, 0.520, 0.360, 0.860) - 0.010, standLine(p, y, 0.300, 0.780, 0.430, 0.790) - 0.014);
            v = min(v, min(standLine(p, y, 0.350, 0.850, 0.330, 0.980), standLine(p, y, 0.360, 0.860, 0.480, 0.930)) - 0.013);
            d = min(d, v);
            v = min(standLine(p, y, -0.440, 0.0, -0.420, 1.200), standLine(p, y, 0.560, 0.0, 0.540, 1.120)) - 0.020;
            v = min(v, min(standLine(p, y, -0.425, 0.900, -0.560, 1.010), standLine(p, y, -0.425, 0.700, -0.300, 0.790)) - 0.013);
            d = min(d, min(v, min(standLine(p, y, 0.548, 0.700, 0.660, 0.790), standLine(p, y, 0.544, 0.960, 0.430, 1.060)) - 0.013));
            a = y / 0.150;
            a = abs(a - floor(a) - 0.5) * 0.150;
            v = min(standOval(s - 0.075, y - 0.725, 0.046, 0.052), standOval(x, y - 0.660, 0.030, 0.020));
            lamp = 0.62 * (-0.014 >= q ? 1.0 : 0.0) * (t >= 0.008 ? 1.0 : 0.0) * (v >= 0.0 ? 1.0 : 0.0) * (abs(y - 0.520) - 0.050 >= 0.020 ? 1.0 : 0.0) + 1.2 * (0.011 >= standLine(s, y, 0.070, 0.735, 0.070, 0.735) ? 1.0 : 0.0) + 0.7 * (a >= 0.070 ? 1.0 : 0.0) * (abs(p - 0.060) >= 0.350 ? 1.0 : 0.0) * (0.0 >= d ? 1.0 : 0.0);
        }
        else if (kind < 135.5)
        {
            // A cable car, with the mountain a long way down
            float p = b < 0.5 ? x : -x;
            float q = 1.080 + 0.140 * p;
            d = max(abs(y - q) - 0.007, s - 0.660);
            d = min(d, min(standLine(p, y, -0.120, 1.063, -0.120, 0.880) - 0.013, max(abs(p + 0.120) - 0.070, abs(y - 1.070) - 0.018)));
            float t = max(max(abs(p + 0.120) - 0.210, abs(y - 0.720) - 0.150), abs(p + 0.120) + abs(y - 0.720) - 0.310);
            d = min(d, min(t, max(abs(p + 0.120) - 0.225, abs(y - 0.640) - 0.012)));
            float v = min(0.460 - 1.100 * abs(p - 0.300), 0.280 - 0.800 * abs(p + 0.360));
            v = max(v, 0.110 + 0.030 * sin(p * 14.0));
            d = min(d, max(y - v, s - 0.660));
            d = min(d, max(y - 0.460 + 1.100 * abs(p - 0.300), s - 0.660));
            d = min(d, min(standLine(p, y, 0.420, 0.300, 0.450, 1.143), standLine(p, y, 0.480, 0.240, 0.450, 1.143)) - 0.012);
            d = min(d, max(abs(p - 0.450) - 0.080, abs(y - 1.130) - 0.012));
            a = (p + 0.120) / 0.094;
            a = abs(a - floor(a) - 0.5) * 0.094;
            lamp = 1.0 * (0.0 >= max(a - 0.036, abs(y - 0.750) - 0.062) ? 1.0 : 0.0) * (0.185 >= abs(p + 0.120) ? 1.0 : 0.0) * (standLine(p, y, -0.165, 0.720, -0.165, 0.720) >= 0.030 ? 1.0 : 0.0) * (standLine(p, y, 0.020, 0.716, 0.020, 0.716) >= 0.030 ? 1.0 : 0.0) + 0.6 * (y >= 0.320 + 0.030 * sin(p * 70.0) ? 1.0 : 0.0) * (0.460 - 1.100 * abs(p - 0.300) >= y ? 1.0 : 0.0) + 0.5 * exp(-abs(t + 0.008) / 0.004) + 0.8 * exp(-standLine(p, y, 0.450, 1.170, 0.450, 1.170) / 0.020);
        }
        else if (kind < 136.5)
        {
            // A submarine, up for a look round
            float p = b < 0.5 ? x : -x;
            d = min(standOval(p, y - 0.140, 0.600, 0.130), max(max(abs(p - 0.040) - 0.130 + 0.080 * (y - 0.400), y - 0.440), 0.100 - y));
            d = min(d, min(standLine(p, y, 0.0, 0.420, 0.0, 0.860) - 0.014, standLine(p, y, 0.0, 0.860, 0.080, 0.870) - 0.018));
            d = min(d, min(standLine(p, y, 0.070, 0.420, 0.070, 0.620) - 0.008, standLine(p, y, -0.060, 0.420, -0.060, 0.700) - 0.006));
            d = min(d, min(standLine(p, y, -0.090, 0.340, -0.220, 0.340), standLine(p, y, 0.170, 0.340, 0.280, 0.340)) - 0.016);
            d = min(d, min(standLine(p, y, -0.480, 0.160, -0.590, 0.330), standLine(p, y, -0.590, 0.330, -0.540, 0.160)) - 0.020);
            d = min(d, min(standLine(p, y, 0.100, 0.470, 0.100, 0.570) - 0.020, standLine(p, y, 0.100, 0.615, 0.100, 0.615) - 0.026));
            float q = p / 0.110;
            q = (q - floor(q) - 0.5) * 0.110;
            lamp = 1.1 * (0.018 >= standLine(q, y, 0.0, 0.180, 0.0, 0.180) ? 1.0 : 0.0) * (0.430 >= abs(p) ? 1.0 : 0.0) + 1.3 * exp(-standLine(p, y, 0.086, 0.870, 0.086, 0.870) / 0.020) + 0.5 * (0.005 >= abs(y - 0.110) ? 1.0 : 0.0) * (0.540 >= abs(p) ? 1.0 : 0.0) + 0.6 * (0.0 >= max(abs(p - 0.040) - 0.090, abs(y - 0.380) - 0.012) ? 1.0 : 0.0);
        }
        else if (kind < 137.5)
        {
            // A sandcastle, with the tide on its way
            float q = abs(s - 0.300);
            d = min(max(s - 0.300, y - 0.330), max(q - 0.095 + 0.050 * y, y - 0.500));
            d = min(d, max(max(s - 0.130 + 0.050 * (y - 0.300), y - 0.740), -y));
            float v = x / 0.066;
            v = abs(v - floor(v) - 0.5) * 0.066;
            d = min(d, min(max(max(q - 0.085, abs(y - 0.520) - 0.026), 0.016 - v), max(max(s - 0.122, abs(y - 0.760) - 0.028), 0.016 - v)));
            d = min(d, min(max(max(s - 0.200, abs(y - 0.350) - 0.026), 0.016 - v), standLine(x, y, 0.0, 0.740, 0.0, 1.060) - 0.009));
            d = min(d, max(max(x - 0.170, -x), abs(y - 0.990) - 0.062 * (1.0 - x / 0.170)));
            float p = b < 0.5 ? x : -x;
            d = min(d, min(standLine(p, y, 0.520, 0.0, 0.590, 0.420) - 0.014, standLine(p, y, 0.560, 0.430, 0.630, 0.418) - 0.014));
            d = min(d, max(max(abs(p + 0.540) - 0.055 - 0.120 * y, y - 0.200), -y));
            d = min(d, abs(standOval(p + 0.540, y - 0.200, 0.084, 0.120)) - 0.007);
            float t = min(max(s - 0.050, y - 0.140), standLine(x, y, 0.0, 0.140, 0.0, 0.140) - 0.050);
            lamp = 1.0 * (0.0 >= t ? 1.0 : 0.0) + 0.9 * (0.0 >= max(abs(q) - 0.014, abs(y - 0.400) - 0.030) ? 1.0 : 0.0) + 0.9 * (0.0 >= max(s - 0.016, abs(y - 0.600) - 0.036) ? 1.0 : 0.0) + 0.45 * (sin(x * 90.0) * sin(y * 70.0) >= 0.75 ? 1.0 : 0.0) * (-0.010 >= d ? 1.0 : 0.0) * (0.700 >= y ? 1.0 : 0.0) + 0.5 * (sin(x * 60.0) >= 0.35 ? 1.0 : 0.0) * (0.040 >= abs(y - 0.990) ? 1.0 : 0.0) * (0.0 >= max(-x, x - 0.110) ? 1.0 : 0.0);
        }
        else if (kind < 138.5)
        {
            // Somebody going off the high board
            float p = b < 0.5 ? x : -x;
            d = min(standLine(p, y, -0.420, 0.0, -0.420, 1.120) - 0.020, standLine(p, y, -0.300, 0.0, -0.300, 1.000) - 0.014);
            float v = y / 0.080;
            v = abs(v - floor(v) - 0.5) * 0.080;
            d = min(d, max(max(0.030 - v - 0.024, abs(p + 0.360) - 0.060), y - 0.980));
            d = min(d, min(standLine(p, y, -0.440, 1.000, -0.080, 1.010) - 0.014, min(standLine(p, y, -0.440, 0.620, -0.160, 0.625) - 0.012, standLine(p, y, -0.420, 1.110, -0.250, 1.110) - 0.008)));
            d = min(d, min(standLine(p, y, -0.330, 0.840, -0.160, 1.000), standLine(p, y, -0.330, 0.480, -0.200, 0.620)) - 0.008);
            float q = min(standLine(p, y, 0.130, 0.900, 0.230, 0.800) - 0.042, standLine(p, y, 0.230, 0.800, 0.300, 0.640) - 0.036);
            q = min(q, min(standLine(p, y, 0.130, 0.910, -0.010, 0.900) - 0.026, standLine(p, y, -0.010, 0.900, -0.120, 0.930) - 0.018));
            q = min(q, min(standLine(p, y, 0.330, 0.560, 0.330, 0.560) - 0.042, min(standLine(p, y, 0.300, 0.650, 0.390, 0.520), standLine(p, y, 0.390, 0.520, 0.410, 0.390)) - 0.018));
            d = min(d, q);
            d = min(d, max(max(abs(p - 0.340) - 0.260, y - 0.110), 0.090 + 0.014 * sin(p * 40.0) - y));
            d = min(d, min(max(abs(p - 0.080) - 0.014, y - 0.130), max(abs(p - 0.600) - 0.014, y - 0.130)));
            lamp = 0.9 * (0.006 >= abs(y - 0.080 - 0.012 * sin(p * 40.0)) ? 1.0 : 0.0) * (0.250 >= abs(p - 0.340) ? 1.0 : 0.0) + 0.5 * (0.005 >= abs(y - 0.045 - 0.012 * sin(p * 40.0 + 2.0)) ? 1.0 : 0.0) * (0.250 >= abs(p - 0.340) ? 1.0 : 0.0) + 1.0 * exp(-standLine(p, y, -0.420, 1.150, -0.420, 1.150) / 0.026) + 0.8 * (0.018 >= standLine(p, y, 0.200, 0.840, 0.250, 0.760) ? 1.0 : 0.0);
        }
        else if (kind < 139.5)
        {
            // A sphinx, with a question
            float p = b < 0.5 ? x : -x;
            d = min(max(max(abs(p) - 0.580, y - 0.120), -y), max(standOval(p + 0.250, y - 0.260, 0.270, 0.200), 0.100 - y));
            d = min(d, min(standLine(p, y, 0.140, 0.190, 0.500, 0.165) - 0.052, standLine(p, y, -0.420, 0.160, -0.200, 0.160) - 0.056));
            d = min(d, min(standLine(p, y, -0.200, 0.360, 0.080, 0.460) - 0.110, standLine(p, y, 0.120, 0.240, 0.140, 0.560) - 0.120));
            float q = abs(p - 0.160);
            float t = max(max(q - 0.090 - 0.420 * (1.020 - y), y - 1.000), 0.500 - y);
            t = max(t, q - 0.210);
            d = min(d, min(t, standOval(p - 0.170, y - 0.960, 0.150, 0.100)));
            d = min(d, min(standLine(p, y, 0.200, 1.030, 0.270, 1.100) - 0.014, max(abs(p - 0.180) - 0.024, abs(y - 0.610) - 0.120)));
            d = min(d, min(standLine(p, y, -0.480, 0.240, -0.560, 0.360), standLine(p, y, -0.560, 0.360, -0.500, 0.480)) - 0.018);
            float v = (y + 0.55 * q) / 0.050;
            v = v - floor(v);
            a = min(standOval(q - 0.044, y - 0.880, 0.024, 0.012), max(q - 0.040, abs(y - 0.765) - 0.007));
            lamp = 0.5 * (0.34 >= v ? 1.0 : 0.0) * (-0.006 >= t ? 1.0 : 0.0) * (max(q, abs(y - 0.830) * 0.8) >= 0.100 ? 1.0 : 0.0) + 1.2 * (0.0 >= a ? 1.0 : 0.0) + 0.5 * exp(-abs(max(q - 0.100, abs(y - 0.830) - 0.125)) / 0.005) * (0.0 >= t ? 1.0 : 0.0) + 0.5 * (0.005 >= abs(y - 0.060) ? 1.0 : 0.0) * (0.560 >= abs(p) ? 1.0 : 0.0);
        }
        else if (kind < 140.5)
        {
            // A crab with both claws up
            d = standOval(x, y - 0.420, 0.330, 0.190);
            float q = min(standLine(s, y, 0.270, 0.460, 0.440, 0.600) - 0.040, standLine(s, y, 0.440, 0.600, 0.400, 0.760) - 0.034);
            float t = max(standOval(s - 0.400, y - 0.900, 0.130, 0.170), 0.034 - standLine(s, y, 0.400, 0.920, 0.350, 1.120));
            d = min(d, min(q, t));
            d = min(d, min(standLine(s, y, 0.260, 0.340, 0.470, 0.380), standLine(s, y, 0.470, 0.380, 0.560, 0.0)) - 0.022);
            d = min(d, min(standLine(s, y, 0.240, 0.300, 0.390, 0.280), standLine(s, y, 0.390, 0.280, 0.440, 0.0)) - 0.020);
            d = min(d, min(standLine(s, y, 0.180, 0.270, 0.270, 0.200), standLine(s, y, 0.270, 0.200, 0.300, 0.0)) - 0.018);
            d = min(d, min(standLine(s, y, 0.090, 0.590, 0.100, 0.700) - 0.014, standLine(s, y, 0.100, 0.725, 0.100, 0.725) - 0.034));
            lamp = 1.2 * (0.016 >= standLine(s, y, 0.104, 0.728, 0.104, 0.728) ? 1.0 : 0.0) + 0.6 * exp(-abs(standOval(x, y - 0.400, 0.260, 0.130)) / 0.006) * (y >= 0.360 ? 1.0 : 0.0) + 0.7 * (0.007 >= abs(y - 0.360 - 1.600 * x * x) ? 1.0 : 0.0) * (0.110 >= s ? 1.0 : 0.0) + 0.7 * (0.014 >= min(standLine(s, y, 0.170, 0.470, 0.170, 0.470), standLine(s, y, 0.060, 0.510, 0.060, 0.510)) ? 1.0 : 0.0) + 0.5 * exp(-abs(t + 0.016) / 0.005);
        }
        else if (kind < 141.5)
        {
            // A cockerel, telling everybody
            float p = b < 0.5 ? x : -x;
            d = min(standLine(p, y, -0.060, 0.0, -0.060, 0.300) - 0.040, max(abs(p + 0.060) - 0.130, abs(y - 0.300) - 0.018));
            d = min(d, min(standLine(p, y, -0.110, 0.310, -0.090, 0.460), standLine(p, y, 0.0, 0.310, 0.0, 0.460)) - 0.014);
            float q = min(standOval(p + 0.040, y - 0.580, 0.220, 0.145), standLine(p, y, 0.090, 0.620, 0.190, 0.860) - 0.075);
            q = min(q, standLine(p, y, 0.215, 0.940, 0.215, 0.940) - 0.066);
            d = min(d, q);
            d = min(d, min(standLine(p, y, 0.260, 0.960, 0.350, 1.040) - 0.012, standLine(p, y, 0.265, 0.930, 0.360, 0.930) - 0.010));
            d = min(d, min(standLine(p, y, 0.150, 1.010, 0.150, 1.010) - 0.034, min(standLine(p, y, 0.200, 1.034, 0.200, 1.034) - 0.036, standLine(p, y, 0.244, 1.020, 0.244, 1.020) - 0.028)));
            d = min(d, standOval(p - 0.268, y - 0.860, 0.022, 0.044));
            float t = min(abs(standLine(p, y, -0.220, 0.560, -0.220, 0.560) - 0.280), min(abs(standLine(p, y, -0.200, 0.580, -0.200, 0.580) - 0.200), abs(standLine(p, y, -0.240, 0.520, -0.240, 0.520) - 0.360))) - 0.024;
            d = min(d, max(max(t, p + 0.170), 0.500 - y - 0.300 * (p + 0.170)));
            float v = min(min(standLine(p, y, 0.430, 1.080, 0.520, 1.150), standLine(p, y, 0.450, 0.985, 0.570, 0.985)), standLine(p, y, 0.430, 0.890, 0.520, 0.830));
            d = min(d, v - 0.009);
            lamp = 1.2 * (0.013 >= standLine(p, y, 0.228, 0.950, 0.228, 0.950) ? 1.0 : 0.0) + 1.0 * (0.006 >= v ? 1.0 : 0.0) + 0.6 * (0.006 >= abs(standOval(p + 0.060, y - 0.590, 0.130, 0.080)) ? 1.0 : 0.0) + 0.5 * (sin(p * 70.0 - y * 50.0) >= 0.50 ? 1.0 : 0.0) * (0.0 >= standOval(p + 0.060, y - 0.590, 0.120, 0.070) ? 1.0 : 0.0) + 0.55 * (0.0 >= max(t + 0.018, p + 0.190) ? 1.0 : 0.0) * (y >= 0.520 ? 1.0 : 0.0);
        }
        else if (kind < 142.5)
        {
            // A hammock, and somebody in it
            float p = b < 0.5 ? x : -x;
            float q = 0.300 + 0.620 * x * x;
            d = max(max(q - y - 0.050, y - q - 0.010), s - 0.440);
            d = min(d, standLine(s, y, 0.440, 0.420, 0.545, 0.560) - 0.007);
            float v = s - 0.560 - 0.060 * sin(y * 2.4);
            d = min(d, max(abs(v) - 0.030 + 0.010 * y, abs(y - 0.480) - 0.480));
            float t = s - 0.600;
            a = y - 0.980;
            b = min(min(standLine(t, a, 0.0, 0.0, -0.170, 0.090), standLine(t, a, -0.170, 0.090, -0.300, -0.030)), min(standLine(t, a, 0.0, 0.0, -0.100, -0.060), standLine(t, a, -0.100, -0.060, -0.180, -0.200)));
            b = min(b, min(min(standLine(t, a, 0.0, 0.0, 0.060, 0.160), standLine(t, a, 0.060, 0.160, 0.0, 0.240)), standLine(t, a, 0.0, 0.0, 0.130, -0.080)));
            d = min(d, b - 0.024 - 0.010 * abs(sin(70.0 * (t + a))));
            q = min(max(standOval(p + 0.020, y - 0.360, 0.230, 0.085), 0.300 + 0.620 * x * x - y), standLine(p, y, -0.310, 0.440, -0.310, 0.440) - 0.052);
            d = min(d, min(q, min(standLine(p, y, 0.240, 0.360, 0.330, 0.500), standLine(p, y, 0.200, 0.360, 0.270, 0.500)) - 0.018));
            d = min(d, min(standOval(p + 0.310, y - 0.478, 0.095, 0.018), standOval(p + 0.310, y - 0.505, 0.048, 0.040)));
            d = min(d, min(standLine(p, y, -0.060, 0.480, -0.030, 0.600) - 0.014, max(abs(p + 0.030) - 0.034 - 0.180 * (y - 0.640), abs(y - 0.640) - 0.036)));
            lamp = 0.9 * (0.0 >= max(abs(p + 0.030) - 0.026 - 0.180 * (y - 0.640), abs(y - 0.648) - 0.020) ? 1.0 : 0.0) + 0.8 * (sin(x * 66.0) >= 0.20 ? 1.0 : 0.0) * (0.017 >= abs(y - 0.278 - 0.620 * x * x) ? 1.0 : 0.0) * (0.430 >= s ? 1.0 : 0.0) + 0.6 * (0.050 >= abs(p + 0.310) ? 1.0 : 0.0) * (0.006 >= abs(y - 0.490) ? 1.0 : 0.0) + 0.8 * (0.026 >= standLine(s, y, 0.560, 0.930, 0.560, 0.930) ? 1.0 : 0.0);
        }
        else if (kind < 143.5)
        {
            // A spider who has nearly finished
            float q = min(standLine(s, y, 0.560, 0.0, 0.540, 1.160), standLine(x, y, -0.560, 1.120, 0.560, 1.090)) - 0.022;
            float v = abs(y - 0.620);
            float t = max(s, v) + 0.41 * min(s, v);
            b = min(min(s, v), abs(s - v) * 0.707);
            a = t / 0.086;
            a = abs(a - floor(a) - 0.5) * 0.086;
            d = min(q, max(min(b, a) - 0.0055, t - 0.500));
            d = min(d, min(min(standOval(x, y - 0.560, 0.070, 0.090), standLine(x, y, 0.0, 0.670, 0.0, 0.670) - 0.044), standLine(s, y, 0.014, 0.715, 0.014, 0.715) - 0.012));
            d = min(d, min(min(standLine(s, y, 0.030, 0.680, 0.130, 0.790), standLine(s, y, 0.130, 0.790, 0.120, 0.920)), min(standLine(s, y, 0.030, 0.670, 0.160, 0.720), standLine(s, y, 0.160, 0.720, 0.240, 0.800))) - 0.011);
            d = min(d, min(min(standLine(s, y, 0.030, 0.650, 0.150, 0.640), standLine(s, y, 0.150, 0.640, 0.230, 0.520)), min(standLine(s, y, 0.030, 0.640, 0.120, 0.560), standLine(s, y, 0.120, 0.560, 0.140, 0.390))) - 0.011);
            lamp = 0.8 * (0.0 >= max(min(b, a) - 0.003, t - 0.500) ? 1.0 : 0.0) * (sin(x * 47.0 + 3.0 * y) * sin(y * 53.0) >= 0.55 ? 1.0 : 0.0) + 1.2 * (0.009 >= standLine(s, y, 0.016, 0.690, 0.016, 0.690) ? 1.0 : 0.0) + 0.8 * (0.0 >= max(abs(s) - 0.012 - 0.500 * abs(y - 0.560), abs(y - 0.560) - 0.040) ? 1.0 : 0.0);
        }
        return float3(d, lamp, 0.0);
    }

    float3 standPart9(float kind, float x, float y, float a, float b)
    {
        float s = abs(x);
        float d = 9.0;
        float lamp = 0.0;
        if (kind < 144.5)
        {
            // A tortoise, still going
            float p = b < 0.5 ? x : -x;
            float q = max(standOval(p + 0.040, y - 0.300, 0.420, 0.430), 0.290 - y);
            d = min(q, max(abs(p + 0.040) - 0.440, abs(y - 0.270) - 0.034));
            d = min(d, min(standLine(p, y, 0.360, 0.300, 0.500, 0.500) - 0.058, standOval(p - 0.560, y - 0.560, 0.110, 0.078)));
            d = min(d, max(max(abs(abs(p + 0.040) - 0.290) - 0.074, y - 0.280), -y));
            d = min(d, max(max(abs(abs(p + 0.040) - 0.310) - 0.100, y - 0.050), -y));
            d = min(d, standLine(p, y, -0.440, 0.270, -0.580, 0.200) - 0.020);
            float t = p + 0.040;
            float v = min(abs(abs(t) - 0.120 - 0.180 * (0.560 - y)), max(abs(y - 0.560), abs(t) - 0.260));
            v = min(v, max(abs(abs(t) - 0.250 + 0.300 * (y - 0.400)), y - 0.560));
            lamp = 1.0 * (0.009 >= v ? 1.0 : 0.0) * (-0.020 >= q ? 1.0 : 0.0) + 1.2 * (0.014 >= standLine(p, y, 0.590, 0.585, 0.590, 0.585) ? 1.0 : 0.0) + 0.7 * (0.005 >= abs(y - 0.540 + 0.300 * (p - 0.600)) ? 1.0 : 0.0) * (p >= 0.590 ? 1.0 : 0.0) * (0.660 >= p ? 1.0 : 0.0) + 0.6 * (0.006 >= abs(y - 0.268) ? 1.0 : 0.0) * (0.430 >= abs(t) ? 1.0 : 0.0);
        }
        else if (kind < 145.5)
        {
            // A fiddler, on the roof
            float p = b < 0.5 ? x : -x;
            d = max(max(abs(p) * 0.780 + y - 0.470, y - 0.440), -y);
            d = min(d, max(max(abs(p) - 0.360, y - 0.300), -y));
            d = min(d, max(abs(p - 0.260) - 0.050, abs(y - 0.360) - 0.130));
            d = min(d, max(abs(p - 0.260) - 0.066, abs(y - 0.490) - 0.016));
            float q = min(standLine(p, y, -0.050, 0.440, -0.080, 0.640), standLine(p, y, 0.070, 0.420, 0.020, 0.650)) - 0.030;
            q = min(q, max(abs(p + 0.030) - 0.076 - 0.130 * (0.860 - y), abs(y - 0.740) - 0.140));
            q = min(q, min(standLine(p, y, -0.020, 0.965, -0.020, 0.965) - 0.064, max(abs(p + 0.020) - 0.100, abs(y - 1.012) - 0.010)));
            q = min(q, max(abs(p + 0.020) - 0.058, abs(y - 1.045) - 0.036));
            q = min(q, min(standLine(p, y, 0.030, 0.860, 0.180, 0.780), standLine(p, y, 0.180, 0.780, 0.240, 0.920)) - 0.024);
            q = min(q, min(standLine(p, y, -0.090, 0.850, -0.210, 0.740), standLine(p, y, -0.210, 0.740, -0.080, 0.690)) - 0.024);
            float t = min(standOval(p - 0.090, y - 0.900, 0.080, 0.040), standLine(p, y, 0.100, 0.905, 0.290, 0.950) - 0.012);
            q = min(q, min(t, standLine(p, y, -0.110, 0.680, 0.190, 1.060) - 0.007));
            d = min(d, q);
            float v = y / 0.060;
            v = v - floor(v);
            lamp = 1.0 * (0.0 >= max(abs(abs(p) - 0.170) - 0.044, abs(y - 0.160) - 0.056) ? 1.0 : 0.0) * (abs(abs(p) - 0.170) >= 0.008 ? 1.0 : 0.0) * (abs(y - 0.160) >= 0.006 ? 1.0 : 0.0) + 0.45 * (0.14 >= v ? 1.0 : 0.0) * (0.450 >= abs(p) * 0.780 + y ? 1.0 : 0.0) * (y >= 0.300 ? 1.0 : 0.0) * (abs(p - 0.260) >= 0.040 ? 1.0 : 0.0) * (0.700 >= q ? 1.0 : 0.0) * (q >= 0.020 ? 1.0 : 0.0) + 0.9 * (0.004 >= abs(t + 0.010) ? 1.0 : 0.0) + 0.7 * (0.0 >= max(abs(p) - 0.034, y - 0.130) ? 1.0 : 0.0);
        }
        else if (kind < 146.5)
        {
            // A fox, sitting down to think
            float p = b < 0.5 ? x : -x;
            float q = min(max(standOval(p + 0.080, y - 0.220, 0.215, 0.250), -y), standLine(p, y, -0.040, 0.360, 0.080, 0.600) - 0.105);
            q = min(q, max(max(abs(p - 0.130) - 0.046, y - 0.540), -y));
            q = min(q, max(abs(p - 0.170) - 0.080, abs(y - 0.024) - 0.024));
            float t = min(standLine(p, y, 0.110, 0.780, 0.110, 0.780) - 0.118, standLine(p, y, 0.150, 0.770, 0.330, 0.700) - 0.048 + 0.120 * max(p - 0.180, 0.0));
            t = min(t, max(max(abs(p - 0.030 + 0.160 * (y - 0.860)) - 0.340 * (1.050 - y), y - 1.050), 0.830 - y));
            t = min(t, max(max(abs(p - 0.150) - 0.320 * (1.040 - y), y - 1.040), 0.830 - y));
            a = min(standLine(p, y, -0.200, 0.060, -0.440, 0.090) - 0.060, standLine(p, y, -0.440, 0.110, -0.500, 0.340) - 0.082 + 0.100 * max(y - 0.300, 0.0));
            a = min(a, standLine(p, y, -0.500, 0.340, -0.420, 0.520) - 0.070 + 0.300 * max(y - 0.340, 0.0));
            d = min(min(q, t), a);
            lamp = 1.2 * (0.0 >= standOval(p - 0.170, y - 0.800, 0.026, 0.013) ? 1.0 : 0.0) + 1.0 * (0.020 >= standLine(p, y, 0.334, 0.700, 0.334, 0.700) ? 1.0 : 0.0) + 0.8 * (0.005 >= abs(y - 0.735 - 0.300 * (p - 0.140)) ? 1.0 : 0.0) * (p >= 0.120 ? 1.0 : 0.0) * (0.300 >= p ? 1.0 : 0.0) + 0.8 * (-0.012 >= a ? 1.0 : 0.0) * (y >= 0.420 + 0.020 * sin(p * 90.0) ? 1.0 : 0.0) + 0.6 * (0.060 - abs(p - 0.120 - 0.300 * (y - 0.520)) >= 0.0 ? 1.0 : 0.0) * (0.110 >= abs(y - 0.520) ? 1.0 : 0.0) * (sin(y * 110.0 + 30.0 * p) >= 0.30 ? 1.0 : 0.0) + 0.6 * (0.0 >= max(abs(p - 0.040 + 0.160 * (y - 0.860)) - 0.200 * (1.020 - y), 0.900 - y) ? 1.0 : 0.0);
        }
        else if (kind < 147.5)
        {
            // A crow, on a signpost with four ways to go
            float p = b < 0.5 ? x : -x;
            d = standLine(p, y, 0.0, 0.0, 0.0, 0.820) - 0.026;
            d = min(d, max(max(abs(p - 0.210) - 0.230, abs(y - 0.690) - 0.052), (p - 0.440) + abs(y - 0.690)  - 0.010));
            d = min(d, max(max(abs(p + 0.190) - 0.220, abs(y - 0.550) - 0.050), -(p + 0.410) + abs(y - 0.550) - 0.010));
            d = min(d, max(max(abs(p - 0.150) - 0.180, abs(y - 0.415) - 0.046), (p - 0.330) + abs(y - 0.415) - 0.010));
            d = min(d, max(max(abs(p) - 0.090 + 0.300 * y, y - 0.110), -y));
            float q = min(standOval(p + 0.010 + 0.500 * (y - 0.940), y - 0.940, 0.165, 0.112), standLine(p, y, 0.130, 1.075, 0.130, 1.075) - 0.080);
            q = min(q, max(standLine(p, y, 0.180, 1.080, 0.290, 1.040) - 0.036 + 0.260 * max(p - 0.190, 0.0), 0.0));
            q = min(q, standLine(p, y, -0.120, 0.900, -0.330, 0.790) - 0.044);
            q = min(q, min(standLine(p, y, 0.010, 0.880, 0.020, 0.820), standLine(p, y, 0.050, 0.880, 0.060, 0.750)) - 0.009);
            d = min(d, q);
            float t = max(abs(p - 0.200) - 0.150, abs(y - 0.690) - 0.014);
            t = min(t, max(abs(p + 0.190) - 0.150, abs(y - 0.550) - 0.014));
            t = min(t, max(abs(p - 0.150) - 0.110, abs(y - 0.415) - 0.012));
            lamp = 1.0 * (0.0 >= t ? 1.0 : 0.0) * (sin(p * 96.0) + 0.6 * sin(p * 211.0) >= -0.20 ? 1.0 : 0.0) + 1.3 * (0.015 >= standLine(p, y, 0.155, 1.092, 0.155, 1.092) ? 1.0 : 0.0) + 0.6 * (0.005 >= abs(standOval(p + 0.040 + 0.500 * (y - 0.940), y - 0.930, 0.100, 0.052)) ? 1.0 : 0.0);
        }
        else if (kind < 148.5)
        {
            // A fire engine, with its ladder up
            float p = b < 0.5 ? x : -x;
            d = max(abs(p) - 0.540, abs(y - 0.250) - 0.110);
            d = min(d, max(max(abs(p - 0.420) - 0.125, y - 0.520), 0.130 - y));
            d = min(d, max(abs(p - 0.560) - 0.030, abs(y - 0.165) - 0.026));
            float q = min(standLine(p, y, -0.330, 0.110, -0.330, 0.110), standLine(p, y, 0.330, 0.110, 0.330, 0.110));
            d = min(max(d, 0.128 - q), q - 0.106);
            float t = 0.500 * (p + 0.300) - 0.866 * (y - 0.400);
            a = 0.866 * (p + 0.300) + 0.500 * (y - 0.400);
            a = 0.500 * (y - 0.400) * 1.732 + 0.500 * (p + 0.300);
            t = 0.866 * (p + 0.300) - 0.500 * (y - 0.400);
            float v = a / 0.062;
            v = abs(v - floor(v) - 0.5) * 0.062;
            d = min(d, max(max(min(abs(abs(t) - 0.042) - 0.010, max(v - 0.007, abs(t) - 0.042)), a - 0.780), -a));
            d = min(d, max(abs(p + 0.300) - 0.080, abs(y - 0.385) - 0.034));
            d = min(d, max(abs(p - 0.420) - 0.040, abs(y - 0.540) - 0.030));
            d = min(d, min(standLine(t, a, 0.0, 0.930, 0.0, 0.930) - 0.040, max(abs(t) - 0.044, abs(a - 0.830) - 0.070)));
            d = min(d, max(abs(t) - 0.075, abs(a - 0.770) - 0.016));
            lamp = 1.3 * exp(-standLine(p, y, 0.420, 0.590, 0.420, 0.590) / 0.030) + 1.0 * (0.0 >= max(abs(p - 0.440) - 0.070, abs(y - 0.430) - 0.050) ? 1.0 : 0.0) + 0.8 * (0.008 >= abs(q - 0.050) ? 1.0 : 0.0) + 0.8 * (0.008 >= abs(y - 0.250) ? 1.0 : 0.0) * (0.400 >= abs(p + 0.120) ? 1.0 : 0.0) + 0.8 * (0.0 >= max(abs(abs(p + 0.120) - 0.100) - 0.070, abs(y - 0.310) - 0.022) ? 1.0 : 0.0) + 1.0 * (0.024 >= standLine(p, y, 0.540, 0.230, 0.540, 0.230) ? 1.0 : 0.0);
        }
        else if (kind < 149.5)
        {
            // A witch, going over
            float p = b < 0.5 ? x : -x;
            d = min(standLine(p, y, -0.420, 0.640, 0.420, 0.760) - 0.012, 9.0);
            float q = max(max(abs(y - 0.640 - 0.143 * (p + 0.420)) - 0.018 + 0.340 * (p + 0.400), p + 0.400), -0.640 - p);
            d = min(d, q);
            float t = max(max(abs(p + 0.020 - 0.350 * (y - 0.800)) - 0.055 - 0.260 * (0.960 - y), y - 0.960), 0.690 - y);
            t = min(t, max(max(y - 0.900 - 0.400 * (p + 0.060), 0.710 - 0.120 * (p + 0.300) - y + 0.020 * sin(p * 40.0)), max(p + 0.040, -0.360 - p)));
            t = min(t, min(standLine(p, y, 0.040, 0.720, 0.140, 0.600), standLine(p, y, 0.140, 0.600, 0.090, 0.500)) - 0.026);
            t = min(t, min(standLine(p, y, 0.090, 0.500, 0.160, 0.485) - 0.020, standLine(p, y, 0.070, 0.900, 0.230, 0.745) - 0.024));
            a = min(standLine(p, y, 0.095, 1.010, 0.095, 1.010) - 0.058, standLine(p, y, 0.130, 1.010, 0.185, 0.985) - 0.014);
            a = min(a, standLine(p, y, -0.020, 1.035, 0.215, 1.070) - 0.013);
            a = min(a, max(max(abs(p - 0.080 + 0.420 * (y - 1.060)) - 0.420 * (1.240 - y), y - 1.240), 1.040 - y));
            d = min(d, min(t, a));
            float v = min(standOval(p + 0.290, y - 0.735, 0.036, 0.062), standLine(p, y, -0.280, 0.822, -0.280, 0.822) - 0.034);
            v = min(v, min(max(abs(p + 0.302) - 0.010, abs(y - 0.860) - 0.022), max(abs(p + 0.262) - 0.010, abs(y - 0.862) - 0.022)));
            v = min(v, standLine(p, y, -0.315, 0.700, -0.390, 0.800) - 0.010);
            d = min(d, v);
            b = standLine(p, y, -0.060, 0.820, -0.060, 0.820);
            lamp = 1.2 * (0.010 >= standLine(p, y, 0.120, 1.022, 0.120, 1.022) ? 1.0 : 0.0) + 1.1 * (0.007 >= min(standLine(p, y, -0.270, 0.828, -0.270, 0.828), standLine(p, y, -0.294, 0.828, -0.294, 0.828)) ? 1.0 : 0.0) + 0.7 * (-0.004 >= q ? 1.0 : 0.0) * (sin((y - 0.143 * p) * 190.0) >= 0.30 ? 1.0 : 0.0) + 1.0 * (0.007 >= abs(b - 0.470) ? 1.0 : 0.0) + 0.35 * (0.462 >= b ? 1.0 : 0.0) * (d >= 0.0 ? 1.0 : 0.0);
        }
        else if (kind < 150.5)
        {
            // A swordfish, right out of the water
            float p = b < 0.5 ? x : -x;
            float t = 0.800 * (p - 0.020) + 0.600 * (y - 0.660);
            a = -0.600 * (p - 0.020) + 0.800 * (y - 0.660) + 0.300 * t * t;
            float q = standOval(t, a, 0.360, 0.112);
            d = min(q, standLine(t, a, 0.300, 0.020, 0.680, 0.060) - 0.030 + 0.050 * max(t - 0.300, 0.0));
            d = min(d, max(max(a - 0.250 + 0.700 * abs(t - 0.150), 0.040 - a), -0.040 - t));
            d = min(d, standLine(t, a, -0.200, 0.0, -0.400, -0.020) - 0.044);
            d = min(d, min(standLine(t, a, -0.390, -0.010, -0.540, 0.200), standLine(t, a, -0.390, -0.010, -0.560, -0.180)) - 0.034);
            d = min(d, standLine(t, a, 0.120, -0.080, 0.020, -0.230) - 0.020);
            b = y - 0.090 - 0.030 * sin(p * 21.0);
            d = min(d, max(max(b, -y), abs(p) - 0.560));
            float v = min(min(standLine(p, y, -0.420, 0.120, -0.520, 0.330), standLine(p, y, -0.320, 0.120, -0.310, 0.260)), min(standLine(p, y, -0.240, 0.110, -0.140, 0.270), standLine(p, y, -0.470, 0.100, -0.640, 0.220)));
            d = min(d, v - 0.010);
            lamp = 1.2 * (0.017 >= standLine(t, a, 0.270, 0.026, 0.270, 0.026) ? 1.0 : 0.0) + 0.8 * (0.006 >= abs(a + 0.030) ? 1.0 : 0.0) * (0.280 >= abs(t) ? 1.0 : 0.0) + 0.6 * (sin(t * 70.0) >= 0.50 ? 1.0 : 0.0) * (0.0 >= standOval(t, a - 0.030, 0.270, 0.050) ? 1.0 : 0.0) + 0.9 * (0.007 >= abs(b) ? 1.0 : 0.0) * (0.560 >= abs(p) ? 1.0 : 0.0) + 1.0 * (0.007 >= v ? 1.0 : 0.0) + 0.8 * (0.012 >= min(standLine(p, y, -0.560, 0.390, -0.560, 0.390), min(standLine(p, y, -0.330, 0.330, -0.330, 0.330), standLine(p, y, -0.110, 0.320, -0.110, 0.320))) ? 1.0 : 0.0);
        }
        else if (kind < 151.5)
        {
            // A tall pole of faces, one on another
            d = max(s - 0.150, abs(y - 0.580) - 0.580);
            d = min(d, max(max(s - 0.520, y - 0.960 + 0.140 * s), 0.830 + 0.180 * s - y + 0.030 * abs(sin(s * 30.0))));
            d = min(d, max(max(abs(s - 0.110) - 0.042, y - 1.230 + 0.400 * abs(s - 0.120)), 1.120 - y));
            d = min(d, max(max(abs(x) - 0.050, abs(y - 1.000) - 0.040), 0.0));
            float v = y / 0.385;
            b = floor(v);
            v = (v - b - 0.5) * 0.385;
            d = min(d, max(max(s - 0.190, abs(v - 0.150) - 0.020), y - 1.150));
            float q = min(abs(standLine(s, v, 0.068, 0.048, 0.068, 0.048) - 0.038) - 0.009, standLine(s, v, 0.068, 0.048, 0.068, 0.048) - 0.014);
            float t = max(standOval(x, v + 0.082, 0.112, 0.040), 0.0);
            a = max(max(s - 0.030 - 0.200 * (0.030 - v), v - 0.030), -0.030 - v);
            lamp = (1.1 * (0.0 >= q ? 1.0 : 0.0) * (0.150 >= s ? 1.0 : 0.0) + 0.9 * (0.0 >= t ? 1.0 : 0.0) * (abs(v + 0.082) >= 0.010 ? 1.0 : 0.0) * (abs(sin(x * 60.0)) >= 0.20 ? 1.0 : 0.0) + 0.7 * (0.0 >= a ? 1.0 : 0.0) + 0.8 * (0.008 >= abs(v - 0.112 - 0.300 * s) ? 1.0 : 0.0) * (0.130 >= s ? 1.0 : 0.0) + 0.7 * (0.007 >= abs(y - 0.900 + 0.150 * s) ? 1.0 : 0.0) * (0.150 >= abs(s - 0.340) ? 1.0 : 0.0)) * (1.150 >= y ? 1.0 : 0.0);
        }
        else if (kind < 152.5)
        {
            // A racing yacht, leaning on the wind
            float p = b < 0.5 ? x : -x;
            float t = p + 0.200 * (y - 0.150);
            d = max(max(y - 0.190 - 0.060 * abs(t), 0.050 - y), abs(t) - 0.440 - 0.500 * (y - 0.160));
            d = min(d, standLine(t, y, 0.020, 0.150, 0.020, 1.180) - 0.010);
            float q = max(max(t - 0.000, 0.260 - y), y - 1.150);
            q = max(q, -0.380 * sqrt(max(1.0 - (y - 0.240) / 0.930, 0.0)) - t);
            a = max(max(0.045 - t, 0.240 - y), t - 0.045 - 0.400 * (1.060 - y) * (0.700 + 0.700 * (y - 0.240)));
            d = min(d, min(abs(q) - 0.007, abs(a) - 0.007));
            d = min(d, standLine(t, y, 0.020, 0.250, -0.380, 0.250) - 0.011);
            float v = min(min(standLine(t, y, -0.300, 0.290, -0.300, 0.290) - 0.028, standLine(t, y, -0.210, 0.285, -0.210, 0.285) - 0.028), standLine(t, y, -0.120, 0.285, -0.120, 0.285) - 0.028);
            v = min(v, max(abs(t + 0.210) - 0.140, abs(y - 0.230) - 0.036));
            d = min(d, v);
            b = y / 0.170;
            b = abs(b - floor(b) - 0.5) * 0.170;
            lamp = 0.7 * (0.004 >= b ? 1.0 : 0.0) * (-0.010 >= q ? 1.0 : 0.0) + 0.35 * (-0.008 >= q ? 1.0 : 0.0) * (sin(y * 9.0) >= 0.0 ? 1.0 : 0.0) + 0.6 * (0.006 >= abs(y - 0.300 - 1.300 * t) ? 1.0 : 0.0) * (-0.008 >= a ? 1.0 : 0.0) + 0.9 * (0.007 >= abs(y - 0.140 - 0.040 * abs(t)) ? 1.0 : 0.0) * (0.420 >= abs(t) ? 1.0 : 0.0) + 1.2 * (0.018 >= standLine(t, y, 0.020, 1.190, 0.020, 1.190) ? 1.0 : 0.0) + 0.8 * (0.050 >= standLine(t, y, -0.180, 0.800, -0.180, 0.800) ? 1.0 : 0.0) * (standLine(t, y, -0.180, 0.800, -0.180, 0.800) >= 0.026 ? 1.0 : 0.0);
        }
        else if (kind < 153.5)
        {
            // A snake, and somebody playing to it
            float p = b < 0.5 ? x : -x;
            float q = max(max(abs(p - 0.240) - 0.150 - 0.200 * y * (1.0 - 2.4 * y), y - 0.330), -y);
            d = min(q, max(abs(p - 0.240) - 0.150, abs(y - 0.335) - 0.016));
            float t = 0.240 + 0.085 * sin((y - 0.330) * 13.0);
            a = max(max(abs(p - t) - 0.038, y - 0.960), 0.320 - y);
            float v = min(standOval(p - 0.215, y - 0.900, 0.105, 0.130), standOval(p - 0.160, y - 1.030, 0.085, 0.048));
            v = min(v, min(standLine(p, y, 0.080, 1.020, 0.030, 1.035), standLine(p, y, 0.080, 1.020, 0.030, 0.995)) - 0.006);
            d = min(d, min(a, v));
            b = min(max(max(abs(p + 0.330) - 0.120 - 0.050 * sin(y * 8.0), y - 0.430), 0.080 - y), standOval(p + 0.310, y - 0.060, 0.260, 0.066));
            b = min(b, min(standLine(p, y, -0.300, 0.530, -0.300, 0.530) - 0.072, max(standOval(p + 0.310, y - 0.600, 0.100, 0.066), 0.0)));
            b = min(b, min(standLine(p, y, -0.290, 0.390, -0.150, 0.310), standLine(p, y, -0.150, 0.310, -0.080, 0.440)) - 0.024);
            b = min(b, min(standLine(p, y, -0.230, 0.505, -0.010, 0.420) - 0.012, max(standLine(p, y, 0.015, 0.410, 0.015, 0.410) - 0.034, 0.0)));
            b = min(b, standLine(p, y, -0.120, 0.460, -0.090, 0.490) - 0.024);
            d = min(d, b);
            lamp = 0.8 * (sin(p * 60.0) * sin(y * 60.0) >= 0.35 ? 1.0 : 0.0) * (-0.012 >= q ? 1.0 : 0.0) + 0.8 * (sin(y * 80.0) >= 0.40 ? 1.0 : 0.0) * (-0.014 >= a ? 1.0 : 0.0) * (0.780 >= y ? 1.0 : 0.0) + 1.2 * (0.013 >= standLine(p, y, 0.136, 1.042, 0.136, 1.042) ? 1.0 : 0.0) + 0.8 * (0.006 >= abs(standOval(p - 0.215, y - 0.900, 0.060, 0.080)) ? 1.0 : 0.0) + 1.1 * (0.018 >= standLine(p, y, -0.290, 0.610, -0.290, 0.610) ? 1.0 : 0.0) + 0.6 * (0.005 >= min(abs(y - 0.590 - 0.300 * (p + 0.310)), abs(y - 0.590 + 0.400 * (p + 0.310))) ? 1.0 : 0.0) * (0.0 >= standOval(p + 0.310, y - 0.600, 0.096, 0.062) ? 1.0 : 0.0);
        }
        else if (kind < 154.5)
        {
            // A rhinoceros, looking for somebody to disagree with
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.100, y - 0.390, 0.420, 0.225), standOval(p - 0.200, y - 0.480, 0.190, 0.170));
            q = min(q, standLine(p, y, 0.280, 0.440, 0.470, 0.320) - 0.115);
            q = min(q, standLine(p, y, 0.470, 0.300, 0.600, 0.250) - 0.078);
            d = min(q, max(max(min(abs(p + 0.380), abs(p - 0.180)) - 0.072, y - 0.360), -y));
            d = min(d, max(max(min(abs(p + 0.230), abs(p - 0.060)) - 0.060, y - 0.360), -y));
            d = min(d, standLine(p, y, 0.625, 0.290, 0.720, 0.560) - 0.050 + 0.165 * max(y - 0.290, 0.0));
            d = min(d, standLine(p, y, 0.500, 0.380, 0.530, 0.500) - 0.034 + 0.180 * max(y - 0.380, 0.0));
            d = min(d, min(standLine(p, y, 0.330, 0.520, 0.330, 0.630), standLine(p, y, 0.250, 0.540, 0.220, 0.630)) - 0.030);
            d = min(d, standLine(p, y, -0.500, 0.440, -0.580, 0.270) - 0.014);
            float v = min(abs(p - 0.080 + 0.200 * (y - 0.400)), abs(p + 0.260 - 0.160 * (y - 0.400)));
            v = min(v, max(abs(y - 0.300 + 0.150 * p), abs(p + 0.090) - 0.170));
            lamp = 0.9 * (0.007 >= v ? 1.0 : 0.0) * (-0.020 >= q ? 1.0 : 0.0) + 1.3 * (0.015 >= standLine(p, y, 0.455, 0.370, 0.455, 0.370) ? 1.0 : 0.0) + 0.6 * (0.005 >= abs(y - 0.235 - 0.100 * (p - 0.560)) ? 1.0 : 0.0) * (p >= 0.520 ? 1.0 : 0.0) * (0.640 >= p ? 1.0 : 0.0) + 0.8 * (-0.008 >= max(d, 0.330 - y) ? 1.0 : 0.0) * (p >= 0.600 ? 1.0 : 0.0);
        }
        else if (kind < 155.5)
        {
            // A lion, on the only high place for miles
            float p = b < 0.5 ? x : -x;
            d = max(max(max(abs(p + 0.020) - 0.560 + 0.500 * y, y - 0.330 - 0.120 * p), p - 0.620 + 0.300 * (0.400 - y)), -y);
            float q = min(standLine(p, y, -0.250, 0.610, 0.080, 0.660) - 0.092, standLine(p, y, 0.080, 0.660, 0.150, 0.720) - 0.100);
            q = min(q, min(standLine(p, y, -0.310, 0.590, -0.340, 0.330), standLine(p, y, -0.210, 0.590, -0.170, 0.330)) - 0.038);
            q = min(q, min(standLine(p, y, 0.070, 0.600, 0.090, 0.350), standLine(p, y, 0.150, 0.620, 0.210, 0.360)) - 0.036);
            q = min(q, min(standLine(p, y, -0.330, 0.640, -0.500, 0.560), standLine(p, y, -0.500, 0.560, -0.560, 0.720)) - 0.014);
            q = min(q, standOval(p + 0.560, y - 0.750, 0.034, 0.050));
            a = atan2(y - 0.850, p - 0.160);
            float v = standLine(p, y, 0.160, 0.850, 0.160, 0.850);
            a = v - 0.180 - 0.022 * sin(a * 13.0);
            float t = min(standLine(p, y, 0.220, 0.870, 0.220, 0.870) - 0.095, standLine(p, y, 0.260, 0.835, 0.320, 0.825) - 0.066);
            d = min(d, min(min(q, a), t));
            lamp = 0.8 * (0.16 >= abs(sin(atan2(y - 0.850, p - 0.160) * 13.0)) ? 1.0 : 0.0) * (-0.010 >= a ? 1.0 : 0.0) * (t >= 0.012 ? 1.0 : 0.0) + 1.3 * (0.013 >= standLine(p, y, 0.265, 0.890, 0.265, 0.890) ? 1.0 : 0.0) + 1.0 * (0.0 >= standOval(p - 0.372, y - 0.850, 0.020, 0.015) ? 1.0 : 0.0) + 0.6 * (0.005 >= abs(y - 0.822) ? 1.0 : 0.0) * (p >= 0.280 ? 1.0 : 0.0) * (0.380 >= p ? 1.0 : 0.0) + 0.6 * (0.10 >= abs(sin(26.0 * y + 7.0 * p + 1.5 * sin(9.0 * p))) ? 1.0 : 0.0) * (0.300 + 0.120 * p >= y ? 1.0 : 0.0) * (-0.020 >= d ? 1.0 : 0.0);
        }
        else if (kind < 156.5)
        {
            // A stegosaurus, who has never had a quick thought
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.020, y - 0.360, 0.370, 0.190), standLine(p, y, -0.280, 0.330, -0.560, 0.200) - 0.100 + 0.260 * max(-p - 0.280, 0.0));
            q = min(q, standLine(p, y, -0.560, 0.200, -0.720, 0.200) - 0.026);
            q = min(q, standLine(p, y, 0.280, 0.320, 0.480, 0.210) - 0.085 + 0.160 * max(p - 0.280, 0.0));
            q = min(q, standLine(p, y, 0.480, 0.215, 0.600, 0.195) - 0.052);
            d = min(q, max(max(min(abs(p + 0.170), abs(p + 0.030)) - 0.060, y - 0.330), -y));
            d = min(d, max(max(min(abs(p - 0.180), abs(p - 0.280)) - 0.045, y - 0.300), -y));
            float v = (p + 0.560) / 0.180;
            a = (v - floor(v) - 0.5) * 0.180;
            v = floor(v) * 0.180 - 0.470;
            float t = 0.590 - 1.500 * (v + 0.020) * (v + 0.020);
            b = 0.260 - 0.700 * (v + 0.020) * (v + 0.020);
            b = max(abs(a) + 0.380 * abs(y - t) - 0.360 * b - 0.012, max(p - 0.480, -0.560 - p));
            d = min(d, b);
            d = min(d, min(standLine(p, y, -0.600, 0.200, -0.660, 0.360), standLine(p, y, -0.680, 0.200, -0.750, 0.340)) - 0.014);
            lamp = 0.9 * (0.005 >= abs(b + 0.026) ? 1.0 : 0.0) * (q >= 0.010 ? 1.0 : 0.0) + 0.7 * (0.004 >= abs(a) ? 1.0 : 0.0) * (-0.026 >= b ? 1.0 : 0.0) * (q >= 0.010 ? 1.0 : 0.0) + 1.3 * (0.012 >= standLine(p, y, 0.560, 0.222, 0.560, 0.222) ? 1.0 : 0.0) + 0.7 * (0.004 >= abs(y - 0.180) ? 1.0 : 0.0) * (p >= 0.560 ? 1.0 : 0.0) * (0.650 >= p ? 1.0 : 0.0) + 0.7 * (0.022 >= standLine(a, y, 0.0, 0.350 - 0.300 * v * v, 0.0, 0.350 - 0.300 * v * v) ? 1.0 : 0.0) * (-0.020 >= q ? 1.0 : 0.0);
        }
        else if (kind < 157.5)
        {
            // A crocodile, open
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.180, y - 0.150, 0.360, 0.120), standLine(p, y, -0.440, 0.140, -0.780, 0.060) - 0.090 + 0.200 * max(-p - 0.440, 0.0));
            q = min(q, standLine(p, y, 0.120, 0.170, 0.260, 0.190) - 0.100);
            q = min(q, standLine(p, y, 0.260, 0.130, 0.720, 0.090) - 0.052 + 0.040 * max(p - 0.260, 0.0));
            float t = standLine(p, y, 0.240, 0.250, 0.600, 0.580) - 0.062 + 0.045 * max(p - 0.240, 0.0);
            q = min(q, min(t, standLine(p, y, 0.600, 0.610, 0.600, 0.610) - 0.052));
            q = min(q, standLine(p, y, 0.240, 0.320, 0.240, 0.320) - 0.066);
            float v = p / 0.076;
            a = (v - floor(v) - 0.5) * 0.076;
            b = max(abs(a) - 0.030 + 0.600 * (y - 0.130), max(abs(p - 0.500) - 0.190, 0.120 - y));
            v = (0.737 * (p - 0.240) + 0.676 * (y - 0.250)) / 0.076;
            s = 0.737 * (y - 0.250) - 0.676 * (p - 0.240);
            v = max(abs((v - floor(v) - 0.5) * 0.076) - 0.030 - 0.600 * (s + 0.050), max(abs(v * 0.076 - 0.280) - 0.190, s + 0.040));
            b = min(b, v);
            v = p / 0.090;
            v = abs(v - floor(v) - 0.5) * 0.090;
            v = max(v + 0.700 * (y - 0.330 + 0.450 * abs(p + 0.180)), max(abs(p + 0.260) - 0.300, 0.130 - y));
            d = min(min(q, b), min(v, max(max(min(abs(p + 0.400), abs(p - 0.050)) - 0.050, y - 0.120), -y)));
            lamp = 1.0 * (-0.004 >= b ? 1.0 : 0.0) * (q >= 0.0 ? 1.0 : 0.0) + 1.4 * (0.024 >= standLine(p, y, 0.245, 0.335, 0.245, 0.335) ? 1.0 : 0.0) + 0.6 * (0.20 >= abs(sin(p * 40.0)) ? 1.0 : 0.0) * (0.30 >= abs(sin(y * 40.0)) ? 1.0 : 0.0) * (0.0 >= standOval(p + 0.180, y - 0.150, 0.330, 0.090) ? 1.0 : 0.0);
        }
        else if (kind < 158.5)
        {
            // An ostrich, running
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.080, y - 0.560, 0.250, 0.150), standOval(p + 0.300, y - 0.620, 0.150, 0.105));
            float t = min(standLine(p, y, 0.120, 0.600, 0.230, 0.740), standLine(p, y, 0.230, 0.740, 0.200, 0.980)) - 0.030;
            t = min(t, min(standLine(p, y, 0.215, 1.010, 0.215, 1.010) - 0.052, standLine(p, y, 0.240, 1.010, 0.340, 0.990) - 0.022));
            a = min(standLine(p, y, -0.020, 0.460, 0.200, 0.360), standLine(p, y, 0.200, 0.360, 0.330, 0.140)) - 0.028;
            a = min(a, standLine(p, y, 0.330, 0.140, 0.420, 0.160) - 0.020);
            a = min(a, min(standLine(p, y, -0.120, 0.460, -0.140, 0.260), standLine(p, y, -0.140, 0.260, -0.360, 0.100)) - 0.028);
            a = min(a, standLine(p, y, -0.360, 0.100, -0.400, 0.010) - 0.020);
            d = min(min(q, t), a);
            float v = abs(sin(34.0 * p + 18.0 * y));
            lamp = 0.8 * (0.14 >= v ? 1.0 : 0.0) * (-0.020 >= q ? 1.0 : 0.0) * (0.060 >= p ? 1.0 : 0.0) + 1.4 * (0.014 >= standLine(p, y, 0.235, 1.022, 0.235, 1.022) ? 1.0 : 0.0) + 0.8 * (0.030 >= abs(p - 0.215 + 0.080 * (y - 0.860)) ? 1.0 : 0.0) * (0.30 >= abs(sin(y * 90.0)) ? 1.0 : 0.0) * (0.080 >= abs(y - 0.840) ? 1.0 : 0.0);
        }
        else if (kind < 159.5)
        {
            // A polar bear, on what is left
            float p = b < 0.5 ? x : -x;
            float q = min(standLine(p, y, -0.260, 0.480, 0.120, 0.450) - 0.150, standLine(p, y, 0.120, 0.470, 0.340, 0.420) - 0.100);
            q = min(q, min(standLine(p, y, 0.340, 0.420, 0.420, 0.400) - 0.085, standLine(p, y, 0.420, 0.390, 0.530, 0.360) - 0.045));
            q = min(q, standLine(p, y, 0.330, 0.510, 0.330, 0.510) - 0.034);
            q = min(q, min(standLine(p, y, -0.330, 0.420, -0.340, 0.200), standLine(p, y, -0.200, 0.420, -0.170, 0.200)) - 0.062);
            q = min(q, min(standLine(p, y, 0.030, 0.400, 0.020, 0.200), standLine(p, y, 0.150, 0.420, 0.200, 0.200)) - 0.056);
            d = max(q, 0.150 - y);
            float t = max(max(abs(p) - 0.600 + 0.450 * abs(y - 0.100), y - 0.160), -y);
            d = min(d, t);
            lamp = 1.3 * (0.013 >= standLine(p, y, 0.430, 0.420, 0.430, 0.420) ? 1.0 : 0.0) + 1.2 * (0.022 >= standLine(p, y, 0.565, 0.372, 0.565, 0.372) ? 1.0 : 0.0) + 0.8 * (0.006 >= abs(y - 0.100 - 0.012 * sin(p * 22.0)) ? 1.0 : 0.0) * (0.540 >= abs(p) ? 1.0 : 0.0) + 0.5 * (0.050 >= abs(p + 0.120 + 0.300 * sin(floor(y * 30.0))) ? 1.0 : 0.0) * (0.004 >= abs(y - 0.050) ? 1.0 : 0.0);
        }
        return float3(d, lamp, 0.0);
    }

    float3 standPart10(float kind, float x, float y, float a, float b)
    {
        float s = abs(x);
        float d = 9.0;
        float lamp = 0.0;
        if (kind < 160.5)
        {
            // A piper, on a hill, in the wind
            float p = b < 0.5 ? x : -x;
            d = max(y - 0.200 * cos(1.900 * p) , -y);
            float q = min(standLine(p, y, -0.060, 0.180, -0.050, 0.420), standLine(p, y, 0.080, 0.180, 0.050, 0.420)) - 0.030;
            q = min(q, max(abs(p) - 0.070 - 0.260 * (0.620 - y), abs(y - 0.520) - 0.110));
            q = min(q, max(abs(p) - 0.085, abs(y - 0.700) - 0.110));
            q = min(q, min(standLine(p, y, 0.020, 0.900, 0.020, 0.900) - 0.066, max(abs(p - 0.010) - 0.085, abs(y - 0.950) - 0.024)));
            float t = standOval(p - 0.170, y - 0.700, 0.150, 0.092);
            t = min(t, standLine(p, y, 0.060, 0.870, 0.150, 0.770) - 0.012);
            t = min(t, min(standLine(p, y, 0.220, 0.640, 0.300, 0.430), standLine(p, y, -0.060, 0.770, 0.200, 0.600)) - 0.016);
            b = min(standLine(p, y, 0.130, 0.760, -0.120, 1.180), min(standLine(p, y, 0.120, 0.760, -0.210, 1.060), standLine(p, y, 0.150, 0.760, -0.010, 1.140))) - 0.012;
            b = min(b, min(standLine(p, y, -0.080, 1.110, -0.120, 1.180), min(standLine(p, y, -0.150, 0.998, -0.210, 1.060), standLine(p, y, 0.018, 1.070, -0.010, 1.140))) - 0.024);
            a = max(abs(y - 0.640 - 0.040 * sin(16.0 * p)) - 0.030, abs(p + 0.190) - 0.130);
            d = min(min(min(d, q), min(t, b)), a);
            float v = max(abs(p) - 0.070 - 0.260 * (0.620 - y), abs(y - 0.520) - 0.100);
            lamp = 0.9 * (0.0 >= v ? 1.0 : 0.0) * max((0.18 >= abs(sin(p * 60.0)) ? 1.0 : 0.0), (0.18 >= abs(sin(y * 60.0)) ? 1.0 : 0.0)) + 0.8 * (0.006 >= abs(standOval(p - 0.170, y - 0.700, 0.120, 0.066)) ? 1.0 : 0.0) + 1.0 * (0.018 >= min(standLine(p, y, -0.125, 1.190, -0.125, 1.190), min(standLine(p, y, -0.216, 1.066, -0.216, 1.066), standLine(p, y, -0.013, 1.150, -0.013, 1.150))) ? 1.0 : 0.0) + 0.8 * (0.008 >= abs(y - 0.940) ? 1.0 : 0.0) * (0.080 >= abs(p - 0.010) ? 1.0 : 0.0);
        }
        else if (kind < 161.5)
        {
            // A tractor, with the plough down
            float p = b < 0.5 ? x : -x;
            float q = min(standLine(p, y, -0.180, 0.240, -0.180, 0.240) - 0.240, standLine(p, y, 0.340, 0.130, 0.340, 0.130) - 0.130);
            d = max(abs(p - 0.180) - 0.260, abs(y - 0.370) - 0.090);
            d = min(d, max(abs(p + 0.160) - 0.200, abs(y - 0.480) - 0.060));
            float t = max(max(abs(p + 0.160 + 0.040 * (y - 0.600)) - 0.180, y - 0.860), 0.460 - y);
            float v = max(abs(p + 0.160) - 0.140, abs(y - 0.680) - 0.120);
            d = min(d, min(max(t, -v), max(abs(p + 0.160) - 0.215, abs(y - 0.860) - 0.024)));
            d = min(d, standLine(p, y, 0.300, 0.440, 0.300, 0.720) - 0.020);
            d = min(max(d, 0.024 - q), q);
            b = min(standLine(p, y, -0.140, 0.720, -0.140, 0.720) - 0.052, standLine(p, y, -0.150, 0.520, -0.140, 0.640) - 0.046);
            b = min(b, standLine(p, y, -0.110, 0.620, 0.000, 0.600) - 0.014);
            a = min(standLine(p, y, -0.380, 0.300, -0.720, 0.220) - 0.018, min(standLine(p, y, -0.520, 0.270, -0.600, 0.020), standLine(p, y, -0.660, 0.240, -0.740, 0.020)) - 0.024);
            d = min(d, min(a, b));
            v = atan2(y - 0.240, p + 0.180);
            lamp = 0.9 * (0.007 >= abs(standLine(p, y, -0.180, 0.240, -0.180, 0.240) - 0.130) ? 1.0 : 0.0) + 0.9 * (0.006 >= abs(standLine(p, y, 0.340, 0.130, 0.340, 0.130) - 0.068) ? 1.0 : 0.0) + 0.8 * (0.30 >= abs(sin(v * 8.0)) ? 1.0 : 0.0) * (0.022 >= abs(standLine(p, y, -0.180, 0.240, -0.180, 0.240) - 0.210) ? 1.0 : 0.0) + 1.4 * (0.024 >= standLine(p, y, 0.425, 0.390, 0.425, 0.390) ? 1.0 : 0.0) + 0.8 * (0.110 >= abs(p - 0.210) ? 1.0 : 0.0) * (0.30 >= abs(sin(p * 90.0)) ? 1.0 : 0.0) * (0.050 >= abs(y - 0.370) ? 1.0 : 0.0);
        }
        else if (kind < 162.5)
        {
            // A seal, with everybody's ball
            float p = b < 0.5 ? x : -x;
            d = max(max(abs(p) - 0.300 + 0.300 * y, y - 0.230), -y);
            d = min(d, max(abs(p) - 0.270, abs(y - 0.230) - 0.022));
            float q = min(standLine(p, y, -0.200, 0.330, 0.060, 0.360) - 0.090, standLine(p, y, 0.060, 0.370, 0.140, 0.580) - 0.098 + 0.080 * max(y - 0.370, 0.0));
            q = min(q, min(standLine(p, y, 0.140, 0.580, 0.130, 0.720) - 0.078, standLine(p, y, 0.130, 0.730, 0.200, 0.840) - 0.046));
            q = min(q, min(standLine(p, y, -0.220, 0.330, -0.360, 0.420) - 0.040, min(standLine(p, y, -0.360, 0.420, -0.480, 0.400), standLine(p, y, -0.360, 0.420, -0.420, 0.540)) - 0.030));
            q = min(q, standLine(p, y, 0.110, 0.400, 0.300, 0.280) - 0.034);
            float t = standLine(p, y, 0.240, 1.000, 0.240, 1.000) - 0.122;
            d = min(d, min(q, t));
            float v = abs(p - 0.240) - 0.090 * sqrt(max(1.0 - (y - 1.000) * (y - 1.000) / 0.0149, 0.0));
            lamp = 1.0 * (-0.008 >= t ? 1.0 : 0.0) * max((0.005 >= abs(v) ? 1.0 : 0.0), max((0.005 >= abs(p - 0.240) ? 1.0 : 0.0), (0.005 >= abs(t + 0.008) ? 1.0 : 0.0))) + 1.3 * (0.014 >= standLine(p, y, 0.155, 0.765, 0.155, 0.765) ? 1.0 : 0.0) + 0.9 * (0.006 >= abs(abs(p) - 0.300 + 0.300 * y + 0.040) ? 1.0 : 0.0) * (0.200 >= y ? 1.0 : 0.0) + 0.9 * (0.070 >= abs(p) + abs(y - 0.110) ? 1.0 : 0.0) + 0.7 * (0.003 >= min(abs(y - 0.790 - 0.300 * (p - 0.200)), abs(y - 0.800 + 0.100 * (p - 0.200))) ? 1.0 : 0.0) * (p >= 0.200 ? 1.0 : 0.0) * (0.330 >= p ? 1.0 : 0.0);
        }
        else if (kind < 163.5)
        {
            // A rocking horse, going nowhere at a good speed
            float p = b < 0.5 ? x : -x;
            float t = standLine(p, y, 0.0, 0.900, 0.0, 0.900);
            d = max(max(abs(t - 0.860) - 0.026, abs(p) - 0.560), y - 0.500);
            float q = min(standLine(p, y, -0.190, 0.530, 0.170, 0.530) - 0.112, standLine(p, y, 0.190, 0.560, 0.300, 0.800) - 0.082 + 0.040 * max(y - 0.600, 0.0));
            q = min(q, standLine(p, y, 0.290, 0.850, 0.430, 0.740) - 0.056);
            q = min(q, max(max(abs(p - 0.270) - 0.024, y - 0.980 + 0.500 * abs(p - 0.270)), 0.860 - y));
            q = min(q, min(standLine(p, y, -0.240, 0.480, -0.300, 0.300), standLine(p, y, -0.300, 0.300, -0.420, 0.150)) - 0.036);
            q = min(q, min(standLine(p, y, 0.220, 0.480, 0.340, 0.340), standLine(p, y, 0.340, 0.340, 0.420, 0.150)) - 0.036);
            q = min(q, min(standLine(p, y, -0.290, 0.600, -0.410, 0.560), standLine(p, y, -0.410, 0.560, -0.460, 0.360)) - 0.038);
            a = standLine(p, y, 0.140, 0.640, 0.215, 0.890) - 0.040 - 0.016 * sin(60.0 * y);
            b = max(abs(p + 0.030) - 0.130, abs(y - 0.640 - 1.600 * (p + 0.030) * (p + 0.030)) - 0.026);
            d = min(d, min(min(q, a), b));
            float v = standLine(abs(p + 0.030), y, 0.080, 0.500, 0.080, 0.500);
            lamp = 1.3 * (0.015 >= standLine(p, y, 0.320, 0.850, 0.320, 0.850) ? 1.0 : 0.0) + 0.9 * (0.007 >= abs(y - 0.790 - 0.900 * (p - 0.370)) ? 1.0 : 0.0) * (-0.006 >= q ? 1.0 : 0.0) * (p >= 0.300 ? 1.0 : 0.0) + 0.8 * (0.004 >= abs(b + 0.012) ? 1.0 : 0.0) + 0.8 * (0.006 >= abs(v - 0.030) ? 1.0 : 0.0) + 0.8 * (0.007 >= abs(t - 0.860) ? 1.0 : 0.0) * (0.530 >= abs(p) ? 1.0 : 0.0) * (0.500 >= y ? 1.0 : 0.0) + 0.7 * (0.020 >= abs(p + 0.030) ? 1.0 : 0.0) * (0.620 >= y ? 1.0 : 0.0) * (y >= 0.424 ? 1.0 : 0.0);
        }
        else if (kind < 164.5)
        {
            // A rubber duck, very large, and at sea
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.060, y - 0.250, 0.460, 0.230), standOval(p - 0.210, y - 0.630, 0.205, 0.200));
            q = min(q, standLine(p, y, 0.120, 0.380, 0.200, 0.520) - 0.130);
            q = min(q, standLine(p, y, -0.360, 0.330, -0.560, 0.480) - 0.090 + 0.240 * max(-p - 0.360, 0.0));
            d = max(q, -y);
            float v = standOval(p - 0.440, y - 0.590, 0.110, 0.042);
            d = min(d, v);
            v = min(v, standOval(p - 0.430, y - 0.555, 0.085, 0.030));
            a = standOval(p + 0.110, y - 0.290, 0.240, 0.125);
            lamp = 0.9 * (0.006 >= abs(a) ? 1.0 : 0.0) * (0.060 >= p ? 1.0 : 0.0) + 0.5 * (0.005 >= abs(a + 0.040) ? 1.0 : 0.0) * (0.000 >= p ? 1.0 : 0.0) + 1.4 * (0.024 >= standLine(p, y, 0.285, 0.680, 0.285, 0.680) ? 1.0 : 0.0) + 0.8 * (0.005 >= abs(y - 0.582) ? 1.0 : 0.0) * (-0.004 >= v ? 1.0 : 0.0) * (p >= 0.330 ? 1.0 : 0.0) + 0.6 * (0.004 >= abs(q + 0.030) ? 1.0 : 0.0) * (y >= 0.560 ? 1.0 : 0.0);
        }
        else if (kind < 165.5)
        {
            // A hippopotamus, yawning, and not because it is tired
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.180, y - 0.330, 0.440, 0.240), standLine(p, y, 0.100, 0.420, 0.300, 0.430) - 0.165);
            float t = standLine(p, y, 0.300, 0.460, 0.520, 0.760) - 0.092 - 0.050 * (y >= 0.660 ? 1.0 : 0.0);
            float v = standLine(p, y, 0.300, 0.330, 0.620, 0.330) - 0.078;
            d = min(min(q, t), v);
            d = min(d, max(max(min(abs(p + 0.480), abs(p + 0.180)) - 0.085, y - 0.300), -y));
            d = min(d, max(max(min(abs(p + 0.330), abs(p - 0.060)) - 0.075, y - 0.300), -y));
            d = min(d, min(standLine(p, y, 0.270, 0.600, 0.230, 0.670), standLine(p, y, 0.350, 0.640, 0.300, 0.710)) - 0.028);
            d = min(d, standLine(p, y, -0.610, 0.400, -0.660, 0.260) - 0.016);
            a = min(standLine(p, y, 0.600, 0.400, 0.610, 0.490), standLine(p, y, 0.500, 0.400, 0.505, 0.460)) - 0.020;
            a = min(a, min(standLine(p, y, 0.610, 0.700, 0.640, 0.620), standLine(p, y, 0.530, 0.620, 0.560, 0.560)) - 0.018);
            d = min(d, a);
            lamp = 1.1 * (0.0 >= a ? 1.0 : 0.0) + 1.3 * (0.014 >= standLine(p, y, 0.385, 0.620, 0.385, 0.620) ? 1.0 : 0.0) + 0.8 * (0.014 >= standLine(p, y, 0.560, 0.830, 0.560, 0.830) ? 1.0 : 0.0) + 0.7 * (0.005 >= abs(v + 0.036) ? 1.0 : 0.0) * (p >= 0.340 ? 1.0 : 0.0) + 0.6 * (0.005 >= abs(standOval(p + 0.180, y - 0.330, 0.330, 0.160)) ? 1.0 : 0.0) * (-0.100 >= p ? 1.0 : 0.0);
        }
        else if (kind < 166.5)
        {
            // A mammoth, who was told that it would be warmer by now
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.130, y - 0.480, 0.420, 0.240), standOval(p - 0.080, y - 0.620, 0.200, 0.200));
            q = min(q, standOval(p - 0.310, y - 0.670, 0.160, 0.210));
            a = 0.040 * abs(sin(24.0 * p));
            d = min(q, max(max(abs(p + 0.120) - 0.400, y - 0.450), 0.250 + a - y));
            d = min(d, max(max(min(abs(p + 0.440), abs(p + 0.220)) - 0.070, y - 0.420), -y));
            d = min(d, max(max(min(abs(p + 0.030), abs(p - 0.170)) - 0.070, y - 0.420), -y));
            float t = min(standLine(p, y, 0.410, 0.600, 0.470, 0.350) - 0.056, standLine(p, y, 0.470, 0.350, 0.500, 0.130) - 0.040);
            t = min(t, standLine(p, y, 0.500, 0.130, 0.580, 0.110) - 0.034);
            float v = min(standLine(p, y, 0.380, 0.540, 0.500, 0.300), standLine(p, y, 0.500, 0.300, 0.680, 0.270));
            v = min(v, min(standLine(p, y, 0.680, 0.270, 0.760, 0.380), standLine(p, y, 0.760, 0.380, 0.720, 0.490))) - 0.024;
            d = min(d, min(t, v));
            d = min(d, standLine(p, y, -0.530, 0.500, -0.590, 0.300) - 0.020);
            b = standOval(p - 0.200, y - 0.620, 0.070, 0.110);
            lamp = 1.2 * (-0.002 >= v ? 1.0 : 0.0) + 1.3 * (0.013 >= standLine(p, y, 0.360, 0.680, 0.360, 0.680) ? 1.0 : 0.0) + 0.8 * (0.006 >= abs(b) ? 1.0 : 0.0) + 0.6 * (0.140 >= abs(sin(24.0 * p + 7.0 * y)) ? 1.0 : 0.0) * (0.420 >= y ? 1.0 : 0.0) * (y >= 0.290 + a ? 1.0 : 0.0) * (0.390 >= abs(p + 0.120) ? 1.0 : 0.0);
        }
        else if (kind < 167.5)
        {
            // A walrus on a rock, who can remember when it was all ice
            float p = b < 0.5 ? x : -x;
            float q = min(standLine(p, y, 0.060, 0.260, 0.190, 0.560) - 0.180, standLine(p, y, 0.000, 0.250, -0.350, 0.180) - 0.160 + 0.200 * max(-p, 0.0));
            q = min(q, standOval(p - 0.240, y - 0.700, 0.165, 0.150));
            float t = standOval(p - 0.350, y - 0.640, 0.105, 0.080);
            q = min(q, t);
            d = min(q, min(standLine(p, y, -0.350, 0.160, -0.560, 0.260), standLine(p, y, -0.350, 0.160, -0.570, 0.120)) - 0.040);
            d = min(d, standLine(p, y, 0.200, 0.300, 0.420, 0.080) - 0.060);
            float v = min(standLine(p, y, 0.330, 0.590, 0.350, 0.330), standLine(p, y, 0.420, 0.590, 0.445, 0.350)) - 0.022 + 0.030 * max(0.590 - y, 0.0);
            d = min(d, v);
            d = min(d, max(standOval(p, y, 0.640, 0.105), -y));
            a = abs(sin(46.0 * p + 9.0 * y));
            lamp = 1.3 * (-0.003 >= v ? 1.0 : 0.0) * (0.590 >= y ? 1.0 : 0.0) + 1.3 * (0.014 >= standLine(p, y, 0.300, 0.755, 0.300, 0.755) ? 1.0 : 0.0) + 0.7 * (0.180 >= a ? 1.0 : 0.0) * (-0.012 >= t ? 1.0 : 0.0) * (0.660 >= y ? 1.0 : 0.0) + 0.6 * (0.090 >= abs(sin(22.0 * (y - 0.500 * p))) ? 1.0 : 0.0) * (0.0 >= standLine(p, y, 0.060, 0.260, 0.160, 0.500) - 0.150 ? 1.0 : 0.0) * (0.120 >= p ? 1.0 : 0.0);
        }
        else if (kind < 168.5)
        {
            // A hedgehog, on the way to somewhere, all points
            float p = b < 0.5 ? x : -x;
            a = atan2(y - 0.160, p + 0.080);
            float v = standLine(p, y, -0.080, 0.160, -0.080, 0.160);
            float t = v - 0.440 - 0.055 * abs(sin(a * 11.0));
            t = max(t, 0.110 + 0.400 * max(p - 0.180, 0.0) - y);
            float q = min(standLine(p, y, 0.240, 0.230, 0.480, 0.170) - 0.130 + 0.260 * max(p - 0.240, 0.0), standLine(p, y, 0.480, 0.170, 0.590, 0.165) - 0.036);
            q = min(q, max(standOval(p + 0.030, y - 0.150, 0.370, 0.095), 0.040 - y));
            d = min(t, q);
            d = min(d, max(max(min(min(abs(p + 0.300), abs(p + 0.140)), min(abs(p - 0.120), abs(p - 0.260))) - 0.032, y - 0.130), -y));
            d = min(d, standLine(p, y, 0.610, 0.180, 0.610, 0.180) - 0.034);
            b = standOval(p - 0.265, y - 0.330, 0.050, 0.056);
            lamp = 0.8 * (0.120 >= abs(sin(a * 11.0)) ? 1.0 : 0.0) * (-0.006 >= t ? 1.0 : 0.0) * (q >= 0.012 ? 1.0 : 0.0) * (v >= 0.160 ? 1.0 : 0.0) + 1.3 * (0.017 >= standLine(p, y, 0.420, 0.225, 0.420, 0.225) ? 1.0 : 0.0) + 1.0 * (0.022 >= standLine(p, y, 0.610, 0.180, 0.610, 0.180) ? 1.0 : 0.0) + 0.8 * (0.007 >= abs(b) ? 1.0 : 0.0);
        }
        else if (kind < 169.5)
        {
            // A chameleon on a bough, looking at two things
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.020, y - 0.500, 0.330, 0.150), standLine(p, y, 0.220, 0.540, 0.400, 0.560) - 0.115);
            q = min(q, standLine(p, y, 0.400, 0.550, 0.540, 0.510) - 0.062);
            q = min(q, standLine(p, y, 0.220, 0.630, 0.300, 0.760) - 0.060 + 0.180 * max(y - 0.630, 0.0));
            float t = standLine(p, y, -0.480, 0.330, -0.480, 0.330);
            a = atan2(y - 0.330, p + 0.480);
            float v = abs(t - 0.150 + 0.018 * a) - 0.034;
            v = min(v, abs(t - 0.055 + 0.010 * a) - 0.022);
            d = min(q, min(v, standLine(p, y, -0.300, 0.480, -0.440, 0.480) - 0.050));
            d = min(d, min(standLine(p, y, -0.180, 0.420, -0.230, 0.300), standLine(p, y, -0.230, 0.300, -0.170, 0.200)) - 0.030);
            d = min(d, min(standLine(p, y, 0.140, 0.420, 0.210, 0.300), standLine(p, y, 0.210, 0.300, 0.150, 0.200)) - 0.030);
            d = min(d, abs(y - 0.170 - 0.030 * sin(5.0 * p)) - 0.036 + 0.500 * max(abs(p) - 0.700, 0.0));
            d = min(d, max(abs(p + 0.640 - 0.250 * y) - 0.040, y - 0.180));
            b = standLine(p, y, 0.390, 0.600, 0.390, 0.600);
            lamp = 1.0 * (0.006 >= abs(b - 0.052) ? 1.0 : 0.0) + 1.4 * (0.016 >= b ? 1.0 : 0.0) + 0.7 * (0.110 >= abs(sin(17.0 * (p + 0.250 * y))) ? 1.0 : 0.0) * (0.0 >= standOval(p + 0.020, y - 0.500, 0.290, 0.115) ? 1.0 : 0.0) + 0.7 * (0.005 >= abs(y - 0.505 + 0.100 * (p - 0.400)) ? 1.0 : 0.0) * (p >= 0.360 ? 1.0 : 0.0) * (0.560 >= p ? 1.0 : 0.0) + 0.6 * (0.005 >= abs(t - 0.150 + 0.018 * a) ? 1.0 : 0.0);
        }
        else if (kind < 170.5)
        {
            // A galleon with everything up
            float p = b < 0.5 ? x : -x;
            float q = max(max(y - 0.250 - 0.300 * p * p - 0.120 * (-0.360 >= p ? 1.0 : 0.0) - 0.060 * (p >= 0.420 ? 1.0 : 0.0), 0.020 - y), abs(p + 0.020) - 0.480 - 0.300 * y);
            d = min(q, min(min(standLine(p, y, -0.360, 0.250, -0.360, 0.760), standLine(p, y, 0.000, 0.250, 0.000, 0.980)), standLine(p, y, 0.330, 0.250, 0.330, 0.820)) - 0.013);
            d = min(d, standLine(p, y, 0.500, 0.300, 0.760, 0.430) - 0.014);
            a = min(abs(p + 0.330) - 0.115 + 0.100 * (y - 0.520), abs(p - 0.360) - 0.120 + 0.100 * (y - 0.520));
            float v = max(a, max(0.370 - y + 0.500 * abs(p) * 0.100, y - 0.700));
            float t = max(abs(p - 0.030) - 0.170 + 0.160 * (y - 0.500), max(0.360 - y, y - 0.880));
            d = min(d, min(v, t));
            b = min(abs(y - 0.540), abs(y - 0.710));
            d = max(d, 0.010 - b - 1.000 * (0.300 >= y ? 1.0 : 0.0));
            d = min(d, max(max(p - 0.130, -p), abs(y - 0.950) - 0.030 + 0.200 * p));
            lamp = 1.2 * (0.020 >= max(abs(y - 0.150), abs(abs(abs(p + 0.020) - 0.200) - 0.100) - 0.022) ? 1.0 : 0.0) * (-0.010 >= q ? 1.0 : 0.0) + 0.7 * (0.005 >= abs(y - 0.215 - 0.300 * p * p) ? 1.0 : 0.0) * (-0.004 >= q ? 1.0 : 0.0) + 0.5 * (0.004 >= abs(v + 0.018) ? 1.0 : 0.0) + 0.5 * (0.004 >= abs(t + 0.018) ? 1.0 : 0.0) + 1.3 * (0.020 >= standLine(p, y, -0.560, 0.480, -0.560, 0.480) ? 1.0 : 0.0);
        }
        else if (kind < 171.5)
        {
            // A digger at the end of the day, with its bucket in the air
            float p = b < 0.5 ? x : -x;
            float q = max(abs(y - 0.085) - 0.085, abs(p + 0.160) - 0.300 + 0.400 * abs(y - 0.085));
            d = min(q, max(abs(y - 0.260) - 0.085, abs(p + 0.200) - 0.260));
            float t = max(max(y - 0.540, 0.300 - y), max(p - 0.060 + 0.350 * (y - 0.400), -0.160 - p));
            d = min(d, t);
            float v = min(standLine(p, y, 0.040, 0.300, 0.300, 0.760) - 0.046, standLine(p, y, 0.300, 0.760, 0.620, 0.480) - 0.036);
            d = min(d, v);
            a = max(standLine(p, y, 0.620, 0.400, 0.620, 0.400) - 0.125, 0.250 * (p - 0.620) + y - 0.440);
            d = min(d, a);
            d = min(d, min(min(standLine(p, y, 0.520, 0.360, 0.500, 0.290), standLine(p, y, 0.580, 0.300, 0.575, 0.230)), standLine(p, y, 0.660, 0.290, 0.670, 0.220)) - 0.013);
            b = abs(p + 0.160);
            lamp = 0.9 * (0.030 >= abs(abs(b - 0.090) - 0.090) ? 1.0 : 0.0) * (0.030 >= abs(y - 0.085) ? 1.0 : 0.0) + 0.6 * (0.005 >= abs(abs(y - 0.085) - 0.066) ? 1.0 : 0.0) * (0.250 >= b ? 1.0 : 0.0) + 1.0 * (0.0 >= max(max(y - 0.510, 0.400 - y), max(p - 0.020 + 0.350 * (y - 0.400), -0.120 - p)) ? 1.0 : 0.0) + 0.7 * (0.004 >= abs(v + 0.020) ? 1.0 : 0.0) + 1.2 * (0.018 >= standLine(p, y, 0.300, 0.760, 0.300, 0.760) ? 1.0 : 0.0) + 0.8 * (0.005 >= abs(abs(y - 0.260) - 0.020) ? 1.0 : 0.0) * (-0.200 >= p ? 1.0 : 0.0) * (p >= -0.420 ? 1.0 : 0.0);
        }
        else if (kind < 172.5)
        {
            // Somebody very strong, who would like it noted
            float p = abs(x);
            float q = min(standOval(p, y - 0.560, 0.125, 0.170), standLine(p, y, 0.000, 0.440, 0.000, 0.360) - 0.092);
            q = min(q, min(standLine(p, y, 0.055, 0.350, 0.130, 0.190), standLine(p, y, 0.130, 0.190, 0.120, 0.030)) - 0.058);
            q = min(q, standLine(p, y, 0.120, 0.022, 0.180, 0.022) - 0.024);
            q = min(q, min(standLine(p, y, 0.100, 0.640, 0.230, 0.650), standLine(p, y, 0.230, 0.650, 0.240, 0.860)) - 0.044);
            float t = standOval(p, y - 0.790, 0.066, 0.078);
            float v = max(p - 0.620, abs(y - 0.890) - 0.014);
            a = standOval(p - 0.480, y - 0.890, 0.135, 0.135);
            d = min(min(q, t), min(v, a));
            b = standOval(p - 0.036, y - 0.768, 0.034, 0.011);
            lamp = 0.9 * (0.005 >= abs(a + 0.030) ? 1.0 : 0.0) + 0.8 * (0.200 >= abs(sin(26.0 * (x + 0.040 * y))) ? 1.0 : 0.0) * (-0.010 >= max(q, abs(y - 0.480) - 0.110) ? 1.0 : 0.0) * (0.110 >= p ? 1.0 : 0.0) + 1.0 * (0.0 >= b ? 1.0 : 0.0) + 1.1 * (0.009 >= standLine(p, y, 0.026, 0.805, 0.026, 0.805) ? 1.0 : 0.0) + 0.7 * (0.010 >= abs(y - 0.355) ? 1.0 : 0.0) * (0.080 >= p ? 1.0 : 0.0);
        }
        else if (kind < 173.5)
        {
            // A toucan, with the end of it in the next county
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.080, y - 0.500, 0.165, 0.250), standOval(p - 0.040, y - 0.740, 0.130, 0.130));
            q = min(q, standLine(p, y, -0.140, 0.340, -0.250, 0.060) - 0.056);
            float v = min(standLine(p, y, 0.120, 0.755, 0.340, 0.775) - 0.075, standLine(p, y, 0.340, 0.775, 0.520, 0.680) - 0.062 + 0.200 * max(p - 0.360, 0.0));
            v = max(v, 0.670 - y - 0.400 * max(p - 0.460, 0.0));
            d = min(q, v);
            d = min(d, abs(y - 0.230 - 0.025 * sin(6.0 * p)) - 0.034 + 0.500 * max(abs(p) - 0.640, 0.0));
            d = min(d, max(abs(p - 0.480 + 0.200 * y) - 0.040, y - 0.230));
            d = min(d, min(standLine(p, y, 0.560, 0.250, 0.640, 0.340), standLine(p, y, -0.460, 0.240, -0.540, 0.330)) - 0.018);
            a = standOval(p - 0.090, y - 0.590, 0.085, 0.110);
            b = standLine(p, y, 0.070, 0.775, 0.070, 0.775);
            lamp = 0.8 * (0.006 >= abs(a) ? 1.0 : 0.0) * (-0.006 >= q ? 1.0 : 0.0) + 1.0 * (0.006 >= abs(b - 0.036) ? 1.0 : 0.0) + 1.3 * (0.014 >= b ? 1.0 : 0.0) + 0.9 * (0.005 >= abs(y - 0.735 + 0.500 * max(p - 0.340, 0.0)) ? 1.0 : 0.0) * (-0.008 >= v ? 1.0 : 0.0) + 0.8 * (0.140 >= abs(sin(17.0 * p)) ? 1.0 : 0.0) * (-0.010 >= v ? 1.0 : 0.0) * (y >= 0.735 - 0.500 * max(p - 0.340, 0.0) ? 1.0 : 0.0) * (p >= 0.200 ? 1.0 : 0.0);
        }
        else if (kind < 174.5)
        {
            // A pig, flying, which settles a number of arguments
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p, y - 0.520, 0.360, 0.215), standOval(p - 0.340, y - 0.600, 0.165, 0.160));
            q = min(q, standLine(p, y, 0.420, 0.580, 0.530, 0.570) - 0.062);
            float v = min(standLine(p, y, -0.240, 0.420, -0.420, 0.270), standLine(p, y, -0.120, 0.380, -0.260, 0.200));
            v = min(v, min(standLine(p, y, 0.200, 0.400, 0.360, 0.260), standLine(p, y, 0.290, 0.440, 0.470, 0.330)));
            d = min(q, v - 0.046);
            d = min(d, min(standLine(p, y, 0.300, 0.720, 0.260, 0.820), standLine(p, y, 0.380, 0.730, 0.390, 0.830)) - 0.034);
            d = min(d, abs(standLine(p, y, -0.400, 0.600, -0.400, 0.600) - 0.046) - 0.014);
            float t = min(min(standLine(p, y, 0.040, 0.640, -0.340, 1.020), standLine(p, y, 0.000, 0.640, -0.420, 0.920)), standLine(p, y, -0.040, 0.630, -0.440, 0.810)) - 0.044;
            d = min(d, t);
            a = min(min(standLine(p, y, 0.030, 0.620, -0.320, 0.970), standLine(p, y, 0.000, 0.620, -0.390, 0.880)), standLine(p, y, -0.040, 0.610, -0.410, 0.780));
            lamp = 0.8 * (0.006 >= a ? 1.0 : 0.0) + 1.3 * (0.016 >= standLine(p, y, 0.390, 0.650, 0.390, 0.650) ? 1.0 : 0.0) + 1.0 * (0.010 >= min(standLine(p, y, 0.560, 0.585, 0.560, 0.585), standLine(p, y, 0.560, 0.550, 0.560, 0.550)) ? 1.0 : 0.0) + 0.7 * (0.005 >= abs(p - 0.470) ? 1.0 : 0.0) * (0.056 >= abs(y - 0.575) ? 1.0 : 0.0) + 0.6 * (0.005 >= abs(standOval(p + 0.020, y - 0.500, 0.250, 0.130)) ? 1.0 : 0.0) * (0.460 >= y ? 1.0 : 0.0);
        }
        else if (kind < 175.5)
        {
            // A pirate, with most of himself
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p, y - 0.500, 0.130, 0.170), max(abs(p) - 0.120 - 0.300 * max(0.520 - y, 0.0), abs(y - 0.400) - 0.130));
            q = min(q, min(standLine(p, y, 0.070, 0.300, 0.090, 0.040) - 0.056, standLine(p, y, 0.080, 0.028, 0.160, 0.028) - 0.028));
            d = min(q, min(standLine(p, y, -0.070, 0.300, -0.080, 0.180) - 0.056, standLine(p, y, -0.080, 0.180, -0.085, 0.000) - 0.020));
            float t = standOval(p, y - 0.760, 0.090, 0.100);
            d = min(d, t);
            float v = max(standOval(p, y - 0.830, 0.260, 0.140), 0.830 - y);
            d = min(d, v);
            d = min(d, standLine(p, y, 0.110, 0.590, 0.300, 0.560) - 0.042);
            d = min(d, standLine(p, y, 0.300, 0.500, 0.520, 0.860) - 0.018);
            d = min(d, standLine(p, y, 0.250, 0.600, 0.350, 0.530) - 0.018);
            d = min(d, min(standLine(p, y, -0.110, 0.590, -0.260, 0.440), standLine(p, y, -0.260, 0.440, -0.160, 0.360)) - 0.040);
            d = min(d, min(standOval(p + 0.190, y - 0.720, 0.046, 0.080), min(standOval(p + 0.180, y - 0.810, 0.036, 0.036), standLine(p, y, -0.200, 0.680, -0.250, 0.570) - 0.016)));
            b = min(standOval(p, y - 0.895, 0.034, 0.030), max(abs(p) - 0.016, abs(y - 0.862) - 0.010));
            b = min(b, min(standLine(p, y, -0.052, 0.842, 0.052, 0.878), standLine(p, y, -0.052, 0.878, 0.052, 0.842)) - 0.004);
            lamp = 1.0 * (0.0 >= b ? 1.0 : 0.0) + 0.9 * (0.022 >= standLine(p, y, 0.040, 0.780, 0.040, 0.780) ? 1.0 : 0.0) + 0.8 * (0.005 >= standLine(p, y, -0.080, 0.790, 0.080, 0.780) ? 1.0 : 0.0) + 1.2 * (0.009 >= standLine(p, y, -0.170, 0.820, -0.170, 0.820) ? 1.0 : 0.0) + 0.8 * (0.020 >= abs(y - 0.390) ? 1.0 : 0.0) * (0.150 >= abs(p) ? 1.0 : 0.0) + 0.7 * (0.011 >= min(min(standLine(p, y, 0.0, 0.590, 0.0, 0.590), standLine(p, y, 0.0, 0.530, 0.0, 0.530)), standLine(p, y, 0.0, 0.470, 0.0, 0.470)) ? 1.0 : 0.0);
        }
        return float3(d, lamp, 0.0);
    }

    float3 standPart11(float kind, float x, float y, float a, float b)
    {
        float s = abs(x);
        float d = 9.0;
        float lamp = 0.0;
        if (kind < 176.5)
        {
            // A koala, up a gum tree, not coming down
            float p = b < 0.5 ? x : -x;
            float v = abs(p + 0.180 - 0.050 * sin(4.0 * y)) - 0.085;
            v = min(v, standLine(p, y, -0.150, 0.640, 0.320, 0.960) - 0.042);
            v = min(v, standLine(p, y, -0.180, 0.800, -0.520, 1.000) - 0.038);
            v = max(v, y - 1.040);
            v = min(v, min(standOval(p - 0.420, y - 0.990, 0.190, 0.080), standOval(p + 0.560, y - 1.010, 0.180, 0.080)));
            float q = min(standOval(p - 0.060, y - 0.440, 0.165, 0.210), standOval(p - 0.050, y - 0.690, 0.150, 0.130));
            q = min(q, min(standOval(p + 0.095, y - 0.775, 0.078, 0.080), standOval(p - 0.200, y - 0.770, 0.078, 0.080)));
            q = min(q, min(standLine(p, y, 0.020, 0.530, -0.200, 0.580), standLine(p, y, 0.030, 0.320, -0.200, 0.300)) - 0.054);
            d = min(v, q);
            a = standOval(p - 0.056, y - 0.665, 0.030, 0.052);
            b = min(standLine(p, y, -0.010, 0.710, -0.010, 0.710), standLine(p, y, 0.120, 0.710, 0.120, 0.710));
            lamp = 1.1 * (0.0 >= a ? 1.0 : 0.0) + 1.2 * (0.016 >= b ? 1.0 : 0.0) + 0.8 * (0.005 >= abs(q + 0.018) ? 1.0 : 0.0) + 0.7 * (0.005 >= abs(min(standOval(p + 0.095, y - 0.775, 0.040, 0.042), standOval(p - 0.200, y - 0.770, 0.040, 0.042))) ? 1.0 : 0.0);
        }
        else if (kind < 177.5)
        {
            // Somebody coming down slowly, and looking at the farm
            float p = b < 0.5 ? x : -x;
            float q = max(standOval(p, y - 0.740, 0.480, 0.330), 0.740 - y + 0.030 * abs(cos(13.0 * p)));
            float v = min(min(standLine(abs(p), y, 0.460, 0.750, 0.040, 0.330), standLine(abs(p), y, 0.240, 0.740, 0.036, 0.330)), max(abs(p), abs(y - 0.540) - 0.200));
            d = min(q, v - 0.007);
            float t = min(standOval(p, y - 0.330, 0.052, 0.056), standLine(p, y, 0.000, 0.260, 0.000, 0.170) - 0.050);
            t = min(t, standLine(abs(p), y, 0.040, 0.250, 0.060, 0.370) - 0.022);
            t = min(t, min(standLine(abs(p), y, 0.026, 0.150, 0.080, 0.080), standLine(abs(p), y, 0.080, 0.080, 0.070, 0.000)) - 0.028);
            d = min(d, t);
            a = min(abs(abs(p) - 0.240 * sqrt(max(1.0 - 9.2 * (y - 0.740) * (y - 0.740), 0.0))), abs(p));
            lamp = 1.0 * (0.007 >= a ? 1.0 : 0.0) * (-0.008 >= q ? 1.0 : 0.0) + 0.7 * (0.005 >= abs(q + 0.024) ? 1.0 : 0.0) + 0.9 * (0.006 >= abs(y - 0.215) ? 1.0 : 0.0) * (0.050 >= abs(p) ? 1.0 : 0.0) + 0.9 * (0.010 >= abs(y - 0.335) ? 1.0 : 0.0) * (0.040 >= abs(p) ? 1.0 : 0.0);
        }
        else if (kind < 178.5)
        {
            // A bus with an upstairs, and somebody running
            float p = b < 0.5 ? x : -x;
            float q = max(abs(p + 0.080) - 0.420, abs(y - 0.500) - 0.400) - 0.030;
            q = max(q, 0.110 - y);
            float t = min(standLine(p, y, -0.300, 0.110, -0.300, 0.110), standLine(p, y, 0.170, 0.110, 0.170, 0.110));
            d = min(q, t - 0.092);
            float v = min(standOval(p - 0.600, y - 0.330, 0.040, 0.046), standLine(p, y, 0.590, 0.260, 0.570, 0.170) - 0.036);
            v = min(v, min(standLine(p, y, 0.570, 0.170, 0.640, 0.020), standLine(p, y, 0.570, 0.150, 0.500, 0.060)) - 0.022);
            v = min(v, standLine(p, y, 0.590, 0.260, 0.480, 0.350) - 0.018);
            d = min(d, v);
            a = max(abs(abs(y - 0.560) - 0.170) - 0.075, abs(p + 0.080) - 0.390);
            a = max(a, 0.012 - abs(sin(22.4 * (p + 0.080))) * 0.050);
            b = max(abs(p - 0.250) - 0.070, abs(y - 0.250) - 0.110);
            lamp = 1.1 * (0.0 >= a ? 1.0 : 0.0) + 0.9 * (0.014 >= abs(y - 0.560) ? 1.0 : 0.0) * (0.430 >= abs(p + 0.080) ? 1.0 : 0.0) + 0.8 * (0.008 >= abs(t - 0.046) ? 1.0 : 0.0) + 1.4 * (0.020 >= standLine(p, y, -0.500, 0.230, -0.500, 0.230) ? 1.0 : 0.0) + 0.7 * (0.006 >= abs(b) ? 1.0 : 0.0);
        }
        else if (kind < 179.5)
        {
            // A skeleton, having the time of its life
            float p = b < 0.5 ? x : -x;
            float t = min(standOval(p, y - 0.850, 0.100, 0.095), max(abs(p) - 0.056, abs(y - 0.745) - 0.034));
            float v = standLine(p, y, 0.000, 0.720, 0.000, 0.360) - 0.018;
            v = min(v, max(0.040 - 0.040 * abs(sin(38.0 * (y - 0.530 - 0.300 * abs(p)))) - 0.012, max(standOval(p, y - 0.570, 0.135, 0.125), abs(p) - 0.128)));
            v = min(v, standLine(p, y, -0.150, 0.690, 0.150, 0.690) - 0.018);
            v = min(v, standOval(p, y - 0.370, 0.110, 0.050));
            float q = min(min(standLine(p, y, 0.150, 0.690, 0.330, 0.620), standLine(p, y, 0.330, 0.620, 0.400, 0.840)), min(standLine(p, y, -0.150, 0.690, -0.320, 0.760), standLine(p, y, -0.320, 0.760, -0.300, 0.980)));
            q = min(q, min(min(standLine(p, y, 0.070, 0.350, 0.260, 0.260), standLine(p, y, 0.260, 0.260, 0.180, 0.050)), min(standLine(p, y, -0.070, 0.350, -0.110, 0.180), standLine(p, y, -0.110, 0.180, -0.090, 0.010))));
            q = min(q, min(standLine(p, y, 0.180, 0.050, 0.270, 0.040), standLine(p, y, -0.090, 0.010, -0.180, 0.010)));
            b = min(min(standLine(p, y, 0.330, 0.620, 0.330, 0.620), standLine(p, y, -0.320, 0.760, -0.320, 0.760)), min(standLine(p, y, 0.260, 0.260, 0.260, 0.260), standLine(p, y, -0.110, 0.180, -0.110, 0.180)));
            b = min(b, min(standLine(p, y, 0.400, 0.850, 0.400, 0.850), standLine(p, y, -0.300, 0.990, -0.300, 0.990)));
            d = min(min(t, v), min(q - 0.018, b - 0.036));
            a = min(standOval(abs(p) - 0.040, y - 0.860, 0.026, 0.030), standOval(p, y - 0.812, 0.010, 0.016));
            lamp = 1.2 * (0.0 >= a ? 1.0 : 0.0) + 0.9 * (0.005 >= abs(y - 0.752) ? 1.0 : 0.0) * (0.048 >= abs(p) ? 1.0 : 0.0) + 0.7 * (0.250 >= abs(sin(90.0 * p)) ? 1.0 : 0.0) * (0.022 >= abs(y - 0.752) ? 1.0 : 0.0) * (0.046 >= abs(p) ? 1.0 : 0.0) + 0.5 * (0.012 >= b ? 1.0 : 0.0);
        }
        else if (kind < 180.5)
        {
            // A kingfisher on a post, that has got one
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.020, y - 0.560, 0.135, 0.200), standOval(p - 0.050, y - 0.790, 0.130, 0.115));
            q = min(q, standLine(p, y, -0.080, 0.440, -0.180, 0.270) - 0.044);
            float v = max(standLine(p, y, 0.140, 0.790, 0.420, 0.760) - 0.046 + 0.110 * max(p - 0.140, 0.0), abs(y - 0.775) - 0.050);
            float t = min(standOval(p - 0.420, y - 0.740, 0.046, 0.135), standLine(abs(p - 0.420), y, 0.000, 0.620, 0.055, 0.540) - 0.016);
            d = min(min(q, v), t);
            d = min(d, max(abs(p) - 0.075 - 0.010 * sin(30.0 * y), y - 0.370));
            d = min(d, max(abs(y - 0.060 - 0.016 * sin(9.0 * p)) - 0.014, abs(p) - 0.560));
            a = standOval(p + 0.070, y - 0.540, 0.066, 0.150);
            lamp = 0.9 * (0.006 >= abs(a) ? 1.0 : 0.0) + 0.7 * (0.300 >= abs(sin(60.0 * (y - 0.400 * p))) ? 1.0 : 0.0) * (-0.012 >= a ? 1.0 : 0.0) + 1.3 * (0.018 >= standLine(p, y, 0.085, 0.815, 0.085, 0.815) ? 1.0 : 0.0) + 0.8 * (0.004 >= abs(y - 0.776) ? 1.0 : 0.0) * (p >= 0.150 ? 1.0 : 0.0) * (0.0 >= v ? 1.0 : 0.0) + 1.0 * (0.010 >= standLine(p, y, 0.425, 0.820, 0.425, 0.820) ? 1.0 : 0.0) + 0.7 * (0.005 >= abs(standOval(p - 0.040, y - 0.720, 0.080, 0.036)) ? 1.0 : 0.0);
        }
        else if (kind < 181.5)
        {
            // A small car with everything they own on it
            float p = b < 0.5 ? x : -x;
            float q = max(abs(p) - 0.440, abs(y - 0.230) - 0.095) - 0.026;
            q = min(q, max(max(abs(y - 0.400) - 0.130, abs(p + 0.040) - 0.330 + 0.700 * max(y - 0.300, 0.0)), 0.270 - y));
            float t = min(standLine(p, y, -0.280, 0.110, -0.280, 0.110), standLine(p, y, 0.290, 0.110, 0.290, 0.110));
            d = min(min(q, t - 0.100), max(abs(y - 0.545) - 0.012, abs(p + 0.040) - 0.250));
            float v = max(abs(p + 0.040) - 0.230, abs(y - 0.620) - 0.060);
            v = min(v, max(abs(p + 0.080) - 0.150, abs(y - 0.735) - 0.046));
            v = min(v, max(abs(p - 0.120) - 0.040, abs(y - 0.750) - 0.066));
            v = min(v, min(standLine(p, y, -0.200, 0.790, 0.040, 0.800) - 0.030, standLine(p, y, 0.030, 0.800, 0.080, 0.990) - 0.012));
            v = min(v, abs(standLine(p, y, -0.110, 0.930, -0.110, 0.930) - 0.090) - 0.014);
            v = min(v, min(standLine(p, y, -0.110, 0.840, -0.110, 1.020), standLine(p, y, -0.200, 0.930, -0.020, 0.930)) - 0.007);
            d = min(d, v);
            a = max(max(abs(y - 0.425) - 0.066, abs(p + 0.040) - 0.250 + 0.700 * max(y - 0.360, 0.0)), 0.018 - abs(p + 0.050));
            lamp = 1.1 * (0.0 >= a ? 1.0 : 0.0) + 0.8 * (0.008 >= abs(t - 0.046) ? 1.0 : 0.0) + 1.4 * (0.026 >= standLine(p, y, 0.450, 0.260, 0.450, 0.260) ? 1.0 : 0.0) + 0.8 * (0.008 >= abs(abs(p + 0.040) - 0.120) ? 1.0 : 0.0) * (0.062 >= abs(y - 0.620) ? 1.0 : 0.0) + 0.7 * (0.008 >= abs(p + 0.080) ? 1.0 : 0.0) * (0.046 >= abs(y - 0.735) ? 1.0 : 0.0) + 0.6 * (0.005 >= abs(y - 0.230) ? 1.0 : 0.0) * (0.440 >= abs(p) ? 1.0 : 0.0);
        }
        else if (kind < 182.5)
        {
            // A grasshopper, about to be somewhere else
            float p = b < 0.5 ? x : -x;
            float q = min(standLine(p, y, -0.480, 0.300, 0.160, 0.460) - 0.066, standLine(p, y, 0.120, 0.450, 0.270, 0.500) - 0.092);
            q = min(q, standOval(p - 0.390, y - 0.540, 0.082, 0.120));
            float v = min(standLine(p, y, 0.020, 0.420, -0.300, 0.860) - 0.052 - 0.060 * max(0.200 - standLine(p, y, -0.060, 0.530, -0.060, 0.530), 0.0), standLine(p, y, -0.300, 0.860, -0.400, 0.030) - 0.020);
            v = min(v, standLine(p, y, -0.400, 0.030, -0.270, 0.020) - 0.016);
            d = min(q, v);
            d = min(d, min(min(standLine(p, y, 0.220, 0.440, 0.330, 0.260), standLine(p, y, 0.330, 0.260, 0.300, 0.020)), min(standLine(p, y, 0.100, 0.400, 0.040, 0.230), standLine(p, y, 0.040, 0.230, 0.090, 0.020))) - 0.017);
            d = min(d, min(min(standLine(p, y, 0.410, 0.640, 0.520, 0.840), standLine(p, y, 0.520, 0.840, 0.700, 0.940)), min(standLine(p, y, 0.390, 0.640, 0.400, 0.860), standLine(p, y, 0.400, 0.860, 0.500, 1.020))) - 0.009);
            a = standLine(p, y, -0.440, 0.350, 0.080, 0.480);
            lamp = 0.8 * (0.005 >= abs(a - 0.020) ? 1.0 : 0.0) + 0.8 * (0.160 >= abs(sin(34.0 * p)) ? 1.0 : 0.0) * (-0.010 >= q ? 1.0 : 0.0) * (0.040 >= p ? 1.0 : 0.0) + 1.4 * (0.0 >= standOval(p - 0.415, y - 0.585, 0.026, 0.036) ? 1.0 : 0.0) + 0.9 * (0.240 >= abs(sin(44.0 * y)) ? 1.0 : 0.0) * (0.028 >= standLine(p, y, 0.000, 0.450, -0.250, 0.790) ? 1.0 : 0.0);
        }
        else if (kind < 183.5)
        {
            // Somebody with a book, a lamp and no intention of getting up
            float p = b < 0.5 ? x : -x;
            float q = max(abs(p + 0.060) - 0.300, abs(y - 0.250) - 0.130) - 0.030;
            q = min(q, standLine(p, y, -0.320, 0.200, -0.360, 0.700) - 0.092);
            q = min(q, min(standLine(p, y, -0.300, 0.070, -0.310, 0.000), standLine(p, y, 0.200, 0.070, 0.210, 0.000)) - 0.022);
            float v = min(standOval(p + 0.150, y - 0.730, 0.080, 0.090), standLine(p, y, -0.180, 0.580, -0.140, 0.420) - 0.096);
            v = min(v, min(standLine(p, y, -0.120, 0.420, 0.190, 0.440) - 0.056, standLine(p, y, 0.190, 0.440, 0.240, 0.060) - 0.046));
            v = min(v, standLine(p, y, 0.240, 0.040, 0.330, 0.040) - 0.036);
            v = min(v, min(standLine(p, y, -0.150, 0.600, -0.020, 0.500), standLine(p, y, -0.020, 0.500, 0.100, 0.590)) - 0.034);
            v = min(v, min(standLine(p, y, 0.090, 0.560, 0.060, 0.710), standLine(p, y, 0.090, 0.560, 0.190, 0.690)) - 0.016);
            d = min(q, v);
            float t = max(abs(y - 0.900) - 0.080, abs(p - 0.470) - 0.080 - 0.600 * (0.980 - y));
            d = min(d, min(t, min(standLine(p, y, 0.470, 0.820, 0.470, 0.020) - 0.012, standLine(p, y, 0.400, 0.014, 0.540, 0.014) - 0.016)));
            lamp = 1.2 * (-0.008 >= t ? 1.0 : 0.0) + 0.5 * (0.160 + 0.500 * (0.820 - y) >= abs(p - 0.400 + 0.200 * (y - 0.600)) ? 1.0 : 0.0) * (0.810 >= y ? 1.0 : 0.0) * (y >= 0.380 ? 1.0 : 0.0) * (0.0 >= d ? 1.0 : 0.0) + 1.0 * (0.006 >= min(standLine(p, y, 0.110, 0.590, 0.085, 0.700), standLine(p, y, 0.110, 0.590, 0.180, 0.680)) ? 1.0 : 0.0) + 0.9 * (0.005 >= abs(standLine(p, y, -0.110, 0.745, -0.110, 0.745) - 0.024) ? 1.0 : 0.0) + 0.7 * (0.005 >= abs(q + 0.026) ? 1.0 : 0.0);
        }
        else if (kind < 184.5)
        {
            // A rabbit out of a hat, which is not where it was put
            float p = b < 0.5 ? x : -x;
            float q = max(abs(p) - 0.250 + 0.100 * (0.440 - y), abs(y - 0.220) - 0.215);
            q = min(q, standOval(p, y - 0.420, 0.410, 0.046));
            float v = min(standOval(p, y - 0.520, 0.150, 0.190), standOval(p, y - 0.740, 0.125, 0.115));
            v = min(v, min(standOval(p + 0.065 + 0.100 * (y - 0.960), y - 0.970, 0.044, 0.165), standOval(p - 0.075 - 0.260 * (y - 0.960), y - 0.950, 0.044, 0.150)));
            v = min(v, min(standLine(p, y, -0.110, 0.560, -0.215, 0.460), standLine(p, y, 0.110, 0.560, 0.215, 0.460)) - 0.046);
            v = max(v, 0.440 - y);
            d = min(q, v);
            d = min(d, standLine(p, y, 0.420, 0.180, 0.620, 0.560) - 0.014);
            b = min(standOval(p + 0.065 + 0.100 * (y - 0.960), y - 0.970, 0.018, 0.110), standOval(p - 0.075 - 0.260 * (y - 0.960), y - 0.950, 0.018, 0.100));
            lamp = 0.9 * (0.0 >= b ? 1.0 : 0.0) + 1.3 * (0.017 >= standLine(abs(p), y, 0.048, 0.765, 0.048, 0.765) ? 1.0 : 0.0) + 1.1 * (0.013 >= standLine(p, y, 0.000, 0.715, 0.000, 0.715) ? 1.0 : 0.0) + 0.7 * (0.004 >= min(standLine(abs(p), y, 0.040, 0.705, 0.160, 0.725), standLine(abs(p), y, 0.040, 0.695, 0.160, 0.680)) ? 1.0 : 0.0) + 0.8 * (0.030 >= abs(y - 0.325) ? 1.0 : 0.0) * (0.226 >= abs(p) ? 1.0 : 0.0) + 0.7 * (0.004 >= abs(standOval(p, y - 0.420, 0.370, 0.028)) ? 1.0 : 0.0) * (0.424 >= y ? 1.0 : 0.0) + 1.3 * (0.012 >= standLine(p, y, 0.590, 0.500, 0.620, 0.560) ? 1.0 : 0.0);
        }
        else if (kind < 185.5)
        {
            // A scorpion, with a point to make
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p - 0.100, y - 0.200, 0.200, 0.085), standOval(p + 0.110, y - 0.230, 0.190, 0.095));
            float t = min(min(standLine(p, y, -0.250, 0.260, -0.450, 0.400) - 0.062, standLine(p, y, -0.450, 0.400, -0.500, 0.620) - 0.054), min(standLine(p, y, -0.500, 0.620, -0.380, 0.830) - 0.047, standLine(p, y, -0.380, 0.830, -0.180, 0.900) - 0.042));
            t = min(t, standOval(p + 0.110, y - 0.880, 0.075, 0.060));
            t = min(t, standLine(p, y, -0.080, 0.860, -0.030, 0.740) - 0.018);
            float v = min(standLine(p, y, 0.240, 0.220, 0.420, 0.340), standLine(p, y, 0.420, 0.340, 0.500, 0.450)) - 0.026;
            v = min(v, max(standOval(p - 0.560, y - 0.550, 0.100, 0.130), 0.018 + 0.250 * (y - 0.660) - abs(p - 0.570 - 0.100 * (y - 0.550)) - 0.300 * max(0.580 - y, 0.0)));
            v = min(v, min(min(standLine(p, y, -0.200, 0.180, -0.330, 0.200), standLine(p, y, -0.330, 0.200, -0.400, 0.010)), min(standLine(p, y, -0.060, 0.160, -0.150, 0.150), standLine(p, y, -0.150, 0.150, -0.200, 0.010))) - 0.015);
            v = min(v, min(min(standLine(p, y, 0.060, 0.150, 0.080, 0.160), standLine(p, y, 0.080, 0.160, 0.030, 0.010)), min(standLine(p, y, 0.190, 0.170, 0.280, 0.160), standLine(p, y, 0.280, 0.160, 0.300, 0.010))) - 0.015);
            d = min(min(q, t), v);
            a = min(min(standLine(p, y, -0.350, 0.330, -0.350, 0.330), standLine(p, y, -0.475, 0.510, -0.475, 0.510)), min(standLine(p, y, -0.440, 0.725, -0.440, 0.725), standLine(p, y, -0.280, 0.865, -0.280, 0.865)));
            lamp = 0.9 * (0.006 >= abs(a - 0.034) ? 1.0 : 0.0) + 0.8 * (0.200 >= abs(sin(42.0 * p)) ? 1.0 : 0.0) * (-0.014 >= q ? 1.0 : 0.0) + 1.3 * (0.012 >= min(standLine(p, y, 0.230, 0.245, 0.230, 0.245), standLine(p, y, 0.190, 0.255, 0.190, 0.255)) ? 1.0 : 0.0) + 1.4 * (0.010 >= standLine(p, y, -0.060, 0.820, -0.030, 0.740) ? 1.0 : 0.0) + 0.8 * (0.005 >= abs(standOval(p - 0.560, y - 0.520, 0.060, 0.070)) ? 1.0 : 0.0);
        }
        else if (kind < 186.5)
        {
            // A helicopter, that has come for somebody
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p - 0.090, y - 0.590, 0.270, 0.165), max(abs(p + 0.030) - 0.170, abs(y - 0.700) - 0.060) - 0.020);
            q = min(q, standLine(p, y, -0.120, 0.630, -0.600, 0.690) - 0.034);
            q = min(q, standLine(p, y, -0.590, 0.690, -0.670, 0.850) - 0.030);
            float v = min(max(abs(p + 0.020) - 0.022, abs(y - 0.815) - 0.050), max(abs(y - 0.870) - 0.012, abs(p + 0.020) - 0.620));
            v = min(v, abs(standLine(p, y, -0.640, 0.800, -0.640, 0.800) - 0.090) - 0.008);
            v = min(v, standLine(p, y, -0.100, 0.360, 0.330, 0.360) - 0.014);
            v = min(v, min(standLine(p, y, 0.000, 0.450, -0.020, 0.360), standLine(p, y, 0.190, 0.450, 0.210, 0.360)) - 0.011);
            float t = min(standLine(p, y, 0.090, 0.450, 0.090, 0.190) - 0.007, min(standOval(p - 0.090, y - 0.175, 0.040, 0.042), standLine(p, y, 0.090, 0.130, 0.090, 0.040) - 0.036));
            t = min(t, min(standLine(p, y, 0.080, 0.040, 0.050, -0.060), standLine(p, y, 0.100, 0.040, 0.140, -0.050)) - 0.018);
            d = min(min(q, v), t);
            a = max(standOval(p - 0.150, y - 0.610, 0.185, 0.115), max(0.150 - p, 0.560 - y));
            b = max(abs(p + 0.020) - 0.060, abs(y - 0.620) - 0.058);
            lamp = 1.2 * (0.0 >= a ? 1.0 : 0.0) + 1.0 * (0.0 >= b ? 1.0 : 0.0) + 1.4 * (0.018 >= standLine(p, y, -0.670, 0.880, -0.670, 0.880) ? 1.0 : 0.0) + 0.8 * (0.007 >= abs(y - 0.520) ? 1.0 : 0.0) * (-0.010 >= q ? 1.0 : 0.0) + 0.7 * (0.007 >= standLine(p, y, -0.180, 0.640, -0.560, 0.690) ? 1.0 : 0.0) + 0.8 * (0.012 >= abs(y - 0.120) ? 1.0 : 0.0) * (0.034 >= abs(p - 0.090) ? 1.0 : 0.0);
        }
        else if (kind < 187.5)
        {
            // An ice cream, a big one, with everything
            float p = b < 0.5 ? x : -x;
            float q = max(abs(p) - 0.300 * y / 0.560, y - 0.560);
            float v = min(standOval(p + 0.150, y - 0.640, 0.185, 0.165), min(standOval(p - 0.160, y - 0.640, 0.185, 0.165), standOval(p, y - 0.840, 0.190, 0.170)));
            v = min(v, max(abs(y - 0.560) - 0.030 - 0.022 * sin(38.0 * p), abs(p) - 0.310));
            d = min(q, v);
            d = min(d, max(abs(p - 0.200 - 0.420 * (y - 0.900)) - 0.034, abs(y - 0.960) - 0.180));
            d = min(d, standLine(p, y, -0.020, 1.040, -0.020, 1.040) - 0.052);
            d = min(d, standLine(p, y, -0.020, 1.080, 0.060, 1.170) - 0.008);
            d = min(d, standLine(p, y, -0.310, 0.400, -0.310, 0.350) - 0.018);
            a = min(abs(sin(17.0 * (p + 0.560 * y))), abs(sin(17.0 * (p - 0.560 * y))));
            b = abs(sin(31.0 * p + 9.0 * sin(23.0 * y))) + abs(sin(29.0 * y + 7.0 * sin(19.0 * p)));
            lamp = 0.8 * (0.130 >= a ? 1.0 : 0.0) * (-0.012 >= q ? 1.0 : 0.0) + 1.0 * (0.260 >= b ? 1.0 : 0.0) * (-0.020 >= v ? 1.0 : 0.0) * (y >= 0.600 ? 1.0 : 0.0) + 0.7 * (0.005 >= abs(v + 0.018) ? 1.0 : 0.0) * (y >= 0.590 ? 1.0 : 0.0) + 1.4 * (0.016 >= standLine(p, y, -0.036, 1.055, -0.036, 1.055) ? 1.0 : 0.0) + 0.8 * (0.006 >= abs(p - 0.200 - 0.420 * (y - 0.900)) ? 1.0 : 0.0) * (0.170 >= abs(y - 0.960) ? 1.0 : 0.0);
        }
        else if (kind < 188.5)
        {
            // A dachshund, most of it here already
            float p = b < 0.5 ? x : -x;
            float q = standLine(p, y, -0.440, 0.300, 0.330, 0.320) - 0.112;
            q = min(q, standLine(p, y, 0.340, 0.350, 0.470, 0.560) - 0.074);
            q = min(q, standOval(p - 0.490, y - 0.620, 0.105, 0.090));
            q = min(q, standLine(p, y, 0.520, 0.610, 0.700, 0.570) - 0.040);
            float v = min(min(standLine(p, y, -0.470, 0.240, -0.500, 0.030), standLine(p, y, -0.360, 0.220, -0.350, 0.030)), min(standLine(p, y, 0.240, 0.240, 0.230, 0.030), standLine(p, y, 0.350, 0.240, 0.390, 0.040))) - 0.038;
            v = min(v, min(standLine(p, y, -0.500, 0.022, -0.455, 0.022), min(standLine(p, y, -0.350, 0.022, -0.305, 0.022), min(standLine(p, y, 0.230, 0.022, 0.275, 0.022), standLine(p, y, 0.390, 0.032, 0.435, 0.032)))) - 0.022);
            v = min(v, min(standLine(p, y, -0.530, 0.360, -0.640, 0.480), standLine(p, y, -0.640, 0.480, -0.640, 0.640)) - 0.020);
            d = min(q, v);
            a = standOval(p - 0.415 + 0.250 * (y - 0.560), y - 0.560, 0.052, 0.120);
            lamp = 0.9 * (0.006 >= abs(a) ? 1.0 : 0.0) + 1.4 * (0.015 >= standLine(p, y, 0.530, 0.645, 0.530, 0.645) ? 1.0 : 0.0) + 1.2 * (0.018 >= standLine(p, y, 0.725, 0.580, 0.725, 0.580) ? 1.0 : 0.0) + 0.9 * (0.013 >= abs(standLine(p, y, 0.330, 0.470, 0.500, 0.430)) ? 1.0 : 0.0) * (0.0 >= q ? 1.0 : 0.0) + 1.2 * (0.017 >= standLine(p, y, 0.462, 0.395, 0.462, 0.395) ? 1.0 : 0.0) + 0.8 * (0.0 >= max(abs(p + 0.060) - 0.280, abs(y - 0.330) - 0.075) ? 1.0 : 0.0) * (0.400 >= abs(sin(22.0 * p)) ? 1.0 : 0.0) + 0.6 * (0.006 >= abs(max(abs(p + 0.060) - 0.280, abs(y - 0.330) - 0.075)) ? 1.0 : 0.0);
        }
        else if (kind < 189.5)
        {
            // Somebody on a motorcycle, leaving town
            float p = b < 0.5 ? x : -x;
            float t = min(standLine(p, y, -0.400, 0.170, -0.400, 0.170), standLine(p, y, 0.430, 0.170, 0.430, 0.170));
            d = abs(t - 0.140) - 0.028;
            float q = min(standOval(p - 0.090, y - 0.420, 0.170, 0.070), standLine(p, y, -0.400, 0.360, -0.100, 0.360) - 0.036);
            q = min(q, max(abs(p - 0.020) - 0.140, abs(y - 0.230) - 0.090) - 0.020);
            q = min(q, min(standLine(p, y, -0.400, 0.170, -0.060, 0.200), standLine(p, y, -0.120, 0.120, -0.560, 0.110)) - 0.022);
            q = min(q, min(standLine(p, y, 0.430, 0.170, 0.290, 0.560), standLine(p, y, 0.290, 0.560, 0.180, 0.600)) - 0.016);
            float v = min(standLine(p, y, -0.180, 0.450, -0.110, 0.700) - 0.080, standOval(p + 0.040, y - 0.880, 0.090, 0.095));
            v = min(v, min(standLine(p, y, -0.080, 0.720, 0.060, 0.570), standLine(p, y, 0.060, 0.570, 0.200, 0.610)) - 0.032);
            v = min(v, min(standLine(p, y, -0.170, 0.420, 0.090, 0.370), standLine(p, y, 0.090, 0.370, 0.040, 0.130)) - 0.046);
            v = min(v, standLine(p, y, 0.040, 0.110, 0.130, 0.110) - 0.026);
            v = min(v, max(max(-0.140 - p, p + 0.560), abs(y - 0.760 - 0.030 * sin(16.0 * p)) - 0.028));
            d = min(d, min(q, v));
            d = min(d, standLine(p, y, 0.350, 0.500, 0.350, 0.500) - 0.046);
            a = max(standOval(p + 0.020, y - 0.885, 0.076, 0.040), -0.020 - p);
            lamp = 1.4 * (0.026 >= standLine(p, y, 0.365, 0.500, 0.365, 0.500) ? 1.0 : 0.0) + 0.8 * (0.006 >= abs(t - 0.095) ? 1.0 : 0.0) + 0.6 * (0.026 >= t ? 1.0 : 0.0) + 1.2 * (0.0 >= a ? 1.0 : 0.0) + 0.8 * (0.350 >= abs(sin(48.0 * y)) ? 1.0 : 0.0) * (0.0 >= max(abs(p - 0.020) - 0.100, abs(y - 0.230) - 0.070) ? 1.0 : 0.0) + 0.7 * (0.006 >= abs(standOval(p - 0.090, y - 0.420, 0.130, 0.040)) ? 1.0 : 0.0) + 1.0 * (0.016 >= standLine(p, y, -0.560, 0.360, -0.560, 0.360) ? 1.0 : 0.0);
        }
        else if (kind < 190.5)
        {
            // The one with the big drum, who sets the pace
            float p = b < 0.5 ? x : -x;
            float t = standOval(p - 0.200, y - 0.560, 0.265, 0.270);
            float q = min(standOval(p + 0.170, y - 0.880, 0.076, 0.086), standLine(p, y, -0.170, 0.740, -0.160, 0.440) - 0.090);
            q = min(q, max(abs(p + 0.170) - 0.076, abs(y - 1.010) - 0.080));
            q = min(q, standLine(p, y, -0.170, 1.090, -0.150, 1.190) - 0.022);
            float v = min(min(standLine(p, y, -0.140, 0.420, 0.040, 0.300), standLine(p, y, 0.040, 0.300, 0.060, 0.080)) - 0.046, standLine(p, y, -0.180, 0.420, -0.220, 0.060) - 0.050);
            v = min(v, min(standLine(p, y, 0.060, 0.060, 0.150, 0.080), standLine(p, y, -0.220, 0.040, -0.120, 0.030)) - 0.032);
            v = min(v, min(standLine(p, y, -0.210, 0.720, -0.390, 0.620), standLine(p, y, -0.390, 0.620, -0.460, 0.820)) - 0.034);
            v = min(v, standLine(p, y, -0.460, 0.820, -0.310, 1.020) - 0.010);
            v = min(v, standLine(p, y, -0.300, 1.035, -0.300, 1.035) - 0.044);
            d = min(min(t, q), v);
            a = standOval(p - 0.200, y - 0.560, 0.195, 0.200);
            lamp = 0.9 * (0.007 >= abs(a) ? 1.0 : 0.0) + 0.8 * (0.240 >= abs(sin(6.0 * atan2(y - 0.560, p - 0.200))) ? 1.0 : 0.0) * (a >= 0.012 ? 1.0 : 0.0) * (-0.012 >= t ? 1.0 : 0.0) + 1.0 * (0.0 >= standOval(p - 0.200, y - 0.560, 0.070, 0.074) ? 1.0 : 0.0) + 0.9 * (0.012 >= abs(y - 0.950) ? 1.0 : 0.0) * (0.076 >= abs(p + 0.170) ? 1.0 : 0.0) + 1.0 * (0.011 >= standLine(p, y, -0.135, 0.890, -0.135, 0.890) ? 1.0 : 0.0) + 0.7 * (0.220 >= abs(sin(44.0 * y)) ? 1.0 : 0.0) * (0.040 >= abs(p + 0.190) ? 1.0 : 0.0) * (0.130 >= abs(y - 0.600) ? 1.0 : 0.0) + 1.1 * (0.020 >= standLine(p, y, -0.300, 1.035, -0.300, 1.035) ? 1.0 : 0.0);
        }
        else if (kind < 191.5)
        {
            // A mouse, who has seen the cheese and is not a fool
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.260, y - 0.260, 0.215, 0.230), standLine(p, y, -0.180, 0.400, -0.120, 0.560) - 0.100);
            q = min(q, standOval(p + 0.080, y - 0.610, 0.135, 0.105));
            q = min(q, standLine(p, y, -0.020, 0.590, 0.090, 0.550) - 0.036);
            q = min(q, min(standLine(p, y, -0.190, 0.780, -0.190, 0.780) - 0.115, standLine(p, y, -0.020, 0.770, -0.020, 0.770) - 0.090));
            float v = min(min(standLine(p, y, -0.460, 0.100, -0.640, 0.080), standLine(p, y, -0.640, 0.080, -0.680, 0.260)), standLine(p, y, -0.680, 0.260, -0.560, 0.360)) - 0.013;
            v = min(v, standLine(p, y, -0.200, 0.030, -0.020, 0.030) - 0.032);
            v = min(v, min(standLine(p, y, -0.130, 0.430, 0.010, 0.380), standLine(p, y, 0.010, 0.380, 0.060, 0.430)) - 0.026);
            float t = max(max(0.140 - p, p - 0.640), max(-y, y - 0.110 - 0.480 * (p - 0.140)));
            t = max(t, 0.050 - standLine(p, y, 0.430, 0.255, 0.430, 0.255));
            d = min(min(q, v), t);
            a = min(min(standLine(p, y, 0.300, 0.080, 0.300, 0.080) - 0.030, standLine(p, y, 0.540, 0.090, 0.540, 0.090) - 0.046), min(standLine(p, y, 0.560, 0.230, 0.560, 0.230) - 0.026, standLine(p, y, 0.420, 0.110, 0.420, 0.110) - 0.018));
            b = min(abs(standLine(p, y, -0.190, 0.780, -0.190, 0.780) - 0.074), abs(standLine(p, y, -0.020, 0.770, -0.020, 0.770) - 0.056));
            lamp = 1.0 * (0.0 >= a ? 1.0 : 0.0) + 0.8 * (0.005 >= abs(t + 0.016) ? 1.0 : 0.0) + 0.8 * (0.006 >= b ? 1.0 : 0.0) + 1.4 * (0.018 >= standLine(p, y, -0.045, 0.645, -0.045, 0.645) ? 1.0 : 0.0) + 1.2 * (0.016 >= standLine(p, y, 0.120, 0.555, 0.120, 0.555) ? 1.0 : 0.0) + 0.6 * (0.004 >= min(standLine(p, y, 0.070, 0.560, 0.180, 0.620), standLine(p, y, 0.070, 0.545, 0.190, 0.530)) ? 1.0 : 0.0) + 0.7 * (0.005 >= abs(standOval(p + 0.250, y - 0.240, 0.130, 0.150)) ? 1.0 : 0.0);
        }
        return float3(d, lamp, 0.0);
    }

    float3 standPart12(float kind, float x, float y, float a, float b)
    {
        float s = abs(x);
        float d = 9.0;
        float lamp = 0.0;
        if (kind < 192.5)
        {
            // Three wishes, and somebody with his arms folded
            float p = b < 0.5 ? x : -x;
            float t = min(standOval(p + 0.080, y - 0.110, 0.230, 0.085), standLine(p, y, 0.100, 0.110, 0.380, 0.210) - 0.026 - 0.060 * max(0.380 - p, 0.0));
            t = min(t, abs(standLine(p, y, -0.340, 0.140, -0.340, 0.140) - 0.070) - 0.015);
            t = min(t, max(abs(p + 0.080) - 0.110 + 0.500 * (0.020 - y), abs(y - 0.016) - 0.016));
            float v = min(standLine(p, y, 0.385, 0.220, 0.460, 0.330) - 0.022, standLine(p, y, 0.460, 0.330, 0.330, 0.430) - 0.044);
            v = min(v, standLine(p, y, 0.330, 0.430, 0.110, 0.500) - 0.080);
            float q = max(abs(p - 0.050) - 0.110 - 0.420 * max(y - 0.520, 0.0), abs(y - 0.650) - 0.160);
            q = min(q, min(standOval(p - 0.050, y - 0.900, 0.098, 0.105), standLine(p, y, 0.050, 1.050, 0.050, 1.050) - 0.040));
            q = min(q, min(standLine(p, y, -0.120, 0.770, -0.150, 0.620), standLine(p, y, 0.220, 0.770, 0.250, 0.620)) - 0.056);
            q = min(q, min(standLine(p, y, -0.150, 0.610, 0.170, 0.690), standLine(p, y, 0.250, 0.610, -0.070, 0.690)) - 0.046);
            d = min(min(t, v), q);
            a = min(standLine(p, y, -0.130, 0.600, 0.170, 0.690), standLine(p, y, 0.230, 0.600, -0.070, 0.690));
            lamp = 0.8 * (0.005 >= abs(a - 0.034) ? 1.0 : 0.0) * (0.090 >= abs(y - 0.640) ? 1.0 : 0.0) + 1.3 * (0.013 >= standLine(abs(p - 0.050), y, 0.036, 0.915, 0.036, 0.915) ? 1.0 : 0.0) + 0.9 * (0.0 >= standOval(p - 0.050, y - 0.835, 0.012, 0.040) ? 1.0 : 0.0) + 1.1 * (0.015 >= standLine(abs(p - 0.050), y, 0.104, 0.870, 0.104, 0.870) ? 1.0 : 0.0) + 0.9 * (0.010 >= abs(y - 1.008) ? 1.0 : 0.0) * (0.040 >= abs(p - 0.050) ? 1.0 : 0.0) + 0.9 * (0.012 >= abs(y - 0.120) ? 1.0 : 0.0) * (0.190 >= abs(p + 0.080) ? 1.0 : 0.0) + 0.6 * (0.200 >= abs(sin(30.0 * (y - 0.500 * p))) ? 1.0 : 0.0) * (-0.016 >= v ? 1.0 : 0.0) + 1.3 * (0.020 >= standLine(p, y, -0.080, 0.215, -0.080, 0.215) ? 1.0 : 0.0);
        }
        else if (kind < 193.5)
        {
            // A bee, who should not be able to, and a flower that is counting on it
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.170, y - 0.720, 0.245, 0.150), standOval(p - 0.090, y - 0.740, 0.095, 0.095));
            q = min(q, standLine(p, y, -0.400, 0.700, -0.480, 0.680) - 0.014);
            q = min(q, min(standLine(p, y, 0.120, 0.810, 0.200, 0.910), standLine(p, y, 0.080, 0.820, 0.110, 0.930)) - 0.010);
            float v = min(standOval(p + 0.260 + 0.450 * (y - 0.960), y - 0.960, 0.090, 0.175), standOval(p + 0.110 - 0.150 * (y - 0.940), y - 0.940, 0.080, 0.160));
            v = min(v, min(min(standLine(p, y, -0.080, 0.600, -0.050, 0.510), standLine(p, y, -0.180, 0.590, -0.170, 0.490)), standLine(p, y, -0.280, 0.590, -0.300, 0.500)) - 0.012);
            float t = min(standLine(p, y, 0.420, 0.000, 0.380, 0.330) - 0.018, standOval(p - 0.500 + 0.500 * (y - 0.130), y - 0.130, 0.110, 0.040));
            t = min(t, min(standOval(p - 0.280 - 0.500 * (y - 0.180), y - 0.180, 0.110, 0.040), 9.0));
            b = max(abs(standLine(p, y, 0.370, 0.440, 0.370, 0.440) - 0.100), 0.0);
            t = min(t, standLine(p, y, 0.370, 0.440, 0.370, 0.440) - 0.120 - 0.050 * sin(8.0 * atan2(y - 0.440, p - 0.370)));
            d = min(min(q, v), t);
            lamp = 1.0 * (0.420 >= abs(sin(17.0 * (p + 0.170))) ? 1.0 : 0.0) * (0.0 >= standOval(p + 0.170, y - 0.720, 0.225, 0.132) ? 1.0 : 0.0) + 1.4 * (0.018 >= standLine(p, y, 0.125, 0.760, 0.125, 0.760) ? 1.0 : 0.0) + 0.6 * (0.005 >= abs(standOval(p + 0.110 - 0.150 * (y - 0.940), y - 0.940, 0.050, 0.120)) ? 1.0 : 0.0) + 0.6 * (0.005 >= abs(standOval(p + 0.260 + 0.450 * (y - 0.960), y - 0.960, 0.058, 0.130)) ? 1.0 : 0.0) + 1.2 * (0.052 >= standLine(p, y, 0.370, 0.440, 0.370, 0.440) ? 1.0 : 0.0) + 0.6 * (0.005 >= abs(b) ? 1.0 : 0.0);
        }
        else if (kind < 194.5)
        {
            // Two on the trapeze, and nobody holding either of them just now
            float p = b < 0.5 ? x : -x;
            float q = min(standLine(p, y, -0.620, 1.180, -0.520, 0.860), standLine(p, y, -0.380, 1.180, -0.330, 0.860)) - 0.009;
            q = min(q, standLine(p, y, -0.545, 0.850, -0.305, 0.850) - 0.015);
            float v = min(min(standLine(p, y, -0.490, 0.860, -0.440, 0.760), standLine(p, y, -0.360, 0.860, -0.390, 0.760)) - 0.034, standLine(p, y, -0.415, 0.780, -0.330, 0.560) - 0.062);
            v = min(v, standOval(p + 0.290, y - 0.455, 0.056, 0.064));
            v = min(v, min(standLine(p, y, -0.330, 0.540, -0.200, 0.500), standLine(p, y, -0.200, 0.500, -0.080, 0.540)) - 0.021);
            float t = min(standLine(p, y, 0.200, 0.560, 0.380, 0.490) - 0.060, standOval(p - 0.105, y - 0.600, 0.054, 0.060));
            t = min(t, min(standLine(p, y, 0.200, 0.590, 0.110, 0.690), standLine(p, y, 0.110, 0.690, 0.000, 0.660)) - 0.020);
            t = min(t, min(standLine(p, y, 0.380, 0.490, 0.500, 0.400), min(standLine(p, y, 0.500, 0.400, 0.660, 0.420), standLine(p, y, 0.400, 0.480, 0.620, 0.520))) - 0.030);
            d = min(min(q, v), t);
            d = min(d, min(standLine(p, y, 0.520, 1.180, 0.640, 0.900), standLine(p, y, 0.330, 1.180, 0.470, 0.850)) - 0.008);
            d = min(d, standLine(p, y, 0.450, 0.838, 0.660, 0.912) - 0.014);
            d = min(d, min(max(abs(y - 0.170 - 0.090 * p * p) - 0.012, abs(p) - 0.560), min(standLine(abs(p), y, 0.560, 0.000, 0.560, 0.260), standLine(abs(p), y, 0.560, 0.190, 0.640, 0.000)) - 0.012));
            lamp = 0.9 * (0.350 >= abs(sin(60.0 * (y + 0.390 * p))) ? 1.0 : 0.0) * (0.0 >= min(v + 0.020, t + 0.018) ? 1.0 : 0.0) + 1.0 * (0.200 >= abs(sin(48.0 * p)) ? 1.0 : 0.0) * (0.042 >= abs(y - 0.120) ? 1.0 : 0.0) * (0.550 >= abs(p) ? 1.0 : 0.0) + 1.3 * (0.020 >= min(standLine(p, y, -0.620, 1.190, -0.620, 1.190), min(standLine(p, y, -0.380, 1.190, -0.380, 1.190), min(standLine(p, y, 0.330, 1.190, 0.330, 1.190), standLine(p, y, 0.520, 1.190, 0.520, 1.190)))) ? 1.0 : 0.0);
        }
        else if (kind < 195.5)
        {
            // A caterpillar on a toadstool, with a question
            float p = b < 0.5 ? x : -x;
            float q = min(max(standOval(p, y - 0.400, 0.560, 0.260), 0.400 - y), max(abs(p - 0.050 * sin(6.0 * y)) - 0.085 - 0.120 * max(0.120 - y, 0.0), abs(y - 0.200) - 0.210));
            float v = min(standOval(p + 0.310, y - 0.690, 0.110, 0.100), min(standOval(p + 0.150, y - 0.735, 0.110, 0.105), min(standOval(p - 0.010, y - 0.755, 0.110, 0.110), standOval(p - 0.160, y - 0.790, 0.105, 0.110))));
            v = min(v, min(standOval(p - 0.240, y - 0.900, 0.095, 0.100), standOval(p - 0.250, y - 1.040, 0.118, 0.110)));
            v = min(v, min(standLine(p, y, 0.210, 1.120, 0.140, 1.230), standLine(p, y, 0.290, 1.130, 0.320, 1.245)) - 0.011);
            v = min(v, min(standLine(p, y, 0.140, 1.235, 0.140, 1.235), standLine(p, y, 0.320, 1.250, 0.320, 1.250)) - 0.024);
            float t = min(standLine(p, y, 0.330, 0.980, 0.520, 0.900) - 0.013, max(abs(p - 0.545) - 0.042, abs(y - 0.915) - 0.052));
            t = min(t, standLine(p, y, 0.300, 0.880, 0.440, 0.920) - 0.017);
            t = min(t, min(standOval(p - 0.550, y - 1.060, 0.045, 0.036), min(standOval(p - 0.600, y - 1.160, 0.062, 0.046), standOval(p - 0.530, y - 1.270, 0.085, 0.056))));
            d = min(min(q, v), t);
            a = min(min(standOval(p + 0.330, y - 0.510, 0.070, 0.050), standOval(p + 0.110, y - 0.560, 0.080, 0.055)), min(standOval(p - 0.140, y - 0.500, 0.070, 0.048), standOval(p - 0.360, y - 0.500, 0.056, 0.040)));
            b = min(min(standLine(p, y, -0.310, 0.690, -0.310, 0.690), standLine(p, y, -0.150, 0.735, -0.150, 0.735)), min(standLine(p, y, 0.010, 0.755, 0.010, 0.755), min(standLine(p, y, 0.160, 0.790, 0.160, 0.790), standLine(p, y, 0.240, 0.900, 0.240, 0.900))));
            lamp = 1.2 * (0.0 >= a ? 1.0 : 0.0) + 0.9 * (0.010 >= abs(b - 0.052) ? 1.0 : 0.0) + 1.3 * (0.020 >= min(standLine(p, y, 0.290, 1.060, 0.290, 1.060), standLine(p, y, 0.215, 1.065, 0.215, 1.065)) ? 1.0 : 0.0) + 0.9 * (0.007 >= standLine(p, y, 0.225, 0.995, 0.310, 1.000) ? 1.0 : 0.0) + 1.5 * (0.012 >= abs(y - 0.958) ? 1.0 : 0.0) * (0.036 >= abs(p - 0.545) ? 1.0 : 0.0) + 0.7 * (0.220 >= abs(sin(44.0 * p)) ? 1.0 : 0.0) * (0.018 >= abs(y - 0.424) ? 1.0 : 0.0) * (0.500 >= abs(p) ? 1.0 : 0.0);
        }
        else if (kind < 196.5)
        {
            // Somebody taking a photograph, who would like you to hold still
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p - 0.130) - 0.130, abs(y - 0.760) - 0.130), max(abs(p - 0.330) - 0.080, abs(y - 0.760) - 0.105 + 0.012 * abs(sin(70.0 * p))));
            q = min(q, max(abs(p - 0.440) - 0.036, abs(y - 0.760) - 0.070));
            q = min(q, min(standLine(p, y, 0.150, 0.630, 0.150, 0.000), min(standLine(p, y, 0.120, 0.630, -0.060, 0.000), standLine(p, y, 0.180, 0.630, 0.380, 0.000))) - 0.016);
            float v = max(max(-0.360 - 0.140 * max(0.800 - y, 0.0) - p, p - 0.080), max(y - 0.900 + 1.400 * max(-0.150 - p, 0.0) * max(-0.150 - p, 0.0), 0.500 + 0.100 * sin(26.0 * p) * 0.300 - y));
            v = min(v, standLine(p, y, -0.330, 0.540, -0.390, 0.330) - 0.075);
            v = min(v, min(standLine(p, y, -0.360, 0.330, -0.240, 0.170), min(standLine(p, y, -0.240, 0.170, -0.280, 0.020), standLine(p, y, -0.430, 0.330, -0.500, 0.020))) - 0.042);
            v = min(v, min(standOval(p + 0.235, y - 0.018, 0.075, 0.030), standOval(p + 0.455, y - 0.018, 0.075, 0.030)));
            float t = min(standLine(p, y, -0.200, 0.700, -0.120, 1.060) - 0.024, max(abs(y - 1.090) - 0.018, abs(p + 0.110) - 0.150));
            d = min(min(q, v), t);
            b = 0.090 + 0.050 * abs(sin(4.0 * atan2(y - 1.150, p + 0.110)));
            lamp = 1.4 * (b >= standLine(p, y, -0.110, 1.150, -0.110, 1.150) ? 1.0 : 0.0) * (y >= 1.106 ? 1.0 : 0.0) + 1.4 * (0.010 >= abs(p - 0.462) ? 1.0 : 0.0) * (0.050 >= abs(y - 0.760) ? 1.0 : 0.0) + 0.7 * (0.240 >= abs(sin(75.0 * p)) ? 1.0 : 0.0) * (0.070 >= abs(p - 0.330) ? 1.0 : 0.0) * (0.084 >= abs(y - 0.760) ? 1.0 : 0.0) + 0.7 * (0.005 >= abs(max(abs(p - 0.130) - 0.100, abs(y - 0.760) - 0.100)) ? 1.0 : 0.0);
        }
        else if (kind < 197.5)
        {
            // A fish with a lamp, and all its own teeth
            float p = b < 0.5 ? x : -x;
            float q = standOval(p + 0.080, y - 0.520, 0.440, 0.340);
            q = max(q, 0.620 * (p - 0.050) - abs(y - 0.480 - 0.100 * p));
            float v = min(standOval(p + 0.560, y - 0.520, 0.110, 0.060), max(max(-0.700 - p, p + 0.540), abs(y - 0.520) - 0.080 + 1.050 * min(p + 0.540, 0.0)));
            v = min(v, max(standOval(p + 0.170, y - 0.850, 0.250, 0.150), 0.040 * abs(sin(22.0 * p)) + y - 0.950));
            v = min(v, max(standOval(p + 0.100, y - 0.180, 0.150, 0.100), 0.100 + 0.030 * abs(sin(26.0 * p)) - y));
            float t = min(standLine(p, y, 0.060, 0.840, 0.120, 1.060), min(standLine(p, y, 0.120, 1.060, 0.300, 1.160), min(standLine(p, y, 0.300, 1.160, 0.470, 1.080), standLine(p, y, 0.470, 1.080, 0.510, 0.940)))) - 0.014;
            t = min(t, standLine(p, y, 0.515, 0.880, 0.515, 0.880) - 0.070);
            a = 0.480 + 0.100 * p;
            b = abs(sin(38.0 * p));
            s = 0.620 * (p - 0.050);
            t = min(t, max(max(abs(p - 0.230) - 0.130, standOval(p + 0.080, y - 0.520, 0.440, 0.340)), abs(abs(y - a) - s) - 0.052 * b));
            d = min(min(q, v), t);
            lamp = 1.6 * (0.056 >= standLine(p, y, 0.515, 0.880, 0.515, 0.880) ? 1.0 : 0.0) + 1.2 * (0.046 >= standLine(p, y, 0.090, 0.690, 0.090, 0.690) ? 1.0 : 0.0) - 1.2 * (0.020 >= standLine(p, y, 0.105, 0.690, 0.105, 0.690) ? 1.0 : 0.0) + 0.8 * (-0.006 >= max(max(abs(p - 0.230) - 0.130, standOval(p + 0.080, y - 0.520, 0.440, 0.340)), abs(abs(y - a) - s) - 0.040 * b) ? 1.0 : 0.0) + 0.8 * (0.016 >= min(standLine(p, y, -0.080, 0.480, -0.080, 0.480), min(standLine(p, y, -0.200, 0.500, -0.200, 0.500), min(standLine(p, y, -0.320, 0.515, -0.320, 0.515), standLine(p, y, -0.430, 0.520, -0.430, 0.520)))) ? 1.0 : 0.0);
        }
        else if (kind < 198.5)
        {
            // A toaster, and two that are done
            float p = b < 0.5 ? x : -x;
            float q = max(max(abs(p) - 0.420, abs(y - 0.350) - 0.250), min(1.0, abs(p) - 0.420 + max(y - 0.480, 0.0) * 0.800));
            q = min(q, max(abs(p) - 0.460, abs(y - 0.080) - 0.038));
            q = min(q, min(standOval(abs(p) - 0.330, y - 0.020, 0.060, 0.034), max(abs(p - 0.470) - 0.050, abs(y - 0.430) - 0.026)));
            float v = min(max(abs(p + 0.170 - 0.100 * (y - 0.900)) - 0.150, abs(y - 0.830) - 0.160), min(standOval(p + 0.235 - 0.100 * (y - 0.900), y - 0.980, 0.110, 0.078), standOval(p + 0.080 - 0.100 * (y - 0.900), y - 0.980, 0.110, 0.078)));
            float t = min(max(abs(p - 0.195 + 0.140 * (y - 1.000)) - 0.150, abs(y - 0.990) - 0.150), min(standOval(p - 0.120 + 0.140 * (y - 1.000), y - 1.130, 0.110, 0.078), standOval(p - 0.270 + 0.140 * (y - 1.000), y - 1.130, 0.110, 0.078)));
            d = min(min(q, v), t);
            d = min(d, min(standLine(p, y, -0.450, 0.090, -0.580, 0.040), standLine(p, y, -0.580, 0.040, -0.700, 0.110)) - 0.013);
            a = max(abs(p) - 0.290, abs(y - 0.330) - 0.130);
            b = min(max(abs(p - 0.150 + 0.140 * (y - 1.000)) - 0.012, abs(y - 0.720) - 0.050), max(abs(p - 0.240 + 0.140 * (y - 1.000)) - 0.012, abs(y - 0.720) - 0.050));
            d = min(d, b);
            lamp = 1.4 * (0.012 >= abs(y - 0.612) ? 1.0 : 0.0) * (0.135 >= abs(abs(p) - 0.185) ? 1.0 : 0.0) + 0.8 * (0.006 >= abs(a) ? 1.0 : 0.0) + 0.9 * (0.150 >= abs(sin(16.0 * (p + y))) ? 1.0 : 0.0) * (-0.020 >= a ? 1.0 : 0.0) + 0.9 * (0.006 >= abs(v + 0.030) ? 1.0 : 0.0) + 0.9 * (0.006 >= abs(t + 0.030) ? 1.0 : 0.0) + 1.1 * (0.0 >= standOval(p + 0.150, y - 0.870, 0.056, 0.036) ? 1.0 : 0.0) + 1.0 * (-0.004 >= b ? 1.0 : 0.0);
        }
        else if (kind < 199.5)
        {
            // A flytrap, being very patient, and a fly, being very interested
            float p = b < 0.5 ? x : -x;
            float q = min(standLine(p, y, 0.000, 0.000, -0.080, 0.300), min(standLine(p, y, -0.080, 0.300, -0.030, 0.560), standLine(p, y, 0.000, 0.060, 0.260, 0.260))) - 0.028;
            q = min(q, min(standLine(p, y, 0.260, 0.260, 0.400, 0.460), standLine(p, y, 0.000, 0.060, -0.360, 0.230)) - 0.024);
            q = min(q, min(standOval(p + 0.230, y - 0.080, 0.260, 0.050), standOval(p - 0.230, y - 0.070, 0.260, 0.046)));
            float v = max(standOval(p + 0.020, y - 0.780, 0.310, 0.250), 0.640 * (p + 0.170) - abs(y - 0.780 + 0.250 * p));
            float t = max(standOval(p - 0.440, y - 0.560, 0.150, 0.130), 0.020 + 0.300 * (p - 0.380) - abs(y - 0.560));
            t = min(t, max(standOval(p + 0.440, y - 0.310, 0.130, 0.110), 0.020 + 0.300 * (-0.390 - p) - abs(y - 0.310)));
            a = 0.780 - 0.250 * p;
            b = 0.640 * (p + 0.170);
            s = max(abs(p - 0.120) - 0.150, abs(abs(y - a) - b + 0.020) - 0.070 * abs(sin(27.0 * p)));
            d = min(min(q, v), min(t, s));
            d = min(d, min(standOval(p - 0.460, y - 0.900, 0.052, 0.036), min(standOval(p - 0.430, y - 0.955, 0.024, 0.044), standOval(p - 0.490, y - 0.955, 0.024, 0.044))));
            lamp = 1.0 * (-0.008 >= s ? 1.0 : 0.0) + 0.7 * (0.005 >= abs(v + 0.026) ? 1.0 : 0.0) + 1.0 * (0.018 >= min(standLine(p, y, -0.130, 0.890, -0.130, 0.890), min(standLine(p, y, -0.200, 0.800, -0.200, 0.800), min(standLine(p, y, -0.150, 0.690, -0.150, 0.690), standLine(p, y, -0.020, 0.930, -0.020, 0.930)))) ? 1.0 : 0.0) + 1.2 * (0.0 >= min(standOval(p - 0.430, y - 0.960, 0.014, 0.032), standOval(p - 0.490, y - 0.960, 0.014, 0.032)) ? 1.0 : 0.0) + 0.7 * (0.005 >= abs(t + 0.022) ? 1.0 : 0.0);
        }
        else if (kind < 200.5)
        {
            // A chest with the lid up, that was buried and is not now
            float p = b < 0.5 ? x : -x;
            float q = max(abs(p) - 0.440, abs(y - 0.230) - 0.170);
            float v = max(standOval(p, y - 0.560, 0.480, 0.270), 0.560 + 0.080 * p - y);
            v = min(v, min(standLine(p, y, -0.440, 0.400, -0.450, 0.580), standLine(p, y, 0.440, 0.400, 0.440, 0.540)) - 0.014);
            float t = min(standOval(p + 0.180, y - 0.400, 0.220, 0.085), min(standOval(p - 0.160, y - 0.400, 0.240, 0.100), standOval(p, y - 0.430, 0.150, 0.085)));
            t = min(t, min(standOval(p - 0.560, y - 0.050, 0.200, 0.075), standOval(p + 0.580, y - 0.040, 0.150, 0.060)));
            t = min(t, min(standLine(p, y, -0.640, 0.060, -0.560, 0.620) - 0.017, min(standLine(p, y, -0.620, 0.630, -0.500, 0.610) - 0.017, max(abs(p + 0.655 - 0.140 * (y - 0.060)) - 0.070 - 0.200 * min(y, 0.0), abs(y - 0.080) - 0.090))));
            d = min(min(q, v), t);
            a = abs(sin(34.0 * p)) + abs(sin(41.0 * y + 5.0 * p));
            lamp = 1.2 * (0.900 >= a ? 1.0 : 0.0) * (0.0 >= min(standOval(p + 0.180, y - 0.400, 0.210, 0.078), min(standOval(p - 0.160, y - 0.400, 0.230, 0.092), standOval(p, y - 0.430, 0.140, 0.078))) ? 1.0 : 0.0) * (y >= 0.400 ? 1.0 : 0.0) + 0.9 * (0.020 >= abs(abs(p) - 0.290) ? 1.0 : 0.0) * (-0.008 >= q ? 1.0 : 0.0) + 0.9 * (0.020 >= abs(abs(p) - 0.290) ? 1.0 : 0.0) * (-0.012 >= v ? 1.0 : 0.0) + 1.4 * (0.0 >= max(abs(p) - 0.055, abs(y - 0.340) - 0.055) ? 1.0 : 0.0) - 1.4 * (0.010 >= min(standLine(p, y, 0.000, 0.350, 0.000, 0.350) - 0.006, max(abs(p) - 0.007, abs(y - 0.325) - 0.020)) ? 1.0 : 0.0) + 0.8 * (0.006 >= abs(v + 0.026) ? 1.0 : 0.0) * (y >= 0.590 ? 1.0 : 0.0) + 1.2 * (0.022 >= min(standLine(p, y, 0.500, 0.105, 0.500, 0.105), min(standLine(p, y, 0.600, 0.090, 0.600, 0.090), standLine(p, y, -0.500, 0.075, -0.500, 0.075))) ? 1.0 : 0.0);
        }
        else if (kind < 201.5)
        {
            // Somebody at sea in the bath, with a sail up
            float p = b < 0.5 ? x : -x;
            float q = max(standOval(p, y - 0.390, 0.530, 0.330), y - 0.390);
            q = min(q, max(abs(y - 0.395) - 0.026, abs(p) - 0.580));
            q = min(q, min(standLine(abs(p), y, 0.290, 0.130, 0.350, 0.040) - 0.026, standOval(abs(p) - 0.385, y - 0.018, 0.060, 0.030)));
            q = min(q, min(standLine(p, y, -0.540, 0.390, -0.540, 0.900), min(standLine(p, y, -0.540, 0.900, -0.480, 0.950), standLine(p, y, -0.480, 0.950, -0.400, 0.900))) - 0.014);
            q = min(q, max(abs(p + 0.385 + 0.300 * (y - 0.880)) - 0.060 - 0.700 * (0.900 - y), abs(y - 0.870) - 0.028));
            float v = standLine(p, y, 0.100, 0.340, 0.100, 1.200) - 0.015;
            v = min(v, max(max(p - 0.080, 0.540 - y), max(y - 1.150 - 0.900 * p, 0.050 * sin(5.0 * (y - 0.480)) - 0.270 - p)));
            float t = min(standOval(p - 0.360, y - 0.560, 0.075, 0.085), min(standLine(p, y, 0.360, 0.500, 0.370, 0.360) - 0.066, max(abs(p - 0.350) - 0.100, abs(y - 0.650) - 0.020)));
            t = min(t, min(max(abs(p - 0.360) - 0.066, abs(y - 0.690) - 0.040), standLine(p, y, 0.330, 0.460, 0.180, 0.480) - 0.020));
            d = min(min(q, v), t);
            d = min(d, min(min(standLine(p, y, -0.200, 0.440, -0.200, 0.440) - 0.070, standLine(p, y, -0.300, 0.440, -0.300, 0.440) - 0.055), min(standLine(p, y, -0.110, 0.450, -0.110, 0.450) - 0.050, min(standLine(p, y, 0.200, 0.440, 0.200, 0.440) - 0.055, standLine(p, y, 0.500, 0.450, 0.500, 0.450) - 0.056))));
            a = max(max(p - 0.080, 0.540 - y), max(y - 1.150 - 0.900 * p, 0.050 * sin(5.0 * (y - 0.480)) - 0.270 - p));
            lamp = 0.9 * (0.240 >= abs(sin(17.0 * y)) ? 1.0 : 0.0) * (-0.014 >= a ? 1.0 : 0.0) + 0.8 * (0.007 >= abs(y - 0.345) ? 1.0 : 0.0) * (0.500 >= abs(p) ? 1.0 : 0.0) + 1.0 * (0.008 >= abs(y - 0.665) ? 1.0 : 0.0) * (0.064 >= abs(p - 0.360) ? 1.0 : 0.0) + 1.2 * (0.012 >= standLine(p, y, 0.330, 0.570, 0.330, 0.570) ? 1.0 : 0.0) + 0.9 * (0.005 >= min(abs(standLine(p, y, -0.200, 0.440, -0.200, 0.440) - 0.054), min(abs(standLine(p, y, -0.300, 0.440, -0.300, 0.440) - 0.040), min(abs(standLine(p, y, 0.200, 0.440, 0.200, 0.440) - 0.040), abs(standLine(p, y, 0.500, 0.450, 0.500, 0.450) - 0.041)))) ? 1.0 : 0.0) + 0.8 * (0.300 >= abs(sin(26.0 * y + 3.0 * p)) ? 1.0 : 0.0) * (0.005 >= abs(abs(p + 0.385 + 0.200 * (y - 0.800)) - 0.030) ? 1.0 : 0.0) * (0.140 >= abs(y - 0.680) ? 1.0 : 0.0);
        }
        else if (kind < 202.5)
        {
            // A mole in a hat with a lamp on it, up for a moment
            float p = b < 0.5 ? x : -x;
            float q = max(standOval(p, y, 0.620, 0.260) - 0.012 * sin(40.0 * p), 0.0 - y);
            float v = min(standOval(p, y - 0.400, 0.230, 0.300), standOval(p - 0.030, y - 0.680, 0.190, 0.165));
            v = min(v, min(standLine(p, y, 0.100, 0.670, 0.300, 0.640) - 0.060 + 0.120 * max(p - 0.150, 0.0), standOval(p - 0.310, y - 0.645, 0.036, 0.032)));
            v = min(v, max(standOval(p, y - 0.765, 0.200, 0.165), 0.765 - y));
            v = min(v, max(abs(y - 0.770) - 0.018, abs(p - 0.030) - 0.245));
            v = min(v, max(abs(p - 0.180) - 0.034, abs(y - 0.850) - 0.042));
            float t = min(standLine(p, y, -0.180, 0.480, -0.330, 0.560), standLine(p, y, -0.330, 0.560, -0.380, 0.700)) - 0.044;
            t = min(t, standLine(p, y, -0.330, 0.380, -0.450, 1.080) - 0.016);
            t = min(t, max(abs(y - 1.060 - 0.160 * (p + 0.450) + 1.300 * (p + 0.450) * (p + 0.450)) - 0.026 + 0.050 * abs(p + 0.450), abs(p + 0.450) - 0.230));
            t = min(t, min(standLine(p, y, 0.170, 0.440, 0.330, 0.330) - 0.040, min(standOval(p - 0.400, y - 0.300, 0.040, 0.024), min(standOval(p - 0.390, y - 0.340, 0.040, 0.022), standOval(p - 0.370, y - 0.270, 0.026, 0.034)))));
            d = min(min(q, v), t);
            b = max(abs(y - 0.850 + 0.120 * (p - 0.220)) - 0.020 - 0.190 * (p - 0.210), max(0.225 - p, p - 0.700));
            lamp = 1.5 * (0.0 >= max(abs(p - 0.205) - 0.010, abs(y - 0.850) - 0.036) ? 1.0 : 0.0) + 0.35 * (0.0 >= b ? 1.0 : 0.0) + 1.1 * (0.006 >= abs(standLine(p, y, 0.130, 0.700, 0.130, 0.700) - 0.034) ? 1.0 : 0.0) + 0.8 * (0.006 >= standLine(p, y, 0.060, 0.705, -0.100, 0.720) ? 1.0 : 0.0) + 1.0 * (0.260 >= abs(sin(37.0 * p + 9.0 * y)) + abs(sin(43.0 * y + 5.0 * p)) ? 1.0 : 0.0) * (-0.020 >= q ? 1.0 : 0.0) + 0.8 * (0.006 >= abs(y - 0.770) ? 1.0 : 0.0) * (0.230 >= abs(p - 0.030) ? 1.0 : 0.0);
        }
        else if (kind < 203.5)
        {
            // A dolphin going through a hoop, out over the water
            float p = b < 0.5 ? x : -x;
            a = p + 0.020;
            float q = y - 0.720 + 1.050 * a * a;
            float v = max(abs(q) - 0.135 * sqrt(max(1.0 - a * a / 0.250, 0.0)) - 0.004, abs(a) - 0.500);
            v = min(v, standLine(p, y, 0.430, 0.500, 0.580, 0.330) - 0.034);
            v = min(v, max(max(q - 0.170 + 0.900 * (a + 0.050), 0.080 - q), max(-0.160 - a, a - 0.040)));
            v = min(v, min(standLine(p, y, 0.140, 0.590, 0.050, 0.430), standLine(p, y, 0.180, 0.580, 0.070, 0.440)) - 0.026);
            v = min(v, min(standLine(p, y, -0.490, 0.460, -0.560, 0.330) - 0.030, min(standLine(p, y, -0.560, 0.330, -0.700, 0.330), standLine(p, y, -0.560, 0.330, -0.560, 0.170)) - 0.027));
            float t = abs(standOval(p - 0.040, y - 0.700, 0.120, 0.400)) - 0.016;
            t = max(t, 0.0 - v + 0.020 - 9.0 * max(0.040 - p, 0.0));
            t = min(t, standLine(p, y, 0.040, 1.090, 0.040, 1.250) - 0.010);
            d = min(v, t);
            d = min(d, min(standLine(p, y, -0.560, 0.080, -0.560, 0.080) - 0.024, min(standLine(p, y, -0.660, 0.140, -0.660, 0.140) - 0.018, min(standLine(p, y, -0.480, 0.110, -0.480, 0.110) - 0.018, standLine(p, y, -0.600, 0.020, -0.600, 0.020) - 0.028))));
            b = abs(sin(6.0 * atan2((y - 0.700) / 0.400, (p - 0.040) / 0.120)));
            lamp = 1.2 * (0.450 >= b ? 1.0 : 0.0) * (0.010 >= abs(standOval(p - 0.040, y - 0.700, 0.120, 0.400)) ? 1.0 : 0.0) * (0.0 >= t ? 1.0 : 0.0) + 1.3 * (0.015 >= standLine(p, y, 0.365, 0.600, 0.365, 0.600) ? 1.0 : 0.0) + 0.8 * (0.006 >= abs(q + 0.050) ? 1.0 : 0.0) * (0.380 >= abs(a - 0.020) ? 1.0 : 0.0) + 0.8 * (0.006 >= standLine(p, y, 0.430, 0.480, 0.560, 0.335) ? 1.0 : 0.0) + 1.0 * (0.012 >= min(standLine(p, y, -0.560, 0.080, -0.560, 0.080), min(standLine(p, y, -0.660, 0.140, -0.660, 0.140), standLine(p, y, -0.480, 0.110, -0.480, 0.110))) ? 1.0 : 0.0);
        }
        else if (kind < 204.5)
        {
            // Somebody in the curl of a wave, for as long as it lasts
            float p = b < 0.5 ? x : -x;
            float q = max(standOval(p + 0.060, y - 0.360, 0.720, 0.660), 0.0 - min(standOval(p + 0.200, y - 0.420, 0.500, 0.460), max(0.0 - p - 0.120, y - 0.520 + 0.500 * p) + 0.020));
            q = max(q, 0.0 - y);
            q = min(q, max(y - 0.100 - 0.050 * sin(9.0 * p), abs(p) - 0.700));
            float v = min(standLine(p, y, -0.300, 0.150, 0.180, 0.250) - 0.026, max(standLine(p, y, 0.160, 0.246, 0.250, 0.300) - 0.022, 0.0 - 1.0));
            float t = min(standOval(p + 0.030, y - 0.780, 0.062, 0.068), standLine(p, y, -0.040, 0.690, -0.090, 0.480) - 0.060);
            t = min(t, min(min(standLine(p, y, -0.080, 0.460, 0.040, 0.380), standLine(p, y, 0.040, 0.380, 0.020, 0.230)), min(standLine(p, y, -0.110, 0.460, -0.200, 0.340), standLine(p, y, -0.200, 0.340, -0.160, 0.190))) - 0.038);
            t = min(t, min(standLine(p, y, -0.050, 0.660, 0.200, 0.640), standLine(p, y, -0.060, 0.660, -0.280, 0.600)) - 0.024);
            d = min(min(q, v), t);
            a = standOval(p + 0.060, y - 0.360, 0.720, 0.660);
            lamp = 0.9 * (0.007 >= abs(a + 0.040) ? 1.0 : 0.0) * (y >= 0.300 ? 1.0 : 0.0) + 0.8 * (0.006 >= abs(a + 0.090) ? 1.0 : 0.0) * (-0.010 >= q ? 1.0 : 0.0) * (y >= 0.180 ? 1.0 : 0.0) + 0.7 * (0.005 >= abs(a + 0.140) ? 1.0 : 0.0) * (-0.010 >= q ? 1.0 : 0.0) * (y >= 0.180 ? 1.0 : 0.0) + 1.2 * (0.007 >= standLine(p, y, -0.280, 0.154, 0.180, 0.250) ? 1.0 : 0.0) + 1.2 * (0.018 >= min(min(standLine(p, y, -0.440, 0.900, -0.440, 0.900), standLine(p, y, -0.520, 0.780, -0.520, 0.780)), min(standLine(p, y, -0.340, 0.960, -0.340, 0.960), min(standLine(p, y, -0.500, 0.690, -0.500, 0.690), standLine(p, y, -0.420, 0.840, -0.420, 0.840)))) ? 1.0 : 0.0) + 1.0 * (0.010 >= abs(y - 0.540) ? 1.0 : 0.0) * (-0.008 >= t ? 1.0 : 0.0);
        }
        else if (kind < 205.5)
        {
            // Somebody leaving a cannon, as agreed
            float p = b < 0.5 ? x : -x;
            float q = min(standLine(p, y, -0.420, 0.300, -0.050, 0.560) - 0.130 - 0.040 * (y >= 0.480 ? 1.0 : 0.0), standOval(p + 0.440, y - 0.290, 0.170, 0.170));
            q = min(q, abs(standLine(p, y, -0.300, 0.200, -0.300, 0.200) - 0.170) - 0.030);
            q = min(q, min(min(standLine(p, y, -0.300, 0.370, -0.300, 0.030), standLine(p, y, -0.470, 0.200, -0.130, 0.200)), min(standLine(p, y, -0.420, 0.320, -0.180, 0.080), standLine(p, y, -0.420, 0.080, -0.180, 0.320))) - 0.012);
            q = min(q, standLine(p, y, -0.300, 0.150, -0.700, 0.030) - 0.040);
            float v = min(standLine(p, y, 0.300, 0.840, 0.460, 0.950) - 0.062, standOval(p - 0.565, y - 1.035, 0.070, 0.070));
            v = min(v, min(standLine(p, y, 0.480, 0.980, 0.700, 1.060), standLine(p, y, 0.480, 0.940, 0.660, 0.900)) - 0.024);
            v = min(v, min(standLine(p, y, 0.290, 0.850, 0.080, 0.740), standLine(p, y, 0.310, 0.810, 0.130, 0.660)) - 0.034);
            v = min(v, max(max(standLine(p, y, 0.420, 0.960, 0.200, 0.930) - 0.016 - 0.250 * max(0.420 - p, 0.0), 0.160 - p), p - 0.440));
            d = min(q, v);
            b = abs(sin(5.0 * atan2(y - 0.640, p - 0.080)));
            float t = standLine(p, y, 0.080, 0.640, 0.080, 0.640);
            d = min(d, min(standLine(p, y, 0.010, 0.760, 0.010, 0.760) - 0.060, min(standLine(p, y, 0.130, 0.540, 0.130, 0.540) - 0.054, standLine(p, y, 0.210, 0.600, 0.210, 0.600) - 0.036)));
            lamp = 1.3 * (0.070 + 0.070 * b >= t ? 1.0 : 0.0) * (t >= 0.050 ? 1.0 : 0.0) + 1.0 * (0.016 >= abs(p + 0.710 * (y - 0.640) + 0.020) ? 1.0 : 0.0) * (0.140 >= standLine(p, y, -0.420, 0.300, -0.050, 0.560) ? 1.0 : 0.0) + 0.9 * (0.014 >= abs(p + 0.710 * (y - 0.440) + 0.230) ? 1.0 : 0.0) * (0.120 >= standLine(p, y, -0.420, 0.300, -0.050, 0.560) ? 1.0 : 0.0) + 1.2 * (0.007 >= max(abs(standLine(p, y, 0.565, 1.035, 0.565, 1.035) - 0.040), 0.0) ? 1.0 : 0.0) + 0.9 * (0.300 >= abs(sin(40.0 * (p + 0.7 * y))) ? 1.0 : 0.0) * (0.050 >= standLine(p, y, 0.300, 0.840, 0.460, 0.950) ? 1.0 : 0.0) + 0.8 * (0.008 >= abs(standLine(p, y, -0.300, 0.200, -0.300, 0.200) - 0.170) ? 1.0 : 0.0);
        }
        else if (kind < 206.5)
        {
            // A lady in a helmet with horns on, who has not finished
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p) - 0.190 - 0.260 * max(0.560 - y, 0.0), abs(y - 0.290) - 0.290), standOval(p, y - 0.640, 0.240, 0.170));
            float v = min(standOval(p, y - 0.900, 0.112, 0.122), abs(p) - 0.060 + 10.0 * max(abs(y - 0.780) - 0.060, 0.0));
            v = min(v, max(standOval(p, y - 0.960, 0.135, 0.120), 0.955 - y));
            v = min(v, max(abs(y - 0.960) - 0.018, abs(p) - 0.150));
            v = min(v, min(standLine(abs(p), y, 0.120, 1.000, 0.230, 1.020) - 0.034, standLine(abs(p), y, 0.230, 1.020, 0.290, 1.170) - 0.024));
            v = min(v, standLine(abs(p), y, 0.130, 0.900, 0.190, 0.560) - 0.028);
            float t = min(standLine(p, y, -0.200, 0.700, -0.420, 0.760), standLine(p, y, -0.420, 0.760, -0.560, 0.960)) - 0.040;
            t = min(t, min(standLine(p, y, 0.200, 0.700, 0.360, 0.560), standLine(p, y, 0.360, 0.560, 0.480, 0.720)) - 0.040);
            t = min(t, standLine(p, y, 0.480, 0.000, 0.480, 1.180) - 0.013);
            t = min(t, max(abs(p - 0.480) - 0.040 * (1.300 - y) / 0.130, abs(y - 1.230) - 0.066));
            t = min(t, standOval(p - 0.270, y - 0.360, 0.150, 0.150));
            d = min(min(q, v), t);
            lamp = 1.3 * (0.0 >= standOval(p, y - 0.855, 0.040, 0.050) ? 1.0 : 0.0) + 1.0 * (0.013 >= min(standLine(abs(p), y, 0.045, 0.920, 0.045, 0.920), standLine(abs(p), y, 0.045, 0.920, 0.045, 0.920)) ? 1.0 : 0.0) + 0.9 * (0.008 >= abs(y - 0.960) ? 1.0 : 0.0) * (0.140 >= abs(p) ? 1.0 : 0.0) + 1.0 * (0.008 >= abs(standLine(abs(p), y, 0.105, 0.640, 0.105, 0.640) - 0.066) ? 1.0 : 0.0) + 0.8 * (0.007 >= abs(standLine(abs(p), y, 0.105, 0.640, 0.105, 0.640) - 0.030) ? 1.0 : 0.0) + 0.9 * (0.009 >= abs(standLine(p, y, 0.270, 0.360, 0.270, 0.360) - 0.110) ? 1.0 : 0.0) + 1.1 * (0.034 >= standLine(p, y, 0.270, 0.360, 0.270, 0.360) ? 1.0 : 0.0) + 0.7 * (0.150 >= abs(sin(26.0 * p / (1.0 + 1.2 * max(0.560 - y, 0.0)))) ? 1.0 : 0.0) * (0.420 >= y ? 1.0 : 0.0) * (-0.012 >= q ? 1.0 : 0.0) + 1.2 * (0.026 >= min(min(standLine(p, y, -0.280, 1.060, -0.280, 1.060), standLine(p, y, -0.440, 1.160, -0.440, 1.160)), standLine(p, y, 0.300, 0.960, 0.300, 0.960)) ? 1.0 : 0.0) + 1.0 * (0.007 >= min(min(standLine(p, y, -0.258, 1.060, -0.258, 1.180), standLine(p, y, -0.418, 1.160, -0.418, 1.270)), standLine(p, y, 0.322, 0.960, 0.322, 1.080)) ? 1.0 : 0.0);
        }
        else if (kind < 207.5)
        {
            // A centaur, with his bow pulled right back
            float p = b < 0.5 ? x : -x;
            float q = min(standLine(p, y, -0.360, 0.500, 0.060, 0.500) - 0.115, standLine(p, y, 0.060, 0.520, 0.100, 0.780) - 0.078);
            q = min(q, min(min(standLine(p, y, -0.420, 0.470, -0.380, 0.260), standLine(p, y, -0.380, 0.260, -0.440, 0.020)), min(standLine(p, y, -0.330, 0.440, -0.260, 0.240), standLine(p, y, -0.260, 0.240, -0.300, 0.020))) - 0.034);
            q = min(q, min(min(standLine(p, y, 0.080, 0.440, 0.260, 0.370), standLine(p, y, 0.260, 0.370, 0.200, 0.180)), min(standLine(p, y, 0.030, 0.420, 0.050, 0.220), standLine(p, y, 0.050, 0.220, 0.030, 0.020))) - 0.031);
            q = min(q, min(standLine(p, y, -0.450, 0.560, -0.600, 0.520), standLine(p, y, -0.600, 0.520, -0.640, 0.260)) - 0.034);
            float v = min(standOval(p - 0.120, y - 0.985, 0.068, 0.076), standLine(p, y, 0.110, 0.800, 0.115, 0.920) - 0.034);
            v = min(v, min(standLine(p, y, 0.060, 1.040, -0.030, 0.960), standLine(p, y, -0.030, 0.960, -0.050, 0.840)) - 0.030);
            v = min(v, min(standLine(p, y, 0.130, 0.840, 0.480, 0.900) - 0.027, min(standLine(p, y, 0.070, 0.840, -0.130, 0.900), standLine(p, y, -0.130, 0.900, 0.060, 0.905)) - 0.026));
            float t = max(abs(standOval(p - 0.330, y - 0.900, 0.190, 0.370)) - 0.014, 0.360 - p);
            t = min(t, min(standLine(p, y, 0.365, 1.262, 0.050, 0.905), standLine(p, y, 0.365, 0.538, 0.050, 0.905)) - 0.005);
            t = min(t, standLine(p, y, 0.040, 0.905, 0.640, 0.905) - 0.009);
            t = min(t, max(0.630 - p, abs(y - 0.905) - 0.034 + 0.500 * (p - 0.630)));
            d = min(min(q, v), t);
            lamp = 1.2 * (0.006 >= standLine(p, y, 0.040, 0.905, 0.640, 0.905) ? 1.0 : 0.0) + 1.3 * (0.0 >= max(0.632 - p, abs(y - 0.905) - 0.028 + 0.500 * (p - 0.632)) ? 1.0 : 0.0) + 0.9 * (0.006 >= abs(standOval(p - 0.330, y - 0.900, 0.190, 0.370)) ? 1.0 : 0.0) * (p >= 0.366 ? 1.0 : 0.0) + 1.1 * (0.011 >= standLine(p, y, 0.150, 1.000, 0.150, 1.000) ? 1.0 : 0.0) + 0.8 * (0.012 >= abs(y - 0.610 - 0.300 * p) ? 1.0 : 0.0) * (0.075 >= abs(p - 0.070) ? 1.0 : 0.0) + 1.0 * (0.018 >= min(min(standLine(p, y, -0.300, 0.540, -0.300, 0.540), standLine(p, y, -0.200, 0.500, -0.200, 0.500)), min(standLine(p, y, -0.380, 0.480, -0.380, 0.480), min(standLine(p, y, -0.120, 0.550, -0.120, 0.550), standLine(p, y, -0.280, 0.450, -0.280, 0.450)))) ? 1.0 : 0.0);
        }
        return float3(d, lamp, 0.0);
    }

    float3 standPart13(float kind, float x, float y, float a, float b)
    {
        float s = abs(x);
        float d = 9.0;
        float lamp = 0.0;
        if (kind < 208.5)
        {
            // A lobster, standing up, with something to say about the menu
            float p = b < 0.5 ? x : -x;
            s = abs(p);
            float q = min(standOval(p, y - 0.720, 0.140, 0.230), max(abs(p) - 0.120 + 0.110 * max(0.560 - y, 0.0) - 0.014 * abs(sin(30.0 * y)), abs(y - 0.360) - 0.220));
            q = min(q, min(standOval(p, y - 0.090, 0.060, 0.090), min(standLine(s, y, 0.040, 0.150, 0.130, 0.060), standLine(s, y, 0.050, 0.150, 0.210, 0.110)) - 0.038));
            float v = min(standLine(s, y, 0.110, 0.800, 0.300, 0.720), standLine(s, y, 0.300, 0.720, 0.380, 0.860)) - 0.028;
            v = min(v, max(standOval(s - 0.420, y - 1.020, 0.130, 0.190), 0.020 + 0.300 * (y - 1.000) - abs(s - 0.420 - 0.250 * (y - 1.000)) - 3.0 * max(1.030 - y, 0.0)));
            v = min(v, min(min(standLine(s, y, 0.110, 0.680, 0.300, 0.600), standLine(s, y, 0.300, 0.600, 0.360, 0.460)), min(standLine(s, y, 0.110, 0.620, 0.270, 0.500), standLine(s, y, 0.270, 0.500, 0.310, 0.340))) - 0.014);
            v = min(v, standLine(s, y, 0.090, 0.560, 0.210, 0.400) - 0.013);
            float t = min(min(standLine(s, y, 0.050, 0.920, 0.110, 1.120), standLine(s, y, 0.110, 1.120, 0.250, 1.280)) - 0.009, standLine(s, y, 0.050, 0.900, 0.070, 0.985) - 0.012);
            t = min(t, standLine(s, y, 0.072, 1.000, 0.072, 1.000) - 0.028);
            d = min(min(q, v), t);
            lamp = 1.3 * (0.018 >= standLine(s, y, 0.072, 1.000, 0.072, 1.000) ? 1.0 : 0.0) + 0.9 * (0.240 >= abs(sin(30.0 * y)) ? 1.0 : 0.0) * (-0.016 >= q ? 1.0 : 0.0) * (0.200 >= abs(y - 0.350) ? 1.0 : 0.0) + 0.8 * (0.007 >= abs(standOval(p, y - 0.720, 0.095, 0.175)) ? 1.0 : 0.0) + 0.9 * (0.0 >= max(standOval(s - 0.420, y - 1.020, 0.085, 0.135), 0.060 + 0.300 * (y - 1.000) - abs(s - 0.420 - 0.250 * (y - 1.000)) - 3.0 * max(1.030 - y, 0.0)) ? 1.0 : 0.0) + 1.1 * (0.0 >= max(s - 0.050, abs(y - 0.830) - 0.026 * s / 0.050) ? 1.0 : 0.0);
        }
        else if (kind < 209.5)
        {
            // A sloth, half way along, since Thursday
            float p = b < 0.5 ? x : -x;
            float q = min(standLine(p, y, -0.760, 1.020, 0.760, 1.100) - 0.040, min(standLine(p, y, 0.420, 1.080, 0.600, 1.260), standLine(p, y, -0.560, 1.030, -0.660, 1.200)) - 0.022);
            q = min(q, min(min(standOval(p - 0.640, y - 1.270, 0.100, 0.046), standOval(p + 0.700, y - 1.220, 0.090, 0.046)), min(standOval(p - 0.560, y - 0.980, 0.044, 0.090), standOval(p + 0.460, y - 0.930, 0.040, 0.090))));
            float v = min(standOval(p, y - 0.560 - 0.300 * p * p, 0.360, 0.190), standOval(p - 0.370, y - 0.640, 0.140, 0.130));
            v = min(v, min(min(standLine(p, y, 0.220, 0.600, 0.260, 0.840), standLine(p, y, 0.260, 0.840, 0.200, 1.080)), min(standLine(p, y, 0.130, 0.560, 0.080, 0.820), standLine(p, y, 0.080, 0.820, 0.060, 1.070))) - 0.044);
            v = min(v, min(min(standLine(p, y, -0.240, 0.560, -0.330, 0.800), standLine(p, y, -0.330, 0.800, -0.260, 1.050)), min(standLine(p, y, -0.160, 0.540, -0.170, 0.800), standLine(p, y, -0.170, 0.800, -0.110, 1.060))) - 0.044);
            float t = min(min(standLine(p, y, 0.200, 1.120, 0.200, 1.120), standLine(p, y, 0.060, 1.110, 0.060, 1.110)), min(standLine(p, y, -0.260, 1.090, -0.260, 1.090), standLine(p, y, -0.110, 1.100, -0.110, 1.100))) - 0.046;
            d = min(min(q, v), t);
            a = abs(sin(26.0 * p + 9.0 * y));
            lamp = 1.1 * (0.007 >= abs(standOval(p - 0.390, y - 0.640, 0.100, 0.090)) ? 1.0 : 0.0) + 1.0 * (0.013 >= min(standLine(p, y, 0.350, 0.655, 0.350, 0.655), standLine(p, y, 0.430, 0.655, 0.430, 0.655)) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(abs(y - 0.590 - 3.0 * (p - 0.390) * (p - 0.390)) - 0.007, abs(p - 0.390) - 0.050) ? 1.0 : 0.0) + 0.7 * (0.160 >= a ? 1.0 : 0.0) * (0.030 >= abs(standOval(p, y - 0.560 - 0.300 * p * p, 0.360, 0.190) + 0.060) ? 1.0 : 0.0) * (0.200 >= p ? 1.0 : 0.0) + 1.0 * (0.400 >= abs(sin(90.0 * p)) ? 1.0 : 0.0) * (-0.012 >= t ? 1.0 : 0.0) * (y >= 1.085 ? 1.0 : 0.0) + 0.8 * (0.005 >= min(abs(standOval(p - 0.560, y - 0.980, 0.024, 0.066)), abs(standOval(p + 0.460, y - 0.930, 0.022, 0.066))) ? 1.0 : 0.0);
        }
        else if (kind < 210.5)
        {
            // Somebody who has just invented the wheel, and somebody who asked what it is for
            float p = b < 0.5 ? x : -x;
            float q = abs(standLine(p, y, 0.240, 0.340, 0.240, 0.340) - 0.260) - 0.070;
            q = min(q, standLine(p, y, 0.240, 0.340, 0.240, 0.340) - 0.070);
            q = min(q, min(standLine(p, y, 0.000, 0.340, 0.480, 0.340), standLine(p, y, 0.240, 0.100, 0.240, 0.580)) - 0.026);
            float v = min(standLine(p, y, -0.340, 0.660, -0.300, 0.400) - 0.092, standOval(p + 0.310, y - 0.850, 0.082, 0.088));
            v = min(v, min(standOval(p + 0.330, y - 0.900, 0.130, 0.090), standOval(p + 0.290, y - 0.780, 0.080, 0.066)));
            v = min(v, min(standLine(p, y, -0.310, 0.690, -0.120, 0.740), standLine(p, y, -0.120, 0.740, 0.060, 0.660)) - 0.034);
            v = min(v, min(standLine(p, y, -0.390, 0.690, -0.560, 0.780), standLine(p, y, -0.560, 0.780, -0.500, 0.980)) - 0.034);
            v = min(v, min(min(standLine(p, y, -0.330, 0.340, -0.240, 0.200), standLine(p, y, -0.240, 0.200, -0.270, 0.030)), min(standLine(p, y, -0.340, 0.340, -0.420, 0.180), standLine(p, y, -0.420, 0.180, -0.460, 0.030))) - 0.044);
            v = min(v, max(max(abs(p + 0.310) - 0.120 - 0.240 * max(0.460 - y, 0.0), abs(y - 0.360) - 0.120), 0.262 + 0.034 * abs(sin(24.0 * p)) - y));
            float t = min(standLine(p, y, -0.500, 0.960, -0.600, 1.220) - 0.030 - 0.180 * max(y - 1.060, 0.0), min(standLine(p, y, 0.560, 0.000, 0.560, 0.130), 1.0) - 0.030);
            t = min(t, min(standOval(p - 0.620, y - 0.160, 0.110, 0.150), standOval(p - 0.600, y - 0.360, 0.068, 0.074)));
            d = min(min(q, v), t);
            lamp = 0.9 * (0.008 >= abs(standLine(p, y, 0.240, 0.340, 0.240, 0.340) - 0.260) ? 1.0 : 0.0) + 1.2 * (0.026 >= standLine(p, y, 0.240, 0.340, 0.240, 0.340) ? 1.0 : 0.0) + 1.1 * (0.012 >= standLine(p, y, -0.275, 0.870, -0.275, 0.870) ? 1.0 : 0.0) + 0.9 * (0.016 >= min(min(standLine(p, y, -0.330, 0.560, -0.330, 0.560), standLine(p, y, -0.280, 0.480, -0.280, 0.480)), min(standLine(p, y, -0.370, 0.440, -0.370, 0.440), min(standLine(p, y, -0.300, 0.380, -0.300, 0.380), standLine(p, y, -0.350, 0.640, -0.350, 0.640)))) ? 1.0 : 0.0) + 1.1 * (0.011 >= min(standLine(p, y, 0.575, 0.375, 0.575, 0.375), standLine(p, y, 0.620, 0.375, 0.620, 0.375)) ? 1.0 : 0.0) + 0.8 * (0.008 >= min(min(abs(standLine(p, y, 0.240, 0.700, 0.240, 0.700) - 0.0), standLine(p, y, 0.160, 0.740, 0.130, 0.820)), min(standLine(p, y, 0.240, 0.750, 0.240, 0.850), standLine(p, y, 0.320, 0.740, 0.350, 0.820))) ? 1.0 : 0.0);
        }
        else if (kind < 211.5)
        {
            // A stork with a delivery, looking for the number
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.080, y - 0.800, 0.260, 0.110), standLine(p, y, 0.120, 0.840, 0.300, 0.960) - 0.045);
            q = min(q, min(standOval(p - 0.330, y - 0.985, 0.064, 0.058), max(standLine(p, y, 0.360, 0.990, 0.640, 0.930) - 0.024 + 0.040 * (p - 0.360), 0.0 - 1.0)));
            q = min(q, min(standLine(p, y, -0.300, 0.780, -0.680, 0.640), standLine(p, y, -0.300, 0.760, -0.640, 0.590)) - 0.013);
            float v = max(max(standOval(p + 0.180, y - 1.030, 0.200, 0.300), 0.800 - y), 0.022 * abs(sin(34.0 * (p + 0.3 * y))) + p - 0.040 - 0.100 * (y - 0.800));
            v = min(v, max(standOval(p + 0.020, y - 1.000, 0.110, 0.260), 0.820 - y));
            float t = min(standLine(p, y, 0.600, 0.930, 0.560, 0.640), min(standLine(p, y, 0.610, 0.930, 0.660, 0.640), standLine(p, y, 0.600, 0.930, 0.620, 0.860))) - 0.010;
            t = min(t, max(standOval(p - 0.610, y - 0.560, 0.130, 0.140), y - 0.640));
            t = min(t, min(standOval(p - 0.610, y - 0.660, 0.058, 0.056), standLine(p, y, 0.560, 0.640, 0.500, 0.730) - 0.016));
            d = min(min(q, v), t);
            b = min(max(abs(p + 0.400) - 0.160, abs(y - 0.130) - 0.130), max(max(abs(p + 0.400) - 0.210, 0.250 - y), y - 0.420 + 0.800 * abs(p + 0.400)));
            b = min(b, min(max(abs(p - 0.080) - 0.130, abs(y - 0.180) - 0.180), max(max(abs(p - 0.080) - 0.170, 0.350 - y), y - 0.500 + 0.900 * abs(p - 0.080))));
            b = min(b, max(abs(p + 0.300) - 0.030, abs(y - 0.380) - 0.080));
            d = min(d, b);
            lamp = 1.2 * (0.012 >= standLine(p, y, 0.350, 0.995, 0.350, 0.995) ? 1.0 : 0.0) + 1.0 * (0.007 >= standLine(p, y, 0.380, 0.984, 0.620, 0.932) ? 1.0 : 0.0) + 0.8 * (0.200 >= abs(sin(30.0 * (p + 0.3 * y))) ? 1.0 : 0.0) * (-0.016 >= v ? 1.0 : 0.0) * (y >= 0.900 ? 1.0 : 0.0) + 1.1 * (0.009 >= min(standLine(p, y, 0.592, 0.670, 0.592, 0.670), standLine(p, y, 0.630, 0.670, 0.630, 0.670)) ? 1.0 : 0.0) + 0.9 * (0.006 >= abs(abs(p - 0.610) - 0.050 - 0.200 * (y - 0.560)) ? 1.0 : 0.0) * (-0.010 >= t ? 1.0 : 0.0) * (0.610 >= y ? 1.0 : 0.0) + 1.2 * (0.0 >= min(max(abs(abs(p + 0.400) - 0.080) - 0.032, abs(y - 0.150) - 0.040), max(abs(abs(p - 0.080) - 0.056) - 0.026, abs(y - 0.250) - 0.040)) ? 1.0 : 0.0) + 0.9 * (0.0 >= max(abs(p - 0.080) - 0.026, abs(y - 0.060) - 0.060) ? 1.0 : 0.0);
        }
        else if (kind < 212.5)
        {
            // A cook, with the pan on fire, who is very nearly calm
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p + 0.260) - 0.170 - 0.060 * (0.500 - y), abs(y - 0.480) - 0.230), min(standLine(abs(p + 0.260), y, 0.080, 0.260, 0.090, 0.040) - 0.062, standOval(abs(p + 0.260) - 0.110, y - 0.030, 0.090, 0.034)));
            q = min(q, standLine(p, y, -0.330, 0.700, -0.190, 0.700) - 0.066);
            float v = min(standOval(p + 0.250, y - 0.850, 0.090, 0.098), min(max(abs(p + 0.250) - 0.090, abs(y - 0.970) - 0.060), min(standOval(p + 0.330, y - 1.080, 0.090, 0.080), min(standOval(p + 0.170, y - 1.080, 0.090, 0.080), standOval(p + 0.250, y - 1.130, 0.100, 0.090)))));
            v = min(v, min(standLine(p, y, -0.150, 0.690, 0.010, 0.560), standLine(p, y, 0.010, 0.560, 0.170, 0.640)) - 0.040);
            v = min(v, min(standLine(p, y, -0.370, 0.690, -0.500, 0.540), standLine(p, y, -0.500, 0.540, -0.400, 0.440)) - 0.040);
            float t = min(standLine(p, y, 0.140, 0.630, 0.330, 0.650) - 0.015, max(standOval(p - 0.500, y - 0.690, 0.190, 0.095), y - 0.690));
            t = min(t, max(abs(y - 0.692) - 0.012, abs(p - 0.500) - 0.200));
            d = min(min(q, v), t);
            a = p - 0.500 + 0.030 * sin(14.0 * y);
            b = max(max(abs(a) - 0.170 * (1.0 - (y - 0.700) / 0.480) - 0.024 * abs(sin(11.0 * y)), 0.705 - y), y - 1.180);
            d = min(d, max(b, 0.0 - b - 0.030));
            d = min(d, min(max(abs(p - 0.500) - 0.180, abs(y - 0.200) - 0.200), max(abs(p - 0.500) - 0.210, abs(y - 0.405) - 0.018)));
            lamp = 1.5 * (0.0 >= max(max(abs(a) - 0.100 * (1.0 - (y - 0.700) / 0.340), 0.715 - y), y - 1.040) ? 1.0 : 0.0) + 1.1 * (0.010 >= abs(b) ? 1.0 : 0.0) + 1.0 * (0.012 >= min(standLine(p, y, -0.210, 0.870, -0.210, 0.870), standLine(p, y, -0.280, 0.870, -0.280, 0.870)) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(abs(y - 0.815 - 0.010 * abs(sin(50.0 * p))) - 0.011, abs(p + 0.240) - 0.056) ? 1.0 : 0.0) + 0.9 * (0.013 >= min(min(standLine(abs(p + 0.260), y, 0.050, 0.620, 0.050, 0.620), standLine(abs(p + 0.260), y, 0.050, 0.520, 0.050, 0.520)), standLine(abs(p + 0.260), y, 0.050, 0.420, 0.050, 0.420)) ? 1.0 : 0.0) + 0.8 * (0.007 >= abs(max(abs(p - 0.500) - 0.120, abs(y - 0.180) - 0.110)) ? 1.0 : 0.0) + 0.9 * (0.014 >= min(standLine(p, y, 0.420, 0.350, 0.420, 0.350), min(standLine(p, y, 0.500, 0.350, 0.500, 0.350), standLine(p, y, 0.580, 0.350, 0.580, 0.350))) ? 1.0 : 0.0);
        }
        else if (kind < 213.5)
        {
            // Somebody on stilts, stepping over everybody else
            float p = b < 0.5 ? x : -x;
            float q = min(min(standLine(p, y, -0.060, 0.780, -0.300, 0.040), standLine(p, y, 0.040, 0.780, 0.180, 0.460)), standLine(p, y, 0.180, 0.460, 0.420, 0.120)) - 0.050;
            q = min(q, min(standOval(p + 0.330, y - 0.024, 0.090, 0.034), standOval(p - 0.470, y - 0.105, 0.085, 0.034)));
            float v = min(max(abs(p + 0.010) - 0.092, abs(y - 0.870) - 0.110), standOval(p - 0.005, y - 1.055, 0.062, 0.068));
            v = min(v, min(max(abs(p - 0.005) - 0.110, abs(y - 1.108) - 0.013), max(abs(p - 0.005) - 0.062, abs(y - 1.180) - 0.075)));
            v = min(v, min(standLine(p, y, 0.070, 0.940, 0.260, 0.900), standLine(p, y, 0.260, 0.900, 0.380, 1.040)) - 0.028);
            v = min(v, min(standLine(p, y, -0.090, 0.940, -0.280, 0.960), standLine(p, y, -0.280, 0.960, -0.400, 0.840)) - 0.028);
            v = min(v, min(max(0.0 - 0.080 - p, 1.0), 9.0) + 9.0);
            float t = min(standLine(p, y, 0.400, 1.140, 0.400, 1.140), min(standLine(p, y, 0.480, 1.230, 0.480, 1.230), standLine(p, y, 0.330, 1.250, 0.330, 1.250))) - 0.050;
            t = min(t, min(min(standLine(p, y, 0.390, 1.050, 0.400, 1.100), standLine(p, y, 0.390, 1.050, 0.470, 1.190)), standLine(p, y, 0.390, 1.050, 0.340, 1.200)) - 0.006);
            a = min(min(standOval(p, y - 0.300, 0.036, 0.040), max(abs(p) - 0.040, abs(y - 0.170) - 0.095)), min(standOval(p - 0.140, y - 0.250, 0.034, 0.038), max(abs(p - 0.140) - 0.038, abs(y - 0.120) - 0.095)));
            a = min(a, min(standOval(p + 0.560, y - 0.290, 0.036, 0.040), max(abs(p + 0.560) - 0.040, abs(y - 0.160) - 0.095)));
            a = min(a, min(standLine(abs(p), y, 0.020, 0.090, 0.026, 0.010), min(standLine(abs(p - 0.140), y, 0.020, 0.050, 0.024, 0.010), standLine(abs(p + 0.560), y, 0.020, 0.080, 0.026, 0.010))) - 0.014);
            a = min(a, min(standLine(p, y, 0.030, 0.240, 0.080, 0.340), standLine(p, y, -0.530, 0.230, -0.470, 0.330)) - 0.014);
            d = min(min(q, v), min(t, a));
            lamp = 0.9 * (0.320 >= abs(sin(26.0 * y)) ? 1.0 : 0.0) * (-0.010 >= q ? 1.0 : 0.0) * (y >= 0.080 ? 1.0 : 0.0) + 1.0 * (0.013 >= min(standLine(p, y, -0.010, 0.930, -0.010, 0.930), min(standLine(p, y, -0.010, 0.870, -0.010, 0.870), standLine(p, y, -0.010, 0.810, -0.010, 0.810))) ? 1.0 : 0.0) + 1.0 * (0.012 >= abs(y - 1.140) ? 1.0 : 0.0) * (0.056 >= abs(p - 0.005) ? 1.0 : 0.0) + 1.1 * (0.010 >= standLine(p, y, 0.030, 1.060, 0.030, 1.060) ? 1.0 : 0.0) + 1.2 * (0.006 >= abs(t + 0.014) ? 1.0 : 0.0) + 0.9 * (0.014 >= min(min(standLine(p, y, 0.000, 0.300, 0.000, 0.300), standLine(p, y, 0.140, 0.250, 0.140, 0.250)), standLine(p, y, -0.560, 0.290, -0.560, 0.290)) ? 1.0 : 0.0);
        }
        else if (kind < 214.5)
        {
            // A conductor, in tails, asking the brass for less
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p) - 0.120 - 0.050 * max(0.640 - y, 0.0), abs(y - 0.640) - 0.200), standOval(p, y - 0.965, 0.074, 0.084));
            q = min(q, min(standLine(abs(p), y, 0.060, 0.460, 0.080, 0.180) - 0.050, standOval(abs(p) - 0.100, y - 0.160, 0.076, 0.030)));
            q = min(q, min(max(abs(p) - 0.030, abs(y - 0.870) - 0.050), standOval(p + 0.030, y - 1.030, 0.110, 0.060)));
            q = min(q, max(max(abs(p) - 0.150, y - 0.520), 0.230 + 1.6 * abs(abs(p) - 0.110) - y));
            float v = min(standLine(p, y, 0.110, 0.800, 0.330, 0.720), standLine(p, y, 0.330, 0.720, 0.420, 0.980)) - 0.036;
            v = min(v, min(standLine(p, y, -0.110, 0.800, -0.330, 0.800), standLine(p, y, -0.330, 0.800, -0.440, 0.640)) - 0.036);
            v = min(v, min(standLine(p, y, 0.425, 1.005, 0.425, 1.005) - 0.040, standOval(p + 0.460, y - 0.610, 0.060, 0.034)));
            float t = min(max(abs(p) - 0.260, abs(y - 0.065) - 0.065), standLine(p, y, 0.430, 1.010, 0.290, 1.230) - 0.011);
            t = min(t, min(standLine(p, y, -0.560, 0.000, -0.560, 0.440) - 0.012, max(abs(y - 0.500 - 0.250 * (p + 0.560)) - 0.060, abs(p + 0.560) - 0.120)));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.008 >= standLine(p, y, 0.430, 1.010, 0.290, 1.230) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(abs(p) - 0.060 * (y - 0.600) / 0.220, abs(y - 0.710) - 0.110) ? 1.0 : 0.0) + 1.1 * (0.0 >= max(abs(p) - 0.050, abs(y - 0.836) - 0.024 * abs(p) / 0.050) ? 1.0 : 0.0) + 1.0 * (0.011 >= standLine(abs(p), y, 0.030, 0.975, 0.030, 0.975) ? 1.0 : 0.0) + 0.9 * (0.007 >= abs(abs(y - 0.500 - 0.250 * (p + 0.560)) - 0.024) ? 1.0 : 0.0) * (0.095 >= abs(p + 0.560) ? 1.0 : 0.0) + 0.9 * (0.008 >= abs(y - 0.100) ? 1.0 : 0.0) * (0.240 >= abs(p) ? 1.0 : 0.0) + 1.2 * (0.024 >= min(min(standLine(p, y, 0.560, 0.760, 0.560, 0.760), standLine(p, y, 0.640, 0.920, 0.640, 0.920)), min(standLine(p, y, -0.600, 0.860, -0.600, 0.860), standLine(p, y, -0.500, 1.020, -0.500, 1.020))) ? 1.0 : 0.0) + 1.0 * (0.007 >= min(min(standLine(p, y, 0.580, 0.760, 0.580, 0.870), standLine(p, y, 0.660, 0.920, 0.660, 1.030)), min(standLine(p, y, -0.580, 0.860, -0.580, 0.970), standLine(p, y, -0.480, 1.020, -0.480, 1.130))) ? 1.0 : 0.0);
        }
        else if (kind < 215.5)
        {
            // A painter, with a thumb up, and what the painting has come out like
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p + 0.280) - 0.140 - 0.080 * max(0.560 - y, 0.0), abs(y - 0.470) - 0.270), standOval(p + 0.270, y - 0.850, 0.080, 0.090));
            q = min(q, min(standOval(p + 0.290, y - 0.950, 0.150, 0.054), standLine(p, y, -0.280, 1.006, -0.280, 1.006) - 0.016));
            q = min(q, min(standLine(abs(p + 0.280), y, 0.080, 0.230, 0.090, 0.040) - 0.050, standOval(abs(p + 0.280) - 0.105, y - 0.028, 0.080, 0.030)));
            float v = min(standLine(p, y, -0.180, 0.690, 0.000, 0.600), standLine(p, y, 0.000, 0.600, 0.130, 0.730)) - 0.034;
            v = min(v, min(standLine(p, y, 0.130, 0.730, 0.210, 0.810) - 0.012, min(standLine(p, y, -0.380, 0.690, -0.560, 0.600), standLine(p, y, -0.560, 0.600, -0.500, 0.480)) - 0.034));
            v = min(v, standOval(p + 0.500, y - 0.460, 0.130, 0.076));
            float t = max(abs(p - 0.450) - 0.230, abs(y - 0.780) - 0.250);
            t = min(t, min(min(standLine(p, y, 0.330, 0.560, 0.240, 0.000), standLine(p, y, 0.570, 0.560, 0.660, 0.000)), min(standLine(p, y, 0.450, 1.140, 0.450, 1.000), standLine(p, y, 0.200, 0.510, 0.700, 0.510))) - 0.018);
            d = min(min(q, v), t);
            a = abs(max(abs(p - 0.450) - 0.190, abs(y - 0.780) - 0.210));
            lamp = 0.9 * (0.008 >= a ? 1.0 : 0.0) + 1.2 * (0.009 >= abs(standOval(p - 0.450, y - 0.800, 0.090, 0.110)) ? 1.0 : 0.0) + 1.2 * (0.015 >= min(standLine(p, y, 0.420, 0.850, 0.420, 0.850), standLine(p, y, 0.500, 0.780, 0.500, 0.780)) ? 1.0 : 0.0) + 1.0 * (0.008 >= standLine(p, y, 0.450, 0.830, 0.480, 0.750) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(abs(y - 0.735 + 0.300 * (p - 0.450)) - 0.008, abs(p - 0.440) - 0.036) ? 1.0 : 0.0) + 1.0 * (0.007 >= standLine(p, y, 0.330, 0.620, 0.570, 0.620) ? 1.0 : 0.0) + 1.2 * (0.015 >= min(min(standLine(p, y, -0.570, 0.480, -0.570, 0.480), standLine(p, y, -0.500, 0.500, -0.500, 0.500)), min(standLine(p, y, -0.430, 0.480, -0.430, 0.480), standLine(p, y, -0.530, 0.430, -0.530, 0.430))) ? 1.0 : 0.0) + 1.1 * (0.012 >= standLine(p, y, -0.235, 0.870, -0.235, 0.870) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(abs(y - 0.810 - 0.010 * abs(sin(50.0 * p))) - 0.010, abs(p + 0.225) - 0.040) ? 1.0 : 0.0) + 0.8 * (0.240 >= abs(sin(26.0 * y)) ? 1.0 : 0.0) * (-0.014 >= q ? 1.0 : 0.0) * (0.700 >= y ? 1.0 : 0.0) * (y >= 0.260 ? 1.0 : 0.0) + 1.3 * (0.014 >= standLine(p, y, 0.190, 0.790, 0.215, 0.815) ? 1.0 : 0.0);
        }
        else if (kind < 216.5)
        {
            // A triceratops, all frill
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.200, y - 0.500, 0.400, 0.250), standOval(p + 0.420, y - 0.440, 0.260, 0.200));
            q = min(q, max(abs(y - 0.420 + 0.550 * (p + 0.600) * (p + 0.600) - 0.300 * (p + 0.600)) - 0.110 * (p + 0.960) / 0.420, max(p + 0.440, 0.0 - 0.960 - p)));
            q = min(q, min(min(standLine(p, y, -0.480, 0.380, -0.440, 0.060), standLine(p, y, -0.320, 0.360, -0.290, 0.060)), min(standLine(p, y, 0.000, 0.360, 0.030, 0.060), standLine(p, y, 0.140, 0.380, 0.180, 0.060))) - 0.062);
            float v = standOval(p - 0.220, y - 0.720, 0.180, 0.270) - 0.012 * abs(sin(7.0 * atan2(y - 0.720, p - 0.220)));
            v = min(v, min(standOval(p - 0.360, y - 0.560, 0.200, 0.130), standLine(p, y, 0.440, 0.540, 0.620, 0.460) - 0.060 + 0.120 * max(p - 0.560, 0.0)));
            float t = min(max(standLine(p, y, 0.340, 0.660, 0.740, 0.940) - 0.040 + 0.076 * (p - 0.340), 0.330 - p), max(standLine(p, y, 0.290, 0.680, 0.600, 1.050) - 0.036 + 0.090 * (p - 0.290), 0.280 - p));
            t = min(t, max(standLine(p, y, 0.540, 0.570, 0.600, 0.690) - 0.030 + 0.200 * (y - 0.570), 0.550 - y));
            d = min(min(q, v), t);
            a = atan2(y - 0.720, p - 0.220);
            lamp = 1.0 * (0.008 >= abs(standOval(p - 0.220, y - 0.720, 0.135, 0.215)) ? 1.0 : 0.0) * (standOval(p - 0.360, y - 0.560, 0.200, 0.130) >= 0.0 ? 1.0 : 0.0) + 1.2 * (0.016 >= standLine(p, y, 0.420, 0.610, 0.420, 0.610) ? 1.0 : 0.0) + 1.0 * (0.007 >= standLine(p, y, 0.480, 0.470, 0.610, 0.440) ? 1.0 : 0.0) + 0.9 * (0.010 >= abs(standOval(p - 0.220, y - 0.720, 0.158, 0.243)) ? 1.0 : 0.0) * (abs(sin(8.0 * a)) >= 0.800 ? 1.0 : 0.0) * (y >= 0.700 ? 1.0 : 0.0) + 0.8 * (0.007 >= min(min(abs(standLine(p, y, -0.250, 0.600, -0.250, 0.600) - 0.050), abs(standLine(p, y, -0.060, 0.580, -0.060, 0.580) - 0.040)), min(abs(standLine(p, y, -0.420, 0.540, -0.420, 0.540) - 0.044), abs(standLine(p, y, -0.180, 0.440, -0.180, 0.440) - 0.036))) ? 1.0 : 0.0) + 1.0 * (0.012 >= min(min(standLine(abs(p + 0.440), y, 0.030, 0.018, 0.030, 0.018), standLine(abs(p + 0.290), y, 0.030, 0.018, 0.030, 0.018)), min(standLine(abs(p - 0.030), y, 0.030, 0.018, 0.030, 0.018), standLine(abs(p - 0.180), y, 0.030, 0.018, 0.030, 0.018))) ? 1.0 : 0.0);
        }
        else if (kind < 217.5)
        {
            // A jellyfish, going up very slowly
            float p = b < 0.5 ? x : -x;
            float q = max(standOval(p, y - 0.780, 0.340, 0.320), 0.720 - y + 0.030 * sin(26.0 * p));
            float v = 9.0;
            v = max(abs(abs(p) - 0.290 + 0.040 * sin(12.0 * y)) - 0.011, max(0.240 - y, y - 0.760));
            v = min(v, max(abs(abs(p) - 0.200 - 0.034 * sin(11.0 * y + 1.0)) - 0.011, max(0.100 - y, y - 0.760)));
            v = min(v, max(abs(p - 0.060 - 0.050 * sin(9.0 * y)) - 0.050 * (y - 0.140) / 0.500 - 0.010 * sin(40.0 * y), max(0.160 - y, y - 0.760)));
            v = min(v, max(abs(p + 0.080 - 0.040 * sin(9.0 * y + 2.0)) - 0.046 * (y - 0.040) / 0.600 - 0.010 * sin(42.0 * y), max(0.060 - y, y - 0.760)));
            float t = min(max(standOval(p - 0.560, y - 0.420, 0.100, 0.096), 0.400 - y), max(max(abs(abs(p - 0.560) - 0.050 + 0.014 * sin(24.0 * y)) - 0.007, 0.250 - y), y - 0.410));
            t = min(t, min(max(standOval(p + 0.560, y - 0.960, 0.080, 0.076), 0.940 - y), max(max(abs(abs(p + 0.560) - 0.040 + 0.012 * sin(26.0 * y)) - 0.006, 0.810 - y), y - 0.950)));
            d = min(min(q, v), t);
            a = abs(abs(p) / (0.340 * sqrt(max(1.0 - (y - 0.780) * (y - 0.780) / 0.1024, 0.010))) - 0.480);
            lamp = 1.0 * (0.022 >= a ? 1.0 : 0.0) * (-0.012 >= q ? 1.0 : 0.0) * (1.060 >= y ? 1.0 : 0.0) + 1.0 * (0.008 >= abs(p) ? 1.0 : 0.0) * (-0.020 >= q ? 1.0 : 0.0) + 1.1 * (0.008 >= abs(y - 0.750 - 0.030 * sin(26.0 * p)) ? 1.0 : 0.0) * (0.300 >= abs(p) ? 1.0 : 0.0) + 1.2 * (0.036 >= min(standLine(abs(p), y, 0.090, 0.870, 0.090, 0.870), standLine(abs(p), y, 0.090, 0.870, 0.090, 0.870)) ? 1.0 : 0.0) + 0.9 * (0.300 >= abs(sin(30.0 * y)) ? 1.0 : 0.0) * (0.0 >= max(abs(p - 0.060 - 0.050 * sin(9.0 * y)) - 0.014, max(0.180 - y, y - 0.700)) ? 1.0 : 0.0) + 0.9 * (0.300 >= abs(sin(30.0 * y + 1.0)) ? 1.0 : 0.0) * (0.0 >= max(abs(p + 0.080 - 0.040 * sin(9.0 * y + 2.0)) - 0.013, max(0.100 - y, y - 0.700)) ? 1.0 : 0.0) + 1.0 * (0.006 >= min(abs(standOval(p - 0.560, y - 0.420, 0.064, 0.062)) + 9.0 * (0.415 >= y ? 1.0 : 0.0), abs(standOval(p + 0.560, y - 0.960, 0.050, 0.048)) + 9.0 * (0.950 >= y ? 1.0 : 0.0)) ? 1.0 : 0.0);
        }
        else if (kind < 218.5)
        {
            // A raccoon in a dustbin, and what it would like to know is what you are doing there
            float p = b < 0.5 ? x : -x;
            float q = max(abs(p) - 0.230 - 0.060 * y / 0.480, abs(y - 0.240) - 0.240);
            q = min(q, min(max(abs(p) - 0.310, abs(y - 0.480) - 0.024), abs(standOval(abs(p) - 0.300, y - 0.300, 0.050, 0.070)) - 0.012));
            float v = min(standOval(p, y - 0.780, 0.210, 0.170), standOval(p, y - 0.560, 0.190, 0.140));
            v = min(v, min(standOval(abs(p) - 0.150, y - 0.930, 0.062, 0.074), standOval(p, y - 0.710, 0.086, 0.066)));
            v = min(v, standLine(abs(p), y, 0.150, 0.590, 0.230, 0.510) - 0.044);
            float t = max(standLine(p, y, 0.460, 0.060, 0.560, 0.700) - 0.080 + 0.080 * abs(2.0 * y - 0.700), 0.0 - 1.0);
            t = min(t, min(max(standOval(p + 0.560, y - 0.030, 0.280, 0.120), 0.028 - y), standOval(p + 0.560, y - 0.170, 0.040, 0.030)));
            t = min(t, min(standLine(p, y, 0.200, 0.540, 0.320, 0.640) - 0.013, min(max(standOval(p - 0.350, y - 0.670, 0.050, 0.034), 0.0 - 1.0), max(abs(p - 0.360 - 0.200 * (y - 0.700)) - 0.044, abs(y - 0.720) - 0.040))));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.024 >= standLine(abs(p), y, 0.082, 0.790, 0.082, 0.790) ? 1.0 : 0.0) + 1.0 * (0.008 >= abs(standOval(abs(p) - 0.092, y - 0.785, 0.084, 0.058)) ? 1.0 : 0.0) + 1.0 * (0.0 >= standOval(p, y - 0.730, 0.024, 0.018) ? 1.0 : 0.0) + 0.9 * (0.007 >= abs(standOval(abs(p) - 0.150, y - 0.935, 0.034, 0.042)) ? 1.0 : 0.0) + 0.9 * (0.150 >= abs(sin(26.0 * p / (1.0 + 0.260 * y / 0.480))) ? 1.0 : 0.0) * (0.0 >= max(abs(p) - 0.230, abs(y - 0.230) - 0.190) ? 1.0 : 0.0) + 1.0 * (0.009 >= abs(y - 0.480) ? 1.0 : 0.0) * (0.290 >= abs(p) ? 1.0 : 0.0) + 1.0 * (0.360 >= abs(sin(15.0 * y + 1.0)) ? 1.0 : 0.0) * (0.050 - 0.050 * abs(2.0 * y - 0.700) >= standLine(p, y, 0.460, 0.060, 0.560, 0.700) ? 1.0 : 0.0) + 0.9 * (0.006 >= abs(standOval(p + 0.560, y - 0.030, 0.220, 0.080)) ? 1.0 : 0.0) * (y >= 0.040 ? 1.0 : 0.0);
        }
        else if (kind < 219.5)
        {
            // A goose, and the postman it was waiting for
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.360, y - 0.330, 0.230, 0.150), standLine(p, y, -0.560, 0.360, -0.640, 0.440) - 0.040);
            q = min(q, min(standLine(p, y, -0.200, 0.380, -0.100, 0.540), standLine(p, y, -0.100, 0.540, 0.060, 0.600)) - 0.046);
            q = min(q, min(standOval(p - 0.090, y - 0.610, 0.066, 0.052), min(standLine(p, y, 0.130, 0.625, 0.210, 0.650), standLine(p, y, 0.130, 0.600, 0.200, 0.575)) - 0.013));
            q = min(q, min(min(standLine(p, y, -0.400, 0.210, -0.480, 0.030), standLine(p, y, -0.320, 0.210, -0.220, 0.050)), min(standLine(p, y, -0.480, 0.020, -0.400, 0.020), standLine(p, y, -0.220, 0.040, -0.150, 0.070))) - 0.017);
            q = min(q, max(standOval(p + 0.430, y - 0.590, 0.150, 0.250), 0.400 - y - 0.300 * (p + 0.430)));
            float v = min(standLine(p, y, 0.420, 0.440, 0.480, 0.680) - 0.080, standOval(p - 0.530, y - 0.845, 0.064, 0.072));
            v = min(v, min(max(abs(p - 0.535) - 0.070, abs(y - 0.910) - 0.034), max(abs(p - 0.580) - 0.080, abs(y - 0.884) - 0.011)));
            v = min(v, min(min(standLine(p, y, 0.420, 0.420, 0.560, 0.280), standLine(p, y, 0.560, 0.280, 0.560, 0.060)), min(standLine(p, y, 0.400, 0.420, 0.320, 0.240), standLine(p, y, 0.320, 0.240, 0.200, 0.260))) - 0.040);
            v = min(v, min(min(standLine(p, y, 0.500, 0.680, 0.640, 0.600), standLine(p, y, 0.640, 0.600, 0.740, 0.700)), min(standLine(p, y, 0.450, 0.680, 0.330, 0.760), standLine(p, y, 0.330, 0.760, 0.260, 0.880))) - 0.027);
            float t = min(max(abs(p - 0.360) - 0.080, abs(y - 0.460) - 0.060), standOval(p - 0.600, y - 0.040, 0.070, 0.028));
            t = min(t, min(max(abs(p - 0.300 - 0.4 * (y - 1.000)) - 0.050, abs(y - 1.000 + 0.3 * (p - 0.300)) - 0.034), max(abs(p - 0.080 + 0.4 * (y - 0.860)) - 0.050, abs(y - 0.860 - 0.4 * (p - 0.080)) - 0.034)));
            t = min(t, max(abs(p - 0.140 - 0.5 * (y - 1.120)) - 0.046, abs(y - 1.120 + 0.5 * (p - 0.140)) - 0.032));
            d = min(min(q, v), t);
            lamp = 1.2 * (0.012 >= standLine(p, y, 0.105, 0.622, 0.105, 0.622) ? 1.0 : 0.0) + 1.1 * (0.007 >= min(standLine(p, y, 0.150, 0.630, 0.205, 0.648), standLine(p, y, 0.150, 0.597, 0.195, 0.577)) ? 1.0 : 0.0) + 0.9 * (0.200 >= abs(sin(26.0 * (p + 0.4 * y))) ? 1.0 : 0.0) * (0.0 >= standOval(p + 0.430, y - 0.590, 0.115, 0.210) ? 1.0 : 0.0) * (y >= 0.480 ? 1.0 : 0.0) + 1.0 * (0.006 >= min(standLine(p, y, 0.260, 1.018, 0.300, 0.992), standLine(p, y, 0.340, 0.990, 0.300, 0.992)) ? 1.0 : 0.0) + 1.0 * (0.006 >= min(standLine(p, y, 0.040, 0.858, 0.080, 0.850), standLine(p, y, 0.120, 0.890, 0.080, 0.850)) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(abs(p - 0.360) - 0.056, abs(y - 0.480) - 0.008) ? 1.0 : 0.0) + 1.1 * (0.010 >= standLine(p, y, 0.565, 0.855, 0.565, 0.855) ? 1.0 : 0.0) + 1.0 * (0.007 >= abs(y - 0.890) ? 1.0 : 0.0) * (0.060 >= abs(p - 0.535) ? 1.0 : 0.0) + 1.0 * (0.006 >= min(min(standLine(p, y, 0.240, 0.720, 0.280, 0.750), standLine(p, y, 0.250, 0.610, 0.310, 0.610)), standLine(p, y, 0.240, 0.500, 0.270, 0.470)) ? 1.0 : 0.0);
        }
        else if (kind < 220.5)
        {
            // Two people and a cat with nothing on worth watching
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p + 0.160) - 0.460, abs(y - 0.250) - 0.130), max(abs(p + 0.160) - 0.420, abs(y - 0.460) - 0.150));
            q = min(q, min(standOval(abs(p + 0.160) - 0.470, y - 0.330, 0.090, 0.170), max(abs(abs(p + 0.160) - 0.400) - 0.022, abs(y - 0.060) - 0.060)));
            float v = min(max(standOval(p + 0.340, y - 0.560, 0.140, 0.180), 0.400 - y), standOval(p + 0.340, y - 0.790, 0.082, 0.092));
            v = min(v, min(max(standOval(p + 0.020, y - 0.540, 0.150, 0.170), 0.400 - y), standOval(p + 0.020, y - 0.770, 0.080, 0.088)));
            v = min(v, min(min(standLine(p, y, -0.300, 0.390, -0.240, 0.360), standLine(p, y, -0.240, 0.360, -0.240, 0.050)), min(standLine(p, y, 0.000, 0.390, 0.080, 0.360), standLine(p, y, 0.080, 0.360, 0.080, 0.050))) - 0.048);
            v = min(v, min(standOval(p + 0.340, y - 0.850, 0.096, 0.062), min(standOval(p + 0.020, y - 0.830, 0.100, 0.060), standOval(p - 0.090, y - 0.740, 0.040, 0.110))));
            float t = min(standOval(p + 0.180, y - 0.670, 0.070, 0.090), min(standOval(p + 0.180, y - 0.780, 0.052, 0.048), max(abs(abs(p + 0.180) - 0.032) - 0.018 + 0.450 * (y - 0.800), 0.790 - y)));
            t = min(t, min(max(abs(p - 0.560) - 0.160, abs(y - 0.480) - 0.130), min(standLine(p, y, 0.520, 0.620, 0.440, 0.800), standLine(p, y, 0.580, 0.620, 0.680, 0.780)) - 0.009));
            t = min(t, min(max(abs(p - 0.560) - 0.180, abs(y - 0.330) - 0.018), standLine(abs(p - 0.560), y, 0.130, 0.320, 0.150, 0.000) - 0.016));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.0 >= max(abs(p - 0.540) - 0.108, abs(y - 0.480) - 0.092) ? 1.0 : 0.0) + 1.0 * (0.014 >= min(standLine(p, y, 0.692, 0.530, 0.692, 0.530), standLine(p, y, 0.692, 0.480, 0.692, 0.480)) ? 1.0 : 0.0) + 1.0 * (0.011 >= min(min(standLine(p, y, -0.315, 0.800, -0.315, 0.800), standLine(p, y, -0.365, 0.800, -0.365, 0.800)), min(standLine(p, y, 0.045, 0.775, 0.045, 0.775), standLine(p, y, -0.005, 0.775, -0.005, 0.775))) ? 1.0 : 0.0) + 1.2 * (0.010 >= min(standLine(p, y, -0.198, 0.785, -0.198, 0.785), standLine(p, y, -0.162, 0.785, -0.162, 0.785)) ? 1.0 : 0.0) + 0.8 * (0.006 >= abs(abs(p + 0.160) - 0.150) ? 1.0 : 0.0) * (0.070 >= abs(y - 0.300) ? 1.0 : 0.0) + 0.8 * (0.007 >= abs(y - 0.375) ? 1.0 : 0.0) * (0.370 >= abs(p + 0.160) ? 1.0 : 0.0) + 0.9 * (0.220 >= abs(sin(24.0 * y)) ? 1.0 : 0.0) * (0.0 >= max(standOval(p + 0.340, y - 0.560, 0.100, 0.150), 0.430 - y) ? 1.0 : 0.0) + 0.9 * (0.017 >= min(standLine(p, y, 0.020, 0.560, 0.020, 0.560), min(standLine(p, y, -0.050, 0.500, -0.050, 0.500), standLine(p, y, 0.080, 0.480, 0.080, 0.480))) ? 1.0 : 0.0);
        }
        else if (kind < 221.5)
        {
            // Two on a rope, neither of them letting go
            float p = b < 0.5 ? x : -x;
            s = abs(p);
            float q = min(standLine(s, y, 0.500, 0.420, 0.620, 0.720) - 0.086, standOval(s - 0.660, y - 0.900, 0.072, 0.080));
            q = min(q, min(min(standLine(s, y, 0.500, 0.400, 0.360, 0.280), standLine(s, y, 0.360, 0.280, 0.330, 0.050)), min(standLine(s, y, 0.500, 0.400, 0.480, 0.220), standLine(s, y, 0.480, 0.220, 0.400, 0.040))) - 0.044);
            q = min(q, min(standOval(s - 0.300, y - 0.034, 0.066, 0.030), standOval(s - 0.370, y - 0.030, 0.066, 0.028)));
            float v = min(min(standLine(s, y, 0.600, 0.730, 0.440, 0.660), standLine(s, y, 0.440, 0.660, 0.320, 0.560)), min(standLine(s, y, 0.580, 0.690, 0.500, 0.560), standLine(s, y, 0.500, 0.560, 0.400, 0.550))) - 0.030;
            float t = min(max(abs(y - 0.560) - 0.013, s - 0.500), standLine(s, y, 0.500, 0.560, 0.700, 0.330) - 0.013);
            t = min(t, max(s - 0.050, abs(y - 0.480) - 0.090 + 1.200 * s));
            t = min(t, max(standOval(p, y - 0.020, 0.260, 0.050), 0.0 - y));
            b = min(max(p - 0.640 - 9.0 * max(0.940 - y, 0.0), max(0.560 - p, abs(y - 0.985) - 0.050)), max(max(abs(p + 0.660) - 0.090, 0.930 - y), y - 1.000 - 0.040 * abs(sin(34.0 * p))));
            b = min(b, max(max(abs(p - 0.660) - 0.090, 0.940 - y), y - 0.990));
            d = min(min(q, v), min(t, b));
            lamp = 1.0 * (0.500 >= abs(sin(50.0 * p)) ? 1.0 : 0.0) * (0.0 >= max(abs(y - 0.560) - 0.008, s - 0.300) ? 1.0 : 0.0) + 1.3 * (0.0 >= max(s - 0.040, abs(y - 0.480) - 0.066 + 1.200 * s) ? 1.0 : 0.0) + 1.1 * (0.012 >= standLine(s, y, 0.630, 0.915, 0.630, 0.915) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(abs(y - 0.862) - 0.009, abs(s - 0.620) - 0.026) ? 1.0 : 0.0) + 0.9 * (0.240 >= abs(sin(24.0 * (y - 0.4 * s))) ? 1.0 : 0.0) * (0.068 >= standLine(s, y, 0.500, 0.420, 0.620, 0.720) ? 1.0 : 0.0) * (0.0 >= p ? 1.0 : 0.0) + 0.9 * (0.200 >= abs(sin(26.0 * (s + 0.4 * y))) ? 1.0 : 0.0) * (0.068 >= standLine(s, y, 0.500, 0.420, 0.620, 0.720) ? 1.0 : 0.0) * (p >= 0.0 ? 1.0 : 0.0) + 1.0 * (0.007 >= min(standLine(s, y, 0.760, 0.960, 0.820, 1.010), standLine(s, y, 0.780, 0.900, 0.850, 0.910)) ? 1.0 : 0.0);
        }
        else if (kind < 222.5)
        {
            // A smith at the anvil, and the horse who is next
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p + 0.300 - 0.120 * (y - 0.500)) - 0.130, abs(y - 0.560) - 0.180), standOval(p + 0.250, y - 0.850, 0.080, 0.090));
            q = min(q, min(standLine(p, y, -0.370, 0.400, -0.420, 0.050), standLine(p, y, -0.280, 0.400, -0.220, 0.050)) - 0.056);
            q = min(q, min(standOval(p + 0.390, y - 0.030, 0.090, 0.034), standOval(p + 0.190, y - 0.030, 0.090, 0.034)));
            float v = min(min(standLine(p, y, -0.320, 0.700, -0.520, 0.860), standLine(p, y, -0.520, 0.860, -0.400, 1.050)), min(standLine(p, y, -0.200, 0.690, -0.080, 0.520), standLine(p, y, -0.080, 0.520, 0.060, 0.550))) - 0.044;
            v = min(v, min(standLine(p, y, -0.440, 1.010, -0.240, 1.150) - 0.015, standLine(p, y, -0.290, 1.200, -0.190, 1.060) - 0.048));
            float t = max(abs(p - 0.180) - 0.170 + 0.400 * max(0.460 - y, 0.0) * (y >= 0.300 ? 1.0 : 0.0), abs(y - 0.440) - 0.050);
            t = min(t, min(max(max(abs(y - 0.470) - 0.030 + 0.160 * (p - 0.340), 0.340 - p), p - 0.500), max(abs(p - 0.180) - 0.070 - 1.6 * max(0.240 - y, 0.0) * (y >= 0.180 ? 1.0 : 0.0), abs(y - 0.280) - 0.110)));
            t = min(t, max(abs(p - 0.180) - 0.140, abs(y - 0.100) - 0.100));
            t = min(t, standLine(p, y, 0.060, 0.540, 0.270, 0.512) - 0.018);
            b = min(standLine(p, y, 0.740, 0.700, 0.660, 0.930) - 0.090, min(standLine(p, y, 0.640, 0.970, 0.510, 0.840) - 0.062, max(abs(p - 0.690) - 0.022, abs(y - 1.050) - 0.050 + 0.9 * abs(p - 0.690))));
            b = min(b, min(max(abs(p - 0.740) - 0.060, 0.0 - 1.0) + 9.0 * max(y - 0.700, 0.0), standLine(p, y, 0.700, 0.400, 0.700, 0.030) - 0.044));
            d = min(min(q, v), min(t, b));
            lamp = 1.5 * (0.013 >= standLine(p, y, 0.150, 0.528, 0.270, 0.512) ? 1.0 : 0.0) + 1.2 * (0.008 >= min(min(standLine(p, y, 0.200, 0.590, 0.180, 0.680), standLine(p, y, 0.260, 0.580, 0.320, 0.660)), min(standLine(p, y, 0.130, 0.590, 0.070, 0.660), min(standLine(p, y, 0.310, 0.550, 0.400, 0.580), standLine(p, y, 0.230, 0.690, 0.240, 0.750)))) ? 1.0 : 0.0) + 1.0 * (0.012 >= standLine(p, y, -0.215, 0.865, -0.215, 0.865) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(abs(y - 0.800 - 0.014 * abs(sin(40.0 * p))) - 0.022, abs(p + 0.225) - 0.050) ? 1.0 : 0.0) + 0.9 * (0.007 >= abs(max(abs(p + 0.290) - 0.080, abs(y - 0.500) - 0.120)) ? 1.0 : 0.0) + 1.1 * (0.013 >= standLine(p, y, 0.625, 0.935, 0.625, 0.935) ? 1.0 : 0.0) + 0.9 * (0.110 >= abs(p - 0.180) ? 1.0 : 0.0) * (0.008 >= min(abs(y - 0.150), abs(y - 0.060)) ? 1.0 : 0.0) + 0.9 * (0.280 >= abs(sin(30.0 * (y - 0.6 * p))) ? 1.0 : 0.0) * (0.036 >= standLine(p, y, 0.800, 0.760, 0.740, 0.980) ? 1.0 : 0.0);
        }
        else if (kind < 223.5)
        {
            // A pterodactyl, passing over with something in its beak that is not a fish
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.020, y - 0.760, 0.150, 0.080), min(standLine(p, y, 0.110, 0.790, 0.250, 0.900) - 0.036, standOval(p - 0.290, y - 0.920, 0.070, 0.050)));
            q = min(q, max(max(standLine(p, y, 0.320, 0.925, 0.620, 0.850) - 0.034 + 0.070 * (p - 0.320), 0.0 - 1.0), 0.0 - max(0.007 - abs(y - 0.905 + 0.260 * (p - 0.320)), 0.400 - p)));
            q = min(q, max(standLine(p, y, 0.270, 0.950, 0.080, 1.060) - 0.040 + 0.130 * (0.270 - p), p - 0.290));
            q = min(q, min(standLine(p, y, -0.140, 0.740, -0.340, 0.640), standLine(p, y, -0.130, 0.720, -0.300, 0.580)) - 0.014);
            float v = max(max(y - 1.180 + 0.900 * abs(p + 0.420), 0.760 - y + 0.500 * abs(p + 0.020)), p - 0.090 - 0.300 * (y - 0.760));
            v = min(v, max(max(y - 0.800 - 0.500 * (0.100 - p), 0.800 + 0.750 * (p - 0.020) - y - 0.400), max(0.0 - p - 0.040, p - 0.340)) + 9.0);
            float t = min(standLine(p, y, 0.060, 0.790, -0.420, 1.190), standLine(p, y, -0.420, 1.190, -0.760, 0.900)) - 0.020;
            v = min(t, max(max(max(standLine(p, y, 0.060, 0.790, -0.420, 1.190) - 0.330, y - 0.790 + 0.833 * (p - 0.060)), y - 1.190 - 0.853 * (p + 0.420)), 0.700 - y + 0.070 * abs(sin(9.0 * p)) - 0.300 * (p + 0.100)));
            t = min(standLine(p, y, 0.560, 0.840, 0.560, 0.700) - 0.011, max(max(abs(p - 0.560) - 0.120, abs(y - 0.600) - 0.090), 0.0 - 1.0));
            t = min(t, min(abs(standOval(p - 0.560, y - 0.710, 0.040, 0.040)) - 0.010, max(abs(p - 0.560) - 0.030, abs(y - 0.690) - 0.012)));
            b = min(max(max(abs(p + 0.300) - 0.260 * (0.360 - y) / 0.300 - 0.050, 0.0 - y), y - 0.360), max(max(abs(p - 0.300) - 0.220 * (0.240 - y) / 0.200 - 0.040, 0.0 - y), y - 0.240));
            d = min(min(q, v), min(t, b));
            lamp = 1.2 * (0.013 >= standLine(p, y, 0.305, 0.935, 0.305, 0.935) ? 1.0 : 0.0) + 0.9 * (0.006 >= min(min(standLine(p, y, -0.420, 1.170, -0.330, 0.830), standLine(p, y, -0.420, 1.170, -0.180, 0.820)), standLine(p, y, -0.420, 1.170, -0.520, 0.850)) ? 1.0 : 0.0) + 1.0 * (0.007 >= abs(abs(p - 0.560) - 0.070) ? 1.0 : 0.0) * (0.080 >= abs(y - 0.600) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p - 0.560) - 0.022, abs(y - 0.600) - 0.018) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p + 0.300) - 0.050, abs(y - 0.350) - 0.012) ? 1.0 : 0.0) + 1.0 * (0.007 >= min(standLine(p, y, -0.300, 0.400, -0.270, 0.470), standLine(p, y, -0.340, 0.400, -0.390, 0.460)) ? 1.0 : 0.0) + 0.9 * (0.008 >= min(standLine(p, y, -0.280, 0.330, -0.230, 0.200), standLine(p, y, -0.230, 0.200, -0.250, 0.080)) ? 1.0 : 0.0);
        }
        return float3(d, lamp, 0.0);
    }

    float3 standPart14(float kind, float x, float y, float a, float b)
    {
        float s = abs(x);
        float d = 9.0;
        float lamp = 0.0;
        if (kind < 224.5)
        {
            // A golfer, in the sand, on the fourth attempt
            float p = b < 0.5 ? x : -x;
            float q = min(standLine(p, y, -0.140, 0.420, -0.060, 0.720) - 0.092, standOval(p - 0.010, y - 0.900, 0.074, 0.084));
            q = min(q, min(max(standOval(p - 0.010, y - 0.950, 0.096, 0.060), 0.945 - y), standOval(p - 0.090, y - 0.945, 0.070, 0.014)));
            q = min(q, min(min(standLine(p, y, -0.170, 0.400, -0.260, 0.230), standLine(p, y, -0.260, 0.230, -0.270, 0.080)), min(standLine(p, y, -0.110, 0.400, 0.020, 0.250), standLine(p, y, 0.020, 0.250, 0.010, 0.080))) - 0.050);
            q = min(q, min(standOval(p + 0.240, y - 0.060, 0.080, 0.032), standOval(p - 0.040, y - 0.060, 0.080, 0.032)));
            float v = min(standLine(p, y, -0.040, 0.700, -0.210, 0.860), standLine(p, y, -0.210, 0.860, -0.300, 1.020)) - 0.036;
            v = min(v, standLine(p, y, -0.090, 0.710, -0.290, 1.010) - 0.036);
            v = min(v, min(standLine(p, y, -0.300, 1.020, -0.020, 1.180) - 0.011, standLine(p, y, -0.010, 1.186, 0.040, 1.130) - 0.026));
            float t = max(standOval(p + 0.020, y - 0.200, 0.620, 0.240), y - 0.060 - 0.040 * abs(sin(4.0 * p)));
            t = min(t, min(standLine(p, y, 0.720, 0.000, 0.720, 0.820) - 0.011, max(max(1.000 * p + 0.000 * y - 0.720, 0.0 - 0.447 * p - 0.894 * y + 0.894), 0.0 - 0.447 * p + 0.894 * y - 0.411)));
            t = min(t, min(standLine(p, y, 0.340, 0.560, 0.340, 0.560) - 0.026, max(abs(p + 0.640) - 0.066 - 0.020 * y, abs(y - 0.230) - 0.230)));
            t = min(t, min(min(standLine(p, y, -0.660, 0.440, -0.700, 0.640), standLine(p, y, -0.630, 0.440, -0.620, 0.700)), min(standLine(p, y, -0.700, 0.650, -0.700, 0.650), standLine(p, y, -0.610, 0.710, -0.610, 0.710)) - 0.020) - 0.011);
            d = min(min(q, v), t);
            a = abs(sin(20.0 * (p + y)));
            lamp = 0.9 * (0.220 >= a ? 1.0 : 0.0) * (0.070 >= standLine(p, y, -0.140, 0.420, -0.060, 0.720) ? 1.0 : 0.0) + 0.9 * (0.160 >= abs(sin(20.0 * (p - y))) ? 1.0 : 0.0) * (0.070 >= standLine(p, y, -0.140, 0.420, -0.060, 0.720) ? 1.0 : 0.0) + 1.2 * (0.012 >= standLine(p, y, 0.045, 0.905, 0.045, 0.905) ? 1.0 : 0.0) + 1.4 * (0.018 >= standLine(p, y, 0.340, 0.560, 0.340, 0.560) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(abs(p - 0.045) - 0.030, abs(y - 0.862) - 0.008) ? 1.0 : 0.0) + 0.9 * (0.012 >= min(min(standLine(p, y, 0.180, 0.300, 0.180, 0.300), standLine(p, y, 0.240, 0.390, 0.240, 0.390)), min(standLine(p, y, 0.130, 0.200, 0.130, 0.200), min(standLine(p, y, 0.290, 0.290, 0.290, 0.290), standLine(p, y, 0.200, 0.460, 0.200, 0.460)))) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(max(1.000 * p + 0.000 * y - 0.695, 0.0 - 0.496 * p - 0.868 * y + 0.927), 0.0 - 0.496 * p + 0.868 * y - 0.341) ? 1.0 : 0.0) + 0.9 * (0.007 >= abs(abs(p + 0.640) - 0.040) ? 1.0 : 0.0) * (0.180 >= abs(y - 0.230) ? 1.0 : 0.0);
        }
        else if (kind < 225.5)
        {
            // A count, who has mislaid his invitation and will have to be asked in
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p, y - 0.900, 0.084, 0.106), max(abs(p) - 0.060, abs(y - 0.780) - 0.060));
            q = min(q, min(max(max(0.217 * p - 0.976 * y + 0.976, 0.0 - 0.514 * p + 0.857 * y - 0.887), 0.243 * p + 0.970 * y - 0.970), standOval(abs(p) - 0.086, y - 0.900, 0.020, 0.040)));
            float v = max(abs(p) - 0.190 - 0.330 * max(0.760 - y, 0.0) - 0.030 * sin(9.0 * y), max(y - 0.760, 0.050 + 0.040 * abs(sin(11.0 * p)) - y));
            v = min(v, max(max(abs(abs(p) - 0.150) - 0.090, 0.700 - y), y - 0.700 - 1.500 * abs(abs(p) - 0.060)));
            v = min(v, max(max(0.140 - abs(p), abs(p) - 0.240), max(0.720 - y, y - 0.760 - 1.900 * (abs(p) - 0.140))));
            float t = min(standLine(p, y, 0.150, 0.640, 0.420, 0.720) - 0.044, standLine(p, y, 0.420, 0.720, 0.500, 0.880) - 0.034);
            t = min(t, min(standOval(p - 0.520, y - 0.940, 0.050, 0.050), min(min(standLine(p, y, 0.500, 0.960, 0.470, 1.040), standLine(p, y, 0.520, 0.970, 0.525, 1.060)), standLine(p, y, 0.545, 0.960, 0.585, 1.035)) - 0.013));
            t = min(t, min(max(standOval(abs(p) - 0.090, y - 0.020, 0.090, 0.040), 0.0 - y), min(max(abs(p + 0.660) - 0.130, abs(y - 0.400) - 0.400), max(standOval(p + 0.660, y - 0.800, 0.130, 0.130), 0.790 - y))));
            b = min(standOval(p - 0.720, y - 0.560, 0.030, 0.044), max(abs(y - 0.590 - 0.060 * abs(sin(22.0 * (p - 0.720)))) - 0.018, abs(p - 0.720) - 0.140));
            b = min(b, min(standOval(p + 0.330, y - 1.050, 0.026, 0.038), max(abs(y - 1.075 - 0.050 * abs(sin(26.0 * (p + 0.330)))) - 0.015, abs(p + 0.330) - 0.118)));
            d = min(min(q, v), min(t, b));
            lamp = 1.3 * (0.013 >= standLine(abs(p), y, 0.034, 0.915, 0.034, 0.915) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(abs(p) - 0.036, abs(y - 0.852) - 0.007) ? 1.0 : 0.0) + 1.3 * (0.0 >= max(max(0.000 * abs(p) + 1.000 * y - 0.850, 0.954 * abs(p) - 0.298 * y + 0.221), 0.0 - 0.954 * abs(p) - 0.298 * y + 0.267) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(abs(p) - 0.070 * (y - 0.480) / 0.280, abs(y - 0.620) - 0.140) ? 1.0 : 0.0) + 1.0 * (0.007 >= abs(abs(p) - 0.080 - 0.230 * max(0.760 - y, 0.0)) ? 1.0 : 0.0) * (0.300 >= abs(y - 0.420) ? 1.0 : 0.0) + 0.9 * (0.007 >= abs(abs(p + 0.660) - 0.090) ? 1.0 : 0.0) * (0.360 >= abs(y - 0.400) ? 1.0 : 0.0) + 1.4 * (0.018 >= standLine(p, y, -0.570, 0.420, -0.570, 0.420) ? 1.0 : 0.0) + 1.1 * (0.034 >= standLine(p, y, -0.660, 0.620, -0.660, 0.620) ? 1.0 : 0.0);
        }
        else if (kind < 226.5)
        {
            // A cat, and a goldfish in a bowl, who are both being very reasonable
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.260, y - 0.280, 0.200, 0.290), standOval(p + 0.180, y - 0.690, 0.140, 0.124));
            q = min(q, min(max(max(0.371 * p - 0.928 * y + 0.817, 0.800 * p + 0.600 * y - 0.320), 0.0 - 0.998 * p + 0.062 * y - 0.347), max(max(0.0 - 0.371 * p - 0.928 * y + 0.683, 0.998 * p + 0.062 * y + 0.012), 0.0 - 0.800 * p + 0.600 * y - 0.608)));
            q = min(q, min(standOval(p + 0.160, y - 0.040, 0.130, 0.044), standLine(p, y, -0.120, 0.420, 0.080, 0.640) - 0.040));
            q = min(q, min(min(standLine(p, y, -0.420, 0.060, -0.640, 0.070), standLine(p, y, -0.640, 0.070, -0.720, 0.240)), standLine(p, y, -0.720, 0.240, -0.640, 0.380)) - 0.036);
            float v = min(max(abs(p - 0.440) - 0.260, abs(y - 0.330) - 0.022), min(standLine(abs(p - 0.440), y, 0.200, 0.320, 0.220, 0.000), standLine(abs(p - 0.440), y, 0.090, 0.320, 0.100, 0.000)) - 0.018);
            float t = max(standOval(p - 0.440, y - 0.570, 0.230, 0.220), max(y - 0.740, 0.350 - y));
            t = min(t, max(abs(p - 0.440) - 0.170, abs(y - 0.745) - 0.016));
            d = min(min(q, v), t);
            lamp = 1.2 * (0.024 >= min(standLine(p, y, -0.120, 0.720, -0.120, 0.720), standLine(p, y, -0.216, 0.720, -0.216, 0.720)) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(max(0.000 * p + 1.000 * y - 0.672, 0.774 * p - 0.633 * y + 0.542), 0.0 - 0.774 * p - 0.633 * y + 0.282) ? 1.0 : 0.0) + 0.9 * (0.005 >= min(min(standLine(p, y, -0.110, 0.660, 0.020, 0.690), standLine(p, y, -0.110, 0.645, 0.020, 0.640)), min(standLine(p, y, -0.226, 0.660, -0.356, 0.690), standLine(p, y, -0.226, 0.645, -0.356, 0.640))) ? 1.0 : 0.0) + 0.9 * (0.200 >= abs(sin(17.0 * y)) ? 1.0 : 0.0) * (0.0 >= standOval(p + 0.360, y - 0.340, 0.080, 0.170) ? 1.0 : 0.0) + 1.0 * (0.007 >= abs(max(standOval(p - 0.440, y - 0.570, 0.206, 0.196), max(y - 0.690 - 0.008 * sin(40.0 * p), 0.380 - y))) ? 1.0 : 0.0) + 1.5 * (0.0 >= min(standOval(p - 0.420, y - 0.570, 0.076, 0.044), max(max(0.0 - 0.530 * p + 0.848 * y - 0.229, 1.000 * p + 0.000 * y - 0.560), 0.0 - 0.530 * p - 0.848 * y + 0.738)) ? 1.0 : 0.0) + 0.9 * (0.010 >= min(standLine(p, y, 0.340, 0.630, 0.340, 0.630), min(standLine(p, y, 0.325, 0.660, 0.325, 0.660), standLine(p, y, 0.560, 0.450, 0.560, 0.450))) ? 1.0 : 0.0) + 0.9 * (0.007 >= min(standLine(p, y, 0.560, 0.390, 0.550, 0.480), standLine(p, y, 0.300, 0.400, 0.320, 0.470)) ? 1.0 : 0.0);
        }
        else if (kind < 227.5)
        {
            // Somebody asleep, in a bed, with the window open
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p) - 0.600, abs(y - 0.220) - 0.070), min(max(abs(p + 0.620) - 0.030, abs(y - 0.360) - 0.360), max(abs(p - 0.620) - 0.030, abs(y - 0.250) - 0.250)));
            q = min(q, min(standLine(p, y, -0.620, 0.750, -0.620, 0.750) - 0.044, standLine(p, y, 0.620, 0.530, 0.620, 0.530) - 0.040));
            float v = min(standOval(p + 0.440, y - 0.340, 0.170, 0.080), standOval(p + 0.420, y - 0.450, 0.090, 0.080));
            v = min(v, max(max(abs(p - 0.120) - 0.480, 0.270 - y), y - 0.420 - 0.080 * exp(0.0 - 60.0 * (p - 0.050) * (p - 0.050)) - 0.030 * sin(9.0 * p)));
            v = min(v, min(standOval(p - 0.480, y - 0.500, 0.034, 0.090), standOval(p - 0.560, y - 0.500, 0.034, 0.090)));
            v = min(v, min(min(standLine(p, y, -0.430, 0.520, -0.330, 0.640), standLine(p, y, -0.330, 0.640, -0.220, 0.560)) - 0.026, standLine(p, y, -0.210, 0.545, -0.210, 0.545) - 0.030));
            float t = min(standOval(p - 0.120, y - 0.490, 0.100, 0.050), min(standOval(p - 0.030, y - 0.520, 0.044, 0.040), min(max(max(0.447 * p - 0.894 * y + 0.483, 0.759 * p + 0.651 * y - 0.384), 0.0 - 1.000 * p + 0.000 * y - 0.000), max(max(0.0 - 0.298 * p - 0.954 * y + 0.539, 0.999 * p + 0.044 * y - 0.086), 0.0 - 0.759 * p + 0.651 * y - 0.338))));
            t = min(t, standLine(p, y, 0.210, 0.480, 0.300, 0.500) - 0.015);
            d = min(min(q, v), t);
            lamp = 1.0 * (0.0 >= max(abs(p + 0.400) - 0.022, abs(y - 0.455) - 0.007) ? 1.0 : 0.0) + 0.9 * (0.0 >= standOval(p + 0.440, y - 0.420, 0.014, 0.012) ? 1.0 : 0.0) + 0.9 * (0.150 >= abs(sin(17.0 * (p + 0.010))) ? 1.0 : 0.0) * (0.0 >= max(abs(p - 0.120) - 0.450, abs(y - 0.350) - 0.060) ? 1.0 : 0.0) + 0.9 * (0.007 >= abs(y - 0.350) ? 1.0 : 0.0) * (0.450 >= abs(p - 0.120) ? 1.0 : 0.0) + 1.1 * (0.008 >= min(min(standLine(p, y, -0.280, 0.780, -0.200, 0.780), standLine(p, y, -0.200, 0.780, -0.280, 0.700)), standLine(p, y, -0.280, 0.700, -0.200, 0.700)) ? 1.0 : 0.0) + 1.1 * (0.009 >= min(min(standLine(p, y, -0.150, 0.920, -0.040, 0.920), standLine(p, y, -0.040, 0.920, -0.150, 0.810)), standLine(p, y, -0.150, 0.810, -0.040, 0.810)) ? 1.0 : 0.0) + 1.1 * (0.011 >= min(min(standLine(p, y, 0.030, 1.090, 0.170, 1.090), standLine(p, y, 0.170, 1.090, 0.030, 0.950)), standLine(p, y, 0.030, 0.950, 0.170, 0.950)) ? 1.0 : 0.0) + 1.0 * (0.006 >= abs(standLine(p, y, -0.620, 0.750, -0.620, 0.750) - 0.024) ? 1.0 : 0.0) + 0.9 * (0.008 >= abs(p + 0.620) ? 1.0 : 0.0) * (0.300 >= abs(y - 0.360) ? 1.0 : 0.0) + 0.8 * (0.008 >= abs(p - 0.620) ? 1.0 : 0.0) * (0.200 >= abs(y - 0.250) ? 1.0 : 0.0);
        }
        else if (kind < 228.5)
        {
            // Somebody on a bouncing thing with ears
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p, y - 0.440, 0.290, 0.270), min(standLine(p, y, 0.160, 0.660, 0.240, 0.850) - 0.034, standLine(p, y, 0.070, 0.690, 0.110, 0.890) - 0.034));
            float v = min(standLine(p, y, -0.080, 0.700, -0.120, 0.930) - 0.096, standOval(p + 0.110, y - 1.100, 0.084, 0.092));
            v = min(v, min(min(standLine(p, y, -0.080, 0.960, 0.060, 0.900), standLine(p, y, 0.060, 0.900, 0.200, 0.850)), min(standLine(p, y, -0.060, 0.700, 0.160, 0.700), standLine(p, y, 0.160, 0.700, 0.340, 0.560))) - 0.038);
            v = min(v, min(min(standLine(p, y, 0.340, 0.560, 0.450, 0.600) - 0.036, standLine(p, y, -0.180, 1.120, -0.360, 1.180) - 0.024), standLine(p, y, -0.180, 1.090, -0.340, 1.080) - 0.020));
            v = min(v, min(standLine(p, y, -0.180, 1.130, -0.180, 1.130) - 0.028, max(standOval(p + 0.110, y - 1.130, 0.094, 0.086), 1.120 - y)));
            float t = max(standOval(p, y - 0.020, 0.260, 0.030), 0.0 - y);
            t = min(t, min(standLine(p, y, -0.720, 0.000, -0.720, 0.360) - 0.018, standOval(p + 0.720, y - 0.440, 0.130, 0.120)));
            t = min(t, min(standOval(p - 0.660, y - 0.120, 0.090, 0.080), min(standOval(p - 0.740, y - 0.200, 0.050, 0.046), standOval(p - 0.560, y - 0.060, 0.050, 0.030))));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.036 >= min(standLine(p, y, -0.080, 0.530, -0.080, 0.530), standLine(p, y, 0.100, 0.530, 0.100, 0.530)) ? 1.0 : 0.0) + 1.1 * (0.0 >= max(abs(standOval(p - 0.010, y - 0.440, 0.170, 0.140)) - 0.010, y - 0.410) ? 1.0 : 0.0) + 1.0 * (0.300 >= abs(sin(18.0 * y + 1.0)) ? 1.0 : 0.0) * (0.074 >= standLine(p, y, -0.080, 0.720, -0.120, 0.930) ? 1.0 : 0.0) + 1.1 * (0.012 >= standLine(p, y, -0.076, 1.104, -0.076, 1.104) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(abs(p + 0.070) - 0.026, abs(y - 1.062) - 0.010) ? 1.0 : 0.0) + 1.0 * (0.008 >= min(standLine(p, y, -0.260, 0.120, -0.330, 0.200), min(standLine(p, y, 0.260, 0.120, 0.330, 0.200), min(standLine(p, y, -0.200, 0.070, -0.300, 0.080), standLine(p, y, 0.200, 0.070, 0.300, 0.080)))) ? 1.0 : 0.0) + 1.0 * (0.010 >= standLine(p, y, 0.762, 0.210, 0.762, 0.210) ? 1.0 : 0.0);
        }
        else if (kind < 229.5)
        {
            // A gnome, fishing, in something that was meant for the birds
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p + 0.260) - 0.150 - 0.060 * max(0.400 - y, 0.0) / 0.200, abs(y - 0.420) - 0.150), standOval(p + 0.250, y - 0.650, 0.110, 0.100));
            q = min(q, min(max(max(0.000 * p - 1.000 * y + 0.700, 0.886 * p + 0.464 * y - 0.227), 0.0 - 0.990 * p + 0.141 * y - 0.485), max(standOval(p + 0.230, y - 0.560, 0.120, 0.170), y - 0.620)));
            q = min(q, min(standLine(p, y, -0.200, 0.300, 0.020, 0.310) - 0.054, min(standLine(p, y, 0.020, 0.310, 0.050, 0.140) - 0.050, standOval(p - 0.090, y - 0.100, 0.090, 0.044))));
            float v = min(max(standOval(p + 0.280, y - 0.200, 0.260, 0.120), 0.150 - y), max(abs(p + 0.280) - 0.070 - 0.100 * max(0.060 - y, 0.0), abs(y - 0.080) - 0.090));
            v = min(v, min(standLine(p, y, -0.160, 0.500, 0.020, 0.480), standLine(p, y, 0.020, 0.480, 0.090, 0.540)) - 0.036);
            float t = min(standLine(p, y, 0.040, 0.500, 0.480, 0.900) - 0.012, standLine(p, y, 0.480, 0.900, 0.500, 0.380) - 0.006);
            t = min(t, min(max(standOval(p - 0.500, y - 0.260, 0.260, 0.070), y - 0.280), min(max(abs(p - 0.500) - 0.044 - 0.300 * max(0.060 - y, 0.0), abs(y - 0.110) - 0.120), max(abs(p - 0.500) - 0.110, abs(y - 0.020) - 0.020))));
            t = min(t, min(standOval(p - 0.660, y - 0.360, 0.070, 0.046), min(standLine(p, y, 0.610, 0.420, 0.610, 0.420) - 0.034, max(max(0.0 - 0.625 * p + 0.781 * y + 0.150, 0.819 * p - 0.573 * y - 0.395), 0.0 - 0.992 * p - 0.124 * y + 0.757))));
            d = min(min(q, v), t);
            lamp = 1.2 * (0.014 >= min(standLine(p, y, -0.200, 0.680, -0.200, 0.680), standLine(p, y, -0.280, 0.680, -0.280, 0.680)) ? 1.0 : 0.0) + 1.0 * (0.0 >= standOval(p + 0.225, y - 0.640, 0.028, 0.024) ? 1.0 : 0.0) + 0.9 * (0.006 >= abs(abs(y - 0.550 + 0.8 * abs(p + 0.230)) - 0.020) ? 1.0 : 0.0) * (0.070 >= abs(p + 0.230) ? 1.0 : 0.0) + 1.0 * (0.012 >= abs(y - 0.722) ? 1.0 : 0.0) * (0.120 >= abs(p + 0.250) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(abs(y - 0.350) - 0.014, abs(p + 0.260) - 0.150) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(abs(p + 0.260) - 0.030) - 0.006, abs(y - 0.350) - 0.028) ? 1.0 : 0.0) + 1.2 * (0.022 >= min(min(standLine(p, y, -0.420, 0.250, -0.420, 0.250), standLine(p, y, -0.280, 0.270, -0.280, 0.270)), standLine(p, y, -0.150, 0.240, -0.150, 0.240)) ? 1.0 : 0.0) + 1.2 * (0.016 >= standLine(p, y, 0.500, 0.370, 0.500, 0.370) ? 1.0 : 0.0) + 1.0 * (0.007 >= abs(y - 0.272) ? 1.0 : 0.0) * (0.220 >= abs(p - 0.500) ? 1.0 : 0.0) + 1.1 * (0.009 >= standLine(p, y, 0.600, 0.428, 0.600, 0.428) ? 1.0 : 0.0);
        }
        else if (kind < 230.5)
        {
            // A llama, who has heard about you
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.120, y - 0.460, 0.330, 0.190), standLine(p, y, 0.120, 0.540, 0.210, 0.920) - 0.080);
            q = min(q, min(standOval(p - 0.250, y - 0.970, 0.110, 0.084), standOval(p - 0.350, y - 0.945, 0.080, 0.052)));
            q = min(q, min(max(max(0.164 * p - 0.986 * y + 0.981, 0.919 * p + 0.394 * y - 0.599), 0.0 - 1.000 * p + 0.000 * y + 0.150), max(max(0.0 - 0.164 * p - 0.986 * y + 1.053, 0.995 * p + 0.100 * y - 0.385), 0.0 - 0.952 * p + 0.306 * y - 0.101)));
            q = min(q, min(min(standLine(p, y, -0.360, 0.360, -0.370, 0.030), standLine(p, y, -0.260, 0.340, -0.250, 0.030)), min(standLine(p, y, 0.040, 0.340, 0.030, 0.030), standLine(p, y, 0.130, 0.360, 0.150, 0.030))) - 0.042);
            q = min(q, min(standOval(p + 0.450, y - 0.540, 0.060, 0.090), standOval(p + 0.120, y - 0.370, 0.300, 0.130) - 0.012 * abs(sin(34.0 * p))));
            float v = max(max(abs(p + 0.120) - 0.170, abs(y - 0.560) - 0.130), 0.450 - y + 0.020 * abs(sin(50.0 * p)));
            v = min(v, min(standOval(p + 0.120, y - 0.740, 0.110, 0.100), max(abs(p + 0.120) - 0.140, abs(y - 0.820) - 0.030)));
            float t = min(max(abs(p - 0.640) - 0.020, abs(y - 0.350) - 0.350), max(max(abs(y - 0.640) - 0.050, 0.500 - p), p - 0.780));
            t = min(t, max(max(0.600 * p + 0.800 * y - 1.028, 0.600 * p - 0.800 * y - 0.004), 0.0 - 1.000 * p + 0.000 * y + 0.780));
            t = min(t, min(max(max(0.000 * p - 1.000 * y + 0.000, 0.817 * p + 0.577 * y + 0.408), 0.0 - 0.905 * p + 0.426 * y - 0.814), max(max(0.000 * p - 1.000 * y + 0.000, 0.819 * p + 0.573 * y + 0.344), 0.0 - 0.781 * p + 0.625 * y - 0.562)));
            d = min(min(q, v), t);
            lamp = 1.2 * (0.015 >= standLine(p, y, 0.270, 0.990, 0.270, 0.990) ? 1.0 : 0.0) + 1.0 * (0.007 >= standLine(p, y, 0.235, 1.018, 0.300, 1.008) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(abs(y - 0.925 - 0.2 * (p - 0.370)) - 0.006, abs(p - 0.375) - 0.044) ? 1.0 : 0.0) + 1.2 * (0.022 >= min(standLine(p, y, 0.135, 1.060, 0.135, 1.060), min(standLine(p, y, 0.300, 1.066, 0.300, 1.066), standLine(p, y, 0.130, 0.700, 0.130, 0.700))) ? 1.0 : 0.0) + 1.0 * (0.300 >= abs(sin(26.0 * y)) ? 1.0 : 0.0) * (0.0 >= max(abs(p + 0.120) - 0.140, abs(y - 0.570) - 0.090) ? 1.0 : 0.0) + 1.0 * (0.010 >= abs(abs(p + 0.120) + 0.6 * abs(y - 0.750) - 0.060) ? 1.0 : 0.0) * (0.090 >= abs(y - 0.750) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(abs(p - 0.640) - 0.100, abs(y - 0.640) - 0.010) ? 1.0 : 0.0) + 1.0 * (0.011 >= min(standLine(p, y, 0.460, 0.930, 0.460, 0.930), min(standLine(p, y, 0.500, 0.916, 0.500, 0.916), standLine(p, y, 0.540, 0.890, 0.540, 0.890))) ? 1.0 : 0.0) + 0.9 * (0.010 >= abs(y - 0.700 + 0.1 * abs(p - 0.180)) ? 1.0 : 0.0) * (0.080 >= abs(p - 0.160) ? 1.0 : 0.0);
        }
        else if (kind < 231.5)
        {
            // A lookout, at the top of the mast, with a telescope pointed at a gull
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p) - 0.024 - 0.010 * (1.0 - y), abs(y - 0.480) - 0.480), max(abs(p) - 0.130 - 0.120 * (y - 0.520), abs(y - 0.590) - 0.080));
            q = min(q, max(abs(p) - 0.170, abs(y - 0.672) - 0.013));
            q = min(q, min(max(abs(p) - 0.420, abs(y - 0.420) - 0.016), max(max(abs(p) - 0.380 + 0.120 * sin(3.14159 * (y - 0.120) / 0.290), y - 0.410), 0.120 - y + 0.050 * cos(4.0 * p))));
            q = min(q, min(standLine(abs(p), y, 0.130, 0.540, 0.700, 0.000), standLine(abs(p), y, 0.090, 0.540, 0.560, 0.000)) - 0.007);
            float v = min(max(abs(p) - 0.080, abs(y - 0.760) - 0.110), standOval(p - 0.010, y - 0.950, 0.068, 0.076));
            v = min(v, min(max(abs(p - 0.005) - 0.080, abs(y - 1.010) - 0.026), min(standLine(p, y, -0.070, 1.000, -0.170, 0.960), standLine(p, y, -0.070, 1.000, -0.160, 1.010)) - 0.011));
            v = min(v, min(min(standLine(p, y, 0.060, 0.830, 0.170, 0.840), standLine(p, y, 0.170, 0.840, 0.190, 0.930)), min(standLine(p, y, -0.060, 0.830, -0.190, 0.720), standLine(p, y, -0.190, 0.720, -0.150, 0.660))) - 0.030);
            float t = min(standLine(p, y, 0.080, 0.950, 0.230, 0.980) - 0.024, standLine(p, y, 0.220, 0.978, 0.400, 1.012) - 0.034);
            t = min(t, min(max(abs(y - 1.060 - 0.050 * abs(sin(15.0 * (p - 0.640)))) - 0.018, abs(p - 0.640) - 0.200), standOval(p - 0.640, y - 1.050, 0.070, 0.026)));
            t = min(t, min(standLine(p, y, 0.700, 1.055, 0.750, 1.050) - 0.010, max(standOval(p, y + 0.040, 0.760, 0.110), 0.0 - y)));
            d = min(min(q, v), t);
            lamp = 1.2 * (0.011 >= standLine(p, y, 0.045, 0.960, 0.045, 0.960) ? 1.0 : 0.0) + 1.0 * (0.300 >= abs(sin(26.0 * y)) ? 1.0 : 0.0) * (0.0 >= max(abs(p) - 0.066, abs(y - 0.790) - 0.080) ? 1.0 : 0.0) + 0.9 * (0.160 >= abs(sin(26.0 * p)) ? 1.0 : 0.0) * (0.0 >= max(abs(p) - 0.120, abs(y - 0.590) - 0.064) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p - 0.402) - 0.010, abs(y - 1.012) - 0.028) ? 1.0 : 0.0) + 1.0 * (0.009 >= abs(standLine(abs(p), y, 0.0, 0.290, 0.0, 0.290) - 0.090) ? 1.0 : 0.0) + 1.1 * (0.017 >= min(standLine(abs(p), y, 0.032, 0.304, 0.032, 0.304), standLine(p, y, 0.0, 0.262, 0.0, 0.262)) ? 1.0 : 0.0) + 1.0 * (0.008 >= standLine(p, y, 0.692, 1.062, 0.692, 1.062) ? 1.0 : 0.0);
        }
        else if (kind < 232.5)
        {
            // A mantis, saying grace
            float p = b < 0.5 ? x : -x;
            float q = min(standLine(p, y, -0.460, 0.300, -0.040, 0.500) - 0.070 - 0.040 * exp(0.0 - 14.0 * (p + 0.280) * (p + 0.280)), standLine(p, y, -0.040, 0.500, 0.120, 0.880) - 0.040);
            q = min(q, max(max(0.087 * p + 0.996 * y - 0.998, 0.852 * p - 0.524 * y + 0.301), 0.0 - 0.707 * p - 0.707 * y + 0.721) - 0.014);
            q = min(q, min(standLine(p, y, 0.030, 0.995, 0.030, 0.995), standLine(p, y, 0.245, 0.980, 0.245, 0.980)) - 0.036);
            q = min(q, min(min(standLine(p, y, 0.090, 1.010, 0.060, 1.130), standLine(p, y, 0.060, 1.130, -0.060, 1.190)), min(standLine(p, y, 0.180, 1.005, 0.240, 1.130), standLine(p, y, 0.240, 1.130, 0.370, 1.170))) - 0.007);
            float v = min(min(standLine(p, y, 0.080, 0.760, 0.270, 0.620) - 0.030, standLine(p, y, 0.270, 0.620, 0.400, 0.860) - 0.040), standLine(p, y, 0.400, 0.860, 0.330, 0.660) - 0.018);
            v = min(v, min(min(standLine(p, y, 0.070, 0.730, 0.200, 0.560) - 0.026, standLine(p, y, 0.200, 0.560, 0.330, 0.780) - 0.034), standLine(p, y, 0.330, 0.780, 0.270, 0.590) - 0.015));
            float t = min(min(standLine(p, y, -0.080, 0.480, 0.040, 0.360), standLine(p, y, 0.040, 0.360, 0.100, 0.040)), min(standLine(p, y, -0.160, 0.440, -0.180, 0.260), standLine(p, y, -0.180, 0.260, -0.100, 0.040)));
            t = min(t, min(min(standLine(p, y, -0.200, 0.440, -0.320, 0.520), standLine(p, y, -0.320, 0.520, -0.440, 0.040)), min(standLine(p, y, -0.120, 0.480, -0.240, 0.620), standLine(p, y, -0.240, 0.620, -0.600, 0.040)))) - 0.015;
            b = min(max(abs(p) - 0.760, abs(y - 0.022) - 0.022), min(standOval(p - 0.560, y - 0.044, 0.150, 0.030), min(standOval(p - 0.560, y - 0.110, 0.080, 0.050), standLine(p, y, 0.650, 0.130, 0.650, 0.130) - 0.034)));
            b = min(b, standLine(p, y, 0.560, 0.150, 0.490, 0.220) - 0.020);
            d = min(min(q, v), min(t, b));
            lamp = 1.4 * (0.022 >= min(standLine(p, y, 0.030, 0.995, 0.030, 0.995), standLine(p, y, 0.245, 0.980, 0.245, 0.980)) ? 1.0 : 0.0) + 1.0 * (0.007 >= standLine(p, y, 0.130, 0.892, 0.180, 0.888) ? 1.0 : 0.0) + 0.9 * (0.300 >= abs(sin(30.0 * y)) ? 1.0 : 0.0) * (0.018 >= standLine(p, y, 0.290, 0.660, 0.390, 0.840) ? 1.0 : 0.0) + 1.0 * (0.007 >= standLine(p, y, -0.440, 0.330, -0.080, 0.510) ? 1.0 : 0.0) + 0.9 * (0.160 >= abs(sin(24.0 * p)) ? 1.0 : 0.0) * (0.038 >= standLine(p, y, -0.440, 0.290, -0.120, 0.440) ? 1.0 : 0.0) + 1.0 * (0.010 >= standLine(p, y, 0.662, 0.138, 0.662, 0.138) ? 1.0 : 0.0) + 0.9 * (0.006 >= abs(abs(p - 0.560) - 0.030) ? 1.0 : 0.0) * (0.034 >= abs(y - 0.115) ? 1.0 : 0.0);
        }
        else if (kind < 233.5)
        {
            // A dodo, in no danger at all
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.100, y - 0.480, 0.300, 0.250), standLine(p, y, 0.080, 0.600, 0.180, 0.860) - 0.080);
            q = min(q, min(standOval(p - 0.200, y - 0.920, 0.120, 0.110), min(standLine(p, y, 0.280, 0.920, 0.430, 0.900) - 0.048, standLine(p, y, 0.430, 0.900, 0.500, 0.810) - 0.042)));
            q = min(q, min(min(standLine(p, y, -0.170, 0.260, -0.180, 0.050), standLine(p, y, -0.020, 0.260, 0.000, 0.050)) - 0.034, min(min(standLine(p, y, -0.180, 0.040, -0.070, 0.020), standLine(p, y, 0.000, 0.040, 0.110, 0.020)), min(standLine(p, y, -0.180, 0.040, -0.260, 0.020), standLine(p, y, 0.000, 0.040, -0.070, 0.020))) - 0.020));
            q = min(q, min(min(standLine(p, y, -0.420, 0.660, -0.420, 0.660), standLine(p, y, -0.470, 0.580, -0.470, 0.580)), min(standLine(p, y, -0.360, 0.720, -0.360, 0.720), standLine(p, y, -0.440, 0.500, -0.440, 0.500))) - 0.054);
            float v = min(max(max(0.000 * p - 1.000 * y - 0.000, 0.625 * p + 0.781 * y - 0.537), 0.0 - 0.625 * p + 0.781 * y + 0.350), max(abs(p - 0.710) - 0.016, abs(y - 0.250) - 0.250));
            v = min(v, max(abs(p - 0.710) - 0.160, abs(y - 0.520) - 0.090));
            float t = min(max(standOval(p + 0.700, y - 0.030, 0.170, 0.070), 0.0 - y), min(standOval(p + 0.750, y - 0.120, 0.044, 0.056), standOval(p + 0.660, y - 0.124, 0.044, 0.056)));
            d = min(min(q, v), t);
            lamp = 1.3 * (0.020 >= standLine(p, y, 0.226, 0.950, 0.226, 0.950) ? 1.0 : 0.0) + 1.0 * (0.007 >= abs(standOval(p - 0.226, y - 0.945, 0.050, 0.046)) ? 1.0 : 0.0) + 1.0 * (0.006 >= standLine(p, y, 0.300, 0.885, 0.450, 0.858) ? 1.0 : 0.0) + 1.0 * (0.009 >= standLine(p, y, 0.420, 0.922, 0.420, 0.922) ? 1.0 : 0.0) + 0.9 * (0.007 >= abs(abs(standOval(p + 0.170, y - 0.500, 0.150, 0.110)) - 0.030) ? 1.0 : 0.0) * (0.010 >= p ? 1.0 : 0.0) + 1.0 * (0.020 >= min(standLine(p, y, -0.420, 0.660, -0.420, 0.660), standLine(p, y, -0.470, 0.580, -0.470, 0.580)) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p - 0.690) - 0.090, abs(y - 0.520) - 0.012) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(max(0.656 * p + 0.755 * y - 0.948, 0.656 * p - 0.755 * y - 0.163), 0.0 - 1.000 * p + 0.000 * y + 0.800) ? 1.0 : 0.0) + 0.9 * (0.013 >= min(standLine(p, y, -0.750, 0.130, -0.750, 0.130), standLine(p, y, -0.660, 0.134, -0.660, 0.134)) ? 1.0 : 0.0);
        }
        else if (kind < 234.5)
        {
            // The last one, waiting for the last bus
            float p = b < 0.5 ? x : -x;
            float q = max(abs(p) - 0.100 - 0.200 * max(0.800 - y, 0.0) - 0.020 * sin(8.0 * y), max(y - 0.800, 0.030 + 0.034 * abs(sin(13.0 * p)) - y));
            q = min(q, min(standOval(p - 0.010, y - 0.890, 0.110, 0.140), max(max(0.707 * p - 0.707 * y + 0.700, 0.0 - 0.492 * p + 0.871 * y - 0.877), 0.0 - 0.243 * p - 0.970 * y + 0.827)));
            float v = min(standLine(p, y, 0.060, 0.700, 0.220, 0.560) - 0.052, standLine(p, y, 0.220, 0.560, 0.330, 0.620) - 0.036);
            v = min(v, min(standLine(p, y, -0.060, 0.700, -0.240, 0.620) - 0.050, standLine(p, y, -0.240, 0.620, -0.320, 0.640) - 0.034));
            float t = min(standLine(p, y, -0.330, 0.020, -0.330, 1.130) - 0.013, max(max(standOval(p + 0.130, y - 0.960, 0.330, 0.230), 0.0 - standOval(p + 0.110, y - 0.900, 0.330, 0.200)), 0.0 - p - 0.330));
            t = min(t, min(standLine(p, y, 0.640, 0.000, 0.640, 0.900) - 0.014, min(standLine(p, y, 0.640, 0.940, 0.640, 0.940) - 0.076, max(abs(p - 0.640) - 0.070, abs(y - 0.640) - 0.090))));
            t = min(t, min(max(abs(p - 0.360) - 0.040, abs(y - 0.680) - 0.052), max(abs(p + 0.660) - 0.160, abs(y - 0.170) - 0.016)));
            t = min(t, min(standLine(abs(p + 0.660), y, 0.130, 0.170, 0.140, 0.000) - 0.013, min(max(abs(p + 0.660) - 0.070, abs(y - 0.240) - 0.056), max(abs(standOval(p + 0.660, y - 0.300, 0.036, 0.040)) - 0.008, 0.290 - y))));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.017 >= min(standLine(p, y, 0.034, 0.900, 0.034, 0.900), standLine(p, y, -0.036, 0.900, -0.036, 0.900)) ? 1.0 : 0.0) + 0.9 * (0.006 >= abs(standOval(p, y - 0.880, 0.076, 0.100)) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(abs(p) - 0.036, abs(y - 0.830) - 0.006) ? 1.0 : 0.0) + 0.9 * (0.006 >= abs(abs(p) - 0.040 - 0.090 * max(0.700 - y, 0.0)) ? 1.0 : 0.0) * (0.290 >= abs(y - 0.380) ? 1.0 : 0.0) + 1.2 * (0.009 >= abs(standLine(p, y, 0.640, 0.940, 0.640, 0.940) - 0.052) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p - 0.640) - 0.036, abs(y - 0.940) - 0.010) ? 1.0 : 0.0) + 0.9 * (0.360 >= abs(sin(60.0 * y)) ? 1.0 : 0.0) * (0.0 >= max(abs(p - 0.640) - 0.050, abs(y - 0.640) - 0.068) ? 1.0 : 0.0) + 1.0 * (0.008 >= abs(abs(y - 0.680) - abs(p - 0.360)) ? 1.0 : 0.0) * (0.0 >= max(abs(p - 0.360) - 0.036, abs(y - 0.680) - 0.040) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(abs(p + 0.660) - 0.050, abs(y - 0.240) - 0.007) ? 1.0 : 0.0);
        }
        else if (kind < 235.5)
        {
            // A beaver, and a tree that has nearly made up its mind
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p - 0.120, y - 0.320, 0.190, 0.290), standOval(p - 0.030, y - 0.660, 0.140, 0.120));
            q = min(q, min(standOval(p + 0.090, y - 0.620, 0.080, 0.064), min(standLine(p, y, 0.100, 0.770, 0.100, 0.770) - 0.036, standOval(p + 0.030, y - 0.040, 0.130, 0.044))));
            q = min(q, min(standOval(p - 0.440, y - 0.090, 0.270, 0.076), min(standLine(p, y, 0.030, 0.450, -0.120, 0.420), standLine(p, y, 0.040, 0.360, -0.100, 0.320)) - 0.040));
            float v = max(max(abs(p + 0.330) - 0.024 - 0.60 * abs(y - 0.480), abs(y - 0.480) - 0.170), abs(p + 0.330) - 0.110);
            v = min(v, min(max(abs(p + 0.330) - 0.110 - 0.200 * max(0.080 - y, 0.0), abs(y - 0.160) - 0.160), standLine(p, y, -0.330, 0.640, -0.430, 1.020) - 0.100));
            v = min(v, min(standOval(p + 0.440, y - 1.030, 0.300, 0.170), standOval(p + 0.200, y - 0.920, 0.170, 0.110)));
            float t = min(min(standLine(p, y, 0.740, 0.050, 0.740, 0.050), standLine(p, y, 0.800, 0.050, 0.800, 0.050)), min(standLine(p, y, 0.860, 0.050, 0.860, 0.050), min(standLine(p, y, 0.770, 0.130, 0.770, 0.130), standLine(p, y, 0.830, 0.130, 0.830, 0.130)))) - 0.046;
            t = min(t, min(standOval(p + 0.760, y - 0.030, 0.110, 0.036), min(standOval(p - 0.800, y - 0.250, 0.050, 0.070), standLine(p, y, 0.800, 0.340, 0.800, 0.340) - 0.036)));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.020 >= standLine(p, y, -0.020, 0.700, -0.020, 0.700) ? 1.0 : 0.0) + 1.3 * (0.0 >= max(abs(p + 0.120) - 0.022, abs(y - 0.560) - 0.034) ? 1.0 : 0.0) * (abs(p + 0.120) >= 0.004 ? 1.0 : 0.0) + 0.9 * (0.160 >= abs(sin(17.0 * (p + y))) ? 1.0 : 0.0) * (0.0 >= standOval(p - 0.440, y - 0.090, 0.240, 0.056) ? 1.0 : 0.0) + 0.9 * (0.160 >= abs(sin(17.0 * (p - y))) ? 1.0 : 0.0) * (0.0 >= standOval(p - 0.440, y - 0.090, 0.240, 0.056) ? 1.0 : 0.0) + 1.0 * (0.007 >= abs(abs(y - 0.480) - 0.120) ? 1.0 : 0.0) * (0.084 >= abs(p + 0.330) ? 1.0 : 0.0) + 1.0 * (0.0 >= standOval(p - 0.120, y - 0.300, 0.100, 0.180) ? 1.0 : 0.0) * (0.160 >= abs(sin(26.0 * y)) ? 1.0 : 0.0) + 1.1 * (0.018 >= min(min(standLine(p, y, 0.740, 0.050, 0.740, 0.050), standLine(p, y, 0.800, 0.050, 0.800, 0.050)), min(standLine(p, y, 0.860, 0.050, 0.860, 0.050), min(standLine(p, y, 0.770, 0.130, 0.770, 0.130), standLine(p, y, 0.830, 0.130, 0.830, 0.130)))) ? 1.0 : 0.0) + 0.9 * (0.013 >= min(min(standLine(p, y, -0.200, 0.340, -0.200, 0.340), standLine(p, y, -0.170, 0.250, -0.170, 0.250)), standLine(p, y, -0.190, 0.440, -0.190, 0.440)) ? 1.0 : 0.0) + 1.0 * (0.010 >= standLine(p, y, 0.788, 0.350, 0.788, 0.350) ? 1.0 : 0.0);
        }
        else if (kind < 236.5)
        {
            // Two people walking ten paces, each of whom has remembered something
            float p = b < 0.5 ? x : -x;
            s = abs(p);
            float q = min(standOval(s - 0.300, y - 0.960, 0.066, 0.076), standLine(s, y, 0.260, 0.840, 0.230, 0.540) - 0.080);
            q = min(q, min(max(abs(s - 0.300) - 0.060, abs(y - 1.090) - 0.076), max(abs(s - 0.300) - 0.110, abs(y - 1.016) - 0.012)));
            q = min(q, min(min(standLine(s, y, 0.250, 0.500, 0.390, 0.280), standLine(s, y, 0.390, 0.280, 0.420, 0.040)), min(standLine(s, y, 0.230, 0.500, 0.190, 0.270), standLine(s, y, 0.190, 0.270, 0.060, 0.080))) - 0.044);
            q = min(q, min(standOval(s - 0.460, y - 0.030, 0.070, 0.030), max(max(0.0 - 0.778 * s + 0.628 * y - 0.150, 0.730 * s - 0.684 * y + 0.169), 0.857 * s - 0.514 * y + 0.065)));
            float v = min(standLine(s, y, 0.290, 0.800, 0.430, 0.720), standLine(s, y, 0.430, 0.720, 0.400, 0.880)) - 0.036;
            v = min(v, min(standLine(s, y, 0.400, 0.900, 0.420, 1.060) - 0.018, standLine(s, y, 0.392, 0.880, 0.440, 0.900) - 0.018));
            float t = min(max(abs(p - 0.760) - 0.020, abs(y - 0.330) - 0.330), standOval(p - 0.760, y - 0.720, 0.160, 0.170));
            t = min(t, min(max(abs(p + 0.760) - 0.020, abs(y - 0.300) - 0.300), standOval(p + 0.760, y - 0.660, 0.150, 0.150)));
            t = min(t, min(standOval(p, y - 0.090, 0.064, 0.090), min(standLine(p, y, 0.0, 0.210, 0.0, 0.210) - 0.050, min(max(max(0.507 * p - 0.862 * y + 0.221, 0.928 * p + 0.371 * y - 0.084), 0.0 - 0.992 * p + 0.124 * y - 0.072), max(max(0.0 - 0.507 * p - 0.862 * y + 0.221, 0.992 * p + 0.124 * y - 0.072), 0.0 - 0.928 * p + 0.371 * y - 0.084)))));
            d = min(min(q, v), t);
            lamp = 1.2 * (0.011 >= standLine(s, y, 0.336, 0.970, 0.336, 0.970) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(abs(s - 0.300) - 0.058, abs(y - 1.036) - 0.010) ? 1.0 : 0.0) + 1.0 * (0.006 >= abs(s - 0.290 - 0.10 * (y - 0.700)) ? 1.0 : 0.0) * (0.140 >= abs(y - 0.700) ? 1.0 : 0.0) + 1.1 * (0.011 >= min(min(standLine(s, y, 0.260, 0.780, 0.260, 0.780), standLine(s, y, 0.254, 0.710, 0.254, 0.710)), standLine(s, y, 0.248, 0.640, 0.248, 0.640)) ? 1.0 : 0.0) + 1.0 * (0.006 >= standLine(s, y, 0.410, 0.930, 0.420, 1.050) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(abs(s - 0.346) - 0.018, abs(y - 0.930) - 0.006) ? 1.0 : 0.0) + 1.3 * (0.009 >= standLine(s, y, 0.019, 0.220, 0.019, 0.220) ? 1.0 : 0.0) + 0.8 * (0.006 >= abs(standOval(p - 0.760, y - 0.720, 0.110, 0.120)) ? 1.0 : 0.0) + 0.8 * (0.006 >= abs(standOval(p + 0.760, y - 0.660, 0.100, 0.104)) ? 1.0 : 0.0);
        }
        else if (kind < 237.5)
        {
            // Somebody's washing, and all of it is his
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(abs(p) - 0.800) - 0.018, abs(y - 0.470) - 0.470), max(abs(abs(p) - 0.800) - 0.080, abs(y - 0.900) - 0.013));
            q = min(q, max(abs(y - 0.760 - 0.200 * p * p) - 0.007, abs(p) - 0.800));
            float v = max(max(abs(p + 0.420) - 0.120 - 0.040 * sin(5.0 * y), abs(y - 0.560) - 0.230), 0.0 - max(abs(p + 0.420) - 0.030, y - 0.500 + 1.2 * abs(p + 0.420)));
            v = min(v, min(standLine(abs(p + 0.420), y, 0.110, 0.760, 0.200, 0.600) - 0.038, standLine(abs(p + 0.420), y, 0.080, 0.380, 0.090, 0.240) - 0.046));
            v = min(v, max(abs(p - 0.020) - 0.140 - 0.050 * max(0.700 - y, 0.0), abs(y - 0.600 - 0.020 * sin(16.0 * p)) - 0.160));
            v = min(v, min(min(standLine(p, y, 0.270, 0.760, 0.280, 0.580), standLine(p, y, 0.280, 0.580, 0.350, 0.560)), min(standLine(p, y, 0.400, 0.780, 0.410, 0.600), standLine(p, y, 0.410, 0.600, 0.480, 0.580))) - 0.034);
            v = min(v, max(max(abs(p - 0.640) - 0.100, abs(y - 0.750) - 0.080), 0.740 - y - 0.9 * abs(abs(p - 0.640) - 0.050)));
            float t = min(max(abs(p - 0.140) - 0.150 - 0.100 * (y - 0.100), abs(y - 0.110) - 0.110), min(standOval(p - 0.090, y - 0.230, 0.090, 0.056), standOval(p - 0.210, y - 0.230, 0.080, 0.044)));
            t = min(t, min(standOval(p + 0.180, y - 0.130, 0.070, 0.130), min(standLine(p, y, -0.170, 0.300, -0.170, 0.300) - 0.056, min(max(max(0.600 * p - 0.800 * y + 0.388, 0.894 * p + 0.447 * y + 0.004), 0.0 - 0.994 * p + 0.110 * y - 0.254), max(max(0.0 - 0.600 * p - 0.800 * y + 0.184, 0.994 * p + 0.110 * y + 0.084), 0.0 - 0.894 * p + 0.447 * y - 0.300)))));
            t = min(t, min(min(standLine(p, y, 0.560, 0.360, 0.540, 0.100), standLine(p, y, 0.560, 0.360, 0.600, 0.100)) - 0.032, min(standOval(p - 0.560, y - 0.490, 0.050, 0.056), max(abs(p - 0.570) - 0.090 - 0.100 * max(0.400 - y, 0.0), abs(y - 0.310) - 0.120))));
            d = min(min(q, v), t);
            lamp = 1.1 * (0.011 >= min(min(standLine(p, y, -0.420, 0.720, -0.420, 0.720), standLine(p, y, -0.420, 0.660, -0.420, 0.660)), min(standLine(p, y, -0.420, 0.600, -0.420, 0.600), standLine(p, y, -0.420, 0.540, -0.420, 0.540))) ? 1.0 : 0.0) + 1.0 * (0.300 >= abs(sin(24.0 * (p - 0.020))) ? 1.0 : 0.0) * (0.0 >= max(abs(p - 0.020) - 0.120, abs(y - 0.600) - 0.130) ? 1.0 : 0.0) + 1.0 * (0.300 >= abs(sin(30.0 * y)) ? 1.0 : 0.0) * (0.026 >= min(standLine(p, y, 0.270, 0.760, 0.280, 0.580), standLine(p, y, 0.400, 0.780, 0.410, 0.600)) ? 1.0 : 0.0) + 1.2 * (0.013 >= min(min(standLine(p, y, 0.590, 0.780, 0.590, 0.780), standLine(p, y, 0.640, 0.770, 0.640, 0.770)), standLine(p, y, 0.690, 0.780, 0.690, 0.780)) ? 1.0 : 0.0) + 1.0 * (0.160 >= abs(sin(22.0 * p)) ? 1.0 : 0.0) * (0.0 >= max(abs(p - 0.140) - 0.130, abs(y - 0.110) - 0.090) ? 1.0 : 0.0) + 1.0 * (0.006 >= abs(y - 0.110) ? 1.0 : 0.0) * (0.130 >= abs(p - 0.140) ? 1.0 : 0.0) + 1.2 * (0.009 >= min(standLine(p, y, -0.190, 0.310, -0.190, 0.310), standLine(p, y, -0.150, 0.310, -0.150, 0.310)) ? 1.0 : 0.0) + 1.2 * (0.012 >= min(min(standLine(p, y, -0.530, 0.800, -0.530, 0.800), standLine(p, y, -0.310, 0.780, -0.310, 0.780)), min(standLine(p, y, -0.110, 0.766, -0.110, 0.766), standLine(p, y, 0.140, 0.766, 0.140, 0.766))) ? 1.0 : 0.0);
        }
        else if (kind < 238.5)
        {
            // A beetle going home with the shopping
            float p = b < 0.5 ? x : -x;
            float q = standLine(p, y, -0.330, 0.420, -0.330, 0.420) - 0.400;
            float v = min(standOval(p - 0.330, y - 0.520, 0.250, 0.130), standOval(p - 0.330, y - 0.560, 0.200, 0.120));
            v = min(v, min(standOval(p - 0.560, y - 0.360, 0.100, 0.090), max(max(0.0 - 0.486 * p + 0.874 * y + 0.027, 0.923 * p + 0.385 * y - 0.727), 0.0 - 0.447 * p - 0.894 * y + 0.501)));
            v = min(v, min(min(standLine(p, y, 0.240, 0.480, 0.160, 0.640), standLine(p, y, 0.160, 0.640, 0.020, 0.560)), min(standLine(p, y, 0.330, 0.430, 0.200, 0.320), standLine(p, y, 0.200, 0.320, 0.080, 0.360))) - 0.026);
            v = min(v, min(min(standLine(p, y, 0.440, 0.410, 0.500, 0.200), standLine(p, y, 0.500, 0.200, 0.440, 0.010)), min(standLine(p, y, 0.540, 0.380, 0.660, 0.200), standLine(p, y, 0.660, 0.200, 0.620, 0.010))) - 0.024);
            float t = min(min(standLine(p, y, 0.880, 0.000, 0.860, 0.300), standLine(p, y, 0.820, 0.000, 0.790, 0.200)), standLine(p, y, 0.910, 0.000, 0.940, 0.220)) - 0.013;
            t = min(t, min(standLine(p, y, 0.856, 0.340, 0.856, 0.340) - 0.050, standOval(p + 0.830, y - 0.050, 0.070, 0.050)));
            d = min(min(q, v), t);
            lamp = 0.9 * (0.006 >= abs(standLine(p, y, -0.330, 0.420, -0.330, 0.420) - 0.330) ? 1.0 : 0.0) * (sin(5.0 * atan2(y - 0.420, p + 0.330)) >= 0.0 ? 1.0 : 0.0) + 0.9 * (0.006 >= abs(standLine(p, y, -0.330, 0.420, -0.330, 0.420) - 0.230) ? 1.0 : 0.0) * (sin(4.0 * atan2(y - 0.420, p + 0.330) + 1.0) >= 0.200 ? 1.0 : 0.0) + 0.9 * (0.006 >= abs(standLine(p, y, -0.330, 0.420, -0.330, 0.420) - 0.130) ? 1.0 : 0.0) * (sin(3.0 * atan2(y - 0.420, p + 0.330) + 2.0) >= 0.0 ? 1.0 : 0.0) + 1.0 * (0.0 >= min(max(max(0.0 - 0.316 * p - 0.949 * y + 0.379, 0.970 * p + 0.243 * y + 0.276), 0.0 - 0.832 * p + 0.555 * y - 0.710), min(standLine(p, y, -0.200, 0.300, -0.200, 0.300) - 0.022, standLine(p, y, -0.500, 0.300, -0.500, 0.300) - 0.026)) ? 1.0 : 0.0) + 1.0 * (0.006 >= abs(p - 0.330 - 0.2 * (y - 0.560)) ? 1.0 : 0.0) * (0.080 >= abs(y - 0.590) ? 1.0 : 0.0) + 0.9 * (0.006 >= abs(standOval(p - 0.330, y - 0.530, 0.200, 0.096)) ? 1.0 : 0.0) * (y >= 0.500 ? 1.0 : 0.0) + 1.4 * (0.017 >= standLine(p, y, 0.590, 0.370, 0.590, 0.370) ? 1.0 : 0.0) + 1.1 * (0.022 >= standLine(p, y, 0.856, 0.340, 0.856, 0.340) ? 1.0 : 0.0) + 1.0 * (0.009 >= standLine(p, y, -0.870, 0.066, -0.870, 0.066) ? 1.0 : 0.0);
        }
        else if (kind < 239.5)
        {
            // Somebody who has been asleep for a very long time and wants the bathroom
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p, y - 0.960, 0.090, 0.106), standLine(p, y, 0.0, 0.790, 0.010, 0.520) - 0.116);
            q = min(q, min(min(standLine(p, y, 0.050, 0.500, 0.140, 0.270), standLine(p, y, 0.140, 0.270, 0.130, 0.050)), min(standLine(p, y, -0.040, 0.500, -0.130, 0.280), standLine(p, y, -0.130, 0.280, -0.220, 0.060))) - 0.060);
            q = min(q, min(standOval(p - 0.180, y - 0.034, 0.090, 0.034), standOval(p + 0.170, y - 0.044, 0.090, 0.034)));
            float v = min(standLine(p, y, 0.060, 0.800, 0.400, 0.810) - 0.044, standLine(p, y, 0.040, 0.740, 0.360, 0.700) - 0.044);
            v = min(v, min(min(standLine(p, y, 0.420, 0.810, 0.490, 0.840), standLine(p, y, 0.420, 0.810, 0.500, 0.800)), min(standLine(p, y, 0.380, 0.700, 0.450, 0.730), standLine(p, y, 0.380, 0.700, 0.460, 0.690))) - 0.015);
            v = min(v, min(standLine(p, y, 0.360, 0.770, 0.350, 0.540), min(standLine(p, y, 0.350, 0.540, 0.390, 0.440), standLine(p, y, 0.390, 0.440, 0.350, 0.360))) - 0.014);
            v = min(v, min(min(standLine(p, y, -0.080, 0.940, -0.240, 0.980), standLine(p, y, -0.240, 0.980, -0.360, 0.900)), min(standLine(p, y, -0.220, 0.060, -0.420, 0.020), standLine(p, y, -0.420, 0.020, -0.560, 0.050))) - 0.014);
            float t = max(abs(p + 0.660) - 0.120 - 0.120 * exp(0.0 - 14.0 * (y - 0.700) * (y - 0.700)) + 0.040 * (y >= 0.860 ? 1.0 : 0.0), abs(y - 0.480) - 0.480);
            t = min(t, min(max(abs(p - 0.740) - 0.130, abs(y - 0.370) - 0.370), max(abs(p - 0.740) - 0.160, abs(y - 0.750) - 0.018)));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.017 >= standLine(p, y, 0.036, 0.980, 0.036, 0.980) ? 1.0 : 0.0) + 0.9 * (0.170 >= abs(sin(26.0 * y + 5.0 * p)) ? 1.0 : 0.0) * (0.0 >= min(standLine(p, y, 0.0, 0.800, 0.010, 0.520) - 0.092, min(standOval(p, y - 0.960, 0.066, 0.084), min(min(standLine(p, y, 0.050, 0.500, 0.140, 0.270), standLine(p, y, 0.140, 0.270, 0.130, 0.090)), min(standLine(p, y, -0.040, 0.500, -0.130, 0.280), standLine(p, y, -0.130, 0.280, -0.220, 0.100))) - 0.036)) ? 1.0 : 0.0) * (standLine(p, y, 0.036, 0.980, 0.036, 0.980) >= 0.034 ? 1.0 : 0.0) + 0.9 * (0.200 >= abs(sin(24.0 * p + 3.0 * y)) ? 1.0 : 0.0) * (0.024 >= min(standLine(p, y, 0.120, 0.806, 0.390, 0.810), standLine(p, y, 0.140, 0.730, 0.350, 0.700)) ? 1.0 : 0.0) + 1.2 * (0.016 >= min(standLine(p, y, -0.700, 0.830, -0.700, 0.830), standLine(p, y, -0.620, 0.830, -0.620, 0.830)) ? 1.0 : 0.0) + 1.0 * (0.200 >= abs(sin(22.0 * y)) ? 1.0 : 0.0) * (0.0 >= max(abs(p + 0.660) - 0.090, abs(y - 0.420) - 0.240) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(abs(p + 0.660) - 0.036, abs(y - 0.770) - 0.008) ? 1.0 : 0.0) + 1.0 * (0.006 >= abs(max(abs(p - 0.740) - 0.096, abs(y - 0.360) - 0.320)) ? 1.0 : 0.0) + 1.3 * (0.014 >= standLine(p, y, 0.670, 0.360, 0.670, 0.360) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p - 0.740) - 0.050, abs(y - 0.560) - 0.012) ? 1.0 : 0.0);
        }
        return float3(d, lamp, 0.0);
    }

    float3 standPart15(float kind, float x, float y, float a, float b)
    {
        float s = abs(x);
        float d = 9.0;
        float lamp = 0.0;
        if (kind < 240.5)
        {
            // A vulture, who has all day
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.060, y - 0.680, 0.150, 0.210), min(standLine(p, y, 0.000, 0.830, 0.100, 0.900) - 0.056, standLine(p, y, 0.100, 0.900, 0.150, 0.840) - 0.044));
            q = min(q, min(standOval(p - 0.170, y - 0.820, 0.066, 0.058), min(standLine(p, y, 0.210, 0.820, 0.290, 0.790) - 0.026, standLine(p, y, 0.290, 0.790, 0.296, 0.740) - 0.018)));
            q = min(q, min(standOval(p - 0.010, y - 0.820, 0.110, 0.050) - 0.014 * abs(sin(40.0 * p)), min(max(max(0.496 * p + 0.868 * y - 0.466, 0.725 * p - 0.689 * y + 0.415), 0.0 - 0.984 * p + 0.176 * y - 0.290), standLine(p, y, -0.030, 0.500, -0.020, 0.430) - 0.022)));
            float v = min(min(standLine(p, y, -0.500, 0.000, -0.440, 0.300), standLine(p, y, -0.440, 0.300, -0.480, 0.600)) - 0.046, min(standLine(p, y, -0.450, 0.340, -0.160, 0.420), standLine(p, y, -0.160, 0.420, 0.340, 0.400)) - 0.026);
            v = min(v, min(min(standLine(p, y, -0.480, 0.580, -0.640, 0.820), standLine(p, y, -0.480, 0.580, -0.420, 0.880)), min(standLine(p, y, -0.560, 0.700, -0.720, 0.700), min(standLine(p, y, -0.440, 0.740, -0.330, 0.900), standLine(p, y, -0.450, 0.200, -0.680, 0.340)))) - 0.018);
            v = min(v, min(standLine(p, y, 0.200, 0.400, 0.300, 0.520), min(standLine(p, y, 0.340, 0.400, 0.420, 0.340), standLine(p, y, -0.680, 0.340, -0.740, 0.460))) - 0.014);
            float t = max(abs(standOval(p - 0.540, y - 0.020, 0.210, 0.210)) - 0.022, 0.0 - y);
            t = min(t, max(abs(standOval(p - 0.540, y - 0.020, 0.110, 0.140)) - 0.018, 0.0 - y));
            t = min(t, min(min(standOval(p - 0.800, y - 0.070, 0.066, 0.056), max(abs(p - 0.800) - 0.034, abs(y - 0.024) - 0.024)), min(standLine(p, y, 0.330, 0.050, 0.760, 0.050) - 0.013, standOval(p - 0.500, y - 0.950, 0.140, 0.140))));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.014 >= standLine(p, y, 0.184, 0.836, 0.184, 0.836) ? 1.0 : 0.0) + 1.0 * (0.300 >= abs(sin(30.0 * p)) ? 1.0 : 0.0) * (0.020 >= abs(y - 0.822) ? 1.0 : 0.0) * (0.090 >= abs(p) ? 1.0 : 0.0) + 0.9 * (0.120 >= abs(sin(15.0 * (y - 0.3 * p))) ? 1.0 : 0.0) * (0.0 >= standOval(p + 0.080, y - 0.650, 0.100, 0.150) ? 1.0 : 0.0) + 1.2 * (0.014 >= min(standLine(p, y, 0.824, 0.080, 0.824, 0.080), standLine(p, y, 0.776, 0.080, 0.776, 0.080)) ? 1.0 : 0.0) + 1.0 * (0.007 >= abs(standOval(p - 0.500, y - 0.950, 0.112, 0.112)) ? 1.0 : 0.0) + 0.9 * (0.0 >= max(abs(p - 0.270) - 0.028, abs(y - 0.800) - 0.005) ? 1.0 : 0.0);
        }
        else if (kind < 241.5)
        {
            // The beach, which is open, and which they say is perfectly safe
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p + 0.480) - 0.150, abs(y - 0.560) - 0.022), max(abs(p + 0.610) - 0.018, abs(y - 0.700) - 0.160));
            q = min(q, min(standLine(abs(p + 0.480), y, 0.120, 0.550, 0.190, -0.050), max(abs(p + 0.480) - 0.150, min(abs(y - 0.180), abs(y - 0.360)))) - 0.014);
            float v = min(standLine(p, y, -0.500, 0.640, -0.520, 0.820) - 0.066, standOval(p + 0.500, y - 0.940, 0.056, 0.064));
            v = min(v, min(min(standLine(p, y, -0.480, 0.620, -0.330, 0.620), standLine(p, y, -0.330, 0.620, -0.320, 0.440)) - 0.036, max(standOval(p + 0.500, y - 0.990, 0.110, 0.026), 0.970 - y)));
            v = min(v, min(min(standLine(p, y, -0.480, 0.830, -0.380, 0.900), standLine(p, y, -0.380, 0.900, -0.440, 0.950)) - 0.024, max(max(abs(p + 0.480) - 0.260, y - 1.200 + 2.0 * (p + 0.480) * (p + 0.480)), 1.080 - y + 0.030 * abs(sin(24.0 * p)))));
            v = min(v, standLine(p, y, -0.600, 0.600, -0.560, 1.160) - 0.011);
            float t = max(max(max(0.000 * p - 1.000 * y - 0.020, 0.982 * p + 0.187 * y - 0.370), 0.0 - 0.759 * p + 0.651 * y - 0.033), 0.200 - standLine(p, y, 0.440, 0.220, 0.440, 0.220));
            t = min(t, min(max(standOval(p - 0.720, y - 0.010, 0.080, 0.080), 0.0 - y), min(standLine(p, y, 0.720, 0.130, 0.720, 0.130) - 0.050, standLine(p, y, 0.760, 0.040, 0.830, 0.240) - 0.026)));
            t = min(t, max(abs(y - 0.010 - 0.014 * sin(14.0 * p)) - 0.014, abs(p) - 0.900));
            b = min(max(abs(y - 0.780 - 0.050 * abs(sin(14.0 * (p - 0.440)))) - 0.016, abs(p - 0.440) - 0.200), max(abs(y - 0.950 - 0.040 * abs(sin(18.0 * (p - 0.660)))) - 0.014, abs(p - 0.660) - 0.160));
            d = min(min(q, v), min(t, b));
            lamp = 1.2 * (0.0 >= min(max(abs(p + 0.506) - 0.036, abs(y - 0.740) - 0.011), max(abs(p + 0.506) - 0.011, abs(y - 0.740) - 0.036)) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p + 0.480) - 0.032, abs(y - 0.950) - 0.010) ? 1.0 : 0.0) + 1.0 * (0.350 >= abs(sin(22.0 * p + 0.6)) ? 1.0 : 0.0) * (0.0 >= max(abs(p + 0.480) - 0.200, y - 1.180 + 2.4 * (p + 0.480) * (p + 0.480)) ? 1.0 : 0.0) * (y >= 1.100 ? 1.0 : 0.0) + 1.3 * (0.009 >= min(standLine(p, y, 0.704, 0.140, 0.704, 0.140), standLine(p, y, 0.740, 0.140, 0.740, 0.140)) ? 1.0 : 0.0) + 0.9 * (0.006 >= abs(p - 0.140 - 0.4 * (y - 0.140)) ? 1.0 : 0.0) * (0.080 >= abs(y - 0.130) ? 1.0 : 0.0) + 1.0 * (0.005 >= abs(max(abs(p + 0.480) - 0.120, abs(y - 0.270) - 0.060)) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(abs(p + 0.480) - 0.080, abs(y - 0.270) - 0.010) ? 1.0 : 0.0);
        }
        else if (kind < 242.5)
        {
            // A policeman, holding up everything for five small ones and their mother
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p + 0.040) - 0.110 - 0.060 * max(0.560 - y, 0.0), abs(y - 0.600) - 0.200), standOval(p + 0.040, y - 0.900, 0.076, 0.086));
            q = min(q, min(max(standOval(p + 0.040, y - 0.950, 0.088, 0.140), 0.940 - y), max(abs(p + 0.040) - 0.112, abs(y - 0.944) - 0.012)));
            q = min(q, min(standLine(abs(p + 0.040), y, 0.060, 0.420, 0.070, 0.050) - 0.052, standOval(abs(p + 0.040) - 0.100, y - 0.034, 0.080, 0.034)));
            float v = min(min(standLine(p, y, 0.050, 0.750, 0.240, 0.780), standLine(p, y, 0.240, 0.780, 0.290, 0.940)) - 0.042, min(standOval(p - 0.300, y - 1.020, 0.050, 0.060), min(standLine(p, y, 0.280, 1.050, 0.270, 1.110), min(standLine(p, y, 0.300, 1.060, 0.302, 1.126), standLine(p, y, 0.322, 1.050, 0.334, 1.110))) - 0.012));
            v = min(v, min(standLine(p, y, -0.130, 0.750, -0.330, 0.720) - 0.042, standOval(p + 0.390, y - 0.720, 0.056, 0.036)));
            float t = min(standOval(p + 0.400, y - 0.120, 0.110, 0.070), min(standLine(p, y, -0.480, 0.150, -0.500, 0.260) - 0.030, min(standLine(p, y, -0.510, 0.290, -0.510, 0.290) - 0.044, standLine(p, y, -0.550, 0.284, -0.600, 0.274) - 0.014)));
            t = min(t, min(max(max(0.0 - 1.000 * p + 0.000 * y - 0.310, 0.781 * p - 0.625 * y + 0.298), 0.0 - 0.447 * p + 0.894 * y - 0.273), standLine(abs(p + 0.400), y, 0.030, 0.060, 0.034, 0.000) - 0.011));
            b = max(min(standOval(p - 0.375 - 0.150 * floor((p - 0.300) / 0.150), y - 0.050, 0.050, 0.036), min(standLine(p - 0.150 * floor((p - 0.300) / 0.150), y, 0.340, 0.104, 0.340, 0.104) - 0.026, standLine(p - 0.150 * floor((p - 0.300) / 0.150), y, 0.320, 0.100, 0.304, 0.096) - 0.008)), abs(p - 0.600) - 0.300);
            d = min(min(q, v), min(t, b));
            lamp = 1.2 * (0.011 >= standLine(abs(p + 0.040), y, 0.028, 0.906, 0.028, 0.906) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(abs(p + 0.040) - 0.030, abs(y - 0.864) - 0.007) ? 1.0 : 0.0) + 1.3 * (0.024 >= standLine(p, y, -0.040, 1.010, -0.040, 1.010) ? 1.0 : 0.0) + 1.1 * (0.012 >= min(min(standLine(p, y, -0.040, 0.740, -0.040, 0.740), standLine(p, y, -0.040, 0.660, -0.040, 0.660)), min(standLine(p, y, -0.040, 0.580, -0.040, 0.580), standLine(p, y, -0.040, 0.500, -0.040, 0.500))) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(abs(p + 0.040) - 0.120, abs(y - 0.540) - 0.012) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p - 0.262) - 0.036, abs(y - 0.880) - 0.024) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p + 0.300) - 0.022, abs(y - 0.726) - 0.036) ? 1.0 : 0.0) + 1.2 * (0.009 >= standLine(p, y, -0.518, 0.300, -0.518, 0.300) ? 1.0 : 0.0) + 0.9 * (0.006 >= abs(standOval(p + 0.380, y - 0.126, 0.056, 0.030)) ? 1.0 : 0.0) + 1.1 * (0.007 >= standLine(p - 0.150 * floor((p - 0.300) / 0.150), y, 0.334, 0.108, 0.334, 0.108) ? 1.0 : 0.0) * (0.300 >= abs(p - 0.600) ? 1.0 : 0.0);
        }
        else if (kind < 243.5)
        {
            // A trombone, and the people who sit in front of it
            float p = b < 0.5 ? x : -x;
            float q = min(standLine(p, y, -0.330, 0.700, -0.360, 0.420) - 0.106, standOval(p + 0.300, y - 0.910, 0.080, 0.090));
            q = min(q, min(min(standLine(p, y, -0.350, 0.380, -0.290, 0.200), standLine(p, y, -0.290, 0.200, -0.290, 0.040)), min(standLine(p, y, -0.390, 0.380, -0.440, 0.200), standLine(p, y, -0.440, 0.200, -0.450, 0.040))) - 0.052);
            q = min(q, min(standOval(p + 0.250, y - 0.032, 0.080, 0.032), min(standOval(p + 0.420, y - 0.032, 0.080, 0.032), max(standOval(p + 0.310, y - 0.980, 0.090, 0.050), 0.970 - y))));
            float v = min(max(abs(y - 0.860) - 0.013, max(p - 0.560, 0.0 - p - 0.230)), max(abs(y - 0.760) - 0.013, max(p - 0.560, 0.0 - p - 0.060)));
            v = min(v, min(max(abs(standLine(p, y, 0.560, 0.810, 0.560, 0.810) - 0.050) - 0.014, 0.550 - p), max(abs(standLine(p, y, -0.060, 0.810, -0.060, 0.810) - 0.050) - 0.014, p + 0.050)));
            v = min(v, max(max(abs(y - 0.960) - 0.012 - 0.100 * exp(9.0 * (p - 0.330)), p - 0.330), 0.0 - p - 0.500));
            v = min(v, min(min(standLine(p, y, -0.310, 0.720, -0.180, 0.660), standLine(p, y, -0.180, 0.660, -0.110, 0.800)), min(standLine(p, y, -0.300, 0.750, 0.000, 0.660), standLine(p, y, 0.000, 0.660, 0.180, 0.780))) - 0.036);
            float t = min(min(standOval(p - 0.340, y - 0.300, 0.070, 0.080), standOval(p - 0.340, y - 0.110, 0.100, 0.140)), min(standOval(p - 0.560, y - 0.340, 0.070, 0.080), standOval(p - 0.560, y - 0.130, 0.100, 0.160)));
            t = min(t, min(min(standOval(p - 0.780, y - 0.290, 0.070, 0.080), standOval(p - 0.780, y - 0.100, 0.100, 0.130)), min(standLine(abs(p - 0.560), y, 0.070, 0.220, 0.130, 0.400), min(standLine(abs(p - 0.340), y, 0.070, 0.180, 0.110, 0.340), standLine(abs(p - 0.780), y, 0.070, 0.170, 0.110, 0.330))) - 0.022));
            t = min(t, min(standLine(p, y, -0.740, 0.000, -0.740, 0.520) - 0.012, max(abs(p + 0.740) - 0.110, abs(y - 0.600) - 0.080)));
            d = min(min(q, v), t);
            lamp = 1.2 * (0.012 >= standLine(p, y, -0.262, 0.930, -0.262, 0.930) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(max(0.000 * p + 1.000 * y - 0.780, 0.991 * p - 0.135 * y + 0.373), 0.0 - 0.987 * p - 0.161 * y - 0.206) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p - 0.316) - 0.010, abs(y - 0.960) - 0.076) ? 1.0 : 0.0) + 0.9 * (0.005 >= abs(y - 0.860) ? 1.0 : 0.0) * (0.360 >= abs(p - 0.180) ? 1.0 : 0.0) + 0.9 * (0.005 >= abs(y - 0.760) ? 1.0 : 0.0) * (0.280 >= abs(p - 0.260) ? 1.0 : 0.0) + 1.2 * (0.010 >= min(min(standLine(abs(p - 0.340), y, 0.026, 0.310, 0.026, 0.310), standLine(abs(p - 0.560), y, 0.026, 0.350, 0.026, 0.350)), standLine(abs(p - 0.780), y, 0.026, 0.300, 0.026, 0.300)) ? 1.0 : 0.0) + 1.0 * (0.300 >= abs(sin(40.0 * y)) ? 1.0 : 0.0) * (0.0 >= max(abs(p + 0.740) - 0.086, abs(y - 0.600) - 0.058) ? 1.0 : 0.0) + 1.2 * (0.008 >= min(min(standLine(p, y, 0.420, 0.980, 0.520, 1.010), standLine(p, y, 0.420, 0.940, 0.530, 0.940)), standLine(p, y, 0.410, 1.020, 0.480, 1.080)) ? 1.0 : 0.0);
        }
        else if (kind < 244.5)
        {
            // A sheep half way over a gate, being counted
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.160, y - 0.800, 0.260, 0.170), min(min(standOval(p + 0.360, y - 0.820, 0.110, 0.110), standOval(p + 0.200, y - 0.930, 0.130, 0.080)), min(standOval(p - 0.040, y - 0.860, 0.110, 0.110), standOval(p + 0.120, y - 0.680, 0.150, 0.080))));
            q = min(q, min(standOval(p - 0.180, y - 0.950, 0.100, 0.070), min(standOval(p - 0.120, y - 1.020, 0.070, 0.050), standLine(p, y, 0.110, 0.990, 0.030, 0.930) - 0.026)));
            q = min(q, min(min(standLine(p, y, 0.000, 0.740, 0.170, 0.680), standLine(p, y, 0.030, 0.780, 0.220, 0.760)), min(standLine(p, y, -0.330, 0.700, -0.480, 0.560), standLine(p, y, -0.270, 0.670, -0.420, 0.500))) - 0.026);
            float v = min(max(abs(p) - 0.440, min(min(abs(y - 0.480), abs(y - 0.350)), min(abs(y - 0.220), abs(y - 0.090))) - 0.018), max(abs(abs(p) - 0.440) - 0.034, abs(y - 0.280) - 0.280));
            v = min(v, max(standLine(p, y, -0.440, 0.090, 0.440, 0.480) - 0.016, abs(p) - 0.440));
            float t = min(standOval(p - 0.780, y - 0.270, 0.170, 0.130), min(standOval(p - 0.860, y - 0.340, 0.080, 0.080), standOval(p - 0.640, y - 0.350, 0.070, 0.056)));
            t = min(t, min(min(standLine(p, y, 0.680, 0.200, 0.680, 0.000), standLine(p, y, 0.740, 0.180, 0.740, 0.000)), min(standLine(p, y, 0.840, 0.200, 0.840, 0.000), standLine(p, y, 0.890, 0.200, 0.890, 0.000))) - 0.018);
            t = min(t, min(standOval(p + 0.790, y - 0.240, 0.160, 0.120), standOval(p + 0.640, y - 0.300, 0.070, 0.056)));
            t = min(t, min(min(standLine(p, y, -0.880, 0.160, -0.880, 0.000), standLine(p, y, -0.820, 0.150, -0.820, 0.000)), min(standLine(p, y, -0.740, 0.160, -0.740, 0.000), standLine(p, y, -0.690, 0.160, -0.690, 0.000))) - 0.018);
            d = min(min(q, v), t);
            lamp = 1.4 * (0.013 >= standLine(p, y, 0.190, 0.970, 0.190, 0.970) ? 1.0 : 0.0) + 1.1 * (0.007 >= abs(standLine(p, y, -0.330, 0.830, -0.330, 0.830) - 0.050) ? 1.0 : 0.0) + 1.1 * (0.007 >= abs(standLine(p, y, -0.180, 0.880, -0.180, 0.880) - 0.050) ? 1.0 : 0.0) + 1.1 * (0.007 >= abs(standLine(p, y, -0.040, 0.820, -0.040, 0.820) - 0.050) ? 1.0 : 0.0) + 1.1 * (0.007 >= abs(standLine(p, y, -0.200, 0.740, -0.200, 0.740) - 0.050) ? 1.0 : 0.0) + 1.3 * (0.012 >= standLine(p, y, 0.650, 0.360, 0.650, 0.360) ? 1.0 : 0.0) + 1.3 * (0.012 >= standLine(p, y, -0.630, 0.310, -0.630, 0.310) ? 1.0 : 0.0) + 1.0 * (0.007 >= abs(standLine(p, y, 0.780, 0.280, 0.780, 0.280) - 0.056) ? 1.0 : 0.0) + 1.0 * (0.007 >= abs(standLine(p, y, -0.800, 0.240, -0.800, 0.240) - 0.052) ? 1.0 : 0.0) + 0.8 * (0.007 >= abs(y - 0.480) ? 1.0 : 0.0) * (0.390 >= abs(p) ? 1.0 : 0.0) + 0.8 * (0.007 >= abs(y - 0.220) ? 1.0 : 0.0) * (0.390 >= abs(p) ? 1.0 : 0.0);
        }
        else if (kind < 245.5)
        {
            // Somebody with a metal detector, and what is under the sand
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.260, y - 0.930, 0.090, 0.100), max(max(abs(p + 0.250) - 0.120, abs(y - 0.980) - 0.014), max(abs(p + 0.260) - 0.090, abs(y - 1.010) - 0.040)));
            q = min(q, min(standLine(p, y, -0.280, 0.760, -0.320, 0.500) - 0.110, standOval(p + 0.420, y - 0.660, 0.100, 0.140)));
            q = min(q, min(min(standLine(p, y, -0.270, 0.440, -0.160, 0.240), standLine(p, y, -0.160, 0.240, -0.180, 0.030)), min(standLine(p, y, -0.350, 0.440, -0.420, 0.230), standLine(p, y, -0.420, 0.230, -0.530, 0.040))) - 0.050);
            q = min(q, min(standOval(p + 0.130, y - 0.030, 0.090, 0.034), standOval(p + 0.490, y - 0.030, 0.090, 0.034)));
            q = min(q, max(abs(standOval(p + 0.260, y - 0.960, 0.110, 0.120)) - 0.016, 0.960 - y));
            float v = min(standLine(p, y, -0.220, 0.780, -0.080, 0.620), standLine(p, y, -0.080, 0.620, 0.100, 0.660)) - 0.038;
            v = min(v, min(standLine(p, y, 0.020, 0.740, 0.520, 0.110) - 0.018, standOval(p - 0.540, y - 0.070, 0.170, 0.044)));
            v = min(v, min(max(abs(p - 0.090) - 0.044, abs(y - 0.690) - 0.040), standOval(p + 0.280, y - 0.910, 0.034, 0.050)));
            float t = min(max(abs(p - 0.820) - 0.080, abs(y - 0.080) - 0.080), standOval(p - 0.820, y - 0.170, 0.080, 0.044));
            t = min(t, min(standLine(p, y, -0.800, 0.020, -0.740, 0.420) - 0.014, min(standLine(p, y, -0.780, 0.440, -0.690, 0.424) - 0.016, standOval(p + 0.800, y - 0.040, 0.054, 0.090))));
            t = min(t, standOval(p + 0.780, y + 0.010, 0.170, 0.060));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.013 >= standLine(p, y, -0.220, 0.930, -0.220, 0.930) ? 1.0 : 0.0) + 1.0 * (0.007 >= abs(y - 0.976) ? 1.0 : 0.0) * (0.084 >= abs(p + 0.260) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(abs(p + 0.400) - 0.040, abs(abs(y - 0.660) - 0.050) - 0.007) ? 1.0 : 0.0) + 1.4 * (0.0 >= max(abs(p - 0.090) - 0.024, abs(y - 0.700) - 0.018) ? 1.0 : 0.0) + 1.1 * (0.007 >= abs(standOval(p - 0.540, y - 0.070, 0.120, 0.024)) ? 1.0 : 0.0) + 1.2 * (0.240 >= abs(sin(30.0 * standLine(p, y, 0.540, 0.080, 0.540, 0.080))) ? 1.0 : 0.0) * (0.070 >= abs(standLine(p, y, 0.540, 0.080, 0.540, 0.080) - 0.280) ? 1.0 : 0.0) * (y >= 0.110 ? 1.0 : 0.0) * (0.300 * max(y, 0.0) + 0.060 >= abs(p - 0.540) ? 1.0 : 0.0) + 1.1 * (0.0 >= max(abs(p - 0.820) - 0.050, abs(y - 0.120) - 0.006) ? 1.0 : 0.0) + 1.3 * (0.0 >= max(abs(p - 0.820) - 0.016, abs(y - 0.100) - 0.022) ? 1.0 : 0.0);
        }
        else if (kind < 246.5)
        {
            // An anteater, and what it has come for
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.130, y - 0.520, 0.350, 0.200), standOval(p + 0.280, y - 0.480, 0.210, 0.200));
            q = min(q, min(standLine(p, y, 0.130, 0.560, 0.330, 0.560) - 0.100, min(max(max(0.0 - 1.000 * p + 0.000 * y + 0.300, 0.0 - 0.415 * p - 0.910 * y + 0.543), 0.665 * p + 0.747 * y - 0.692), standLine(p, y, 0.560, 0.390, 0.780, 0.240) - 0.030)));
            q = min(q, min(standOval(p - 0.260, y - 0.660, 0.040, 0.044), min(standLine(p, y, 0.080, 0.440, 0.120, 0.060), standLine(p, y, -0.020, 0.420, -0.060, 0.060)) - 0.062));
            q = min(q, min(min(standLine(p, y, -0.300, 0.400, -0.260, 0.060), standLine(p, y, -0.400, 0.400, -0.440, 0.060)) - 0.066, min(min(standOval(p - 0.150, y - 0.034, 0.090, 0.036), standOval(p + 0.030, y - 0.034, 0.090, 0.036)), min(standOval(p + 0.230, y - 0.034, 0.090, 0.036), standOval(p + 0.410, y - 0.034, 0.090, 0.036)))));
            float v = min(standOval(p + 0.680, y - 0.520, 0.260, 0.170), min(max(max(0.0 - 0.029 * p + 1.000 * y - 0.666, 0.0 - 0.996 * p - 0.091 * y - 0.838), 0.832 * p - 0.555 * y + 0.827), max(max(0.0 - 0.196 * p + 0.981 * y - 0.588, 0.0 - 0.876 * p - 0.483 * y - 0.585), 0.839 * p - 0.544 * y + 0.692)));
            float t = min(max(max(0.000 * p - 1.000 * y - 0.000, 0.923 * p + 0.385 * y - 0.905), 0.0 - 0.832 * p + 0.555 * y + 0.599), min(standLine(p, y, 0.780, 0.240, 0.850, 0.200) - 0.010, standOval(p - 0.850, y - 0.040, 0.140, 0.070)));
            t = min(t, min(min(standLine(p, y, 0.560, 0.050, 0.560, 0.050), standLine(p, y, 0.600, 0.056, 0.600, 0.056)), min(standLine(p, y, 0.640, 0.046, 0.640, 0.046), min(standLine(p, y, 0.420, 0.050, 0.420, 0.050), min(standLine(p, y, 0.460, 0.056, 0.460, 0.056), standLine(p, y, 0.500, 0.046, 0.500, 0.046))))) - 0.024);
            d = min(min(q, v), t);
            lamp = 1.4 * (0.015 >= standLine(p, y, 0.380, 0.560, 0.380, 0.560) ? 1.0 : 0.0) + 1.1 * (0.014 >= abs(p + 0.10 - 0.900 * (y - 0.560)) ? 1.0 : 0.0) * (0.120 >= abs(y - 0.560) ? 1.0 : 0.0) + 1.1 * (0.009 >= abs(p + 0.03 - 0.900 * (y - 0.560)) ? 1.0 : 0.0) * (0.120 >= abs(y - 0.540) ? 1.0 : 0.0) + 0.9 * (0.170 >= abs(sin(26.0 * (y + 0.25 * p))) ? 1.0 : 0.0) * (0.0 >= standOval(p + 0.690, y - 0.500, 0.200, 0.120) ? 1.0 : 0.0) + 1.0 * (0.007 >= standLine(p, y, 0.780, 0.236, 0.846, 0.200) ? 1.0 : 0.0) + 1.3 * (0.010 >= min(min(standLine(p, y, 0.560, 0.050, 0.560, 0.050), standLine(p, y, 0.600, 0.056, 0.600, 0.056)), min(standLine(p, y, 0.420, 0.050, 0.420, 0.050), standLine(p, y, 0.460, 0.056, 0.460, 0.056))) ? 1.0 : 0.0) + 1.2 * (0.012 >= min(min(standLine(p, y, 0.880, 0.150, 0.880, 0.150), standLine(p, y, 0.840, 0.100, 0.840, 0.100)), min(standLine(p, y, 0.910, 0.090, 0.910, 0.090), standLine(p, y, 0.870, 0.050, 0.870, 0.050))) ? 1.0 : 0.0);
        }
        else if (kind < 247.5)
        {
            // A bull, being careful, with a shelf of china at either end of him
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.060, y - 0.520, 0.360, 0.200), min(standOval(p - 0.180, y - 0.620, 0.220, 0.200), standOval(p + 0.280, y - 0.510, 0.170, 0.180)));
            q = min(q, min(standOval(p - 0.470, y - 0.620, 0.120, 0.150), standOval(p - 0.500, y - 0.490, 0.084, 0.070)));
            q = min(q, min(min(standLine(p, y, 0.560, 0.720, 0.680, 0.760), standLine(p, y, 0.680, 0.760, 0.700, 0.900)), min(standLine(p, y, 0.380, 0.730, 0.280, 0.800), standLine(p, y, 0.280, 0.800, 0.290, 0.930))) - 0.026);
            q = min(q, min(min(standLine(p, y, 0.240, 0.440, 0.260, 0.050), standLine(p, y, 0.100, 0.420, 0.080, 0.050)), min(standLine(p, y, -0.300, 0.440, -0.290, 0.050), standLine(p, y, -0.400, 0.440, -0.430, 0.050))) - 0.056);
            q = min(q, min(min(standLine(p, y, -0.430, 0.600, -0.540, 0.700), standLine(p, y, -0.540, 0.700, -0.520, 0.860)) - 0.018, standOval(p + 0.510, y - 0.890, 0.040, 0.056)));
            float v = min(max(abs(p - 0.830) - 0.170, min(abs(y - 0.240), min(abs(y - 0.520), abs(y - 0.020))) - 0.018), max(abs(abs(p - 0.830) - 0.160) - 0.014, abs(y - 0.260) - 0.260));
            v = min(v, min(max(abs(p + 0.800) - 0.180, min(abs(y - 0.240), min(abs(y - 0.520), abs(y - 0.020))) - 0.018), max(abs(abs(p + 0.800) - 0.170) - 0.014, abs(y - 0.260) - 0.260)));
            float t = min(min(standOval(p - 0.760, y - 0.580, 0.050, 0.050), standOval(p - 0.900, y - 0.600, 0.056, 0.070)), min(standOval(p - 0.780, y - 0.310, 0.050, 0.060), standOval(p - 0.900, y - 0.300, 0.050, 0.050)));
            t = min(t, min(min(standOval(p + 0.740, y - 0.590, 0.056, 0.060), standOval(p + 0.880, y - 0.580, 0.050, 0.050)), min(standOval(p + 0.860, y - 0.310, 0.060, 0.060), standOval(p + 0.720, y - 0.300, 0.046, 0.050))));
            t = min(t, min(standOval(p + 0.020, y - 0.760, 0.080, 0.056), max(abs(p + 0.020) - 0.130, abs(y - 0.716) - 0.012)));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.015 >= min(standLine(p, y, 0.430, 0.650, 0.430, 0.650), standLine(p, y, 0.530, 0.650, 0.530, 0.650)) ? 1.0 : 0.0) + 1.2 * (0.009 >= abs(standLine(p, y, 0.500, 0.440, 0.500, 0.440) - 0.036) ? 1.0 : 0.0) * (0.460 >= y ? 1.0 : 0.0) + 1.1 * (0.0 >= max(abs(p + 0.020) - 0.050, abs(y - 0.760) - 0.007) ? 1.0 : 0.0) + 1.1 * (0.008 >= abs(y - 0.580) ? 1.0 : 0.0) * (0.036 >= min(abs(p - 0.760), min(abs(p - 0.900), min(abs(p + 0.740), abs(p + 0.880)))) ? 1.0 : 0.0) + 1.1 * (0.008 >= abs(y - 0.310) ? 1.0 : 0.0) * (0.034 >= min(abs(p - 0.780), min(abs(p - 0.900), min(abs(p + 0.860), abs(p + 0.720)))) ? 1.0 : 0.0) + 0.8 * (0.006 >= abs(y - 0.236) ? 1.0 : 0.0) * (0.150 >= min(abs(p - 0.830), abs(p + 0.800)) ? 1.0 : 0.0) + 0.8 * (0.006 >= abs(y - 0.516) ? 1.0 : 0.0) * (0.150 >= min(abs(p - 0.830), abs(p + 0.800)) ? 1.0 : 0.0);
        }
        else if (kind < 248.5)
        {
            // Somebody on a spring, out of a box
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p) - 0.260, abs(y - 0.210) - 0.210), max(max(0.707 * p + 0.707 * y - 0.099, 0.610 * p + 0.793 * y - 0.166), 0.0 - 0.625 * p - 0.781 * y + 0.150));
            q = min(q, standLine(p, y, -0.270, 0.420, -0.560, 0.660) - 0.026);
            float v = max(abs(p - 0.040 * sin(9.0 * y)) - 0.120, abs(y - 0.560) - 0.160) + 0.030 * abs(sin(38.0 * y));
            v = min(v, min(max(abs(p - 0.020) - 0.150 + 0.300 * (y - 0.700), abs(y - 0.760) - 0.080), standOval(p - 0.020, y - 0.940, 0.130, 0.140)));
            v = min(v, min(min(standLine(p, y, -0.080, 0.780, -0.290, 0.720), standLine(p, y, -0.290, 0.720, -0.400, 0.900)), min(standLine(p, y, 0.120, 0.780, 0.320, 0.740), standLine(p, y, 0.320, 0.740, 0.430, 0.920))) - 0.040);
            v = min(v, min(min(standLine(p, y, -0.410, 0.930, -0.410, 0.930), standLine(p, y, 0.440, 0.950, 0.440, 0.950)) - 0.050, min(max(max(0.447 * p - 0.894 * y + 0.944, 0.460 * p + 0.888 * y - 0.946), 0.0 - 0.800 * p - 0.600 * y + 0.512), max(max(0.0 - 0.447 * p - 0.894 * y + 0.962, 0.0 - 0.460 * p + 0.888 * y - 0.927), 0.800 * p - 0.600 * y + 0.480))));
            v = min(v, min(max(max(0.000 * p - 1.000 * y + 1.040, 0.953 * p + 0.303 * y - 0.411), 0.0 - 0.926 * p + 0.379 * y - 0.449), min(standLine(p, y, -0.270, 1.200, -0.270, 1.200), min(standLine(p, y, 0.310, 1.200, 0.310, 1.200), standLine(p, y, 0.030, 1.270, 0.030, 1.270))) - 0.030));
            float t = min(min(max(abs(p - 0.620) - 0.080, abs(y - 0.080) - 0.080), max(abs(p - 0.790) - 0.080, abs(y - 0.080) - 0.080)), max(abs(p - 0.700) - 0.080, abs(y - 0.250) - 0.080));
            t = min(t, min(standOval(p + 0.720, y - 0.160, 0.110, 0.130), min(standLine(p, y, -0.720, 0.360, -0.720, 0.360) - 0.090, min(standLine(p, y, -0.800, 0.440, -0.800, 0.440), standLine(p, y, -0.640, 0.440, -0.640, 0.440)) - 0.036)));
            t = min(t, min(standLine(p, y, -0.640, 0.240, -0.560, 0.330), min(standLine(p, y, -0.780, 0.060, -0.840, 0.030), standLine(p, y, -0.660, 0.060, -0.600, 0.030))) - 0.036);
            d = min(min(q, v), t);
            lamp = 1.4 * (0.016 >= min(standLine(p, y, -0.030, 0.970, -0.030, 0.970), standLine(p, y, 0.070, 0.970, 0.070, 0.970)) ? 1.0 : 0.0) + 1.2 * (0.007 >= abs(standOval(p - 0.020, y - 0.900, 0.070, 0.046)) ? 1.0 : 0.0) * (0.900 >= y ? 1.0 : 0.0) + 1.3 * (0.014 >= standLine(p, y, 0.020, 0.930, 0.020, 0.930) ? 1.0 : 0.0) + 1.2 * (0.010 >= abs(abs(p) + abs(y - 0.210) - 0.120) ? 1.0 : 0.0) + 1.0 * (0.007 >= abs(max(abs(p), abs(y - 0.210)) - 0.176) ? 1.0 : 0.0) + 0.9 * (0.170 >= abs(sin(19.0 * y)) ? 1.0 : 0.0) * (0.130 >= abs(y - 0.560) ? 1.0 : 0.0) * (0.090 >= abs(p - 0.040 * sin(9.0 * y)) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p - 0.620) - 0.026, abs(y - 0.080) - 0.030) ? 1.0 : 0.0) + 1.2 * (0.030 >= standLine(p, y, 0.790, 0.080, 0.790, 0.080) ? 1.0 : 0.0) + 1.2 * (0.008 >= abs(abs(p - 0.700) + abs(y - 0.250) - 0.034) ? 1.0 : 0.0) + 1.3 * (0.011 >= min(standLine(p, y, -0.750, 0.376, -0.750, 0.376), standLine(p, y, -0.690, 0.376, -0.690, 0.376)) ? 1.0 : 0.0) + 1.2 * (0.012 >= min(standLine(p, y, 0.020, 0.800, 0.020, 0.800), standLine(p, y, 0.020, 0.740, 0.020, 0.740)) ? 1.0 : 0.0);
        }
        else if (kind < 249.5)
        {
            // A clock with somebody in, coming out to say so
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p) - 0.270, abs(y - 0.660) - 0.200), max(max(0.740 * abs(p) + 0.670 * (y - 1.130), 0.830 - y), abs(p) - 0.420));
            q = min(q, min(standOval(p + 0.220, y - 0.480, 0.110, 0.070), min(standOval(p - 0.220, y - 0.480, 0.110, 0.070), standOval(p, y - 0.450, 0.120, 0.070))));
            q = min(q, min(min(standOval(p, y - 1.170, 0.080, 0.070), standOval(p + 0.110, y - 1.110, 0.090, 0.046)), standOval(p - 0.110, y - 1.110, 0.090, 0.046)));
            float v = min(min(standLine(p, y, -0.120, 0.460, -0.120, 0.180), standLine(p, y, 0.120, 0.460, 0.120, 0.060)), standLine(p, y, 0.000, 0.460, 0.030, 0.250)) - 0.010;
            v = min(v, min(standOval(p + 0.120, y - 0.140, 0.036, 0.080), min(standOval(p - 0.120, y - 0.030, 0.036, 0.080), standLine(p, y, 0.034, 0.220, 0.034, 0.220) - 0.056)));
            float t = min(standLine(p, y, 0.100, 0.870, 0.480, 0.870) - 0.014, min(standOval(p - 0.500, y - 0.940, 0.110, 0.070), min(standLine(p, y, 0.590, 1.000, 0.590, 1.000) - 0.052, max(max(0.0 - 1.000 * p + 0.000 * y + 0.620, 0.179 * p - 0.984 * y + 0.853), 0.263 * p + 0.965 * y - 1.157))));
            t = min(t, min(max(max(0.359 * p + 0.933 * y - 1.050, 0.0 - 0.940 * p - 0.342 * y + 0.627), 0.555 * p - 0.832 * y + 0.560), min(standLine(p, y, -0.660, 0.000, -0.660, 0.500) - 0.110, standLine(p, y, -0.660, 0.720, -0.660, 0.720) - 0.084)));
            t = min(t, min(min(standLine(p, y, -0.720, 0.560, -0.820, 0.660), standLine(p, y, -0.820, 0.660, -0.740, 0.740)), min(standLine(p, y, -0.600, 0.560, -0.500, 0.660), standLine(p, y, -0.500, 0.660, -0.580, 0.740))) - 0.034);
            t = min(t, min(standOval(p - 0.720, y - 0.120, 0.080, 0.120), min(standLine(p, y, 0.720, 0.280, 0.720, 0.280) - 0.054, min(max(max(0.600 * p - 0.800 * y - 0.162, 0.894 * p + 0.447 * y - 0.783), 0.0 - 0.994 * p + 0.110 * y + 0.633), max(max(0.0 - 0.600 * p - 0.800 * y + 0.702, 0.994 * p + 0.110 * y - 0.798), 0.0 - 0.894 * p + 0.447 * y + 0.505)))));
            d = min(min(q, v), t);
            lamp = 1.2 * (0.012 >= abs(standLine(p, y, 0.000, 0.660, 0.000, 0.660) - 0.150) ? 1.0 : 0.0) + 1.2 * (0.010 >= min(standLine(p, y, 0.000, 0.660, 0.000, 0.770), standLine(p, y, 0.000, 0.660, 0.070, 0.700)) ? 1.0 : 0.0) + 1.3 * (0.0 >= max(abs(p - 0.050) - 0.060, abs(y - 0.900) - 0.040) ? 1.0 : 0.0) + 1.4 * (0.013 >= standLine(p, y, 0.610, 1.016, 0.610, 1.016) ? 1.0 : 0.0) + 1.0 * (0.007 >= abs(standLine(p, y, 0.034, 0.220, 0.034, 0.220) - 0.034) ? 1.0 : 0.0) + 1.0 * (0.007 >= abs(abs(p) - 0.230) ? 1.0 : 0.0) * (0.140 >= abs(y - 0.680) ? 1.0 : 0.0) + 1.2 * (0.011 >= min(standLine(p, y, -0.690, 0.730, -0.690, 0.730), standLine(p, y, -0.630, 0.730, -0.630, 0.730)) ? 1.0 : 0.0) + 1.2 * (0.008 >= abs(standOval(p + 0.660, y - 0.680, 0.024, 0.024)) ? 1.0 : 0.0) + 1.2 * (0.010 >= min(standLine(p, y, 0.700, 0.290, 0.700, 0.290), standLine(p, y, 0.740, 0.290, 0.740, 0.290)) ? 1.0 : 0.0);
        }
        else if (kind < 250.5)
        {
            // A skunk with his tail up, and the last of everybody else
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.020, y - 0.330, 0.270, 0.160), min(standOval(p - 0.310, y - 0.420, 0.130, 0.110), max(max(0.0 - 1.000 * p + 0.000 * y + 0.380, 0.184 * p - 0.983 * y + 0.274), 0.567 * p + 0.824 * y - 0.619)));
            q = min(q, min(min(standLine(p, y, 0.250, 0.530, 0.250, 0.530), standLine(p, y, 0.350, 0.540, 0.350, 0.540)) - 0.040, min(min(standLine(p, y, 0.170, 0.260, 0.190, 0.040), standLine(p, y, 0.060, 0.240, 0.050, 0.040)), min(standLine(p, y, -0.130, 0.260, -0.110, 0.040), standLine(p, y, -0.220, 0.280, -0.250, 0.040))) - 0.046));
            float v = min(min(standOval(p + 0.340, y - 0.600, 0.150, 0.290), standOval(p + 0.280, y - 0.880, 0.190, 0.190)), standOval(p + 0.110, y - 0.990, 0.170, 0.120));
            v = min(v, standLine(p, y, -0.240, 0.360, -0.340, 0.520) - 0.080);
            float t = min(standLine(p, y, 0.800, 0.720, 0.800, 0.720) - 0.070, min(standLine(p, y, 0.780, 0.600, 0.720, 0.400) - 0.066, min(standLine(p, y, 0.740, 0.380, 0.880, 0.250), standLine(p, y, 0.880, 0.250, 0.840, 0.060)) - 0.040));
            t = min(t, min(min(standLine(p, y, 0.700, 0.380, 0.640, 0.200), standLine(p, y, 0.640, 0.200, 0.520, 0.160)) - 0.038, min(min(standLine(p, y, 0.780, 0.560, 0.900, 0.460), standLine(p, y, 0.900, 0.460, 0.960, 0.560)), min(standLine(p, y, 0.760, 0.560, 0.640, 0.620), standLine(p, y, 0.640, 0.620, 0.660, 0.500))) - 0.030));
            t = min(t, min(standOval(p - 0.840, y - 0.960, 0.100, 0.026), max(abs(p - 0.840) - 0.056, abs(y - 1.000) - 0.040)));
            t = min(t, min(standOval(p + 0.780, y - 0.080, 0.150, 0.080), min(min(max(max(0.351 * p - 0.936 * y + 0.414, 0.832 * p + 0.555 * y + 0.566), 0.0 - 1.000 * p + 0.000 * y - 0.860), max(max(0.0 - 0.243 * p - 0.970 * y - 0.053, 0.988 * p + 0.152 * y + 0.674), 0.0 - 0.878 * p + 0.479 * y - 0.752)), standLine(p, y, -0.920, 0.070, -0.920, 0.070) - 0.044)));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.015 >= standLine(p, y, 0.360, 0.450, 0.360, 0.450) ? 1.0 : 0.0) + 1.3 * (0.018 >= standLine(p, y, 0.540, 0.380, 0.540, 0.380) ? 1.0 : 0.0) + 1.2 * (0.022 >= standLine(p, y, -0.180, 0.420, 0.120, 0.430) ? 1.0 : 0.0) + 1.2 * (0.013 >= standLine(p, y, 0.200, 0.460, 0.270, 0.500) ? 1.0 : 0.0) + 1.2 * (0.030 >= min(standLine(p, y, -0.270, 0.500, -0.330, 0.700), min(standLine(p, y, -0.330, 0.700, -0.260, 0.900), standLine(p, y, -0.260, 0.900, -0.070, 0.980))) ? 1.0 : 0.0) + 1.1 * (0.009 >= abs(abs(p + 0.660) - 0.040 - 0.030 * sin(26.0 * y)) ? 1.0 : 0.0) * (0.180 >= abs(y - 0.560) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p - 0.840) - 0.050, abs(y - 0.978) - 0.007) ? 1.0 : 0.0) + 1.2 * (0.012 >= standLine(p, y, 0.780, 0.736, 0.780, 0.736) ? 1.0 : 0.0) + 1.1 * (0.240 >= abs(sin(24.0 * y)) ? 1.0 : 0.0) * (0.040 >= standLine(p, y, 0.780, 0.580, 0.720, 0.420) ? 1.0 : 0.0);
        }
        else if (kind < 251.5)
        {
            // Somebody large in the snow, who has seen you and is waving
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p, y - 0.520, 0.260, 0.310), min(standOval(p, y - 0.900, 0.170, 0.170), standOval(p, y - 0.740, 0.270, 0.130)));
            q = min(q, min(min(standLine(p, y, -0.110, 0.300, -0.130, 0.080), standLine(p, y, 0.110, 0.300, 0.130, 0.080)) - 0.100, min(standOval(p + 0.170, y - 0.036, 0.150, 0.050), standOval(p - 0.170, y - 0.036, 0.150, 0.050))));
            q = min(q, min(max(max(0.196 * p - 0.981 * y + 1.024, 0.753 * p + 0.659 * y - 0.670), 0.0 - 0.958 * p + 0.287 * y - 0.408), min(max(max(0.000 * p - 1.000 * y + 1.040, 0.940 * p + 0.342 * y - 0.412), 0.0 - 0.878 * p + 0.479 * y - 0.533), max(max(0.0 - 0.287 * p - 0.958 * y + 1.002, 0.995 * p + 0.100 * y - 0.220), 0.0 - 0.614 * p + 0.789 * y - 0.809))));
            float v = min(min(standLine(p, y, 0.220, 0.760, 0.420, 0.840), standLine(p, y, 0.420, 0.840, 0.460, 1.060)), min(standLine(p, y, -0.220, 0.740, -0.380, 0.560), standLine(p, y, -0.380, 0.560, -0.360, 0.380))) - 0.080;
            v = min(v, min(min(standLine(p, y, 0.430, 1.100, 0.400, 1.190), standLine(p, y, 0.460, 1.110, 0.460, 1.210)), min(standLine(p, y, 0.490, 1.100, 0.520, 1.190), standLine(p, y, 0.520, 1.060, 0.580, 1.110))) - 0.024);
            float t = min(max(max(0.000 * p - 1.000 * y + 0.000, 0.907 * p + 0.422 * y + 0.508), 0.0 - 0.890 * p + 0.455 * y - 0.872), min(max(max(0.000 * p - 1.000 * y + 0.150, 0.946 * p + 0.323 * y - 0.900), 0.0 - 0.946 * p + 0.323 * y + 0.538), max(abs(p - 0.760) - 0.030, abs(y - 0.080) - 0.080)));
            t = min(t, min(max(max(0.000 * p - 1.000 * y + 0.060, 0.894 * p + 0.447 * y - 0.868), 0.0 - 0.894 * p + 0.447 * y + 0.492), min(max(abs(p + 0.400) - 0.060, abs(y - 0.310) - 0.050), abs(standOval(p + 0.330, y - 0.310, 0.040, 0.040)) - 0.010)));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.019 >= min(standLine(p, y, -0.060, 0.930, -0.060, 0.930), standLine(p, y, 0.060, 0.930, 0.060, 0.930)) ? 1.0 : 0.0) + 1.2 * (0.008 >= abs(standOval(p, y - 0.830, 0.110, 0.056)) ? 1.0 : 0.0) * (0.830 >= y ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(abs(p) - 0.044) - 0.014, abs(y - 0.800) - 0.022) ? 1.0 : 0.0) + 0.9 * (0.008 >= abs(y - 0.560 - 0.030 * abs(sin(24.0 * p))) ? 1.0 : 0.0) * (0.170 >= abs(p) ? 1.0 : 0.0) + 0.9 * (0.008 >= abs(y - 0.420 - 0.030 * abs(sin(24.0 * p + 1.5))) ? 1.0 : 0.0) * (0.190 >= abs(p) ? 1.0 : 0.0) + 0.9 * (0.008 >= abs(y - 0.290 - 0.030 * abs(sin(24.0 * p))) ? 1.0 : 0.0) * (0.150 >= abs(p) ? 1.0 : 0.0) + 1.1 * (0.0 >= max(abs(p + 0.400) - 0.040, abs(y - 0.330) - 0.007) ? 1.0 : 0.0) + 0.9 * (0.012 >= abs(y - 0.260 - 0.900 * abs(p + 0.760) + 0.200 * abs(sin(20.0 * p))) ? 1.0 : 0.0) * (0.110 >= abs(p + 0.760) ? 1.0 : 0.0) + 1.2 * (0.013 >= min(min(standLine(p, y, 0.720, 0.200, 0.720, 0.200), standLine(p, y, 0.800, 0.260, 0.800, 0.260)), min(standLine(p, y, 0.760, 0.380, 0.760, 0.380), standLine(p, y, 0.840, 0.120, 0.840, 0.120))) ? 1.0 : 0.0);
        }
        else if (kind < 252.5)
        {
            // A hen on an egg that can't be hers
            float p = b < 0.5 ? x : -x;
            float q = standOval(p, y - 0.350, 0.300, 0.360);
            q = min(q, min(standOval(p, y - 0.030, 0.440, 0.070), min(standLine(p, y, -0.420, 0.060, -0.200, 0.020), standLine(p, y, 0.420, 0.070, 0.200, 0.020)) - 0.040));
            float v = min(standOval(p + 0.020, y - 0.810, 0.220, 0.130), min(standOval(p - 0.140, y - 0.900, 0.110, 0.130), standOval(p - 0.200, y - 1.030, 0.076, 0.080)));
            v = min(v, min(max(max(0.0 - 1.000 * p + 0.000 * y + 0.260, 0.100 * p - 0.995 * y + 0.969), 0.371 * p + 0.928 * y - 1.071), min(standOval(p - 0.260, y - 0.960, 0.026, 0.046), min(standLine(p, y, 0.160, 1.110, 0.160, 1.110), min(standLine(p, y, 0.210, 1.126, 0.210, 1.126), standLine(p, y, 0.250, 1.100, 0.250, 1.100))) - 0.032)));
            v = min(v, min(max(max(0.928 * p - 0.371 * y + 0.457, 0.0 - 0.751 * p - 0.661 * y + 0.380), 0.500 * p + 0.866 * y - 0.692), min(max(max(0.640 * p - 0.768 * y + 0.768, 0.0 - 0.985 * p - 0.170 * y - 0.101), 0.745 * p + 0.667 * y - 0.511), min(standLine(p, y, -0.060, 0.720, -0.080, 0.650), standLine(p, y, 0.060, 0.720, 0.080, 0.650)) - 0.022)));
            float t = min(standOval(p - 0.720, y - 0.180, 0.130, 0.090), min(standOval(p - 0.800, y - 0.310, 0.050, 0.056), min(standLine(p, y, 0.700, 0.120, 0.690, 0.000), standLine(p, y, 0.750, 0.120, 0.760, 0.000)) - 0.014));
            t = min(t, min(max(max(0.0 - 1.000 * p + 0.000 * y + 0.840, 0.164 * p - 0.986 * y + 0.148), 0.447 * p + 0.894 * y - 0.671), max(max(0.970 * p + 0.243 * y - 0.677, 0.0 - 0.753 * p - 0.659 * y + 0.595), 0.555 * p + 0.832 * y - 0.546)));
            t = min(t, min(standOval(p + 0.700, y - 0.220, 0.140, 0.100), min(standOval(p + 0.790, y - 0.350, 0.054, 0.060), min(standLine(p, y, -0.680, 0.140, -0.670, 0.000), standLine(p, y, -0.730, 0.140, -0.740, 0.000)) - 0.014)));
            t = min(t, min(max(max(1.000 * p + 0.000 * y + 0.840, 0.0 - 0.164 * p - 0.986 * y + 0.187), 0.0 - 0.447 * p + 0.894 * y - 0.707), max(max(0.0 - 0.976 * p + 0.217 * y - 0.644, 0.811 * p - 0.585 * y + 0.608), 0.0 - 0.633 * p + 0.774 * y - 0.589)));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.014 >= standLine(p, y, 0.224, 1.044, 0.224, 1.044) ? 1.0 : 0.0) + 1.0 * (0.008 >= abs(standOval(p + 0.030, y - 0.820, 0.110, 0.064)) ? 1.0 : 0.0) * (0.830 >= y ? 1.0 : 0.0) + 1.1 * (0.026 >= min(min(standLine(p, y, -0.120, 0.460, -0.120, 0.460), standLine(p, y, 0.100, 0.520, 0.100, 0.520)), min(standLine(p, y, 0.020, 0.340, 0.020, 0.340), min(standLine(p, y, -0.150, 0.250, -0.150, 0.250), standLine(p, y, 0.160, 0.260, 0.160, 0.260)))) ? 1.0 : 0.0) + 0.9 * (0.200 >= abs(sin(17.0 * p + 9.0 * y)) ? 1.0 : 0.0) * (0.0 >= max(abs(p) - 0.380, abs(y - 0.036) - 0.036) ? 1.0 : 0.0) + 1.3 * (0.011 >= min(standLine(p, y, 0.810, 0.322, 0.810, 0.322), standLine(p, y, -0.800, 0.364, -0.800, 0.364)) ? 1.0 : 0.0) + 1.1 * (0.008 >= min(standLine(p, y, 0.040, 0.640, 0.070, 0.590), standLine(p, y, 0.070, 0.590, 0.050, 0.550)) ? 1.0 : 0.0) + 1.0 * (0.007 >= min(abs(standOval(p - 0.700, y - 0.190, 0.060, 0.036)), abs(standOval(p + 0.680, y - 0.230, 0.066, 0.040))) ? 1.0 : 0.0);
        }
        else if (kind < 253.5)
        {
            // Somebody with a magnifying glass, and whoever went that way
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.080, y - 0.870, 0.100, 0.110), min(standOval(p + 0.080, y - 0.970, 0.120, 0.080), min(max(max(0.316 * p + 0.949 * y - 0.908, 0.077 * p - 0.997 * y + 0.909), 0.0 - 0.981 * p + 0.196 * y - 0.198), max(max(0.0 - 0.385 * p + 0.923 * y - 0.944, 0.0 - 0.077 * p - 0.997 * y + 0.887), 0.986 * p + 0.164 * y - 0.010))));
            q = min(q, min(max(abs(p + 0.200 + 0.400 * (0.760 - y)) - 0.130 - 0.160 * (0.760 - y), abs(y - 0.540) - 0.220), max(max(0.071 * p + 0.997 * y - 0.759, 0.521 * p - 0.853 * y + 0.638), 0.0 - 0.949 * p + 0.316 * y - 0.493)));
            q = min(q, min(min(standLine(p, y, -0.270, 0.340, -0.150, 0.180), standLine(p, y, -0.150, 0.180, -0.170, 0.030)), min(standLine(p, y, -0.380, 0.340, -0.440, 0.180), standLine(p, y, -0.440, 0.180, -0.580, 0.060))) - 0.046);
            q = min(q, min(standOval(p + 0.120, y - 0.030, 0.090, 0.034), standOval(p + 0.560, y - 0.034, 0.080, 0.036)));
            float v = min(min(standLine(p, y, -0.110, 0.720, 0.080, 0.560), standLine(p, y, 0.080, 0.560, 0.230, 0.540)) - 0.042, min(standLine(p, y, 0.230, 0.540, 0.330, 0.430) - 0.018, abs(standLine(p, y, 0.430, 0.330, 0.430, 0.330) - 0.130) - 0.020));
            v = min(v, min(min(standLine(p, y, 0.000, 0.830, 0.080, 0.790), standLine(p, y, 0.080, 0.790, 0.120, 0.800)) - 0.012, max(abs(p - 0.130) - 0.026, abs(y - 0.826) - 0.034)));
            float t = min(max(abs(p - 0.840) - 0.022, abs(y - 0.420) - 0.420), min(max(abs(p - 0.840) - 0.050, abs(y - 0.900) - 0.070), max(max(0.000 * p - 1.000 * y + 0.970, 0.707 * p + 0.707 * y - 1.336), 0.0 - 0.707 * p + 0.707 * y - 0.148)));
            t = min(t, min(standOval(p + 0.830, y - 0.120, 0.080, 0.120), min(standLine(p, y, -0.830, 0.280, -0.830, 0.280) - 0.056, min(max(max(0.600 * p - 0.800 * y + 0.768, 0.894 * p + 0.447 * y + 0.604), 0.0 - 0.994 * p + 0.110 * y - 0.908), max(max(0.0 - 0.600 * p - 0.800 * y - 0.228, 0.994 * p + 0.110 * y + 0.742), 0.0 - 0.894 * p + 0.447 * y - 0.881)))));
            t = min(t, min(min(standOval(p - 0.300, y - 0.030, 0.060, 0.026), standOval(p - 0.440, y - 0.060, 0.060, 0.026)), min(standOval(p - 0.590, y - 0.030, 0.060, 0.026), standOval(p - 0.720, y - 0.060, 0.060, 0.026))));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.013 >= standLine(p, y, -0.036, 0.880, -0.036, 0.880) ? 1.0 : 0.0) + 1.0 * (0.180 >= abs(sin(24.0 * p)) ? 1.0 : 0.0) * (0.0 >= standOval(p + 0.080, y - 0.990, 0.090, 0.050) ? 1.0 : 0.0) + 1.0 * (0.180 >= abs(sin(24.0 * y)) ? 1.0 : 0.0) * (0.0 >= standOval(p + 0.080, y - 0.990, 0.090, 0.050) ? 1.0 : 0.0) + 1.1 * (0.008 >= abs(standLine(p, y, 0.430, 0.330, 0.430, 0.330) - 0.130) ? 1.0 : 0.0) + 1.1 * (0.007 >= abs(abs(p - y - 0.100) - 0.026) ? 1.0 : 0.0) * (0.080 >= standLine(p, y, 0.430, 0.330, 0.430, 0.330) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p - 0.840) - 0.034, abs(y - 0.900) - 0.050) ? 1.0 : 0.0) + 1.2 * (0.0 >= min(min(standOval(p - 0.300, y - 0.030, 0.040, 0.012), standOval(p - 0.440, y - 0.060, 0.040, 0.012)), min(standOval(p - 0.590, y - 0.030, 0.040, 0.012), standOval(p - 0.720, y - 0.060, 0.040, 0.012))) ? 1.0 : 0.0) + 1.3 * (0.0 >= max(abs(p - 0.130) - 0.018, abs(y - 0.852) - 0.008) ? 1.0 : 0.0) + 1.0 * (0.012 >= min(standLine(p, y, -0.200, 0.660, -0.200, 0.660), min(standLine(p, y, -0.230, 0.560, -0.230, 0.560), standLine(p, y, -0.260, 0.460, -0.260, 0.460))) ? 1.0 : 0.0) + 1.2 * (0.010 >= min(standLine(p, y, -0.850, 0.290, -0.850, 0.290), standLine(p, y, -0.810, 0.290, -0.810, 0.290)) ? 1.0 : 0.0);
        }
        return float3(d, lamp, 0.0);
    }

    float3 standPart16(float kind, float x, float y, float a, float b)
    {
        float s = abs(x);
        float d = 9.0;
        float lamp = 0.0;
        if (kind < 254.5)
        {
            // Ten pins, and what they have just noticed
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.200, y - 0.260, 0.110, 0.250), min(standOval(p + 0.200, y - 0.640, 0.066, 0.084), max(abs(p + 0.200) - 0.044, abs(y - 0.500) - 0.110)));
            q = min(q, min(standOval(p + 0.480, y - 0.260, 0.110, 0.250), min(standOval(p + 0.480, y - 0.640, 0.066, 0.084), max(abs(p + 0.480) - 0.044, abs(y - 0.500) - 0.110))));
            q = min(q, min(standOval(p + 0.760, y - 0.260, 0.110, 0.250), min(standOval(p + 0.760, y - 0.640, 0.066, 0.084), max(abs(p + 0.760) - 0.044, abs(y - 0.500) - 0.110))));
            float v = min(standOval(p + 0.340, y - 0.560, 0.090, 0.210), min(standOval(p + 0.340, y - 0.870, 0.054, 0.070), max(abs(p + 0.340) - 0.036, abs(y - 0.760) - 0.090)));
            v = min(v, min(standOval(p + 0.620, y - 0.560, 0.090, 0.210), min(standOval(p + 0.620, y - 0.870, 0.054, 0.070), max(abs(p + 0.620) - 0.036, abs(y - 0.760) - 0.090))));
            float t = min(standLine(p, y, 0.520, 0.260, 0.520, 0.260) - 0.260, standLine(p, y, 0.880, 0.020, 0.980, 0.020) - 0.016);
            d = min(min(q, v), t);
            lamp = 1.4 * (0.014 >= min(min(standLine(p, y, -0.220, 0.650, -0.220, 0.650), standLine(p, y, -0.170, 0.650, -0.170, 0.650)), min(min(standLine(p, y, -0.500, 0.650, -0.500, 0.650), standLine(p, y, -0.450, 0.650, -0.450, 0.650)), min(standLine(p, y, -0.780, 0.650, -0.780, 0.650), standLine(p, y, -0.730, 0.650, -0.730, 0.650)))) ? 1.0 : 0.0) + 1.4 * (0.012 >= min(min(standLine(p, y, -0.356, 0.880, -0.356, 0.880), standLine(p, y, -0.320, 0.880, -0.320, 0.880)), min(standLine(p, y, -0.636, 0.880, -0.636, 0.880), standLine(p, y, -0.600, 0.880, -0.600, 0.880))) ? 1.0 : 0.0) + 1.2 * (0.0 >= min(standOval(p + 0.190, y - 0.600, 0.016, 0.022), min(standOval(p + 0.470, y - 0.600, 0.016, 0.022), standOval(p + 0.750, y - 0.600, 0.016, 0.022))) ? 1.0 : 0.0) + 1.0 * (0.007 >= abs(abs(y - 0.480) - 0.018) ? 1.0 : 0.0) * (0.046 >= min(abs(p + 0.200), min(abs(p + 0.480), abs(p + 0.760))) ? 1.0 : 0.0) + 1.0 * (0.006 >= abs(abs(y - 0.750) - 0.014) ? 1.0 : 0.0) * (0.040 >= min(abs(p + 0.340), abs(p + 0.620)) ? 1.0 : 0.0) + 1.4 * (0.024 >= min(min(standLine(p, y, 0.420, 0.390, 0.420, 0.390), standLine(p, y, 0.490, 0.420, 0.490, 0.420)), standLine(p, y, 0.470, 0.340, 0.470, 0.340)) ? 1.0 : 0.0) + 0.9 * (0.006 >= abs(standLine(p, y, 0.520, 0.260, 0.520, 0.260) - 0.225) ? 1.0 : 0.0) * (0.560 >= p ? 1.0 : 0.0) + 0.9 * (0.006 >= min(abs(y - 0.120), min(abs(y - 0.250), abs(y - 0.380))) ? 1.0 : 0.0) * (0.080 >= abs(p - 0.900) ? 1.0 : 0.0);
        }
        else if (kind < 255.5)
        {
            // Somebody in a kilt with a tree, about to let go of it
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.080, y - 0.920, 0.090, 0.100), min(max(abs(p + 0.080) - 0.110, abs(y - 1.000) - 0.020), max(abs(p + 0.090) - 0.150 + 0.120 * (0.800 - y), abs(y - 0.680) - 0.150)));
            q = min(q, min(max(abs(p + 0.090) - 0.130 - 0.300 * (0.530 - y), abs(y - 0.430) - 0.110), min(standLine(p, y, -0.150, 0.330, -0.210, 0.030), standLine(p, y, -0.020, 0.330, 0.080, 0.040)) - 0.050));
            q = min(q, min(standOval(p + 0.170, y - 0.030, 0.100, 0.034), standOval(p - 0.120, y - 0.034, 0.100, 0.034)));
            q = min(q, min(max(max(0.110 * p + 0.994 * y - 0.843, 0.949 * p - 0.316 * y + 0.288), 0.0 - 0.933 * p - 0.359 * y + 0.206), standLine(p, y, -0.080, 1.040, -0.080, 1.040) - 0.026));
            float v = min(min(standLine(p, y, 0.030, 0.760, 0.180, 0.600), standLine(p, y, 0.180, 0.600, 0.240, 0.420)), min(standLine(p, y, -0.200, 0.760, -0.100, 0.560), standLine(p, y, -0.100, 0.560, 0.200, 0.440))) - 0.044;
            float t = min(standLine(p, y, 0.240, 0.400, 0.400, 1.200) - 0.046, min(standOval(p + 0.680, y - 0.260, 0.170, 0.120), min(standLine(p, y, -0.500, 0.320, -0.500, 0.320) - 0.074, min(standLine(p, y, -0.780, 0.180, -0.780, 0.000), standLine(p, y, -0.590, 0.180, -0.590, 0.000)) - 0.020)));
            t = min(t, min(standOval(p - 0.760, y - 0.200, 0.110, 0.130), min(min(standLine(p, y, 0.700, 0.280, 0.620, 0.560), standLine(p, y, 0.760, 0.300, 0.740, 0.600)), min(standLine(p, y, 0.820, 0.280, 0.860, 0.540), standLine(p, y, 0.660, 0.180, 0.560, 0.260))) - 0.016));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.013 >= standLine(p, y, -0.030, 0.930, -0.030, 0.930) ? 1.0 : 0.0) + 0.9 * (0.160 >= abs(sin(26.0 * p)) ? 1.0 : 0.0) * (0.0 >= max(abs(p + 0.090) - 0.140, abs(y - 0.430) - 0.090) ? 1.0 : 0.0) + 0.9 * (0.160 >= abs(sin(26.0 * y)) ? 1.0 : 0.0) * (0.0 >= max(abs(p + 0.090) - 0.140, abs(y - 0.430) - 0.090) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p + 0.060) - 0.026, abs(y - 0.470) - 0.036) ? 1.0 : 0.0) + 1.0 * (0.007 >= abs(abs(y - 0.210) - 0.014) ? 1.0 : 0.0) * (0.044 >= min(abs(p + 0.175), abs(p - 0.024)) ? 1.0 : 0.0) + 1.1 * (0.012 >= min(min(standLine(p, y, 0.290, 0.640, 0.290, 0.640), standLine(p, y, 0.330, 0.850, 0.330, 0.850)), standLine(p, y, 0.370, 1.040, 0.370, 1.040)) ? 1.0 : 0.0) + 1.3 * (0.011 >= standLine(p, y, -0.470, 0.340, -0.470, 0.340) ? 1.0 : 0.0) + 1.0 * (0.007 >= abs(standLine(p, y, -0.690, 0.270, -0.690, 0.270) - 0.050) ? 1.0 : 0.0) + 1.0 * (0.160 >= abs(sin(24.0 * p)) ? 1.0 : 0.0) * (0.0 >= standOval(p - 0.760, y - 0.200, 0.080, 0.100) ? 1.0 : 0.0);
        }
        else if (kind < 256.5)
        {
            // Two very large people being polite to one another
            float p = b < 0.5 ? x : -x;
            s = abs(p);
            float q = min(standOval(s - 0.400, y - 0.430, 0.240, 0.230), min(standOval(s - 0.330, y - 0.640, 0.170, 0.120), standOval(s - 0.260, y - 0.800, 0.086, 0.094)));
            q = min(q, min(standLine(s, y, 0.290, 0.910, 0.290, 0.910) - 0.034, min(standLine(s, y, 0.300, 0.260, 0.180, 0.180), standLine(s, y, 0.180, 0.180, 0.200, 0.030)) - 0.086));
            q = min(q, min(min(standLine(s, y, 0.490, 0.260, 0.620, 0.170), standLine(s, y, 0.620, 0.170, 0.610, 0.030)) - 0.086, min(standOval(s - 0.170, y - 0.030, 0.100, 0.034), standOval(s - 0.610, y - 0.030, 0.100, 0.034))));
            float v = min(min(standLine(s, y, 0.260, 0.620, 0.130, 0.480), standLine(s, y, 0.130, 0.480, 0.160, 0.300)), min(standLine(s, y, 0.440, 0.620, 0.600, 0.480), standLine(s, y, 0.600, 0.480, 0.640, 0.300))) - 0.060;
            float t = min(max(abs(s - 0.860) - 0.022, abs(y - 0.600) - 0.600), max(abs(y - 1.060) - 0.028, 0.0 - s));
            t = min(t, min(max(max(abs(y - 1.150) - 0.040 - 0.060 * s, 0.0 - s), s - 1.000), min(standOval(p, y - 0.140, 0.050, 0.110), standLine(p, y, 0.000, 0.300, 0.000, 0.300) - 0.046)));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.013 >= standLine(s, y, 0.215, 0.815, 0.215, 0.815) ? 1.0 : 0.0) + 1.2 * (0.014 >= abs(y - 0.300 - 0.35 * (s - 0.400)) ? 1.0 : 0.0) * (0.210 >= abs(s - 0.390) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(abs(s - 0.340) - 0.014, abs(y - 0.230) - 0.060) ? 1.0 : 0.0) + 1.0 * (0.012 >= standLine(s, y, 0.350, 0.430, 0.350, 0.430) ? 1.0 : 0.0) + 1.0 * (0.006 >= abs(standOval(s - 0.300, y - 0.610, 0.070, 0.036)) ? 1.0 : 0.0) * (0.610 >= y ? 1.0 : 0.0) + 1.1 * (0.0 >= max(abs(s - 0.500) - 0.012, abs(abs(y - 1.000) - 0.012) - 0.026) ? 1.0 : 0.0) + 1.0 * (0.005 >= abs(abs(y - 1.060) - 0.012) ? 1.0 : 0.0) * (0.840 >= s ? 1.0 : 0.0) + 1.3 * (0.009 >= min(standLine(p, y, -0.016, 0.310, -0.016, 0.310), standLine(p, y, 0.016, 0.310, 0.016, 0.310)) ? 1.0 : 0.0) + 1.0 * (0.008 >= abs(y - 0.160) ? 1.0 : 0.0) * (0.040 >= abs(p) ? 1.0 : 0.0);
        }
        else if (kind < 257.5)
        {
            // Somebody up a ladder after the last apple, and a pig who can wait
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p + 0.300) - 0.060 - 0.080 * max(0.200 - y, 0.0), abs(y - 0.320) - 0.320), min(min(standOval(p + 0.300, y - 0.900, 0.330, 0.200), standOval(p + 0.540, y - 0.780, 0.200, 0.140)), min(standOval(p + 0.080, y - 0.790, 0.200, 0.130), standOval(p + 0.280, y - 1.040, 0.200, 0.110))));
            float v = min(min(standLine(p, y, 0.440, 0.000, 0.140, 0.820), standLine(p, y, 0.560, 0.000, 0.260, 0.820)) - 0.014, max(max(abs(p - 0.500 + 0.366 * y) - 0.060, abs(sin(26.0 * y)) - 0.260), y - 0.800));
            v = min(v, min(standOval(p - 0.390, y - 0.950, 0.064, 0.074), min(standLine(p, y, 0.390, 0.820, 0.400, 0.660) - 0.074, standLine(p, y, 0.360, 0.840, 0.180, 0.990) - 0.030)));
            v = min(v, min(min(standLine(p, y, 0.380, 0.620, 0.300, 0.500), standLine(p, y, 0.420, 0.600, 0.380, 0.380)) - 0.038, max(abs(p - 0.390) - 0.090, abs(y - 1.006) - 0.012)));
            v = min(v, min(standLine(p, y, 0.440, 0.800, 0.540, 0.680) - 0.030, max(abs(p - 0.560) - 0.076 - 0.200 * (y - 0.560), abs(y - 0.570) - 0.060)));
            float t = min(standOval(p + 0.760, y - 0.200, 0.180, 0.120), min(standLine(p, y, -0.580, 0.250, -0.580, 0.250) - 0.084, min(max(abs(p + 0.500) - 0.034, abs(y - 0.230) - 0.030), max(max(0.243 * p - 0.970 * y + 0.456, 0.768 * p + 0.640 * y + 0.219), 0.0 - 0.936 * p + 0.351 * y - 0.708))));
            t = min(t, min(min(standLine(p, y, -0.880, 0.120, -0.880, 0.000), standLine(p, y, -0.650, 0.120, -0.650, 0.000)) - 0.026, min(max(abs(p - 0.800) - 0.110 - 0.100 * (y - 0.100), abs(y - 0.090) - 0.090), min(standLine(p, y, 0.750, 0.210, 0.750, 0.210), min(standLine(p, y, 0.850, 0.210, 0.850, 0.210), standLine(p, y, 0.800, 0.270, 0.800, 0.270))) - 0.044)));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.030 >= standLine(p, y, 0.150, 1.010, 0.150, 1.010) ? 1.0 : 0.0) + 1.4 * (0.012 >= standLine(p, y, 0.350, 0.960, 0.350, 0.960) ? 1.0 : 0.0) + 1.2 * (0.020 >= min(min(standLine(p, y, 0.750, 0.220, 0.750, 0.220), standLine(p, y, 0.850, 0.220, 0.850, 0.220)), standLine(p, y, 0.800, 0.280, 0.800, 0.280)) ? 1.0 : 0.0) + 1.0 * (0.170 >= abs(sin(26.0 * (p + y))) ? 1.0 : 0.0) * (0.0 >= max(abs(p - 0.800) - 0.100, abs(y - 0.090) - 0.076) ? 1.0 : 0.0) + 1.0 * (0.200 >= abs(sin(30.0 * p)) ? 1.0 : 0.0) * (0.0 >= max(abs(p - 0.560) - 0.060, abs(y - 0.560) - 0.040) ? 1.0 : 0.0) + 1.3 * (0.012 >= standLine(p, y, -0.560, 0.280, -0.560, 0.280) ? 1.0 : 0.0) + 1.2 * (0.007 >= min(standLine(p, y, -0.488, 0.240, -0.488, 0.240), standLine(p, y, -0.488, 0.216, -0.488, 0.216)) ? 1.0 : 0.0) + 0.8 * (0.007 >= min(min(abs(standOval(p + 0.420, y - 0.900, 0.070, 0.044)), abs(standOval(p + 0.200, y - 0.980, 0.070, 0.044))), min(abs(standOval(p + 0.560, y - 0.780, 0.070, 0.044)), abs(standOval(p + 0.120, y - 0.800, 0.070, 0.044)))) ? 1.0 : 0.0) * (sin(40.0 * p) >= 0.0 ? 1.0 : 0.0);
        }
        else if (kind < 258.5)
        {
            // An elephant and a mouse, and the mouse is winning
            float p = b < 0.5 ? x : -x;
            float q = min(max(max(0.000 * p - 1.000 * y + 0.000, 0.928 * p + 0.371 * y - 0.111), 0.0 - 0.928 * p + 0.371 * y - 0.111), standLine(p, y, -0.760, 0.560, 0.760, 0.060) - 0.026);
            float v = min(standOval(p + 0.560, y - 0.780, 0.250, 0.190), min(standOval(p + 0.300, y - 0.900, 0.140, 0.140), min(standLine(p, y, -0.200, 0.880, -0.080, 0.800), min(standLine(p, y, -0.080, 0.800, -0.040, 0.960), standLine(p, y, -0.040, 0.960, 0.040, 1.040))) - 0.042));
            v = min(v, min(min(standLine(p, y, -0.700, 0.660, -0.690, 0.560), standLine(p, y, -0.420, 0.660, -0.400, 0.480)) - 0.066, min(standLine(p, y, -0.800, 0.840, -0.900, 0.700) - 0.014, standOval(p + 0.400, y - 0.900, 0.100, 0.130))));
            float t = min(standOval(p - 0.660, y - 0.200, 0.060, 0.100), min(standOval(p - 0.640, y - 0.330, 0.060, 0.050), min(standLine(p, y, 0.670, 0.400, 0.670, 0.400), standLine(p, y, 0.600, 0.390, 0.600, 0.390)) - 0.036));
            t = min(t, min(min(standLine(p, y, 0.720, 0.140, 0.840, 0.180), standLine(p, y, 0.840, 0.180, 0.880, 0.300)) - 0.010, min(standLine(p, y, 0.620, 0.240, 0.540, 0.330), standLine(p, y, 0.690, 0.240, 0.760, 0.350)) - 0.014));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.014 >= standLine(p, y, -0.230, 0.940, -0.230, 0.940) ? 1.0 : 0.0) + 1.0 * (0.008 >= abs(standOval(p + 0.400, y - 0.900, 0.080, 0.110)) ? 1.0 : 0.0) + 1.0 * (0.0 >= min(min(abs(p + 0.040), abs(p + 0.060)), 9.0) ? 1.0 : 0.0) + 1.1 * (0.0 >= max(abs(p + 0.560) - 0.120, abs(y - 0.960) - 0.012) ? 1.0 : 0.0) + 1.0 * (0.006 >= abs(y - 0.560 + 0.329 * (p + 0.760)) ? 1.0 : 0.0) * (0.740 >= abs(p) ? 1.0 : 0.0) + 1.2 * (0.026 >= standLine(p, y, 0.000, 0.190, 0.000, 0.190) ? 1.0 : 0.0) + 1.4 * (0.010 >= min(standLine(p, y, 0.620, 0.340, 0.620, 0.340), standLine(p, y, 0.660, 0.340, 0.660, 0.340)) ? 1.0 : 0.0) + 1.2 * (0.010 >= standLine(p, y, 0.580, 0.320, 0.580, 0.320) ? 1.0 : 0.0) + 1.1 * (0.018 >= min(standLine(p, y, 0.670, 0.400, 0.670, 0.400), standLine(p, y, 0.600, 0.390, 0.600, 0.390)) ? 1.0 : 0.0) + 1.0 * (0.007 >= min(min(abs(p + 0.730), abs(p + 0.690)), min(abs(p + 0.430), abs(p + 0.390))) ? 1.0 : 0.0) * (0.018 >= abs(y - 0.570 + 0.18 * (p >= -0.550 ? 1.0 : 0.0)) ? 1.0 : 0.0);
        }
        else if (kind < 259.5)
        {
            // A cow who has looked round to see who that is
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.180, y - 0.540, 0.360, 0.200), min(standOval(p + 0.420, y - 0.560, 0.160, 0.180), max(abs(p + 0.100) - 0.260, abs(y - 0.600) - 0.120)));
            q = min(q, min(min(standLine(p, y, -0.460, 0.440, -0.460, 0.030), standLine(p, y, -0.330, 0.420, -0.340, 0.030)), min(standLine(p, y, 0.000, 0.420, 0.010, 0.030), standLine(p, y, 0.120, 0.440, 0.140, 0.030))) - 0.044);
            q = min(q, min(standOval(p - 0.200, y - 0.780, 0.110, 0.140), min(standOval(p - 0.180, y - 0.660, 0.090, 0.070), min(standOval(p - 0.340, y - 0.850, 0.080, 0.034), standOval(p - 0.060, y - 0.860, 0.080, 0.034)))));
            q = min(q, min(min(standLine(p, y, 0.140, 0.900, 0.090, 1.000), standLine(p, y, 0.260, 0.900, 0.310, 1.000)) - 0.018, min(standLine(p, y, -0.560, 0.640, -0.660, 0.260) - 0.014, standOval(p + 0.670, y - 0.230, 0.034, 0.070))));
            float v = min(standOval(p + 0.130, y - 0.330, 0.100, 0.070), min(standOval(p - 0.440, y - 0.640, 0.066, 0.074), min(standLine(p, y, 0.460, 0.530, 0.480, 0.300) - 0.090, standLine(p, y, 0.440, 0.520, 0.240, 0.360) - 0.034)));
            v = min(v, min(max(abs(p - 0.500) - 0.130, abs(y - 0.190) - 0.022), min(standLine(abs(p - 0.500), y, 0.090, 0.180, 0.110, 0.000) - 0.016, standLine(p, y, 0.440, 0.300, 0.340, 0.030) - 0.046)));
            float t = min(max(abs(p - 0.130) - 0.070 - 0.150 * (y - 0.080), abs(y - 0.080) - 0.080), min(standOval(p - 0.800, y - 0.130, 0.070, 0.130), min(standLine(p, y, 0.800, 0.300, 0.800, 0.300) - 0.056, min(max(max(0.600 * p - 0.800 * y - 0.194, 0.894 * p + 0.447 * y - 0.863), 0.0 - 0.994 * p + 0.110 * y + 0.710), max(max(0.0 - 0.600 * p - 0.800 * y + 0.766, 0.994 * p + 0.110 * y - 0.880), 0.0 - 0.894 * p + 0.447 * y + 0.568)))));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.015 >= min(standLine(p, y, 0.155, 0.810, 0.155, 0.810), standLine(p, y, 0.245, 0.810, 0.245, 0.810)) ? 1.0 : 0.0) + 1.2 * (0.012 >= min(standLine(p, y, 0.150, 0.665, 0.150, 0.665), standLine(p, y, 0.210, 0.665, 0.210, 0.665)) ? 1.0 : 0.0) + 1.0 * (0.0 >= min(standOval(p + 0.300, y - 0.600, 0.090, 0.060), min(standOval(p + 0.080, y - 0.500, 0.070, 0.054), standOval(p + 0.460, y - 0.470, 0.050, 0.060))) ? 1.0 : 0.0) + 1.2 * (0.009 >= abs(standLine(p, y, 0.180, 0.560, 0.180, 0.560) - 0.026) ? 1.0 : 0.0) + 1.1 * (0.007 >= min(standLine(p, y, -0.160, 0.260, 0.110, 0.170), standLine(p, y, -0.100, 0.260, 0.140, 0.170)) ? 1.0 : 0.0) + 1.0 * (0.007 >= abs(y - 0.120) ? 1.0 : 0.0) * (0.070 >= abs(p - 0.130) ? 1.0 : 0.0) + 1.4 * (0.010 >= standLine(p, y, 0.415, 0.650, 0.415, 0.650) ? 1.0 : 0.0) + 1.2 * (0.010 >= min(standLine(p, y, 0.780, 0.310, 0.780, 0.310), standLine(p, y, 0.820, 0.310, 0.820, 0.310)) ? 1.0 : 0.0);
        }
        else if (kind < 260.5)
        {
            // Somebody serving, and the dog, who has the ball
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.340, y - 0.860, 0.080, 0.090), min(standLine(p, y, -0.340, 0.720, -0.360, 0.520) - 0.090, max(abs(p + 0.360) - 0.110 - 0.200 * (0.480 - y), abs(y - 0.420) - 0.070)));
            q = min(q, min(min(standLine(p, y, -0.400, 0.380, -0.500, 0.200), standLine(p, y, -0.500, 0.200, -0.640, 0.100)), min(standLine(p, y, -0.320, 0.380, -0.260, 0.200), standLine(p, y, -0.260, 0.200, -0.270, 0.030))) - 0.042);
            q = min(q, min(standOval(p + 0.230, y - 0.030, 0.090, 0.034), max(abs(p + 0.340) - 0.086, abs(y - 0.890) - 0.014)));
            float v = min(min(standLine(p, y, -0.280, 0.760, -0.140, 0.900), standLine(p, y, -0.140, 0.900, -0.090, 1.060)), min(standLine(p, y, -0.420, 0.760, -0.560, 0.860), standLine(p, y, -0.560, 0.860, -0.620, 0.760))) - 0.034;
            v = min(v, min(standLine(p, y, -0.620, 0.760, -0.720, 0.900) - 0.016, abs(standOval(p + 0.800, y - 1.020, 0.100, 0.130)) - 0.016));
            float t = min(max(abs(p - 0.200) - 0.018, abs(y - 0.230) - 0.230), min(max(abs(p - 0.920) - 0.018, abs(y - 0.230) - 0.230), max(max(abs(p - 0.560) - 0.360, abs(y - 0.420) - 0.016), 0.0 - y)));
            t = min(t, min(standOval(p - 0.540, y - 0.640, 0.150, 0.080), min(standLine(p, y, 0.390, 0.740, 0.390, 0.740) - 0.074, min(max(abs(p - 0.320) - 0.050, abs(y - 0.720) - 0.026), max(max(0.316 * p + 0.949 * y - 0.889, 0.997 * p - 0.083 * y - 0.404), 0.0 - 0.942 * p - 0.336 * y + 0.655)))));
            t = min(t, min(min(standLine(p, y, 0.440, 0.590, 0.330, 0.520), standLine(p, y, 0.480, 0.580, 0.390, 0.480)), min(standLine(p, y, 0.660, 0.620, 0.780, 0.550), min(standLine(p, y, 0.630, 0.600, 0.730, 0.510), standLine(p, y, 0.680, 0.680, 0.780, 0.780)))) - 0.024);
            d = min(min(q, v), t);
            lamp = 1.4 * (0.012 >= standLine(p, y, -0.300, 0.880, -0.300, 0.880) ? 1.0 : 0.0) + 0.9 * (0.300 >= abs(sin(60.0 * p)) ? 1.0 : 0.0) * (0.0 >= standOval(p + 0.800, y - 1.020, 0.084, 0.114) ? 1.0 : 0.0) + 0.9 * (0.300 >= abs(sin(60.0 * y)) ? 1.0 : 0.0) * (0.0 >= standOval(p + 0.800, y - 1.020, 0.084, 0.114) ? 1.0 : 0.0) + 1.4 * (0.034 >= standLine(p, y, 0.260, 0.716, 0.260, 0.716) ? 1.0 : 0.0) + 1.3 * (0.012 >= standLine(p, y, 0.380, 0.764, 0.380, 0.764) ? 1.0 : 0.0) + 1.0 * (0.200 >= abs(sin(40.0 * p)) ? 1.0 : 0.0) * (0.0 >= max(abs(p - 0.560) - 0.350, abs(y - 0.230) - 0.170) ? 1.0 : 0.0) + 1.0 * (0.200 >= abs(sin(40.0 * y)) ? 1.0 : 0.0) * (0.0 >= max(abs(p - 0.560) - 0.350, abs(y - 0.230) - 0.170) ? 1.0 : 0.0) + 1.0 * (0.007 >= abs(abs(y - 0.700) - 0.060) ? 1.0 : 0.0) * (0.076 >= abs(p + 0.340) ? 1.0 : 0.0) + 0.9 * (0.200 >= abs(sin(34.0 * p)) ? 1.0 : 0.0) * (0.0 >= max(abs(p + 0.360) - 0.110, abs(y - 0.420) - 0.056) ? 1.0 : 0.0);
        }
        else if (kind < 261.5)
        {
            // Somebody with horns on, blowing one
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.180, y - 0.880, 0.100, 0.100), min(max(standOval(p + 0.180, y - 0.920, 0.130, 0.130), 0.920 - y), max(max(0.105 * p + 0.995 * y - 0.846, 0.940 * p - 0.342 * y + 0.378), 0.0 - 0.909 * p - 0.417 * y + 0.112)));
            q = min(q, min(min(standLine(p, y, -0.300, 0.960, -0.400, 1.000), standLine(p, y, -0.400, 1.000, -0.420, 1.110)), min(standLine(p, y, -0.060, 0.960, 0.040, 1.000), standLine(p, y, 0.040, 1.000, 0.060, 1.110))) - 0.026);
            q = min(q, min(max(abs(p + 0.200) - 0.170 - 0.120 * (0.700 - y), abs(y - 0.500) - 0.240), min(standLine(p, y, -0.290, 0.280, -0.300, 0.040), standLine(p, y, -0.110, 0.280, -0.090, 0.040)) - 0.062));
            q = min(q, min(standOval(p + 0.270, y - 0.030, 0.110, 0.036), standOval(p + 0.050, y - 0.030, 0.110, 0.036)));
            float v = min(min(standLine(p, y, -0.080, 0.680, 0.080, 0.700), standLine(p, y, 0.080, 0.700, 0.100, 0.840)) - 0.044, min(min(standLine(p, y, -0.080, 0.840, 0.080, 0.850) - 0.020, standLine(p, y, 0.080, 0.850, 0.240, 0.920) - 0.040), standLine(p, y, 0.240, 0.920, 0.320, 1.060) - 0.066));
            v = min(v, standLine(p, y, -0.440, 0.440, -0.440, 0.440) - 0.200);
            float t = min(min(standLine(p, y, 0.480, 0.180, 0.560, 0.500), min(standLine(p, y, 0.560, 0.500, 0.500, 0.740), standLine(p, y, 0.500, 0.740, 0.560, 0.880))) - 0.044, min(standOval(p - 0.600, y - 0.910, 0.090, 0.064), max(max(0.0 - 0.970 * p - 0.243 * y + 0.851, 0.196 * p - 0.981 * y + 0.724), 0.447 * p + 0.894 * y - 1.136)));
            t = min(t, min(max(max(standOval(p - 0.760, y - 0.330, 0.330, 0.330), y - 0.300), 0.0 - y), min(max(max(0.000 * p - 1.000 * y + 0.960, 0.707 * p + 0.707 * y - 1.096), 0.0 - 0.936 * p - 0.351 * y + 0.843), max(abs(p - 0.840) - 0.014, abs(y - 0.600) - 0.340))));
            t = min(t, max(abs(p - 0.840) - 0.150, abs(y - 0.700) - 0.170));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.013 >= standLine(p, y, -0.140, 0.900, -0.140, 0.900) ? 1.0 : 0.0) + 1.1 * (0.008 >= abs(standLine(p, y, -0.440, 0.440, -0.440, 0.440) - 0.170) ? 1.0 : 0.0) + 1.2 * (0.044 >= standLine(p, y, -0.440, 0.440, -0.440, 0.440) ? 1.0 : 0.0) + 1.0 * (0.008 >= abs(abs(p + 0.440) - abs(y - 0.440)) ? 1.0 : 0.0) * (0.150 >= standLine(p, y, -0.440, 0.440, -0.440, 0.440) ? 1.0 : 0.0) + 1.0 * (0.007 >= abs(y - 0.940) ? 1.0 : 0.0) * (0.110 >= abs(p + 0.180) ? 1.0 : 0.0) + 1.1 * (0.0 >= max(abs(p + 0.160) - 0.130, abs(y - 0.420) - 0.016) ? 1.0 : 0.0) * (p >= -0.260 ? 1.0 : 0.0) + 1.0 * (0.300 >= abs(sin(30.0 * p)) ? 1.0 : 0.0) * (0.0 >= max(abs(p - 0.840) - 0.140, abs(y - 0.700) - 0.160) ? 1.0 : 0.0) + 1.3 * (0.012 >= standLine(p, y, 0.620, 0.930, 0.620, 0.930) ? 1.0 : 0.0) + 1.1 * (0.030 >= min(standLine(p, y, 0.600, 0.200, 0.600, 0.200), min(standLine(p, y, 0.720, 0.200, 0.720, 0.200), standLine(p, y, 0.840, 0.200, 0.840, 0.200))) ? 1.0 : 0.0) + 1.1 * (0.007 >= abs(standLine(p, y, 0.330, 1.080, 0.330, 1.080) - 0.050) ? 1.0 : 0.0);
        }
        else if (kind < 262.5)
        {
            // Somebody bringing the marrow home, and it is the marrow that is winning
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p - 0.480, y - 0.800, 0.076, 0.086), min(max(abs(p - 0.480) - 0.140, abs(y - 0.856) - 0.012), max(abs(p - 0.480) - 0.074, abs(y - 0.890) - 0.036)));
            q = min(q, min(standLine(p, y, 0.500, 0.660, 0.560, 0.460) - 0.090, min(min(standLine(p, y, 0.540, 0.400, 0.460, 0.220), standLine(p, y, 0.460, 0.220, 0.520, 0.030)), min(standLine(p, y, 0.590, 0.400, 0.660, 0.220), standLine(p, y, 0.660, 0.220, 0.780, 0.080))) - 0.050));
            q = min(q, min(standOval(p - 0.480, y - 0.030, 0.090, 0.034), standLine(p, y, 0.460, 0.660, 0.360, 0.440) - 0.036));
            float v = min(standOval(p + 0.220, y - 0.560, 0.480, 0.200), min(standOval(p + 0.420, y - 0.580, 0.260, 0.190), min(standLine(p, y, 0.240, 0.600, 0.340, 0.680) - 0.030, max(max(0.908 * p - 0.419 * y - 0.004, 0.0 - 0.530 * p + 0.848 * y - 0.541), 0.0 - 0.970 * p - 0.243 * y + 0.446) + 0.020)));
            float t = min(max(max(abs(p + 0.200) - 0.300 - 0.300 * (y - 0.300), abs(y - 0.310) - 0.070), 0.0 - y), min(standLine(p, y, 0.060, 0.260, 0.380, 0.420) - 0.018, abs(standLine(p, y, -0.420, 0.110, -0.420, 0.110) - 0.090) - 0.020));
            t = min(t, min(standLine(p, y, -0.420, 0.110, -0.200, 0.260) - 0.016, min(standLine(p, y, 0.020, 0.260, 0.060, 0.030) - 0.018, max(abs(p + 0.840) - 0.020, abs(y - 0.260) - 0.260))));
            t = min(t, min(max(abs(p + 0.840) - 0.130, abs(y - 0.520) - 0.080), min(standOval(p - 0.880, y - 0.070, 0.070, 0.070), standLine(p, y, 0.940, 0.130, 0.940, 0.130) - 0.036)));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.012 >= standLine(p, y, 0.440, 0.810, 0.440, 0.810) ? 1.0 : 0.0) + 0.9 * (0.007 >= min(abs(y - 0.560 - 0.100 * cos(3.0 * (p + 0.220))), min(abs(y - 0.560), abs(y - 0.560 + 0.100 * cos(3.0 * (p + 0.220))))) ? 1.0 : 0.0) * (0.0 >= standOval(p + 0.220, y - 0.560, 0.440, 0.160) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(max(abs(p + 0.840) - 0.100, abs(abs(y - 0.520) - 0.026) - 0.007), 0.0) ? 1.0 : 0.0) + 1.1 * (0.020 >= standLine(p, y, -0.420, 0.110, -0.420, 0.110) ? 1.0 : 0.0) + 1.0 * (0.007 >= abs(y - 0.350) ? 1.0 : 0.0) * (0.280 >= abs(p + 0.200) ? 1.0 : 0.0) + 1.2 * (0.009 >= standLine(p, y, 0.950, 0.140, 0.950, 0.140) ? 1.0 : 0.0) + 1.0 * (0.200 >= abs(sin(30.0 * p)) ? 1.0 : 0.0) * (0.0 >= standOval(p - 0.880, y - 0.070, 0.050, 0.050) ? 1.0 : 0.0) + 1.1 * (0.0 >= max(abs(p - 0.480) - 0.070, abs(y - 0.872) - 0.007) ? 1.0 : 0.0);
        }
        else if (kind < 263.5)
        {
            // A mouse with a key in it, and a cat who has been had
            float p = b < 0.5 ? x : -x;
            float q = min(max(standOval(p + 0.340, y - 0.060, 0.330, 0.330), 0.060 - y), min(max(max(0.0 - 0.894 * p - 0.447 * y - 0.045, 0.525 * p + 0.851 * y - 0.150), 0.135 * p - 0.991 * y + 0.070), standLine(p, y, 0.130, 0.090, 0.130, 0.090) - 0.026));
            q = min(q, min(standOval(p + 0.170, y - 0.390, 0.070, 0.090), min(standLine(p, y, -0.500, 0.050, -0.500, 0.050) - 0.050, standLine(p, y, -0.180, 0.050, -0.180, 0.050) - 0.050)));
            q = min(q, min(standLine(p, y, -0.660, 0.100, -0.800, 0.080), min(standLine(p, y, -0.800, 0.080, -0.860, 0.200), standLine(p, y, -0.860, 0.200, -0.960, 0.160))) - 0.014);
            float v = min(standLine(p, y, -0.420, 0.380, -0.420, 0.540) - 0.020, min(abs(standOval(p + 0.510, y - 0.630, 0.080, 0.070)) - 0.022, abs(standOval(p + 0.330, y - 0.630, 0.080, 0.070)) - 0.022));
            float t = min(standOval(p - 0.660, y - 0.330, 0.170, 0.330), min(standOval(p - 0.560, y - 0.740, 0.150, 0.130), min(max(max(0.514 * p - 0.857 * y + 0.461, 0.822 * p + 0.569 * y - 0.911), 0.0 - 0.999 * p + 0.053 * y + 0.378), max(max(0.0 - 0.514 * p - 0.857 * y + 1.038, 0.999 * p + 0.053 * y - 0.741), 0.0 - 0.822 * p + 0.569 * y + 0.009))));
            t = min(t, min(min(standLine(p, y, 0.560, 0.360, 0.500, 0.030), standLine(p, y, 0.660, 0.300, 0.640, 0.030)) - 0.050, min(standOval(p - 0.480, y - 0.030, 0.080, 0.034), min(standOval(p - 0.620, y - 0.030, 0.080, 0.034), standOval(p - 0.780, y - 0.090, 0.130, 0.090)))));
            t = min(t, min(standLine(p, y, 0.880, 0.050, 0.980, 0.160), min(standLine(p, y, 0.980, 0.160, 0.920, 0.360), standLine(p, y, 0.920, 0.360, 0.980, 0.460))) - 0.034);
            d = min(min(q, v), t);
            lamp = 1.4 * (0.024 >= min(standLine(p, y, 0.500, 0.760, 0.500, 0.760), standLine(p, y, 0.610, 0.760, 0.610, 0.760)) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(max(0.000 * p + 1.000 * y - 0.710, 0.768 * p - 0.640 * y + 0.009), 0.0 - 0.768 * p - 0.640 * y + 0.862) ? 1.0 : 0.0) + 1.0 * (0.006 >= min(min(standLine(p, y, 0.500, 0.690, 0.340, 0.720), standLine(p, y, 0.500, 0.670, 0.340, 0.660)), min(standLine(p, y, 0.610, 0.690, 0.770, 0.720), standLine(p, y, 0.610, 0.670, 0.770, 0.660))) ? 1.0 : 0.0) + 1.4 * (0.018 >= standLine(p, y, 0.000, 0.170, 0.000, 0.170) ? 1.0 : 0.0) + 1.0 * (0.007 >= abs(standOval(p + 0.170, y - 0.390, 0.044, 0.060)) ? 1.0 : 0.0) + 1.0 * (0.007 >= abs(abs(p + 0.340) - 0.080) ? 1.0 : 0.0) * (0.110 >= abs(y - 0.200) ? 1.0 : 0.0) + 1.2 * (0.020 >= min(min(standLine(p, y, -0.500, 0.050, -0.500, 0.050), standLine(p, y, -0.180, 0.050, -0.180, 0.050)), 9.0) ? 1.0 : 0.0) + 1.0 * (0.008 >= abs(abs(y - 0.460) - 0.050) ? 1.0 : 0.0) * (0.110 >= abs(p - 0.690) ? 1.0 : 0.0) + 1.0 * (0.012 >= min(standLine(p, y, -0.560, 0.180, -0.560, 0.180), min(standLine(p, y, -0.340, 0.330, -0.340, 0.330), standLine(p, y, -0.200, 0.250, -0.200, 0.250))) ? 1.0 : 0.0);
        }
        else if (kind < 264.5)
        {
            // A horse at the top half of its door, and somebody who has brought the wrong thing
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p + 0.360) - 0.300, abs(y - 0.250) - 0.250), min(max(abs(p + 0.740) - 0.040, abs(y - 0.620) - 0.620), min(max(abs(p - 0.020) - 0.040, abs(y - 0.620) - 0.620), max(abs(p + 0.360) - 0.460, abs(y - 1.220) - 0.040))));
            float v = min(standLine(p, y, -0.480, 0.520, -0.320, 0.900) - 0.130, min(standOval(p + 0.260, y - 0.960, 0.130, 0.100), min(standLine(p, y, -0.220, 0.930, 0.060, 0.740) - 0.074, standOval(p - 0.080, y - 0.720, 0.086, 0.070))));
            v = min(v, min(max(max(0.243 * p - 0.970 * y + 1.072, 0.908 * p + 0.419 * y - 0.200), 0.0 - 0.991 * p + 0.132 * y - 0.472), min(max(max(0.0 - 0.394 * p - 0.919 * y + 0.861, 0.990 * p + 0.141 * y + 0.025), 0.0 - 0.910 * p + 0.414 * y - 0.649), standLine(p, y, -0.560, 0.620, -0.420, 0.960) - 0.060)));
            float t = min(standOval(p - 0.720, y - 0.640, 0.070, 0.080), min(standLine(p, y, 0.720, 0.520, 0.740, 0.320) - 0.086, min(standLine(p, y, 0.700, 0.260, 0.660, 0.030), standLine(p, y, 0.780, 0.260, 0.840, 0.030)) - 0.042));
            t = min(t, min(standLine(p, y, 0.690, 0.500, 0.480, 0.600) - 0.032, min(max(abs(p - 0.440) - 0.050, abs(y - 0.640) - 0.080), min(max(abs(p - 0.720) - 0.110, abs(y - 0.690) - 0.012), max(abs(p - 0.720) - 0.060, abs(y - 0.720) - 0.034)))));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.018 >= standLine(p, y, -0.180, 0.960, -0.180, 0.960) ? 1.0 : 0.0) + 1.2 * (0.014 >= standLine(p, y, 0.110, 0.735, 0.110, 0.735) ? 1.0 : 0.0) + 1.0 * (0.007 >= standLine(p, y, 0.030, 0.690, 0.110, 0.680) ? 1.0 : 0.0) + 1.0 * (0.007 >= min(abs(p + 0.560), min(abs(p + 0.460), min(abs(p + 0.360), min(abs(p + 0.260), abs(p + 0.160))))) ? 1.0 : 0.0) * (0.230 >= abs(y - 0.250) ? 1.0 : 0.0) + 1.1 * (0.010 >= min(abs(y - 0.420), abs(y - 0.080)) ? 1.0 : 0.0) * (0.290 >= abs(p + 0.360) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p + 0.120) - 0.040, abs(y - 0.330) - 0.014) ? 1.0 : 0.0) + 0.9 * (0.007 >= min(standLine(p, y, -0.540, 0.700, -0.440, 0.720), min(standLine(p, y, -0.490, 0.800, -0.390, 0.820), standLine(p, y, -0.440, 0.900, -0.340, 0.920))) ? 1.0 : 0.0) + 1.3 * (0.0 >= max(abs(p - 0.440) - 0.036, abs(y - 0.650) - 0.010) ? 1.0 : 0.0) + 1.3 * (0.011 >= standLine(p, y, 0.680, 0.650, 0.680, 0.650) ? 1.0 : 0.0);
        }
        else if (kind < 265.5)
        {
            // Somebody being taken for a walk by a dog who knows the way
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p - 0.300, y - 0.480, 0.330, 0.150), min(standOval(p - 0.560, y - 0.550, 0.130, 0.140), min(standLine(p, y, 0.620, 0.620, 0.680, 0.760) - 0.090, min(standOval(p - 0.700, y - 0.830, 0.120, 0.104), standLine(p, y, 0.760, 0.810, 0.920, 0.780) - 0.052))));
            q = min(q, min(min(standLine(p, y, 0.040, 0.420, -0.060, 0.220), standLine(p, y, -0.060, 0.220, -0.120, 0.030)), min(standLine(p, y, 0.120, 0.400, 0.180, 0.200), standLine(p, y, 0.180, 0.200, 0.080, 0.040))) - 0.040);
            q = min(q, min(min(standLine(p, y, 0.540, 0.440, 0.700, 0.260), standLine(p, y, 0.700, 0.260, 0.820, 0.300)), min(standLine(p, y, 0.480, 0.420, 0.500, 0.200), standLine(p, y, 0.500, 0.200, 0.620, 0.060))) - 0.038);
            q = min(q, min(standOval(p - 0.620, y - 0.800, 0.050, 0.120), standLine(p, y, -0.010, 0.540, -0.120, 0.760) - 0.028));
            float v = min(standOval(p + 0.800, y - 0.800, 0.070, 0.078), min(standLine(p, y, -0.760, 0.700, -0.660, 0.520) - 0.078, min(min(standLine(p, y, -0.640, 0.480, -0.480, 0.360), standLine(p, y, -0.480, 0.360, -0.400, 0.440)), min(standLine(p, y, -0.660, 0.460, -0.700, 0.280), standLine(p, y, -0.700, 0.280, -0.860, 0.200))) - 0.040));
            v = min(v, min(standLine(p, y, -0.720, 0.680, -0.440, 0.700) - 0.030, standLine(p, y, -0.740, 0.700, -0.920, 0.560) - 0.030));
            float t = min(standLine(p, y, -0.440, 0.700, 0.640, 0.700) - 0.010, min(standOval(p + 0.640, y - 0.960, 0.110, 0.030), standOval(p + 0.640, y - 0.990, 0.060, 0.050)));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.015 >= standLine(p, y, 0.740, 0.860, 0.740, 0.860) ? 1.0 : 0.0) + 1.3 * (0.018 >= standLine(p, y, 0.930, 0.800, 0.930, 0.800) ? 1.0 : 0.0) + 1.1 * (0.014 >= abs(standLine(p, y, 0.600, 0.690, 0.720, 0.710)) ? 1.0 : 0.0) + 1.0 * (0.0 >= min(standOval(p - 0.220, y - 0.520, 0.080, 0.050), standOval(p - 0.440, y - 0.460, 0.060, 0.044)) ? 1.0 : 0.0) + 1.3 * (0.011 >= standLine(p, y, -0.760, 0.810, -0.760, 0.810) ? 1.0 : 0.0) + 1.1 * (0.0 >= standOval(p + 0.740, y - 0.770, 0.020, 0.024) ? 1.0 : 0.0) + 0.9 * (0.007 >= min(standLine(p, y, -0.980, 0.420, -0.860, 0.420), min(standLine(p, y, -0.960, 0.340, -0.800, 0.340), standLine(p, y, -0.980, 0.120, -0.840, 0.120))) ? 1.0 : 0.0) + 1.0 * (0.006 >= abs(y - 0.968) ? 1.0 : 0.0) * (0.055 >= abs(p + 0.640) ? 1.0 : 0.0);
        }
        else if (kind < 266.5)
        {
            // A bear in a small tin bath, and somebody with a brush
            float p = b < 0.5 ? x : -x;
            float q = max(abs(p + 0.160) - 0.420 - 0.200 * (y - 0.180), abs(y - 0.200) - 0.160);
            q = min(q, max(abs(p + 0.160) - 0.480, abs(y - 0.370) - 0.020));
            float v = min(standOval(p + 0.200, y - 0.560, 0.210, 0.260), min(standOval(p + 0.080, y - 0.900, 0.150, 0.126), min(standLine(p, y, 0.020, 0.870, 0.180, 0.830) - 0.060, min(standLine(p, y, -0.150, 0.980, -0.230, 0.780) - 0.050, standLine(p, y, -0.100, 0.460, 0.060, 0.400) - 0.054))));
            v = min(v, min(standLine(p, y, -0.440, 0.440, -0.440, 0.440) - 0.090, min(standLine(p, y, 0.140, 0.450, 0.140, 0.450) - 0.080, min(standLine(p, y, -0.300, 0.420, -0.300, 0.420) - 0.070, min(standLine(p, y, -0.080, 1.040, -0.080, 1.040) - 0.060, standLine(p, y, 0.000, 1.030, 0.000, 1.030) - 0.046)))));
            float t = min(standOval(p - 0.720, y - 0.820, 0.070, 0.080), min(standLine(p, y, 0.720, 0.690, 0.720, 0.440) - 0.090, min(standLine(p, y, 0.680, 0.380, 0.660, 0.030), standLine(p, y, 0.770, 0.380, 0.790, 0.030)) - 0.044));
            t = min(t, min(min(standLine(p, y, 0.690, 0.660, 0.520, 0.600), standLine(p, y, 0.520, 0.600, 0.330, 0.700)) - 0.032, min(max(abs(p - 0.260) - 0.090, abs(y - 0.710) - 0.026), min(standOval(p - 0.730, y - 0.900, 0.076, 0.044), standLine(p, y, -0.860, 0.000, -0.860, 0.300) - 0.016))));
            t = min(t, max(abs(p + 0.860) - 0.080 - 0.050 * (y - 0.300), abs(y - 0.360) - 0.080));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.016 >= standLine(p, y, -0.020, 0.930, -0.020, 0.930) ? 1.0 : 0.0) + 1.3 * (0.020 >= standLine(p, y, 0.225, 0.850, 0.225, 0.850) ? 1.0 : 0.0) + 1.0 * (0.006 >= standLine(p, y, 0.100, 0.800, 0.210, 0.800) ? 1.0 : 0.0) + 1.1 * (0.007 >= min(abs(standLine(p, y, -0.440, 0.440, -0.440, 0.440) - 0.060), min(abs(standLine(p, y, 0.140, 0.450, 0.140, 0.450) - 0.050), abs(standLine(p, y, -0.300, 0.420, -0.300, 0.420) - 0.044))) ? 1.0 : 0.0) + 1.0 * (0.007 >= min(abs(y - 0.120), abs(y - 0.260)) ? 1.0 : 0.0) * (0.400 >= abs(p + 0.160) ? 1.0 : 0.0) + 1.1 * (0.012 >= abs(abs(p + 0.160) - 0.440) ? 1.0 : 0.0) * (0.040 >= abs(y - 0.300) ? 1.0 : 0.0) + 1.2 * (0.006 >= min(abs(standLine(p, y, 0.420, 0.980, 0.420, 0.980) - 0.040), min(abs(standLine(p, y, 0.520, 1.100, 0.520, 1.100) - 0.028), min(abs(standLine(p, y, -0.480, 0.900, -0.480, 0.900) - 0.034), abs(standLine(p, y, -0.600, 1.060, -0.600, 1.060) - 0.024)))) ? 1.0 : 0.0) + 1.3 * (0.011 >= standLine(p, y, 0.680, 0.830, 0.680, 0.830) ? 1.0 : 0.0) + 1.0 * (0.007 >= min(abs(p - 0.200), min(abs(p - 0.240), min(abs(p - 0.280), abs(p - 0.320)))) ? 1.0 : 0.0) * (0.012 >= abs(y - 0.674) ? 1.0 : 0.0);
        }
        else if (kind < 267.5)
        {
            // Two otters asleep on their backs, holding hands so as not to wake up somewhere else
            float p = b < 0.5 ? x : -x;
            s = abs(p);
            float q = min(standOval(s - 0.460, y - 0.170, 0.320, 0.110), min(standOval(s - 0.480, y - 0.240, 0.200, 0.080), min(standOval(s - 0.180, y - 0.300, 0.110, 0.104), standOval(s - 0.160, y - 0.400, 0.050, 0.034))));
            q = min(q, min(standLine(s, y, 0.700, 0.200, 0.840, 0.360) - 0.044, min(standOval(s - 0.860, y - 0.390, 0.040, 0.070), standLine(s, y, 0.660, 0.220, 0.720, 0.420) - 0.040)));
            q = min(q, min(standOval(s - 0.730, y - 0.450, 0.040, 0.066), standLine(s, y, 0.780, 0.160, 0.960, 0.130) - 0.036));
            float v = min(min(standLine(s, y, 0.300, 0.300, 0.200, 0.480), standLine(s, y, 0.200, 0.480, 0.000, 0.560)) - 0.034, min(standLine(s, y, 0.420, 0.300, 0.500, 0.400), standLine(s, y, 0.500, 0.400, 0.440, 0.440)) - 0.032);
            float t = min(standOval(p - 0.470, y - 0.500, 0.070, 0.060), min(standOval(p + 0.450, y - 0.360, 0.120, 0.050), min(standOval(p + 0.420, y - 0.440, 0.050, 0.044), max(max(0.000 * p - 1.000 * y + 0.360, 0.0 - 0.981 * p - 0.196 * y - 0.518), 0.581 * p + 0.814 * y - 0.014))));
            d = min(min(q, v), t);
            lamp = 1.1 * (0.007 >= abs(standOval(s - 0.140, y - 0.320, 0.026, 0.012)) ? 1.0 : 0.0) * (0.322 >= y ? 1.0 : 0.0) + 1.3 * (0.0 >= standOval(s - 0.080, y - 0.290, 0.018, 0.022) ? 1.0 : 0.0) + 1.0 * (0.005 >= min(standLine(s, y, 0.110, 0.260, 0.200, 0.230), standLine(s, y, 0.110, 0.270, 0.210, 0.270)) ? 1.0 : 0.0) + 1.2 * (0.022 >= standLine(p, y, 0.000, 0.560, 0.000, 0.560) ? 1.0 : 0.0) + 1.1 * (0.006 >= min(abs(p - 0.440), min(abs(p - 0.470), abs(p - 0.500))) ? 1.0 : 0.0) * (0.040 >= abs(y - 0.505) ? 1.0 : 0.0) + 1.3 * (0.009 >= standLine(p, y, -0.400, 0.450, -0.400, 0.450) ? 1.0 : 0.0) + 1.0 * (0.007 >= abs(abs(y - 0.080) - 0.020 * sin(18.0 * p)) ? 1.0 : 0.0) + 1.2 * (0.014 >= min(standLine(s, y, 0.850, 0.400, 0.850, 0.400), standLine(s, y, 0.728, 0.460, 0.728, 0.460)) ? 1.0 : 0.0) + 1.3 * (0.012 >= min(standLine(p, y, -0.200, 0.780, -0.200, 0.780), min(standLine(p, y, 0.260, 0.900, 0.260, 0.900), standLine(p, y, 0.040, 1.040, 0.040, 1.040))) ? 1.0 : 0.0);
        }
        else if (kind < 268.5)
        {
            // A goat on the roof of a car, where the view is better
            float p = b < 0.5 ? x : -x;
            float q = min(max(max(abs(p) - 0.680, abs(y - 0.260) - 0.120), 0.0 - y), min(max(abs(p + 0.060) - 0.300 - 0.500 * (0.560 - y), abs(y - 0.470) - 0.100), min(standLine(p, y, -0.420, 0.120, -0.420, 0.120) - 0.120, standLine(p, y, 0.420, 0.120, 0.420, 0.120) - 0.120)));
            q = min(q, min(standOval(p - 0.660, y - 0.270, 0.070, 0.110), max(abs(p + 0.700) - 0.040, abs(y - 0.200) - 0.030)));
            float v = min(standOval(p + 0.080, y - 0.860, 0.230, 0.110), min(min(standLine(p, y, -0.260, 0.800, -0.240, 0.590), standLine(p, y, -0.180, 0.800, -0.160, 0.590)), min(standLine(p, y, 0.040, 0.800, 0.060, 0.590), standLine(p, y, 0.100, 0.800, 0.140, 0.590))) - 0.026);
            v = min(v, min(standLine(p, y, 0.100, 0.900, 0.200, 1.020) - 0.066, min(standLine(p, y, 0.200, 1.050, 0.320, 1.000) - 0.052, min(max(max(0.164 * p + 0.986 * y - 1.006, 0.965 * p - 0.263 * y - 0.034), 0.0 - 0.970 * p - 0.243 * y + 0.471), min(standLine(p, y, 0.190, 1.090, 0.120, 1.180), standLine(p, y, 0.120, 1.180, 0.020, 1.170)) - 0.020))));
            v = min(v, min(standLine(p, y, 0.160, 1.050, 0.070, 1.020) - 0.022, standLine(p, y, -0.290, 0.900, -0.350, 0.990) - 0.026));
            float t = min(standOval(p - 0.860, y - 0.660, 0.060, 0.070), min(standLine(p, y, 0.860, 0.560, 0.870, 0.340) - 0.074, min(standLine(p, y, 0.840, 0.300, 0.820, 0.030), standLine(p, y, 0.900, 0.300, 0.920, 0.030)) - 0.036));
            t = min(t, min(min(standLine(p, y, 0.840, 0.540, 0.700, 0.680), standLine(p, y, 0.700, 0.680, 0.660, 0.820)) - 0.026, max(abs(p + 0.860) - 0.016, abs(y - 0.440) - 0.440)));
            t = min(t, standLine(p, y, -0.860, 0.940, -0.860, 0.940) - 0.120);
            d = min(min(q, v), t);
            lamp = 1.2 * (0.0 >= max(abs(p + 0.060) - 0.250 - 0.450 * (0.540 - y), abs(y - 0.460) - 0.066) ? 1.0 : 0.0) * (abs(p + 0.040) >= 0.012 ? 1.0 : 0.0) + 1.4 * (0.034 >= standLine(p, y, 0.690, 0.290, 0.690, 0.290) ? 1.0 : 0.0) + 1.1 * (0.044 >= min(standLine(p, y, -0.420, 0.120, -0.420, 0.120), standLine(p, y, 0.420, 0.120, 0.420, 0.120)) ? 1.0 : 0.0) + 1.0 * (0.006 >= abs(y - 0.290) ? 1.0 : 0.0) * (0.600 >= abs(p) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p - 0.080) - 0.030, abs(y - 0.320) - 0.007) ? 1.0 : 0.0) + 1.4 * (0.012 >= standLine(p, y, 0.240, 1.060, 0.240, 1.060) ? 1.0 : 0.0) + 1.0 * (0.007 >= standLine(p, y, 0.330, 0.980, 0.400, 0.960) ? 1.0 : 0.0) + 1.3 * (0.007 >= abs(standLine(p, y, -0.860, 0.940, -0.860, 0.940) - 0.096) ? 1.0 : 0.0) + 1.3 * (0.0 >= max(abs(p + 0.860) - 0.066, abs(y - 0.940) - 0.018) ? 1.0 : 0.0) + 1.3 * (0.010 >= standLine(p, y, 0.830, 0.670, 0.830, 0.670) ? 1.0 : 0.0);
        }
        else if (kind < 269.5)
        {
            // A giraffe having a drink, which takes some arranging
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.260, y - 0.700, 0.280, 0.140), min(standLine(p, y, -0.440, 0.760, -0.120, 0.640) - 0.110, standOval(p + 0.080, y - 0.660, 0.120, 0.130)));
            q = min(q, min(min(standLine(p, y, -0.460, 0.660, -0.520, 0.340), standLine(p, y, -0.520, 0.340, -0.500, 0.030)), min(standLine(p, y, -0.360, 0.640, -0.360, 0.340), standLine(p, y, -0.360, 0.340, -0.380, 0.030))) - 0.034);
            q = min(q, min(min(standLine(p, y, -0.060, 0.600, -0.200, 0.300), standLine(p, y, -0.200, 0.300, -0.260, 0.030)), min(standLine(p, y, 0.000, 0.600, 0.260, 0.340), standLine(p, y, 0.260, 0.340, 0.420, 0.030))) - 0.034);
            float v = min(standLine(p, y, 0.000, 0.700, 0.300, 0.480) - 0.066, min(standLine(p, y, 0.300, 0.480, 0.560, 0.200) - 0.048, min(standLine(p, y, 0.580, 0.190, 0.660, 0.090) - 0.044, min(max(max(0.000 * p - 1.000 * y + 0.240, 0.970 * p - 0.243 * y - 0.563), 0.0 - 0.625 * p + 0.781 * y + 0.162), standLine(p, y, 0.600, 0.220, 0.690, 0.260) - 0.012))));
            v = min(v, min(standLine(p, y, -0.540, 0.740, -0.620, 0.480) - 0.012, standOval(p + 0.624, y - 0.450, 0.024, 0.060)));
            float t = min(max(abs(p - 0.720) - 0.200, abs(y - 0.020) - 0.020), min(standOval(p - 0.880, y - 0.170, 0.050, 0.080), min(standLine(p, y, 0.880, 0.280, 0.880, 0.280) - 0.040, min(standLine(p, y, 0.860, 0.100, 0.850, 0.030), standLine(p, y, 0.900, 0.100, 0.900, 0.030)) - 0.010)));
            t = min(t, min(max(abs(p + 0.880) - 0.024, abs(y - 0.460) - 0.460), min(standOval(p + 0.860, y - 0.980, 0.240, 0.070), standOval(p + 0.800, y - 1.060, 0.150, 0.060))));
            d = min(min(q, v), t);
            lamp = 1.1 * (0.0 >= min(min(standOval(p + 0.420, y - 0.740, 0.046, 0.044), standOval(p + 0.300, y - 0.700, 0.050, 0.046)), min(standOval(p + 0.170, y - 0.720, 0.046, 0.044), standOval(p + 0.080, y - 0.640, 0.040, 0.040))) ? 1.0 : 0.0) + 1.1 * (0.022 >= min(min(standLine(p, y, 0.090, 0.630, 0.090, 0.630), standLine(p, y, 0.190, 0.560, 0.190, 0.560)), min(standLine(p, y, 0.290, 0.490, 0.290, 0.490), min(standLine(p, y, 0.380, 0.390, 0.380, 0.390), standLine(p, y, 0.470, 0.300, 0.470, 0.300)))) ? 1.0 : 0.0) + 1.4 * (0.011 >= standLine(p, y, 0.610, 0.180, 0.610, 0.180) ? 1.0 : 0.0) + 1.2 * (0.014 >= min(standLine(p, y, 0.670, 0.330, 0.670, 0.330), standLine(p, y, 0.700, 0.264, 0.700, 0.264)) ? 1.0 : 0.0) + 1.3 * (0.007 >= abs(y - 0.028) ? 1.0 : 0.0) * (0.180 >= abs(p - 0.720) ? 1.0 : 0.0) + 1.4 * (0.009 >= standLine(p, y, 0.870, 0.290, 0.870, 0.290) ? 1.0 : 0.0) + 1.2 * (0.009 >= standLine(p, y, 0.840, 0.276, 0.800, 0.270) ? 1.0 : 0.0) + 1.0 * (0.006 >= min(abs(standLine(p, y, 0.660, 0.030, 0.660, 0.030) - 0.060), abs(standLine(p, y, 0.660, 0.030, 0.660, 0.030) - 0.110)) ? 1.0 : 0.0) * (y >= 0.030 ? 1.0 : 0.0);
        }
        return float3(d, lamp, 0.0);
    }

    float3 standPart17(float kind, float x, float y, float a, float b)
    {
        float s = abs(x);
        float d = 9.0;
        float lamp = 0.0;
        if (kind < 270.5)
        {
            // A moose in a bus shelter, who will not be getting the bus
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p + 0.080) - 0.760, abs(y - 1.120) - 0.036), min(max(abs(p + 0.800) - 0.020, abs(y - 0.560) - 0.560), min(max(abs(p - 0.640) - 0.020, abs(y - 0.560) - 0.560), max(abs(p + 0.640) - 0.160, abs(y - 0.260) - 0.020))));
            q = min(q, min(max(abs(p - 0.880) - 0.016, abs(y - 0.480) - 0.480), max(abs(p - 0.880) - 0.090, abs(y - 0.900) - 0.090)));
            float v = min(standOval(p + 0.180, y - 0.560, 0.270, 0.140), min(standOval(p + 0.020, y - 0.640, 0.150, 0.130), min(standLine(p, y, 0.060, 0.660, 0.180, 0.760) - 0.080, min(standLine(p, y, 0.200, 0.780, 0.380, 0.640) - 0.060, standOval(p - 0.390, y - 0.620, 0.074, 0.060)))));
            v = min(v, min(min(standLine(p, y, -0.380, 0.500, -0.390, 0.030), standLine(p, y, -0.270, 0.480, -0.260, 0.030)), min(standLine(p, y, -0.020, 0.500, -0.030, 0.030), standLine(p, y, 0.080, 0.520, 0.090, 0.030))) - 0.034);
            v = min(v, min(standOval(p - 0.220, y - 0.560, 0.026, 0.070), min(standOval(p - 0.080, y - 0.940, 0.140, 0.050), min(standOval(p - 0.360, y - 0.940, 0.140, 0.050), standLine(p, y, 0.200, 0.840, 0.220, 0.920) - 0.026))));
            v = min(v, min(min(standLine(p, y, -0.020, 0.960, -0.060, 1.050), standLine(p, y, 0.060, 0.970, 0.050, 1.060)), min(standLine(p, y, 0.380, 0.970, 0.390, 1.060), standLine(p, y, 0.460, 0.960, 0.500, 1.050))) - 0.016);
            float t = min(standOval(p + 0.640, y - 0.640, 0.060, 0.070), min(standLine(p, y, -0.640, 0.540, -0.640, 0.320) - 0.080, min(min(standLine(p, y, -0.640, 0.310, -0.500, 0.310), standLine(p, y, -0.500, 0.310, -0.500, 0.030)) - 0.036, max(abs(p + 0.640) - 0.080, abs(y - 0.704) - 0.012))));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.013 >= standLine(p, y, 0.240, 0.780, 0.240, 0.780) ? 1.0 : 0.0) + 1.2 * (0.013 >= standLine(p, y, 0.420, 0.640, 0.420, 0.640) ? 1.0 : 0.0) + 1.0 * (0.012 >= abs(abs(y - 0.900) - 0.036) ? 1.0 : 0.0) * (0.066 >= abs(p - 0.880) ? 1.0 : 0.0) + 1.1 * (0.008 >= abs(y - 1.120) ? 1.0 : 0.0) * (0.720 >= abs(p + 0.080) ? 1.0 : 0.0) + 1.3 * (0.010 >= standLine(p, y, -0.600, 0.650, -0.600, 0.650) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p + 0.540) - 0.074, abs(y - 0.460) - 0.050) ? 1.0 : 0.0) * (0.700 >= abs(sin(60.0 * y)) ? 1.0 : 0.0) + 0.9 * (0.006 >= min(standLine(p, y, -0.960, 1.060, -0.990, 0.940), min(standLine(p, y, 0.740, 0.700, 0.710, 0.580), min(standLine(p, y, 0.980, 0.640, 0.950, 0.520), standLine(p, y, -0.920, 0.520, -0.950, 0.400)))) ? 1.0 : 0.0);
        }
        else if (kind < 271.5)
        {
            // A hen on a bicycle, with this morning's in the basket
            float p = b < 0.5 ? x : -x;
            float q = min(abs(standLine(p, y, -0.420, 0.240, -0.420, 0.240) - 0.210) - 0.018, abs(standLine(p, y, 0.440, 0.240, 0.440, 0.240) - 0.210) - 0.018);
            q = min(q, min(min(standLine(p, y, -0.420, 0.240, -0.240, 0.520), standLine(p, y, -0.240, 0.520, 0.300, 0.540)), min(standLine(p, y, -0.260, 0.480, 0.000, 0.220), min(standLine(p, y, 0.000, 0.220, 0.320, 0.520), standLine(p, y, -0.420, 0.240, 0.000, 0.220)))) - 0.018);
            q = min(q, min(min(standLine(p, y, 0.440, 0.240, 0.300, 0.660), standLine(p, y, 0.300, 0.660, 0.200, 0.690)) - 0.018, standLine(p, y, -0.330, 0.560, -0.180, 0.560) - 0.026));
            float v = min(standOval(p + 0.220, y - 0.770, 0.210, 0.170), min(max(max(0.707 * p - 0.707 * y + 0.834, 0.419 * p + 0.908 * y - 0.726), 0.0 - 0.809 * p - 0.588 * y + 0.191), min(standLine(p, y, -0.080, 0.840, 0.000, 0.980) - 0.076, standOval(p - 0.010, y - 1.020, 0.080, 0.078))));
            v = min(v, min(max(max(0.0 - 1.000 * p + 0.000 * y + 0.070, 0.217 * p - 0.976 * y + 0.951), 0.406 * p + 0.914 * y - 0.988), min(standLine(p, y, -0.030, 1.110, -0.030, 1.110), min(standLine(p, y, 0.020, 1.120, 0.020, 1.120), standLine(p, y, 0.066, 1.096, 0.066, 1.096))) - 0.030));
            v = min(v, min(standLine(p, y, -0.120, 0.760, 0.200, 0.700) - 0.034, min(standLine(p, y, -0.180, 0.620, -0.060, 0.400), standLine(p, y, -0.060, 0.400, 0.010, 0.170)) - 0.022));
            float t = min(max(abs(p - 0.500) - 0.110 - 0.140 * (y - 0.640), abs(y - 0.640) - 0.080), min(standOval(p - 0.440, y - 0.750, 0.044, 0.056), min(standOval(p - 0.520, y - 0.760, 0.044, 0.056), standOval(p - 0.590, y - 0.740, 0.040, 0.050))));
            t = min(t, min(standOval(p + 0.780, y - 0.040, 0.050, 0.040), standOval(p + 0.920, y - 0.040, 0.050, 0.040)));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.013 >= standLine(p, y, 0.030, 1.040, 0.030, 1.040) ? 1.0 : 0.0) + 1.0 * (0.008 >= abs(standOval(p + 0.220, y - 0.770, 0.110, 0.080)) ? 1.0 : 0.0) * (0.780 >= y ? 1.0 : 0.0) + 1.2 * (0.030 >= min(standLine(p, y, -0.420, 0.240, -0.420, 0.240), min(standLine(p, y, 0.440, 0.240, 0.440, 0.240), standLine(p, y, 0.000, 0.220, 0.000, 0.220))) ? 1.0 : 0.0) + 0.8 * (0.006 >= min(abs(abs(p + 0.420) - abs(y - 0.240)), min(abs(abs(p - 0.440) - abs(y - 0.240)), 9.0)) ? 1.0 : 0.0) * (0.190 >= min(standLine(p, y, -0.420, 0.240, -0.420, 0.240), standLine(p, y, 0.440, 0.240, 0.440, 0.240)) ? 1.0 : 0.0) + 1.0 * (0.007 >= min(abs(y - 0.610), abs(y - 0.670)) ? 1.0 : 0.0) * (0.110 >= abs(p - 0.500) ? 1.0 : 0.0) + 1.0 * (0.200 >= abs(sin(40.0 * p)) ? 1.0 : 0.0) * (0.0 >= max(abs(p - 0.500) - 0.110, abs(y - 0.640) - 0.070) ? 1.0 : 0.0) + 1.2 * (0.012 >= min(standLine(p, y, 0.440, 0.770, 0.440, 0.770), min(standLine(p, y, 0.520, 0.780, 0.520, 0.780), standLine(p, y, 0.590, 0.760, 0.590, 0.760))) ? 1.0 : 0.0) + 1.1 * (0.007 >= min(standLine(p, y, -0.780, 0.050, -0.740, 0.080), standLine(p, y, -0.920, 0.050, -0.960, 0.080)) ? 1.0 : 0.0);
        }
        else if (kind < 272.5)
        {
            // A parrot who has said it again, and the vicar, who has heard it
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p + 0.300) - 0.018, abs(y - 0.320) - 0.320), min(max(abs(p + 0.300) - 0.170, abs(y - 0.020) - 0.020), min(max(abs(p + 0.300) - 0.300, abs(y - 0.640) - 0.018), min(max(abs(p + 0.580) - 0.050, abs(y - 0.670) - 0.040), max(abs(p + 0.020) - 0.050, abs(y - 0.670) - 0.040)))));
            float v = min(standOval(p + 0.320, y - 0.820, 0.110, 0.180), min(standOval(p + 0.270, y - 1.020, 0.110, 0.104), min(max(max(0.625 * p + 0.781 * y - 0.731, 0.664 * p - 0.747 * y + 0.801), 0.0 - 0.998 * p - 0.062 * y - 0.112), min(standLine(p, y, -0.360, 0.740, -0.460, 0.340) - 0.036, standLine(p, y, -0.320, 0.720, -0.380, 0.300) - 0.030))));
            v = min(v, min(min(standLine(p, y, -0.310, 1.100, -0.400, 1.180), standLine(p, y, -0.280, 1.110, -0.320, 1.200)) - 0.018, min(standLine(p, y, -0.340, 0.700, -0.340, 0.640), standLine(p, y, -0.270, 0.700, -0.270, 0.640)) - 0.020));
            float t = min(standOval(p - 0.560, y - 0.820, 0.080, 0.092), min(max(abs(p - 0.560) - 0.120 - 0.160 * (0.640 - y), abs(y - 0.360) - 0.340), min(max(abs(p - 0.560) - 0.180, abs(y - 0.910) - 0.012), standOval(p - 0.560, y - 0.930, 0.090, 0.050))));
            t = min(t, min(min(standLine(p, y, 0.460, 0.640, 0.340, 0.500), standLine(p, y, 0.340, 0.500, 0.300, 0.620)) - 0.034, min(standLine(p, y, 0.660, 0.640, 0.780, 0.780), standLine(p, y, 0.780, 0.780, 0.640, 0.860)) - 0.034));
            t = min(t, min(max(abs(p - 0.300) - 0.050, abs(y - 0.680) - 0.030), max(abs(p - 0.560) - 0.150, abs(y - 0.024) - 0.024)));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.020 >= standLine(p, y, -0.230, 1.040, -0.230, 1.040) ? 1.0 : 0.0) + 1.0 * (0.008 >= abs(standOval(p + 0.360, y - 0.800, 0.060, 0.120)) ? 1.0 : 0.0) + 1.1 * (0.008 >= min(standLine(p, y, -0.060, 1.110, 0.040, 1.160), min(standLine(p, y, -0.040, 1.040, 0.080, 1.050), standLine(p, y, -0.060, 0.970, 0.040, 0.930))) ? 1.0 : 0.0) + 1.4 * (0.0 >= max(abs(p - 0.560) - 0.040, abs(y - 0.700) - 0.014) ? 1.0 : 0.0) + 1.3 * (0.012 >= min(standLine(p, y, 0.520, 0.830, 0.520, 0.830), standLine(p, y, 0.590, 0.830, 0.590, 0.830)) ? 1.0 : 0.0) + 1.2 * (0.014 >= standLine(p, y, 0.540, 0.770, 0.540, 0.770) ? 1.0 : 0.0) + 1.0 * (0.006 >= abs(p - 0.560) ? 1.0 : 0.0) * (0.300 >= abs(y - 0.350) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p - 0.300) - 0.040, abs(y - 0.690) - 0.010) ? 1.0 : 0.0) + 1.0 * (0.018 >= min(standLine(p, y, -0.580, 0.690, -0.580, 0.690), standLine(p, y, -0.020, 0.690, -0.020, 0.690)) ? 1.0 : 0.0);
        }
        else if (kind < 273.5)
        {
            // An ape on a tyre, and nobody else's turn
            float p = b < 0.5 ? x : -x;
            float q = min(standLine(p, y, -0.900, 0.000, -0.860, 1.100) - 0.070, min(standLine(p, y, -0.880, 1.000, 0.500, 1.140) - 0.044, min(standOval(p + 0.760, y - 1.180, 0.240, 0.100), standOval(p + 0.300, y - 1.200, 0.200, 0.080))));
            q = min(q, min(standOval(p - 0.440, y - 1.200, 0.200, 0.080), standLine(p, y, 0.120, 1.100, -0.100, 0.660) - 0.014));
            float v = abs(standLine(p, y, -0.190, 0.470, -0.190, 0.470) - 0.150) - 0.046;
            float t = min(standOval(p + 0.160, y - 0.690, 0.150, 0.150), min(standOval(p + 0.060, y - 0.870, 0.100, 0.096), min(standOval(p + 0.000, y - 0.830, 0.066, 0.054), min(standLine(p, y, -0.100, 0.800, 0.040, 0.980) - 0.040, standLine(p, y, -0.240, 0.760, -0.480, 0.900) - 0.040))));
            t = min(t, min(min(standLine(p, y, -0.120, 0.580, 0.100, 0.500), standLine(p, y, 0.100, 0.500, 0.180, 0.340)) - 0.044, min(standLine(p, y, -0.240, 0.600, -0.440, 0.500), standLine(p, y, -0.440, 0.500, -0.480, 0.340)) - 0.044));
            t = min(t, min(standOval(p - 0.640, y - 0.200, 0.100, 0.150), min(standOval(p - 0.620, y - 0.400, 0.074, 0.070), min(standLine(p, y, 0.560, 0.260, 0.520, 0.060) - 0.034, min(standLine(p, y, 0.720, 0.260, 0.780, 0.060) - 0.034, standOval(p - 0.640, y - 0.040, 0.140, 0.040))))));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.012 >= min(standLine(p, y, -0.020, 0.880, -0.020, 0.880), standLine(p, y, 0.030, 0.876, 0.030, 0.876)) ? 1.0 : 0.0) + 1.1 * (0.006 >= abs(standOval(p - 0.006, y - 0.820, 0.036, 0.018)) ? 1.0 : 0.0) * (0.822 >= y ? 1.0 : 0.0) + 1.1 * (0.007 >= abs(standLine(p, y, -0.190, 0.470, -0.190, 0.470) - 0.150) ? 1.0 : 0.0) + 1.0 * (0.0 >= standOval(p + 0.150, y - 0.680, 0.080, 0.090) ? 1.0 : 0.0) * (0.250 >= abs(sin(44.0 * y)) ? 1.0 : 0.0) + 1.3 * (0.010 >= min(standLine(p, y, 0.596, 0.410, 0.596, 0.410), standLine(p, y, 0.644, 0.410, 0.644, 0.410)) ? 1.0 : 0.0) + 1.1 * (0.006 >= standLine(p, y, 0.596, 0.366, 0.644, 0.366) ? 1.0 : 0.0) + 1.0 * (0.005 >= min(abs(standLine(p, y, -0.190, 0.470, -0.190, 0.470) - 0.186), 9.0) ? 1.0 : 0.0) + 0.9 * (0.007 >= min(standLine(p, y, 0.240, 0.620, 0.340, 0.560), min(standLine(p, y, 0.260, 0.500, 0.360, 0.470), standLine(p, y, -0.700, 0.700, -0.600, 0.760))) ? 1.0 : 0.0) + 1.2 * (0.018 >= min(standLine(p, y, -0.500, 0.910, -0.500, 0.910), 9.0) ? 1.0 : 0.0);
        }
        else if (kind < 274.5)
        {
            // Three raccoons in one long coat, buying one ticket
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p + 0.420) - 0.150 - 0.170 * (0.760 - y), abs(y - 0.420) - 0.360), min(max(abs(p + 0.420) - 0.200, abs(y - 0.770) - 0.024), min(standLine(p, y, -0.300, 0.640, -0.080, 0.560) - 0.052, standLine(p, y, -0.540, 0.640, -0.660, 0.360) - 0.052)));
            q = min(q, min(standLine(p, y, -0.480, 0.060, -0.500, 0.020), standLine(p, y, -0.340, 0.060, -0.320, 0.020)) - 0.036);
            float v = min(standOval(p + 0.410, y - 0.900, 0.130, 0.110), min(max(max(0.0 - 1.000 * p + 0.000 * y - 0.330, 0.164 * p - 0.986 * y + 0.883), 0.447 * p + 0.894 * y - 0.675), min(standLine(p, y, -0.500, 0.990, -0.500, 0.990) - 0.040, min(standLine(p, y, -0.330, 1.000, -0.330, 1.000) - 0.040, min(max(abs(p + 0.410) - 0.190, abs(y - 1.010) - 0.012), max(abs(p + 0.410) - 0.110, abs(y - 1.060) - 0.050))))));
            v = min(v, min(standOval(p + 0.880, y - 0.110, 0.080, 0.050), standLine(p, y, -0.660, 0.140, -0.920, 0.120) - 0.050));
            float t = min(max(abs(p - 0.560) - 0.320, abs(y - 0.260) - 0.260), min(max(abs(p - 0.560) - 0.360, abs(y - 0.530) - 0.020), min(max(abs(p - 0.560) - 0.360, abs(y - 1.060) - 0.060), min(max(abs(abs(p - 0.560) - 0.310) - 0.022, abs(y - 0.780) - 0.260), min(standOval(p - 0.560, y - 0.800, 0.080, 0.092), max(abs(p - 0.560) - 0.120, abs(y - 0.620) - 0.090))))));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.015 >= min(standLine(p, y, -0.370, 0.930, -0.370, 0.930), standLine(p, y, -0.450, 0.930, -0.450, 0.930)) ? 1.0 : 0.0) + 1.3 * (0.016 >= standLine(p, y, -0.210, 0.862, -0.210, 0.862) ? 1.0 : 0.0) + 1.1 * (0.016 >= min(standLine(p, y, -0.420, 0.660, -0.420, 0.660), min(standLine(p, y, -0.420, 0.300, -0.420, 0.300), standLine(p, y, -0.420, 0.180, -0.420, 0.180))) ? 1.0 : 0.0) + 1.3 * (0.013 >= min(min(standLine(p, y, -0.460, 0.500, -0.460, 0.500), standLine(p, y, -0.390, 0.500, -0.390, 0.500)), min(standLine(p, y, -0.470, 0.240, -0.470, 0.240), standLine(p, y, -0.370, 0.240, -0.370, 0.240))) ? 1.0 : 0.0) + 1.0 * (0.006 >= abs(p + 0.420) ? 1.0 : 0.0) * (0.320 >= abs(y - 0.400) ? 1.0 : 0.0) + 1.0 * (0.014 >= min(abs(p + 0.720), min(abs(p + 0.790), abs(p + 0.860))) ? 1.0 : 0.0) * (0.040 >= abs(y - 0.130) ? 1.0 : 0.0) + 1.3 * (0.012 >= min(standLine(p, y, 0.530, 0.820, 0.530, 0.820), standLine(p, y, 0.590, 0.820, 0.590, 0.820)) ? 1.0 : 0.0) + 1.2 * (0.008 >= abs(abs(y - 1.060) - 0.024) ? 1.0 : 0.0) * (0.260 >= abs(p - 0.560) ? 1.0 : 0.0) + 1.3 * (0.0 >= max(abs(p - 0.060) - 0.040, abs(y - 0.580) - 0.022) ? 1.0 : 0.0) + 1.0 * (0.007 >= min(abs(p - 0.420), min(abs(p - 0.560), abs(p - 0.700))) ? 1.0 : 0.0) * (0.200 >= abs(y - 0.260) ? 1.0 : 0.0);
        }
        else if (kind < 275.5)
        {
            // People who are getting a piano upstairs
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p + 0.660) - 0.260, abs(y - 0.050) - 0.050), min(max(abs(p + 0.200) - 0.240, abs(y - 0.110) - 0.110), min(max(abs(p - 0.240) - 0.240, abs(y - 0.170) - 0.170), max(abs(p - 0.700) - 0.260, abs(y - 0.230) - 0.230))));
            float v = max(abs(0.940 * (p + 0.020) + 0.340 * (y - 0.720)) - 0.360, abs(0.940 * (y - 0.720) - 0.340 * (p + 0.020)) - 0.200);
            v = min(v, min(max(abs(0.940 * (p + 0.020) + 0.340 * (y - 0.720)) - 0.400, abs(0.940 * (y - 0.720) - 0.340 * (p + 0.020) - 0.210) - 0.026), standLine(p, y, 0.160, 0.560, -0.220, 0.420) - 0.040));
            float t = min(standOval(p + 0.560, y - 0.560, 0.066, 0.076), min(standLine(p, y, -0.600, 0.460, -0.640, 0.290) - 0.078, min(min(standLine(p, y, -0.620, 0.260, -0.500, 0.200), standLine(p, y, -0.500, 0.200, -0.560, 0.120)) - 0.038, min(standLine(p, y, -0.660, 0.260, -0.780, 0.120) - 0.038, standLine(p, y, -0.560, 0.450, -0.340, 0.480) - 0.030))));
            t = min(t, min(standOval(p - 0.640, y - 1.000, 0.066, 0.076), min(standLine(p, y, 0.660, 0.900, 0.680, 0.730) - 0.078, min(min(standLine(p, y, 0.660, 0.700, 0.600, 0.480), standLine(p, y, 0.720, 0.700, 0.780, 0.480)) - 0.038, standLine(p, y, 0.620, 0.880, 0.360, 0.860) - 0.030))));
            t = min(t, min(standOval(p - 0.060, y - 1.000, 0.070, 0.050), min(standLine(p, y, 0.130, 1.040, 0.130, 1.040) - 0.036, standLine(p, y, 0.000, 1.000, -0.100, 1.080) - 0.012)));
            d = min(min(q, v), t);
            lamp = 1.2 * (0.034 >= abs(0.940 * (y - 0.720) - 0.340 * (p + 0.020) + 0.040) ? 1.0 : 0.0) * (0.330 >= abs(0.940 * (p + 0.020) + 0.340 * (y - 0.720)) ? 1.0 : 0.0) * (abs(sin(26.0 * (0.940 * (p + 0.020) + 0.340 * (y - 0.720)))) >= 0.250 ? 1.0 : 0.0) + 1.0 * (0.007 >= abs(abs(0.940 * (y - 0.720) - 0.340 * (p + 0.020) - 0.090) - 0.050) ? 1.0 : 0.0) * (0.280 >= abs(0.940 * (p + 0.020) + 0.340 * (y - 0.720)) ? 1.0 : 0.0) + 1.3 * (0.011 >= min(standLine(p, y, -0.530, 0.570, -0.530, 0.570), standLine(p, y, 0.605, 1.010, 0.605, 1.010)) ? 1.0 : 0.0) + 1.4 * (0.010 >= standLine(p, y, 0.142, 1.050, 0.142, 1.050) ? 1.0 : 0.0) + 0.9 * (0.007 >= min(min(standLine(p, y, -0.900, 0.092, -0.440, 0.092), standLine(p, y, -0.430, 0.212, 0.000, 0.212)), min(standLine(p, y, 0.010, 0.332, 0.460, 0.332), standLine(p, y, 0.450, 0.452, 0.950, 0.452))) ? 1.0 : 0.0) + 1.0 * (0.007 >= min(standLine(p, y, -0.420, 0.660, -0.480, 0.720), min(standLine(p, y, -0.460, 0.560, -0.420, 0.640), standLine(p, y, -0.480, 0.640, -0.540, 0.680))) ? 1.0 : 0.0);
        }
        else if (kind < 276.5)
        {
            // People with umbrellas, and what the wind thinks of umbrellas
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.420, y - 0.660, 0.074, 0.084), min(standLine(p, y, -0.480, 0.560, -0.600, 0.340) - 0.092, min(min(standLine(p, y, -0.600, 0.320, -0.460, 0.200), standLine(p, y, -0.460, 0.200, -0.540, 0.030)), min(standLine(p, y, -0.640, 0.320, -0.740, 0.180), standLine(p, y, -0.740, 0.180, -0.920, 0.120))) - 0.044));
            q = min(q, min(max(max(0.832 * p - 0.555 * y + 0.749, 0.0 - 0.419 * p - 0.908 * y - 0.021), 0.0 - 0.156 * p + 0.988 * y - 0.565), min(standLine(p, y, -0.460, 0.540, -0.240, 0.620) - 0.032, standLine(p, y, -0.480, 0.500, -0.240, 0.560) - 0.032)));
            float v = min(standLine(p, y, -0.260, 0.480, -0.120, 0.900) - 0.012, min(min(standLine(p, y, -0.120, 0.900, -0.420, 1.060), standLine(p, y, -0.120, 0.900, 0.160, 1.000)), min(standLine(p, y, -0.120, 0.900, -0.200, 1.120), standLine(p, y, -0.120, 0.900, 0.020, 1.100))) - 0.014);
            v = min(v, min(min(standLine(p, y, -0.420, 1.060, -0.200, 1.120), standLine(p, y, -0.200, 1.120, 0.020, 1.100)), standLine(p, y, 0.020, 1.100, 0.160, 1.000)) - 0.026);
            float t = min(standOval(p - 0.620, y - 0.380, 0.066, 0.076), min(standLine(p, y, 0.600, 0.280, 0.700, 0.160) - 0.082, min(standLine(p, y, 0.740, 0.120, 0.940, 0.060) - 0.040, min(standLine(p, y, 0.620, 0.250, 0.480, 0.120) - 0.030, standLine(p, y, 0.700, 0.120, 0.640, 0.030) - 0.040))));
            t = min(t, min(standOval(p - 0.560, y - 0.820, 0.150, 0.026), standOval(p - 0.570, y - 0.860, 0.080, 0.062)));
            d = min(min(q, v), t);
            lamp = 1.3 * (0.012 >= standLine(p, y, -0.385, 0.670, -0.385, 0.670) ? 1.0 : 0.0) + 1.3 * (0.011 >= standLine(p, y, 0.585, 0.390, 0.585, 0.390) ? 1.0 : 0.0) + 0.9 * (0.007 >= min(min(standLine(p, y, 0.300, 0.940, 0.460, 0.920), standLine(p, y, 0.700, 0.840, 0.900, 0.810)), min(standLine(p, y, -0.080, 0.700, 0.260, 0.680), min(standLine(p, y, 0.060, 0.560, 0.420, 0.540), min(standLine(p, y, -0.200, 0.300, 0.240, 0.280), standLine(p, y, 0.200, 0.180, 0.420, 0.170))))) ? 1.0 : 0.0) + 1.1 * (0.012 >= standLine(p, y, 0.490, 0.840, 0.650, 0.845) ? 1.0 : 0.0) + 1.0 * (0.006 >= min(standLine(p, y, -0.280, 1.060, -0.140, 0.920), min(standLine(p, y, -0.080, 1.090, -0.115, 0.930), standLine(p, y, 0.080, 1.030, -0.090, 0.915))) ? 1.0 : 0.0) + 1.1 * (0.0 >= min(standOval(p - 0.200, y - 0.440, 0.030, 0.014), min(standOval(p - 0.060, y - 0.800, 0.030, 0.014), standOval(p + 0.180, y - 0.120, 0.030, 0.014))) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(abs(p + 0.560) - 0.050, abs(y - 0.400) - 0.010) ? 1.0 : 0.0);
        }
        else if (kind < 277.5)
        {
            // Hens with a suitcase, who are not going to be asked why
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.180, y - 0.560, 0.270, 0.220), min(min(standLine(p, y, -0.360, 0.620, -0.520, 0.800) - 0.060, min(standLine(p, y, -0.380, 0.600, -0.600, 0.720) - 0.050, standLine(p, y, -0.380, 0.560, -0.600, 0.610) - 0.044)), min(standLine(p, y, 0.000, 0.660, 0.080, 0.880) - 0.090, standOval(p - 0.100, y - 0.940, 0.110, 0.100))));
            q = min(q, min(max(max(0.0 - 1.000 * p + 0.000 * y + 0.190, 0.263 * p - 0.965 * y + 0.818), 0.414 * p + 0.910 * y - 0.971), min(standLine(p, y, 0.040, 1.060, 0.040, 1.060) - 0.042, min(standLine(p, y, 0.110, 1.080, 0.110, 1.080) - 0.042, standOval(p - 0.170, y - 0.840, 0.034, 0.056)))));
            float v = min(min(standLine(p, y, -0.220, 0.360, -0.320, 0.200), standLine(p, y, -0.320, 0.200, -0.300, 0.030)), min(standLine(p, y, -0.120, 0.360, 0.040, 0.240), standLine(p, y, 0.040, 0.240, 0.060, 0.060))) - 0.024;
            v = min(v, min(standLine(p, y, -0.360, 0.024, -0.200, 0.024), standLine(p, y, 0.000, 0.060, 0.160, 0.080)) - 0.018);
            float t = min(max(abs(p - 0.420) - 0.160, abs(y - 0.260) - 0.120), min(abs(standOval(p - 0.420, y - 0.400, 0.056, 0.050)) - 0.012, min(standLine(p, y, 0.040, 0.620, 0.260, 0.520) - 0.050, standLine(p, y, 0.260, 0.520, 0.410, 0.440) - 0.040)));
            t = min(t, min(max(abs(p - 0.860) - 0.020, abs(y - 0.460) - 0.460), min(standLine(p, y, 0.860, 0.940, 0.860, 0.940) - 0.110, max(abs(p + 0.820) - 0.100, abs(y - 0.040) - 0.040))));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.016 >= standLine(p, y, 0.130, 0.960, 0.130, 0.960) ? 1.0 : 0.0) + 1.1 * (0.009 >= abs(standOval(p + 0.200, y - 0.570, 0.140, 0.100)) ? 1.0 : 0.0) * (0.590 >= y ? 1.0 : 0.0) + 1.2 * (0.010 >= min(abs(p - 0.320), abs(p - 0.520)) ? 1.0 : 0.0) * (0.110 >= abs(y - 0.260) ? 1.0 : 0.0) + 1.3 * (0.0 >= max(abs(p - 0.420) - 0.030, abs(y - 0.300) - 0.024) ? 1.0 : 0.0) + 1.3 * (0.008 >= abs(standLine(p, y, 0.860, 0.940, 0.860, 0.940) - 0.088) ? 1.0 : 0.0) + 1.3 * (0.0 >= max(abs(p - 0.860) - 0.016, abs(y - 0.960) - 0.036) ? 1.0 : 0.0) + 1.3 * (0.012 >= standLine(p, y, 0.860, 0.894, 0.860, 0.894) ? 1.0 : 0.0) + 1.1 * (0.0 >= min(max(abs(p + 0.560) - 0.060, abs(y - 0.012) - 0.012), min(max(abs(p + 0.060) - 0.060, abs(y - 0.012) - 0.012), max(abs(p - 0.440) - 0.060, abs(y - 0.012) - 0.012))) ? 1.0 : 0.0);
        }
        else if (kind < 278.5)
        {
            // Ostriches who think nobody can see them, and somebody who can
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.420, y - 0.600, 0.280, 0.170), min(min(standLine(p, y, -0.220, 0.560, -0.060, 0.360), standLine(p, y, -0.060, 0.360, 0.000, 0.040)) - 0.036, min(standLine(p, y, -0.640, 0.660, -0.840, 0.750) - 0.050, standLine(p, y, -0.640, 0.610, -0.860, 0.620) - 0.046)));
            q = min(q, min(min(standLine(p, y, -0.480, 0.460, -0.560, 0.260), standLine(p, y, -0.560, 0.260, -0.500, 0.030)), min(standLine(p, y, -0.360, 0.450, -0.420, 0.250), standLine(p, y, -0.420, 0.250, -0.340, 0.030))) - 0.028);
            q = min(q, standOval(p - 0.000, y - 0.020, 0.150, 0.040));
            float v = min(standOval(p - 0.560, y - 0.660, 0.170, 0.170), min(standOval(p - 0.440, y - 0.610, 0.080, 0.064), min(standLine(p, y, 0.600, 0.480, 0.640, 0.160) - 0.150, min(standLine(p, y, 0.540, 0.420, 0.480, 0.040) - 0.044, standLine(p, y, 0.640, 0.300, 0.600, 0.040) - 0.044))));
            v = min(v, min(standLine(p, y, 0.780, 0.080, 0.920, 0.120) - 0.022, min(standLine(p, y, 0.920, 0.120, 0.940, 0.300) - 0.022, standLine(p, y, 0.940, 0.340, 0.940, 0.340) - 0.050)));
            float t = min(standOval(p - 0.200, y - 0.040, 0.050, 0.030), standOval(p + 0.180, y - 0.030, 0.050, 0.026));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.015 >= min(standLine(p, y, 0.480, 0.690, 0.480, 0.690), standLine(p, y, 0.560, 0.700, 0.560, 0.700)) ? 1.0 : 0.0) + 1.3 * (0.018 >= standLine(p, y, 0.372, 0.630, 0.372, 0.630) ? 1.0 : 0.0) + 1.1 * (0.008 >= abs(standLine(p, y, 0.540, 0.655, 0.540, 0.655) - 0.120) ? 1.0 : 0.0) * (p >= 0.480 ? 1.0 : 0.0) + 1.1 * (0.007 >= standLine(p, y, 0.390, 0.580, 0.470, 0.575) ? 1.0 : 0.0) + 1.0 * (0.008 >= abs(standOval(p + 0.440, y - 0.610, 0.170, 0.090)) ? 1.0 : 0.0) * (0.640 >= y ? 1.0 : 0.0) + 1.2 * (0.008 >= min(standLine(p, y, -0.840, 0.750, -0.680, 0.690), standLine(p, y, -0.860, 0.622, -0.680, 0.620)) ? 1.0 : 0.0) + 1.2 * (0.018 >= min(standLine(p, y, 0.240, 0.980, 0.240, 0.980), min(standLine(p, y, 0.300, 0.900, 0.300, 0.900), standLine(p, y, 0.360, 0.830, 0.360, 0.830))) ? 1.0 : 0.0);
        }
        else if (kind < 279.5)
        {
            // Somebody in two halves, and quite comfortable
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p + 0.440) - 0.260, abs(y - 0.480) - 0.120), max(abs(p - 0.260) - 0.260, abs(y - 0.480) - 0.120));
            q = min(q, min(min(standLine(p, y, -0.660, 0.360, -0.660, 0.040), standLine(p, y, -0.220, 0.360, -0.220, 0.040)), min(standLine(p, y, 0.040, 0.360, 0.040, 0.040), standLine(p, y, 0.480, 0.360, 0.480, 0.040))) - 0.018);
            q = min(q, min(min(standLine(p, y, -0.660, 0.030, -0.660, 0.030), standLine(p, y, -0.220, 0.030, -0.220, 0.030)), min(standLine(p, y, 0.040, 0.030, 0.040, 0.030), standLine(p, y, 0.480, 0.030, 0.480, 0.030))) - 0.034);
            float v = min(standOval(p + 0.780, y - 0.520, 0.076, 0.084), min(standLine(p, y, -0.860, 0.560, -0.840, 0.400) - 0.040, min(min(standLine(p, y, 0.520, 0.520, 0.640, 0.520), standLine(p, y, 0.520, 0.440, 0.640, 0.440)) - 0.032, min(standLine(p, y, 0.650, 0.530, 0.660, 0.620), standLine(p, y, 0.650, 0.440, 0.700, 0.520)) - 0.032)));
            float t = min(standOval(p + 0.080, y - 0.980, 0.072, 0.082), min(max(abs(p + 0.080) - 0.120, abs(y - 1.050) - 0.012), min(max(abs(p + 0.080) - 0.074, abs(y - 1.110) - 0.060), min(max(abs(p + 0.080) - 0.080 - 0.160 * (0.860 - y), abs(y - 0.440) - 0.440), standLine(p, y, -0.140, 0.820, -0.360, 0.900) - 0.034))));
            t = min(t, min(standLine(p, y, -0.020, 0.820, 0.180, 0.760) - 0.034, max(abs(0.900 * (p - 0.340) + 0.436 * (y - 0.900)) - 0.026 - 0.120 * abs(0.900 * (y - 0.900) - 0.436 * (p - 0.340)), abs(0.900 * (y - 0.900) - 0.436 * (p - 0.340)) - 0.260)));
            t = min(t, min(standLine(p, y, 0.880, 0.060, 0.880, 0.060) - 0.050, min(standOval(p - 0.850, y - 0.120, 0.040, 0.044), min(standLine(p, y, 0.840, 0.150, 0.830, 0.250), standLine(p, y, 0.865, 0.150, 0.880, 0.250)) - 0.014)));
            d = min(min(q, v), t);
            lamp = 1.3 * (0.011 >= min(standLine(p, y, -0.810, 0.540, -0.810, 0.540), standLine(p, y, -0.755, 0.540, -0.755, 0.540)) ? 1.0 : 0.0) + 1.1 * (0.006 >= abs(standLine(p, y, -0.780, 0.500, -0.780, 0.500) - 0.030) ? 1.0 : 0.0) * (0.495 >= y ? 1.0 : 0.0) + 1.3 * (0.011 >= min(standLine(p, y, -0.105, 0.990, -0.105, 0.990), standLine(p, y, -0.055, 0.990, -0.055, 0.990)) ? 1.0 : 0.0) + 1.1 * (0.010 >= standLine(p, y, -0.110, 0.940, -0.050, 0.940) ? 1.0 : 0.0) + 1.2 * (0.050 >= min(standLine(p, y, -0.440, 0.480, -0.440, 0.480), standLine(p, y, 0.260, 0.480, 0.260, 0.480)) ? 1.0 : 0.0) * (min(standLine(p, y, -0.440, 0.480, -0.440, 0.480), standLine(p, y, 0.260, 0.480, 0.260, 0.480)) >= 0.026 ? 1.0 : 0.0) + 1.0 * (0.007 >= abs(abs(y - 0.480) - 0.096) ? 1.0 : 0.0) * (0.230 >= abs(abs(p + 0.090) - 0.350) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p + 0.080) - 0.120, abs(y - 1.066) - 0.008) ? 1.0 : 0.0) + 1.1 * (0.015 >= min(standLine(p, y, -0.420, 0.960, -0.420, 0.960), min(standLine(p, y, -0.480, 1.040, -0.480, 1.040), min(standLine(p, y, -0.380, 1.060, -0.380, 1.060), standLine(p, y, -0.560, 0.940, -0.560, 0.940)))) ? 1.0 : 0.0) + 1.3 * (0.008 >= standLine(p, y, 0.838, 0.130, 0.838, 0.130) ? 1.0 : 0.0);
        }
        else if (kind < 280.5)
        {
            // Somebody pushing the car, and the dog who is driving it
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p - 0.240) - 0.560, abs(y - 0.270) - 0.130), min(max(abs(p - 0.160) - 0.240 - 0.340 * (0.620 - y), max(abs(y - 0.500) - 0.120, 0.100 - abs(y - 0.510))), min(min(standLine(p, y, -0.140, 0.400, -0.070, 0.610), standLine(p, y, 0.460, 0.400, 0.390, 0.610)) - 0.016, min(standLine(p, y, -0.060, 0.130, -0.060, 0.130) - 0.120, standLine(p, y, 0.560, 0.130, 0.560, 0.130) - 0.120))));
            q = min(q, min(max(abs(p - 0.160) - 0.250, abs(y - 0.630) - 0.022), min(max(abs(p - 0.820) - 0.030, abs(y - 0.190) - 0.030), max(abs(p + 0.340) - 0.030, abs(y - 0.190) - 0.030))));
            float v = min(standOval(p - 0.260, y - 0.520, 0.076, 0.070), min(standLine(p, y, 0.300, 0.510, 0.370, 0.490) - 0.032, min(standOval(p - 0.200, y - 0.500, 0.026, 0.060), standLine(p, y, 0.230, 0.470, 0.200, 0.400) - 0.060)));
            float t = min(standOval(p + 0.580, y - 0.580, 0.066, 0.076), min(standLine(p, y, -0.640, 0.490, -0.760, 0.340) - 0.080, min(min(standLine(p, y, -0.760, 0.310, -0.640, 0.200), standLine(p, y, -0.640, 0.200, -0.760, 0.040)) - 0.040, min(standLine(p, y, -0.780, 0.310, -0.940, 0.040) - 0.040, standLine(p, y, -0.620, 0.500, -0.360, 0.380) - 0.032))));
            t = min(t, min(max(abs(p + 0.580) - 0.080, abs(y - 0.640) - 0.012), standOval(p + 0.590, y - 0.660, 0.060, 0.036)));
            d = min(min(q, v), t);
            lamp = 1.3 * (0.050 >= min(standLine(p, y, -0.060, 0.130, -0.060, 0.130), standLine(p, y, 0.560, 0.130, 0.560, 0.130)) ? 1.0 : 0.0) + 1.4 * (0.034 >= standLine(p, y, 0.770, 0.310, 0.770, 0.310) ? 1.0 : 0.0) + 1.4 * (0.012 >= standLine(p, y, 0.275, 0.540, 0.275, 0.540) ? 1.0 : 0.0) + 1.3 * (0.014 >= standLine(p, y, 0.405, 0.498, 0.405, 0.498) ? 1.0 : 0.0) + 1.1 * (0.008 >= abs(standLine(p, y, 0.400, 0.420, 0.400, 0.420) - 0.044) ? 1.0 : 0.0) + 1.0 * (0.006 >= abs(y - 0.310) ? 1.0 : 0.0) * (0.460 >= abs(p - 0.200) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p - 0.160) - 0.034, abs(y - 0.340) - 0.008) ? 1.0 : 0.0) + 1.3 * (0.011 >= standLine(p, y, -0.550, 0.590, -0.550, 0.590) ? 1.0 : 0.0) + 1.1 * (0.0 >= min(standOval(p + 0.460, y - 0.700, 0.014, 0.024), min(standOval(p + 0.440, y - 0.620, 0.014, 0.024), standOval(p + 0.700, y - 0.700, 0.014, 0.024))) ? 1.0 : 0.0) + 1.0 * (0.007 >= min(abs(standLine(p, y, 0.640, 0.480, 0.640, 0.480) - 0.040), min(abs(standLine(p, y, 0.720, 0.580, 0.720, 0.580) - 0.054), abs(standLine(p, y, 0.820, 0.710, 0.820, 0.710) - 0.070))) ? 1.0 : 0.0);
        }
        else if (kind < 281.5)
        {
            // Cats at the fishmonger's, who were here first
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p - 0.420) - 0.480, abs(y - 0.180) - 0.180), min(max(abs(p - 0.420) - 0.520, abs(y - 0.380) - 0.024), min(max(abs(p - 0.420) - 0.540, abs(y - 1.060) - 0.060), max(abs(abs(p - 0.420) - 0.480) - 0.018, abs(y - 0.720) - 0.340))));
            float v = min(standOval(p - 0.520, y - 0.780, 0.076, 0.086), min(standLine(p, y, 0.520, 0.660, 0.520, 0.440) - 0.110, min(max(abs(p - 0.520) - 0.110, abs(y - 0.860) - 0.012), min(max(abs(p - 0.520) - 0.070, abs(y - 0.890) - 0.034), min(standLine(p, y, 0.440, 0.640, 0.240, 0.740) - 0.034, min(standOval(p - 0.200, y - 0.660, 0.044, 0.110), max(max(0.0 - 0.800 * p + 0.600 * y - 0.176, 0.000 * p - 1.000 * y + 0.480), 0.800 * p + 0.600 * y - 0.496)))))));
            float t = min(standOval(p + 0.260, y - 0.200, 0.100, 0.180), min(standOval(p + 0.230, y - 0.430, 0.086, 0.076), min(max(max(0.555 * p - 0.832 * y + 0.555, 0.707 * p + 0.707 * y - 0.177), 0.0 - 1.000 * p + 0.000 * y - 0.310), max(max(0.0 - 0.447 * p - 0.894 * y + 0.353, 0.994 * p + 0.110 * y + 0.097), 0.0 - 0.768 * p + 0.640 * y - 0.481))));
            t = min(t, min(standOval(p + 0.560, y - 0.240, 0.120, 0.230), min(standOval(p + 0.530, y - 0.540, 0.100, 0.088), min(max(max(0.496 * p - 0.868 * y + 0.811, 0.707 * p + 0.707 * y - 0.049), 0.0 - 1.000 * p + 0.000 * y - 0.620), max(max(0.0 - 0.394 * p - 0.919 * y + 0.369, 0.995 * p + 0.100 * y + 0.379), 0.0 - 0.759 * p + 0.651 * y - 0.791)))));
            t = min(t, min(standOval(p + 0.840, y - 0.170, 0.090, 0.160), min(standOval(p + 0.820, y - 0.370, 0.076, 0.066), min(max(max(0.479 * p - 0.878 * y + 0.777, 0.673 * p + 0.740 * y + 0.244), 0.0 - 1.000 * p + 0.000 * y - 0.890), max(max(0.0 - 0.342 * p - 0.940 * y + 0.129, 0.997 * p + 0.071 * y + 0.719), 0.0 - 0.707 * p + 0.707 * y - 0.873)))));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.013 >= min(min(standLine(p, y, -0.200, 0.440, -0.200, 0.440), standLine(p, y, -0.260, 0.440, -0.260, 0.440)), min(min(standLine(p, y, -0.490, 0.550, -0.490, 0.550), standLine(p, y, -0.565, 0.550, -0.565, 0.550)), min(standLine(p, y, -0.795, 0.378, -0.795, 0.378), standLine(p, y, -0.845, 0.378, -0.845, 0.378)))) ? 1.0 : 0.0) + 1.0 * (0.005 >= min(min(standLine(p, y, -0.200, 0.405, -0.110, 0.415), standLine(p, y, -0.200, 0.395, -0.110, 0.385)), min(standLine(p, y, -0.490, 0.510, -0.390, 0.525), standLine(p, y, -0.490, 0.498, -0.390, 0.488))) ? 1.0 : 0.0) + 1.2 * (0.0 >= min(standOval(p - 0.100, y - 0.430, 0.080, 0.022), min(standOval(p - 0.360, y - 0.430, 0.080, 0.022), min(standOval(p - 0.620, y - 0.430, 0.080, 0.022), standOval(p - 0.820, y - 0.430, 0.060, 0.020)))) ? 1.0 : 0.0) + 1.3 * (0.012 >= standLine(p, y, 0.200, 0.720, 0.200, 0.720) ? 1.0 : 0.0) + 1.3 * (0.011 >= min(standLine(p, y, 0.492, 0.796, 0.492, 0.796), standLine(p, y, 0.546, 0.796, 0.546, 0.796)) ? 1.0 : 0.0) + 1.1 * (0.200 >= abs(sin(20.0 * p)) ? 1.0 : 0.0) * (0.0 >= max(abs(p - 0.420) - 0.500, abs(y - 1.050) - 0.046) ? 1.0 : 0.0) + 1.1 * (0.0 >= min(max(abs(p + 0.550) - 0.050, abs(y - 0.420) - 0.012), 9.0) ? 1.0 : 0.0) + 1.0 * (0.007 >= min(abs(p - 0.140), min(abs(p - 0.420), abs(p - 0.700))) ? 1.0 : 0.0) * (0.140 >= abs(y - 0.180) ? 1.0 : 0.0);
        }
        else if (kind < 282.5)
        {
            // A pram that has gone on ahead, and somebody who had only stopped for a minute
            float p = b < 0.5 ? x : -x;
            float q = min(max(standOval(p - 0.440, y - 0.460, 0.240, 0.190), y - 0.480), min(max(max(standOval(p - 0.360, y - 0.480, 0.180, 0.240), 0.470 - y), p - 0.380), min(standLine(p, y, 0.660, 0.470, 0.840, 0.620) - 0.020, min(standLine(p, y, 0.300, 0.300, 0.560, 0.180), standLine(p, y, 0.580, 0.300, 0.320, 0.180)) - 0.014)));
            q = min(q, min(abs(standLine(p, y, 0.290, 0.130, 0.290, 0.130) - 0.100) - 0.016, abs(standLine(p, y, 0.590, 0.130, 0.590, 0.130) - 0.100) - 0.016));
            float v = min(standOval(p - 0.480, y - 0.540, 0.066, 0.070), min(standLine(p, y, 0.540, 0.500, 0.620, 0.660) - 0.026, standLine(p, y, 0.440, 0.500, 0.400, 0.480) - 0.026));
            float t = min(standOval(p + 0.420, y - 0.880, 0.070, 0.080), min(max(abs(p + 0.420) - 0.080, abs(y - 0.960) - 0.034), min(standLine(p, y, -0.480, 0.760, -0.560, 0.520) - 0.090, min(max(max(0.970 * p - 0.243 * y + 0.558, 0.0 - 0.336 * p - 0.942 * y + 0.114), 0.0 - 0.381 * p + 0.925 * y - 0.667), min(standLine(p, y, -0.460, 0.750, -0.200, 0.800) - 0.030, standLine(p, y, -0.520, 0.740, -0.320, 0.640) - 0.030)))));
            t = min(t, min(min(standLine(p, y, -0.540, 0.380, -0.360, 0.260), standLine(p, y, -0.360, 0.260, -0.400, 0.050)), min(standLine(p, y, -0.640, 0.380, -0.760, 0.220), standLine(p, y, -0.760, 0.220, -0.940, 0.240))) - 0.034);
            t = min(t, max(max(0.555 * p - 0.832 * y + 1.010, 0.316 * p - 0.949 * y + 0.993), 0.0 - 0.385 * p + 0.923 * y - 1.018));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.011 >= min(standLine(p, y, 0.465, 0.550, 0.465, 0.550), standLine(p, y, 0.510, 0.550, 0.510, 0.550)) ? 1.0 : 0.0) + 1.1 * (0.006 >= abs(standLine(p, y, 0.488, 0.520, 0.488, 0.520) - 0.022) ? 1.0 : 0.0) * (0.518 >= y ? 1.0 : 0.0) + 1.1 * (0.006 >= min(abs(p - 0.300), min(abs(p - 0.250), abs(p - 0.200))) ? 1.0 : 0.0) * (0.0 >= max(standOval(p - 0.360, y - 0.480, 0.170, 0.226), 0.490 - y) ? 1.0 : 0.0) + 1.0 * (0.007 >= abs(y - 0.440) ? 1.0 : 0.0) * (0.210 >= abs(p - 0.440) ? 1.0 : 0.0) + 1.2 * (0.026 >= min(standLine(p, y, 0.290, 0.130, 0.290, 0.130), standLine(p, y, 0.590, 0.130, 0.590, 0.130)) ? 1.0 : 0.0) + 1.3 * (0.012 >= standLine(p, y, -0.385, 0.890, -0.385, 0.890) ? 1.0 : 0.0) + 1.1 * (0.0 >= standOval(p + 0.372, y - 0.850, 0.012, 0.018) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p + 0.420) - 0.018, abs(y - 0.962) - 0.018) ? 1.0 : 0.0) + 0.9 * (0.007 >= min(standLine(p, y, 0.060, 0.300, 0.180, 0.300), min(standLine(p, y, 0.000, 0.200, 0.140, 0.200), standLine(p, y, 0.040, 0.420, 0.160, 0.420))) ? 1.0 : 0.0) + 1.1 * (0.030 >= standLine(p, y, 0.700, 0.760, 0.700, 0.760) ? 1.0 : 0.0) * (standLine(p, y, 0.700, 0.760, 0.700, 0.760) >= 0.014 ? 1.0 : 0.0);
        }
        else if (kind < 283.5)
        {
            // A crocodile in bed, and a nurse who is being careful about the thermometer
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p + 0.120) - 0.620, abs(y - 0.260) - 0.090), min(max(abs(p + 0.760) - 0.030, abs(y - 0.460) - 0.460), min(max(abs(p - 0.520) - 0.030, abs(y - 0.300) - 0.300), min(standOval(p + 0.560, y - 0.420, 0.170, 0.080), standLine(p, y, -0.320, 0.420, 0.440, 0.390) - 0.110))));
            float v = min(standLine(p, y, -0.480, 0.560, -0.340, 0.600) - 0.100, min(standLine(p, y, -0.340, 0.650, 0.080, 0.820) - 0.044, min(standLine(p, y, -0.320, 0.560, 0.120, 0.580) - 0.044, min(standLine(p, y, -0.420, 0.690, -0.420, 0.690) - 0.052, min(standLine(p, y, 0.090, 0.840, 0.090, 0.840) - 0.040, min(standLine(p, y, -0.300, 0.500, -0.140, 0.500) - 0.034, standLine(p, y, 0.500, 0.440, 0.660, 0.340) - 0.040))))));
            v = min(v, min(max(max(0.000 * p - 1.000 * y + 0.500, 0.768 * p + 0.640 * y - 0.443), 0.0 - 0.768 * p + 0.640 * y - 0.274), max(max(0.0 - 0.100 * p - 0.995 * y + 0.511, 0.814 * p + 0.581 * y - 0.556), 0.0 - 0.768 * p + 0.640 * y - 0.129)));
            float t = min(standOval(p - 0.800, y - 0.860, 0.070, 0.080), min(max(abs(p - 0.800) - 0.076, abs(y - 0.945) - 0.034), min(max(abs(p - 0.800) - 0.070 - 0.190 * (0.760 - y), abs(y - 0.480) - 0.290), min(min(standLine(p, y, 0.770, 0.200, 0.770, 0.030), standLine(p, y, 0.840, 0.200, 0.840, 0.030)) - 0.030, min(standLine(p, y, 0.740, 0.720, 0.480, 0.760) - 0.030, standLine(p, y, 0.480, 0.760, 0.080, 0.700) - 0.012)))));
            t = min(t, max(abs(p + 0.920) - 0.060, abs(y - 0.200) - 0.200));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.018 >= standLine(p, y, -0.410, 0.700, -0.410, 0.700) ? 1.0 : 0.0) + 1.3 * (0.012 >= standLine(p, y, 0.100, 0.850, 0.100, 0.850) ? 1.0 : 0.0) + 1.2 * (0.0 >= min(min(max(max(0.0 - 0.371 * p + 0.928 * y - 0.696, 0.949 * p - 0.316 * y + 0.360), 0.0 - 0.800 * p - 0.600 * y + 0.242), max(max(0.0 - 0.371 * p + 0.928 * y - 0.695, 0.949 * p - 0.316 * y + 0.245), 0.0 - 0.800 * p - 0.600 * y + 0.387)), min(max(max(0.000 * p - 1.000 * y + 0.600, 0.894 * p + 0.447 * y - 0.116), 0.0 - 0.894 * p + 0.447 * y - 0.465), max(max(0.000 * p - 1.000 * y + 0.605, 0.894 * p + 0.447 * y - 0.262), 0.0 - 0.894 * p + 0.447 * y - 0.324))) ? 1.0 : 0.0) + 1.4 * (0.009 >= standLine(p, y, 0.110, 0.704, 0.300, 0.732) ? 1.0 : 0.0) + 1.3 * (0.012 >= standLine(p, y, 0.765, 0.870, 0.765, 0.870) ? 1.0 : 0.0) + 1.3 * (0.0 >= max(abs(p - 0.800) - 0.034, abs(y - 0.945) - 0.009) ? 1.0 : 0.0) + 1.3 * (0.0 >= max(abs(p - 0.800) - 0.009, abs(y - 0.945) - 0.028) ? 1.0 : 0.0) + 1.0 * (0.007 >= min(abs(p + 0.200), min(abs(p + 0.040), min(abs(p - 0.120), abs(p - 0.280)))) ? 1.0 : 0.0) * (0.090 >= abs(y - 0.400) ? 1.0 : 0.0) + 1.1 * (0.008 >= abs(y - 0.260) ? 1.0 : 0.0) * (0.580 >= abs(p + 0.120) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p + 0.920) - 0.022, abs(y - 0.440) - 0.034) ? 1.0 : 0.0);
        }
        else if (kind < 284.5)
        {
            // A bear most of the way through somebody's house
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p, y - 0.040, 0.440, 0.700), max(abs(p - 0.120) - 0.052, abs(y - 0.780) - 0.090));
            float v = min(standOval(p + 0.560, y - 0.400, 0.140, 0.130), min(standLine(p, y, -0.640, 0.530, -0.640, 0.530) - 0.044, min(standLine(p, y, -0.480, 0.540, -0.480, 0.540) - 0.044, standLine(p, y, -0.640, 0.370, -0.720, 0.360) - 0.056)));
            v = min(v, min(standLine(p, y, -0.440, 0.300, -0.560, 0.180), standLine(p, y, -0.560, 0.180, -0.700, 0.200)) - 0.046);
            v = min(v, min(standOval(p - 0.500, y - 0.350, 0.190, 0.180), min(standLine(p, y, 0.680, 0.440, 0.680, 0.440) - 0.036, min(standLine(p, y, 0.560, 0.280, 0.760, 0.200) - 0.070, min(standLine(p, y, 0.560, 0.420, 0.740, 0.540) - 0.066, min(standOval(p - 0.800, y - 0.200, 0.044, 0.080), standOval(p - 0.780, y - 0.570, 0.050, 0.078)))))));
            float t = min(max(abs(p + 0.860) - 0.080, abs(y - 0.120) - 0.120), max(abs(p + 0.860) - 0.060, abs(y - 0.256) - 0.022));
            t = min(t, min(standOval(p + 0.280, y - 0.900, 0.066, 0.076), min(standLine(p, y, -0.280, 0.800, -0.260, 0.640) - 0.072, min(standLine(p, y, -0.320, 0.820, -0.460, 0.700) - 0.028, standLine(p, y, -0.240, 0.820, -0.120, 0.940) - 0.028))));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.014 >= min(standLine(p, y, -0.620, 0.440, -0.620, 0.440), standLine(p, y, -0.540, 0.450, -0.540, 0.450)) ? 1.0 : 0.0) + 1.3 * (0.018 >= standLine(p, y, -0.770, 0.375, -0.770, 0.375) ? 1.0 : 0.0) + 1.1 * (0.007 >= standLine(p, y, -0.700, 0.318, -0.640, 0.300) ? 1.0 : 0.0) + 1.2 * (0.010 >= abs(standOval(p + 0.410, y - 0.360, 0.080, 0.210)) ? 1.0 : 0.0) * (p >= -0.440 ? 1.0 : 0.0) + 1.2 * (0.010 >= abs(standOval(p - 0.360, y - 0.350, 0.080, 0.230)) ? 1.0 : 0.0) * (0.390 >= p ? 1.0 : 0.0) + 1.3 * (0.0 >= max(abs(p) - 0.080, abs(y - 0.420) - 0.080) ? 1.0 : 0.0) * (min(abs(p), abs(y - 0.420)) >= 0.010 ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p + 0.860) - 0.056, abs(y - 0.120) - 0.040) ? 1.0 : 0.0) + 1.0 * (0.018 >= min(standLine(p, y, 0.120, 0.940, 0.120, 0.940), min(standLine(p, y, 0.160, 1.010, 0.160, 1.010), standLine(p, y, 0.130, 1.080, 0.130, 1.080))) ? 1.0 : 0.0) + 1.1 * (0.010 >= min(standLine(p, y, -0.300, 0.910, -0.300, 0.910), standLine(p, y, -0.255, 0.910, -0.255, 0.910)) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(abs(p) - 0.300, abs(y - 0.080) - 0.006) ? 1.0 : 0.0);
        }
        else if (kind < 285.5)
        {
            // A general in bronze, and those who have come to sit on him
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p + 0.160) - 0.320, abs(y - 0.040) - 0.040), min(max(abs(p + 0.160) - 0.220, abs(y - 0.240) - 0.200), max(abs(p + 0.160) - 0.260, abs(y - 0.440) - 0.024)));
            float v = min(min(standLine(p, y, -0.240, 0.480, -0.220, 0.680), standLine(p, y, -0.080, 0.480, -0.120, 0.680)) - 0.046, min(max(abs(p + 0.160) - 0.100 - 0.120 * (0.860 - y), abs(y - 0.730) - 0.130), min(standOval(p + 0.160, y - 0.930, 0.070, 0.080), min(max(max(0.000 * p - 1.000 * y + 0.970, 0.600 * p + 0.800 * y - 0.800), 0.0 - 0.600 * p + 0.800 * y - 0.992), min(standLine(p, y, -0.060, 0.820, 0.200, 0.900) - 0.034, min(standLine(p, y, 0.200, 0.900, 0.500, 1.040) - 0.012, standLine(p, y, -0.260, 0.820, -0.340, 0.660) - 0.034))))));
            v = min(v, min(standLine(p, y, -0.060, 0.850, -0.060, 0.850) - 0.044, standLine(p, y, -0.260, 0.850, -0.260, 0.850) - 0.044));
            float t = min(standOval(p + 0.180, y - 1.140, 0.070, 0.036), min(standLine(p, y, -0.120, 1.180, -0.120, 1.180) - 0.026, standLine(p, y, -0.240, 1.140, -0.300, 1.120) - 0.014));
            t = min(t, min(min(standOval(p - 0.120, y - 0.930, 0.062, 0.034), standLine(p, y, 0.070, 0.968, 0.070, 0.968) - 0.025), min(standOval(p + 0.420, y - 0.110, 0.064, 0.036), standLine(p, y, -0.468, 0.150, -0.468, 0.150) - 0.025)));
            t = min(t, min(standOval(p - 0.660, y - 0.520, 0.066, 0.076), min(standLine(p, y, 0.680, 0.420, 0.680, 0.260) - 0.084, min(min(standLine(p, y, 0.660, 0.220, 0.500, 0.210), standLine(p, y, 0.500, 0.210, 0.500, 0.040)) - 0.040, min(standLine(p, y, 0.640, 0.420, 0.480, 0.360) - 0.028, min(max(abs(p - 0.700) - 0.200, abs(y - 0.170) - 0.018), min(max(abs(p - 0.880) - 0.018, abs(y - 0.250) - 0.250), max(abs(p - 0.560) - 0.014, abs(y - 0.080) - 0.080))))))));
            t = min(t, min(min(standOval(p - 0.300, y - 0.050, 0.060, 0.034), standLine(p, y, 0.352, 0.090, 0.352, 0.090) - 0.024), min(standOval(p - 0.440, y - 0.400, 0.056, 0.032), standLine(p, y, 0.396, 0.436, 0.396, 0.436) - 0.022)));
            d = min(min(q, v), t);
            lamp = 1.2 * (0.0 >= max(abs(p + 0.160) - 0.150, abs(y - 0.250) - 0.110) ? 1.0 : 0.0) * (abs(sin(44.0 * y)) >= 0.350 ? 1.0 : 0.0) + 1.2 * (0.013 >= min(standLine(p, y, -0.160, 0.800, -0.160, 0.800), min(standLine(p, y, -0.160, 0.730, -0.160, 0.730), standLine(p, y, -0.160, 0.660, -0.160, 0.660))) ? 1.0 : 0.0) + 1.2 * (0.014 >= min(standLine(p, y, -0.120, 0.860, -0.120, 0.860), standLine(p, y, -0.080, 0.780, -0.080, 0.780)) ? 1.0 : 0.0) + 1.1 * (0.008 >= min(standLine(p, y, -0.340, 0.982, -0.160, 1.000), standLine(p, y, -0.160, 1.000, 0.020, 0.982)) ? 1.0 : 0.0) + 1.3 * (0.009 >= min(standLine(p, y, -0.110, 1.186, -0.110, 1.186), min(standLine(p, y, 0.062, 0.974, 0.062, 0.974), min(standLine(p, y, -0.476, 0.156, -0.476, 0.156), min(standLine(p, y, 0.360, 0.096, 0.360, 0.096), standLine(p, y, 0.390, 0.442, 0.390, 0.442))))) ? 1.0 : 0.0) + 1.2 * (0.011 >= standLine(p, y, 0.632, 0.530, 0.632, 0.530) ? 1.0 : 0.0) + 1.2 * (0.009 >= min(standLine(p, y, 0.420, 0.110, 0.420, 0.110), min(standLine(p, y, 0.240, 0.020, 0.240, 0.020), min(standLine(p, y, 0.470, 0.240, 0.470, 0.240), standLine(p, y, 0.400, 0.030, 0.400, 0.030)))) ? 1.0 : 0.0) + 1.1 * (0.005 >= standLine(p, y, 0.220, 0.920, 0.480, 1.040) ? 1.0 : 0.0);
        }
        return float3(d, lamp, 0.0);
    }

    float3 standPart18(float kind, float x, float y, float a, float b)
    {
        float s = abs(x);
        float d = 9.0;
        float lamp = 0.0;
        if (kind < 286.5)
        {
            // An elephant behind a tree, and somebody who is counting
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.200, y - 0.500, 0.380, 0.260), min(standOval(p + 0.580, y - 0.600, 0.200, 0.190), standOval(p + 0.440, y - 0.590, 0.150, 0.200)));
            q = min(q, min(min(standLine(p, y, -0.720, 0.560, -0.800, 0.340), standLine(p, y, -0.800, 0.340, -0.760, 0.140)) - 0.048, min(standLine(p, y, -0.760, 0.140, -0.840, 0.120) - 0.036, standLine(p, y, 0.160, 0.560, 0.250, 0.360) - 0.014)));
            q = min(q, min(min(max(abs(p + 0.440) - 0.066, abs(y - 0.180) - 0.180), max(abs(p + 0.300) - 0.060, abs(y - 0.180) - 0.180)), min(max(abs(p + 0.080) - 0.060, abs(y - 0.180) - 0.180), max(abs(p - 0.060) - 0.066, abs(y - 0.180) - 0.180))));
            float v = min(max(abs(p + 0.190) - 0.036, abs(y - 0.500) - 0.500), min(standOval(p + 0.190, y - 1.000, 0.260, 0.110), min(standOval(p + 0.060, y - 0.930, 0.140, 0.080), standOval(p + 0.330, y - 0.930, 0.140, 0.080))));
            float t = min(max(abs(p - 0.820) - 0.030, abs(y - 0.420) - 0.420), min(standOval(p - 0.840, y - 0.900, 0.160, 0.140), min(standOval(p - 0.660, y - 0.560, 0.066, 0.076), min(standLine(p, y, 0.640, 0.460, 0.600, 0.300) - 0.076, min(min(standLine(p, y, 0.580, 0.260, 0.560, 0.030), standLine(p, y, 0.620, 0.260, 0.660, 0.030)) - 0.036, min(standLine(p, y, 0.640, 0.460, 0.740, 0.520), standLine(p, y, 0.740, 0.520, 0.700, 0.580)) - 0.026)))));
            d = min(min(q, v), t);
            lamp = 1.2 * (0.007 >= abs(abs(p + 0.190) - 0.040) ? 1.0 : 0.0) * (0.380 >= abs(y - 0.460) ? 1.0 : 0.0) + 1.2 * (0.009 >= min(standLine(p, y, -0.680, 0.660, -0.620, 0.650), standLine(p, y, -0.620, 0.650, -0.600, 0.670)) ? 1.0 : 0.0) + 1.1 * (0.010 >= abs(standOval(p + 0.440, y - 0.590, 0.120, 0.165)) ? 1.0 : 0.0) * (p >= -0.520 ? 1.0 : 0.0) + 1.0 * (0.012 >= min(min(standLine(p, y, -0.480, 0.018, -0.480, 0.018), standLine(p, y, -0.440, 0.018, -0.440, 0.018)), min(standLine(p, y, -0.400, 0.018, -0.400, 0.018), min(standLine(p, y, 0.030, 0.018, 0.030, 0.018), standLine(p, y, 0.070, 0.018, 0.070, 0.018)))) ? 1.0 : 0.0) + 1.2 * (0.016 >= min(standLine(p, y, 0.460, 0.760, 0.460, 0.760), min(standLine(p, y, 0.420, 0.840, 0.420, 0.840), standLine(p, y, 0.380, 0.930, 0.380, 0.930))) ? 1.0 : 0.0) + 1.0 * (0.008 >= standLine(p, y, 0.600, 0.392, 0.700, 0.392) ? 1.0 : 0.0) + 1.0 * (0.017 >= min(standLine(p, y, -0.300, 0.990, -0.300, 0.990), min(standLine(p, y, -0.140, 1.030, -0.140, 1.030), min(standLine(p, y, -0.060, 0.930, -0.060, 0.930), standLine(p, y, 0.860, 0.930, 0.860, 0.930)))) ? 1.0 : 0.0);
        }
        else if (kind < 287.5)
        {
            // Somebody with soup, and the waiter, and what is in the soup
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p + 0.120) - 0.340, abs(y - 0.400) - 0.020), min(max(abs(p + 0.120) - 0.300, abs(y - 0.320) - 0.080), min(max(abs(p + 0.120) - 0.024, abs(y - 0.160) - 0.160), max(abs(p + 0.120) - 0.140, abs(y - 0.014) - 0.014))));
            q = min(q, min(max(standOval(p + 0.120, y - 0.520, 0.170, 0.100), y - 0.520), max(abs(p - 0.140) - 0.012, abs(y - 0.500) - 0.080)));
            float v = min(standOval(p + 0.640, y - 0.760, 0.072, 0.082), min(standLine(p, y, -0.680, 0.640, -0.700, 0.400) - 0.092, min(min(standLine(p, y, -0.680, 0.340, -0.500, 0.330), standLine(p, y, -0.500, 0.330, -0.500, 0.040)) - 0.046, min(min(standLine(p, y, -0.660, 0.640, -0.480, 0.520), standLine(p, y, -0.480, 0.520, -0.320, 0.560)) - 0.030, min(max(abs(p + 0.820) - 0.018, abs(y - 0.380) - 0.380), max(abs(p + 0.720) - 0.110, abs(y - 0.290) - 0.018))))));
            float t = min(standOval(p - 0.600, y - 0.960, 0.068, 0.080), min(max(abs(p - 0.620) - 0.080 - 0.060 * (0.860 - y), abs(y - 0.660) - 0.210), min(min(standLine(p, y, 0.590, 0.460, 0.590, 0.030), standLine(p, y, 0.670, 0.460, 0.680, 0.030)) - 0.036, min(min(standLine(p, y, 0.560, 0.800, 0.440, 0.660), standLine(p, y, 0.440, 0.660, 0.360, 0.760)) - 0.028, max(abs(p - 0.420) - 0.060, abs(y - 0.580) - 0.090)))));
            t = min(t, min(standOval(p + 0.120, y - 0.600, 0.040, 0.066), min(standLine(p, y, -0.120, 0.690, -0.120, 0.690) - 0.034, min(standLine(p, y, -0.140, 0.620, -0.240, 0.720), standLine(p, y, -0.100, 0.620, 0.000, 0.720)) - 0.024)));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.011 >= min(standLine(p, y, -0.136, 0.700, -0.136, 0.700), standLine(p, y, -0.104, 0.700, -0.104, 0.700)) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p + 0.120) - 0.140, abs(y - 0.516) - 0.007) ? 1.0 : 0.0) + 1.4 * (0.0 >= standOval(p - 0.140, y - 0.610, 0.014, 0.030) ? 1.0 : 0.0) + 1.3 * (0.011 >= standLine(p, y, -0.604, 0.775, -0.604, 0.775) ? 1.0 : 0.0) + 1.3 * (0.011 >= standLine(p, y, 0.560, 0.975, 0.560, 0.975) ? 1.0 : 0.0) + 1.1 * (0.0 >= max(max(0.000 * p + 1.000 * y - 0.660, 0.978 * p - 0.210 * y + 0.686), 0.0 - 0.942 * p - 0.336 * y - 0.381) ? 1.0 : 0.0) + 1.1 * (0.0 >= max(max(0.000 * p + 1.000 * y - 0.850, 0.982 * p - 0.187 * y - 0.470), 0.0 - 0.990 * p - 0.141 * y + 0.684) ? 1.0 : 0.0) + 1.2 * (0.290 >= abs(p + 0.120) ? 1.0 : 0.0) * (0.007 >= abs(y - 0.250 - 0.020 * sin(30.0 * p)) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(abs(p - 0.420) - 0.046, abs(abs(y - 0.580) - 0.040) - 0.006) ? 1.0 : 0.0) + 1.1 * (0.012 >= min(standLine(p, y, -0.320, 0.560, -0.300, 0.640), standLine(p, y, -0.300, 0.650, -0.300, 0.650)) ? 1.0 : 0.0);
        }
        else if (kind < 288.5)
        {
            // A cow out in a rowing boat, and somebody who is rowing
            float p = b < 0.5 ? x : -x;
            float q = max(max(abs(p) - 0.760 - 0.500 * (y - 0.160), abs(y - 0.110) - 0.130), 0.0 - y - 0.040);
            float v = min(max(standOval(p + 0.360, y - 0.440, 0.260, 0.280), 0.160 - y), min(standOval(p + 0.300, y - 0.800, 0.110, 0.110), min(standLine(p, y, -0.260, 0.780, -0.160, 0.700) - 0.080, min(standLine(p, y, -0.360, 0.830, -0.480, 0.800) - 0.034, min(standLine(p, y, -0.320, 0.560, -0.140, 0.340) - 0.046, standLine(p, y, -0.420, 0.500, -0.220, 0.280) - 0.046)))));
            v = min(v, min(min(standLine(p, y, -0.350, 0.890, -0.400, 0.980), standLine(p, y, -0.250, 0.890, -0.200, 0.980)) - 0.018, min(standLine(p, y, -0.600, 0.360, -0.700, 0.480), standLine(p, y, -0.700, 0.480, -0.680, 0.600)) - 0.014));
            float t = min(standOval(p - 0.360, y - 0.600, 0.066, 0.076), min(standLine(p, y, 0.380, 0.500, 0.420, 0.300) - 0.078, min(standLine(p, y, 0.380, 0.490, 0.180, 0.420) - 0.030, min(standLine(p, y, 0.140, 0.440, 0.700, 0.060), standLine(p, y, 0.700, 0.060, 0.780, 0.010)) - 0.016)));
            t = min(t, min(max(abs(p - 0.360) - 0.110, abs(y - 0.670) - 0.010), standOval(p - 0.360, y - 0.700, 0.064, 0.036)));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.014 >= min(standLine(p, y, -0.330, 0.830, -0.330, 0.830), standLine(p, y, -0.250, 0.835, -0.250, 0.835)) ? 1.0 : 0.0) + 1.3 * (0.010 >= min(standLine(p, y, -0.150, 0.710, -0.150, 0.710), standLine(p, y, -0.120, 0.680, -0.120, 0.680)) ? 1.0 : 0.0) + 1.2 * (0.0 >= min(standOval(p + 0.440, y - 0.480, 0.070, 0.060), standOval(p + 0.280, y - 0.340, 0.050, 0.044)) ? 1.0 : 0.0) + 1.3 * (0.026 >= standLine(p, y, -0.250, 0.610, -0.250, 0.610) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p) - 0.780, abs(y - 0.200) - 0.007) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(abs(p) - 0.700, abs(y - 0.110) - 0.006) ? 1.0 : 0.0) + 1.3 * (0.011 >= standLine(p, y, 0.328, 0.610, 0.328, 0.610) ? 1.0 : 0.0) + 1.1 * (0.0 >= max(abs(p - 0.360) - 0.062, abs(y - 0.686) - 0.007) ? 1.0 : 0.0);
        }
        else if (kind < 289.5)
        {
            // A mouse taking an elephant for a walk
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p - 0.400, y - 0.560, 0.360, 0.270), min(standOval(p - 0.040, y - 0.700, 0.190, 0.190), standOval(p - 0.160, y - 0.690, 0.140, 0.200)));
            q = min(q, min(min(standLine(p, y, -0.100, 0.660, -0.190, 0.500), standLine(p, y, -0.190, 0.500, -0.160, 0.340)) - 0.048, min(standLine(p, y, -0.160, 0.340, -0.240, 0.320) - 0.036, standLine(p, y, 0.730, 0.640, 0.840, 0.440) - 0.015)));
            q = min(q, min(min(standLine(p, y, 0.180, 0.380, 0.100, 0.050), standLine(p, y, 0.280, 0.360, 0.320, 0.050)), min(standLine(p, y, 0.540, 0.360, 0.480, 0.050), standLine(p, y, 0.640, 0.380, 0.700, 0.050))) - 0.060);
            float v = min(standOval(p + 0.640, y - 0.360, 0.074, 0.070), min(min(standLine(p, y, -0.590, 0.440, -0.590, 0.440), standLine(p, y, -0.700, 0.440, -0.700, 0.440)) - 0.050, min(standLine(p, y, -0.700, 0.350, -0.740, 0.340) - 0.030, min(standOval(p + 0.630, y - 0.200, 0.080, 0.110), min(min(standLine(p, y, -0.660, 0.120, -0.720, 0.030), standLine(p, y, -0.610, 0.120, -0.560, 0.030)) - 0.022, standLine(p, y, -0.610, 0.240, -0.500, 0.280) - 0.022)))));
            v = min(v, min(standLine(p, y, -0.560, 0.130, -0.440, 0.060), standLine(p, y, -0.440, 0.060, -0.360, 0.110)) - 0.009);
            float t = min(standLine(p, y, -0.500, 0.280, -0.280, 0.420), min(standLine(p, y, -0.280, 0.420, -0.100, 0.500), standLine(p, y, -0.100, 0.500, 0.060, 0.500))) - 0.008;
            t = min(t, min(max(abs(p + 0.880) - 0.018, abs(y - 0.300) - 0.300), max(abs(p + 0.880) - 0.090, abs(y - 0.640) - 0.060)));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.016 >= standLine(p, y, -0.030, 0.740, -0.030, 0.740) ? 1.0 : 0.0) + 1.1 * (0.010 >= abs(standOval(p - 0.160, y - 0.690, 0.115, 0.165)) ? 1.0 : 0.0) * (p >= 0.120 ? 1.0 : 0.0) + 1.3 * (0.014 >= standLine(p, y, 0.000, 0.520, 0.200, 0.450) ? 1.0 : 0.0) + 1.4 * (0.022 >= standLine(p, y, 0.070, 0.450, 0.070, 0.450) ? 1.0 : 0.0) + 1.3 * (0.011 >= standLine(p, y, -0.665, 0.375, -0.665, 0.375) ? 1.0 : 0.0) + 1.3 * (0.012 >= standLine(p, y, -0.770, 0.340, -0.770, 0.340) ? 1.0 : 0.0) + 1.0 * (0.026 >= min(standLine(p, y, -0.590, 0.440, -0.590, 0.440), standLine(p, y, -0.700, 0.440, -0.700, 0.440)) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p + 0.880) - 0.064, abs(abs(y - 0.640) - 0.022) - 0.006) ? 1.0 : 0.0) + 1.0 * (0.012 >= min(min(standLine(p, y, 0.070, 0.022, 0.070, 0.022), standLine(p, y, 0.120, 0.022, 0.120, 0.022)), min(standLine(p, y, 0.300, 0.022, 0.300, 0.022), min(standLine(p, y, 0.460, 0.022, 0.460, 0.022), standLine(p, y, 0.690, 0.022, 0.690, 0.022)))) ? 1.0 : 0.0);
        }
        else if (kind < 290.5)
        {
            // A shark in the paddling pool
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p + 0.060) - 0.620, abs(y - 0.110) - 0.110), min(max(abs(p + 0.060) - 0.660, abs(y - 0.220) - 0.030), max(abs(p + 0.060) - 0.660, abs(y - 0.040) - 0.034)));
            float v = min(max(max(0.000 * p - 1.000 * y + 0.230, 0.993 * p + 0.120 * y - 0.286), 0.0 - 0.718 * p + 0.696 * y - 0.232), min(max(max(0.000 * p - 1.000 * y + 0.230, 0.972 * p - 0.233 * y - 0.471), 0.0 - 0.812 * p + 0.584 * y + 0.206), min(max(standOval(p + 0.240, y - 0.240, 0.210, 0.150), 0.200 - y), standLine(p, y, -0.300, 0.320, -0.460, 0.330) - 0.050)));
            float t = min(standOval(p + 0.860, y - 0.560, 0.080, 0.086), min(standLine(p, y, -0.860, 0.440, -0.860, 0.300) - 0.074, min(min(standLine(p, y, -0.890, 0.240, -0.900, 0.030), standLine(p, y, -0.830, 0.240, -0.820, 0.030)) - 0.034, min(min(standLine(p, y, -0.920, 0.430, -0.960, 0.340), standLine(p, y, -0.800, 0.430, -0.740, 0.340)) - 0.026, standOval(p + 0.860, y - 0.310, 0.140, 0.052)))));
            t = min(t, min(standLine(p, y, 0.740, 0.200, 0.960, 0.200) - 0.018, min(standLine(p, y, 0.780, 0.200, 0.760, 0.040) - 0.016, max(abs(p - 0.820) - 0.014, abs(y - 0.500) - 0.420))));
            t = min(t, max(standOval(p - 0.820, y - 0.900, 0.300, 0.160), 0.900 - y));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.014 >= standLine(p, y, -0.330, 0.352, -0.330, 0.352) ? 1.0 : 0.0) + 1.2 * (0.100 >= abs(p + 0.400) ? 1.0 : 0.0) * (0.007 >= abs(y - 0.302 - 0.012 * sin(120.0 * p)) ? 1.0 : 0.0) + 1.2 * (0.590 >= abs(p + 0.060) ? 1.0 : 0.0) * (0.007 >= abs(y - 0.262 - 0.010 * sin(40.0 * p)) ? 1.0 : 0.0) + 1.1 * (0.0 >= max(abs(p + 0.060) - 0.580, abs(y - 0.120) - 0.040) ? 1.0 : 0.0) * (abs(sin(15.0 * p)) >= 0.700 ? 1.0 : 0.0) + 1.3 * (0.011 >= min(standLine(p, y, -0.830, 0.570, -0.830, 0.570), standLine(p, y, -0.880, 0.570, -0.880, 0.570)) ? 1.0 : 0.0) + 1.2 * (0.014 >= standLine(p, y, -0.850, 0.525, -0.850, 0.525) ? 1.0 : 0.0) + 1.2 * (0.008 >= abs(standOval(p + 0.860, y - 0.310, 0.110, 0.028)) ? 1.0 : 0.0) + 1.1 * (0.0 >= max(standOval(p - 0.820, y - 0.900, 0.270, 0.130), 0.920 - y) ? 1.0 : 0.0) * (abs(sin(19.0 * (p - 0.820))) >= 0.500 ? 1.0 : 0.0) + 1.2 * (0.012 >= min(standLine(p, y, 0.660, 0.360, 0.660, 0.360), standLine(p, y, 0.680, 0.300, 0.680, 0.300)) ? 1.0 : 0.0) + 1.2 * (0.006 >= standLine(p, y, 0.140, 0.420, 0.200, 0.460) ? 1.0 : 0.0);
        }
        else if (kind < 291.5)
        {
            // A fox at the henhouse, with flowers
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p + 0.440) - 0.340, abs(y - 0.580) - 0.200), min(max(max(0.000 * p - 1.000 * y + 0.760, 0.588 * p + 0.809 * y - 0.615), 0.0 - 0.588 * p + 0.809 * y - 1.132), min(max(abs(abs(p + 0.440) - 0.280) - 0.028, abs(y - 0.200) - 0.200), standLine(p, y, -0.160, 0.400, 0.100, 0.020) - 0.026)));
            q = min(q, min(min(standOval(p + 0.420, y - 1.120, 0.074, 0.052), standLine(p, y, -0.350, 1.170, -0.350, 1.170) - 0.032), standLine(p, y, -0.480, 1.140, -0.540, 1.190) - 0.022));
            float v = min(standOval(p - 0.520, y - 0.740, 0.100, 0.090), min(standLine(p, y, 0.460, 0.720, 0.340, 0.690) - 0.040, min(max(max(0.316 * p - 0.949 * y + 0.604, 0.844 * p + 0.537 * y - 0.904), 0.0 - 0.990 * p + 0.141 * y + 0.344), max(max(0.0 - 0.447 * p - 0.894 * y + 0.966, 0.997 * p + 0.071 * y - 0.673), 0.0 - 0.819 * p + 0.573 * y - 0.022))));
            v = min(v, min(standLine(p, y, 0.560, 0.620, 0.580, 0.340) - 0.092, min(min(standLine(p, y, 0.540, 0.280, 0.520, 0.030), standLine(p, y, 0.620, 0.280, 0.640, 0.030)) - 0.036, min(standLine(p, y, 0.520, 0.590, 0.320, 0.520) - 0.030, min(standLine(p, y, 0.640, 0.300, 0.820, 0.240) - 0.050, min(standLine(p, y, 0.820, 0.240, 0.920, 0.440) - 0.078, standLine(p, y, 0.920, 0.440, 0.900, 0.560) - 0.034))))));
            float t = min(max(max(0.000 * p + 1.000 * y - 0.620, 0.949 * p - 0.316 * y - 0.145), 0.0 - 0.949 * p - 0.316 * y + 0.424), min(min(standLine(p, y, 0.240, 0.660, 0.240, 0.660), standLine(p, y, 0.300, 0.690, 0.300, 0.690)), standLine(p, y, 0.360, 0.660, 0.360, 0.660)) - 0.042);
            t = min(t, min(standLine(p, y, 0.600, 0.580, 0.740, 0.500) - 0.028, min(max(abs(p - 0.790) - 0.090, abs(y - 0.486) - 0.012), max(abs(p - 0.790) - 0.052, abs(y - 0.540) - 0.050))));
            d = min(min(q, v), t);
            lamp = 1.3 * (0.0 >= min(max(abs(p + 0.600) - 0.080, abs(y - 0.600) - 0.090), max(abs(p + 0.300) - 0.080, abs(y - 0.560) - 0.130)) ? 1.0 : 0.0) * (min(min(standOval(p + 0.600, y - 0.580, 0.040, 0.044), standOval(p + 0.600, y - 0.500, 0.070, 0.050)), min(standOval(p + 0.310, y - 0.580, 0.042, 0.046), standOval(p + 0.300, y - 0.480, 0.072, 0.070))) >= 0.0 ? 1.0 : 0.0) + 1.3 * (0.010 >= min(min(standLine(p, y, -0.590, 0.590, -0.590, 0.590), standLine(p, y, -0.300, 0.590, -0.300, 0.590)), standLine(p, y, -0.340, 1.178, -0.340, 1.178)) ? 1.0 : 0.0) + 1.4 * (0.013 >= standLine(p, y, 0.480, 0.755, 0.480, 0.755) ? 1.0 : 0.0) + 1.3 * (0.018 >= standLine(p, y, 0.300, 0.690, 0.300, 0.690) ? 1.0 : 0.0) + 1.2 * (0.020 >= min(min(standLine(p, y, 0.240, 0.660, 0.240, 0.660), standLine(p, y, 0.300, 0.690, 0.300, 0.690)), standLine(p, y, 0.360, 0.660, 0.360, 0.660)) ? 1.0 : 0.0) + 1.1 * (0.006 >= standLine(p, y, 0.360, 0.664, 0.460, 0.680) ? 1.0 : 0.0) + 1.2 * (0.020 >= standLine(p, y, 0.904, 0.590, 0.904, 0.590) ? 1.0 : 0.0) + 1.0 * (0.008 >= min(standLine(p, y, -0.110, 0.360, -0.050, 0.390), min(standLine(p, y, -0.050, 0.270, 0.010, 0.300), standLine(p, y, 0.010, 0.180, 0.070, 0.210))) ? 1.0 : 0.0) + 1.0 * (0.006 >= abs(abs(y - 0.580) - 0.180) ? 1.0 : 0.0) * (0.320 >= abs(p + 0.440) ? 1.0 : 0.0);
        }
        else if (kind < 292.5)
        {
            // A hippopotamus on the scales, who would rather not see
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p + 0.060) - 0.360, abs(y - 0.050) - 0.050), min(max(abs(p - 0.420) - 0.036, abs(y - 0.480) - 0.480), standLine(p, y, 0.420, 0.960, 0.420, 0.960) - 0.150));
            float v = min(standOval(p + 0.080, y - 0.440, 0.250, 0.270), min(min(standLine(p, y, -0.190, 0.260, -0.200, 0.140), standLine(p, y, 0.040, 0.260, 0.050, 0.140)) - 0.070, min(standOval(p + 0.080, y - 0.850, 0.150, 0.110), min(standOval(p + 0.080, y - 0.760, 0.180, 0.110), min(standLine(p, y, -0.200, 0.960, -0.200, 0.960), standLine(p, y, 0.040, 0.960, 0.040, 0.960)) - 0.038))));
            v = min(v, min(min(standLine(p, y, -0.280, 0.580, -0.420, 0.720), standLine(p, y, -0.420, 0.720, -0.180, 0.880)), min(standLine(p, y, 0.120, 0.580, 0.260, 0.720), standLine(p, y, 0.260, 0.720, 0.020, 0.880))) - 0.044);
            float t = min(standOval(p - 0.760, y - 0.400, 0.100, 0.086), min(standLine(p, y, 0.700, 0.440, 0.680, 0.560) - 0.036, min(standLine(p, y, 0.680, 0.600, 0.680, 0.600) - 0.048, min(max(max(1.000 * p + 0.000 * y - 0.640, 0.0 - 0.394 * p - 0.919 * y + 0.785), 0.0 - 0.275 * p + 0.962 * y - 0.430), min(max(max(0.0 - 0.848 * p + 0.530 * y + 0.483, 0.990 * p + 0.141 * y - 0.990), 0.164 * p - 0.986 * y + 0.260), max(abs(p - 0.760) - 0.120, abs(y - 0.130) - 0.130))))));
            t = min(t, min(min(standLine(p, y, 0.740, 0.340, 0.740, 0.260), standLine(p, y, 0.790, 0.340, 0.790, 0.260)) - 0.012, min(standLine(p, y, 0.680, 0.656, 0.680, 0.656) - 0.020, max(abs(p + 0.800) - 0.110, abs(y - 0.050) - 0.050))));
            t = min(t, min(max(abs(p + 0.800) - 0.090, abs(y - 0.120) - 0.022), max(abs(p + 0.800) - 0.066, abs(y - 0.164) - 0.022)));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.120 >= standLine(p, y, 0.420, 0.960, 0.420, 0.960) ? 1.0 : 0.0) * (standLine(p, y, 0.420, 0.960, 0.490, 0.900) >= 0.012 ? 1.0 : 0.0) * (abs(standLine(p, y, 0.420, 0.960, 0.420, 0.960) - 0.090) + 0.200 * (0.700 >= abs(sin(6.0 * atan2(y - 0.960, p - 0.420))) ? 1.0 : 0.0) >= 0.012 ? 1.0 : 0.0) + 1.3 * (0.014 >= min(standLine(p, y, -0.140, 0.790, -0.140, 0.790), standLine(p, y, -0.020, 0.790, -0.020, 0.790)) ? 1.0 : 0.0) + 1.1 * (0.008 >= standLine(p, y, -0.160, 0.710, 0.000, 0.710) ? 1.0 : 0.0) + 1.1 * (0.008 >= min(standLine(p, y, -0.210, 0.870, -0.150, 0.885), standLine(p, y, 0.050, 0.870, -0.010, 0.885)) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(abs(p + 0.060) - 0.320, abs(y - 0.050) - 0.007) ? 1.0 : 0.0) + 1.3 * (0.011 >= standLine(p, y, 0.668, 0.612, 0.668, 0.612) ? 1.0 : 0.0) + 1.0 * (0.008 >= abs(standOval(p + 0.080, y - 0.420, 0.150, 0.170)) ? 1.0 : 0.0) * (0.400 >= y ? 1.0 : 0.0) + 1.2 * (0.018 >= standLine(p, y, -0.800, 0.200, -0.800, 0.200) ? 1.0 : 0.0);
        }
        else if (kind < 293.5)
        {
            // A knight being let down on to his horse
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p + 0.700) - 0.030, abs(y - 0.540) - 0.540), min(standLine(p, y, -0.700, 1.060, 0.120, 1.060) - 0.026, min(standLine(p, y, -0.700, 0.800, -0.440, 1.050) - 0.018, min(max(abs(p + 0.700) - 0.160, abs(y - 0.024) - 0.024), standLine(p, y, 0.100, 1.060, 0.100, 0.960) - 0.010))));
            float v = min(max(abs(p - 0.100) - 0.056, abs(y - 0.900) - 0.060), min(max(max(0.000 * p - 1.000 * y + 0.950, 0.588 * p + 0.809 * y - 0.851), 0.0 - 0.936 * p - 0.351 * y + 0.390), min(max(abs(p - 0.100) - 0.096, abs(y - 0.740) - 0.100), min(min(standLine(p, y, 0.030, 0.640, -0.080, 0.560), standLine(p, y, -0.080, 0.560, -0.060, 0.440)), min(standLine(p, y, 0.170, 0.640, 0.280, 0.560), standLine(p, y, 0.280, 0.560, 0.260, 0.440))) - 0.040)));
            v = min(v, min(standLine(p, y, 0.180, 0.820, 0.300, 0.720) - 0.034, min(standLine(p, y, 0.240, 0.480, 0.420, 1.100) - 0.012, standLine(p, y, 0.020, 0.820, -0.080, 0.700) - 0.034)));
            float t = min(standOval(p - 0.120, y - 0.300, 0.260, 0.110), min(standLine(p, y, 0.340, 0.340, 0.460, 0.500) - 0.070, min(standLine(p, y, 0.480, 0.520, 0.620, 0.560) - 0.052, min(max(max(0.000 * p - 1.000 * y + 0.560, 0.832 * p + 0.555 * y - 0.727), 0.0 - 0.976 * p + 0.217 * y + 0.289), min(standLine(p, y, -0.120, 0.320, -0.240, 0.140) - 0.026, min(min(standLine(p, y, -0.060, 0.240, -0.080, 0.030), standLine(p, y, 0.040, 0.240, 0.040, 0.030)), min(standLine(p, y, 0.240, 0.240, 0.220, 0.030), standLine(p, y, 0.330, 0.260, 0.350, 0.030))) - 0.028)))));
            t = min(t, min(standOval(p + 0.420, y - 0.520, 0.060, 0.070), min(standLine(p, y, -0.420, 0.420, -0.400, 0.280) - 0.070, min(min(standLine(p, y, -0.430, 0.240, -0.460, 0.030), standLine(p, y, -0.380, 0.240, -0.340, 0.030)) - 0.034, min(standLine(p, y, -0.440, 0.430, -0.600, 0.400) - 0.026, standLine(p, y, -0.640, 0.400, -0.640, 0.400) - 0.060)))));
            t = min(t, min(max(abs(p - 0.820) - 0.090, abs(y - 0.120) - 0.120), max(abs(p - 0.820) - 0.110, abs(y - 0.250) - 0.014)));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.0 >= max(abs(p - 0.100) - 0.044, abs(y - 0.912) - 0.008) ? 1.0 : 0.0) + 1.1 * (0.0 >= max(abs(p - 0.100) - 0.010, abs(y - 0.740) - 0.060) ? 1.0 : 0.0) + 1.1 * (0.0 >= max(abs(p - 0.100) - 0.060, abs(y - 0.750) - 0.010) ? 1.0 : 0.0) + 1.3 * (0.013 >= standLine(p, y, 0.520, 0.560, 0.520, 0.560) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(standOval(p - 0.120, y - 0.330, 0.140, 0.080), 0.330 - y) ? 1.0 : 0.0) + 1.0 * (0.014 >= min(standLine(p, y, -0.060, 0.300, -0.060, 0.300), min(standLine(p, y, 0.120, 0.270, 0.120, 0.270), standLine(p, y, 0.280, 0.300, 0.280, 0.300))) ? 1.0 : 0.0) + 1.3 * (0.011 >= standLine(p, y, -0.392, 0.530, -0.392, 0.530) ? 1.0 : 0.0) + 1.2 * (0.008 >= abs(standLine(p, y, -0.640, 0.400, -0.640, 0.400) - 0.040) ? 1.0 : 0.0) + 1.1 * (0.016 >= min(standLine(p, y, -0.080, 0.560, -0.080, 0.560), standLine(p, y, 0.280, 0.560, 0.280, 0.560)) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(abs(p - 0.820) - 0.070, abs(y - 0.150) - 0.006) ? 1.0 : 0.0) + 1.0 * (0.006 >= standLine(p, y, -0.660, 1.060, 0.080, 1.060) ? 1.0 : 0.0);
        }
        else if (kind < 294.5)
        {
            // A rhinoceros in a shopping trolley, and a lady who came in for milk
            float p = b < 0.5 ? x : -x;
            float q = min(min(standLine(p, y, -0.420, 0.620, -0.300, 0.300), standLine(p, y, -0.300, 0.300, 0.400, 0.300)), min(standLine(p, y, 0.400, 0.300, 0.480, 0.560), min(standLine(p, y, -0.300, 0.300, -0.260, 0.150), standLine(p, y, -0.260, 0.150, 0.420, 0.150)))) - 0.018;
            q = min(q, min(min(standLine(p, y, -0.220, 0.060, -0.220, 0.060), standLine(p, y, 0.380, 0.060, 0.380, 0.060)) - 0.060, standLine(p, y, -0.420, 0.620, -0.540, 0.640) - 0.018));
            float v = min(standOval(p - 0.040, y - 0.640, 0.380, 0.250), min(standOval(p - 0.440, y - 0.760, 0.160, 0.140), standLine(p, y, 0.480, 0.720, 0.640, 0.660) - 0.090));
            v = min(v, min(max(max(0.0 - 0.164 * p - 0.986 * y + 0.812, 1.000 * p + 0.000 * y - 0.740), 0.0 - 0.908 * p + 0.419 * y + 0.261), min(max(max(0.0 - 0.406 * p - 0.914 * y + 0.952, 0.990 * p + 0.141 * y - 0.694), 0.0 - 0.819 * p + 0.573 * y - 0.061), min(max(max(0.196 * p - 0.981 * y + 0.757, 0.822 * p + 0.569 * y - 0.851), 0.0 - 0.998 * p + 0.067 * y + 0.283), standLine(p, y, -0.320, 0.700, -0.420, 0.560) - 0.016))));
            v = min(v, min(standLine(p, y, 0.200, 0.480, 0.240, 0.360), standLine(p, y, -0.140, 0.480, -0.120, 0.360)) - 0.070);
            float t = min(standOval(p + 0.760, y - 0.800, 0.066, 0.076), min(standLine(p, y, -0.800, 0.880, -0.800, 0.880) - 0.040, min(max(max(0.0 - 0.965 * p + 0.263 * y - 0.938, 0.000 * p - 1.000 * y + 0.120), 0.972 * p + 0.236 * y + 0.555), standLine(p, y, -0.760, 0.680, -0.540, 0.640) - 0.028)));
            t = min(t, min(min(standLine(p, y, -0.820, 0.160, -0.820, 0.030), standLine(p, y, -0.720, 0.160, -0.720, 0.030)) - 0.028, max(abs(p - 0.860) - 0.060, abs(y - 0.060) - 0.060)));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.016 >= standLine(p, y, 0.490, 0.790, 0.490, 0.790) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(standOval(p - 0.040, y - 0.430, 0.360, 0.120), 0.320 - y) ? 1.0 : 0.0) * (0.520 >= y ? 1.0 : 0.0) * (max(abs(sin(26.0 * p)), abs(sin(26.0 * y))) >= 0.930 ? 1.0 : 0.0) + 1.2 * (0.008 >= min(standLine(p, y, -0.300, 0.300, 0.400, 0.300), standLine(p, y, -0.420, 0.620, -0.300, 0.300)) ? 1.0 : 0.0) + 1.3 * (0.024 >= min(standLine(p, y, -0.220, 0.060, -0.220, 0.060), standLine(p, y, 0.380, 0.060, 0.380, 0.060)) ? 1.0 : 0.0) + 1.3 * (0.011 >= standLine(p, y, -0.734, 0.815, -0.734, 0.815) ? 1.0 : 0.0) + 1.1 * (0.0 >= max(max(0.0 - 0.974 * p + 0.227 * y - 0.877, 0.000 * p - 1.000 * y + 0.260), 0.974 * p + 0.227 * y + 0.623) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p - 0.860) - 0.040, abs(y - 0.070) - 0.018) ? 1.0 : 0.0) + 1.1 * (0.008 >= abs(standOval(p - 0.360, y - 0.700, 0.060, 0.140)) ? 1.0 : 0.0) * (0.360 >= p ? 1.0 : 0.0) + 1.0 * (0.008 >= standLine(p, y, 0.600, 0.620, 0.690, 0.625) ? 1.0 : 0.0);
        }
        else if (kind < 295.5)
        {
            // A fish out fishing, and what it has caught
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p + 0.560) - 0.440, abs(y - 0.110) - 0.110), min(max(abs(p + 0.560) - 0.480, abs(y - 0.230) - 0.024), min(max(abs(p + 0.860) - 0.030, abs(y - 0.120) - 0.200), max(abs(p + 0.260) - 0.030, abs(y - 0.120) - 0.200))));
            float v = min(standOval(p + 0.500, y - 0.540, 0.140, 0.220), min(standOval(p + 0.440, y - 0.720, 0.120, 0.110), min(standLine(p, y, -0.540, 0.340, -0.360, 0.290) - 0.050, min(max(max(0.0 - 0.541 * p + 0.841 * y - 0.449, 0.998 * p - 0.055 * y + 0.261), 0.0 - 0.569 * p - 0.822 * y + 0.022), max(max(0.555 * p + 0.832 * y - 0.183, 0.0 - 0.916 * p - 0.401 * y - 0.418), 0.981 * p - 0.196 * y + 0.710)))));
            v = min(v, min(standLine(p, y, -0.440, 0.520, -0.300, 0.500) - 0.034, min(max(abs(p + 0.440) - 0.140, abs(y - 0.832) - 0.012), max(abs(p + 0.440) - 0.080, abs(y - 0.880) - 0.050))));
            float t = min(standLine(p, y, -0.340, 0.440, 0.300, 1.020) - 0.013, standLine(p, y, 0.300, 1.020, 0.400, 0.700) - 0.006);
            t = min(t, min(standOval(p - 0.420, y - 0.600, 0.070, 0.080), min(standLine(p, y, 0.460, 0.500, 0.540, 0.260) - 0.090, min(min(standLine(p, y, 0.420, 0.480, 0.280, 0.560), standLine(p, y, 0.280, 0.560, 0.220, 0.700)) - 0.028, min(standLine(p, y, 0.520, 0.460, 0.660, 0.560), standLine(p, y, 0.660, 0.560, 0.680, 0.700)) - 0.028))));
            t = min(t, min(min(standLine(p, y, 0.520, 0.240, 0.420, 0.100), standLine(p, y, 0.420, 0.100, 0.500, 0.000)), min(standLine(p, y, 0.580, 0.240, 0.680, 0.140), standLine(p, y, 0.680, 0.140, 0.660, 0.010))) - 0.040);
            t = min(t, max(abs(p + 0.780) - 0.060, abs(y - 0.320) - 0.070));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.018 >= standLine(p, y, -0.400, 0.750, -0.400, 0.750) ? 1.0 : 0.0) + 1.1 * (0.007 >= min(abs(standOval(p + 0.500, y - 0.560, 0.100, 0.060)), min(abs(standOval(p + 0.500, y - 0.480, 0.100, 0.060)), abs(standOval(p + 0.500, y - 0.400, 0.090, 0.050)))) ? 1.0 : 0.0) * (-0.440 >= p ? 1.0 : 0.0) + 1.0 * (0.009 >= standLine(p, y, -0.360, 0.690, -0.330, 0.680) ? 1.0 : 0.0) + 1.1 * (0.0 >= max(abs(p + 0.440) - 0.078, abs(y - 0.852) - 0.008) ? 1.0 : 0.0) + 1.3 * (0.012 >= min(standLine(p, y, 0.396, 0.620, 0.396, 0.620), standLine(p, y, 0.444, 0.620, 0.444, 0.620)) ? 1.0 : 0.0) + 1.3 * (0.018 >= standLine(p, y, 0.410, 0.566, 0.410, 0.566) ? 1.0 : 0.0) + 1.1 * (0.0 >= max(max(0.164 * p + 0.986 * y - 0.575, 1.000 * p + 0.000 * y - 0.500), 0.0 - 0.928 * p - 0.371 * y + 0.598) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(abs(p + 0.560) - 0.420, abs(y - 0.150) - 0.006) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(abs(p + 0.560) - 0.420, abs(y - 0.080) - 0.006) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p + 0.780) - 0.050, abs(y - 0.350) - 0.010) ? 1.0 : 0.0) + 1.2 * (0.014 >= min(standLine(p, y, 0.740, 0.420, 0.740, 0.420), min(standLine(p, y, 0.300, 0.300, 0.300, 0.300), standLine(p, y, 0.780, 0.560, 0.780, 0.560))) ? 1.0 : 0.0);
        }
        else if (kind < 296.5)
        {
            // A lion with a chair, and somebody up on the stool
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p - 0.560) - 0.180 + 0.100 * y, abs(y - 0.140) - 0.140), min(max(abs(p - 0.560) - 0.190, abs(y - 0.290) - 0.018), max(abs(p - 0.560) - 0.200, abs(y - 0.012) - 0.012)));
            float v = min(standLine(p, y, -0.480, 0.760, -0.480, 0.760) - 0.220 - 0.022 * sin(13.0 * atan2(y - 0.760, p + 0.480)), min(standLine(p, y, -0.500, 0.560, -0.540, 0.280) - 0.130, min(min(standLine(p, y, -0.600, 0.240, -0.620, 0.040), standLine(p, y, -0.470, 0.240, -0.450, 0.040)) - 0.054, min(standLine(p, y, -0.640, 0.180, -0.860, 0.200) - 0.018, standLine(p, y, -0.860, 0.200, -0.900, 0.420) - 0.018))));
            v = min(v, min(standLine(p, y, -0.900, 0.460, -0.900, 0.460) - 0.050, min(min(standLine(p, y, -0.440, 0.540, -0.220, 0.520), standLine(p, y, -0.420, 0.440, -0.220, 0.460)) - 0.046, min(min(standLine(p, y, -0.640, 0.540, -0.780, 0.700), standLine(p, y, -0.780, 0.700, -0.740, 0.860)) - 0.042, standOval(p + 0.410, y - 0.030, 0.090, 0.034)))));
            float t = min(max(abs(p + 0.060) - 0.014, abs(y - 0.540) - 0.140), min(max(abs(p + 0.130) - 0.080, abs(y - 0.680) - 0.012), min(max(abs(p + 0.130) - 0.080, abs(y - 0.400) - 0.012), min(standLine(p, y, -0.060, 0.660, 0.140, 0.680), min(standLine(p, y, -0.060, 0.560, 0.140, 0.580), min(standLine(p, y, -0.060, 0.430, 0.140, 0.440), standLine(p, y, -0.060, 0.500, 0.140, 0.500)))) - 0.012)));
            t = min(t, min(standOval(p - 0.600, y - 0.840, 0.062, 0.072), min(standLine(p, y, 0.600, 0.740, 0.590, 0.580) - 0.074, min(min(standLine(p, y, 0.560, 0.540, 0.480, 0.440), standLine(p, y, 0.480, 0.440, 0.520, 0.320)) - 0.036, min(standLine(p, y, 0.620, 0.540, 0.640, 0.320) - 0.036, min(max(abs(p - 0.600) - 0.100, abs(y - 0.905) - 0.010), max(abs(p - 0.600) - 0.060, abs(y - 0.970) - 0.070)))))));
            t = min(t, min(min(standLine(p, y, 0.560, 0.720, 0.460, 0.660), standLine(p, y, 0.460, 0.660, 0.500, 0.780)), min(standLine(p, y, 0.660, 0.720, 0.740, 0.660), standLine(p, y, 0.740, 0.660, 0.690, 0.780))) - 0.026);
            d = min(min(q, v), t);
            lamp = 1.2 * (0.009 >= abs(standOval(p + 0.450, y - 0.760, 0.130, 0.130)) ? 1.0 : 0.0) + 1.4 * (0.015 >= min(standLine(p, y, -0.470, 0.800, -0.470, 0.800), standLine(p, y, -0.380, 0.800, -0.380, 0.800)) ? 1.0 : 0.0) + 1.2 * (0.0 >= standOval(p + 0.410, y - 0.745, 0.024, 0.016) ? 1.0 : 0.0) + 1.1 * (0.008 >= min(standLine(p, y, -0.480, 0.700, -0.410, 0.690), standLine(p, y, -0.410, 0.690, -0.360, 0.710)) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p - 0.560) - 0.130, abs(y - 0.140) - 0.090) ? 1.0 : 0.0) * (abs(sin(22.0 * (p - 0.560))) >= 0.500 ? 1.0 : 0.0) + 1.3 * (0.010 >= min(standLine(p, y, 0.578, 0.850, 0.578, 0.850), standLine(p, y, 0.620, 0.850, 0.620, 0.850)) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p - 0.600) - 0.058, abs(y - 0.925) - 0.007) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p - 0.600) - 0.010, abs(y - 0.660) - 0.070) ? 1.0 : 0.0) + 1.0 * (0.0 >= standOval(p - 0.600, y - 0.808, 0.014, 0.010) ? 1.0 : 0.0);
        }
        else if (kind < 297.5)
        {
            // An octopus in goal, and somebody who has put the ball down
            float p = b < 0.5 ? x : -x;
            float q = min(min(max(abs(p + 0.920) - 0.022, abs(y - 0.460) - 0.460), max(abs(p - 0.300) - 0.022, abs(y - 0.460) - 0.460)), max(abs(p + 0.310) - 0.632, abs(y - 0.920) - 0.022));
            float v = min(standOval(p + 0.310, y - 0.600, 0.150, 0.190), min(standOval(p + 0.310, y - 0.400, 0.110, 0.110), min(max(abs(p + 0.310) - 0.160, abs(y - 0.690) - 0.012), max(standOval(p + 0.310, y - 0.700, 0.140, 0.110), 0.700 - y))));
            v = min(v, min(min(standLine(p, y, -0.380, 0.400, -0.600, 0.560), standLine(p, y, -0.600, 0.560, -0.780, 0.780)), min(standLine(p, y, -0.240, 0.400, -0.020, 0.560), standLine(p, y, -0.020, 0.560, 0.160, 0.780))) - 0.032);
            v = min(v, min(min(standLine(p, y, -0.380, 0.360, -0.640, 0.360), standLine(p, y, -0.640, 0.360, -0.820, 0.460)), min(standLine(p, y, -0.240, 0.360, 0.020, 0.360), standLine(p, y, 0.020, 0.360, 0.200, 0.460))) - 0.032);
            v = min(v, min(min(standLine(p, y, -0.380, 0.340, -0.560, 0.180), standLine(p, y, -0.560, 0.180, -0.780, 0.120)), min(standLine(p, y, -0.240, 0.340, -0.060, 0.180), standLine(p, y, -0.060, 0.180, 0.160, 0.120))) - 0.032);
            v = min(v, min(min(standLine(p, y, -0.340, 0.320, -0.420, 0.040), standLine(p, y, -0.280, 0.320, -0.200, 0.040)) - 0.034, min(min(standLine(p, y, -0.790, 0.810, -0.790, 0.810), standLine(p, y, 0.170, 0.810, 0.170, 0.810)), min(min(standLine(p, y, -0.840, 0.480, -0.840, 0.480), standLine(p, y, 0.210, 0.480, 0.210, 0.480)), min(standLine(p, y, -0.800, 0.110, -0.800, 0.110), standLine(p, y, 0.180, 0.110, 0.180, 0.110)))) - 0.056));
            float t = min(standLine(p, y, 0.560, 0.060, 0.560, 0.060) - 0.060, min(standOval(p - 0.800, y - 0.560, 0.062, 0.072), min(standLine(p, y, 0.810, 0.460, 0.820, 0.290) - 0.074, min(min(standLine(p, y, 0.800, 0.260, 0.740, 0.030), standLine(p, y, 0.850, 0.260, 0.920, 0.040)) - 0.036, min(standLine(p, y, 0.780, 0.450, 0.700, 0.340), standLine(p, y, 0.850, 0.450, 0.930, 0.350)) - 0.026))));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.022 >= min(standLine(p, y, -0.370, 0.600, -0.370, 0.600), standLine(p, y, -0.250, 0.600, -0.250, 0.600)) ? 1.0 : 0.0) + 1.1 * (0.009 >= min(standLine(p, y, -0.410, 0.655, -0.340, 0.635), standLine(p, y, -0.210, 0.655, -0.280, 0.635)) ? 1.0 : 0.0) + 1.1 * (0.0 >= max(abs(p + 0.310) - 0.140, abs(y - 0.725) - 0.008) ? 1.0 : 0.0) + 1.1 * (0.026 >= min(min(standLine(p, y, -0.790, 0.810, -0.790, 0.810), standLine(p, y, 0.170, 0.810, 0.170, 0.810)), min(min(standLine(p, y, -0.840, 0.480, -0.840, 0.480), standLine(p, y, 0.210, 0.480, 0.210, 0.480)), min(standLine(p, y, -0.800, 0.110, -0.800, 0.110), standLine(p, y, 0.180, 0.110, 0.180, 0.110)))) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p + 0.310) - 0.600, abs(y - 0.920) - 0.007) ? 1.0 : 0.0) + 1.3 * (0.014 >= min(standLine(p, y, 0.560, 0.060, 0.560, 0.060), min(standLine(p, y, 0.522, 0.080, 0.522, 0.080), standLine(p, y, 0.590, 0.030, 0.590, 0.030))) ? 1.0 : 0.0) + 1.3 * (0.012 >= standLine(p, y, 0.760, 0.575, 0.760, 0.575) ? 1.0 : 0.0) + 1.1 * (0.0 >= max(abs(p - 0.815) - 0.050, abs(y - 0.380) - 0.030) ? 1.0 : 0.0) + 1.0 * (0.009 >= standLine(p, y, -0.350, 0.510, -0.270, 0.510) ? 1.0 : 0.0);
        }
        else if (kind < 298.5)
        {
            // A pig at the opera, on the high note, and the conductor
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p + 0.280) - 0.560, abs(y - 0.060) - 0.060), min(max(abs(p - 0.560) - 0.120, abs(y - 0.050) - 0.050), min(standLine(p, y, 0.420, 0.040, 0.420, 0.420) - 0.012, standLine(p, y, 0.340, 0.440, 0.480, 0.520) - 0.018)));
            float v = min(standOval(p + 0.300, y - 0.460, 0.260, 0.240), min(max(max(0.000 * p + 1.000 * y - 0.420, 0.911 * p + 0.412 * y - 0.064), 0.0 - 0.527 * p - 0.850 * y + 0.104), min(max(max(0.000 * p + 1.000 * y - 0.420, 0.527 * p - 0.850 * y + 0.420), 0.0 - 0.911 * p + 0.412 * y - 0.610), min(max(abs(p + 0.300) - 0.300, abs(y - 0.140) - 0.024), standOval(p + 0.280, y - 0.800, 0.140, 0.130)))));
            v = min(v, min(standLine(p, y, -0.200, 0.800, -0.130, 0.830) - 0.056, min(min(max(max(0.447 * p - 0.894 * y + 0.957, 0.614 * p + 0.789 * y - 0.542), 0.0 - 0.996 * p - 0.091 * y - 0.299), max(max(0.0 - 0.243 * p - 0.970 * y + 0.825, 0.965 * p + 0.263 * y - 0.044), 0.0 - 0.874 * p + 0.486 * y - 0.692)), min(min(standLine(p, y, -0.120, 0.560, 0.060, 0.620), standLine(p, y, 0.060, 0.620, 0.120, 0.780)), min(standLine(p, y, -0.480, 0.560, -0.640, 0.600), standLine(p, y, -0.640, 0.600, -0.700, 0.760))) - 0.044)));
            v = min(v, min(max(max(0.447 * p - 0.894 * y + 0.975, 0.789 * p + 0.614 * y - 0.253), 0.0 - 0.934 * p - 0.356 * y - 0.101), max(max(0.0 - 0.707 * p - 0.707 * y + 0.523, 0.894 * p - 0.447 * y + 0.492), 0.0 - 0.753 * p + 0.659 * y - 0.713)));
            float t = min(standOval(p - 0.560, y - 0.330, 0.120, 0.130), min(standLine(p, y, 0.540, 0.420, 0.520, 0.560) - 0.052, min(standOval(p - 0.520, y - 0.600, 0.060, 0.056), min(max(max(1.000 * p + 0.000 * y - 0.480, 0.0 - 0.124 * p - 0.992 * y + 0.625), 0.0 - 0.351 * p + 0.936 * y - 0.403), min(max(max(0.0 - 0.753 * p + 0.659 * y + 0.258, 1.000 * p + 0.000 * y - 0.780), 0.0 - 0.275 * p - 0.962 * y + 0.503), max(max(0.0 - 0.316 * p - 0.949 * y + 0.778, 0.992 * p + 0.124 * y - 0.672), 0.0 - 0.768 * p + 0.640 * y + 0.005))))));
            t = min(t, min(min(standLine(p, y, 0.530, 0.220, 0.530, 0.110), standLine(p, y, 0.590, 0.220, 0.590, 0.110)) - 0.012, min(min(standLine(p, y, 0.500, 0.380, 0.380, 0.480), standLine(p, y, 0.620, 0.400, 0.700, 0.560)) - 0.026, standLine(p, y, 0.380, 0.480, 0.260, 0.640) - 0.008)));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.014 >= min(standLine(p, y, -0.300, 0.830, -0.300, 0.830), standLine(p, y, -0.220, 0.840, -0.220, 0.840)) ? 1.0 : 0.0) + 1.3 * (0.0 >= standOval(p + 0.210, y - 0.745, 0.030, 0.036) ? 1.0 : 0.0) + 1.2 * (0.009 >= min(standLine(p, y, -0.125, 0.842, -0.125, 0.842), standLine(p, y, -0.110, 0.820, -0.110, 0.820)) ? 1.0 : 0.0) + 1.2 * (0.009 >= abs(standOval(p + 0.280, y - 0.660, 0.140, 0.080)) ? 1.0 : 0.0) * (0.660 >= y ? 1.0 : 0.0) + 1.1 * (0.0 >= max(abs(p + 0.300) - 0.260, abs(y - 0.150) - 0.007) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p + 0.280) - 0.520, abs(y - 0.060) - 0.024) ? 1.0 : 0.0) * (abs(sin(18.0 * p)) >= 0.800 ? 1.0 : 0.0) + 1.3 * (0.010 >= standLine(p, y, 0.500, 0.612, 0.500, 0.612) ? 1.0 : 0.0) + 1.2 * (0.006 >= standLine(p, y, 0.350, 0.452, 0.470, 0.530) ? 1.0 : 0.0) + 1.3 * (0.022 >= min(standLine(p, y, 0.100, 0.920, 0.100, 0.920), min(standLine(p, y, 0.240, 0.860, 0.240, 0.860), standLine(p, y, 0.340, 0.980, 0.340, 0.980))) ? 1.0 : 0.0) + 1.2 * (0.006 >= min(standLine(p, y, 0.120, 0.920, 0.120, 1.030), min(standLine(p, y, 0.260, 0.860, 0.260, 0.970), standLine(p, y, 0.360, 0.980, 0.360, 1.080))) ? 1.0 : 0.0);
        }
        else if (kind < 299.5)
        {
            // A cat burglar on the ladder, and the dog who is holding it
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p - 0.500) - 0.420, abs(y - 0.420) - 0.420), min(max(max(0.000 * p - 1.000 * y + 0.820, 0.530 * p + 0.848 * y - 1.215), 0.0 - 0.530 * p + 0.848 * y - 0.685), max(abs(p - 0.720) - 0.050, abs(y - 1.020) - 0.110)));
            float v = min(min(standLine(p, y, -0.500, 0.000, -0.020, 0.760), standLine(p, y, -0.380, 0.000, 0.080, 0.740)) - 0.013, min(min(standLine(p, y, -0.450, 0.080, -0.330, 0.080), standLine(p, y, -0.370, 0.200, -0.256, 0.200)), min(standLine(p, y, -0.296, 0.320, -0.180, 0.320), min(standLine(p, y, -0.220, 0.440, -0.108, 0.440), standLine(p, y, -0.145, 0.560, -0.030, 0.560)))) - 0.011);
            float t = min(standLine(p, y, -0.220, 0.560, -0.140, 0.740) - 0.094, min(standOval(p + 0.080, y - 0.920, 0.100, 0.088), min(min(max(max(0.555 * p - 0.832 * y + 0.893, 0.759 * p + 0.651 * y - 0.567), 0.0 - 1.000 * p + 0.000 * y - 0.170), max(max(0.0 - 0.555 * p - 0.832 * y + 0.804, 1.000 * p + 0.000 * y - 0.010), 0.0 - 0.759 * p + 0.651 * y - 0.689)), min(min(standLine(p, y, -0.220, 0.500, -0.180, 0.460), standLine(p, y, -0.200, 0.520, -0.260, 0.330)) - 0.040, standLine(p, y, -0.080, 0.760, 0.050, 0.700) - 0.034))));
            t = min(t, min(min(standLine(p, y, -0.280, 0.500, -0.440, 0.460), standLine(p, y, -0.440, 0.460, -0.460, 0.640)) - 0.018, min(standOval(p + 0.360, y - 0.760, 0.130, 0.140), standLine(p, y, -0.300, 0.860, -0.200, 0.780) - 0.026)));
            t = min(t, min(standOval(p + 0.660, y - 0.480, 0.084, 0.078), min(standLine(p, y, -0.600, 0.470, -0.530, 0.460) - 0.042, min(standLine(p, y, -0.690, 0.380, -0.700, 0.180) - 0.084, min(min(standLine(p, y, -0.720, 0.140, -0.730, 0.030), standLine(p, y, -0.650, 0.140, -0.640, 0.030)) - 0.036, min(standLine(p, y, -0.660, 0.360, -0.460, 0.240) - 0.028, min(standLine(p, y, -0.730, 0.520, -0.760, 0.400) - 0.036, standLine(p, y, -0.780, 0.140, -0.900, 0.260) - 0.018)))))));
            d = min(min(q, v), t);
            lamp = 1.2 * (0.0 >= max(abs(abs(p - 0.500) - 0.220) - 0.090, abs(abs(y - 0.460) - 0.170) - 0.100) ? 1.0 : 0.0) * (abs(abs(p - 0.500) - 0.220) >= 0.010 ? 1.0 : 0.0) + 1.4 * (0.016 >= min(standLine(p, y, -0.110, 0.930, -0.110, 0.930), standLine(p, y, -0.045, 0.930, -0.045, 0.930)) ? 1.0 : 0.0) + 1.1 * (0.0 >= standOval(p + 0.080, y - 0.925, 0.092, 0.050) ? 1.0 : 0.0) * (min(standLine(p, y, -0.110, 0.930, -0.110, 0.930), standLine(p, y, -0.045, 0.930, -0.045, 0.930)) >= 0.027 ? 1.0 : 0.0) + 1.1 * (0.0 >= standLine(p, y, -0.220, 0.560, -0.140, 0.740) - 0.080 ? 1.0 : 0.0) * (sin(60.0 * y) >= 0.600 ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p + 0.360) - 0.030, abs(y - 0.750) - 0.008) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p + 0.360) - 0.008, abs(y - 0.750) - 0.050) ? 1.0 : 0.0) + 1.4 * (0.013 >= standLine(p, y, -0.640, 0.500, -0.640, 0.500) ? 1.0 : 0.0) + 1.1 * (0.0 >= max(abs(p + 0.690) - 0.080, abs(y - 0.390) - 0.009) ? 1.0 : 0.0);
        }
        else if (kind < 300.5)
        {
            // A snake with a flute, and the gentleman in the basket
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p - 0.480) - 0.170 - 0.220 * y, abs(y - 0.150) - 0.150), max(abs(p - 0.480) - 0.250, abs(y - 0.310) - 0.022));
            float v = min(standOval(p + 0.560, y - 0.060, 0.300, 0.062), min(standOval(p + 0.560, y - 0.160, 0.240, 0.058), min(standOval(p + 0.560, y - 0.250, 0.180, 0.054), min(standLine(p, y, -0.520, 0.260, -0.640, 0.440) - 0.054, min(standLine(p, y, -0.640, 0.440, -0.520, 0.620) - 0.054, standLine(p, y, -0.520, 0.620, -0.480, 0.740) - 0.054)))));
            v = min(v, min(standOval(p + 0.440, y - 0.790, 0.120, 0.076), min(standOval(p + 0.470, y - 0.880, 0.110, 0.066), min(standLine(p, y, -0.470, 0.950, -0.470, 0.950) - 0.030, standLine(p, y, -0.860, 0.040, -0.940, 0.140) - 0.022))));
            float t = min(standLine(p, y, -0.330, 0.770, -0.040, 0.640) - 0.018, max(max(0.0 - 0.394 * p + 0.919 * y - 0.621, 0.997 * p - 0.083 * y + 0.047), 0.0 - 0.832 * p - 0.555 * y + 0.311));
            t = min(t, min(standLine(p, y, 0.480, 0.330, 0.440, 0.620) - 0.080, min(standOval(p - 0.440, y - 0.790, 0.066, 0.078), min(min(standLine(p, y, 0.390, 0.660, 0.240, 0.740), standLine(p, y, 0.240, 0.740, 0.340, 0.900)), min(standLine(p, y, 0.500, 0.660, 0.660, 0.740), standLine(p, y, 0.660, 0.740, 0.560, 0.920))) - 0.028)));
            t = min(t, min(max(abs(p - 0.440) - 0.100, abs(y - 0.862) - 0.010), max(standOval(p - 0.440, y - 0.866, 0.064, 0.080), 0.866 - y)));
            t = min(t, min(max(abs(p - 0.880) - 0.060, abs(y - 0.020) - 0.020), max(standOval(p - 0.880, y - 0.130, 0.080, 0.100), y - 0.130)));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.014 >= min(standLine(p, y, -0.400, 0.815, -0.400, 0.815), standLine(p, y, -0.470, 0.820, -0.470, 0.820)) ? 1.0 : 0.0) + 1.2 * (0.008 >= min(abs(y - 0.880 + 0.200 * (p + 0.470)), abs(y - 0.900 - 0.300 * (p + 0.470))) ? 1.0 : 0.0) * (0.0 >= standOval(p + 0.470, y - 0.890, 0.090, 0.050) ? 1.0 : 0.0) + 1.0 * (-0.018 >= min(standOval(p + 0.560, y - 0.060, 0.300, 0.062), min(standOval(p + 0.560, y - 0.160, 0.240, 0.058), standOval(p + 0.560, y - 0.250, 0.180, 0.054))) ? 1.0 : 0.0) * (sin(46.0 * p) >= 0.900 ? 1.0 : 0.0) + 1.2 * (0.010 >= min(standLine(p, y, -0.240, 0.729, -0.240, 0.729), min(standLine(p, y, -0.180, 0.703, -0.180, 0.703), standLine(p, y, -0.120, 0.676, -0.120, 0.676))) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p - 0.480) - 0.160 - 0.200 * y, abs(y - 0.150) - 0.130) ? 1.0 : 0.0) * (max(abs(sin(22.0 * p + 22.0 * y)), abs(sin(22.0 * p - 22.0 * y))) >= 0.900 ? 1.0 : 0.0) + 1.4 * (0.011 >= min(standLine(p, y, 0.415, 0.800, 0.415, 0.800), standLine(p, y, 0.465, 0.800, 0.465, 0.800)) ? 1.0 : 0.0) + 1.1 * (0.0 >= max(max(0.000 * p + 1.000 * y - 0.690, 0.990 * p - 0.141 * y - 0.387), 0.0 - 0.973 * p - 0.232 * y + 0.559) ? 1.0 : 0.0) + 1.2 * (0.018 >= min(standLine(p, y, 0.080, 0.780, 0.080, 0.780), min(standLine(p, y, 0.160, 0.880, 0.160, 0.880), standLine(p, y, 0.060, 0.960, 0.060, 0.960))) ? 1.0 : 0.0);
        }
        else if (kind < 301.5)
        {
            // A dragon doing the candles, and a birthday that is nearly over
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p - 0.500) - 0.300, abs(y - 0.190) - 0.024), min(max(abs(p - 0.500) - 0.030, abs(y - 0.090) - 0.090), min(max(abs(p - 0.500) - 0.220, abs(y - 0.300) - 0.090), max(abs(p - 0.500) - 0.140, abs(y - 0.460) - 0.074))));
            q = min(q, min(min(max(abs(p - 0.400) - 0.012, abs(y - 0.590) - 0.060), max(abs(p - 0.500) - 0.012, abs(y - 0.590) - 0.060)), max(abs(p - 0.600) - 0.012, abs(y - 0.590) - 0.060)));
            float v = min(standOval(p + 0.580, y - 0.300, 0.220, 0.260), min(standLine(p, y, -0.500, 0.460, -0.420, 0.700) - 0.090, min(standOval(p + 0.340, y - 0.800, 0.130, 0.090), min(standLine(p, y, -0.280, 0.780, -0.160, 0.750) - 0.056, min(max(max(0.394 * p - 0.919 * y + 0.938, 0.607 * p + 0.794 * y - 0.478), 0.0 - 0.848 * p - 0.530 * y + 0.089), max(max(0.0 - 0.141 * p - 0.990 * y + 0.813, 0.817 * p + 0.577 * y - 0.275), 0.0 - 0.954 * p - 0.298 * y - 0.065))))));
            v = min(v, min(min(max(max(0.625 * p - 0.781 * y + 0.762, 0.762 * p + 0.648 * y + 0.034), 0.0 - 0.894 * p - 0.447 * y - 0.340), max(max(0.581 * p - 0.814 * y + 0.749, 0.430 * p + 0.903 * y - 0.229), 0.0 - 0.731 * p - 0.682 * y - 0.225)), min(min(standLine(p, y, -0.740, 0.160, -0.880, 0.080), standLine(p, y, -0.880, 0.080, -0.970, 0.240)) - 0.040, min(standOval(p + 0.440, y - 0.050, 0.120, 0.050), standLine(p, y, -0.440, 0.400, -0.300, 0.440) - 0.030))));
            float t = min(standOval(p - 0.880, y - 0.420, 0.054, 0.062), min(standLine(p, y, 0.890, 0.340, 0.900, 0.210) - 0.058, min(min(standLine(p, y, 0.880, 0.180, 0.870, 0.030), standLine(p, y, 0.920, 0.180, 0.930, 0.030)) - 0.026, min(max(max(0.000 * p - 1.000 * y + 0.470, 0.974 * p + 0.225 * y - 1.002), 0.0 - 0.933 * p + 0.359 * y + 0.615), min(standLine(p, y, 0.860, 0.330, 0.810, 0.390), standLine(p, y, 0.810, 0.390, 0.850, 0.430)) - 0.020))));
            t = min(t, min(standLine(p, y, -0.120, 0.750, 0.300, 0.680), min(standLine(p, y, -0.120, 0.730, 0.320, 0.640), standLine(p, y, -0.120, 0.765, 0.260, 0.750))) - 0.014);
            d = min(min(q, v), t);
            lamp = 1.4 * (0.013 >= min(standLine(p, y, -0.110, 0.750, 0.290, 0.680), min(standLine(p, y, -0.110, 0.730, 0.310, 0.640), standLine(p, y, -0.110, 0.765, 0.250, 0.750))) ? 1.0 : 0.0) + 1.5 * (0.0 >= min(standOval(p - 0.400, y - 0.690, 0.020, 0.038), min(standOval(p - 0.500, y - 0.690, 0.020, 0.038), standOval(p - 0.600, y - 0.690, 0.020, 0.038))) ? 1.0 : 0.0) + 1.4 * (0.017 >= standLine(p, y, -0.330, 0.830, -0.330, 0.830) ? 1.0 : 0.0) + 1.2 * (0.010 >= standLine(p, y, -0.170, 0.775, -0.170, 0.775) ? 1.0 : 0.0) + 1.1 * (0.008 >= min(abs(standOval(p + 0.500, y - 0.220, 0.120, 0.080)), min(abs(standOval(p + 0.500, y - 0.320, 0.120, 0.080)), abs(standOval(p + 0.500, y - 0.420, 0.110, 0.070)))) ? 1.0 : 0.0) * (p >= -0.520 ? 1.0 : 0.0) + 1.2 * (0.200 >= abs(p - 0.500) ? 1.0 : 0.0) * (0.009 >= abs(y - 0.340 - 0.016 * sin(40.0 * p)) ? 1.0 : 0.0) + 1.2 * (0.125 >= abs(p - 0.500) ? 1.0 : 0.0) * (0.008 >= abs(y - 0.490 - 0.014 * sin(50.0 * p)) ? 1.0 : 0.0) + 1.4 * (0.009 >= min(standLine(p, y, 0.862, 0.430, 0.862, 0.430), standLine(p, y, 0.896, 0.430, 0.896, 0.430)) ? 1.0 : 0.0) + 1.2 * (0.0 >= standOval(p - 0.876, y - 0.396, 0.013, 0.015) ? 1.0 : 0.0) + 1.1 * (0.018 >= standLine(p, y, 0.890, 0.600, 0.890, 0.600) ? 1.0 : 0.0);
        }
        return float3(d, lamp, 0.0);
    }

    float3 standPart19(float kind, float x, float y, float a, float b)
    {
        float s = abs(x);
        float d = 9.0;
        float lamp = 0.0;
        if (kind < 302.5)
        {
            // A van with ices, and the penguins, who have been here for some time
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p + 0.480) - 0.420, abs(y - 0.400) - 0.280), min(max(abs(p + 0.480) - 0.440, abs(y - 0.700) - 0.030), min(min(standLine(p, y, -0.740, 0.090, -0.740, 0.090), standLine(p, y, -0.240, 0.090, -0.240, 0.090)) - 0.090, min(max(max(0.0 - 1.000 * p + 0.000 * y - 0.060, 0.000 * p - 1.000 * y + 0.120), 0.964 * p + 0.268 * y - 0.071), max(abs(p + 0.480) - 0.430, abs(y - 0.140) - 0.024)))));
            float v = min(max(max(0.000 * p + 1.000 * y - 0.880, 0.894 * p - 0.447 * y + 0.742), 0.0 - 0.894 * p - 0.447 * y - 0.116), min(standLine(p, y, -0.480, 0.930, -0.480, 0.930) - 0.090, standLine(p, y, -0.480, 1.030, -0.480, 1.030) - 0.056));
            v = min(v, min(max(abs(p + 0.560) - 0.250, abs(y - 0.600) - 0.018), standOval(p + 0.560, y - 0.340, 0.260, 0.014)));
            float t = min(min(standOval(p - 0.180, y - 0.190, 0.080, 0.180), standLine(p, y, 0.170, 0.390, 0.170, 0.390) - 0.058), min(min(standOval(p - 0.400, y - 0.180, 0.076, 0.170), standLine(p, y, 0.390, 0.370, 0.390, 0.370) - 0.056), min(min(standOval(p - 0.620, y - 0.190, 0.080, 0.180), standLine(p, y, 0.610, 0.390, 0.610, 0.390) - 0.058), min(standOval(p - 0.860, y - 0.110, 0.052, 0.100), standLine(p, y, 0.856, 0.230, 0.856, 0.230) - 0.042))));
            t = min(t, min(min(max(max(1.000 * p + 0.000 * y - 0.126, 0.0 - 0.259 * p - 0.966 * y + 0.390), 0.0 - 0.408 * p + 0.913 * y - 0.323), max(max(1.000 * p + 0.000 * y - 0.346, 0.0 - 0.259 * p - 0.966 * y + 0.428), 0.0 - 0.408 * p + 0.913 * y - 0.215)), min(max(max(1.000 * p + 0.000 * y - 0.566, 0.0 - 0.259 * p - 0.966 * y + 0.504), 0.0 - 0.408 * p + 0.913 * y - 0.144), max(max(1.000 * p + 0.000 * y - 0.824, 0.0 - 0.287 * p - 0.958 * y + 0.444), 0.0 - 0.410 * p + 0.912 * y + 0.114))));
            t = min(t, min(min(standLine(p, y, 0.130, 0.260, 0.050, 0.360), standLine(p, y, 0.460, 0.240, 0.500, 0.150)) - 0.022, min(standLine(p, y, 0.680, 0.280, 0.780, 0.180) - 0.022, min(min(standOval(p - 0.160, y - 0.016, 0.070, 0.018), standOval(p - 0.380, y - 0.016, 0.070, 0.018)), min(standOval(p - 0.600, y - 0.016, 0.070, 0.018), standOval(p - 0.850, y - 0.014, 0.046, 0.016))))));
            d = min(min(q, v), t);
            lamp = 1.3 * (0.0 >= max(abs(p + 0.560) - 0.220, abs(y - 0.460) - 0.090) ? 1.0 : 0.0) * (min(standOval(p + 0.560, y - 0.480, 0.050, 0.056), standOval(p + 0.560, y - 0.370, 0.090, 0.060)) >= 0.0 ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p + 0.160) - 0.070, abs(y - 0.480) - 0.100) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p + 0.480) - 0.400, abs(y - 0.210) - 0.018) ? 1.0 : 0.0) * (sin(40.0 * p) >= 0.0 ? 1.0 : 0.0) + 1.2 * (0.036 >= min(standLine(p, y, -0.740, 0.090, -0.740, 0.090), standLine(p, y, -0.240, 0.090, -0.240, 0.090)) ? 1.0 : 0.0) + 1.3 * (0.030 >= standLine(p, y, -0.480, 1.030, -0.480, 1.030) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(max(0.000 * p + 1.000 * y - 0.870, 0.894 * p - 0.447 * y + 0.756), 0.0 - 0.894 * p - 0.447 * y - 0.103) ? 1.0 : 0.0) * (max(abs(sin(40.0 * p + 40.0 * y)), abs(sin(40.0 * p - 40.0 * y))) >= 0.850 ? 1.0 : 0.0) + 1.1 * (0.0 >= min(standOval(p - 0.160, y - 0.170, 0.046, 0.130), min(standOval(p - 0.380, y - 0.160, 0.044, 0.120), min(standOval(p - 0.600, y - 0.170, 0.046, 0.130), standOval(p - 0.846, y - 0.100, 0.030, 0.070)))) ? 1.0 : 0.0) + 1.4 * (0.011 >= min(standLine(p, y, 0.150, 0.402, 0.150, 0.402), min(standLine(p, y, 0.370, 0.382, 0.370, 0.382), min(standLine(p, y, 0.590, 0.402, 0.590, 0.402), standLine(p, y, 0.840, 0.240, 0.840, 0.240)))) ? 1.0 : 0.0);
        }
        else if (kind < 303.5)
        {
            // A giraffe going under the bar, and the two who are holding it
            float p = b < 0.5 ? x : -x;
            float q = min(min(max(abs(p + 0.300) - 0.018, abs(y - 0.400) - 0.400), max(abs(p - 0.360) - 0.018, abs(y - 0.400) - 0.400)), min(standLine(p, y, -0.360, 0.560, 0.420, 0.560) - 0.016, min(max(abs(p + 0.300) - 0.070, abs(y - 0.014) - 0.014), max(abs(p - 0.360) - 0.070, abs(y - 0.014) - 0.014))));
            float v = min(standOval(p + 0.020, y - 0.330, 0.230, 0.110), min(standLine(p, y, 0.140, 0.360, 0.420, 0.380) - 0.066, min(standLine(p, y, 0.420, 0.380, 0.640, 0.300) - 0.054, min(standOval(p - 0.700, y - 0.280, 0.080, 0.054), standLine(p, y, 0.740, 0.260, 0.790, 0.230) - 0.036))));
            v = min(v, min(min(standLine(p, y, 0.680, 0.330, 0.650, 0.400), standLine(p, y, 0.710, 0.330, 0.700, 0.410)) - 0.011, min(min(standLine(p, y, -0.180, 0.290, -0.420, 0.300), standLine(p, y, -0.420, 0.300, -0.480, 0.030)), min(standLine(p, y, -0.140, 0.260, -0.360, 0.200), standLine(p, y, -0.360, 0.200, -0.400, 0.030))) - 0.030));
            v = min(v, min(min(standLine(p, y, 0.100, 0.280, 0.040, 0.140), standLine(p, y, 0.040, 0.140, 0.120, 0.030)), min(standLine(p, y, 0.160, 0.300, 0.200, 0.160), standLine(p, y, 0.200, 0.160, 0.260, 0.030))) - 0.028);
            float t = min(standOval(p + 0.620, y - 0.720, 0.062, 0.072), min(max(max(0.0 - 0.944 * p + 0.330 * y - 0.803, 0.000 * p - 1.000 * y + 0.260), 0.958 * p + 0.287 * y + 0.404), min(min(standLine(p, y, -0.660, 0.260, -0.660, 0.030), standLine(p, y, -0.590, 0.260, -0.590, 0.030)) - 0.030, min(standLine(p, y, -0.600, 0.600, -0.380, 0.560) - 0.026, max(abs(p + 0.620) - 0.110, abs(y - 0.785) - 0.012)))));
            t = min(t, min(standOval(p - 0.560, y - 0.780, 0.062, 0.072), min(standLine(p, y, 0.570, 0.680, 0.580, 0.500) - 0.070, min(standLine(p, y, 0.550, 0.650, 0.420, 0.560) - 0.026, max(abs(p - 0.880) - 0.080, abs(y - 0.260) - 0.040)))));
            t = min(t, min(min(standLine(p, y, 0.560, 0.460, 0.550, 0.030), standLine(p, y, 0.610, 0.460, 0.620, 0.030)) - 0.030, min(max(abs(p - 0.880) - 0.070, abs(y - 0.110) - 0.110), min(standOval(p - 0.880, y - 0.420, 0.044, 0.050), standLine(p, y, -0.880, 0.080, -0.880, 0.080) - 0.080))));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.009 >= standLine(p, y, -0.350, 0.560, 0.410, 0.560) ? 1.0 : 0.0) * (sin(40.0 * p) >= 0.0 ? 1.0 : 0.0) + 1.4 * (0.012 >= standLine(p, y, 0.705, 0.296, 0.705, 0.296) ? 1.0 : 0.0) + 1.1 * (0.0 >= min(min(standOval(p + 0.120, y - 0.340, 0.034, 0.030), standOval(p + 0.020, y - 0.360, 0.034, 0.030)), min(standOval(p - 0.080, y - 0.330, 0.034, 0.030), min(standOval(p + 0.050, y - 0.290, 0.030, 0.024), min(standOval(p - 0.220, y - 0.370, 0.030, 0.026), min(standOval(p - 0.330, y - 0.375, 0.026, 0.024), min(standOval(p - 0.440, y - 0.370, 0.024, 0.022), standOval(p - 0.540, y - 0.335, 0.022, 0.020))))))) ? 1.0 : 0.0) + 1.3 * (0.011 >= standLine(p, y, -0.590, 0.735, -0.590, 0.735) ? 1.0 : 0.0) + 1.3 * (0.011 >= standLine(p, y, 0.526, 0.795, 0.526, 0.795) ? 1.0 : 0.0) + 1.1 * (0.0 >= max(abs(p + 0.630) - 0.060, abs(y - 0.360) - 0.010) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p - 0.880) - 0.050, abs(y - 0.110) - 0.012) ? 1.0 : 0.0) + 1.1 * (0.0 >= max(abs(p - 0.580) - 0.050, abs(abs(y - 0.590) - 0.030) - 0.008) ? 1.0 : 0.0);
        }
        else if (kind < 304.5)
        {
            // A tortoise who has been going a little fast, and a policeman with his notebook out
            float p = b < 0.5 ? x : -x;
            float q = min(max(standOval(p - 0.300, y - 0.240, 0.480, 0.480), 0.220 - y), max(abs(p - 0.300) - 0.500, abs(y - 0.215) - 0.030));
            float v = min(standLine(p, y, -0.140, 0.250, -0.280, 0.420) - 0.066, standOval(p + 0.330, y - 0.490, 0.120, 0.094));
            v = min(v, min(min(standLine(p, y, -0.020, 0.190, -0.060, 0.050), standLine(p, y, 0.620, 0.190, 0.660, 0.050)) - 0.070, max(max(0.0 - 1.000 * p + 0.000 * y + 0.780, 0.0 - 0.124 * p - 0.992 * y + 0.265), 0.530 * p + 0.848 * y - 0.625)));
            v = min(v, min(max(abs(p + 0.330) - 0.130, abs(y - 0.574) - 0.014), max(standOval(p + 0.310, y - 0.570, 0.094, 0.090), 0.570 - y)));
            float t = min(standOval(p + 0.760, y - 0.830, 0.062, 0.074), min(max(standOval(p + 0.760, y - 0.880, 0.074, 0.130), 0.880 - y), max(abs(p + 0.750) - 0.100, abs(y - 0.884) - 0.014)));
            t = min(t, min(max(abs(p + 0.760) - 0.110 + 0.050 * (y - 0.400), abs(y - 0.560) - 0.200), min(standLine(p, y, -0.820, 0.380, -0.830, 0.030), standLine(p, y, -0.710, 0.380, -0.690, 0.030)) - 0.044));
            t = min(t, min(min(standLine(p, y, -0.670, 0.720, -0.560, 0.600), standLine(p, y, -0.560, 0.600, -0.500, 0.720)) - 0.030, max(abs(p + 0.480) - 0.070, abs(y - 0.760) - 0.050)));
            d = min(min(q, v), t);
            lamp = 1.2 * (0.007 >= abs(standOval(p - 0.300, y - 0.240, 0.360, 0.360)) ? 1.0 : 0.0) * (y >= 0.250 ? 1.0 : 0.0) + 1.1 * (0.008 >= min(min(standLine(p, y, 0.300, 0.600, 0.300, 0.710), standLine(p, y, 0.080, 0.500, 0.000, 0.590)), min(standLine(p, y, 0.520, 0.500, 0.600, 0.590), min(standLine(p, y, 0.200, 0.590, 0.200, 0.260), standLine(p, y, 0.400, 0.590, 0.400, 0.260)))) ? 1.0 : 0.0) * (y >= 0.250 ? 1.0 : 0.0) + 1.3 * (0.014 >= standLine(p, y, -0.365, 0.510, -0.365, 0.510) ? 1.0 : 0.0) + 1.0 * (0.007 >= standLine(p, y, -0.430, 0.450, -0.340, 0.446) ? 1.0 : 0.0) + 1.3 * (0.0 >= max(abs(p - 0.300) - 0.110, abs(y - 0.420) - 0.060) ? 1.0 : 0.0) + 1.3 * (0.013 >= min(min(standLine(p, y, -0.760, 0.690, -0.760, 0.690), standLine(p, y, -0.760, 0.600, -0.760, 0.600)), min(standLine(p, y, -0.760, 0.510, -0.760, 0.510), standLine(p, y, -0.755, 0.950, -0.755, 0.950))) ? 1.0 : 0.0) + 1.2 * (0.007 >= min(standLine(p, y, -0.520, 0.780, -0.440, 0.780), standLine(p, y, -0.520, 0.750, -0.460, 0.750)) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p + 0.760) - 0.110, abs(y - 0.450) - 0.012) ? 1.0 : 0.0);
        }
        else if (kind < 305.5)
        {
            // A wolf, quite out of breath, and a house that turns out to be brick
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p - 0.540) - 0.340, abs(y - 0.250) - 0.250), min(max(max(0.000 * p - 1.000 * y + 0.480, 0.651 * p + 0.759 * y - 0.989), 0.0 - 0.651 * p + 0.759 * y - 0.286), max(abs(p - 0.760) - 0.050, abs(y - 0.740) - 0.150)));
            float v = min(standOval(p + 0.560, y - 0.400, 0.150, 0.230), min(standOval(p + 0.480, y - 0.720, 0.130, 0.110), standLine(p, y, -0.420, 0.700, -0.220, 0.690) - 0.052));
            v = min(v, min(min(max(max(0.414 * p - 0.910 * y + 0.953, 0.707 * p + 0.707 * y - 0.226), 0.0 - 0.988 * p - 0.156 * y - 0.482), max(max(0.000 * p - 1.000 * y + 0.800, 0.884 * p + 0.468 * y - 0.012), 0.0 - 0.985 * p + 0.174 * y - 0.661)), min(standLine(p, y, -0.520, 0.600, -0.540, 0.540) - 0.090, min(standLine(p, y, -0.700, 0.300, -0.860, 0.200), standLine(p, y, -0.860, 0.200, -0.940, 0.360)) - 0.052)));
            v = min(v, min(min(standLine(p, y, -0.620, 0.260, -0.560, 0.140), standLine(p, y, -0.560, 0.140, -0.640, 0.030)), min(standLine(p, y, -0.500, 0.260, -0.420, 0.140), standLine(p, y, -0.420, 0.140, -0.460, 0.030))) - 0.050);
            v = min(v, min(min(standLine(p, y, -0.460, 0.520, -0.340, 0.370), standLine(p, y, -0.340, 0.370, -0.410, 0.220)) - 0.036, min(standLine(p, y, -0.640, 0.036, -0.540, 0.036), standLine(p, y, -0.460, 0.036, -0.360, 0.036)) - 0.034));
            d = min(q, v);
            lamp = 1.4 * (0.0 >= max(abs(p - 0.400) - 0.080, abs(y - 0.310) - 0.080) ? 1.0 : 0.0) * (min(abs(p - 0.400), abs(y - 0.310)) >= 0.014 ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p - 0.680) - 0.080, abs(y - 0.180) - 0.180) ? 1.0 : 0.0) * (standLine(p, y, 0.730, 0.180, 0.730, 0.180) >= 0.012 ? 1.0 : 0.0) + 1.0 * (0.006 >= min(min(standLine(p, y, 0.240, 0.440, 0.560, 0.440), standLine(p, y, 0.240, 0.160, 0.520, 0.160)), min(standLine(p, y, 0.240, 0.080, 0.520, 0.080), standLine(p, y, 0.800, 0.300, 0.860, 0.300))) ? 1.0 : 0.0) + 0.9 * (0.006 >= min(min(standLine(p, y, 0.340, 0.160, 0.340, 0.080), standLine(p, y, 0.460, 0.160, 0.460, 0.080)), min(standLine(p, y, 0.280, 0.080, 0.280, 0.010), standLine(p, y, 0.400, 0.080, 0.400, 0.010))) ? 1.0 : 0.0) + 1.3 * (0.0 >= standOval(p - 0.540, y - 0.620, 0.050, 0.050) ? 1.0 : 0.0) + 1.3 * (0.014 >= standLine(p, y, -0.440, 0.750, -0.440, 0.750) ? 1.0 : 0.0) + 1.1 * (0.010 >= min(standLine(p, y, -0.140, 0.690, 0.060, 0.680), min(standLine(p, y, -0.140, 0.730, 0.000, 0.770), standLine(p, y, -0.140, 0.650, 0.000, 0.600))) ? 1.0 : 0.0) + 1.0 * (0.007 >= standLine(p, y, -0.340, 0.670, -0.220, 0.662) ? 1.0 : 0.0);
        }
        else if (kind < 306.5)
        {
            // A kangaroo with the gloves on, and somebody who had been told that it was a wallaby
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p - 0.480, y - 0.380, 0.180, 0.260), min(standLine(p, y, 0.440, 0.560, 0.360, 0.760) - 0.084, standOval(p - 0.310, y - 0.830, 0.110, 0.074)));
            q = min(q, min(min(standLine(p, y, 0.380, 0.880, 0.420, 1.000), standLine(p, y, 0.330, 0.890, 0.330, 1.010)) - 0.026, min(standLine(p, y, 0.600, 0.260, 0.800, 0.080), standLine(p, y, 0.800, 0.080, 1.000, 0.040)) - 0.060));
            q = min(q, min(standLine(p, y, 0.500, 0.220, 0.400, 0.100) - 0.080, min(standLine(p, y, 0.420, 0.060, 0.220, 0.040) - 0.040, min(standLine(p, y, 0.400, 0.600, 0.220, 0.540), standLine(p, y, 0.220, 0.540, 0.140, 0.660)) - 0.038)));
            q = min(q, min(standLine(p, y, 0.120, 0.700, 0.120, 0.700) - 0.080, min(standLine(p, y, 0.460, 0.560, 0.260, 0.420) - 0.036, standLine(p, y, 0.210, 0.400, 0.210, 0.400) - 0.074)));
            float v = min(standOval(p + 0.500, y - 0.770, 0.066, 0.080), min(standLine(p, y, -0.540, 0.600, -0.580, 0.400) - 0.100, min(min(standLine(p, y, -0.560, 0.360, -0.440, 0.200), standLine(p, y, -0.440, 0.200, -0.500, 0.030)), min(standLine(p, y, -0.620, 0.340, -0.720, 0.200), standLine(p, y, -0.720, 0.200, -0.860, 0.060))) - 0.044));
            v = min(v, min(min(standLine(p, y, -0.500, 0.620, -0.340, 0.580), standLine(p, y, -0.340, 0.580, -0.300, 0.720)) - 0.032, min(standLine(p, y, -0.290, 0.760, -0.290, 0.760) - 0.066, min(standLine(p, y, -0.580, 0.600, -0.700, 0.500) - 0.032, standLine(p, y, -0.700, 0.470, -0.700, 0.470) - 0.066))));
            float t = min(min(abs(p + 0.960), abs(p - 0.960)) - 0.022, min(abs(y - 0.250), abs(y - 0.480)) - 0.008);
            t = max(t, y - 0.560);
            d = min(min(q, v), t);
            lamp = 1.3 * (0.013 >= standLine(p, y, 0.280, 0.845, 0.280, 0.845) ? 1.0 : 0.0) + 1.2 * (0.008 >= abs(standOval(p - 0.400, y - 0.330, 0.080, 0.090)) ? 1.0 : 0.0) * (0.360 >= y ? 1.0 : 0.0) + 1.3 * (0.0 >= standOval(p - 0.400, y - 0.420, 0.042, 0.044) ? 1.0 : 0.0) + 1.2 * (0.009 >= min(min(standLine(p, y, 0.150, 0.640, 0.190, 0.660), standLine(p, y, 0.250, 0.440, 0.270, 0.390)), min(standLine(p, y, -0.340, 0.712, -0.270, 0.700), standLine(p, y, -0.660, 0.520, -0.720, 0.530))) ? 1.0 : 0.0) + 1.1 * (0.0 >= max(abs(p + 0.580) - 0.120, abs(y - 0.410) - 0.020) ? 1.0 : 0.0) + 1.3 * (0.010 >= standLine(p, y, -0.470, 0.780, -0.470, 0.780) ? 1.0 : 0.0) + 1.0 * (0.010 >= min(standLine(p, y, -0.060, 0.900, -0.020, 0.980), min(standLine(p, y, -0.120, 0.900, -0.180, 0.970), standLine(p, y, -0.100, 0.880, -0.090, 1.000))) ? 1.0 : 0.0) + 1.0 * (0.024 >= min(standLine(p, y, -0.960, 0.560, -0.960, 0.560), standLine(p, y, 0.960, 0.560, 0.960, 0.560)) ? 1.0 : 0.0);
        }
        else if (kind < 307.5)
        {
            // A squirrel at the bank, paying in
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p - 0.420) - 0.500, abs(y - 0.180) - 0.180), max(abs(p - 0.420) - 0.540, abs(y - 0.385) - 0.026));
            q = min(q, min(max(min(abs(p - 0.060), abs(p - 0.780)) - 0.022, abs(y - 0.660) - 0.260), max(abs(p - 0.420) - 0.420, abs(y - 0.930) - 0.040)));
            float t = min(standOval(p - 0.420, y - 0.700, 0.066, 0.080), min(max(abs(p - 0.420) - 0.130 + 0.200 * (y - 0.400), abs(y - 0.490) - 0.100), max(abs(p - 0.420) - 0.090, abs(y - 0.756) - 0.012)));
            t = min(t, min(standLine(p, y, 0.320, 0.560, 0.200, 0.440), standLine(p, y, 0.520, 0.560, 0.620, 0.440)) - 0.030);
            float v = min(standOval(p + 0.420, y - 0.300, 0.140, 0.200), min(standOval(p + 0.320, y - 0.560, 0.120, 0.096), min(standLine(p, y, -0.240, 0.550, -0.200, 0.540) - 0.040, min(max(max(0.351 * p - 0.936 * y + 0.728, 0.878 * p + 0.479 * y - 0.013), 0.0 - 0.990 * p + 0.141 * y - 0.503), max(max(0.000 * p - 1.000 * y + 0.640, 0.970 * p + 0.243 * y + 0.116), 0.0 - 0.949 * p + 0.316 * y - 0.534)))));
            v = min(v, min(min(standLine(p, y, -0.520, 0.140, -0.780, 0.220), standLine(p, y, -0.780, 0.220, -0.800, 0.560)), standLine(p, y, -0.800, 0.560, -0.660, 0.740)) - 0.110);
            v = min(v, min(standLine(p, y, -0.500, 0.060, -0.300, 0.050) - 0.050, min(standLine(p, y, -0.360, 0.400, -0.180, 0.440) - 0.032, min(standOval(p + 0.080, y - 0.480, 0.052, 0.062), max(standOval(p + 0.080, y - 0.520, 0.066, 0.044), 0.510 - y)))));
            v = min(v, max(abs(p + 0.420) - 0.060, abs(y - 0.040) - 0.0));
            d = min(min(q, v), t);
            lamp = 1.3 * (0.015 >= standLine(p, y, -0.290, 0.580, -0.290, 0.580) ? 1.0 : 0.0) + 1.1 * (0.009 >= abs(standOval(p + 0.700, y - 0.640, 0.080, 0.070)) ? 1.0 : 0.0) + 1.0 * (0.008 >= standLine(p, y, -0.790, 0.250, -0.810, 0.500) ? 1.0 : 0.0) + 1.0 * (0.007 >= standLine(p, y, -0.132, 0.516, -0.028, 0.516) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p - 0.420) - 0.200, abs(y - 0.930) - 0.018) ? 1.0 : 0.0) * (abs(abs(p - 0.420) - 0.100) >= 0.012 ? 1.0 : 0.0) + 1.1 * (0.0 >= max(abs(p - 0.420) - 0.330, abs(y - 0.180) - 0.120) ? 1.0 : 0.0) * (max(abs(p - 0.420), y * 1.0 + 0.030) >= 0.310 ? 1.0 : 0.0) + 1.2 * (0.010 >= min(standLine(p, y, 0.395, 0.710, 0.395, 0.710), standLine(p, y, 0.445, 0.710, 0.445, 0.710)) ? 1.0 : 0.0) + 1.1 * (0.010 >= min(standLine(p, y, 0.420, 0.560, 0.420, 0.560), min(standLine(p, y, 0.420, 0.500, 0.420, 0.500), standLine(p, y, 0.420, 0.440, 0.420, 0.440))) ? 1.0 : 0.0) + 1.3 * (0.0 >= max(abs(p - 0.420) - 0.090, abs(y - 0.180) - 0.050) ? 1.0 : 0.0) + 1.1 * (0.0 >= min(standOval(p - 0.840, y - 0.440, 0.040, 0.012), min(standOval(p - 0.840, y - 0.470, 0.040, 0.012), standOval(p - 0.840, y - 0.500, 0.040, 0.012))) ? 1.0 : 0.0);
        }
        else if (kind < 308.5)
        {
            // A vulture with a napkin on, and somebody who is only having a rest
            float p = b < 0.5 ? x : -x;
            float q = min(min(standLine(p, y, 0.560, 0.000, 0.600, 0.360), standLine(p, y, 0.600, 0.360, 0.780, 0.560)) - 0.034, min(min(standLine(p, y, 0.600, 0.360, 0.420, 0.420), standLine(p, y, 0.420, 0.420, 0.180, 0.430)), standLine(p, y, 0.780, 0.560, 0.820, 0.720)) - 0.026);
            q = min(q, standLine(p, y, 0.600, 0.360, 0.560, 0.480) - 0.018);
            float v = min(standOval(p - 0.330, y - 0.660, 0.170, 0.200), min(standOval(p - 0.360, y - 0.760, 0.200, 0.110), min(standLine(p, y, 0.420, 0.560, 0.520, 0.440) - 0.060, standLine(p, y, 0.260, 0.800, 0.120, 0.790) - 0.040)));
            v = min(v, min(standOval(p - 0.060, y - 0.800, 0.080, 0.066), min(max(max(0.990 * p - 0.141 * y + 0.119, 0.287 * p - 0.958 * y + 0.740), 0.0 - 0.673 * p + 0.740 * y - 0.622), min(standLine(p, y, 0.280, 0.480, 0.270, 0.440), standLine(p, y, 0.370, 0.480, 0.370, 0.440)) - 0.024)));
            v = min(v, min(min(standLine(p, y, 0.200, 0.620, 0.060, 0.580), standLine(p, y, 0.060, 0.580, 0.040, 0.660)) - 0.026, min(standLine(p, y, 0.040, 0.560, 0.020, 0.780) - 0.013, max(max(abs(p - 0.020) - 0.034, abs(y - 0.810) - 0.040), -max(abs(p - 0.020) - 0.010, 0.800 - y)))));
            float t = min(standOval(p + 0.820, y - 0.170, 0.076, 0.070), min(standLine(p, y, -0.660, 0.130, -0.420, 0.120) - 0.090, min(min(standLine(p, y, -0.360, 0.110, -0.180, 0.300), standLine(p, y, -0.180, 0.300, -0.060, 0.050)), standLine(p, y, -0.360, 0.090, 0.060, 0.070)) - 0.046));
            t = min(t, min(max(abs(p + 0.780) - 0.130, abs(y - 0.244) - 0.012), max(standOval(p + 0.780, y - 0.244, 0.080, 0.110), 0.244 - y)));
            t = min(t, min(standLine(p, y, 0.060, 0.080, 0.080, 0.160) - 0.034, max(abs(y - 0.012) - 0.022, abs(p) - 0.980)));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.013 >= standLine(p, y, 0.040, 0.815, 0.040, 0.815) ? 1.0 : 0.0) + 1.3 * (0.0 >= max(max(0.164 * p + 0.986 * y - 0.773, 0.894 * p - 0.447 * y + 0.098), 0.0 - 0.989 * p - 0.148 * y + 0.251) ? 1.0 : 0.0) + 1.0 * (0.007 >= min(standLine(p, y, 0.300, 0.780, 0.460, 0.600), min(standLine(p, y, 0.360, 0.800, 0.500, 0.640), standLine(p, y, 0.260, 0.740, 0.420, 0.560))) ? 1.0 : 0.0) * (p >= 0.250 ? 1.0 : 0.0) + 1.1 * (0.009 >= min(standLine(p, y, -0.900, 0.170, -0.840, 0.170), standLine(p, y, -0.560, 0.170, -0.500, 0.060)) ? 1.0 : 0.0) + 1.0 * (0.010 >= min(standLine(p, y, -0.700, 0.420, -0.620, 0.420), min(standLine(p, y, -0.620, 0.420, -0.700, 0.340), standLine(p, y, -0.700, 0.340, -0.620, 0.340))) ? 1.0 : 0.0) + 1.0 * (0.010 >= min(standLine(p, y, -0.560, 0.600, -0.460, 0.600), min(standLine(p, y, -0.460, 0.600, -0.560, 0.500), standLine(p, y, -0.560, 0.500, -0.460, 0.500))) ? 1.0 : 0.0);
        }
        else if (kind < 309.5)
        {
            // A spider on the rug, and two people up on the one chair
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p - 0.480) - 0.200, abs(y - 0.330) - 0.028), min(min(abs(p - 0.310), abs(p - 0.650)) - 0.026, 9.0));
            q = max(q, y - 0.360);
            q = min(q, min(max(abs(p - 0.650) - 0.026, abs(y - 0.460) - 0.160), max(abs(p - 0.310) - 0.340, abs(y - 0.170) - 0.0)));
            float v = min(standOval(p - 0.400, y - 0.890, 0.054, 0.066), min(max(max(0.0 - 0.954 * p + 0.301 * y + 0.116, 0.000 * p - 1.000 * y + 0.470), 0.961 * p + 0.278 * y - 0.611), min(standLine(p, y, 0.360, 0.480, 0.360, 0.380), standLine(p, y, 0.430, 0.480, 0.430, 0.380)) - 0.026));
            v = min(v, min(min(standLine(p, y, 0.380, 0.780, 0.240, 0.820), standLine(p, y, 0.240, 0.820, 0.180, 0.960)) - 0.024, min(standLine(p, y, 0.330, 0.600, 0.300, 0.560) - 0.030, max(abs(p - 0.400) - 0.046, abs(y - 0.950) - 0.020))));
            float t = min(standOval(p - 0.570, y - 0.920, 0.056, 0.066), min(standLine(p, y, 0.570, 0.780, 0.570, 0.600) - 0.074, min(standLine(p, y, 0.540, 0.580, 0.530, 0.380), standLine(p, y, 0.600, 0.580, 0.600, 0.380)) - 0.032));
            t = min(t, min(min(standLine(p, y, 0.620, 0.800, 0.780, 0.840), standLine(p, y, 0.780, 0.840, 0.800, 1.000)) - 0.026, min(standLine(p, y, 0.800, 0.960, 0.940, 0.780) - 0.016, max(abs(p - 0.945) - 0.040, abs(y - 0.750) - 0.060))));
            b = abs(p + 0.460);
            s = min(standOval(b, y - 0.220, 0.150, 0.120), standOval(b, y - 0.350, 0.086, 0.070));
            s = min(s, min(min(standLine(b, y, 0.080, 0.260, 0.260, 0.500), standLine(b, y, 0.260, 0.500, 0.380, 0.020)), min(standLine(b, y, 0.080, 0.230, 0.240, 0.340), standLine(b, y, 0.240, 0.340, 0.300, 0.020))) - 0.018);
            s = min(s, min(min(standLine(b, y, 0.080, 0.300, 0.200, 0.640), standLine(b, y, 0.200, 0.640, 0.480, 0.060)), min(standLine(b, y, 0.080, 0.190, 0.180, 0.220), standLine(b, y, 0.180, 0.220, 0.200, 0.020))) - 0.018);
            d = min(min(min(q, v), min(t, s)), max(abs(p + 0.460) - 0.520, abs(y - 0.012) - 0.020));
            lamp = 1.4 * (0.013 >= min(standLine(b, y, 0.032, 0.370, 0.032, 0.370), standLine(b, y, 0.066, 0.350, 0.066, 0.350)) ? 1.0 : 0.0) + 1.1 * (0.008 >= abs(standOval(b, y - 0.200, 0.070, 0.060)) ? 1.0 : 0.0) + 1.0 * (0.007 >= standLine(b, y, 0.000, 0.312, 0.030, 0.318) ? 1.0 : 0.0) + 1.2 * (0.009 >= min(standLine(p, y, 0.380, 0.900, 0.380, 0.900), standLine(p, y, 0.420, 0.900, 0.420, 0.900)) ? 1.0 : 0.0) + 1.2 * (0.0 >= min(standOval(p - 0.400, y - 0.862, 0.014, 0.018), standOval(p - 0.570, y - 0.890, 0.014, 0.020)) ? 1.0 : 0.0) + 1.2 * (0.009 >= min(standLine(p, y, 0.550, 0.935, 0.550, 0.935), standLine(p, y, 0.590, 0.935, 0.590, 0.935)) ? 1.0 : 0.0) + 1.0 * (0.006 >= min(standLine(p, y, 0.320, 0.560, 0.470, 0.560), standLine(p, y, 0.300, 0.500, 0.480, 0.500)) ? 1.0 : 0.0) + 1.1 * (0.0 >= max(abs(abs(p + 0.460) - 0.420) - 0.030, abs(y - 0.012) - 0.010) ? 1.0 : 0.0);
        }
        else if (kind < 310.5)
        {
            // A camel with everything on, and somebody who has one more straw
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p - 0.360, y - 0.440, 0.330, 0.150), min(standOval(p - 0.360, y - 0.580, 0.120, 0.110), min(min(standLine(p, y, 0.080, 0.420, -0.080, 0.440), standLine(p, y, -0.080, 0.440, -0.140, 0.680)) - 0.060, standLine(p, y, -0.140, 0.710, -0.270, 0.680) - 0.052)));
            q = min(q, min(min(standLine(p, y, 0.140, 0.360, 0.120, 0.020), standLine(p, y, 0.240, 0.360, 0.260, 0.020)), min(standLine(p, y, 0.500, 0.360, 0.480, 0.020), standLine(p, y, 0.620, 0.360, 0.640, 0.020))) - 0.036);
            q = min(q, min(standLine(p, y, 0.680, 0.480, 0.760, 0.300) - 0.018, max(max(0.000 * p - 1.000 * y + 0.740, 0.992 * p + 0.124 * y - 0.022), 0.0 - 0.848 * p + 0.530 * y - 0.502)));
            float v = min(max(abs(p - 0.360) - 0.300, abs(y - 0.690) - 0.050), min(max(abs(p - 0.260) - 0.160, abs(y - 0.810) - 0.066), min(max(abs(p - 0.530) - 0.090, abs(y - 0.800) - 0.056), standLine(p, y, 0.120, 0.920, 0.560, 0.920) - 0.042)));
            v = min(v, min(min(standOval(p - 0.120, y - 0.500, 0.080, 0.110), standOval(p - 0.620, y - 0.500, 0.080, 0.110)), min(max(abs(p - 0.360) - 0.050, abs(y - 0.985) - 0.024), max(max(0.124 * p - 0.992 * y + 0.660, 0.919 * p + 0.394 * y - 0.998), 0.0 - 0.848 * p + 0.530 * y + 0.117))));
            float t = min(standOval(p + 0.700, y - 0.700, 0.066, 0.078), min(max(max(0.0 - 0.970 * p + 0.243 * y - 0.844, 0.000 * p - 1.000 * y + 0.040), 0.970 * p + 0.243 * y + 0.514), min(standOval(p + 0.700, y - 0.750, 0.096, 0.060), min(standLine(p, y, -0.780, 0.080, -0.780, 0.020), standLine(p, y, -0.630, 0.080, -0.630, 0.020)) - 0.030)));
            t = min(t, min(min(standLine(p, y, -0.680, 0.560, -0.520, 0.620), standLine(p, y, -0.520, 0.620, -0.420, 0.840)) - 0.028, min(standLine(p, y, -0.500, 0.860, -0.200, 0.920) - 0.009, standLine(p, y, -0.720, 0.540, -0.780, 0.360) - 0.026)));
            d = min(min(q, v), t);
            lamp = 1.3 * (0.012 >= standLine(p, y, -0.190, 0.720, -0.190, 0.720) ? 1.0 : 0.0) + 1.0 * (0.007 >= standLine(p, y, -0.310, 0.660, -0.230, 0.660) ? 1.0 : 0.0) + 1.1 * (0.008 >= min(standLine(p, y, 0.360, 0.640, 0.360, 0.740), min(standLine(p, y, 0.200, 0.740, 0.200, 0.880), standLine(p, y, 0.330, 0.740, 0.330, 0.880))) ? 1.0 : 0.0) + 1.0 * (0.007 >= min(standLine(p, y, 0.220, 0.880, 0.220, 0.960), standLine(p, y, 0.460, 0.880, 0.460, 0.960)) ? 1.0 : 0.0) + 1.2 * (0.0 >= min(max(abs(p - 0.120) - 0.040, abs(y - 0.520) - 0.010), max(abs(p - 0.620) - 0.040, abs(y - 0.520) - 0.010)) ? 1.0 : 0.0) + 1.0 * (0.007 >= min(standLine(p, y, 0.180, 0.460, 0.540, 0.460), standLine(p, y, 0.200, 0.420, 0.520, 0.420)) ? 1.0 : 0.0) + 1.2 * (0.009 >= min(standLine(p, y, -0.720, 0.710, -0.720, 0.710), standLine(p, y, -0.675, 0.710, -0.675, 0.710)) ? 1.0 : 0.0) + 1.0 * (0.009 >= standLine(p, y, -0.770, 0.380, -0.630, 0.380) ? 1.0 : 0.0) + 1.1 * (0.0 >= max(abs(p - 0.530) - 0.040, abs(y - 0.800) - 0.026) ? 1.0 : 0.0);
        }
        else if (kind < 311.5)
        {
            // A peacock at the glass, and the hen, who has been ready since six
            float p = b < 0.5 ? x : -x;
            float q = max(standOval(p - 0.300, y - 0.300, 0.620, 0.700), 0.240 - y);
            float v = min(standOval(p - 0.240, y - 0.300, 0.110, 0.170), min(min(standLine(p, y, 0.200, 0.420, 0.160, 0.620), standLine(p, y, 0.160, 0.620, 0.120, 0.680)) - 0.046, min(max(max(1.000 * p + 0.000 * y - 0.080, 0.0 - 0.110 * p - 0.994 * y + 0.665), 0.0 - 0.486 * p + 0.874 * y - 0.591), min(standLine(p, y, 0.210, 0.160, 0.200, 0.020), standLine(p, y, 0.280, 0.160, 0.290, 0.020)) - 0.016)));
            v = min(v, min(standLine(p, y, 0.120, 0.020, 0.340, 0.020) - 0.018, 9.0));
            float t = min(max(abs(p + 0.340) - 0.030, abs(y - 0.420) - 0.420), min(abs(standOval(p + 0.340, y - 0.560, 0.090, 0.340)) - 0.016, min(standLine(p, y, -0.340, 0.120, -0.460, 0.010), standLine(p, y, -0.340, 0.120, -0.220, 0.010)) - 0.022));
            s = min(standOval(p + 0.780, y - 0.240, 0.120, 0.090), min(standLine(p, y, -0.720, 0.280, -0.680, 0.400) - 0.036, min(standOval(p + 0.670, y - 0.430, 0.050, 0.046), min(max(max(0.0 - 1.000 * p + 0.000 * y - 0.630, 0.100 * p - 0.995 * y + 0.471), 0.447 * p + 0.894 * y - 0.112), max(max(0.832 * p + 0.555 * y + 0.588, 0.0 - 0.680 * p - 0.733 * y - 0.425), 0.573 * p + 0.819 * y + 0.292)))));
            s = min(s, min(min(standLine(p, y, -0.800, 0.160, -0.800, 0.020), standLine(p, y, -0.740, 0.160, -0.740, 0.020)) - 0.013, min(max(abs(p + 0.560) - 0.060, abs(y - 0.050) - 0.050), min(max(abs(p + 0.670) - 0.066, abs(y - 0.474) - 0.010), max(max(0.000 * p - 1.000 * y + 0.470, 0.832 * p + 0.555 * y + 0.272), 0.0 - 1.000 * p + 0.000 * y - 0.700)))));
            d = min(min(q, v), min(t, s));
            a = 7.0 * atan2(p - 0.300, y - 0.260);
            b = sqrt((p - 0.300) * (p - 0.300) + 0.740 * (y - 0.260) * (y - 0.260));
            lamp = 1.2 * (cos(a * 2.0) >= 0.560 ? 1.0 : 0.0) * (0.036 >= abs(b - 0.500) ? 1.0 : 0.0) * (y >= 0.300 ? 1.0 : 0.0) + 1.0 * (cos(a * 2.0) >= 0.600 ? 1.0 : 0.0) * (0.022 >= abs(b - 0.360) ? 1.0 : 0.0) * (y >= 0.300 ? 1.0 : 0.0) + 1.0 * (0.007 >= abs(v) ? 1.0 : 0.0) * (0.010 >= q ? 1.0 : 0.0) + 1.3 * (0.012 >= standLine(p, y, 0.115, 0.695, 0.115, 0.695) ? 1.0 : 0.0) + 1.1 * (0.006 >= min(standLine(p, y, 0.150, 0.720, 0.200, 0.800), min(standLine(p, y, 0.150, 0.720, 0.150, 0.810), standLine(p, y, 0.150, 0.720, 0.100, 0.790))) ? 1.0 : 0.0) + 1.1 * (0.007 >= min(standLine(p, y, -0.380, 0.700, -0.320, 0.800), standLine(p, y, -0.380, 0.600, -0.300, 0.740)) ? 1.0 : 0.0) + 1.2 * (0.009 >= standLine(p, y, -0.660, 0.440, -0.660, 0.440) ? 1.0 : 0.0) + 1.0 * (0.007 >= abs(standOval(p + 0.790, y - 0.250, 0.060, 0.040)) ? 1.0 : 0.0) + 1.1 * (0.012 >= standLine(p, y, -0.590, 0.100, -0.530, 0.100) ? 1.0 : 0.0);
        }
        else if (kind < 312.5)
        {
            // An owl with a blackboard, and three mice who are getting it all down
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p + 0.420) - 0.420, abs(y - 0.640) - 0.270), min(standLine(p, y, -0.720, 0.380, -0.820, 0.010), standLine(p, y, -0.120, 0.380, -0.020, 0.010)) - 0.024);
            float v = min(standOval(p - 0.260, y - 0.440, 0.150, 0.230), min(standOval(p - 0.260, y - 0.700, 0.150, 0.120), min(max(max(0.555 * p - 0.832 * y + 0.544, 0.588 * p + 0.809 * y - 0.776), 0.0 - 0.990 * p - 0.141 * y + 0.233), max(max(0.0 - 0.555 * p - 0.832 * y + 0.832, 0.0 - 0.588 * p + 0.809 * y - 0.471), 0.990 * p - 0.141 * y - 0.281))));
            v = min(v, min(min(standLine(p, y, 0.140, 0.500, 0.020, 0.560), standLine(p, y, 0.020, 0.560, -0.060, 0.680)) - 0.040, min(standLine(p, y, -0.060, 0.680, -0.180, 0.780) - 0.010, min(standLine(p, y, 0.380, 0.480, 0.420, 0.300) - 0.044, min(standLine(p, y, 0.210, 0.230, 0.200, 0.180), standLine(p, y, 0.310, 0.230, 0.320, 0.180)) - 0.022))));
            v = min(v, min(max(abs(p - 0.260) - 0.130, abs(y - 0.080) - 0.080), min(max(abs(p - 0.260) - 0.180, abs(y - 0.832) - 0.012), max(abs(p - 0.260) - 0.090, abs(y - 0.860) - 0.030))));
            float t = min(min(standOval(p - 0.560, y - 0.110, 0.060, 0.090), min(standOval(p - 0.560, y - 0.230, 0.050, 0.044), min(standLine(p, y, 0.520, 0.280, 0.520, 0.280), standLine(p, y, 0.600, 0.280, 0.600, 0.280)) - 0.032)), min(standOval(p - 0.740, y - 0.110, 0.060, 0.090), min(standOval(p - 0.740, y - 0.230, 0.050, 0.044), min(standLine(p, y, 0.700, 0.280, 0.700, 0.280), standLine(p, y, 0.780, 0.280, 0.780, 0.280)) - 0.032)));
            t = min(t, min(standOval(p - 0.920, y - 0.110, 0.060, 0.090), min(standOval(p - 0.920, y - 0.230, 0.050, 0.044), min(standLine(p, y, 0.880, 0.280, 0.880, 0.280), standLine(p, y, 0.960, 0.280, 0.960, 0.280)) - 0.032)));
            t = min(t, min(standLine(p, y, 0.500, 0.130, 0.470, 0.150), min(standLine(p, y, 0.680, 0.130, 0.650, 0.150), standLine(p, y, 0.860, 0.130, 0.830, 0.150))) - 0.024);
            d = min(min(q, v), t);
            lamp = 1.0 * (0.006 >= abs(max(abs(p + 0.420) - 0.390, abs(y - 0.640) - 0.240)) ? 1.0 : 0.0) + 1.3 * (0.009 >= min(min(abs(standOval(p + 0.660, y - 0.720, 0.060, 0.070)), standLine(p, y, -0.560, 0.720, -0.500, 0.720)), min(standLine(p, y, -0.530, 0.690, -0.530, 0.750), min(abs(standOval(p + 0.400, y - 0.720, 0.060, 0.070)), min(standLine(p, y, -0.310, 0.735, -0.250, 0.735), standLine(p, y, -0.310, 0.705, -0.250, 0.705))))) ? 1.0 : 0.0) + 1.2 * (0.007 >= min(standOval(p + 0.600, y - 0.500, 0.090, 0.034), min(max(max(0.0 - 0.447 * p + 0.894 * y - 0.680, 1.000 * p + 0.000 * y + 0.460), 0.0 - 0.447 * p - 0.894 * y + 0.215), abs(standOval(p + 0.280, y - 0.520, 0.080, 0.060)))) ? 1.0 : 0.0) + 1.3 * (0.040 >= abs(standLine(abs(p - 0.260), y, 0.064, 0.720, 0.064, 0.720)) ? 1.0 : 0.0) * (standLine(abs(p - 0.260), y, 0.064, 0.720, 0.064, 0.720) >= 0.018 ? 1.0 : 0.0) + 1.2 * (0.0 >= max(max(0.000 * p + 1.000 * y - 0.690, 0.894 * p - 0.447 * y + 0.054), 0.0 - 0.894 * p - 0.447 * y + 0.519) ? 1.0 : 0.0) + 1.0 * (sin(34.0 * p) >= 0.500 ? 1.0 : 0.0) * (0.012 >= abs(abs(y - 0.440) - 0.060) ? 1.0 : 0.0) * (0.090 >= abs(p - 0.260) ? 1.0 : 0.0) + 1.2 * (0.010 >= min(standLine(p, y, 0.545, 0.240, 0.545, 0.240), min(standLine(p, y, 0.725, 0.240, 0.725, 0.240), standLine(p, y, 0.905, 0.240, 0.905, 0.240))) ? 1.0 : 0.0);
        }
        else if (kind < 313.5)
        {
            // A lobster in charge of the pan, and the cook, who has got up on the table
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p - 0.560) - 0.340, abs(y - 0.300) - 0.026), min(min(abs(p - 0.280), abs(p - 0.840)) - 0.030, 9.0));
            q = max(q, y - 0.330);
            float v = min(standOval(p - 0.560, y - 0.830, 0.066, 0.074), min(standLine(p, y, 0.560, 0.700, 0.580, 0.540) - 0.090, min(standLine(p, y, 0.540, 0.500, 0.460, 0.350), standLine(p, y, 0.620, 0.500, 0.700, 0.350)) - 0.040));
            v = min(v, min(max(abs(p - 0.560) - 0.062, abs(y - 0.910) - 0.034), min(standOval(p - 0.560, y - 0.970, 0.096, 0.050), min(standLine(p, y, 0.500, 0.720, 0.360, 0.780), standLine(p, y, 0.360, 0.780, 0.340, 0.920)) - 0.030)));
            v = min(v, min(min(standLine(p, y, 0.640, 0.720, 0.780, 0.780), standLine(p, y, 0.780, 0.780, 0.800, 0.920)) - 0.030, min(standLine(p, y, 0.800, 0.880, 0.880, 1.000) - 0.012, standOval(p - 0.895, y - 1.010, 0.034, 0.026))));
            float t = min(standLine(p, y, -0.480, 0.600, -0.460, 0.260) - 0.100, min(standOval(p + 0.480, y - 0.690, 0.094, 0.100), min(min(standLine(p, y, -0.460, 0.220, -0.560, 0.090), standLine(p, y, -0.560, 0.090, -0.700, 0.060)) - 0.066, min(max(max(0.530 * p + 0.848 * y + 0.293, 0.0 - 0.943 * p - 0.333 * y - 0.732), 0.573 * p - 0.819 * y + 0.455), max(max(0.514 * p + 0.857 * y + 0.317, 0.0 - 0.625 * p + 0.781 * y - 0.586), 0.100 * p - 0.995 * y + 0.119)))));
            t = min(t, min(min(standLine(p, y, -0.420, 0.560, -0.260, 0.500), standLine(p, y, -0.260, 0.500, -0.160, 0.640)) - 0.034, min(max(standOval(p + 0.110, y - 0.720, 0.090, 0.110), -max(max(0.0 - 0.954 * p - 0.298 * y + 0.104, 0.000 * p + 1.000 * y - 0.860), 0.916 * p - 0.401 * y + 0.381)), min(standLine(p, y, -0.540, 0.560, -0.700, 0.520), standLine(p, y, -0.700, 0.520, -0.760, 0.680)) - 0.034)));
            t = min(t, min(max(standOval(p + 0.790, y - 0.780, 0.090, 0.120), -max(max(0.0 - 0.943 * p - 0.333 * y - 0.492, 0.000 * p + 1.000 * y - 0.930), 0.943 * p - 0.333 * y + 0.998)), min(min(standLine(p, y, -0.440, 0.780, -0.340, 0.960), standLine(p, y, -0.340, 0.960, -0.180, 1.000)), min(standLine(p, y, -0.520, 0.780, -0.600, 0.960), standLine(p, y, -0.600, 0.960, -0.700, 1.000))) - 0.008));
            t = min(t, min(min(standLine(p, y, -0.400, 0.420, -0.300, 0.360), standLine(p, y, -0.300, 0.360, -0.280, 0.260)), min(standLine(p, y, -0.400, 0.340, -0.320, 0.280), standLine(p, y, -0.320, 0.280, -0.310, 0.180))) - 0.016);
            s = min(max(abs(p + 0.080) - 0.150, abs(y - 0.120) - 0.110), min(max(abs(p + 0.080) - 0.180, abs(y - 0.236) - 0.014), min(standLine(p, y, 0.070, 0.190, 0.150, 0.190), standLine(p, y, -0.230, 0.190, -0.300, 0.190)) - 0.018));
            d = min(min(q, v), min(t, s));
            lamp = 1.3 * (0.016 >= min(standLine(p, y, -0.520, 0.730, -0.520, 0.730), standLine(p, y, -0.440, 0.730, -0.440, 0.730)) ? 1.0 : 0.0) + 1.1 * (0.008 >= min(min(standLine(p, y, -0.560, 0.540, -0.390, 0.550), standLine(p, y, -0.560, 0.450, -0.380, 0.460)), min(standLine(p, y, -0.550, 0.360, -0.370, 0.370), standLine(p, y, -0.540, 0.270, -0.370, 0.280))) ? 1.0 : 0.0) + 1.2 * (0.010 >= min(standLine(p, y, 0.535, 0.845, 0.535, 0.845), standLine(p, y, 0.585, 0.845, 0.585, 0.845)) ? 1.0 : 0.0) + 1.1 * (0.0 >= standOval(p - 0.560, y - 0.795, 0.018, 0.022) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(max(0.000 * p + 1.000 * y - 0.690, 0.968 * p - 0.252 * y - 0.445), 0.0 - 0.944 * p - 0.329 * y + 0.699) ? 1.0 : 0.0) + 1.0 * (0.009 >= min(standLine(p, y, -0.140, 0.290, -0.160, 0.400), min(standLine(p, y, -0.080, 0.290, -0.060, 0.420), standLine(p, y, -0.020, 0.290, -0.040, 0.390))) ? 1.0 : 0.0) + 1.1 * (0.0 >= max(abs(p + 0.080) - 0.120, abs(y - 0.040) - 0.016) ? 1.0 : 0.0) * (sin(40.0 * p) >= 0.0 ? 1.0 : 0.0);
        }
        else if (kind < 314.5)
        {
            // A hippopotamus at the top of the slide, and those who were going to be next
            float p = b < 0.5 ? x : -x;
            float q = min(min(standLine(p, y, -0.200, 0.560, 0.560, 0.080), standLine(p, y, 0.560, 0.080, 0.820, 0.050)) - 0.030, max(abs(p + 0.340) - 0.160, abs(y - 0.560) - 0.022));
            q = min(q, min(min(standLine(p, y, -0.480, 0.560, -0.600, 0.000), standLine(p, y, -0.240, 0.540, -0.240, 0.000)) - 0.018, standLine(p, y, 0.300, 0.230, 0.300, 0.000) - 0.016));
            q = min(q, min(min(standLine(p, y, -0.500, 0.440, -0.240, 0.440), standLine(p, y, -0.530, 0.330, -0.240, 0.330)), min(standLine(p, y, -0.554, 0.220, -0.240, 0.220), standLine(p, y, -0.578, 0.110, -0.240, 0.110))) - 0.012);
            float v = min(standOval(p + 0.310, y - 0.700, 0.190, 0.160), min(standOval(p + 0.160, y - 0.880, 0.120, 0.090), standOval(p + 0.050, y - 0.846, 0.110, 0.080)));
            v = min(v, min(min(standOval(p + 0.250, y - 0.974, 0.030, 0.034), standOval(p + 0.170, y - 0.984, 0.030, 0.030)), min(standLine(p, y, -0.240, 0.620, -0.040, 0.560) - 0.060, standLine(p, y, -0.040, 0.560, 0.020, 0.620) - 0.040)));
            v = min(v, min(standLine(p, y, -0.180, 0.760, 0.040, 0.700) - 0.036, standLine(p, y, -0.480, 0.700, -0.550, 0.740) - 0.012));
            float t = min(min(standLine(p, y, 0.760, 0.370, 0.760, 0.370) - 0.056, standLine(p, y, 0.760, 0.270, 0.760, 0.180) - 0.052), min(standLine(p, y, 0.740, 0.170, 0.720, 0.030), standLine(p, y, 0.780, 0.170, 0.800, 0.030)) - 0.022);
            t = min(t, min(min(standLine(p, y, 0.740, 0.290, 0.660, 0.390), standLine(p, y, 0.780, 0.290, 0.860, 0.390)) - 0.020, min(standLine(p, y, -0.780, 0.330, -0.780, 0.330) - 0.054, standLine(p, y, -0.780, 0.240, -0.780, 0.150) - 0.050)));
            t = min(t, min(min(standLine(p, y, -0.800, 0.140, -0.810, 0.020), standLine(p, y, -0.760, 0.140, -0.750, 0.020)) - 0.021, standLine(p, y, -0.760, 0.250, -0.660, 0.300) - 0.018));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.014 >= standLine(p, y, -0.120, 0.910, -0.120, 0.910) ? 1.0 : 0.0) + 1.2 * (0.010 >= min(standLine(p, y, 0.030, 0.880, 0.030, 0.880), standLine(p, y, 0.000, 0.888, 0.000, 0.888)) ? 1.0 : 0.0) + 1.0 * (0.007 >= standLine(p, y, -0.080, 0.812, 0.050, 0.804) ? 1.0 : 0.0) + 1.1 * (0.006 >= abs(max(abs(p + 0.330) - 0.130, abs(y - 0.700) - 0.034)) ? 1.0 : 0.0) * (-0.180 >= p ? 1.0 : 0.0) + 1.0 * (0.007 >= standLine(p, y, 0.020, 0.450, 0.520, 0.134) ? 1.0 : 0.0) + 1.2 * (0.010 >= min(standLine(p, y, 0.660, 0.460, 0.630, 0.520), min(standLine(p, y, 0.760, 0.470, 0.760, 0.540), standLine(p, y, 0.860, 0.460, 0.890, 0.520))) ? 1.0 : 0.0);
        }
        else if (kind < 315.5)
        {
            // A penguin with somebody's dinner on a tray, and a seal who has ordered the same
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.360, y - 0.380, 0.190, 0.340), min(standOval(p + 0.340, y - 0.780, 0.120, 0.120), max(max(0.0 - 1.000 * p + 0.000 * y - 0.250, 0.132 * p - 0.991 * y + 0.776), 0.371 * p + 0.928 * y - 0.678)));
            q = min(q, min(min(standLine(p, y, -0.460, 0.030, -0.360, 0.030), standLine(p, y, -0.320, 0.030, -0.210, 0.030)) - 0.030, min(standLine(p, y, -0.500, 0.560, -0.640, 0.340) - 0.040, min(standLine(p, y, -0.220, 0.560, -0.040, 0.560), standLine(p, y, -0.040, 0.560, -0.020, 0.700)) - 0.036)));
            q = min(q, min(max(abs(p) - 0.200, abs(y - 0.750) - 0.014), min(standOval(p + 0.010, y - 0.810, 0.110, 0.044), max(max(0.0 - 0.581 * p + 0.814 * y - 0.607, 1.000 * p + 0.000 * y - 0.160), 0.0 - 0.496 * p - 0.868 * y + 0.748))));
            float v = min(min(standLine(p, y, 0.940, 0.080, 0.640, 0.120) - 0.090, standLine(p, y, 0.640, 0.140, 0.500, 0.360) - 0.100), min(standOval(p - 0.480, y - 0.500, 0.094, 0.100), standLine(p, y, 0.440, 0.540, 0.380, 0.610) - 0.040));
            v = min(v, min(min(standLine(p, y, 0.920, 0.100, 1.000, 0.240), standLine(p, y, 0.960, 0.080, 1.060, 0.120)) - 0.034, standLine(p, y, 0.540, 0.200, 0.380, 0.050) - 0.040));
            float t = min(max(abs(p + 0.820) - 0.170, abs(y - 0.360) - 0.016), min(max(abs(p + 0.820) - 0.016, abs(y - 0.180) - 0.180), max(abs(p + 0.820) - 0.100, abs(y - 0.012) - 0.014)));
            t = min(t, min(standLine(p, y, -0.880, 0.380, -0.880, 0.520) - 0.012, max(standOval(p + 0.760, y - 0.480, 0.040, 0.050), y - 0.500)));
            t = min(t, standLine(p, y, -0.760, 0.380, -0.760, 0.440) - 0.008);
            d = min(min(q, v), t);
            lamp = 1.3 * (0.014 >= standLine(p, y, -0.290, 0.820, -0.290, 0.820) ? 1.0 : 0.0) + 1.2 * (0.0 >= standOval(p + 0.300, y - 0.360, 0.110, 0.250) ? 1.0 : 0.0) * (abs(p + 0.300) >= 0.012 ? 1.0 : 0.0) * (standLine(p, y, -0.300, 0.500, -0.300, 0.500) >= 0.020 ? 1.0 : 0.0) + 1.4 * (0.0 >= min(max(max(0.394 * p + 0.919 * y - 0.492, 0.0 - 1.000 * p + 0.000 * y - 0.360), 0.394 * p - 0.919 * y + 0.721), max(max(0.0 - 0.394 * p + 0.919 * y - 0.721, 1.000 * p + 0.000 * y + 0.220), 0.0 - 0.394 * p - 0.919 * y + 0.492)) ? 1.0 : 0.0) + 1.3 * (0.009 >= standLine(p, y, -0.080, 0.820, -0.080, 0.820) ? 1.0 : 0.0) + 1.0 * (0.006 >= min(standLine(p, y, 0.010, 0.836, 0.010, 0.786), standLine(p, y, 0.050, 0.830, 0.050, 0.790)) ? 1.0 : 0.0) + 1.3 * (0.013 >= standLine(p, y, 0.456, 0.530, 0.456, 0.530) ? 1.0 : 0.0) + 1.0 * (0.006 >= min(standLine(p, y, 0.420, 0.560, 0.520, 0.500), standLine(p, y, 0.430, 0.580, 0.540, 0.540)) ? 1.0 : 0.0) + 1.5 * (0.0 >= standOval(p + 0.880, y - 0.556, 0.014, 0.030) ? 1.0 : 0.0);
        }
        else if (kind < 316.5)
        {
            // An elephant with the hose on, and somebody who brought an umbrella
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p - 0.500, y - 0.480, 0.330, 0.260), min(standOval(p - 0.160, y - 0.640, 0.170, 0.170), standOval(p - 0.260, y - 0.620, 0.150, 0.190)));
            q = min(q, min(min(standLine(p, y, 0.300, 0.340, 0.290, 0.050), standLine(p, y, 0.430, 0.300, 0.440, 0.050)), min(standLine(p, y, 0.600, 0.300, 0.590, 0.050), standLine(p, y, 0.730, 0.340, 0.740, 0.050))) - 0.064);
            q = min(q, min(min(standLine(p, y, 0.030, 0.620, -0.080, 0.560) - 0.060, standLine(p, y, -0.080, 0.560, -0.140, 0.680) - 0.050), min(standLine(p, y, -0.140, 0.680, -0.120, 0.820) - 0.042, min(standLine(p, y, -0.120, 0.820, -0.200, 0.900) - 0.036, standLine(p, y, 0.820, 0.540, 0.900, 0.340) - 0.014))));
            float v = min(max(standOval(p + 0.580, y - 0.560, 0.250, 0.180), 0.560 - y), min(standLine(p, y, -0.580, 0.780, -0.580, 0.300) - 0.013, standLine(p, y, -0.640, 0.440, -0.640, 0.440) - 0.066));
            v = min(v, min(standLine(p, y, -0.640, 0.330, -0.640, 0.200) - 0.062, min(min(standLine(p, y, -0.660, 0.180, -0.680, 0.020), standLine(p, y, -0.620, 0.180, -0.590, 0.020)) - 0.028, standLine(p, y, -0.640, 0.330, -0.580, 0.300) - 0.024)));
            float t = min(max(abs(p + 0.930) - 0.070, abs(y - 0.070) - 0.070), 9.0);
            d = min(min(q, v), t);
            lamp = 1.4 * (0.014 >= standLine(p, y, 0.100, 0.700, 0.100, 0.700) ? 1.0 : 0.0) + 1.1 * (0.007 >= abs(standOval(p - 0.290, y - 0.610, 0.110, 0.150)) ? 1.0 : 0.0) * (p >= 0.200 ? 1.0 : 0.0) + 1.2 * (0.012 >= standLine(p, y, 0.020, 0.540, -0.060, 0.500) ? 1.0 : 0.0) + 1.3 * (0.009 >= min(min(standLine(p, y, -0.240, 0.920, -0.360, 0.960), standLine(p, y, -0.360, 0.960, -0.480, 0.900)), min(standLine(p, y, -0.240, 0.900, -0.340, 0.900), standLine(p, y, -0.340, 0.900, -0.420, 0.840))) ? 1.0 : 0.0) + 1.3 * (0.012 >= min(min(standLine(p, y, -0.540, 0.850, -0.540, 0.850), standLine(p, y, -0.620, 0.900, -0.620, 0.900)), min(standLine(p, y, -0.700, 0.840, -0.700, 0.840), min(standLine(p, y, -0.840, 0.700, -0.840, 0.700), min(standLine(p, y, -0.300, 0.720, -0.300, 0.720), standLine(p, y, -0.860, 0.560, -0.860, 0.560))))) ? 1.0 : 0.0) + 1.0 * (0.006 >= min(abs(standOval(p + 0.580, y - 0.560, 0.120, 0.180)), abs(p + 0.580)) ? 1.0 : 0.0) * (y >= 0.560 ? 1.0 : 0.0) * (0.735 >= y ? 1.0 : 0.0) + 1.1 * (0.010 >= min(min(standLine(p, y, 0.310, 0.030, 0.270, 0.030), standLine(p, y, 0.460, 0.030, 0.420, 0.030)), min(standLine(p, y, 0.610, 0.030, 0.570, 0.030), standLine(p, y, 0.760, 0.030, 0.720, 0.030))) ? 1.0 : 0.0);
        }
        else if (kind < 317.5)
        {
            // A ghost up on a chair, and the mouse
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.320, y - 0.800, 0.170, 0.170), max(max(abs(p + 0.320) - 0.170 - 0.160 * (0.800 - y), 0.440 - y + 0.030 * sin(34.0 * p)), y - 0.800));
            q = min(q, min(min(standLine(p, y, -0.200, 0.700, 0.000, 0.780), standLine(p, y, 0.000, 0.780, 0.040, 0.880)) - 0.042, min(standLine(p, y, -0.440, 0.700, -0.640, 0.780), standLine(p, y, -0.640, 0.780, -0.680, 0.880)) - 0.042));
            float v = min(max(abs(p + 0.320) - 0.250, abs(y - 0.390) - 0.024), min(max(min(abs(p + 0.550), abs(p + 0.090)) - 0.022, abs(y - 0.190) - 0.190), max(abs(p + 0.320) - 0.220, abs(y - 0.170) - 0.012)));
            v = min(v, max(abs(p + 0.550) - 0.020, abs(y - 0.480) - 0.120));
            float t = min(standOval(p - 0.520, y - 0.090, 0.140, 0.086), min(standOval(p - 0.380, y - 0.130, 0.074, 0.056), standLine(p, y, 0.340, 0.120, 0.290, 0.112) - 0.022));
            t = min(t, min(min(standLine(p, y, 0.410, 0.206, 0.410, 0.206), standLine(p, y, 0.450, 0.196, 0.450, 0.196)) - 0.036, min(min(standLine(p, y, 0.650, 0.060, 0.800, 0.040), standLine(p, y, 0.800, 0.040, 0.900, 0.110)), standLine(p, y, 0.900, 0.110, 0.860, 0.180)) - 0.010));
            d = min(min(q, v), t);
            lamp = 1.5 * (0.0 >= min(standOval(p + 0.380, y - 0.830, 0.030, 0.046), standOval(p + 0.260, y - 0.830, 0.030, 0.046)) ? 1.0 : 0.0) + 1.5 * (0.0 >= standOval(p + 0.320, y - 0.715, 0.040, 0.056) ? 1.0 : 0.0) + 1.1 * (0.007 >= min(standLine(p, y, -0.420, 0.916, -0.360, 0.900), standLine(p, y, -0.220, 0.916, -0.280, 0.900)) ? 1.0 : 0.0) + 0.9 * (0.006 >= min(standLine(p, y, -0.420, 0.640, -0.440, 0.500), min(standLine(p, y, -0.320, 0.620, -0.320, 0.490), standLine(p, y, -0.220, 0.640, -0.200, 0.500))) ? 1.0 : 0.0) + 1.3 * (0.011 >= standLine(p, y, 0.360, 0.144, 0.360, 0.144) ? 1.0 : 0.0) + 1.1 * (0.005 >= min(standLine(p, y, 0.300, 0.120, 0.230, 0.140), standLine(p, y, 0.300, 0.108, 0.230, 0.090)) ? 1.0 : 0.0) + 1.2 * (0.009 >= min(min(standLine(p, y, 0.380, 0.300, 0.360, 0.380), standLine(p, y, 0.450, 0.300, 0.460, 0.380)), standLine(p, y, 0.520, 0.270, 0.580, 0.330)) ? 1.0 : 0.0);
        }
        return float3(d, lamp, 0.0);
    }

    float3 standPart20(float kind, float x, float y, float a, float b)
    {
        float s = abs(x);
        float d = 9.0;
        float lamp = 0.0;
        if (kind < 318.5)
        {
            // A horse on the couch, telling him about it, and an owl who is writing it down
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p + 0.260) - 0.560, abs(y - 0.260) - 0.066), min(max(min(abs(p + 0.740), abs(p - 0.220)) - 0.024, abs(y - 0.100) - 0.100), standLine(p, y, -0.720, 0.320, -0.860, 0.540) - 0.056));
            float v = min(standLine(p, y, -0.500, 0.420, 0.000, 0.410) - 0.110, min(standLine(p, y, -0.500, 0.460, -0.660, 0.620) - 0.086, standLine(p, y, -0.660, 0.660, -0.560, 0.840) - 0.068));
            v = min(v, min(min(max(max(0.447 * p - 0.894 * y + 0.957, 0.447 * p + 0.894 * y - 0.367), 0.0 - 0.878 * p - 0.479 * y - 0.314), max(max(0.832 * p - 0.555 * y + 0.971, 0.225 * p + 0.974 * y - 0.525), 0.0 - 0.707 * p - 0.707 * y - 0.071)), min(min(standLine(p, y, 0.040, 0.440, 0.180, 0.580), standLine(p, y, 0.180, 0.580, 0.300, 0.400)), standLine(p, y, 0.020, 0.360, 0.300, 0.360)) - 0.042));
            v = min(v, min(min(standLine(p, y, -0.360, 0.500, -0.280, 0.660), standLine(p, y, -0.280, 0.660, -0.400, 0.740)) - 0.036, min(standLine(p, y, -0.200, 0.500, -0.100, 0.600), standLine(p, y, -0.100, 0.600, -0.240, 0.600)) - 0.034));
            float t = min(standOval(p - 0.720, y - 0.480, 0.130, 0.180), min(standOval(p - 0.700, y - 0.720, 0.130, 0.110), min(max(max(0.530 * p - 0.848 * y + 0.337, 0.707 * p + 0.707 * y - 1.039), 0.0 - 1.000 * p + 0.000 * y + 0.580), max(max(0.0 - 0.530 * p - 0.848 * y + 1.079, 0.0 - 0.707 * p + 0.707 * y - 0.049), 1.000 * p + 0.000 * y - 0.820))));
            t = min(t, min(max(abs(p - 0.740) - 0.170, abs(y - 0.270) - 0.034), min(max(abs(p - 0.920) - 0.028, abs(y - 0.480) - 0.240), max(min(abs(p - 0.600), abs(p - 0.880)) - 0.018, abs(y - 0.120) - 0.120))));
            t = min(t, min(standLine(p, y, 0.640, 0.520, 0.500, 0.480) - 0.034, standLine(p, y, 0.420, 0.400, 0.480, 0.560) - 0.022));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.013 >= standLine(p, y, -0.660, 0.740, -0.660, 0.740) ? 1.0 : 0.0) + 1.0 * (0.007 >= standLine(p, y, -0.560, 0.780, -0.510, 0.840) ? 1.0 : 0.0) + 1.0 * (0.006 >= min(standLine(p, y, -0.700, 0.260, -0.100, 0.260), max(abs(y - 0.260) - 0.030, abs(abs(p + 0.260) - 0.300))) ? 1.0 : 0.0) + 1.4 * (0.008 >= min(abs(standOval(p - 0.650, y - 0.740, 0.044, 0.044)), abs(standOval(p - 0.750, y - 0.740, 0.044, 0.044))) ? 1.0 : 0.0) + 1.4 * (0.012 >= min(standLine(p, y, 0.644, 0.736, 0.644, 0.736), standLine(p, y, 0.744, 0.736, 0.744, 0.736)) ? 1.0 : 0.0) + 1.3 * (0.0 >= max(max(0.000 * p + 1.000 * y - 0.700, 0.894 * p - 0.447 * y - 0.331), 0.0 - 0.894 * p - 0.447 * y + 0.921) ? 1.0 : 0.0) + 1.1 * (0.008 >= min(standLine(p, y, 0.424, 0.420, 0.470, 0.540), standLine(p, y, 0.500, 0.500, 0.450, 0.560)) ? 1.0 : 0.0) + 1.0 * (0.011 >= min(min(standLine(p, y, 0.680, 0.560, 0.680, 0.560), standLine(p, y, 0.760, 0.560, 0.760, 0.560)), min(standLine(p, y, 0.720, 0.500, 0.720, 0.500), standLine(p, y, 0.680, 0.440, 0.680, 0.440))) ? 1.0 : 0.0) + 1.1 * (0.014 >= min(standLine(p, y, -0.420, 0.900, -0.420, 0.900), min(standLine(p, y, -0.340, 0.940, -0.340, 0.940), standLine(p, y, -0.260, 0.960, -0.260, 0.960))) ? 1.0 : 0.0);
        }
        else if (kind < 319.5)
        {
            // Two swans who have only just met, and a man in a boat looking the other way
            float p = b < 0.5 ? x : -x;
            float q = min(min(standOval(p + 0.420, y - 0.170, 0.250, 0.110), standOval(p - 0.140, y - 0.170, 0.250, 0.110)), min(max(max(1.000 * p + 0.000 * y + 0.560, 0.0 - 0.689 * p - 0.725 * y - 0.299), 0.287 * p + 0.958 * y - 0.079), max(max(0.0 - 1.000 * p + 0.000 * y + 0.280, 0.689 * p - 0.725 * y - 0.106), 0.0 - 0.287 * p + 0.958 * y - 0.159)));
            q = min(q, min(min(standLine(p, y, -0.220, 0.180, -0.160, 0.300), standLine(p, y, -0.160, 0.300, -0.340, 0.500)), min(standLine(p, y, -0.340, 0.500, -0.360, 0.620), min(standLine(p, y, -0.360, 0.620, -0.270, 0.690), standLine(p, y, -0.270, 0.690, -0.190, 0.630)))) - 0.036);
            q = min(q, min(min(standLine(p, y, -0.060, 0.180, -0.120, 0.300), standLine(p, y, -0.120, 0.300, 0.060, 0.500)), min(standLine(p, y, 0.060, 0.500, 0.080, 0.620), min(standLine(p, y, 0.080, 0.620, -0.010, 0.690), standLine(p, y, -0.010, 0.690, -0.090, 0.630)))) - 0.036);
            q = min(q, min(max(max(0.0 - 0.919 * p - 0.394 * y + 0.067, 0.254 * p - 0.967 * y + 0.616), 0.662 * p + 0.750 * y - 0.356), max(max(0.919 * p - 0.394 * y + 0.324, 0.0 - 0.254 * p - 0.967 * y + 0.545), 0.0 - 0.662 * p + 0.750 * y - 0.541)));
            float v = min(max(standOval(p - 0.720, y - 0.200, 0.270, 0.170), y - 0.160), min(standLine(p, y, 0.460, 0.160, 0.420, 0.320) - 0.020, standLine(p, y, 0.970, 0.160, 1.000, 0.260) - 0.018));
            v = min(v, min(standLine(p, y, 0.740, 0.500, 0.740, 0.340) - 0.058, min(min(standLine(p, y, 0.720, 0.310, 0.690, 0.140), standLine(p, y, 0.760, 0.310, 0.800, 0.140)) - 0.028, min(standLine(p, y, 0.760, 0.620, 0.760, 0.620) - 0.056, max(abs(p - 0.760) - 0.110, abs(y - 0.670) - 0.012)))));
            v = min(v, min(min(standLine(p, y, 0.740, 0.500, 0.880, 0.520), standLine(p, y, 0.740, 0.480, 0.880, 0.400)) - 0.022, min(standLine(p, y, 0.880, 0.900, 0.880, 0.020) - 0.011, max(abs(p - 0.760) - 0.060, abs(y - 0.700) - 0.034))));
            float t = max(abs(y - 0.040) - 0.016, abs(p) - 0.980);
            d = min(min(q, v), t);
            lamp = 1.4 * (0.010 >= min(standLine(p, y, -0.250, 0.680, -0.250, 0.680), standLine(p, y, -0.030, 0.680, -0.030, 0.680)) ? 1.0 : 0.0) + 1.0 * (0.006 >= min(abs(standOval(p + 0.460, y - 0.200, 0.150, 0.050)), abs(standOval(p - 0.180, y - 0.200, 0.150, 0.050))) ? 1.0 : 0.0) * (y >= 0.196 ? 1.0 : 0.0) + 1.4 * (0.0 >= min(min(standLine(p, y, -0.170, 0.870, -0.170, 0.870), standLine(p, y, -0.110, 0.870, -0.110, 0.870)) - 0.036, max(max(0.000 * p + 1.000 * y - 0.850, 0.800 * p - 0.600 * y + 0.574), 0.0 - 0.800 * p - 0.600 * y + 0.350)) ? 1.0 : 0.0) + 1.0 * (0.007 >= min(min(standLine(p, y, -0.700, 0.000, -0.460, 0.000), standLine(p, y, -0.200, 0.000, 0.020, 0.000)), min(standLine(p, y, 0.200, 0.000, 0.400, 0.000), standLine(p, y, 0.600, 0.000, 0.900, 0.000))) ? 1.0 : 0.0) + 1.1 * (0.008 >= min(standLine(p, y, 0.700, 0.460, 0.780, 0.460), standLine(p, y, 0.700, 0.400, 0.780, 0.400)) ? 1.0 : 0.0) + 1.0 * (0.007 >= standLine(p, y, 0.520, 0.120, 0.920, 0.120) ? 1.0 : 0.0);
        }
        else if (kind < 320.5)
        {
            // A cow on the trampoline, and somebody who has come to do the milking
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.260, y - 0.700, 0.250, 0.140), min(standLine(p, y, -0.040, 0.760, 0.080, 0.840) - 0.074, standOval(p - 0.150, y - 0.850, 0.100, 0.070)));
            q = min(q, min(min(standLine(p, y, 0.040, 0.910, 0.000, 0.980), standLine(p, y, 0.110, 0.920, 0.120, 0.990)) - 0.017, min(max(max(0.928 * p + 0.371 * y - 0.368, 0.0 - 0.447 * p - 0.894 * y + 0.778), 0.100 * p + 0.995 * y - 0.890), standOval(p + 0.280, y - 0.570, 0.080, 0.050))));
            q = min(q, min(min(standLine(p, y, -0.080, 0.660, 0.060, 0.540), standLine(p, y, -0.140, 0.640, -0.040, 0.500)), min(standLine(p, y, -0.420, 0.640, -0.560, 0.540), standLine(p, y, -0.360, 0.620, -0.460, 0.490))) - 0.034);
            q = min(q, min(min(standLine(p, y, -0.500, 0.760, -0.620, 0.860), standLine(p, y, -0.620, 0.860, -0.560, 0.960)) - 0.013, standOval(p + 0.550, y - 0.970, 0.028, 0.030)));
            float v = min(max(abs(p + 0.260) - 0.500, abs(y - 0.250) - 0.020), max(min(min(abs(p + 0.720), abs(p - 0.200)), min(abs(p + 0.420), abs(p + 0.100))) - 0.018, abs(y - 0.120) - 0.120));
            float t = min(standLine(p, y, 0.660, 0.500, 0.660, 0.500) - 0.060, min(standLine(p, y, 0.660, 0.390, 0.660, 0.250) - 0.060, min(standLine(p, y, 0.640, 0.220, 0.620, 0.020), standLine(p, y, 0.690, 0.220, 0.720, 0.020)) - 0.028));
            t = min(t, min(max(abs(p - 0.660) - 0.120, abs(y - 0.546) - 0.012), min(max(standOval(p - 0.660, y - 0.546, 0.066, 0.070), 0.546 - y), min(standLine(p, y, 0.640, 0.390, 0.540, 0.300), standLine(p, y, 0.690, 0.390, 0.820, 0.300)) - 0.022)));
            t = min(t, min(max(abs(p - 0.850) - 0.074 - 0.200 * (y - 0.180), abs(y - 0.190) - 0.070), max(abs(standOval(p - 0.850, y - 0.260, 0.080, 0.070)) - 0.008, 0.260 - y)));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.013 >= standLine(p, y, 0.130, 0.880, 0.130, 0.880) ? 1.0 : 0.0) + 1.2 * (0.0 >= min(standOval(p + 0.360, y - 0.740, 0.070, 0.050), min(standOval(p + 0.180, y - 0.700, 0.056, 0.060), standOval(p + 0.080, y - 0.780, 0.034, 0.026))) ? 1.0 : 0.0) + 1.1 * (0.008 >= min(standLine(p, y, 0.222, 0.850, 0.222, 0.850), standLine(p, y, 0.180, 0.812, 0.220, 0.816)) ? 1.0 : 0.0) + 1.0 * (0.007 >= standLine(p, y, -0.700, 0.262, 0.180, 0.262) ? 1.0 : 0.0) + 1.1 * (0.008 >= min(standLine(p, y, -0.500, 0.300, -0.500, 0.400), min(standLine(p, y, -0.260, 0.310, -0.260, 0.430), standLine(p, y, -0.020, 0.300, -0.020, 0.400))) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p - 0.850) - 0.060, abs(y - 0.226) - 0.010) ? 1.0 : 0.0) + 1.0 * (0.006 >= min(standLine(p, y, 0.640, 0.340, 0.640, 0.250), standLine(p, y, 0.690, 0.340, 0.690, 0.250)) ? 1.0 : 0.0);
        }
        else if (kind < 321.5)
        {
            // An enormous turnip, and all of those who are pulling
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.660, y - 0.260, 0.290, 0.240), max(abs(p + 0.660) - 0.360, abs(y - 0.010) - 0.040));
            q = min(q, min(min(standOval(p + 0.860, y - 0.720, 0.080, 0.150), standOval(p + 0.680, y - 0.800, 0.084, 0.170)), min(standOval(p + 0.490, y - 0.720, 0.080, 0.140), min(standLine(p, y, -0.700, 0.460, -0.860, 0.620), min(standLine(p, y, -0.660, 0.460, -0.680, 0.680), standLine(p, y, -0.620, 0.460, -0.500, 0.620))) - 0.028)));
            float v = min(standLine(p, y, -0.080, 0.560, -0.080, 0.560) - 0.062, min(standLine(p, y, -0.100, 0.440, -0.140, 0.300) - 0.064, min(min(standLine(p, y, -0.140, 0.260, -0.240, 0.160), standLine(p, y, -0.240, 0.160, -0.220, 0.020)), standLine(p, y, -0.120, 0.260, -0.060, 0.030)) - 0.032));
            v = min(v, min(standLine(p, y, -0.120, 0.420, -0.440, 0.560) - 0.024, max(standOval(p + 0.080, y - 0.590, 0.080, 0.080), 0.590 - y)));
            float t = min(standLine(p, y, 0.260, 0.490, 0.260, 0.490) - 0.056, min(max(max(0.0 - 0.962 * p + 0.275 * y + 0.104, 0.000 * p - 1.000 * y + 0.040), 0.973 * p + 0.232 * y - 0.340), min(standLine(p, y, 0.240, 0.390, -0.060, 0.340) - 0.021, standLine(p, y, 0.310, 0.540, 0.310, 0.540) - 0.032)));
            t = min(t, min(standLine(p, y, 0.460, 0.180, 0.680, 0.160) - 0.060, min(standLine(p, y, 0.460, 0.220, 0.420, 0.300) - 0.044, standLine(p, y, 0.420, 0.300, 0.330, 0.270) - 0.026)));
            t = min(t, min(min(standLine(p, y, 0.480, 0.140, 0.440, 0.020), standLine(p, y, 0.660, 0.140, 0.700, 0.020)) - 0.022, min(standLine(p, y, 0.740, 0.190, 0.800, 0.260) - 0.014, max(max(0.0 - 0.164 * p + 0.986 * y - 0.245, 0.995 * p + 0.100 * y - 0.520), 0.0 - 0.789 * p - 0.614 * y + 0.536))));
            t = min(t, min(standOval(p - 0.900, y - 0.056, 0.060, 0.050), min(standLine(p, y, 0.850, 0.110, 0.850, 0.110) - 0.028, min(standLine(p, y, 0.880, 0.146, 0.880, 0.146) - 0.020, standLine(p, y, 0.830, 0.110, 0.780, 0.230) - 0.008))));
            d = min(min(q, v), t);
            lamp = 1.2 * (0.008 >= min(standLine(p, y, -0.860, 0.350, -0.740, 0.400), min(standLine(p, y, -0.880, 0.250, -0.780, 0.240), standLine(p, y, -0.560, 0.300, -0.440, 0.330))) ? 1.0 : 0.0) + 1.1 * (0.007 >= min(min(standLine(p, y, -0.860, 0.620, -0.860, 0.820), standLine(p, y, -0.680, 0.680, -0.680, 0.920)), standLine(p, y, -0.500, 0.620, -0.490, 0.820)) ? 1.0 : 0.0) + 1.3 * (0.010 >= min(standLine(p, y, -0.108, 0.566, -0.108, 0.566), standLine(p, y, 0.230, 0.496, 0.230, 0.496)) ? 1.0 : 0.0) + 1.1 * (0.0 >= max(abs(p + 0.120) - 0.056, abs(y - 0.300) - 0.010) ? 1.0 : 0.0) + 1.1 * (0.010 >= min(standLine(p, y, 0.150, 0.080, 0.310, 0.080), standLine(p, y, 0.230, 0.300, 0.230, 0.300)) ? 1.0 : 0.0) + 1.3 * (0.009 >= min(standLine(p, y, 0.410, 0.316, 0.410, 0.316), standLine(p, y, 0.842, 0.116, 0.842, 0.116)) ? 1.0 : 0.0) + 1.1 * (0.009 >= min(min(standLine(p, y, -0.020, 0.680, 0.020, 0.740), standLine(p, y, 0.020, 0.640, 0.080, 0.680)), standLine(p, y, 0.340, 0.620, 0.390, 0.670)) ? 1.0 : 0.0);
        }
        else if (kind < 322.5)
        {
            // A tiger who came for a cup of tea and has had the cake, and the small girl who is pouring
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.560, y - 0.440, 0.170, 0.250), min(standOval(p + 0.480, y - 0.780, 0.150, 0.130), min(standLine(p, y, -0.600, 0.890, -0.600, 0.890), standLine(p, y, -0.380, 0.890, -0.380, 0.890)) - 0.044));
            q = min(q, min(min(standLine(p, y, -0.460, 0.580, -0.260, 0.540), standLine(p, y, -0.260, 0.540, -0.220, 0.640)) - 0.040, min(standLine(p, y, -0.560, 0.240, -0.320, 0.230) - 0.068, standLine(p, y, -0.310, 0.220, -0.300, 0.040) - 0.052)));
            q = min(q, min(min(standLine(p, y, -0.700, 0.280, -0.900, 0.260), standLine(p, y, -0.900, 0.260, -0.940, 0.520)), standLine(p, y, -0.940, 0.520, -0.840, 0.660)) - 0.032);
            float v = min(max(abs(p - 0.120) - 0.300, abs(y - 0.400) - 0.022), min(max(min(abs(p + 0.120), abs(p - 0.360)) - 0.020, abs(y - 0.200) - 0.200), max(abs(p + 0.560) - 0.170, abs(y - 0.150) - 0.024)));
            v = min(v, min(max(min(abs(p + 0.700), abs(p + 0.420)) - 0.016, abs(y - 0.070) - 0.070), min(max(abs(p - 0.040) - 0.110, abs(y - 0.440) - 0.012), max(abs(p + 0.200) - 0.036, abs(y - 0.700) - 0.030))));
            float t = min(standLine(p, y, 0.680, 0.640, 0.680, 0.640) - 0.066, min(max(max(0.0 - 0.958 * p + 0.287 * y + 0.473, 0.000 * p - 1.000 * y + 0.220), 0.958 * p + 0.287 * y - 0.829), min(standLine(p, y, 0.650, 0.220, 0.650, 0.030), standLine(p, y, 0.720, 0.220, 0.720, 0.030)) - 0.024));
            t = min(t, min(standLine(p, y, 0.660, 0.520, 0.480, 0.600) - 0.024, min(standOval(p - 0.380, y - 0.620, 0.084, 0.064), min(standLine(p, y, 0.310, 0.620, 0.240, 0.660) - 0.015, standLine(p, y, 0.730, 0.700, 0.800, 0.740) - 0.034))));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.015 >= min(standLine(p, y, -0.530, 0.810, -0.530, 0.810), standLine(p, y, -0.420, 0.810, -0.420, 0.810)) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(max(0.000 * p + 1.000 * y - 0.760, 0.768 * p - 0.640 * y + 0.832), 0.0 - 0.768 * p - 0.640 * y + 0.102) ? 1.0 : 0.0) + 1.1 * (0.008 >= min(min(standLine(p, y, -0.560, 0.880, -0.530, 0.850), standLine(p, y, -0.480, 0.900, -0.480, 0.860)), min(standLine(p, y, -0.620, 0.770, -0.570, 0.770), standLine(p, y, -0.390, 0.740, -0.340, 0.750))) ? 1.0 : 0.0) + 1.1 * (0.011 >= min(min(standLine(p, y, -0.720, 0.500, -0.600, 0.520), standLine(p, y, -0.730, 0.420, -0.610, 0.430)), min(standLine(p, y, -0.710, 0.340, -0.600, 0.340), min(standLine(p, y, -0.400, 0.460, -0.500, 0.470), standLine(p, y, -0.400, 0.380, -0.510, 0.380)))) ? 1.0 : 0.0) + 1.2 * (0.010 >= min(standLine(p, y, -0.020, 0.466, -0.020, 0.466), min(standLine(p, y, 0.060, 0.470, 0.060, 0.470), standLine(p, y, 0.100, 0.462, 0.100, 0.462))) ? 1.0 : 0.0) + 1.2 * (0.008 >= min(standLine(p, y, 0.230, 0.660, 0.210, 0.540), min(standLine(p, y, 0.210, 0.540, 0.210, 0.440), standLine(p, y, 0.180, 0.430, 0.250, 0.430))) ? 1.0 : 0.0) + 1.0 * (0.008 >= min(standLine(p, y, 0.600, 0.280, 0.760, 0.280), standLine(p, y, 0.660, 0.440, 0.660, 0.440)) ? 1.0 : 0.0) + 1.3 * (0.010 >= standLine(p, y, 0.654, 0.650, 0.654, 0.650) ? 1.0 : 0.0);
        }
        else if (kind < 323.5)
        {
            // Somebody in the chair, a monkey with the scissors, and not a great deal left
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p + 0.240) - 0.200, abs(y - 0.260) - 0.040), min(standLine(p, y, -0.420, 0.280, -0.500, 0.640) - 0.040, min(max(abs(p + 0.240) - 0.030, abs(y - 0.130) - 0.110), max(abs(p + 0.240) - 0.150, abs(y - 0.016) - 0.018))));
            q = min(q, standLine(p, y, -0.060, 0.260, 0.060, 0.110) - 0.020);
            float v = min(max(max(0.0 - 0.928 * p + 0.371 * y - 0.531, 0.000 * p - 1.000 * y + 0.280), 0.819 * p + 0.573 * y - 0.144), min(standLine(p, y, -0.290, 0.730, -0.290, 0.730) - 0.092, min(standLine(p, y, -0.060, 0.300, 0.040, 0.140) - 0.040, standLine(p, y, 0.040, 0.120, 0.130, 0.130) - 0.028)));
            v = min(v, min(min(standLine(p, y, -0.360, 0.800, -0.400, 0.880), standLine(p, y, -0.310, 0.820, -0.320, 0.900)), standLine(p, y, -0.380, 0.760, -0.460, 0.820)) - 0.016);
            float t = min(standOval(p - 0.440, y - 0.560, 0.110, 0.150), min(standLine(p, y, 0.390, 0.790, 0.390, 0.790) - 0.098, min(min(standLine(p, y, 0.280, 0.800, 0.280, 0.800), standLine(p, y, 0.500, 0.800, 0.500, 0.800)) - 0.044, standOval(p - 0.360, y - 0.750, 0.074, 0.056))));
            t = min(t, min(min(standLine(p, y, 0.360, 0.640, 0.160, 0.620), standLine(p, y, 0.160, 0.620, 0.020, 0.760)) - 0.032, min(standLine(p, y, 0.500, 0.620, 0.660, 0.560), standLine(p, y, 0.660, 0.560, 0.720, 0.700)) - 0.032));
            t = min(t, min(min(min(standLine(p, y, 0.380, 0.440, 0.300, 0.320), standLine(p, y, 0.500, 0.440, 0.580, 0.320)) - 0.040, min(standLine(p, y, 0.520, 0.460, 0.720, 0.380), min(standLine(p, y, 0.720, 0.380, 0.800, 0.200), standLine(p, y, 0.800, 0.200, 0.700, 0.160))) - 0.016), min(max(abs(p - 0.440) - 0.210, abs(y - 0.270) - 0.020), max(min(abs(p - 0.280), abs(p - 0.600)) - 0.018, abs(y - 0.130) - 0.130))));
            t = min(t, min(min(standLine(p, y, 0.020, 0.760, -0.130, 0.850), standLine(p, y, 0.020, 0.770, -0.140, 0.790)) - 0.011, max(abs(p + 0.820) - 0.034, abs(y - 0.460) - 0.300)));
            t = min(t, min(min(standLine(p, y, -0.820, 0.810, -0.820, 0.810) - 0.044, max(abs(p + 0.820) - 0.048, abs(y - 0.140) - 0.024)), max(abs(p + 0.800) - 0.006, y)));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.012 >= min(standLine(p, y, 0.350, 0.820, 0.350, 0.820), standLine(p, y, 0.420, 0.820, 0.420, 0.820)) ? 1.0 : 0.0) + 1.1 * (0.007 >= standLine(p, y, 0.330, 0.736, 0.400, 0.732) ? 1.0 : 0.0) + 1.3 * (0.012 >= min(standLine(p, y, -0.310, 0.750, -0.310, 0.750), standLine(p, y, -0.240, 0.750, -0.240, 0.750)) ? 1.0 : 0.0) + 1.1 * (0.0 >= standOval(p + 0.270, y - 0.680, 0.022, 0.018) ? 1.0 : 0.0) + 1.0 * (0.006 >= min(standLine(p, y, -0.360, 0.560, -0.420, 0.340), min(standLine(p, y, -0.280, 0.560, -0.260, 0.340), standLine(p, y, -0.210, 0.500, -0.120, 0.340))) ? 1.0 : 0.0) + 1.3 * (0.0 >= max(abs(p + 0.820) - 0.026, abs(y - 0.460) - 0.280) ? 1.0 : 0.0) * (sin(40.0 * (y + p)) >= 0.200 ? 1.0 : 0.0) + 1.2 * (0.014 >= min(min(standLine(p, y, -0.440, 0.050, -0.440, 0.050), standLine(p, y, -0.520, 0.020, -0.520, 0.020)), min(standLine(p, y, -0.060, 0.040, -0.060, 0.040), standLine(p, y, 0.100, 0.020, 0.100, 0.020))) ? 1.0 : 0.0) + 1.0 * (0.008 >= abs(standLine(p, y, 0.740, 0.780, 0.740, 0.780) - 0.070) ? 1.0 : 0.0);
        }
        else if (kind < 324.5)
        {
            // Two mice with a rope, which is a snake, and a hen who is skipping
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.040, y - 0.560, 0.190, 0.140), min(standOval(p - 0.120, y - 0.740, 0.080, 0.080), standLine(p, y, 0.060, 0.620, 0.120, 0.720) - 0.060));
            q = min(q, min(max(max(1.000 * p + 0.000 * y + 0.180, 0.486 * p + 0.874 * y - 0.490), 0.0 - 0.743 * p - 0.669 * y + 0.241), min(max(max(0.0 - 1.000 * p + 0.000 * y + 0.190, 0.217 * p - 0.976 * y + 0.652), 0.406 * p + 0.914 * y - 0.781), min(standLine(p, y, 0.080, 0.830, 0.080, 0.830), standLine(p, y, 0.130, 0.840, 0.130, 0.840)) - 0.028)));
            q = min(q, min(min(standLine(p, y, -0.080, 0.440, -0.130, 0.330), standLine(p, y, -0.130, 0.330, -0.060, 0.290)), min(standLine(p, y, 0.020, 0.440, 0.010, 0.320), standLine(p, y, 0.010, 0.320, 0.090, 0.290))) - 0.013);
            float v = min(min(standOval(p + 0.860, y - 0.200, 0.100, 0.180), standOval(p + 0.830, y - 0.440, 0.080, 0.074)), min(standLine(p, y, -0.900, 0.520, -0.900, 0.520), standLine(p, y, -0.810, 0.540, -0.810, 0.540)) - 0.046);
            v = min(v, min(min(standOval(p - 0.860, y - 0.200, 0.100, 0.180), standOval(p - 0.830, y - 0.440, 0.080, 0.074)), min(standLine(p, y, 0.900, 0.520, 0.900, 0.520), standLine(p, y, 0.810, 0.540, 0.810, 0.540)) - 0.046));
            v = min(v, min(min(standLine(p, y, -0.780, 0.280, -0.640, 0.340), standLine(p, y, 0.780, 0.280, 0.640, 0.340)) - 0.022, min(max(abs(abs(p) - 0.830) - 0.090, abs(y - 0.014) - 0.016), min(standLine(p, y, -0.950, 0.100, -1.020, 0.260), standLine(p, y, 0.950, 0.100, 1.020, 0.260)) - 0.010)));
            s = 0.150 + 0.520 * p * p;
            float t = max(abs(y - s) - 0.034, abs(p) - 0.640);
            t = min(t, min(standOval(p - 0.700, y - 0.400, 0.076, 0.044), standLine(p, y, -0.640, 0.360, -0.730, 0.430) - 0.018));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.012 >= standLine(p, y, 0.146, 0.752, 0.146, 0.752) ? 1.0 : 0.0) + 1.3 * (0.012 >= min(standLine(p, y, -0.800, 0.456, -0.800, 0.456), standLine(p, y, 0.800, 0.456, 0.800, 0.456)) ? 1.0 : 0.0) + 1.1 * (0.014 >= abs(y - s) ? 1.0 : 0.0) * (0.620 >= abs(p) ? 1.0 : 0.0) * (0.0 >= sin(48.0 * p) ? 1.0 : 0.0) + 1.5 * (0.009 >= standLine(p, y, 0.716, 0.412, 0.716, 0.412) ? 1.0 : 0.0) + 1.2 * (0.006 >= min(standLine(p, y, 0.776, 0.400, 0.830, 0.384), standLine(p, y, 0.830, 0.384, 0.850, 0.400)) ? 1.0 : 0.0) + 1.0 * (0.007 >= min(standLine(p, y, -0.100, 0.560, 0.000, 0.500), standLine(p, y, -0.060, 0.600, 0.050, 0.540)) ? 1.0 : 0.0) + 1.0 * (0.007 >= min(standLine(p, y, -0.160, 0.220, -0.110, 0.250), min(standLine(p, y, 0.000, 0.220, 0.000, 0.260), standLine(p, y, 0.140, 0.220, 0.100, 0.250))) ? 1.0 : 0.0);
        }
        else if (kind < 325.5)
        {
            // An elephant on tiptoe with his shoes in his hand, and a mouse who is asleep
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.260, y - 0.520, 0.240, 0.270), min(standOval(p + 0.120, y - 0.860, 0.150, 0.140), standOval(p + 0.260, y - 0.850, 0.130, 0.170)));
            q = min(q, min(min(standLine(p, y, -0.380, 0.320, -0.440, 0.120) - 0.066, max(max(0.000 * p + 1.000 * y - 0.120, 0.984 * p - 0.179 * y + 0.395), 0.0 - 0.740 * p - 0.673 * y - 0.289)), min(standLine(p, y, -0.140, 0.320, 0.040, 0.200) - 0.066, min(standLine(p, y, 0.040, 0.200, 0.080, 0.120) - 0.054, max(max(0.0 - 0.091 * p + 0.996 * y - 0.107, 0.981 * p + 0.196 * y - 0.161), 0.0 - 0.569 * p - 0.822 * y + 0.108)))));
            q = min(q, min(min(standLine(p, y, 0.000, 0.820, 0.100, 0.740), standLine(p, y, 0.100, 0.740, 0.090, 0.620)) - 0.042, min(standLine(p, y, 0.090, 0.620, 0.170, 0.590) - 0.030, standLine(p, y, -0.480, 0.500, -0.570, 0.560) - 0.010)));
            q = min(q, min(standLine(p, y, -0.180, 0.620, 0.060, 0.480) - 0.046, min(standLine(p, y, 0.060, 0.480, 0.060, 0.400) - 0.008, standLine(p, y, 0.030, 0.380, 0.150, 0.350) - 0.032)));
            float v = min(max(abs(p - 0.660) - 0.280, abs(y - 0.110) - 0.056), max(min(abs(p - 0.400), abs(p - 0.920)) - 0.026, abs(y - 0.130) - 0.130));
            v = min(v, min(standOval(p - 0.720, y - 0.180, 0.200, 0.070), standOval(p - 0.480, y - 0.200, 0.070, 0.036)));
            float t = min(min(standOval(p - 0.490, y - 0.254, 0.070, 0.050), standLine(p, y, 0.560, 0.300, 0.560, 0.300) - 0.040), max(abs(p + 0.860) - 0.120, abs(y - 0.500) - 0.500));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.013 >= standLine(p, y, -0.060, 0.900, -0.060, 0.900) ? 1.0 : 0.0) + 1.1 * (0.007 >= abs(standOval(p + 0.270, y - 0.850, 0.090, 0.124)) ? 1.0 : 0.0) * (-0.200 >= p ? 1.0 : 0.0) + 1.2 * (0.012 >= standLine(p, y, 0.000, 0.770, 0.060, 0.700) ? 1.0 : 0.0) + 1.1 * (0.006 >= standLine(p, y, 0.460, 0.264, 0.500, 0.258) ? 1.0 : 0.0) + 1.3 * (0.009 >= min(min(min(standLine(p, y, 0.420, 0.420, 0.500, 0.420), standLine(p, y, 0.500, 0.420, 0.420, 0.340)), standLine(p, y, 0.420, 0.340, 0.500, 0.340)), min(min(standLine(p, y, 0.560, 0.600, 0.670, 0.600), standLine(p, y, 0.670, 0.600, 0.560, 0.480)), standLine(p, y, 0.560, 0.480, 0.670, 0.480))) ? 1.0 : 0.0) + 1.0 * (0.006 >= abs(max(abs(p + 0.860) - 0.080, abs(y - 0.520) - 0.400)) ? 1.0 : 0.0) + 1.3 * (0.014 >= standLine(p, y, -0.790, 0.480, -0.790, 0.480) ? 1.0 : 0.0) + 1.0 * (0.004 >= max(abs(p - 0.720) - 0.140, abs(y - 0.190 + 0.020 * sin(30.0 * p)) - 0.004) ? 1.0 : 0.0);
        }
        else if (kind < 326.5)
        {
            // A vampire at the dentist's, and the dentist, who has a mirror
            float p = b < 0.5 ? x : -x;
            float q = min(standLine(p, y, -0.560, 0.700, -0.340, 0.360) - 0.050, min(standLine(p, y, -0.340, 0.350, 0.080, 0.330) - 0.050, standLine(p, y, 0.080, 0.330, 0.240, 0.140) - 0.040));
            q = min(q, min(max(abs(p + 0.160) - 0.040, abs(y - 0.170) - 0.150), max(abs(p + 0.160) - 0.180, abs(y - 0.020) - 0.020)));
            float v = min(standLine(p, y, -0.400, 0.620, -0.240, 0.440) - 0.090, min(standOval(p + 0.420, y - 0.800, 0.092, 0.110), min(standLine(p, y, -0.240, 0.430, 0.040, 0.450) - 0.056, standLine(p, y, 0.040, 0.450, 0.200, 0.220) - 0.044)));
            v = min(v, min(min(max(max(0.0 - 0.275 * p - 0.962 * y + 0.536, 0.793 * p + 0.610 * y - 0.117), 0.0 - 0.965 * p - 0.263 * y - 0.298), max(max(0.316 * p - 0.949 * y + 0.702, 0.962 * p - 0.275 * y + 0.464), 0.0 - 0.747 * p + 0.664 * y - 0.713)), min(standLine(p, y, 0.200, 0.210, 0.300, 0.230) - 0.030, max(max(0.659 * p + 0.753 * y - 0.119, 0.646 * p - 0.763 * y + 0.514), 0.0 - 0.964 * p + 0.268 * y - 0.593))));
            float t = min(standOval(p - 0.500, y - 0.860, 0.080, 0.094), min(max(max(0.0 - 0.960 * p + 0.281 * y + 0.260, 0.000 * p - 1.000 * y + 0.200), 0.950 * p + 0.311 * y - 0.718), min(standLine(p, y, 0.440, 0.660, 0.140, 0.720) - 0.034, standLine(p, y, 0.560, 0.660, 0.660, 0.460) - 0.034)));
            t = min(t, min(min(standLine(p, y, 0.440, 0.200, 0.430, 0.020), standLine(p, y, 0.580, 0.200, 0.590, 0.020)) - 0.028, min(standLine(p, y, 0.140, 0.720, -0.200, 0.790) - 0.009, standLine(p, y, 0.660, 0.450, 0.720, 0.600) - 0.009)));
            t = min(t, min(max(abs(p - 0.900) - 0.060, abs(y - 0.260) - 0.260), standOval(p - 0.900, y - 0.540, 0.090, 0.040)));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.011 >= min(standLine(p, y, -0.390, 0.836, -0.390, 0.836), standLine(p, y, -0.450, 0.836, -0.450, 0.836)) ? 1.0 : 0.0) + 1.2 * (0.006 >= abs(standOval(p + 0.410, y - 0.756, 0.040, 0.026)) ? 1.0 : 0.0) + 1.6 * (0.0 >= min(max(max(0.000 * p + 1.000 * y - 0.774, 0.983 * p - 0.182 * y + 0.560), 0.0 - 0.983 * p - 0.182 * y - 0.298), max(max(0.000 * p + 1.000 * y - 0.774, 0.983 * p - 0.182 * y + 0.511), 0.0 - 0.983 * p - 0.182 * y - 0.248)) ? 1.0 : 0.0) + 1.5 * (0.008 >= abs(standOval(p + 0.230, y - 0.800, 0.036, 0.036)) ? 1.0 : 0.0) + 1.2 * (0.010 >= standLine(p, y, 0.440, 0.880, 0.560, 0.880) ? 1.0 : 0.0) + 1.3 * (0.007 >= abs(standOval(p - 0.500, y - 0.950, 0.036, 0.036)) ? 1.0 : 0.0) + 1.2 * (0.008 >= standLine(p, y, 0.450, 0.810, 0.530, 0.810) ? 1.0 : 0.0) + 1.1 * (0.006 >= standLine(p, y, -0.500, 0.660, -0.280, 0.400) ? 1.0 : 0.0) + 1.1 * (0.007 >= min(standLine(p, y, 0.720, 0.600, 0.750, 0.620), standLine(p, y, 0.720, 0.600, 0.700, 0.630)) ? 1.0 : 0.0) + 1.0 * (0.0 >= standOval(p - 0.900, y - 0.540, 0.060, 0.016) ? 1.0 : 0.0) + 1.0 * (0.0 >= max(abs(p + 0.020) - 0.110, abs(y - 0.970) - 0.016) ? 1.0 : 0.0);
        }
        else if (kind < 327.5)
        {
            // Two giraffes who have got into a knot, and a sailor who is thinking
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p + 0.560, y - 0.360, 0.200, 0.130), min(min(standLine(p, y, -0.700, 0.280, -0.720, 0.010), standLine(p, y, -0.620, 0.260, -0.610, 0.010)), min(standLine(p, y, -0.480, 0.260, -0.480, 0.010), standLine(p, y, -0.420, 0.300, -0.400, 0.010))) - 0.022);
            q = min(q, min(min(standLine(p, y, -0.420, 0.420, -0.200, 0.660), standLine(p, y, -0.200, 0.660, 0.140, 0.640)), min(standLine(p, y, 0.140, 0.640, 0.180, 0.800), standLine(p, y, 0.180, 0.800, -0.060, 0.840))) - 0.036);
            q = min(q, min(min(standLine(p, y, -0.060, 0.840, -0.240, 0.960) - 0.034, standLine(p, y, -0.240, 0.980, -0.340, 0.940) - 0.036), standLine(p, y, -0.740, 0.420, -0.800, 0.240) - 0.010));
            float v = min(standOval(p - 0.540, y - 0.360, 0.200, 0.130), min(min(standLine(p, y, 0.680, 0.280, 0.700, 0.010), standLine(p, y, 0.600, 0.260, 0.590, 0.010)), min(standLine(p, y, 0.460, 0.260, 0.460, 0.010), standLine(p, y, 0.400, 0.300, 0.380, 0.010))) - 0.022);
            v = min(v, min(min(standLine(p, y, 0.400, 0.420, 0.180, 0.560), standLine(p, y, 0.180, 0.560, -0.080, 0.560)), min(standLine(p, y, -0.080, 0.560, -0.120, 0.760), standLine(p, y, -0.120, 0.760, 0.060, 0.740))) - 0.036);
            v = min(v, min(min(standLine(p, y, 0.060, 0.740, 0.300, 0.940) - 0.034, standLine(p, y, 0.300, 0.970, 0.400, 0.930) - 0.036), standLine(p, y, 0.720, 0.420, 0.780, 0.240) - 0.010));
            float t = min(min(standLine(p, y, 0.940, 0.420, 0.940, 0.420) - 0.056, max(abs(p - 0.940) - 0.066, abs(y - 0.486) - 0.018)), min(standLine(p, y, 0.940, 0.310, 0.940, 0.200) - 0.056, min(min(standLine(p, y, 0.920, 0.180, 0.910, 0.020), standLine(p, y, 0.960, 0.180, 0.980, 0.020)) - 0.023, min(standLine(p, y, 0.900, 0.310, 0.850, 0.240), standLine(p, y, 0.850, 0.240, 0.890, 0.380)) - 0.017)));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.012 >= min(standLine(p, y, -0.270, 1.000, -0.270, 1.000), standLine(p, y, 0.330, 0.990, 0.330, 0.990)) ? 1.0 : 0.0) + 1.2 * (0.009 >= min(min(standLine(p, y, -0.220, 1.000, -0.210, 1.050), standLine(p, y, -0.260, 1.010, -0.260, 1.060)), min(standLine(p, y, 0.280, 0.990, 0.270, 1.040), standLine(p, y, 0.320, 1.000, 0.320, 1.050))) ? 1.0 : 0.0) + 1.1 * (0.020 >= min(min(standLine(p, y, -0.640, 0.400, -0.640, 0.400), standLine(p, y, -0.540, 0.330, -0.540, 0.330)), min(standLine(p, y, -0.460, 0.400, -0.460, 0.400), standLine(p, y, -0.300, 0.550, -0.300, 0.550))) ? 1.0 : 0.0) + 1.1 * (0.020 >= min(min(standLine(p, y, 0.620, 0.400, 0.620, 0.400), standLine(p, y, 0.520, 0.330, 0.520, 0.330)), min(standLine(p, y, 0.440, 0.400, 0.440, 0.400), standLine(p, y, 0.300, 0.490, 0.300, 0.490))) ? 1.0 : 0.0) + 1.1 * (0.017 >= min(min(standLine(p, y, -0.080, 0.662, -0.080, 0.662), standLine(p, y, 0.060, 0.650, 0.060, 0.650)), min(standLine(p, y, 0.040, 0.560, 0.040, 0.560), standLine(p, y, 0.060, 0.822, 0.060, 0.822))) ? 1.0 : 0.0) + 1.2 * (0.007 >= standLine(p, y, 0.890, 0.486, 0.990, 0.486) ? 1.0 : 0.0) + 1.1 * (0.007 >= min(standLine(p, y, 0.890, 0.300, 0.990, 0.300), min(standLine(p, y, 0.890, 0.260, 0.990, 0.260), standLine(p, y, 0.890, 0.220, 0.990, 0.220))) ? 1.0 : 0.0);
        }
        else if (kind < 328.5)
        {
            // A hedgehog who would like a balloon, and the man who sells them, who has seen him
            float p = b < 0.5 ? x : -x;
            float q = min(max(standOval(p + 0.560, y - 0.080, 0.300, 0.300 + 0.030 * sin(40.0 * p)), 0.050 - y), min(max(max(0.0 - 1.000 * p + 0.000 * y - 0.300, 0.196 * p - 0.981 * y + 0.118), 0.545 * p + 0.838 * y - 0.029), min(standLine(p, y, -0.680, 0.060, -0.680, 0.010), standLine(p, y, -0.400, 0.060, -0.400, 0.010)) - 0.024));
            float v = min(min(standLine(p, y, 0.400, 0.480, 0.400, 0.480) - 0.064, max(abs(p - 0.400) - 0.110, abs(y - 0.540) - 0.012)), min(max(abs(p - 0.400) - 0.060, abs(y - 0.590) - 0.050), standLine(p, y, 0.410, 0.360, 0.430, 0.220) - 0.074));
            v = min(v, min(min(standLine(p, y, 0.400, 0.200, 0.360, 0.020), standLine(p, y, 0.460, 0.200, 0.520, 0.020)) - 0.028, min(standLine(p, y, 0.350, 0.370, 0.220, 0.420) - 0.022, min(standLine(p, y, 0.480, 0.370, 0.600, 0.460), standLine(p, y, 0.600, 0.460, 0.620, 0.540)) - 0.022)));
            float t = min(min(standOval(p - 0.480, y - 0.860, 0.090, 0.110), standOval(p - 0.660, y - 0.940, 0.090, 0.110)), min(standOval(p - 0.840, y - 0.840, 0.090, 0.110), standOval(p - 0.700, y - 0.720, 0.080, 0.100)));
            t = min(t, standOval(p + 0.080, y - 0.820, 0.090, 0.110));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.013 >= standLine(p, y, -0.260, 0.160, -0.260, 0.160) ? 1.0 : 0.0) + 1.4 * (0.018 >= standLine(p, y, -0.110, 0.104, -0.110, 0.104) ? 1.0 : 0.0) + 1.1 * (0.008 >= min(min(standLine(p, y, -0.760, 0.180, -0.820, 0.260), standLine(p, y, -0.660, 0.220, -0.700, 0.330)), min(standLine(p, y, -0.560, 0.230, -0.570, 0.340), min(standLine(p, y, -0.460, 0.220, -0.440, 0.330), standLine(p, y, -0.640, 0.110, -0.700, 0.190)))) ? 1.0 : 0.0) + 1.0 * (0.005 >= min(min(standLine(p, y, 0.620, 0.540, 0.480, 0.750), standLine(p, y, 0.620, 0.540, 0.660, 0.830)), min(standLine(p, y, 0.620, 0.540, 0.830, 0.730), standLine(p, y, 0.620, 0.540, 0.690, 0.620))) ? 1.0 : 0.0) + 1.0 * (0.005 >= min(standLine(p, y, -0.080, 0.710, -0.050, 0.600), standLine(p, y, -0.050, 0.600, -0.100, 0.500)) ? 1.0 : 0.0) + 1.2 * (0.007 >= min(min(abs(standOval(p - 0.480, y - 0.860, 0.064, 0.084)), abs(standOval(p - 0.660, y - 0.940, 0.064, 0.084))), min(abs(standOval(p - 0.840, y - 0.840, 0.064, 0.084)), min(abs(standOval(p - 0.700, y - 0.720, 0.054, 0.074)), abs(standOval(p + 0.080, y - 0.820, 0.064, 0.084))))) ? 1.0 : 0.0) + 1.2 * (0.010 >= min(standLine(p, y, 0.370, 0.496, 0.370, 0.496), standLine(p, y, 0.420, 0.496, 0.420, 0.496)) ? 1.0 : 0.0) + 1.1 * (0.006 >= abs(standOval(p - 0.390, y - 0.450, 0.014, 0.018)) ? 1.0 : 0.0);
        }
        else if (kind < 329.5)
        {
            // A bull at the ironing, and the red cloth, which has to look right for tonight
            float p = b < 0.5 ? x : -x;
            float q = min(standLine(p, y, -0.500, 0.340, -0.480, 0.620) - 0.140, min(standOval(p + 0.420, y - 0.850, 0.110, 0.120), standOval(p + 0.330, y - 0.800, 0.080, 0.060)));
            q = min(q, min(min(standLine(p, y, -0.560, 0.200, -0.570, 0.030), standLine(p, y, -0.430, 0.200, -0.420, 0.030)) - 0.050, min(min(standLine(p, y, -0.500, 0.930, -0.600, 0.970), standLine(p, y, -0.600, 0.970, -0.590, 1.050)), min(standLine(p, y, -0.350, 0.940, -0.250, 0.980), standLine(p, y, -0.250, 0.980, -0.270, 1.050))) - 0.018));
            q = min(q, min(min(standLine(p, y, -0.400, 0.640, -0.200, 0.520), standLine(p, y, -0.200, 0.520, 0.000, 0.600)) - 0.046, min(min(standLine(p, y, -0.620, 0.340, -0.780, 0.300), standLine(p, y, -0.780, 0.300, -0.800, 0.160)) - 0.011, standOval(p + 0.804, y - 0.130, 0.024, 0.046))));
            float v = min(max(abs(p - 0.260) - 0.460, abs(y - 0.460) - 0.022), min(min(standLine(p, y, -0.020, 0.440, 0.440, 0.020), standLine(p, y, 0.460, 0.440, 0.020, 0.020)) - 0.015, max(abs(p - 0.230) - 0.240, abs(y - 0.012) - 0.012)));
            v = min(v, max(abs(p - 0.400) - 0.170, abs(y - 0.330 + 0.020 * sin(24.0 * p)) - 0.130));
            float t = min(max(max(0.000 * p - 1.000 * y + 0.490, 0.447 * p + 0.894 * y - 0.505), 0.0 - 0.981 * p + 0.196 * y - 0.165), min(standLine(p, y, -0.050, 0.620, 0.070, 0.620) - 0.012, max(abs(p - 0.850) - 0.016, abs(y - 0.420) - 0.420)));
            t = min(t, min(max(abs(p - 0.850) - 0.100, abs(y - 0.012) - 0.012), min(standOval(p - 0.850, y - 0.850, 0.150, 0.030), max(abs(p - 0.850) - 0.074, abs(y - 0.900) - 0.044))));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.013 >= standLine(p, y, -0.390, 0.880, -0.390, 0.880) ? 1.0 : 0.0) + 1.4 * (0.008 >= abs(standOval(p + 0.280, y - 0.770, 0.026, 0.030)) ? 1.0 : 0.0) + 1.2 * (0.006 >= abs(max(abs(p - 0.400) - 0.148, abs(y - 0.330 + 0.020 * sin(24.0 * p)) - 0.108)) ? 1.0 : 0.0) + 1.0 * (0.005 >= min(standLine(p, y, 0.320, 0.420, 0.310, 0.230), min(standLine(p, y, 0.400, 0.420, 0.400, 0.230), standLine(p, y, 0.480, 0.420, 0.490, 0.230))) ? 1.0 : 0.0) + 1.2 * (0.008 >= min(min(standLine(p, y, 0.180, 0.520, 0.240, 0.580), standLine(p, y, 0.240, 0.580, 0.200, 0.640)), min(standLine(p, y, 0.280, 0.540, 0.340, 0.610), standLine(p, y, 0.340, 0.610, 0.300, 0.680))) ? 1.0 : 0.0) + 1.0 * (0.007 >= standLine(p, y, -0.040, 0.510, 0.100, 0.510) ? 1.0 : 0.0) + 1.1 * (0.008 >= standLine(p, y, 0.780, 0.880, 0.920, 0.880) ? 1.0 : 0.0) + 1.1 * (0.0 >= max(abs(p + 0.490) - 0.150, abs(y - 0.440) - 0.007) ? 1.0 : 0.0) + 1.0 * (0.006 >= min(standLine(p, y, -0.500, 0.420, -0.560, 0.340), standLine(p, y, -0.480, 0.420, -0.440, 0.330)) ? 1.0 : 0.0);
        }
        else if (kind < 330.5)
        {
            // A snail at the pump, filling up
            float p = b < 0.5 ? x : -x;
            float q = min(standOval(p - 0.360, y - 0.400, 0.330, 0.330), min(min(standLine(p, y, 0.760, 0.070, -0.100, 0.080), standLine(p, y, -0.100, 0.080, -0.240, 0.260)) - 0.070, standLine(p, y, -0.240, 0.260, -0.240, 0.440) - 0.072));
            q = min(q, min(min(standLine(p, y, -0.270, 0.500, -0.330, 0.700), standLine(p, y, -0.210, 0.500, -0.180, 0.710)) - 0.012, min(standLine(p, y, -0.330, 0.710, -0.330, 0.710), standLine(p, y, -0.180, 0.720, -0.180, 0.720)) - 0.028));
            float v = min(max(abs(p + 0.800) - 0.150, abs(y - 0.350) - 0.350), min(standOval(p + 0.800, y - 0.850, 0.130, 0.130), max(abs(p + 0.800) - 0.190, abs(y - 0.020) - 0.020)));
            float t = min(min(standLine(p, y, -0.650, 0.460, -0.560, 0.180), min(standLine(p, y, -0.560, 0.180, -0.420, 0.160), standLine(p, y, -0.420, 0.160, -0.160, 0.820))) - 0.012, min(standLine(p, y, -0.160, 0.820, 0.140, 0.860) - 0.012, standLine(p, y, 0.140, 0.860, 0.200, 0.720) - 0.026));
            t = min(t, min(max(abs(p - 0.920) - 0.012, abs(y - 0.340) - 0.340), max(abs(p - 0.900) - 0.110, abs(y - 0.740) - 0.070)));
            d = min(min(q, v), t);
            a = atan2(y - 0.400, p - 0.360);
            s = sqrt((p - 0.360) * (p - 0.360) + (y - 0.400) * (y - 0.400));
            lamp = 1.1 * (0.200 >= abs(sin(0.5 * a + 30.0 * s)) ? 1.0 : 0.0) * (0.290 >= s ? 1.0 : 0.0) * (s >= 0.020 ? 1.0 : 0.0) + 1.4 * (0.012 >= min(standLine(p, y, -0.330, 0.712, -0.330, 0.712), standLine(p, y, -0.180, 0.722, -0.180, 0.722)) ? 1.0 : 0.0) + 1.1 * (0.007 >= standLine(p, y, -0.300, 0.380, -0.250, 0.366) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p + 0.800) - 0.110, abs(y - 0.560) - 0.070) ? 1.0 : 0.0) * (abs(y - 0.560) >= 0.018 ? 1.0 : 0.0) + 1.0 * (0.006 >= abs(max(abs(p + 0.800) - 0.100, abs(y - 0.250) - 0.160)) ? 1.0 : 0.0) + 1.3 * (0.010 >= abs(standOval(p + 0.800, y - 0.850, 0.094, 0.094)) ? 1.0 : 0.0) + 1.2 * (0.012 >= min(standLine(p, y, -0.850, 0.850, -0.750, 0.850), standLine(p, y, -0.800, 0.800, -0.800, 0.900)) ? 1.0 : 0.0) + 1.1 * (0.008 >= min(standLine(p, y, 0.840, 0.760, 0.960, 0.760), standLine(p, y, 0.840, 0.720, 0.920, 0.720)) ? 1.0 : 0.0) + 1.0 * (0.006 >= standLine(p, y, 0.140, 0.040, 0.700, 0.040) ? 1.0 : 0.0);
        }
        else if (kind < 331.5)
        {
            // A machine with a claw, and a bear who has nearly got one
            float p = b < 0.5 ? x : -x;
            float q = min(max(abs(p - 0.300) - 0.420, abs(y - 0.180) - 0.180), min(max(abs(p - 0.300) - 0.440, abs(y - 0.990) - 0.050), max(min(abs(p + 0.110), abs(p - 0.710)) - 0.012, abs(y - 0.660) - 0.300)));
            float v = min(standOval(p + 0.560, y - 0.330, 0.180, 0.240), min(standOval(p + 0.500, y - 0.680, 0.130, 0.120), min(standLine(p, y, -0.600, 0.780, -0.600, 0.780), standLine(p, y, -0.430, 0.790, -0.430, 0.790)) - 0.044));
            v = min(v, min(min(standLine(p, y, -0.640, 0.140, -0.660, 0.040), standLine(p, y, -0.480, 0.140, -0.470, 0.040)) - 0.060, min(standLine(p, y, -0.440, 0.460, -0.180, 0.420) - 0.044, min(standLine(p, y, -0.170, 0.360, -0.170, 0.440) - 0.012, standLine(p, y, -0.170, 0.460, -0.170, 0.460) - 0.026))));
            float t = min(standLine(p, y, 0.300, 0.940, 0.300, 0.820) - 0.010, min(min(standLine(p, y, 0.300, 0.820, 0.210, 0.760), standLine(p, y, 0.210, 0.760, 0.250, 0.680)), min(standLine(p, y, 0.300, 0.820, 0.390, 0.760), standLine(p, y, 0.390, 0.760, 0.350, 0.680))) - 0.013);
            t = min(t, min(min(standLine(p, y, 0.300, 0.710, 0.300, 0.710) - 0.040, standLine(p, y, 0.300, 0.640, 0.300, 0.580) - 0.034), min(min(standLine(p, y, 0.290, 0.560, 0.270, 0.480), standLine(p, y, 0.310, 0.560, 0.340, 0.490)) - 0.015, min(standLine(p, y, 0.280, 0.650, 0.200, 0.600), standLine(p, y, 0.320, 0.650, 0.400, 0.600)) - 0.012)));
            t = min(t, min(min(standLine(p, y, 0.000, 0.440, 0.000, 0.440), min(standLine(p, y, 0.150, 0.420, 0.150, 0.420), min(standLine(p, y, 0.460, 0.430, 0.460, 0.430), standLine(p, y, 0.600, 0.450, 0.600, 0.450)))) - 0.040, min(standLine(p, y, 0.000, 0.360, 0.000, 0.350), standLine(p, y, 0.600, 0.360, 0.600, 0.350)) - 0.040));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.012 >= min(standLine(p, y, -0.450, 0.710, -0.450, 0.710), standLine(p, y, -0.530, 0.710, -0.530, 0.710)) ? 1.0 : 0.0) + 1.2 * (0.0 >= standOval(p + 0.450, y - 0.660, 0.024, 0.016) ? 1.0 : 0.0) + 1.0 * (0.005 >= abs(standOval(p + 0.470, y - 0.646, 0.060, 0.040)) ? 1.0 : 0.0) + 1.3 * (0.018 >= abs(y - 0.990) ? 1.0 : 0.0) * (0.400 >= abs(p - 0.300) ? 1.0 : 0.0) * (0.0 >= sin(60.0 * p) ? 1.0 : 0.0) + 1.0 * (0.006 >= abs(max(abs(p - 0.300) - 0.390, abs(y - 0.655) - 0.275)) ? 1.0 : 0.0) + 1.2 * (0.007 >= abs(max(abs(p - 0.500) - 0.110, abs(y - 0.160) - 0.090)) ? 1.0 : 0.0) + 1.2 * (0.0 >= max(abs(p - 0.080) - 0.080, abs(y - 0.240) - 0.030) ? 1.0 : 0.0) + 1.1 * (0.007 >= min(min(standLine(p, y, 0.287, 0.716, 0.287, 0.716), standLine(p, y, 0.313, 0.716, 0.313, 0.716)), min(min(standLine(p, y, -0.012, 0.446, -0.012, 0.446), standLine(p, y, 0.014, 0.446, 0.014, 0.446)), min(standLine(p, y, 0.588, 0.456, 0.588, 0.456), standLine(p, y, 0.614, 0.456, 0.614, 0.456)))) ? 1.0 : 0.0) + 1.1 * (0.007 >= min(min(standLine(p, y, 0.138, 0.426, 0.138, 0.426), standLine(p, y, 0.164, 0.426, 0.164, 0.426)), min(standLine(p, y, 0.448, 0.436, 0.448, 0.436), standLine(p, y, 0.474, 0.436, 0.474, 0.436))) ? 1.0 : 0.0);
        }
        else if (kind < 332.5)
        {
            // Somebody reading in the street, by the light of a fish
            float p = b < 0.5 ? x : -x;
            float q = max(standOval(p - 0.340, y - 0.640, 0.400, 0.300), -max(max(0.0 - 1.000 * p + 0.000 * y - 0.200, 0.316 * p - 0.949 * y + 0.500), 0.316 * p + 0.949 * y - 0.601));
            q = min(q, min(max(max(0.0 - 0.646 * p + 0.763 * y - 0.049, 1.000 * p + 0.000 * y - 0.940), 0.0 - 0.646 * p - 0.763 * y + 0.928), min(max(max(0.0 - 0.062 * p - 0.998 * y + 0.913, 0.970 * p + 0.243 * y - 0.757), 0.0 - 0.447 * p + 0.894 * y - 0.698), max(max(0.000 * p + 1.000 * y - 0.380, 1.000 * p + 0.000 * y - 0.480), 0.0 - 0.585 * p - 0.811 * y + 0.484))));
            q = min(q, min(min(standLine(p, y, 0.200, 0.900, 0.060, 1.040), standLine(p, y, 0.060, 1.040, -0.280, 1.020)), standLine(p, y, -0.280, 1.020, -0.440, 0.860)) - 0.014);
            float v = min(min(standLine(p, y, -0.560, 0.480, -0.560, 0.480) - 0.060, max(abs(p + 0.560) - 0.100, abs(y - 0.532) - 0.012)), min(standLine(p, y, -0.580, 0.360, -0.590, 0.220) - 0.070, min(standLine(p, y, -0.610, 0.200, -0.620, 0.020), standLine(p, y, -0.560, 0.200, -0.540, 0.020)) - 0.027));
            v = min(v, min(standLine(p, y, -0.560, 0.370, -0.440, 0.330) - 0.022, min(max(max(0.936 * p + 0.351 * y + 0.257, 0.0 - 0.243 * p - 0.970 * y + 0.179), 0.0 - 0.990 * p + 0.141 * y - 0.498), standOval(p + 0.550, y - 0.560, 0.064, 0.044))));
            float t = min(max(abs(p + 0.900) - 0.090, abs(y - 0.110) - 0.110), standOval(p + 0.900, y - 0.220, 0.110, 0.030));
            d = min(min(q, v), t);
            lamp = 1.7 * (0.0 >= standOval(p + 0.450, y - 0.820, 0.050, 0.060) ? 1.0 : 0.0) + 1.0 * (0.008 >= min(min(standLine(p, y, -0.540, 0.780, -0.600, 0.750), standLine(p, y, -0.360, 0.780, -0.300, 0.750)), min(standLine(p, y, -0.490, 0.720, -0.520, 0.660), standLine(p, y, -0.410, 0.720, -0.380, 0.660))) ? 1.0 : 0.0) + 1.4 * (0.010 >= abs(standOval(p - 0.200, y - 0.760, 0.050, 0.050)) ? 1.0 : 0.0) + 1.5 * (0.014 >= standLine(p, y, 0.190, 0.756, 0.190, 0.756) ? 1.0 : 0.0) + 1.5 * (0.0 >= min(min(max(max(0.330 * p + 0.944 * y - 0.597, 0.957 * p - 0.290 * y + 0.162), 0.0 - 0.970 * p - 0.243 * y + 0.136), max(max(0.330 * p + 0.944 * y - 0.600, 0.910 * p - 0.414 * y + 0.168), 0.0 - 0.945 * p - 0.326 * y + 0.249)), min(max(max(0.371 * p - 0.928 * y + 0.483, 0.955 * p + 0.296 * y - 0.186), 0.0 - 0.959 * p + 0.285 * y - 0.157), max(max(0.316 * p - 0.949 * y + 0.495, 0.954 * p + 0.301 * y - 0.252), 0.0 - 0.936 * p + 0.351 * y - 0.134))) ? 1.0 : 0.0) + 1.1 * (0.008 >= min(standLine(p, y, 0.360, 0.700, 0.420, 0.620), min(standLine(p, y, 0.420, 0.620, 0.360, 0.540), standLine(p, y, 0.480, 0.700, 0.540, 0.620))) ? 1.0 : 0.0) + 1.0 * (0.007 >= min(standLine(p, y, 0.760, 0.660, 0.900, 0.760), standLine(p, y, 0.760, 0.620, 0.900, 0.520)) ? 1.0 : 0.0) + 1.3 * (0.008 >= min(standLine(p, y, -0.440, 0.440, -0.380, 0.280), standLine(p, y, -0.530, 0.490, -0.500, 0.486)) ? 1.0 : 0.0);
        }
        else if (kind < 333.5)
        {
            // A wolf up on a hill, howling at a street lamp, and the moon, which has seen
            float p = b < 0.5 ? x : -x;
            float q = min(max(standOval(p + 0.360, y, 0.560, 0.260), -y), min(standLine(p, y, -0.480, 0.330, -0.300, 0.560) - 0.110, min(standLine(p, y, -0.300, 0.600, -0.240, 0.740) - 0.074, standLine(p, y, -0.220, 0.770, -0.100, 0.920) - 0.044)));
            q = min(q, min(max(max(0.614 * p - 0.789 * y + 0.784, 0.333 * p + 0.943 * y - 0.713), 0.0 - 0.852 * p - 0.524 * y + 0.143), min(standLine(p, y, -0.200, 0.750, -0.060, 0.820) - 0.024, min(standLine(p, y, -0.240, 0.500, -0.200, 0.250), standLine(p, y, -0.320, 0.460, -0.300, 0.250)) - 0.032)));
            q = min(q, min(min(standLine(p, y, -0.560, 0.300, -0.720, 0.260), standLine(p, y, -0.720, 0.260, -0.840, 0.330)) - 0.040, standLine(p, y, -0.480, 0.260, -0.400, 0.260) - 0.030));
            float v = min(max(abs(p - 0.420) - 0.018, abs(y - 0.400) - 0.400), min(max(abs(p - 0.420) - 0.060, abs(y - 0.030) - 0.030), min(max(abs(p - 0.420) - 0.090, abs(y - 0.810) - 0.012), max(max(0.000 * p - 1.000 * y + 0.990, 0.537 * p + 0.844 * y - 1.120), 0.0 - 0.537 * p + 0.844 * y - 0.669))));
            v = min(v, min(min(standLine(p, y, 0.350, 0.820, 0.320, 0.980), standLine(p, y, 0.490, 0.820, 0.520, 0.980)) - 0.009, standLine(p, y, 0.340, 0.700, 0.500, 0.700) - 0.012));
            float t = standOval(p - 0.830, y - 0.620, 0.130, 0.130);
            d = min(min(q, v), t);
            lamp = 1.6 * (0.0 >= standOval(p - 0.420, y - 0.890, 0.050, 0.064) ? 1.0 : 0.0) + 1.0 * (0.008 >= min(min(standLine(p, y, 0.240, 0.900, 0.180, 0.900), standLine(p, y, 0.600, 0.900, 0.660, 0.900)), min(standLine(p, y, 0.250, 0.800, 0.190, 0.760), min(standLine(p, y, 0.590, 0.800, 0.640, 0.760), standLine(p, y, 0.250, 1.000, 0.200, 1.040)))) ? 1.0 : 0.0) + 1.4 * (0.012 >= standLine(p, y, -0.200, 0.810, -0.200, 0.810) ? 1.0 : 0.0) + 1.2 * (0.009 >= min(min(standLine(p, y, -0.060, 0.980, -0.020, 1.040), standLine(p, y, 0.000, 0.940, 0.050, 0.980)), standLine(p, y, -0.120, 1.000, -0.120, 1.060)) ? 1.0 : 0.0) + 1.3 * (0.010 >= abs(standOval(p - 0.830, y - 0.620, 0.110, 0.110)) ? 1.0 : 0.0) + 1.3 * (0.015 >= min(standLine(p, y, 0.790, 0.650, 0.790, 0.650), standLine(p, y, 0.860, 0.650, 0.860, 0.650)) ? 1.0 : 0.0) + 1.2 * (0.008 >= min(standLine(p, y, 0.780, 0.560, 0.830, 0.576), standLine(p, y, 0.830, 0.576, 0.880, 0.560)) ? 1.0 : 0.0) + 1.1 * (0.007 >= min(standLine(p, y, 0.760, 0.700, 0.810, 0.684), standLine(p, y, 0.840, 0.684, 0.890, 0.700)) ? 1.0 : 0.0);
        }
        return float3(d, lamp, 0.0);
    }

    float3 standPart21(float kind, float x, float y, float a, float b)
    {
        float s = abs(x);
        float d = 9.0;
        float lamp = 0.0;
        if (kind < 334.5)
        {
            // A crocodile who is standing in for the letterbox, and somebody with a letter
            float p = b < 0.5 ? x : -x;
            float q = min(min(min(standLine(p, y, -0.400, 0.240, -0.400, 0.520) - 0.150, max(max(0.000 * p - 1.000 * y + 0.600, 0.651 * p - 0.759 * y + 0.612), 0.0 - 0.258 * p + 0.966 * y - 0.721)), min(standLine(p, y, -0.400, 0.700, -0.060, 0.960) - 0.050, standLine(p, y, -0.300, 0.660, 0.040, 0.720) - 0.050)), standLine(p, y, -0.440, 0.820, -0.440, 0.820) - 0.070);
            q = min(q, min(min(min(standLine(p, y, -0.500, 0.120, -0.520, 0.030) - 0.060, standLine(p, y, -0.320, 0.120, -0.280, 0.030) - 0.060), min(standLine(p, y, -0.520, 0.180, -0.760, 0.080) - 0.060, standLine(p, y, -0.760, 0.080, -0.960, 0.040) - 0.026)), standLine(p, y, -0.300, 0.460, -0.160, 0.400) - 0.030));
            float v = min(min(min(standOval(p - 0.560, y - 0.800, 0.075, 0.085), max(abs(p - 0.570) - 0.085, abs(y - 0.885) - 0.026)), min(standLine(p, y, 0.560, 0.620, 0.580, 0.400) - 0.090, standLine(p, y, 0.540, 0.360, 0.480, 0.030) - 0.032)), standLine(p, y, 0.620, 0.360, 0.700, 0.030) - 0.032);
            v = min(v, min(min(standLine(p, y, 0.520, 0.640, 0.340, 0.700), standLine(p, y, 0.340, 0.700, 0.200, 0.820)) - 0.026, standLine(p, y, 0.600, 0.620, 0.740, 0.480) - 0.026));
            float t = min(min(max(abs(p - 0.800) - 0.110, abs(y - 0.360) - 0.120), standLine(p, y, 0.740, 0.480, 0.580, 0.680) - 0.010), min(max(abs(p + 0.860) - 0.120, abs(y - 0.900) - 0.060), standLine(p, y, -0.860, 0.840, -0.860, 0.000) - 0.012));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.014 >= standLine(p, y, -0.440, 0.850, -0.440, 0.850) ? 1.0 : 0.0) + 1.2 * (0.007 >= min(min(min(standLine(p, y, -0.320, 0.800, -0.300, 0.750), standLine(p, y, -0.300, 0.750, -0.240, 0.820)), min(standLine(p, y, -0.240, 0.820, -0.220, 0.780), standLine(p, y, -0.220, 0.780, -0.160, 0.880))), min(standLine(p, y, -0.160, 0.880, -0.140, 0.830), standLine(p, y, -0.140, 0.830, -0.080, 0.920))) ? 1.0 : 0.0) + 1.2 * (0.007 >= min(min(min(standLine(p, y, -0.240, 0.700, -0.200, 0.750), standLine(p, y, -0.200, 0.750, -0.160, 0.710)), min(standLine(p, y, -0.160, 0.710, -0.120, 0.760), standLine(p, y, -0.120, 0.760, -0.080, 0.720))), standLine(p, y, -0.080, 0.720, -0.040, 0.760)) ? 1.0 : 0.0) + 1.5 * (0.009 >= abs(max(abs(p - 0.150) - 0.060, abs(y - 0.850) - 0.040)) ? 1.0 : 0.0) + 1.2 * (0.006 >= min(standLine(p, y, 0.100, 0.880, 0.150, 0.850), standLine(p, y, 0.150, 0.850, 0.200, 0.880)) ? 1.0 : 0.0) + 1.1 * (0.007 >= abs(max(abs(p + 0.400) - 0.090, abs(y - 0.440) - 0.100)) ? 1.0 : 0.0) + 1.0 * (0.006 >= min(min(standLine(p, y, -0.460, 0.480, -0.340, 0.480), standLine(p, y, -0.460, 0.440, -0.340, 0.440)), standLine(p, y, -0.460, 0.400, -0.340, 0.400)) ? 1.0 : 0.0) + 1.3 * (0.010 >= standLine(p, y, 0.500, 0.810, 0.500, 0.810) ? 1.0 : 0.0) + 1.0 * (0.007 >= abs(max(abs(p - 0.800) - 0.070, abs(y - 0.340) - 0.050)) ? 1.0 : 0.0) + 1.2 * (0.007 >= min(standLine(p, y, -0.950, 0.920, -0.770, 0.920), standLine(p, y, -0.950, 0.880, -0.820, 0.880)) ? 1.0 : 0.0);
        }
        else if (kind < 335.5)
        {
            // A whale at the bus stop, and an old lady who was there before him
            float p = b < 0.5 ? x : -x;
            float q = min(min(min(standOval(p + 0.220, y - 0.360, 0.460, 0.300), min(standLine(p, y, -0.620, 0.300, -0.860, 0.440), standLine(p, y, -0.860, 0.440, -0.880, 0.620)) - 0.060), min(max(max(0.0 - 0.707 * p - 0.707 * y - 0.212, 0.351 * p + 0.936 * y - 0.339), 0.986 * p + 0.164 * y + 0.773), max(max(0.707 * p - 0.707 * y + 1.032, 0.0 - 0.351 * p + 0.936 * y - 0.957), 0.0 - 0.986 * p + 0.164 * y - 0.963))), max(max(0.196 * p + 0.981 * y - 0.118, 0.447 * p - 0.894 * y + 0.045), 0.0 - 1.000 * p + 0.000 * y - 0.100));
            float v = min(min(min(standLine(p, y, 0.520, 0.440, 0.520, 0.440) - 0.070, standLine(p, y, 0.520, 0.320, 0.540, 0.160) - 0.080), min(max(abs(p - 0.530) - 0.090, abs(y - 0.050) - 0.050), standLine(p, y, 0.550, 0.520, 0.550, 0.520) - 0.036)), standLine(p, y, 0.480, 0.320, 0.400, 0.220) - 0.022);
            v = min(v, min(max(abs(p - 0.380) - 0.055, abs(y - 0.150) - 0.050), min(min(standLine(p, y, 0.340, 0.180, 0.340, 0.250), standLine(p, y, 0.340, 0.250, 0.420, 0.250)), standLine(p, y, 0.420, 0.250, 0.420, 0.180)) - 0.010));
            float t = min(min(standLine(p, y, 0.840, 0.000, 0.840, 1.000) - 0.016, standLine(p, y, 0.840, 0.940, 0.840, 0.940) - 0.085), max(abs(p - 0.880) - 0.075, abs(y - 0.560) - 0.130));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.016 >= standLine(p, y, 0.060, 0.420, 0.060, 0.420) ? 1.0 : 0.0) + 1.2 * (0.008 >= min(standLine(p, y, 0.230, 0.300, 0.120, 0.250), standLine(p, y, 0.120, 0.250, -0.020, 0.270)) ? 1.0 : 0.0) + 1.0 * (0.006 >= min(standLine(p, y, -0.100, 0.170, -0.440, 0.180), standLine(p, y, -0.020, 0.210, -0.500, 0.230)) ? 1.0 : 0.0) + 1.3 * (0.008 >= min(min(min(standLine(p, y, -0.200, 0.670, -0.200, 0.780), standLine(p, y, -0.200, 0.780, -0.280, 0.860)), standLine(p, y, -0.200, 0.780, -0.120, 0.860)), standLine(p, y, -0.200, 0.800, -0.200, 0.900)) ? 1.0 : 0.0) + 1.4 * (0.010 >= abs(standOval(p - 0.840, y - 0.940, 0.062, 0.062)) ? 1.0 : 0.0) + 1.2 * (0.007 >= standLine(p, y, 0.800, 0.940, 0.880, 0.940) ? 1.0 : 0.0) + 1.1 * (0.006 >= min(min(standLine(p, y, 0.830, 0.650, 0.930, 0.650), standLine(p, y, 0.830, 0.600, 0.930, 0.600)), min(standLine(p, y, 0.830, 0.550, 0.930, 0.550), standLine(p, y, 0.830, 0.500, 0.900, 0.500))) ? 1.0 : 0.0) + 1.2 * (0.009 >= min(standLine(p, y, 0.490, 0.450, 0.490, 0.450), standLine(p, y, 0.540, 0.450, 0.540, 0.450)) ? 1.0 : 0.0) + 1.1 * (0.006 >= abs(max(abs(p + 0.360) - 0.100, abs(y - 0.400) - 0.080)) ? 1.0 : 0.0) + 1.0 * (0.005 >= min(min(standLine(p, y, -0.440, 0.440, -0.300, 0.440), standLine(p, y, -0.440, 0.400, -0.300, 0.400)), standLine(p, y, -0.440, 0.360, -0.340, 0.360)) ? 1.0 : 0.0);
        }
        else if (kind < 336.5)
        {
            // A tug of war between an elephant and a mouse, and the mouse has got it
            float p = b < 0.5 ? x : -x;
            float q = min(min(min(standOval(p + 0.580, y - 0.420, 0.260, 0.220), standLine(p, y, -0.320, 0.580, -0.320, 0.580) - 0.130), min(standOval(p + 0.420, y - 0.600, 0.090, 0.140), min(standLine(p, y, -0.220, 0.540, -0.120, 0.420), standLine(p, y, -0.120, 0.420, -0.020, 0.440)) - 0.040)), standLine(p, y, -0.720, 0.280, -0.600, 0.050) - 0.060);
            q = min(q, min(min(standLine(p, y, -0.600, 0.260, -0.460, 0.050) - 0.060, standLine(p, y, -0.420, 0.280, -0.240, 0.060) - 0.060), min(standLine(p, y, -0.360, 0.320, -0.140, 0.080) - 0.056, standLine(p, y, -0.820, 0.460, -0.920, 0.340) - 0.010)));
            float v = min(min(min(standOval(p - 0.600, y - 0.150, 0.100, 0.080), standLine(p, y, 0.490, 0.240, 0.490, 0.240) - 0.050), min(standLine(p, y, 0.450, 0.310, 0.450, 0.310) - 0.036, standLine(p, y, 0.540, 0.310, 0.540, 0.310) - 0.036)), standLine(p, y, 0.660, 0.100, 0.800, 0.020) - 0.016);
            v = min(v, min(min(standLine(p, y, 0.620, 0.080, 0.740, 0.020) - 0.016, standLine(p, y, 0.540, 0.200, 0.420, 0.300) - 0.012), min(standLine(p, y, 0.700, 0.180, 0.860, 0.120), standLine(p, y, 0.860, 0.120, 0.940, 0.240)) - 0.009));
            float t = min(min(min(min(standLine(p, y, -0.040, 0.440, 0.180, 0.360), standLine(p, y, 0.180, 0.360, 0.420, 0.300)) - 0.014, max(abs(p - 0.180) - 0.012, abs(y - 0.440) - 0.100)), min(max(max(0.0 - 1.000 * p + 0.000 * y + 0.180, 0.316 * p - 0.949 * y + 0.379), 0.316 * p + 0.949 * y - 0.569), max(abs(p - 1.020) - 0.050, abs(y - 0.200) - 0.200))), standLine(p, y, 1.020, 0.460, 1.020, 0.460) - 0.050);
            d = min(min(q, v), t);
            lamp = 1.4 * (0.013 >= standLine(p, y, -0.270, 0.620, -0.270, 0.620) ? 1.0 : 0.0) + 1.1 * (0.007 >= abs(standOval(p + 0.420, y - 0.600, 0.060, 0.105)) ? 1.0 : 0.0) + 1.2 * (0.008 >= standLine(p, y, -0.330, 0.710, -0.240, 0.670) ? 1.0 : 0.0) + 1.3 * (0.010 >= standLine(p, y, 0.460, 0.250, 0.460, 0.250) ? 1.0 : 0.0) + 1.1 * (0.006 >= abs(standOval(p - 0.450, y - 0.310, 0.020, 0.020)) ? 1.0 : 0.0) + 1.1 * (0.006 >= abs(standOval(p - 0.540, y - 0.310, 0.020, 0.020)) ? 1.0 : 0.0) + 1.3 * (0.008 >= min(standLine(p, y, 0.020, 0.000, 0.020, 0.050), standLine(p, y, 0.340, 0.000, 0.340, 0.050)) ? 1.0 : 0.0) + 1.2 * (0.006 >= min(min(standLine(p, y, -0.160, 0.740, -0.080, 0.820), standLine(p, y, -0.100, 0.680, 0.000, 0.720)), standLine(p, y, -0.240, 0.780, -0.220, 0.880)) ? 1.0 : 0.0) + 1.2 * (0.009 >= min(standLine(p, y, 1.000, 0.470, 1.000, 0.470), standLine(p, y, 1.040, 0.470, 1.040, 0.470)) ? 1.0 : 0.0) + 1.0 * (0.006 >= min(min(standLine(p, y, -0.800, 0.030, -0.700, 0.070), standLine(p, y, -0.680, 0.030, -0.580, 0.020)), standLine(p, y, -0.400, 0.020, -0.300, 0.050)) ? 1.0 : 0.0);
        }
        else if (kind < 337.5)
        {
            // A crocodile who is being the bridge, and the band going over
            float p = b < 0.5 ? x : -x;
            float q = min(min(min(standLine(p, y, -0.620, 0.360, 0.440, 0.360) - 0.070, standLine(p, y, 0.400, 0.400, 0.800, 0.420) - 0.030), min(standLine(p, y, 0.420, 0.320, 0.760, 0.310) - 0.024, standLine(p, y, -0.620, 0.360, -0.920, 0.310) - 0.056)), standLine(p, y, -0.920, 0.310, -1.060, 0.300) - 0.030);
            q = min(q, min(min(min(standLine(p, y, 0.400, 0.440, 0.400, 0.440) - 0.044, max(abs(p + 0.960) - 0.140, abs(y - 0.110) - 0.130)), min(max(abs(p - 0.860) - 0.200, abs(y - 0.130) - 0.150), standLine(p, y, -0.480, 0.320, -0.520, 0.200) - 0.026)), standLine(p, y, 0.240, 0.320, 0.280, 0.200) - 0.026));
            float v = min(min(min(standLine(p, y, -0.480, 0.900, -0.480, 0.900) - 0.052, standLine(p, y, -0.480, 0.760, -0.480, 0.640) - 0.054), min(standLine(p, y, -0.500, 0.600, -0.560, 0.450) - 0.022, standLine(p, y, -0.460, 0.600, -0.380, 0.450) - 0.022)), max(abs(p + 0.480) - 0.046, abs(y - 0.965) - 0.030));
            v = min(v, min(min(min(standLine(p, y, -0.060, 0.900, -0.060, 0.900) - 0.052, standLine(p, y, -0.060, 0.760, -0.060, 0.640) - 0.054), min(standLine(p, y, -0.080, 0.600, -0.140, 0.450) - 0.022, standLine(p, y, -0.040, 0.600, 0.040, 0.450) - 0.022)), max(abs(p + 0.060) - 0.046, abs(y - 0.965) - 0.030)));
            float t = min(min(min(standOval(p + 0.300, y - 0.700, 0.095, 0.110), min(standLine(p, y, -0.060, 0.800, 0.060, 0.760), standLine(p, y, 0.060, 0.760, 0.120, 0.660)) - 0.018), min(min(standLine(p, y, 0.080, 0.620, 0.200, 0.660), standLine(p, y, 0.200, 0.660, 0.200, 0.860)) - 0.034, max(max(0.0 - 0.857 * p - 0.514 * y + 0.604, 0.000 * p + 1.000 * y - 1.040), 0.857 * p - 0.514 * y + 0.261))), standLine(p, y, 0.440, 0.780, 0.440, 0.780) - 0.044);
            t = min(t, min(min(min(standLine(p, y, 0.440, 0.680, 0.440, 0.600) - 0.044, standLine(p, y, 0.420, 0.580, 0.380, 0.470) - 0.020), min(standLine(p, y, 0.460, 0.580, 0.520, 0.470) - 0.020, standLine(p, y, 0.440, 0.700, 0.560, 0.740) - 0.016)), standLine(p, y, 0.560, 0.600, 0.560, 0.920) - 0.010));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.010 >= abs(standOval(p + 0.300, y - 0.700, 0.070, 0.085)) ? 1.0 : 0.0) + 1.3 * (0.009 >= abs(standOval(p - 0.200, y - 1.020, 0.100, 0.026)) ? 1.0 : 0.0) + 1.3 * (0.011 >= standLine(p, y, 0.400, 0.455, 0.400, 0.455) ? 1.0 : 0.0) + 1.2 * (0.007 >= min(min(min(standLine(p, y, 0.440, 0.385, 0.500, 0.355), standLine(p, y, 0.500, 0.355, 0.550, 0.385)), min(standLine(p, y, 0.550, 0.385, 0.600, 0.355), standLine(p, y, 0.600, 0.355, 0.650, 0.385))), min(standLine(p, y, 0.650, 0.385, 0.700, 0.355), standLine(p, y, 0.700, 0.355, 0.750, 0.385))) ? 1.0 : 0.0) + 1.2 * (0.008 >= min(standLine(p, y, -0.540, 0.935, -0.420, 0.935), standLine(p, y, -0.120, 0.935, 0.000, 0.935)) ? 1.0 : 0.0) + 1.1 * (0.007 >= min(min(min(standLine(p, y, -0.560, 0.425, -0.500, 0.450), standLine(p, y, -0.500, 0.450, -0.440, 0.425)), min(standLine(p, y, -0.440, 0.425, -0.380, 0.450), standLine(p, y, -0.380, 0.450, -0.320, 0.425))), min(min(standLine(p, y, -0.320, 0.425, -0.260, 0.450), standLine(p, y, -0.260, 0.450, -0.200, 0.425)), min(standLine(p, y, -0.200, 0.425, -0.140, 0.450), standLine(p, y, -0.140, 0.450, -0.080, 0.425)))) ? 1.0 : 0.0) + 1.1 * (0.009 >= min(min(min(standLine(p, y, -0.480, 0.780, -0.480, 0.780), standLine(p, y, -0.480, 0.720, -0.480, 0.720)), min(standLine(p, y, -0.480, 0.660, -0.480, 0.660), standLine(p, y, -0.060, 0.780, -0.060, 0.780))), min(standLine(p, y, -0.060, 0.720, -0.060, 0.720), standLine(p, y, -0.060, 0.660, -0.060, 0.660))) ? 1.0 : 0.0) + 1.0 * (0.006 >= min(min(min(standLine(p, y, -0.800, 0.050, -0.600, 0.070), standLine(p, y, -0.600, 0.070, -0.400, 0.050)), min(standLine(p, y, -0.400, 0.050, -0.200, 0.070), standLine(p, y, -0.200, 0.070, 0.000, 0.050))), min(min(standLine(p, y, 0.000, 0.050, 0.200, 0.070), standLine(p, y, 0.200, 0.070, 0.400, 0.050)), standLine(p, y, 0.400, 0.050, 0.620, 0.070))) ? 1.0 : 0.0) + 1.2 * (0.009 >= min(standLine(p, y, 0.560, 0.920, 0.660, 0.890), standLine(p, y, 0.660, 0.890, 0.560, 0.860)) ? 1.0 : 0.0);
        }
        else if (kind < 338.5)
        {
            // A butterfly with a net, and a man with nowhere to go
            float p = b < 0.5 ? x : -x;
            float q = min(min(min(standLine(p, y, -0.340, 0.500, -0.460, 0.800) - 0.026, standLine(p, y, -0.320, 0.860, -0.320, 0.860) - 0.050), min(standOval(p + 0.600, y - 0.780, 0.190, 0.160), standOval(p + 0.580, y - 0.520, 0.140, 0.120))), standLine(p, y, -0.360, 0.900, -0.420, 1.020) - 0.012);
            q = min(q, min(min(min(standLine(p, y, -0.300, 0.910, -0.280, 1.030) - 0.012, standLine(p, y, -0.340, 0.840, -0.380, 0.520) - 0.026), min(standLine(p, y, -0.360, 0.700, -0.160, 0.660) - 0.012, standLine(p, y, -0.380, 0.560, -0.460, 0.420) - 0.012)), standLine(p, y, -0.360, 0.540, -0.320, 0.400) - 0.012));
            float v = min(min(min(standLine(p, y, 0.580, 0.560, 0.580, 0.560) - 0.066, standLine(p, y, 0.600, 0.420, 0.620, 0.280) - 0.070), min(min(standLine(p, y, 0.600, 0.220, 0.440, 0.160), standLine(p, y, 0.440, 0.160, 0.360, 0.240)) - 0.028, min(standLine(p, y, 0.640, 0.220, 0.760, 0.140), standLine(p, y, 0.760, 0.140, 0.720, 0.020)) - 0.028)), standLine(p, y, 0.560, 0.440, 0.420, 0.520) - 0.024);
            v = min(v, min(min(standLine(p, y, 0.660, 0.440, 0.800, 0.540) - 0.024, max(abs(p - 0.520) - 0.080, abs(y - 0.660) - 0.012)), max(abs(p - 0.500) - 0.046, abs(y - 0.700) - 0.040)));
            float t = min(min(standLine(p, y, -0.240, 0.620, 0.200, 0.840) - 0.012, standLine(p, y, -0.280, 0.440, 0.440, 0.020) - 0.012), standLine(p, y, 0.940, 0.000, 0.940, 0.180) - 0.010);
            d = min(min(q, v), t);
            lamp = 1.4 * (0.011 >= standLine(p, y, -0.300, 0.880, -0.300, 0.880) ? 1.0 : 0.0) + 1.2 * (0.009 >= abs(standOval(p + 0.600, y - 0.780, 0.120, 0.095)) ? 1.0 : 0.0) + 1.1 * (0.008 >= abs(standOval(p + 0.580, y - 0.520, 0.080, 0.066)) ? 1.0 : 0.0) + 1.3 * (0.022 >= standLine(p, y, -0.600, 0.780, -0.600, 0.780) ? 1.0 : 0.0) + 1.5 * (0.010 >= abs(standOval(p - 0.320, y - 0.840, 0.120, 0.050)) ? 1.0 : 0.0) + 1.1 * (0.005 >= min(min(min(min(standLine(p, y, 0.200, 0.840, 0.280, 0.620), standLine(p, y, 0.280, 0.620, 0.360, 0.540)), standLine(p, y, 0.360, 0.540, 0.440, 0.840)), standLine(p, y, 0.260, 0.800, 0.360, 0.560)), min(standLine(p, y, 0.380, 0.800, 0.300, 0.600), standLine(p, y, 0.240, 0.720, 0.400, 0.700))) ? 1.0 : 0.0) + 1.3 * (0.010 >= standLine(p, y, 0.560, 0.580, 0.560, 0.580) ? 1.0 : 0.0) + 1.2 * (0.006 >= abs(standOval(p - 0.545, y - 0.525, 0.014, 0.018)) ? 1.0 : 0.0) + 1.2 * (0.008 >= abs(standOval(p - 0.940, y - 0.230, 0.050, 0.050)) ? 1.0 : 0.0) + 1.0 * (0.006 >= min(standLine(p, y, 0.940, 0.080, 0.870, 0.130), standLine(p, y, 0.940, 0.060, 1.010, 0.120)) ? 1.0 : 0.0);
        }
        else if (kind < 339.5)
        {
            // Penguins stood up like skittles, and an armadillo who is on his way
            float p = b < 0.5 ? x : -x;
            float q = min(min(min(standOval(p - 0.060, y - 0.200, 0.075, 0.190), standLine(p, y, 0.060, 0.420, 0.060, 0.420) - 0.062), min(standOval(p - 0.300, y - 0.200, 0.075, 0.190), standLine(p, y, 0.300, 0.420, 0.300, 0.420) - 0.062)), standOval(p - 0.540, y - 0.200, 0.075, 0.190));
            q = min(q, min(min(standLine(p, y, 0.540, 0.420, 0.540, 0.420) - 0.062, max(max(1.000 * p + 0.000 * y - 0.020, 0.0 - 0.275 * p + 0.962 * y - 0.418), 0.0 - 0.275 * p - 0.962 * y + 0.390)), min(max(max(1.000 * p + 0.000 * y - 0.260, 0.0 - 0.275 * p + 0.962 * y - 0.352), 0.0 - 0.275 * p - 0.962 * y + 0.456), max(max(1.000 * p + 0.000 * y - 0.500, 0.0 - 0.275 * p + 0.962 * y - 0.286), 0.0 - 0.275 * p - 0.962 * y + 0.522))));
            float v = min(min(min(standOval(p - 0.180, y - 0.600, 0.066, 0.140), standLine(p, y, 0.180, 0.770, 0.180, 0.770) - 0.054), min(standOval(p - 0.420, y - 0.600, 0.066, 0.140), standLine(p, y, 0.420, 0.770, 0.420, 0.770) - 0.054)), max(max(1.000 * p + 0.000 * y - 0.150, 0.0 - 0.275 * p + 0.962 * y - 0.718), 0.0 - 0.275 * p - 0.962 * y + 0.762));
            v = min(v, min(min(max(max(1.000 * p + 0.000 * y - 0.390, 0.0 - 0.275 * p + 0.962 * y - 0.652), 0.0 - 0.275 * p - 0.962 * y + 0.828), standLine(p, y, 0.820, 0.220, 0.960, 0.400) - 0.060), standLine(p, y, 1.000, 0.460, 1.000, 0.460) - 0.052));
            float t = min(min(standLine(p, y, -0.620, 0.240, -0.620, 0.240) - 0.230, standLine(p, y, -0.800, 0.400, -0.980, 0.500) - 0.022), max(abs(p - 0.300) - 0.940, abs(y) - 0.012));
            d = min(min(q, v), t);
            lamp = 1.2 * (0.009 >= abs(standOval(p + 0.620, y - 0.240, 0.170, 0.170)) ? 1.0 : 0.0) + 1.2 * (0.009 >= abs(standOval(p + 0.620, y - 0.240, 0.105, 0.105)) ? 1.0 : 0.0) + 1.1 * (0.007 >= min(min(min(standLine(p, y, -0.620, 0.240, -0.460, 0.400), standLine(p, y, -0.620, 0.240, -0.600, 0.470)), min(standLine(p, y, -0.620, 0.240, -0.400, 0.220), standLine(p, y, -0.620, 0.240, -0.500, 0.050))), standLine(p, y, -0.620, 0.240, -0.760, 0.060)) ? 1.0 : 0.0) + 1.4 * (0.014 >= standLine(p, y, -0.460, 0.320, -0.460, 0.320) ? 1.0 : 0.0) + 1.3 * (0.009 >= min(min(min(standLine(p, y, 0.040, 0.440, 0.040, 0.440), standLine(p, y, 0.280, 0.440, 0.280, 0.440)), min(standLine(p, y, 0.520, 0.440, 0.520, 0.440), standLine(p, y, 0.160, 0.790, 0.160, 0.790))), standLine(p, y, 0.400, 0.790, 0.400, 0.790)) ? 1.0 : 0.0) + 1.0 * (0.007 >= abs(standOval(p - 0.060, y - 0.180, 0.042, 0.125)) ? 1.0 : 0.0) + 1.0 * (0.007 >= abs(standOval(p - 0.300, y - 0.180, 0.042, 0.125)) ? 1.0 : 0.0) + 1.0 * (0.007 >= abs(standOval(p - 0.540, y - 0.180, 0.042, 0.125)) ? 1.0 : 0.0) + 1.0 * (0.006 >= abs(standOval(p - 0.180, y - 0.590, 0.036, 0.090)) ? 1.0 : 0.0) + 1.0 * (0.006 >= abs(standOval(p - 0.420, y - 0.590, 0.036, 0.090)) ? 1.0 : 0.0) + 1.2 * (0.007 >= min(min(standLine(p, y, -0.920, 0.200, -1.060, 0.200), standLine(p, y, -0.920, 0.120, -1.100, 0.120)), standLine(p, y, -0.900, 0.300, -1.040, 0.320)) ? 1.0 : 0.0) + 1.2 * (0.006 >= min(min(standLine(p, y, 0.900, 0.560, 0.840, 0.660), standLine(p, y, 1.000, 0.560, 1.000, 0.680)), standLine(p, y, 1.080, 0.520, 1.140, 0.600)) ? 1.0 : 0.0);
        }
        else if (kind < 340.5)
        {
            // A hippopotamus who came over faint, and the two mice who have come with the stretcher
            float p = b < 0.5 ? x : -x;
            float q = min(min(min(standOval(p, y - 0.400, 0.420, 0.150), standLine(p, y, -0.480, 0.440, -0.480, 0.440) - 0.120), min(standOval(p + 0.620, y - 0.420, 0.110, 0.090), standLine(p, y, -0.440, 0.570, -0.440, 0.570) - 0.032)), standLine(p, y, 0.160, 0.520, 0.180, 0.680) - 0.044);
            q = min(q, min(standLine(p, y, 0.300, 0.500, 0.340, 0.660) - 0.044, standLine(p, y, -0.160, 0.400, -0.200, 0.240) - 0.040));
            float v = min(min(min(standOval(p + 0.880, y - 0.150, 0.090, 0.110), standLine(p, y, -0.920, 0.300, -0.920, 0.300) - 0.056), min(standLine(p, y, -0.860, 0.380, -0.860, 0.380) - 0.040, standLine(p, y, -0.980, 0.370, -0.980, 0.370) - 0.040)), standOval(p - 0.880, y - 0.150, 0.090, 0.110));
            v = min(v, min(min(min(standLine(p, y, 0.920, 0.300, 0.920, 0.300) - 0.056, standLine(p, y, 0.860, 0.380, 0.860, 0.380) - 0.040), min(standLine(p, y, 0.980, 0.370, 0.980, 0.370) - 0.040, standLine(p, y, -0.840, 0.180, -0.780, 0.240) - 0.014)), standLine(p, y, 0.840, 0.180, 0.780, 0.240) - 0.014));
            v = min(v, standLine(p, y, 0.960, 0.080, 1.100, 0.200) - 0.009);
            float t = min(min(standLine(p, y, -0.800, 0.250, 0.800, 0.250) - 0.018, max(abs(p) - 0.110, abs(y - 0.800) - 0.014)), min(min(standLine(p, y, -0.100, 0.800, -0.100, 0.960), standLine(p, y, -0.100, 0.960, 0.100, 0.960)), standLine(p, y, 0.100, 0.960, 0.100, 0.800)) - 0.012);
            d = min(min(q, v), t);
            lamp = 1.3 * (0.008 >= min(standLine(p, y, -0.540, 0.500, -0.500, 0.480), standLine(p, y, -0.500, 0.480, -0.460, 0.500)) ? 1.0 : 0.0) + 1.1 * (0.014 >= min(standLine(p, y, -0.680, 0.450, -0.680, 0.450), standLine(p, y, -0.580, 0.460, -0.580, 0.460)) ? 1.0 : 0.0) + 1.2 * (0.007 >= min(standLine(p, y, -0.700, 0.380, -0.620, 0.360), standLine(p, y, -0.620, 0.360, -0.540, 0.380)) ? 1.0 : 0.0) + 1.5 * (0.014 >= min(standLine(p, y, 0.000, 0.840, 0.000, 0.930), standLine(p, y, -0.045, 0.885, 0.045, 0.885)) ? 1.0 : 0.0) + 1.4 * (0.009 >= min(min(standLine(p, y, -0.880, 0.120, -0.880, 0.180), standLine(p, y, -0.910, 0.150, -0.850, 0.150)), min(standLine(p, y, 0.880, 0.120, 0.880, 0.180), standLine(p, y, 0.850, 0.150, 0.910, 0.150))) ? 1.0 : 0.0) + 1.3 * (0.009 >= min(standLine(p, y, -0.940, 0.310, -0.940, 0.310), standLine(p, y, 0.940, 0.310, 0.940, 0.310)) ? 1.0 : 0.0) + 1.1 * (0.007 >= min(standLine(p, y, -0.240, 0.320, 0.000, 0.300), standLine(p, y, 0.000, 0.300, 0.300, 0.320)) ? 1.0 : 0.0) + 1.2 * (0.006 >= min(min(min(standLine(p, y, -0.500, 0.680, -0.440, 0.680), standLine(p, y, -0.440, 0.680, -0.500, 0.760)), standLine(p, y, -0.500, 0.760, -0.440, 0.760)), min(min(standLine(p, y, -0.380, 0.800, -0.310, 0.800), standLine(p, y, -0.310, 0.800, -0.380, 0.890)), standLine(p, y, -0.380, 0.890, -0.310, 0.890))) ? 1.0 : 0.0) + 1.0 * (0.006 >= abs(standOval(p + 0.860, y - 0.380, 0.022, 0.022)) ? 1.0 : 0.0) + 1.0 * (0.006 >= abs(standOval(p - 0.860, y - 0.380, 0.022, 0.022)) ? 1.0 : 0.0);
        }
        else if (kind < 341.5)
        {
            // An elephant who has sat down on it, and somebody who is asking if anyone has seen his hat
            float p = b < 0.5 ? x : -x;
            float q = min(min(min(standOval(p + 0.360, y - 0.360, 0.290, 0.300), standLine(p, y, -0.300, 0.740, -0.300, 0.740) - 0.170), min(standOval(p + 0.480, y - 0.760, 0.130, 0.170), min(min(standLine(p, y, -0.160, 0.720, -0.040, 0.560), standLine(p, y, -0.040, 0.560, -0.060, 0.400)), standLine(p, y, -0.060, 0.400, 0.040, 0.360)) - 0.050)), standLine(p, y, -0.220, 0.180, 0.060, 0.100) - 0.066);
            q = min(q, min(min(standLine(p, y, 0.060, 0.100, 0.100, 0.200) - 0.056, standLine(p, y, -0.220, 0.460, -0.080, 0.300) - 0.050), min(standLine(p, y, -0.620, 0.240, -0.760, 0.180), standLine(p, y, -0.760, 0.180, -0.800, 0.240)) - 0.012));
            float v = min(min(min(standLine(p, y, 0.620, 0.740, 0.620, 0.740) - 0.070, standLine(p, y, 0.620, 0.580, 0.620, 0.420) - 0.074), min(standLine(p, y, 0.580, 0.360, 0.560, 0.030) - 0.032, standLine(p, y, 0.660, 0.360, 0.700, 0.030) - 0.032)), min(standLine(p, y, 0.560, 0.620, 0.440, 0.680), standLine(p, y, 0.440, 0.680, 0.540, 0.780)) - 0.026);
            v = min(v, min(standLine(p, y, 0.680, 0.620, 0.800, 0.520), standLine(p, y, 0.800, 0.520, 0.740, 0.420)) - 0.026);
            float t = min(min(min(standOval(p + 0.420, y - 0.040, 0.420, 0.034), standLine(p, y, 0.920, 0.000, 0.920, 0.860) - 0.012), min(standLine(p, y, 0.920, 0.800, 1.020, 0.880) - 0.012, standLine(p, y, 0.920, 0.800, 0.820, 0.880) - 0.012)), max(abs(p - 0.920) - 0.080, abs(y - 0.020) - 0.020));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.010 >= abs(standOval(p + 0.470, y - 0.760, 0.095, 0.130)) ? 1.0 : 0.0) + 1.4 * (0.013 >= standLine(p, y, -0.240, 0.790, -0.240, 0.790) ? 1.0 : 0.0) + 1.2 * (0.008 >= standLine(p, y, -0.300, 0.860, -0.200, 0.880) ? 1.0 : 0.0) + 1.5 * (0.010 >= min(min(standLine(p, y, -0.800, 0.055, -0.640, 0.030), standLine(p, y, -0.640, 0.030, -0.400, 0.024)), min(standLine(p, y, -0.400, 0.024, -0.160, 0.030), standLine(p, y, -0.160, 0.030, -0.020, 0.055))) ? 1.0 : 0.0) + 1.4 * (0.010 >= min(standLine(p, y, 0.595, 0.760, 0.595, 0.760), standLine(p, y, 0.640, 0.760, 0.640, 0.760)) ? 1.0 : 0.0) + 1.2 * (0.007 >= standLine(p, y, 0.590, 0.700, 0.650, 0.700) ? 1.0 : 0.0) + 1.1 * (0.007 >= min(standLine(p, y, 0.600, 0.840, 0.580, 0.880), standLine(p, y, 0.640, 0.840, 0.650, 0.890)) ? 1.0 : 0.0) + 1.2 * (0.009 >= min(min(min(standLine(p, y, 0.360, 0.940, 0.380, 1.000), standLine(p, y, 0.380, 1.000, 0.440, 1.000)), min(standLine(p, y, 0.440, 1.000, 0.450, 0.950), standLine(p, y, 0.450, 0.950, 0.410, 0.910))), standLine(p, y, 0.410, 0.910, 0.410, 0.870)) ? 1.0 : 0.0) + 1.2 * (0.010 >= standLine(p, y, 0.410, 0.830, 0.410, 0.830) ? 1.0 : 0.0) + 1.0 * (0.007 >= standLine(p, y, 0.550, 0.440, 0.690, 0.440) ? 1.0 : 0.0);
        }
        else if (kind < 342.5)
        {
            // A gorilla who is holding the wool, and a grandmother who is getting through it
            float p = b < 0.5 ? x : -x;
            float q = min(min(min(standLine(p, y, -0.500, 0.240, -0.460, 0.460) - 0.190, standLine(p, y, -0.400, 0.740, -0.400, 0.740) - 0.110), min(standLine(p, y, -0.380, 0.820, -0.380, 0.820) - 0.070, min(standLine(p, y, -0.340, 0.560, -0.140, 0.440), standLine(p, y, -0.140, 0.440, -0.100, 0.620)) - 0.060)), min(standLine(p, y, -0.560, 0.540, -0.360, 0.340), standLine(p, y, -0.360, 0.340, -0.140, 0.480)) - 0.054);
            q = min(q, min(standLine(p, y, -0.560, 0.100, -0.340, 0.050) - 0.070, standLine(p, y, -0.400, 0.100, -0.220, 0.050) - 0.070));
            float v = min(min(min(standLine(p, y, 0.600, 0.580, 0.600, 0.580) - 0.070, standLine(p, y, 0.640, 0.660, 0.640, 0.660) - 0.044), min(standLine(p, y, 0.620, 0.420, 0.640, 0.260) - 0.100, min(standLine(p, y, 0.600, 0.220, 0.420, 0.220), standLine(p, y, 0.420, 0.220, 0.400, 0.040)) - 0.040)), standLine(p, y, 0.580, 0.440, 0.440, 0.360) - 0.024);
            v = min(v, min(standLine(p, y, 0.420, 0.280, 0.360, 0.440) - 0.014, standLine(p, y, 0.420, 0.360, 0.540, 0.400) - 0.014));
            float t = min(min(min(min(standLine(p, y, 0.800, 0.760, 0.800, 0.180), standLine(p, y, 0.800, 0.180, 0.400, 0.140)) - 0.024, standLine(p, y, 0.800, 0.180, 0.840, 0.000) - 0.018), min(standLine(p, y, 0.440, 0.140, 0.420, 0.000) - 0.018, standLine(p, y, 0.140, 0.070, 0.140, 0.070) - 0.070)), max(abs(p + 0.620) - 0.320, abs(y - 0.030) - 0.030));
            d = min(min(q, v), t);
            lamp = 1.5 * (0.012 >= abs(standOval(p + 0.110, y - 0.560, 0.050, 0.110)) ? 1.0 : 0.0) + 1.2 * (0.008 >= abs(standOval(p + 0.110, y - 0.560, 0.030, 0.085)) ? 1.0 : 0.0) + 1.2 * (0.006 >= min(min(standLine(p, y, -0.060, 0.600, 0.100, 0.400), standLine(p, y, 0.100, 0.400, 0.240, 0.360)), standLine(p, y, 0.240, 0.360, 0.400, 0.420)) ? 1.0 : 0.0) + 1.4 * (0.011 >= min(standLine(p, y, -0.380, 0.760, -0.380, 0.760), standLine(p, y, -0.310, 0.760, -0.310, 0.760)) ? 1.0 : 0.0) + 1.1 * (0.008 >= abs(standOval(p + 0.340, y - 0.680, 0.046, 0.034)) ? 1.0 : 0.0) + 1.3 * (0.007 >= abs(standOval(p - 0.560, y - 0.590, 0.020, 0.020)) ? 1.0 : 0.0) + 1.2 * (0.007 >= abs(standOval(p - 0.620, y - 0.590, 0.020, 0.020)) ? 1.0 : 0.0) + 1.2 * (0.007 >= min(standLine(p, y, 0.380, 0.300, 0.240, 0.260), standLine(p, y, 0.240, 0.260, 0.140, 0.120)) ? 1.0 : 0.0) + 1.1 * (0.007 >= min(min(min(min(standLine(p, y, 0.400, 0.300, 0.400, 0.160), standLine(p, y, 0.400, 0.160, 0.520, 0.160)), standLine(p, y, 0.520, 0.160, 0.520, 0.300)), standLine(p, y, 0.400, 0.250, 0.520, 0.250)), standLine(p, y, 0.400, 0.200, 0.520, 0.200)) ? 1.0 : 0.0) + 1.1 * (0.007 >= abs(standOval(p - 0.140, y - 0.070, 0.042, 0.042)) ? 1.0 : 0.0) + 1.0 * (0.008 >= abs(standOval(p + 0.480, y - 0.400, 0.090, 0.130)) ? 1.0 : 0.0);
        }
        else if (kind < 343.5)
        {
            // Somebody taking a snail out for a walk, and not being hurried
            float p = b < 0.5 ? x : -x;
            float q = min(min(min(standLine(p, y, -0.440, 0.360, -0.440, 0.360) - 0.250, standLine(p, y, -0.800, 0.070, 0.020, 0.070) - 0.062), min(standLine(p, y, 0.020, 0.080, 0.120, 0.280) - 0.056, standLine(p, y, 0.100, 0.320, 0.060, 0.500) - 0.012)), standLine(p, y, 0.150, 0.320, 0.200, 0.480) - 0.012);
            q = min(q, min(min(standLine(p, y, 0.060, 0.520, 0.060, 0.520) - 0.026, standLine(p, y, 0.200, 0.500, 0.200, 0.500) - 0.026), max(max(1.000 * p + 0.000 * y + 0.780, 0.045 * p - 0.999 * y + 0.065), 0.0 - 0.414 * p + 0.910 * y - 0.432)));
            float v = min(min(min(standLine(p, y, 0.740, 0.780, 0.740, 0.780) - 0.066, standLine(p, y, 0.740, 0.620, 0.740, 0.420) - 0.076), min(standLine(p, y, 0.720, 0.380, 0.660, 0.030) - 0.034, standLine(p, y, 0.760, 0.380, 0.860, 0.030) - 0.034)), standLine(p, y, 0.680, 0.620, 0.520, 0.500) - 0.026);
            v = min(v, min(min(standLine(p, y, 0.800, 0.620, 0.900, 0.460) - 0.026, max(abs(p - 0.740) - 0.090, abs(y - 0.850) - 0.012)), standOval(p - 0.740, y - 0.880, 0.062, 0.046)));
            float t = min(min(min(standLine(p, y, 0.520, 0.500, 0.340, 0.340), standLine(p, y, 0.340, 0.340, 0.120, 0.220)) - 0.007, max(abs(p - 0.900) - 0.050, abs(y - 0.380) - 0.030)), min(max(abs(p + 1.080) - 0.012, abs(y - 0.400) - 0.400), standLine(p, y, -1.080, 0.840, -1.080, 0.840) - 0.050));
            d = min(min(q, v), t);
            lamp = 1.3 * (0.010 >= abs(standOval(p + 0.440, y - 0.360, 0.185, 0.185)) ? 1.0 : 0.0) + 1.3 * (0.010 >= abs(standOval(p + 0.420, y - 0.350, 0.120, 0.120)) ? 1.0 : 0.0) + 1.3 * (0.010 >= abs(standOval(p + 0.400, y - 0.340, 0.060, 0.060)) ? 1.0 : 0.0) + 1.4 * (0.012 >= min(standLine(p, y, 0.060, 0.520, 0.060, 0.520), standLine(p, y, 0.200, 0.500, 0.200, 0.500)) ? 1.0 : 0.0) + 1.2 * (0.011 >= standLine(p, y, 0.050, 0.200, 0.140, 0.170) ? 1.0 : 0.0) + 1.1 * (0.007 >= standLine(p, y, 0.120, 0.240, 0.170, 0.250) ? 1.0 : 0.0) + 1.3 * (0.010 >= standLine(p, y, 0.710, 0.790, 0.710, 0.790) ? 1.0 : 0.0) + 1.2 * (0.008 >= abs(standOval(p - 0.500, y - 0.680, 0.052, 0.052)) ? 1.0 : 0.0) + 1.1 * (0.006 >= min(standLine(p, y, 0.500, 0.680, 0.500, 0.715), standLine(p, y, 0.500, 0.680, 0.525, 0.670)) ? 1.0 : 0.0) + 1.0 * (0.006 >= min(standLine(p, y, -0.900, 0.015, -0.600, 0.015), standLine(p, y, -0.500, 0.015, -0.200, 0.015)) ? 1.0 : 0.0) + 1.1 * (0.007 >= min(standLine(p, y, 0.700, 0.520, 0.780, 0.520), standLine(p, y, 0.700, 0.470, 0.780, 0.470)) ? 1.0 : 0.0);
        }
        return float3(d, lamp, 0.0);
    }

    float3 standPart22(float kind, float x, float y, float a, float b)
    {
        float s = abs(x);
        float d = 9.0;
        float lamp = 0.0;
        if (kind < 344.5)
        {
            // A giraffe at the auction, who only nodded, and the vase he has bought
            float p = b < 0.5 ? x : -x;
            float q = min(min(min(standOval(p + 0.660, y - 0.340, 0.210, 0.120), min(standLine(p, y, -0.520, 0.400, -0.420, 0.620), standLine(p, y, -0.420, 0.620, -0.360, 0.860)) - 0.050), min(standOval(p + 0.270, y - 0.900, 0.105, 0.048), standLine(p, y, -0.350, 0.940, -0.370, 1.020) - 0.010)), standLine(p, y, -0.310, 0.950, -0.310, 1.030) - 0.010);
            q = min(q, min(min(min(max(max(0.0 - 0.316 * p - 0.949 * y + 0.740, 0.669 * p + 0.743 * y - 0.428), 0.0 - 0.868 * p - 0.496 * y + 0.092), standLine(p, y, -0.800, 0.280, -0.840, 0.020) - 0.026), min(standLine(p, y, -0.720, 0.240, -0.700, 0.020) - 0.026, standLine(p, y, -0.580, 0.240, -0.600, 0.020) - 0.026)), standLine(p, y, -0.500, 0.280, -0.460, 0.020) - 0.026));
            q = min(q, standLine(p, y, -0.860, 0.380, -0.940, 0.200) - 0.010);
            float v = min(min(min(max(abs(p - 0.580) - 0.130, abs(y - 0.170) - 0.170), max(abs(p - 0.580) - 0.160, abs(y - 0.360) - 0.020)), min(standLine(p, y, 0.600, 0.720, 0.600, 0.720) - 0.062, standLine(p, y, 0.600, 0.580, 0.600, 0.440) - 0.066)), min(standLine(p, y, 0.550, 0.620, 0.440, 0.720), standLine(p, y, 0.440, 0.720, 0.420, 0.860)) - 0.024);
            v = min(v, min(max(abs(p - 0.420) - 0.060, abs(y - 0.900) - 0.030), min(standLine(p, y, 0.660, 0.600, 0.760, 0.500), standLine(p, y, 0.760, 0.500, 0.700, 0.400)) - 0.024));
            float t = min(min(min(standOval(p - 0.060, y - 0.440, 0.120, 0.150), max(abs(p - 0.060) - 0.044, abs(y - 0.620) - 0.060)), min(max(abs(p - 0.060) - 0.072, abs(y - 0.680) - 0.014), min(standLine(p, y, -0.050, 0.520, -0.100, 0.600), standLine(p, y, -0.100, 0.600, -0.020, 0.660)) - 0.012)), min(standLine(p, y, 0.170, 0.520, 0.220, 0.600), standLine(p, y, 0.220, 0.600, 0.140, 0.660)) - 0.012);
            t = min(t, min(min(min(max(abs(p - 0.060) - 0.090, abs(y - 0.130) - 0.130), max(abs(p - 0.060) - 0.120, abs(y - 0.270) - 0.018)), min(standLine(p, y, 0.980, 0.220, 0.980, 0.220) - 0.056, standLine(p, y, 0.980, 0.080, 0.980, 0.000) - 0.070)), standLine(p, y, 1.000, 0.100, 0.900, 0.340) - 0.010));
            t = min(t, standLine(p, y, 0.900, 0.420, 0.900, 0.420) - 0.070);
            d = min(min(q, v), t);
            lamp = 1.4 * (0.011 >= standLine(p, y, -0.270, 0.915, -0.270, 0.915) ? 1.0 : 0.0) + 1.1 * (0.006 >= abs(standOval(p + 0.700, y - 0.360, 0.036, 0.030)) ? 1.0 : 0.0) + 1.1 * (0.006 >= abs(standOval(p + 0.600, y - 0.400, 0.030, 0.026)) ? 1.0 : 0.0) + 1.1 * (0.006 >= abs(standOval(p + 0.800, y - 0.330, 0.028, 0.028)) ? 1.0 : 0.0) + 1.1 * (0.006 >= abs(standOval(p + 0.600, y - 0.300, 0.030, 0.024)) ? 1.0 : 0.0) + 1.0 * (0.005 >= abs(standOval(p + 0.460, y - 0.540, 0.020, 0.026)) ? 1.0 : 0.0) + 1.0 * (0.005 >= abs(standOval(p + 0.410, y - 0.680, 0.016, 0.024)) ? 1.0 : 0.0) + 1.2 * (0.007 >= min(standLine(p, y, -0.050, 0.500, 0.170, 0.500), standLine(p, y, -0.050, 0.380, 0.170, 0.380)) ? 1.0 : 0.0) + 1.4 * (0.008 >= abs(standOval(p - 0.060, y - 0.440, 0.040, 0.044)) ? 1.0 : 0.0) + 1.3 * (0.010 >= min(standLine(p, y, 0.580, 0.735, 0.580, 0.735), standLine(p, y, 0.620, 0.735, 0.620, 0.735)) ? 1.0 : 0.0) + 1.2 * (0.007 >= abs(max(abs(p - 0.580) - 0.090, abs(y - 0.170) - 0.100)) ? 1.0 : 0.0) + 1.2 * (0.007 >= min(min(standLine(p, y, 0.320, 0.980, 0.280, 1.030), standLine(p, y, 0.420, 0.980, 0.420, 1.050)), standLine(p, y, 0.520, 0.980, 0.560, 1.030)) ? 1.0 : 0.0) + 1.2 * (0.007 >= standLine(p, y, 0.870, 0.420, 0.930, 0.420) ? 1.0 : 0.0);
        }
        else if (kind < 345.5)
        {
            // A hippopotamus on the diving board, and those who are getting out
            float p = b < 0.5 ? x : -x;
            float q = min(min(min(standOval(p + 0.360, y - 0.800, 0.200, 0.130), standOval(p + 0.140, y - 0.920, 0.110, 0.080)), min(standLine(p, y, -0.050, 0.900, -0.050, 0.900) - 0.062, standLine(p, y, -0.190, 1.000, -0.190, 1.000) - 0.026)), standLine(p, y, -0.100, 1.000, -0.100, 1.000) - 0.024);
            q = min(q, min(min(standLine(p, y, -0.480, 0.720, -0.480, 0.600) - 0.040, standLine(p, y, -0.280, 0.720, -0.260, 0.590) - 0.040), standLine(p, y, -0.550, 0.840, -0.620, 0.900) - 0.010));
            float v = min(min(min(min(min(standLine(p, y, -0.980, 0.600, -0.600, 0.590), standLine(p, y, -0.600, 0.590, -0.300, 0.560)), standLine(p, y, -0.300, 0.560, -0.100, 0.480)) - 0.018, max(abs(p + 0.920) - 0.024, abs(y - 0.300) - 0.300)), min(max(abs(p + 0.720) - 0.024, abs(y - 0.300) - 0.300), standLine(p, y, -0.920, 0.100, -0.720, 0.100) - 0.009)), standLine(p, y, -0.920, 0.220, -0.720, 0.220) - 0.009);
            v = min(v, min(standLine(p, y, -0.920, 0.340, -0.720, 0.340) - 0.009, standLine(p, y, -0.920, 0.460, -0.720, 0.460) - 0.009));
            float t = min(min(min(max(abs(p - 0.360) - 0.560, abs(y - 0.030) - 0.034), standLine(p, y, 0.660, 0.420, 0.660, 0.420) - 0.050), min(standLine(p, y, 0.670, 0.300, 0.700, 0.180) - 0.050, standLine(p, y, 0.700, 0.140, 0.620, 0.060) - 0.018)), standLine(p, y, 0.720, 0.140, 0.840, 0.080) - 0.018);
            t = min(t, min(min(min(standLine(p, y, 0.640, 0.340, 0.540, 0.400) - 0.016, standLine(p, y, 0.920, 0.340, 0.920, 0.340) - 0.044), min(standLine(p, y, 0.930, 0.240, 0.950, 0.140) - 0.044, standLine(p, y, 0.930, 0.100, 0.880, 0.020) - 0.016)), standLine(p, y, 0.960, 0.100, 1.040, 0.040) - 0.016));
            t = min(t, min(standLine(p, y, 0.200, 0.120, 0.200, 0.120) - 0.046, standLine(p, y, 0.400, 0.120, 0.400, 0.120) - 0.046));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.011 >= standLine(p, y, -0.120, 0.950, -0.120, 0.950) ? 1.0 : 0.0) + 1.2 * (0.008 >= min(standLine(p, y, -0.020, 0.920, -0.020, 0.920), standLine(p, y, -0.030, 0.880, -0.030, 0.880)) ? 1.0 : 0.0) + 1.2 * (0.007 >= standLine(p, y, -0.200, 0.860, -0.080, 0.840) ? 1.0 : 0.0) + 1.1 * (0.007 >= min(standLine(p, y, -0.520, 0.800, -0.400, 0.740), standLine(p, y, -0.400, 0.740, -0.260, 0.780)) ? 1.0 : 0.0) + 1.3 * (0.008 >= min(min(min(min(standLine(p, y, -0.160, 0.030, -0.060, 0.046), standLine(p, y, -0.060, 0.046, 0.040, 0.030)), min(standLine(p, y, 0.040, 0.030, 0.140, 0.046), standLine(p, y, 0.140, 0.046, 0.240, 0.030))), min(min(standLine(p, y, 0.240, 0.030, 0.340, 0.046), standLine(p, y, 0.340, 0.046, 0.440, 0.030)), min(standLine(p, y, 0.440, 0.030, 0.540, 0.046), standLine(p, y, 0.540, 0.046, 0.640, 0.030)))), min(standLine(p, y, 0.640, 0.030, 0.740, 0.046), standLine(p, y, 0.740, 0.046, 0.840, 0.030))) ? 1.0 : 0.0) + 1.3 * (0.009 >= min(min(standLine(p, y, 0.190, 0.130, 0.190, 0.130), standLine(p, y, 0.230, 0.130, 0.230, 0.130)), min(standLine(p, y, 0.390, 0.130, 0.390, 0.130), standLine(p, y, 0.430, 0.130, 0.430, 0.130))) ? 1.0 : 0.0) + 1.2 * (0.006 >= min(standLine(p, y, 0.160, 0.150, 0.260, 0.150), standLine(p, y, 0.360, 0.150, 0.460, 0.150)) ? 1.0 : 0.0) + 1.3 * (0.007 >= min(min(standLine(p, y, -0.040, 0.420, 0.000, 0.340), standLine(p, y, 0.040, 0.460, 0.080, 0.380)), standLine(p, y, -0.140, 0.400, -0.120, 0.320)) ? 1.0 : 0.0) + 1.1 * (0.008 >= min(standLine(p, y, 0.640, 0.430, 0.640, 0.430), standLine(p, y, 0.910, 0.350, 0.910, 0.350)) ? 1.0 : 0.0);
        }
        else if (kind < 346.5)
        {
            // A rhinoceros outside a very small hut, and somebody in no hurry
            float p = b < 0.5 ? x : -x;
            float q = min(min(min(standOval(p + 0.420, y - 0.420, 0.240, 0.160), standOval(p + 0.140, y - 0.460, 0.120, 0.090)), min(max(max(0.0 - 0.555 * p - 0.832 * y + 0.372, 0.949 * p - 0.316 * y + 0.164), 0.0 - 0.819 * p + 0.573 * y - 0.352), max(max(0.0 - 0.316 * p - 0.949 * y + 0.468, 1.000 * p + 0.000 * y + 0.080), 0.0 - 0.800 * p + 0.600 * y - 0.436))), max(max(0.316 * p - 0.949 * y + 0.576, 0.819 * p + 0.573 * y - 0.146), 0.0 - 0.997 * p - 0.083 * y - 0.216));
            q = min(q, min(min(min(standLine(p, y, -0.560, 0.320, -0.500, 0.040) - 0.052, standLine(p, y, -0.460, 0.300, -0.580, 0.040) - 0.052), min(standLine(p, y, -0.320, 0.300, -0.220, 0.040) - 0.052, standLine(p, y, -0.240, 0.320, -0.340, 0.040) - 0.052)), standLine(p, y, -0.640, 0.480, -0.740, 0.560) - 0.012));
            float v = min(min(max(abs(p - 0.560) - 0.190, abs(y - 0.340) - 0.340), max(max(0.000 * p - 1.000 * y + 0.660, 0.678 * p + 0.735 * y - 1.041), 0.0 - 0.678 * p + 0.735 * y - 0.281)), max(abs(p - 0.700) - 0.024, abs(y - 0.840) - 0.070));
            float t = min(min(min(standLine(p, y, 0.920, 0.000, 0.920, 0.400) - 0.016, standLine(p, y, 0.920, 0.420, 0.920, 0.420) - 0.030), min(standLine(p, y, -0.900, 0.340, -0.900, 0.340) - 0.046, standLine(p, y, -0.900, 0.240, -0.900, 0.140) - 0.048)), standLine(p, y, -0.920, 0.100, -0.920, 0.020) - 0.018);
            t = min(t, min(standLine(p, y, -0.880, 0.100, -0.880, 0.020) - 0.018, max(abs(p + 0.940) - 0.060, abs(y - 0.200) - 0.050)));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.008 >= abs(standOval(p - 0.560, y - 0.320, 0.130, 0.290)) ? 1.0 : 0.0) + 1.6 * (0.000 >= standOval(p - 0.560, y - 0.520, 0.044, 0.056) ? 1.0 : 0.0) * (1.0 - (0.000 >= standOval(p - 0.580, y - 0.530, 0.036, 0.050) ? 1.0 : 0.0)) + 1.4 * (0.012 >= standLine(p, y, 0.655, 0.300, 0.655, 0.300) ? 1.0 : 0.0) + 1.4 * (0.011 >= standLine(p, y, -0.120, 0.500, -0.120, 0.500) ? 1.0 : 0.0) + 1.2 * (0.007 >= standLine(p, y, -0.120, 0.410, -0.040, 0.420) ? 1.0 : 0.0) + 1.2 * (0.007 >= min(standLine(p, y, -0.620, 0.400, -0.520, 0.320), min(standLine(p, y, -0.360, 0.540, -0.300, 0.440), standLine(p, y, -0.300, 0.440, -0.320, 0.340))) ? 1.0 : 0.0) + 1.1 * (0.006 >= min(standLine(p, y, 0.380, 0.720, 0.740, 0.720), standLine(p, y, 0.440, 0.780, 0.680, 0.780)) ? 1.0 : 0.0) + 1.3 * (0.008 >= min(standLine(p, y, -0.020, 0.160, 0.040, 0.100), standLine(p, y, 0.000, 0.240, 0.080, 0.200)) ? 1.0 : 0.0) + 1.2 * (0.008 >= min(standLine(p, y, -0.920, 0.350, -0.920, 0.350), standLine(p, y, -0.880, 0.350, -0.880, 0.350)) ? 1.0 : 0.0) + 1.1 * (0.006 >= min(standLine(p, y, -0.980, 0.220, -0.900, 0.220), standLine(p, y, -0.980, 0.180, -0.920, 0.180)) ? 1.0 : 0.0) + 1.3 * (0.007 >= min(standLine(p, y, 0.700, 0.930, 0.740, 0.980), standLine(p, y, 0.740, 0.980, 0.700, 1.030)) ? 1.0 : 0.0);
        }
        else if (kind < 347.5)
        {
            // A snake who has swallowed a ladder, and the man who was up it
            float p = b < 0.5 ? x : -x;
            float q = min(min(min(standLine(p, y, -0.300, 0.040, -0.240, 0.940) - 0.052, standLine(p, y, -0.060, 0.040, 0.000, 0.940) - 0.052), min(standLine(p, y, -0.300, 0.120, -0.060, 0.120) - 0.024, standLine(p, y, -0.290, 0.260, -0.050, 0.260) - 0.024)), standLine(p, y, -0.280, 0.400, -0.040, 0.400) - 0.024);
            q = min(q, min(min(standLine(p, y, -0.270, 0.540, -0.030, 0.540) - 0.024, standLine(p, y, -0.260, 0.680, -0.020, 0.680) - 0.024), standLine(p, y, -0.250, 0.820, -0.010, 0.820) - 0.024));
            float v = min(min(min(min(standLine(p, y, -0.180, 0.040, -0.600, 0.040), standLine(p, y, -0.600, 0.040, -0.840, 0.100)) - 0.060, min(standLine(p, y, -0.840, 0.100, -0.980, 0.050), standLine(p, y, -0.980, 0.050, -1.080, 0.120)) - 0.030), min(min(standLine(p, y, 0.000, 0.940, 0.100, 1.020), standLine(p, y, 0.100, 1.020, 0.240, 0.980)) - 0.056, standOval(p - 0.300, y - 0.950, 0.100, 0.056))), min(standLine(p, y, 0.400, 0.940, 0.500, 0.920), standLine(p, y, 0.500, 0.920, 0.550, 0.960)) - 0.008);
            v = min(v, standLine(p, y, 0.500, 0.920, 0.540, 0.880) - 0.008);
            float t = min(min(min(max(abs(p - 0.740) - 0.200, abs(y - 0.320) - 0.320), max(max(0.000 * p - 1.000 * y + 0.640, 0.640 * p + 0.768 * y - 1.119), 0.0 - 0.640 * p + 0.768 * y - 0.172)), min(standLine(p, y, 0.340, 0.380, 0.340, 0.380) - 0.050, standLine(p, y, 0.350, 0.260, 0.360, 0.160) - 0.050)), standLine(p, y, 0.350, 0.120, 0.300, 0.020) - 0.018);
            t = min(t, min(min(standLine(p, y, 0.380, 0.120, 0.420, 0.020) - 0.018, standLine(p, y, 0.320, 0.300, 0.220, 0.400) - 0.016), min(standLine(p, y, 0.200, 0.340, 0.240, 0.460) - 0.010, max(abs(p - 0.460) - 0.034, abs(y - 0.050) - 0.050))));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.011 >= standLine(p, y, 0.320, 0.970, 0.320, 0.970) ? 1.0 : 0.0) + 1.2 * (0.007 >= standLine(p, y, 0.260, 0.920, 0.380, 0.920) ? 1.0 : 0.0) + 1.2 * (0.012 >= min(min(min(min(standLine(p, y, -0.275, 0.190, -0.275, 0.190), standLine(p, y, -0.265, 0.330, -0.265, 0.330)), min(standLine(p, y, -0.255, 0.470, -0.255, 0.470), standLine(p, y, -0.245, 0.610, -0.245, 0.610))), min(min(standLine(p, y, -0.235, 0.750, -0.235, 0.750), standLine(p, y, -0.035, 0.190, -0.035, 0.190)), min(standLine(p, y, -0.025, 0.330, -0.025, 0.330), standLine(p, y, -0.015, 0.470, -0.015, 0.470)))), min(standLine(p, y, -0.005, 0.610, -0.005, 0.610), standLine(p, y, 0.005, 0.750, 0.005, 0.750))) ? 1.0 : 0.0) + 1.2 * (0.007 >= abs(max(abs(p - 0.660) - 0.044, abs(y - 0.440) - 0.060)) ? 1.0 : 0.0) + 1.2 * (0.007 >= abs(max(abs(p - 0.820) - 0.044, abs(y - 0.440) - 0.060)) ? 1.0 : 0.0) + 1.2 * (0.007 >= abs(max(abs(p - 0.740) - 0.044, abs(y - 0.120) - 0.110)) ? 1.0 : 0.0) + 1.3 * (0.009 >= min(standLine(p, y, 0.320, 0.400, 0.320, 0.400), standLine(p, y, 0.360, 0.400, 0.360, 0.400)) ? 1.0 : 0.0) + 1.2 * (0.006 >= min(min(standLine(p, y, -0.700, 0.090, -0.640, 0.030), standLine(p, y, -0.600, 0.080, -0.540, 0.020)), min(standLine(p, y, -0.500, 0.080, -0.440, 0.020), standLine(p, y, -0.400, 0.080, -0.340, 0.020))) ? 1.0 : 0.0);
        }
        else if (kind < 348.5)
        {
            // A hen on a motorcycle, and the eggs in the sidecar
            float p = b < 0.5 ? x : -x;
            float q = min(min(min(standLine(p, y, -0.440, 0.180, -0.440, 0.180) - 0.180, standLine(p, y, 0.140, 0.180, 0.140, 0.180) - 0.180), min(min(standLine(p, y, -0.400, 0.340, -0.200, 0.280), standLine(p, y, -0.200, 0.280, 0.040, 0.360)) - 0.046, standLine(p, y, 0.140, 0.200, 0.020, 0.620) - 0.016)), standLine(p, y, 0.020, 0.620, -0.080, 0.660) - 0.014);
            q = min(q, min(standLine(p, y, -0.600, 0.120, -0.860, 0.080) - 0.030, standLine(p, y, 0.100, 0.500, 0.100, 0.500) - 0.050));
            float v = min(min(min(standOval(p + 0.240, y - 0.600, 0.200, 0.140), standLine(p, y, -0.060, 0.800, -0.060, 0.800) - 0.080), min(max(max(0.0 - 1.000 * p + 0.000 * y - 0.000, 0.243 * p - 0.970 * y + 0.747), 0.351 * p + 0.936 * y - 0.768), max(max(0.986 * p + 0.164 * y + 0.270, 0.371 * p + 0.928 * y - 0.557), 0.0 - 0.673 * p - 0.740 * y + 0.218))), standLine(p, y, -0.160, 0.560, -0.060, 0.640) - 0.024);
            v = min(v, min(min(standLine(p, y, -0.240, 0.460, -0.180, 0.320) - 0.024, min(standLine(p, y, -0.120, 0.840, -0.340, 0.900), standLine(p, y, -0.340, 0.900, -0.540, 0.860)) - 0.012), min(standLine(p, y, -0.120, 0.820, -0.320, 0.820), standLine(p, y, -0.320, 0.820, -0.500, 0.780)) - 0.010));
            float t = min(min(min(standOval(p - 0.620, y - 0.240, 0.270, 0.150), standLine(p, y, 0.620, 0.100, 0.620, 0.100) - 0.100), min(standLine(p, y, 0.300, 0.240, 0.460, 0.240) - 0.018, standOval(p - 0.500, y - 0.440, 0.060, 0.080))), standOval(p - 0.640, y - 0.460, 0.060, 0.080));
            t = min(t, min(standOval(p - 0.780, y - 0.430, 0.060, 0.080), max(max(0.0 - 0.970 * p - 0.243 * y + 0.907, 0.196 * p + 0.981 * y - 0.537), 0.600 * p - 0.800 * y - 0.276)));
            d = min(min(q, v), t);
            lamp = 1.3 * (0.008 >= abs(standOval(p + 0.440, y - 0.180, 0.110, 0.110)) ? 1.0 : 0.0) + 1.3 * (0.008 >= abs(standOval(p - 0.140, y - 0.180, 0.110, 0.110)) ? 1.0 : 0.0) + 1.4 * (0.008 >= abs(standOval(p + 0.040, y - 0.820, 0.024, 0.024)) ? 1.0 : 0.0) + 1.2 * (0.008 >= standLine(p, y, -0.130, 0.830, 0.000, 0.830) ? 1.0 : 0.0) + 1.6 * (0.022 >= standLine(p, y, 0.130, 0.500, 0.130, 0.500) ? 1.0 : 0.0) + 1.2 * (0.007 >= min(standLine(p, y, -0.360, 0.620, -0.240, 0.540), standLine(p, y, -0.240, 0.540, -0.140, 0.600)) ? 1.0 : 0.0) + 1.4 * (0.008 >= min(min(min(standLine(p, y, 0.480, 0.470, 0.480, 0.470), standLine(p, y, 0.520, 0.470, 0.520, 0.470)), min(standLine(p, y, 0.620, 0.490, 0.620, 0.490), standLine(p, y, 0.660, 0.490, 0.660, 0.490))), min(standLine(p, y, 0.760, 0.460, 0.760, 0.460), standLine(p, y, 0.800, 0.460, 0.800, 0.460))) ? 1.0 : 0.0) + 1.2 * (0.006 >= min(min(standLine(p, y, 0.470, 0.510, 0.530, 0.510), standLine(p, y, 0.610, 0.530, 0.670, 0.530)), standLine(p, y, 0.750, 0.500, 0.810, 0.500)) ? 1.0 : 0.0) + 1.2 * (0.007 >= min(standLine(p, y, 0.420, 0.280, 0.620, 0.240), standLine(p, y, 0.620, 0.240, 0.820, 0.280)) ? 1.0 : 0.0) + 1.2 * (0.006 >= abs(standOval(p - 0.620, y - 0.100, 0.050, 0.050)) ? 1.0 : 0.0) + 1.2 * (0.007 >= min(standLine(p, y, -0.920, 0.120, -1.040, 0.160), standLine(p, y, -0.920, 0.060, -1.060, 0.050)) ? 1.0 : 0.0);
        }
        else if (kind < 349.5)
        {
            // The sack race, and somebody who was told that it would be fair
            float p = b < 0.5 ? x : -x;
            float q = min(min(min(standOval(p + 0.060, y - 0.620, 0.130, 0.200), standLine(p, y, 0.040, 0.860, 0.040, 0.860) - 0.076), min(standOval(p - 0.120, y - 0.850, 0.070, 0.036), max(max(0.316 * p - 0.949 * y + 0.866, 0.868 * p + 0.496 * y - 0.474), 0.0 - 0.992 * p - 0.124 * y + 0.072))), max(max(0.0 - 0.196 * p - 0.981 * y + 0.908, 0.970 * p + 0.243 * y - 0.298), 0.0 - 0.998 * p + 0.067 * y - 0.031));
            q = min(q, min(min(standLine(p, y, 0.040, 0.700, 0.160, 0.620) - 0.024, max(max(0.000 * p + 1.000 * y - 0.560, 0.903 * p - 0.429 * y + 0.114), 0.0 - 0.903 * p - 0.429 * y + 0.023)), min(max(abs(p + 0.050) - 0.150, abs(y - 0.460) - 0.110), min(standLine(p, y, -0.180, 0.580, -0.420, 0.400), standLine(p, y, -0.420, 0.400, -0.560, 0.440)) - 0.040)));
            float v = min(min(min(standLine(p, y, -0.760, 0.400, -0.760, 0.400) - 0.060, standLine(p, y, -0.760, 0.280, -0.750, 0.200) - 0.064), min(max(abs(p + 0.750) - 0.090, abs(y - 0.130) - 0.130), standLine(p, y, -0.700, 0.300, -0.620, 0.220) - 0.018)), standLine(p, y, 0.460, 0.120, 0.460, 0.120) - 0.056);
            v = min(v, min(min(standLine(p, y, 0.600, 0.080, 0.720, 0.070) - 0.060, max(abs(p - 0.860) - 0.130, abs(y - 0.070) - 0.070)), standLine(p, y, 0.540, 0.140, 0.500, 0.040) - 0.016));
            float t = min(min(min(standLine(p, y, 0.980, 0.000, 0.980, 0.760) - 0.012, standLine(p, y, 0.980, 0.700, 0.700, 0.660) - 0.010), min(max(max(1.000 * p + 0.000 * y - 0.980, 0.0 - 0.406 * p - 0.914 * y + 0.928), 0.0 - 0.406 * p + 0.914 * y - 0.278), standLine(p, y, -1.000, 0.000, -1.000, 0.300) - 0.016)), standLine(p, y, -1.000, 0.340, -1.000, 0.340) - 0.044);
            d = min(min(q, v), t);
            lamp = 1.4 * (0.010 >= standLine(p, y, 0.060, 0.890, 0.060, 0.890) ? 1.0 : 0.0) + 1.3 * (0.009 >= standLine(p, y, 0.170, 0.860, 0.170, 0.860) ? 1.0 : 0.0) + 1.3 * (0.007 >= min(min(standLine(p, y, -0.180, 0.540, -0.120, 0.510), standLine(p, y, -0.120, 0.510, -0.060, 0.540)), min(standLine(p, y, -0.060, 0.540, 0.000, 0.510), standLine(p, y, 0.000, 0.510, 0.080, 0.540))) ? 1.0 : 0.0) + 1.2 * (0.006 >= min(standLine(p, y, -0.120, 0.440, -0.100, 0.300), standLine(p, y, 0.000, 0.440, -0.010, 0.300)) ? 1.0 : 0.0) + 1.3 * (0.007 >= min(min(standLine(p, y, -0.140, 0.100, -0.060, 0.060), standLine(p, y, -0.060, 0.060, 0.040, 0.100)), min(standLine(p, y, -0.180, 0.050, -0.060, 0.000), standLine(p, y, -0.060, 0.000, 0.080, 0.050))) ? 1.0 : 0.0) + 1.3 * (0.009 >= min(standLine(p, y, -0.780, 0.420, -0.780, 0.420), standLine(p, y, -0.740, 0.420, -0.740, 0.420)) ? 1.0 : 0.0) + 1.2 * (0.006 >= min(min(standLine(p, y, -0.800, 0.220, -0.700, 0.220), standLine(p, y, -0.780, 0.120, -0.780, 0.040)), standLine(p, y, -0.720, 0.120, -0.720, 0.040)) ? 1.0 : 0.0) + 1.3 * (0.008 >= min(standLine(p, y, 0.450, 0.140, 0.450, 0.140), standLine(p, y, 0.490, 0.130, 0.490, 0.130)) ? 1.0 : 0.0) + 1.2 * (0.006 >= min(min(standLine(p, y, 0.760, 0.120, 0.760, 0.020), standLine(p, y, 0.840, 0.120, 0.840, 0.020)), standLine(p, y, 0.920, 0.120, 0.920, 0.020)) ? 1.0 : 0.0);
        }
        else if (kind < 350.5)
        {
            // A duck in the egg and spoon race, and the egg, which has hatched
            float p = b < 0.5 ? x : -x;
            float q = min(min(min(standOval(p + 0.340, y - 0.420, 0.240, 0.150), standLine(p, y, -0.180, 0.500, -0.120, 0.680) - 0.056), min(standLine(p, y, -0.100, 0.760, -0.100, 0.760) - 0.090, standLine(p, y, -0.020, 0.750, 0.100, 0.730) - 0.026)), max(max(0.894 * p - 0.447 * y + 0.671, 0.342 * p + 0.940 * y - 0.343), 0.0 - 0.664 * p - 0.747 * y - 0.002));
            q = min(q, min(min(standLine(p, y, -0.360, 0.280, -0.240, 0.140) - 0.022, standLine(p, y, -0.240, 0.140, -0.100, 0.160) - 0.022), min(standLine(p, y, -0.420, 0.280, -0.600, 0.180) - 0.022, standLine(p, y, -0.600, 0.180, -0.680, 0.260) - 0.022)));
            float v = min(min(min(standLine(p, y, -0.160, 0.440, 0.100, 0.420) - 0.026, standLine(p, y, 0.080, 0.420, 0.380, 0.440) - 0.011), min(standOval(p - 0.460, y - 0.440, 0.090, 0.030), standOval(p - 0.460, y - 0.520, 0.080, 0.070))), standLine(p, y, 0.460, 0.660, 0.460, 0.660) - 0.056);
            v = min(v, max(max(0.0 - 1.000 * p + 0.000 * y + 0.500, 0.316 * p - 0.949 * y + 0.440), 0.316 * p + 0.949 * y - 0.794));
            float t = min(min(min(standLine(p, y, 0.900, 0.000, 0.900, 0.500) - 0.012, standLine(p, y, 1.080, 0.360, 1.080, 0.360) - 0.050), min(standLine(p, y, 1.080, 0.240, 1.080, 0.100) - 0.050, standLine(p, y, 0.800, 0.500, 1.080, 0.500) - 0.010)), standLine(p, y, -0.940, 0.240, -0.940, 0.240) - 0.044);
            t = min(t, min(min(standOval(p + 0.960, y - 0.100, 0.080, 0.090), standLine(p, y, -0.880, 0.120, -0.800, 0.140) - 0.010), standOval(p + 0.770, y - 0.170, 0.024, 0.030)));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.012 >= standLine(p, y, -0.080, 0.790, -0.080, 0.790) ? 1.0 : 0.0) + 1.2 * (0.007 >= min(standLine(p, y, -0.460, 0.440, -0.320, 0.360), standLine(p, y, -0.320, 0.360, -0.180, 0.420)) ? 1.0 : 0.0) + 1.2 * (0.007 >= min(standLine(p, y, -0.420, 0.500, -0.300, 0.440), standLine(p, y, -0.300, 0.440, -0.200, 0.480)) ? 1.0 : 0.0) + 1.5 * (0.009 >= min(min(standLine(p, y, 0.380, 0.560, 0.420, 0.520), standLine(p, y, 0.420, 0.520, 0.450, 0.570)), min(standLine(p, y, 0.450, 0.570, 0.490, 0.520), standLine(p, y, 0.490, 0.520, 0.540, 0.560))) ? 1.0 : 0.0) + 1.4 * (0.009 >= min(standLine(p, y, 0.450, 0.680, 0.450, 0.680), standLine(p, y, 0.490, 0.680, 0.490, 0.680)) ? 1.0 : 0.0) + 1.2 * (0.007 >= min(standLine(p, y, -0.240, 0.100, -0.100, 0.100), standLine(p, y, -0.660, 0.100, -0.500, 0.100)) ? 1.0 : 0.0) + 1.3 * (0.008 >= standLine(p, y, -0.930, 0.260, -0.930, 0.260) ? 1.0 : 0.0) + 1.4 * (0.007 >= min(min(standLine(p, y, 0.840, 0.460, 0.840, 0.420), standLine(p, y, 0.880, 0.460, 0.880, 0.420)), min(standLine(p, y, 0.940, 0.460, 0.940, 0.420), standLine(p, y, 1.000, 0.460, 1.000, 0.420))) ? 1.0 : 0.0) + 1.3 * (0.008 >= min(min(standLine(p, y, 0.380, 0.780, 0.340, 0.840), standLine(p, y, 0.460, 0.780, 0.460, 0.860)), standLine(p, y, 0.540, 0.780, 0.580, 0.840)) ? 1.0 : 0.0);
        }
        else if (kind < 351.5)
        {
            // A duck who has taken the liner in tow
            float p = b < 0.5 ? x : -x;
            float q = min(min(min(standOval(p + 0.720, y - 0.160, 0.180, 0.120), standLine(p, y, -0.840, 0.220, -0.880, 0.380) - 0.046), min(standLine(p, y, -0.900, 0.440, -0.900, 0.440) - 0.072, standLine(p, y, -0.960, 0.430, -1.060, 0.420) - 0.022)), max(max(0.0 - 0.832 * p - 0.555 * y - 0.372, 0.0 - 0.394 * p + 0.919 * y - 0.483), 0.768 * p - 0.640 * y + 0.574));
            q = min(q, min(standLine(p, y, -0.600, 0.180, -0.360, 0.220), standLine(p, y, -0.360, 0.220, -0.180, 0.340)) - 0.008);
            float v = min(min(min(max(max(0.000 * p + 1.000 * y - 0.440, 0.962 * p - 0.275 * y + 0.121), 0.0 - 0.949 * p - 0.316 * y - 0.108), max(abs(p - 0.400) - 0.520, abs(y - 0.220) - 0.220)), min(max(max(0.000 * p + 1.000 * y - 0.440, 0.962 * p - 0.275 * y - 0.860), 0.0 - 1.000 * p + 0.000 * y + 0.900), max(abs(p - 0.400) - 0.420, abs(y - 0.500) - 0.060))), max(abs(p - 0.400) - 0.320, abs(y - 0.610) - 0.050));
            float t = min(min(min(max(abs(p - 0.180) - 0.054, abs(y - 0.780) - 0.130), max(abs(p - 0.420) - 0.054, abs(y - 0.780) - 0.130)), min(max(abs(p - 0.660) - 0.054, abs(y - 0.780) - 0.130), min(standLine(p, y, -0.100, 0.440, -0.100, 0.860), standLine(p, y, -0.100, 0.860, 0.180, 0.920)) - 0.007)), min(standLine(p, y, 0.220, 0.960, 0.360, 1.020), standLine(p, y, 0.360, 1.020, 0.520, 1.000)) - 0.040);
            d = min(min(q, v), t);
            lamp = 1.4 * (0.011 >= standLine(p, y, -0.920, 0.470, -0.920, 0.470) ? 1.0 : 0.0) + 1.2 * (0.007 >= min(standLine(p, y, -0.820, 0.180, -0.720, 0.110), standLine(p, y, -0.720, 0.110, -0.620, 0.160)) ? 1.0 : 0.0) + 1.4 * (0.012 >= min(min(min(standLine(p, y, -0.020, 0.340, -0.020, 0.340), standLine(p, y, 0.100, 0.340, 0.100, 0.340)), min(standLine(p, y, 0.220, 0.340, 0.220, 0.340), standLine(p, y, 0.340, 0.340, 0.340, 0.340))), min(min(standLine(p, y, 0.460, 0.340, 0.460, 0.340), standLine(p, y, 0.580, 0.340, 0.580, 0.340)), min(standLine(p, y, 0.700, 0.340, 0.700, 0.340), standLine(p, y, 0.820, 0.340, 0.820, 0.340)))) ? 1.0 : 0.0) + 1.3 * (0.009 >= min(min(min(standLine(p, y, 0.040, 0.500, 0.040, 0.500), standLine(p, y, 0.140, 0.500, 0.140, 0.500)), min(standLine(p, y, 0.240, 0.500, 0.240, 0.500), standLine(p, y, 0.340, 0.500, 0.340, 0.500))), min(min(standLine(p, y, 0.440, 0.500, 0.440, 0.500), standLine(p, y, 0.540, 0.500, 0.540, 0.500)), min(standLine(p, y, 0.640, 0.500, 0.640, 0.500), standLine(p, y, 0.740, 0.500, 0.740, 0.500)))) ? 1.0 : 0.0) + 1.2 * (0.008 >= min(min(standLine(p, y, 0.130, 0.860, 0.230, 0.860), standLine(p, y, 0.370, 0.860, 0.470, 0.860)), standLine(p, y, 0.610, 0.860, 0.710, 0.860)) ? 1.0 : 0.0) + 1.1 * (0.006 >= standLine(p, y, -0.180, 0.240, 0.900, 0.240) ? 1.0 : 0.0) + 1.2 * (0.007 >= standLine(p, y, 0.140, 0.610, 0.660, 0.610) ? 1.0 : 0.0);
        }
        else if (kind < 352.5)
        {
            // An elephant on the end of a crane, for knocking down one small house
            float p = b < 0.5 ? x : -x;
            float q = min(min(min(standLine(p, y, -0.300, 0.940, -0.120, 0.620) - 0.012, standOval(p + 0.060, y - 0.440, 0.180, 0.130)), min(standLine(p, y, 0.140, 0.500, 0.140, 0.500) - 0.100, standOval(p - 0.060, y - 0.520, 0.070, 0.100))), min(standLine(p, y, 0.220, 0.460, 0.320, 0.380), standLine(p, y, 0.320, 0.380, 0.340, 0.280)) - 0.030);
            q = min(q, min(min(min(standLine(p, y, -0.160, 0.360, -0.220, 0.220) - 0.040, standLine(p, y, -0.060, 0.340, -0.080, 0.200) - 0.040), min(standLine(p, y, 0.040, 0.340, 0.080, 0.220) - 0.040, standLine(p, y, -0.220, 0.500, -0.300, 0.420) - 0.010)), standLine(p, y, -0.140, 0.600, -0.020, 0.600) - 0.020));
            float v = min(min(min(standLine(p, y, -0.900, 0.240, -0.300, 0.960) - 0.020, standLine(p, y, -0.820, 0.220, -0.260, 0.900) - 0.012), min(standLine(p, y, -0.800, 0.380, -0.720, 0.320) - 0.008, standLine(p, y, -0.680, 0.520, -0.600, 0.460) - 0.008)), standLine(p, y, -0.560, 0.660, -0.480, 0.600) - 0.008);
            v = min(v, min(min(standLine(p, y, -0.440, 0.800, -0.360, 0.740) - 0.008, max(abs(p + 0.900) - 0.110, abs(y - 0.200) - 0.090)), max(abs(p + 0.920) - 0.150, abs(y - 0.070) - 0.050)));
            float t = min(min(min(max(abs(p - 0.680) - 0.130, abs(y - 0.170) - 0.170), max(max(0.000 * p - 1.000 * y + 0.340, 0.707 * p + 0.707 * y - 0.849), 0.0 - 0.707 * p + 0.707 * y + 0.113)), min(max(abs(p - 0.760) - 0.024, abs(y - 0.480) - 0.060), standLine(p, y, 1.000, 0.300, 1.000, 0.300) - 0.044)), standLine(p, y, 1.000, 0.200, 1.000, 0.100) - 0.046);
            t = min(t, min(min(standLine(p, y, 0.980, 0.080, 0.980, 0.000) - 0.016, standLine(p, y, 1.020, 0.080, 1.020, 0.000) - 0.016), standLine(p, y, 1.020, 0.240, 1.080, 0.380) - 0.014));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.011 >= standLine(p, y, 0.170, 0.530, 0.170, 0.530) ? 1.0 : 0.0) + 1.2 * (0.006 >= abs(standOval(p - 0.060, y - 0.520, 0.044, 0.072)) ? 1.0 : 0.0) + 1.2 * (0.008 >= standLine(p, y, 0.180, 0.440, 0.230, 0.400) ? 1.0 : 0.0) + 1.3 * (0.008 >= abs(max(abs(p + 0.880) - 0.050, abs(y - 0.220) - 0.046)) ? 1.0 : 0.0) + 1.2 * (0.014 >= min(min(standLine(p, y, -1.020, 0.070, -1.020, 0.070), standLine(p, y, -0.920, 0.070, -0.920, 0.070)), standLine(p, y, -0.820, 0.070, -0.820, 0.070)) ? 1.0 : 0.0) + 1.4 * (0.007 >= abs(max(abs(p - 0.620) - 0.032, abs(y - 0.220) - 0.036)) ? 1.0 : 0.0) + 1.4 * (0.007 >= abs(max(abs(p - 0.740) - 0.032, abs(y - 0.220) - 0.036)) ? 1.0 : 0.0) + 1.2 * (0.006 >= abs(max(abs(p - 0.680) - 0.028, abs(y - 0.070) - 0.068)) ? 1.0 : 0.0) + 1.2 * (0.008 >= min(standLine(p, y, 0.980, 0.310, 0.980, 0.310), standLine(p, y, 1.020, 0.310, 1.020, 0.310)) ? 1.0 : 0.0) + 1.1 * (0.006 >= min(standLine(p, y, -0.200, 0.440, -0.080, 0.380), standLine(p, y, -0.080, 0.380, 0.020, 0.420)) ? 1.0 : 0.0);
        }
        else if (kind < 353.5)
        {
            // A hedgehog and a cactus on a bench, who would like to sit closer
            float p = b < 0.5 ? x : -x;
            float q = min(min(min(standOval(p + 0.400, y - 0.420, 0.170, 0.160), standOval(p + 0.240, y - 0.380, 0.080, 0.060)), min(standLine(p, y, -0.150, 0.370, -0.150, 0.370) - 0.022, max(max(0.447 * p - 0.894 * y + 0.689, 0.651 * p + 0.759 * y - 0.152), 0.0 - 0.936 * p - 0.351 * y - 0.286))), max(max(0.124 * p - 0.992 * y + 0.598, 0.949 * p + 0.316 * y + 0.145), 0.0 - 0.995 * p + 0.105 * y - 0.475));
            q = min(q, min(min(min(max(max(0.0 - 0.496 * p - 0.868 * y + 0.305, 0.994 * p - 0.110 * y + 0.314), 0.0 - 0.841 * p + 0.541 * y - 0.570), max(max(0.936 * p - 0.351 * y + 0.669, 0.217 * p + 0.976 * y - 0.395), 0.0 - 0.625 * p - 0.781 * y - 0.000)), min(max(max(0.992 * p - 0.124 * y + 0.598, 0.0 - 0.229 * p + 0.973 * y - 0.535), 0.0 - 0.243 * p - 0.970 * y + 0.194), standLine(p, y, -0.320, 0.280, -0.260, 0.160) - 0.018)), standLine(p, y, -0.260, 0.360, -0.140, 0.280) - 0.018));
            float v = min(min(min(standLine(p, y, 0.420, 0.320, 0.420, 0.740) - 0.090, min(standLine(p, y, 0.460, 0.460, 0.620, 0.480), standLine(p, y, 0.620, 0.480, 0.640, 0.660)) - 0.044), min(min(standLine(p, y, 0.380, 0.520, 0.240, 0.540), standLine(p, y, 0.240, 0.540, 0.200, 0.680)) - 0.044, standLine(p, y, 0.420, 0.880, 0.420, 0.880) - 0.040)), max(max(0.0 - 0.707 * p - 0.707 * y + 0.905, 0.000 * p + 1.000 * y - 0.940), 0.707 * p - 0.707 * y + 0.311));
            float t = min(min(min(max(abs(p) - 0.820, abs(y - 0.210) - 0.022), max(abs(p) - 0.820, abs(y - 0.440) - 0.016)), min(max(abs(p) - 0.820, abs(y - 0.540) - 0.016), standLine(p, y, -0.700, 0.560, -0.700, 0.020) - 0.022)), standLine(p, y, 0.700, 0.560, 0.700, 0.020) - 0.022);
            t = min(t, min(min(standLine(p, y, 0.980, 0.000, 0.980, 0.800) - 0.012, standLine(p, y, 0.980, 0.860, 0.980, 0.860) - 0.070), min(standLine(p, y, 0.050, 0.230, 0.050, 0.360) - 0.012, standLine(p, y, 0.050, 0.400, 0.050, 0.400) - 0.036)));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.011 >= standLine(p, y, -0.230, 0.410, -0.230, 0.410) ? 1.0 : 0.0) + 1.2 * (0.006 >= standLine(p, y, -0.240, 0.350, -0.180, 0.340) ? 1.0 : 0.0) + 1.3 * (0.007 >= min(min(min(standLine(p, y, -0.500, 0.460, -0.460, 0.520), standLine(p, y, -0.420, 0.480, -0.400, 0.540)), min(standLine(p, y, -0.340, 0.460, -0.320, 0.520), standLine(p, y, -0.520, 0.360, -0.480, 0.420))), min(standLine(p, y, -0.420, 0.380, -0.400, 0.440), standLine(p, y, -0.460, 0.300, -0.420, 0.350))) ? 1.0 : 0.0) + 1.3 * (0.010 >= min(standLine(p, y, 0.380, 0.680, 0.380, 0.680), standLine(p, y, 0.460, 0.680, 0.460, 0.680)) ? 1.0 : 0.0) + 1.2 * (0.007 >= min(standLine(p, y, 0.380, 0.600, 0.420, 0.580), standLine(p, y, 0.420, 0.580, 0.460, 0.600)) ? 1.0 : 0.0) + 1.1 * (0.005 >= min(min(standLine(p, y, 0.360, 0.320, 0.360, 0.540), standLine(p, y, 0.420, 0.300, 0.420, 0.520)), standLine(p, y, 0.480, 0.320, 0.480, 0.540)) ? 1.0 : 0.0) + 1.5 * (0.010 >= abs(standOval(p - 0.980, y - 0.860, 0.036, 0.036)) ? 1.0 : 0.0) + 1.3 * (0.012 >= standLine(p, y, 0.050, 0.400, 0.050, 0.400) ? 1.0 : 0.0);
        }
        return float3(d, lamp, 0.0);
    }

    float3 standPart23(float kind, float x, float y, float a, float b)
    {
        float s = abs(x);
        float d = 9.0;
        float lamp = 0.0;
        if (kind < 354.5)
        {
            // An elephant on a very small bicycle, and the mouse it belongs to
            float p = b < 0.5 ? x : -x;
            float q = min(min(min(standOval(p + 0.100, y - 0.620, 0.250, 0.170), standLine(p, y, 0.200, 0.740, 0.200, 0.740) - 0.120), min(standOval(p - 0.100, y - 0.750, 0.080, 0.120), min(standLine(p, y, 0.300, 0.700, 0.420, 0.600), standLine(p, y, 0.420, 0.600, 0.400, 0.460)) - 0.036)), standLine(p, y, 0.400, 0.460, 0.340, 0.420) - 0.030);
            q = min(q, min(min(max(max(0.0 - 0.447 * p - 0.894 * y + 0.698, 0.541 * p - 0.841 * y + 0.368), 0.0 - 0.287 * p + 0.958 * y - 0.563), min(standLine(p, y, -0.200, 0.500, -0.100, 0.340), standLine(p, y, -0.100, 0.340, -0.060, 0.200)) - 0.050), min(min(standLine(p, y, -0.020, 0.480, 0.080, 0.380), standLine(p, y, 0.080, 0.380, 0.020, 0.260)) - 0.050, standLine(p, y, -0.340, 0.680, -0.460, 0.580) - 0.012)));
            float v = min(min(min(standLine(p, y, -0.240, 0.130, -0.240, 0.130) - 0.130, standLine(p, y, 0.240, 0.130, 0.240, 0.130) - 0.130), min(min(min(standLine(p, y, -0.240, 0.130, -0.020, 0.130), standLine(p, y, -0.020, 0.130, 0.180, 0.300)), min(standLine(p, y, 0.180, 0.300, -0.120, 0.320), standLine(p, y, -0.120, 0.320, -0.240, 0.130))) - 0.014, standLine(p, y, -0.020, 0.130, -0.130, 0.380) - 0.014)), min(standLine(p, y, 0.240, 0.130, 0.170, 0.400), standLine(p, y, 0.170, 0.400, 0.280, 0.430)) - 0.014);
            v = min(v, max(abs(p + 0.130) - 0.070, abs(y - 0.400) - 0.020));
            float t = min(min(min(standLine(p, y, 0.820, 0.200, 0.820, 0.200) - 0.050, standLine(p, y, 0.780, 0.270, 0.780, 0.270) - 0.032), min(standLine(p, y, 0.870, 0.270, 0.870, 0.270) - 0.032, standLine(p, y, 0.820, 0.130, 0.820, 0.070) - 0.050)), standLine(p, y, 0.780, 0.120, 0.680, 0.200) - 0.014);
            t = min(t, min(min(standLine(p, y, 0.860, 0.120, 0.960, 0.200) - 0.014, standLine(p, y, 0.860, 0.040, 1.000, 0.060) - 0.010), min(standLine(p, y, -0.920, 0.000, -0.920, 0.620) - 0.014, max(abs(p + 0.920) - 0.110, abs(y - 0.620) - 0.070))));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.012 >= standLine(p, y, 0.240, 0.780, 0.240, 0.780) ? 1.0 : 0.0) + 1.2 * (0.007 >= abs(standOval(p - 0.090, y - 0.750, 0.050, 0.086)) ? 1.0 : 0.0) + 1.3 * (0.008 >= abs(standOval(p + 0.240, y - 0.130, 0.086, 0.086)) ? 1.0 : 0.0) + 1.3 * (0.008 >= abs(standOval(p - 0.240, y - 0.130, 0.086, 0.086)) ? 1.0 : 0.0) + 1.1 * (0.006 >= min(standLine(p, y, -0.280, 0.620, -0.140, 0.540), standLine(p, y, -0.140, 0.540, 0.020, 0.580)) ? 1.0 : 0.0) + 1.3 * (0.008 >= standLine(p, y, -0.980, 0.620, -0.880, 0.620) ? 1.0 : 0.0) + 1.3 * (0.008 >= min(standLine(p, y, -0.900, 0.645, -0.860, 0.620), standLine(p, y, -0.860, 0.620, -0.900, 0.595)) ? 1.0 : 0.0) + 1.3 * (0.008 >= min(standLine(p, y, 0.800, 0.210, 0.800, 0.210), standLine(p, y, 0.840, 0.210, 0.840, 0.210)) ? 1.0 : 0.0) + 1.2 * (0.007 >= min(min(standLine(p, y, -0.440, 0.300, -0.560, 0.300), standLine(p, y, -0.460, 0.180, -0.620, 0.180)), standLine(p, y, -0.440, 0.420, -0.520, 0.420)) ? 1.0 : 0.0);
        }
        else if (kind < 355.5)
        {
            // A mouse at the piano, which is a crocodile
            float p = b < 0.5 ? x : -x;
            float q = min(min(min(min(standLine(p, y, -0.140, 0.300, 0.300, 0.340), standLine(p, y, 0.300, 0.340, 0.600, 0.280)) - 0.066, min(standLine(p, y, 0.600, 0.280, 0.820, 0.220), standLine(p, y, 0.820, 0.220, 1.000, 0.100)) - 0.040), min(max(max(1.000 * p + 0.000 * y + 0.160, 0.0 - 0.235 * p + 0.972 * y - 0.387), 0.034 * p - 0.999 * y + 0.245), min(standLine(p, y, -0.180, 0.420, -0.440, 0.620), standLine(p, y, -0.440, 0.620, -0.720, 0.720)) - 0.026)), max(max(0.986 * p + 0.164 * y + 0.099, 0.447 * p + 0.894 * y - 0.349), 0.0 - 0.568 * p - 0.823 * y + 0.206));
            q = min(q, min(min(min(standLine(p, y, -0.120, 0.460, -0.120, 0.460) - 0.056, min(standLine(p, y, 0.020, 0.260, 0.000, 0.040), standLine(p, y, 0.000, 0.040, -0.060, 0.030)) - 0.036), min(min(standLine(p, y, 0.440, 0.260, 0.460, 0.040), standLine(p, y, 0.460, 0.040, 0.400, 0.030)) - 0.036, max(max(0.000 * p - 1.000 * y + 0.380, 0.894 * p + 0.447 * y - 0.277), 0.0 - 0.894 * p + 0.447 * y - 0.134))), max(max(0.000 * p - 1.000 * y + 0.400, 0.894 * p + 0.447 * y - 0.411), 0.0 - 0.894 * p + 0.447 * y - 0.018)));
            q = min(q, min(max(max(0.0 - 0.124 * p - 0.992 * y + 0.437, 0.894 * p + 0.447 * y - 0.532), 0.0 - 0.868 * p + 0.496 * y + 0.079), max(max(0.0 - 0.243 * p - 0.970 * y + 0.480, 0.894 * p + 0.447 * y - 0.644), 0.0 - 0.832 * p + 0.555 * y + 0.172)));
            float v = min(min(min(standLine(p, y, -0.940, 0.520, -0.940, 0.520) - 0.060, standLine(p, y, -1.000, 0.600, -1.000, 0.600) - 0.036), min(standLine(p, y, -0.900, 0.610, -0.900, 0.610) - 0.036, standLine(p, y, -0.960, 0.420, -0.970, 0.320) - 0.060)), min(standLine(p, y, -0.920, 0.400, -0.800, 0.340), standLine(p, y, -0.800, 0.340, -0.720, 0.310)) - 0.016);
            v = min(v, min(min(min(min(standLine(p, y, -0.940, 0.360, -0.800, 0.300), standLine(p, y, -0.800, 0.300, -0.700, 0.300)) - 0.016, max(abs(p + 0.960) - 0.080, abs(y - 0.220) - 0.022)), min(standLine(p, y, -0.960, 0.220, -0.960, 0.020) - 0.014, max(abs(p + 0.960) - 0.080, abs(y - 0.020) - 0.016))), standLine(p, y, -1.020, 0.320, -1.080, 0.200) - 0.010));
            float t = min(min(min(standLine(p, y, -0.600, 0.720, -0.660, 0.900) - 0.010, standLine(p, y, -0.340, 0.600, -0.400, 0.840) - 0.010), min(max(max(0.0 - 0.164 * p + 0.986 * y - 1.026, 1.000 * p + 0.000 * y + 0.360), 0.0 - 0.217 * p - 0.976 * y + 0.742), max(max(0.0 - 0.990 * p - 0.141 * y - 0.583, 0.174 * p - 0.985 * y + 0.890), 0.217 * p + 0.976 * y - 0.742))), max(abs(p - 0.860) - 0.014, abs(y - 0.640) - 0.200));
            t = min(t, min(standLine(p, y, 0.860, 0.440, 0.800, 0.360) - 0.014, standLine(p, y, 0.860, 0.880, 0.860, 0.880) - 0.040));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.012 >= standLine(p, y, -0.110, 0.480, -0.110, 0.480) ? 1.0 : 0.0) + 1.6 * (0.008 >= min(min(min(standLine(p, y, -0.700, 0.255, -0.700, 0.290), standLine(p, y, -0.640, 0.255, -0.640, 0.295)), min(standLine(p, y, -0.580, 0.260, -0.580, 0.300), standLine(p, y, -0.520, 0.265, -0.520, 0.305))), min(min(standLine(p, y, -0.460, 0.265, -0.460, 0.310), standLine(p, y, -0.400, 0.270, -0.400, 0.315)), min(standLine(p, y, -0.340, 0.270, -0.340, 0.320), standLine(p, y, -0.280, 0.275, -0.280, 0.325)))) ? 1.0 : 0.0) + 1.4 * (0.008 >= min(min(standLine(p, y, -0.620, 0.680, -0.610, 0.640), standLine(p, y, -0.520, 0.640, -0.510, 0.600)), min(standLine(p, y, -0.420, 0.590, -0.410, 0.550), standLine(p, y, -0.320, 0.520, -0.310, 0.480))) ? 1.0 : 0.0) + 1.3 * (0.006 >= min(standLine(p, y, -0.640, 0.900, -0.420, 0.930), standLine(p, y, -0.640, 0.860, -0.420, 0.890)) ? 1.0 : 0.0) + 1.3 * (0.008 >= standLine(p, y, -0.925, 0.540, -0.925, 0.540) ? 1.0 : 0.0) + 1.2 * (0.007 >= min(min(standLine(p, y, 0.000, 0.320, 0.100, 0.280), standLine(p, y, 0.180, 0.340, 0.280, 0.300)), standLine(p, y, 0.360, 0.330, 0.460, 0.290)) ? 1.0 : 0.0) + 1.5 * (0.014 >= standLine(p, y, 0.860, 0.880, 0.860, 0.880) ? 1.0 : 0.0) + 1.3 * (0.008 >= min(min(standLine(p, y, 0.200, 0.700, 0.200, 0.840), standLine(p, y, 0.200, 0.840, 0.280, 0.820)), min(standLine(p, y, 0.420, 0.620, 0.420, 0.760), standLine(p, y, 0.420, 0.760, 0.500, 0.740))) ? 1.0 : 0.0) + 1.3 * (0.018 >= min(standLine(p, y, 0.180, 0.700, 0.180, 0.700), standLine(p, y, 0.400, 0.620, 0.400, 0.620)) ? 1.0 : 0.0);
        }
        else if (kind < 356.5)
        {
            // A camel with a tent pitched between her humps
            float p = b < 0.5 ? x : -x;
            float q = min(min(min(standOval(p + 0.020, y - 0.440, 0.330, 0.110), standOval(p + 0.260, y - 0.560, 0.100, 0.130)), min(standOval(p - 0.240, y - 0.560, 0.100, 0.130), min(min(standLine(p, y, 0.280, 0.440, 0.460, 0.420), standLine(p, y, 0.460, 0.420, 0.520, 0.620)), standLine(p, y, 0.520, 0.620, 0.560, 0.740)) - 0.044)), standOval(p - 0.620, y - 0.780, 0.090, 0.050));
            q = min(q, min(min(min(standLine(p, y, 0.550, 0.800, 0.520, 0.880) - 0.012, min(standLine(p, y, -0.280, 0.380, -0.320, 0.200), standLine(p, y, -0.320, 0.200, -0.300, 0.020)) - 0.024), min(min(standLine(p, y, -0.180, 0.360, -0.160, 0.200), standLine(p, y, -0.160, 0.200, -0.180, 0.020)) - 0.024, min(standLine(p, y, 0.200, 0.360, 0.180, 0.200), standLine(p, y, 0.180, 0.200, 0.200, 0.020)) - 0.024)), min(standLine(p, y, 0.300, 0.380, 0.340, 0.200), standLine(p, y, 0.340, 0.200, 0.320, 0.020)) - 0.024));
            q = min(q, standLine(p, y, -0.340, 0.480, -0.440, 0.340) - 0.012);
            float v = min(min(min(max(max(0.000 * p - 1.000 * y + 0.540, 0.904 * p + 0.427 * y - 0.375), 0.0 - 0.904 * p + 0.427 * y - 0.393), standLine(p, y, -0.010, 0.900, -0.010, 1.000) - 0.010), min(standLine(p, y, -0.010, 0.880, -0.300, 0.660) - 0.008, standLine(p, y, -0.010, 0.880, 0.280, 0.660) - 0.008)), max(max(0.0 - 1.000 * p + 0.000 * y - 0.000, 0.330 * p - 0.944 * y + 0.878), 0.330 * p + 0.944 * y - 0.944));
            float t = min(min(min(standLine(p, y, -0.780, 0.300, -0.780, 0.300) - 0.046, standLine(p, y, -0.780, 0.200, -0.780, 0.100) - 0.050), min(standLine(p, y, -0.750, 0.220, -0.620, 0.260) - 0.016, standLine(p, y, -0.600, 0.020, -0.600, 0.400) - 0.010)), max(abs(p + 0.600) - 0.040, abs(y - 0.360) - 0.050));
            t = min(t, min(min(min(standLine(p, y, -0.800, 0.080, -0.820, 0.000) - 0.018, standLine(p, y, -0.760, 0.080, -0.740, 0.000) - 0.018), min(standLine(p, y, 0.900, 0.000, 0.900, 0.440) - 0.016, standLine(p, y, 0.900, 0.440, 1.020, 0.400) - 0.020)), standLine(p, y, 0.900, 0.440, 0.780, 0.400) - 0.020));
            t = min(t, min(standLine(p, y, 0.900, 0.440, 0.980, 0.540) - 0.020, standLine(p, y, 0.900, 0.440, 0.820, 0.540) - 0.020));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.010 >= standLine(p, y, 0.610, 0.800, 0.610, 0.800) ? 1.0 : 0.0) + 1.2 * (0.006 >= standLine(p, y, 0.620, 0.755, 0.690, 0.760) ? 1.0 : 0.0) + 1.6 * (0.000 >= max(max(0.000 * p - 1.000 * y + 0.560, 0.970 * p + 0.243 * y - 0.175), 0.0 - 0.970 * p + 0.243 * y - 0.194) ? 1.0 : 0.0) + 1.6 * (0.016 >= standLine(p, y, -0.600, 0.360, -0.600, 0.360) ? 1.0 : 0.0) + 1.2 * (0.007 >= min(min(standLine(p, y, -0.320, 0.420, -0.100, 0.380), standLine(p, y, -0.100, 0.380, 0.100, 0.420)), standLine(p, y, 0.100, 0.420, 0.280, 0.380)) ? 1.0 : 0.0) + 1.2 * (0.008 >= min(min(standLine(p, y, -0.200, 0.460, -0.200, 0.460), standLine(p, y, -0.060, 0.450, -0.060, 0.450)), min(standLine(p, y, 0.080, 0.460, 0.080, 0.460), standLine(p, y, 0.200, 0.440, 0.200, 0.440))) ? 1.0 : 0.0) + 1.2 * (0.006 >= min(standLine(p, y, -0.820, 0.180, -0.740, 0.180), standLine(p, y, -0.820, 0.130, -0.740, 0.130)) ? 1.0 : 0.0) + 1.2 * (0.008 >= min(standLine(p, y, -0.800, 0.310, -0.800, 0.310), standLine(p, y, -0.760, 0.310, -0.760, 0.310)) ? 1.0 : 0.0);
        }
        else if (kind < 357.5)
        {
            // An octopus on point duty, and a car each way
            float p = b < 0.5 ? x : -x;
            float q = min(min(min(standOval(p, y - 0.740, 0.150, 0.170), standOval(p, y - 0.580, 0.110, 0.060)), min(min(min(standLine(p, y, -0.080, 0.560, -0.240, 0.500), standLine(p, y, -0.240, 0.500, -0.400, 0.600)), standLine(p, y, -0.400, 0.600, -0.500, 0.760)) - 0.030, min(min(standLine(p, y, 0.080, 0.560, 0.240, 0.500), standLine(p, y, 0.240, 0.500, 0.400, 0.600)), standLine(p, y, 0.400, 0.600, 0.500, 0.760)) - 0.030)), min(standLine(p, y, -0.070, 0.540, -0.280, 0.400), standLine(p, y, -0.280, 0.400, -0.460, 0.440)) - 0.028);
            q = min(q, min(min(min(min(standLine(p, y, 0.070, 0.540, 0.280, 0.400), standLine(p, y, 0.280, 0.400, 0.460, 0.440)) - 0.028, min(standLine(p, y, -0.040, 0.540, -0.160, 0.360), standLine(p, y, -0.160, 0.360, -0.200, 0.260)) - 0.028), min(min(standLine(p, y, 0.040, 0.540, 0.160, 0.360), standLine(p, y, 0.160, 0.360, 0.200, 0.260)) - 0.028, standLine(p, y, -0.020, 0.520, -0.050, 0.260) - 0.028)), standLine(p, y, 0.020, 0.520, 0.060, 0.260) - 0.028));
            float v = min(min(min(max(abs(p) - 0.200, abs(y - 0.150) - 0.110), max(abs(p) - 0.250, abs(y - 0.030) - 0.030)), min(max(abs(p) - 0.120, abs(y - 0.920) - 0.030), standOval(p, y - 0.980, 0.100, 0.050))), max(abs(p + 0.520) - 0.100, abs(y - 0.860) - 0.090));
            v = min(v, max(abs(p - 0.520) - 0.100, abs(y - 0.860) - 0.090));
            float t = min(min(min(standLine(p, y, -0.920, 0.160, -0.620, 0.160) - 0.070, max(max(0.000 * p - 1.000 * y + 0.220, 0.753 * p + 0.659 * y + 0.337), 0.0 - 0.707 * p + 0.707 * y - 0.820)), min(max(abs(p + 0.780) - 0.080, abs(y - 0.280) - 0.050), standLine(p, y, -0.900, 0.070, -0.900, 0.070) - 0.056)), standLine(p, y, -0.660, 0.070, -0.660, 0.070) - 0.056);
            t = min(t, min(min(standLine(p, y, 0.920, 0.160, 0.620, 0.160) - 0.070, max(abs(p - 0.780) - 0.090, abs(y - 0.280) - 0.060)), min(standLine(p, y, 0.900, 0.070, 0.900, 0.070) - 0.056, standLine(p, y, 0.660, 0.070, 0.660, 0.070) - 0.056)));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.008 >= abs(standOval(p + 0.050, y - 0.740, 0.028, 0.032)) ? 1.0 : 0.0) + 1.4 * (0.008 >= abs(standOval(p - 0.050, y - 0.740, 0.028, 0.032)) ? 1.0 : 0.0) + 1.3 * (0.008 >= min(standLine(p, y, -0.040, 0.640, 0.000, 0.625), standLine(p, y, 0.000, 0.625, 0.040, 0.640)) ? 1.0 : 0.0) + 1.4 * (0.010 >= min(standLine(p, y, -0.580, 0.860, -0.460, 0.860), standLine(p, y, 0.460, 0.860, 0.580, 0.860)) ? 1.0 : 0.0) + 1.4 * (0.014 >= standLine(p, y, 0.000, 0.980, 0.000, 0.980) ? 1.0 : 0.0) + 1.2 * (0.009 >= min(min(standLine(p, y, -0.160, 0.100, -0.060, 0.200), standLine(p, y, -0.040, 0.100, 0.060, 0.200)), standLine(p, y, 0.080, 0.100, 0.180, 0.200)) ? 1.0 : 0.0) + 1.2 * (0.006 >= abs(max(abs(p + 0.780) - 0.050, abs(y - 0.270) - 0.030)) ? 1.0 : 0.0) + 1.2 * (0.006 >= abs(max(abs(p - 0.780) - 0.056, abs(y - 0.280) - 0.034)) ? 1.0 : 0.0) + 1.5 * (0.014 >= min(standLine(p, y, -0.570, 0.170, -0.570, 0.170), standLine(p, y, 0.570, 0.170, 0.570, 0.170)) ? 1.0 : 0.0) + 1.2 * (0.008 >= min(min(min(standLine(p, y, -0.180, 0.480, -0.180, 0.480), standLine(p, y, -0.280, 0.520, -0.280, 0.520)), min(standLine(p, y, -0.360, 0.570, -0.360, 0.570), standLine(p, y, 0.180, 0.480, 0.180, 0.480))), min(min(standLine(p, y, 0.280, 0.520, 0.280, 0.520), standLine(p, y, 0.360, 0.570, 0.360, 0.570)), min(standLine(p, y, -0.180, 0.340, -0.180, 0.340), standLine(p, y, 0.180, 0.340, 0.180, 0.340)))) ? 1.0 : 0.0);
        }
        else if (kind < 358.5)
        {
            // Two bats on the washing line, among the socks
            float p = b < 0.5 ? x : -x;
            float q = min(min(min(max(max(0.000 * p + 1.000 * y - 0.800, 0.956 * p - 0.294 * y + 0.331), 0.0 - 0.945 * p - 0.327 * y - 0.154), max(max(0.0 - 0.976 * p - 0.217 * y - 0.256, 0.0 - 0.743 * p - 0.669 * y + 0.027), 0.938 * p + 0.347 * y + 0.135)), min(max(max(0.982 * p - 0.191 * y + 0.251, 0.781 * p - 0.625 * y + 0.408), 0.0 - 0.951 * p + 0.310 * y - 0.343), standLine(p, y, -0.270, 0.280, -0.270, 0.280) - 0.070)), max(max(0.640 * p + 0.768 * y + 0.012, 0.707 * p - 0.707 * y + 0.339), 0.0 - 0.978 * p + 0.210 * y - 0.377));
            q = min(q, min(min(max(max(0.0 - 0.640 * p + 0.768 * y - 0.334, 0.978 * p + 0.210 * y + 0.151), 0.0 - 0.707 * p - 0.707 * y - 0.042), standLine(p, y, -0.340, 0.800, -0.340, 0.880) - 0.012), standLine(p, y, -0.200, 0.800, -0.200, 0.880) - 0.012));
            float v = min(min(min(max(max(0.000 * p + 1.000 * y - 0.800, 0.949 * p - 0.316 * y - 0.164), 0.0 - 0.936 * p - 0.351 * y + 0.375), max(max(0.0 - 0.970 * p - 0.243 * y + 0.291, 0.0 - 0.743 * p - 0.669 * y + 0.455), 0.927 * p + 0.375 * y - 0.393)), min(max(max(0.977 * p - 0.214 * y - 0.259, 0.781 * p - 0.625 * y + 0.011), 0.0 - 0.942 * p + 0.336 * y + 0.145), standLine(p, y, 0.270, 0.320, 0.270, 0.320) - 0.070)), max(max(0.640 * p + 0.768 * y - 0.365, 0.707 * p - 0.707 * y - 0.014), 0.0 - 0.978 * p + 0.210 * y + 0.142));
            v = min(v, min(min(max(max(0.0 - 0.640 * p + 0.768 * y - 0.019, 0.978 * p + 0.210 * y - 0.386), 0.0 - 0.707 * p - 0.707 * y + 0.368), standLine(p, y, 0.200, 0.800, 0.200, 0.880) - 0.012), standLine(p, y, 0.340, 0.800, 0.340, 0.880) - 0.012));
            float t = min(min(min(min(min(standLine(p, y, -1.020, 0.920, -0.500, 0.880), standLine(p, y, -0.500, 0.880, 0.000, 0.870)), min(standLine(p, y, 0.000, 0.870, 0.500, 0.880), standLine(p, y, 0.500, 0.880, 1.020, 0.920))) - 0.009, standLine(p, y, -1.020, 0.000, -1.020, 1.000) - 0.022), min(standLine(p, y, 1.020, 0.000, 1.020, 1.000) - 0.022, min(standLine(p, y, -0.620, 0.800, -0.620, 0.580), standLine(p, y, -0.620, 0.580, -0.740, 0.540)) - 0.040)), min(standLine(p, y, -0.820, 0.820, -0.820, 0.600), standLine(p, y, -0.820, 0.600, -0.940, 0.560)) - 0.040);
            t = min(t, min(min(min(max(abs(p - 0.680) - 0.100, abs(y - 0.700) - 0.160), standLine(p, y, 0.620, 0.860, 0.560, 0.720) - 0.034), min(standLine(p, y, 0.740, 0.860, 0.800, 0.720) - 0.034, max(abs(p) - 0.020, abs(y - 0.800) - 0.060))), max(max(0.000 * p - 1.000 * y + 0.020, 0.651 * p + 0.759 * y - 0.106), 0.0 - 0.651 * p + 0.759 * y - 0.106)));
            t = min(t, max(abs(p) - 0.140, abs(y - 0.070) - 0.066));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.012 >= min(min(standLine(p, y, -0.300, 0.280, -0.300, 0.280), standLine(p, y, -0.240, 0.280, -0.240, 0.280)), min(standLine(p, y, 0.240, 0.320, 0.240, 0.320), standLine(p, y, 0.300, 0.320, 0.300, 0.320))) ? 1.0 : 0.0) + 1.3 * (0.006 >= min(min(standLine(p, y, -0.290, 0.320, -0.270, 0.330), standLine(p, y, -0.270, 0.330, -0.250, 0.320)), min(standLine(p, y, 0.250, 0.360, 0.270, 0.370), standLine(p, y, 0.270, 0.370, 0.290, 0.360))) ? 1.0 : 0.0) + 1.3 * (0.006 >= min(standLine(p, y, -0.270, 0.760, -0.270, 0.400), standLine(p, y, 0.270, 0.760, 0.270, 0.440)) ? 1.0 : 0.0) + 1.5 * (0.012 >= min(min(min(standLine(p, y, -0.340, 0.850, -0.340, 0.920), standLine(p, y, -0.200, 0.850, -0.200, 0.920)), min(standLine(p, y, 0.200, 0.850, 0.200, 0.920), standLine(p, y, 0.340, 0.850, 0.340, 0.920))), min(min(standLine(p, y, -0.620, 0.830, -0.620, 0.920), standLine(p, y, -0.820, 0.850, -0.820, 0.930)), min(standLine(p, y, 0.620, 0.860, 0.620, 0.920), standLine(p, y, 0.740, 0.860, 0.740, 0.930)))) ? 1.0 : 0.0) + 1.2 * (0.007 >= min(min(standLine(p, y, -0.660, 0.720, -0.580, 0.720), standLine(p, y, -0.660, 0.660, -0.580, 0.660)), min(standLine(p, y, -0.860, 0.740, -0.780, 0.740), standLine(p, y, -0.860, 0.680, -0.780, 0.680))) ? 1.0 : 0.0) + 1.2 * (0.006 >= min(standLine(p, y, -0.120, 0.050, 0.120, 0.050), standLine(p, y, -0.120, 0.100, 0.120, 0.100)) ? 1.0 : 0.0);
        }
        else if (kind < 359.5)
        {
            // A lion and his scratching post
            float p = b < 0.5 ? x : -x;
            float q = min(min(min(standOval(p + 0.460, y - 0.240, 0.200, 0.150), standLine(p, y, -0.400, 0.300, -0.280, 0.520) - 0.090), min(standLine(p, y, -0.240, 0.700, -0.240, 0.700) - 0.150, standLine(p, y, -0.130, 0.660, -0.130, 0.660) - 0.060)), standLine(p, y, -0.300, 0.850, -0.300, 0.850) - 0.036);
            q = min(q, min(min(min(min(standLine(p, y, -0.240, 0.520, -0.060, 0.620), standLine(p, y, -0.060, 0.620, 0.100, 0.720)) - 0.040, min(standLine(p, y, -0.280, 0.460, -0.080, 0.480), standLine(p, y, -0.080, 0.480, 0.100, 0.540)) - 0.040), min(standLine(p, y, -0.400, 0.100, -0.260, 0.050) - 0.050, min(standLine(p, y, -0.640, 0.180, -0.800, 0.140), standLine(p, y, -0.800, 0.140, -0.900, 0.300)) - 0.014)), standLine(p, y, -0.900, 0.320, -0.900, 0.320) - 0.036));
            float v = min(min(min(standLine(p, y, 0.220, 0.100, 0.220, 0.840) - 0.076, max(abs(p - 0.220) - 0.230, abs(y - 0.030) - 0.030)), min(max(abs(p - 0.220) - 0.190, abs(y - 0.920) - 0.022), standLine(p, y, 0.360, 0.900, 0.380, 0.660) - 0.008)), standLine(p, y, 0.380, 0.630, 0.380, 0.630) - 0.036);
            float t = min(min(min(max(abs(p - 0.800) - 0.200, abs(y - 0.200) - 0.100), max(abs(p - 0.800) - 0.200, abs(y - 0.360) - 0.080)), min(standLine(p, y, 0.600, 0.120, 0.600, 0.340) - 0.040, standLine(p, y, 1.000, 0.120, 1.000, 0.340) - 0.040)), standLine(p, y, 0.720, 0.000, 0.720, 0.100) - 0.010);
            t = min(t, min(min(min(standLine(p, y, 0.900, 0.000, 0.900, 0.100) - 0.010, standLine(p, y, 0.800, 0.620, 0.800, 0.620) - 0.046), min(standLine(p, y, 0.800, 0.520, 0.800, 0.440) - 0.050, min(standLine(p, y, 0.780, 0.520, 0.680, 0.600), standLine(p, y, 0.680, 0.600, 0.760, 0.660)) - 0.014)), min(standLine(p, y, 0.820, 0.520, 0.920, 0.600), standLine(p, y, 0.920, 0.600, 0.840, 0.660)) - 0.014));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.012 >= standLine(p, y, -0.190, 0.730, -0.190, 0.730) ? 1.0 : 0.0) + 1.3 * (0.008 >= abs(standOval(p + 0.200, y - 0.690, 0.100, 0.100)) ? 1.0 : 0.0) + 1.3 * (0.006 >= min(standLine(p, y, -0.110, 0.660, -0.020, 0.680), standLine(p, y, -0.110, 0.640, -0.020, 0.630)) ? 1.0 : 0.0) + 1.2 * (0.010 >= standLine(p, y, -0.080, 0.670, -0.080, 0.670) ? 1.0 : 0.0) + 1.3 * (0.007 >= min(min(min(standLine(p, y, 0.150, 0.200, 0.290, 0.240), standLine(p, y, 0.150, 0.280, 0.290, 0.320)), min(standLine(p, y, 0.150, 0.360, 0.290, 0.400), standLine(p, y, 0.150, 0.440, 0.290, 0.480))), standLine(p, y, 0.150, 0.780, 0.290, 0.820)) ? 1.0 : 0.0) + 1.6 * (0.008 >= min(min(standLine(p, y, 0.140, 0.740, 0.260, 0.620), standLine(p, y, 0.160, 0.680, 0.280, 0.560)), standLine(p, y, 0.140, 0.620, 0.260, 0.500)) ? 1.0 : 0.0) + 1.3 * (0.008 >= min(standLine(p, y, 0.780, 0.630, 0.780, 0.630), standLine(p, y, 0.820, 0.630, 0.820, 0.630)) ? 1.0 : 0.0) + 1.2 * (0.007 >= min(standLine(p, y, 0.640, 0.300, 0.960, 0.300), standLine(p, y, 0.800, 0.300, 0.800, 0.120)) ? 1.0 : 0.0);
        }
        else if (kind < 360.5)
        {
            // A bear rowing, and the salmon who is telling him when
            float p = b < 0.5 ? x : -x;
            float q = min(min(min(standOval(p + 0.100, y - 0.460, 0.150, 0.190), standLine(p, y, -0.040, 0.740, -0.040, 0.740) - 0.110), min(standLine(p, y, -0.120, 0.840, -0.120, 0.840) - 0.036, standLine(p, y, 0.030, 0.850, 0.030, 0.850) - 0.036)), standOval(p - 0.060, y - 0.710, 0.062, 0.042));
            q = min(q, min(min(standLine(p, y, -0.100, 0.560, 0.060, 0.460), standLine(p, y, 0.060, 0.460, 0.200, 0.440)) - 0.040, min(standLine(p, y, -0.040, 0.540, 0.100, 0.400), standLine(p, y, 0.100, 0.400, 0.200, 0.420)) - 0.040));
            float v = min(min(min(max(max(0.000 * p + 1.000 * y - 0.360, 0.682 * p - 0.731 * y - 0.351), 0.0 - 0.202 * p - 0.979 * y + 0.199), max(max(0.0 - 0.759 * p - 0.651 * y - 0.343, 0.000 * p - 1.000 * y + 0.080), 0.202 * p + 0.979 * y - 0.199)), min(standLine(p, y, -0.800, 0.370, 0.920, 0.370) - 0.020, min(standLine(p, y, 0.260, 0.460, 0.020, 0.300), standLine(p, y, 0.020, 0.300, -0.240, 0.060)) - 0.014)), standOval(p + 0.280, y - 0.020, 0.080, 0.026));
            float t = min(min(min(standOval(p - 0.600, y - 0.620, 0.090, 0.200), max(max(0.000 * p + 1.000 * y - 0.440, 0.486 * p - 0.874 * y + 0.054), 0.0 - 0.981 * p + 0.196 * y + 0.424)), min(max(max(0.0 - 0.486 * p - 0.874 * y + 0.637, 0.981 * p + 0.196 * y - 0.753), 0.000 * p + 1.000 * y - 0.440), max(max(0.894 * p - 0.447 * y - 0.170, 0.0 - 0.949 * p - 0.316 * y + 0.607), 0.000 * p + 1.000 * y - 0.660))), standLine(p, y, 0.540, 0.720, 0.440, 0.760) - 0.012);
            t = min(t, min(min(max(max(1.000 * p + 0.000 * y - 0.440, 0.447 * p + 0.894 * y - 0.912), 0.0 - 0.759 * p - 0.651 * y + 0.803), max(max(0.164 * p - 0.986 * y + 0.638, 0.0 - 1.000 * p + 0.000 * y + 0.320), 0.759 * p + 0.651 * y - 0.803)), min(max(abs(p - 0.600) - 0.080, abs(y - 0.840) - 0.020), max(abs(p - 0.600) - 0.050, abs(y - 0.870) - 0.030))));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.011 >= standLine(p, y, 0.000, 0.770, 0.000, 0.770) ? 1.0 : 0.0) + 1.4 * (0.014 >= standLine(p, y, 0.110, 0.725, 0.110, 0.725) ? 1.0 : 0.0) + 1.2 * (0.007 >= min(min(standLine(p, y, -0.200, 0.500, -0.080, 0.540), standLine(p, y, -0.080, 0.540, 0.020, 0.500)), min(standLine(p, y, -0.220, 0.420, -0.080, 0.460), standLine(p, y, -0.080, 0.460, 0.040, 0.420))) ? 1.0 : 0.0) + 1.4 * (0.012 >= standLine(p, y, 0.570, 0.730, 0.570, 0.730) ? 1.0 : 0.0) + 1.2 * (0.006 >= min(min(standLine(p, y, 0.530, 0.620, 0.600, 0.580), standLine(p, y, 0.600, 0.580, 0.670, 0.620)), min(standLine(p, y, 0.530, 0.540, 0.600, 0.500), standLine(p, y, 0.600, 0.500, 0.670, 0.540))) ? 1.0 : 0.0) + 1.2 * (0.007 >= min(standLine(p, y, -0.620, 0.280, 0.780, 0.280), standLine(p, y, -0.560, 0.180, 0.700, 0.180)) ? 1.0 : 0.0) + 1.3 * (0.008 >= min(min(standLine(p, y, 0.260, 0.900, 0.200, 0.940), standLine(p, y, 0.260, 0.780, 0.180, 0.780)), standLine(p, y, 0.260, 0.680, 0.200, 0.640)) ? 1.0 : 0.0) + 1.3 * (0.008 >= min(min(min(standLine(p, y, -1.000, 0.040, -0.920, 0.070), standLine(p, y, -0.920, 0.070, -0.840, 0.040)), standLine(p, y, -0.840, 0.040, -0.760, 0.070)), min(min(standLine(p, y, 0.720, 0.040, 0.800, 0.070), standLine(p, y, 0.800, 0.070, 0.880, 0.040)), standLine(p, y, 0.880, 0.040, 0.960, 0.070))) ? 1.0 : 0.0);
        }
        else if (kind < 361.5)
        {
            // A seal bringing in the washing up, all of it at once
            float p = b < 0.5 ? x : -x;
            float q = min(min(min(standOval(p + 0.400, y - 0.180, 0.260, 0.120), min(standLine(p, y, -0.280, 0.220, -0.080, 0.340), standLine(p, y, -0.080, 0.340, -0.040, 0.480)) - 0.090), min(standLine(p, y, 0.020, 0.560, 0.020, 0.560) - 0.080, max(max(0.0 - 0.857 * p - 0.514 * y + 0.336, 0.894 * p - 0.447 * y + 0.161), 0.0 - 0.164 * p + 0.986 * y - 0.608))), standLine(p, y, -0.620, 0.140, -0.780, 0.080) - 0.030);
            q = min(q, min(min(max(max(0.316 * p + 0.949 * y + 0.120, 0.0 - 0.919 * p - 0.394 * y - 0.775), 0.555 * p - 0.832 * y + 0.510), max(max(0.0 - 0.832 * p - 0.555 * y - 0.028, 0.0 - 0.401 * p - 0.916 * y + 0.052), 0.621 * p + 0.784 * y - 0.061)), max(max(0.0 - 0.800 * p - 0.600 * y - 0.168, 0.0 - 0.141 * p - 0.990 * y + 0.006), 0.447 * p + 0.894 * y + 0.027)));
            float v = min(min(min(max(abs(p - 0.150) - 0.130, abs(y - 0.660) - 0.016), max(abs(p - 0.140) - 0.110, abs(y - 0.700) - 0.014)), min(max(abs(p - 0.160) - 0.120, abs(y - 0.740) - 0.014), max(abs(p - 0.130) - 0.100, abs(y - 0.780) - 0.014))), max(abs(p - 0.170) - 0.050, abs(y - 0.830) - 0.036));
            v = min(v, min(min(min(standLine(p, y, 0.220, 0.840, 0.260, 0.830), standLine(p, y, 0.260, 0.830, 0.220, 0.800)) - 0.009, standOval(p - 0.140, y - 0.920, 0.070, 0.050)), min(standLine(p, y, 0.200, 0.920, 0.280, 0.980) - 0.012, min(standLine(p, y, 0.080, 0.950, 0.140, 1.010), standLine(p, y, 0.140, 1.010, 0.200, 0.950)) - 0.009)));
            float t = min(min(min(max(abs(p - 0.760) - 0.240, abs(y - 0.240) - 0.030), standLine(p, y, 0.580, 0.220, 0.580, 0.000) - 0.022), min(standLine(p, y, 0.940, 0.220, 0.940, 0.000) - 0.022, standLine(p, y, 0.800, 0.280, 0.800, 0.500) - 0.014)), min(standLine(p, y, 0.800, 0.500, 0.700, 0.500), standLine(p, y, 0.700, 0.500, 0.700, 0.440)) - 0.014);
            t = min(t, min(min(standLine(p, y, 0.980, 0.520, 0.980, 0.520) - 0.046, standLine(p, y, 0.980, 0.420, 0.980, 0.320) - 0.050), min(standLine(p, y, 0.960, 0.420, 0.860, 0.360) - 0.014, max(abs(p - 0.700) - 0.110, abs(y - 0.320) - 0.050))));
            d = min(min(q, v), t);
            lamp = 1.4 * (0.012 >= standLine(p, y, 0.040, 0.580, 0.040, 0.580) ? 1.0 : 0.0) + 1.3 * (0.005 >= min(standLine(p, y, 0.090, 0.560, 0.180, 0.540), standLine(p, y, 0.090, 0.550, 0.170, 0.500)) ? 1.0 : 0.0) + 1.2 * (0.007 >= min(standLine(p, y, -0.500, 0.220, -0.360, 0.260), standLine(p, y, -0.360, 0.260, -0.220, 0.220)) ? 1.0 : 0.0) + 1.4 * (0.006 >= min(min(standLine(p, y, 0.040, 0.680, 0.240, 0.680), standLine(p, y, 0.040, 0.720, 0.240, 0.720)), standLine(p, y, 0.050, 0.760, 0.260, 0.760)) ? 1.0 : 0.0) + 1.4 * (0.010 >= standLine(p, y, 0.140, 0.920, 0.140, 0.920) ? 1.0 : 0.0) + 1.5 * (0.007 >= abs(standOval(p - 0.620, y - 0.400, 0.028, 0.028)) ? 1.0 : 0.0) + 1.5 * (0.007 >= abs(standOval(p - 0.740, y - 0.400, 0.022, 0.022)) ? 1.0 : 0.0) + 1.5 * (0.007 >= abs(standOval(p - 0.680, y - 0.460, 0.018, 0.018)) ? 1.0 : 0.0) + 1.3 * (0.008 >= min(standLine(p, y, 0.960, 0.530, 0.960, 0.530), standLine(p, y, 1.000, 0.530, 1.000, 0.530)) ? 1.0 : 0.0) + 1.2 * (0.007 >= min(standLine(p, y, 0.300, 0.600, 0.340, 0.680), standLine(p, y, 0.000, 0.740, -0.040, 0.820)) ? 1.0 : 0.0);
        }
        else if (kind < 362.5)
        {
            // A frog on a lily leaf, with a motor on it
            float p = b < 0.5 ? x : -x;
            float q = min(min(min(standOval(p + 0.060, y - 0.360, 0.180, 0.130), standOval(p - 0.100, y - 0.520, 0.120, 0.080)), min(standLine(p, y, 0.060, 0.610, 0.060, 0.610) - 0.044, standLine(p, y, 0.170, 0.600, 0.170, 0.600) - 0.044)), min(standLine(p, y, -0.160, 0.320, -0.340, 0.360), standLine(p, y, -0.340, 0.360, -0.220, 0.220)) - 0.036);
            q = min(q, min(standLine(p, y, 0.060, 0.320, 0.100, 0.200) - 0.024, min(standLine(p, y, -0.100, 0.420, -0.360, 0.440), standLine(p, y, -0.360, 0.440, -0.460, 0.400)) - 0.024));
            float v = min(min(min(max(max(0.000 * p - 1.000 * y + 0.140, 0.781 * p + 0.625 * y - 0.494), 0.0 - 0.113 * p + 0.994 * y - 0.189), max(max(0.0 - 0.800 * p - 0.600 * y - 0.268, 0.0 - 0.021 * p + 1.000 * y - 0.231), 0.113 * p - 0.994 * y + 0.189)), min(standOval(p + 0.020, y - 0.180, 0.460, 0.040), max(abs(p + 0.580) - 0.070, abs(y - 0.320) - 0.090))), max(abs(p + 0.580) - 0.024, abs(y - 0.180) - 0.120));
            v = min(v, min(standLine(p, y, -0.520, 0.380, -0.440, 0.400) - 0.012, standLine(p, y, -0.580, 0.030, -0.580, 0.030) - 0.030));
            float t = min(min(min(standLine(p, y, 0.720, 0.050, 0.720, 0.200) - 0.020, max(max(0.000 * p - 1.000 * y + 0.160, 0.919 * p + 0.394 * y - 0.835), 0.0 - 0.919 * p + 0.394 * y + 0.488)), min(max(max(0.0 - 0.981 * p - 0.196 * y + 0.639, 0.814 * p - 0.581 * y - 0.412), 0.0 - 0.316 * p + 0.949 * y - 0.057), max(max(0.981 * p - 0.196 * y - 0.773, 0.0 - 0.814 * p - 0.581 * y + 0.760), 0.316 * p + 0.949 * y - 0.512))), standLine(p, y, 0.980, 0.000, 0.980, 0.560) - 0.012);
            t = min(t, min(min(min(standLine(p, y, 1.060, 0.000, 1.060, 0.400) - 0.012, standLine(p, y, 0.980, 0.560, 0.980, 0.720) - 0.030), min(standLine(p, y, 1.060, 0.400, 1.060, 0.540) - 0.030, standOval(p - 0.380, y - 0.880, 0.050, 0.030))), max(max(0.0 - 0.781 * p - 0.625 * y + 0.846, 0.196 * p + 0.981 * y - 1.020), 0.970 * p - 0.243 * y - 0.155)));
            d = min(min(q, v), t);
            lamp = 1.5 * (0.014 >= min(standLine(p, y, 0.080, 0.620, 0.080, 0.620), standLine(p, y, 0.190, 0.610, 0.190, 0.610)) ? 1.0 : 0.0) + 1.3 * (0.007 >= min(standLine(p, y, 0.040, 0.500, 0.140, 0.470), standLine(p, y, 0.140, 0.470, 0.210, 0.520)) ? 1.0 : 0.0) + 1.3 * (0.008 >= min(min(min(standLine(p, y, -0.720, 0.100, -0.840, 0.200), standLine(p, y, -0.840, 0.200, -0.980, 0.240)), min(standLine(p, y, -0.720, 0.060, -0.880, 0.120), standLine(p, y, -0.880, 0.120, -1.040, 0.120))), standLine(p, y, -0.720, 0.020, -0.900, 0.040)) ? 1.0 : 0.0) + 1.3 * (0.008 >= min(standLine(p, y, -0.630, 0.340, -0.530, 0.340), standLine(p, y, -0.630, 0.290, -0.530, 0.290)) ? 1.0 : 0.0) + 1.2 * (0.010 >= min(min(standLine(p, y, -0.120, 0.400, -0.120, 0.400), standLine(p, y, -0.040, 0.360, -0.040, 0.360)), standLine(p, y, -0.140, 0.320, -0.140, 0.320)) ? 1.0 : 0.0) + 1.2 * (0.006 >= min(standLine(p, y, 0.680, 0.180, 0.700, 0.300), standLine(p, y, 0.760, 0.180, 0.740, 0.300)) ? 1.0 : 0.0) + 1.3 * (0.008 >= min(min(standLine(p, y, 0.520, 0.080, 0.600, 0.050), standLine(p, y, 0.600, 0.050, 0.680, 0.080)), min(min(standLine(p, y, -0.200, 0.050, -0.100, 0.080), standLine(p, y, -0.100, 0.080, 0.000, 0.050)), standLine(p, y, 0.000, 0.050, 0.100, 0.080))) ? 1.0 : 0.0) + 1.3 * (0.008 >= standLine(p, y, 0.410, 0.890, 0.410, 0.890) ? 1.0 : 0.0);
        }
        else if (kind < 363.5)
        {
            // A whale under an umbrella, who is making all of the rain
            float p = b < 0.5 ? x : -x;
            float q = min(min(min(standOval(p + 0.140, y - 0.260, 0.420, 0.200), max(max(0.868 * p + 0.496 * y + 0.258, 0.0 - 0.509 * p - 0.861 * y - 0.049), 0.316 * p + 0.949 * y - 0.152)), min(max(max(0.0 - 0.600 * p - 0.800 * y - 0.160, 0.0 - 0.848 * p - 0.530 * y - 0.502), 0.774 * p + 0.633 * y + 0.366), max(max(0.0 - 0.928 * p - 0.371 * y - 0.594, 0.0 - 0.759 * p + 0.651 * y - 0.963), 0.949 * p - 0.316 * y + 0.885))), standLine(p, y, -0.040, 0.440, -0.040, 0.600) - 0.024);
            q = min(q, standLine(p, y, 0.060, 0.120, -0.040, 0.020) - 0.040);
            float v = min(min(min(max(max(0.000 * p - 1.000 * y + 0.740, 0.447 * p + 0.894 * y - 0.859), 0.0 - 0.447 * p + 0.894 * y - 0.894), standOval(p + 0.040, y - 0.780, 0.420, 0.130)), min(standLine(p, y, -0.040, 0.900, -0.040, 1.020) - 0.012, standLine(p, y, 0.200, 0.740, 0.240, 0.340) - 0.014)), standLine(p, y, 0.240, 0.340, 0.180, 0.180) - 0.014);
            float t = min(min(min(standLine(p, y, 0.740, 0.360, 0.740, 0.360) - 0.050, standLine(p, y, 0.740, 0.260, 0.740, 0.140) - 0.054), min(standLine(p, y, 0.720, 0.120, 0.700, 0.000) - 0.020, standLine(p, y, 0.770, 0.120, 0.790, 0.000) - 0.020)), standLine(p, y, 0.770, 0.260, 0.880, 0.320) - 0.014);
            t = min(t, min(min(max(abs(p - 0.920) - 0.050, abs(y - 0.300) - 0.040), max(abs(p - 0.740) - 0.080, abs(y - 0.420) - 0.014)), standLine(p, y, -1.040, 0.000, -1.040, 0.300) - 0.012));
            d = min(min(q, v), t);
            lamp = 1.5 * (0.014 >= standLine(p, y, 0.160, 0.300, 0.160, 0.300) ? 1.0 : 0.0) + 1.3 * (0.008 >= min(standLine(p, y, 0.260, 0.200, 0.140, 0.160), standLine(p, y, 0.140, 0.160, 0.020, 0.180)) ? 1.0 : 0.0) + 1.2 * (0.007 >= min(min(standLine(p, y, -0.400, 0.140, -0.100, 0.100), standLine(p, y, -0.100, 0.100, 0.160, 0.120)), min(standLine(p, y, -0.340, 0.200, -0.100, 0.160), standLine(p, y, -0.100, 0.160, 0.000, 0.170))) ? 1.0 : 0.0) + 1.5 * (0.010 >= min(min(min(standLine(p, y, -0.040, 0.600, -0.120, 0.670), standLine(p, y, -0.120, 0.670, -0.200, 0.620)), standLine(p, y, -0.200, 0.620, -0.240, 0.520)), min(min(standLine(p, y, -0.040, 0.600, 0.040, 0.670), standLine(p, y, 0.040, 0.670, 0.100, 0.620)), standLine(p, y, 0.100, 0.620, 0.130, 0.520))) ? 1.0 : 0.0) + 1.5 * (0.012 >= min(min(min(standLine(p, y, -0.280, 0.600, -0.280, 0.600), standLine(p, y, -0.300, 0.520, -0.300, 0.520)), min(standLine(p, y, -0.170, 0.560, -0.170, 0.560), standLine(p, y, 0.150, 0.600, 0.150, 0.600))), min(standLine(p, y, 0.080, 0.540, 0.080, 0.540), standLine(p, y, -0.100, 0.520, -0.100, 0.520))) ? 1.0 : 0.0) + 1.2 * (0.006 >= min(min(standLine(p, y, -0.040, 0.900, -0.200, 0.680), standLine(p, y, -0.040, 0.900, 0.120, 0.680)), min(standLine(p, y, -0.040, 0.900, -0.360, 0.720), standLine(p, y, -0.040, 0.900, 0.280, 0.720))) ? 1.0 : 0.0) + 1.3 * (0.008 >= min(standLine(p, y, 0.720, 0.370, 0.720, 0.370), standLine(p, y, 0.760, 0.370, 0.760, 0.370)) ? 1.0 : 0.0) + 1.3 * (0.007 >= standLine(p, y, 0.880, 0.300, 0.960, 0.300) ? 1.0 : 0.0);
        }
        return float3(d, lamp, 0.0);
    }

    // One drawing per compiled variant. _SKY_STAND_<part> and _SKY_SLOT_<n> together name it: drawing = the part's first
    // kind + n. Three hundred drawings in one program timed out in Unity's compiler and every sky went magenta
    // (2026-12-28), so a new part needs its keyword in BOTH places (the #pragma below, a line here with its kinds), and
    // Tools/Build/check_sky_shader.py fails until it has them. A part holds 16 kinds at most.
    #if defined(_SKY_SLOT_1)
        #define SKY_SLOT 1.0
    #elif defined(_SKY_SLOT_2)
        #define SKY_SLOT 2.0
    #elif defined(_SKY_SLOT_3)
        #define SKY_SLOT 3.0
    #elif defined(_SKY_SLOT_4)
        #define SKY_SLOT 4.0
    #elif defined(_SKY_SLOT_5)
        #define SKY_SLOT 5.0
    #elif defined(_SKY_SLOT_6)
        #define SKY_SLOT 6.0
    #elif defined(_SKY_SLOT_7)
        #define SKY_SLOT 7.0
    #elif defined(_SKY_SLOT_8)
        #define SKY_SLOT 8.0
    #elif defined(_SKY_SLOT_9)
        #define SKY_SLOT 9.0
    #elif defined(_SKY_SLOT_10)
        #define SKY_SLOT 10.0
    #elif defined(_SKY_SLOT_11)
        #define SKY_SLOT 11.0
    #elif defined(_SKY_SLOT_12)
        #define SKY_SLOT 12.0
    #elif defined(_SKY_SLOT_13)
        #define SKY_SLOT 13.0
    #elif defined(_SKY_SLOT_14)
        #define SKY_SLOT 14.0
    #elif defined(_SKY_SLOT_15)
        #define SKY_SLOT 15.0
    #else
        #define SKY_SLOT 0.0
    #endif

    #if defined(_SKY_STAND_0)  // kinds 0 to 15
        #define SKY_KIND (0.0 + SKY_SLOT)
        #define SKY_STAND_PART standPart0
    #elif defined(_SKY_STAND_1)  // kinds 16 to 31
        #define SKY_KIND (16.0 + SKY_SLOT)
        #define SKY_STAND_PART standPart1
    #elif defined(_SKY_STAND_2)  // kinds 32 to 47
        #define SKY_KIND (32.0 + SKY_SLOT)
        #define SKY_STAND_PART standPart2
    #elif defined(_SKY_STAND_3)  // kinds 48 to 63
        #define SKY_KIND (48.0 + SKY_SLOT)
        #define SKY_STAND_PART standPart3
    #elif defined(_SKY_STAND_4)  // kinds 64 to 79
        #define SKY_KIND (64.0 + SKY_SLOT)
        #define SKY_STAND_PART standPart4
    #elif defined(_SKY_STAND_5)  // kinds 80 to 95
        #define SKY_KIND (80.0 + SKY_SLOT)
        #define SKY_STAND_PART standPart5
    #elif defined(_SKY_STAND_6)  // kinds 96 to 111
        #define SKY_KIND (96.0 + SKY_SLOT)
        #define SKY_STAND_PART standPart6
    #elif defined(_SKY_STAND_7)  // kinds 112 to 127
        #define SKY_KIND (112.0 + SKY_SLOT)
        #define SKY_STAND_PART standPart7
    #elif defined(_SKY_STAND_8)  // kinds 128 to 143
        #define SKY_KIND (128.0 + SKY_SLOT)
        #define SKY_STAND_PART standPart8
    #elif defined(_SKY_STAND_9)  // kinds 144 to 159
        #define SKY_KIND (144.0 + SKY_SLOT)
        #define SKY_STAND_PART standPart9
    #elif defined(_SKY_STAND_10)  // kinds 160 to 175
        #define SKY_KIND (160.0 + SKY_SLOT)
        #define SKY_STAND_PART standPart10
    #elif defined(_SKY_STAND_11)  // kinds 176 to 191
        #define SKY_KIND (176.0 + SKY_SLOT)
        #define SKY_STAND_PART standPart11
    #elif defined(_SKY_STAND_12)  // kinds 192 to 207
        #define SKY_KIND (192.0 + SKY_SLOT)
        #define SKY_STAND_PART standPart12
    #elif defined(_SKY_STAND_13)  // kinds 208 to 223
        #define SKY_KIND (208.0 + SKY_SLOT)
        #define SKY_STAND_PART standPart13
    #elif defined(_SKY_STAND_14)  // kinds 224 to 239
        #define SKY_KIND (224.0 + SKY_SLOT)
        #define SKY_STAND_PART standPart14
    #elif defined(_SKY_STAND_15)  // kinds 240 to 253
        #define SKY_KIND (240.0 + SKY_SLOT)
        #define SKY_STAND_PART standPart15
    #elif defined(_SKY_STAND_16)  // kinds 254 to 269
        #define SKY_KIND (254.0 + SKY_SLOT)
        #define SKY_STAND_PART standPart16
    #elif defined(_SKY_STAND_17)  // kinds 270 to 285
        #define SKY_KIND (270.0 + SKY_SLOT)
        #define SKY_STAND_PART standPart17
    #elif defined(_SKY_STAND_18)  // kinds 286 to 301
        #define SKY_KIND (286.0 + SKY_SLOT)
        #define SKY_STAND_PART standPart18
    #elif defined(_SKY_STAND_19)  // kinds 302 to 317
        #define SKY_KIND (302.0 + SKY_SLOT)
        #define SKY_STAND_PART standPart19
    #elif defined(_SKY_STAND_20)  // kinds 318 to 333
        #define SKY_KIND (318.0 + SKY_SLOT)
        #define SKY_STAND_PART standPart20
    #elif defined(_SKY_STAND_21)  // kinds 334 to 343
        #define SKY_KIND (334.0 + SKY_SLOT)
        #define SKY_STAND_PART standPart21
    #elif defined(_SKY_STAND_22)  // kinds 344 to 353
        #define SKY_KIND (344.0 + SKY_SLOT)
        #define SKY_STAND_PART standPart22
    #elif defined(_SKY_STAND_23)  // kinds 354 to 363
        #define SKY_KIND (354.0 + SKY_SLOT)
        #define SKY_STAND_PART standPart23
    #endif

    #if defined(SKY_STAND_PART)
    half4 computeStand(float3 dir)
    {
        if (_StandStrength < 0.001) return half4(0.0, 0.0, 0.0, 1.0);
        float ground = max(sqrt(dir.x * dir.x + dir.z * dir.z), 1e-3);
        float up = dir.y / ground - _StandHeight;
        float toward = (dir.x * _StandDirection.x + dir.z * _StandDirection.z) / ground / max(sqrt(_StandDirection.x * _StandDirection.x + _StandDirection.z * _StandDirection.z), 1e-4);
        // The light they all stand against
        float behind = max(toward * 0.5 + 0.5, 0.0);
        behind = 0.30 + 0.70 * behind * behind * behind;
        float glow = _StandGlow * behind * exp(-max(up, 0.0) / 0.20 - max(-up, 0.0) / 0.03) * 0.62;
        float cool = glow * 0.55;
        float warm = glow * _StandWarm * exp(-max(up, 0.0) / 0.08);
        float lamps = 0.0;
        float show = 1.0;
        float kind = SKY_KIND;
        float loose = 1.0 - _StandEven;
        // Nothing is taller than this, so most of the sky stops here
        if (up > 0.0 && up < _StandTall * 1.6)
        {
            float turn = atan2(dir.x, dir.z + 1e-6) / 6.2831853 + 0.5;
            // Far ones, then near ones in front of them
            for (float near = _StandFar < 0.01 ? 1.0 : 0.0; near < 1.5; near += 1.0)
            {
                float many = floor(_StandCount * (near > 0.5 ? 1.0 : 1.9) + 0.5);
                float u = turn * many + 0.37 * near;
                float spot = floor(u);
                float at = spot - many * floor(spot / many);
                float r1 = hash31(float3(at, near * 7.0 + _StandSeed, 1.0));
                float r2 = hash31(float3(at, near * 7.0 + _StandSeed, 2.0));
                float r3 = hash31(float3(at, near * 7.0 + _StandSeed, 3.0));
                float tall = _StandTall * (near > 0.5 ? 1.0 : 0.42) * (1.0 - 0.5 * loose * r1);
                float wide = 6.2831853 / many;
                float x = (u - spot - 0.5 - 0.35 * loose * (r2 - 0.5)) * wide / tall;
                float y = up / tall;
                float3 it = SKY_STAND_PART(kind, x, y, r2, r3);
                float away = it.x * tall;
                float lamp = it.y;
                if (_StandEven < 0.99 && r3 >= 0.93 - 0.35 * loose * (1.0 - _StandFull))
                {
                    away = 9.0;
                    lamp = 0.0;
                }
                if (kind > 2.5 && kind < 3.5)
                {
                    // The wires from each pylon to the next
                    float t = abs(u - spot - 0.5);
                    for (float w = 0.0; w < 2.5; w += 1.0)
                    {
                        float arm = (w < 0.5 ? 0.20 : (w < 1.5 ? 0.25 : 0.17)) * tall / wide;
                        float hang = saturate((t - arm) / (0.5 - arm));
                        if (t >= arm) away = min(away, abs(y - (0.62 + 0.14 * w) + 0.20 * hang * (2.0 - hang)) * tall * 0.9 - 0.0002);
                    }
                }
                float body = 1.0 - smoothstep(-0.0010, 0.0016, away);
                float edge = exp(-abs(away) / 0.0035) * (0.05 + 0.40 * behind * _StandGlow) * (0.55 + 0.45 * near);
                float keep = 1.0 - body * (0.65 + 0.35 * near);
                cool = cool * keep + edge;
                warm = warm * keep + edge * _StandWarm * 0.6;
                lamps = lamps * (1.0 - body) + lamp * (0.45 + 0.55 * near) * (0.55 + 0.45 * r1);
                show *= keep;
            }
        }
        if (up < 0.0 && _StandGround > 0.001)
        {
            // The ground they stand on
            float down = max(-up, 1e-3);
            float fade = exp(-down * 2.2);
            float rough = (valueNoise(float3(dir.x / ground / down * 1.6, dir.z / ground / down * 1.6, _StandSeed)) - 0.5) * exp(-0.035 / down);
            float lit = (0.022 + 0.17 * behind * _StandGlow * fade * fade) * (1.0 + 1.3 * rough);
            cool = lerp(cool, lit, _StandGround);
            warm = lerp(warm, lit * _StandWarm * 0.8 * fade, _StandGround);
            show = 1.0 - _StandGround;
        }
        // Ice and steam are lit half by the sky, everything else by its own lamps
        float pale = abs(kind - 28.0) < 0.5 || abs(kind - 37.0) < 0.5 ? 1.0 : 0.0;
        cool += _StandLamps * lamps * pale;
        warm += _StandLamps * lamps * (1.0 - 0.5 * pale);
        return half4((_CellOverlayColor.rgb * cool + _CoreColor.rgb * warm) * _StandStrength, 1.0 + (show - 1.0) * saturate(_StandStrength));
    }
    #endif

    // ================================================================
    // A SKY THAT IS A SURFACE
    // One sheet all the way round, open to the stars above and below: a blackboard, a drawing office's sheet, a circuit board, a star chart,
    // tiles, patchwork, a letter, a control room. rgb is its light, a is how much of the sky behind still shows.
    // ================================================================

    // How far a point is from a line of joined writing a unit high that runs along x
    float pageWriting(float x, float y, float seed)
    {
        float hand = floor(seed);
        // No two rows break in the same place
        x += 3.4 * hash31(float3(hand, 0.0, 3.0));
        float word = floor(x / 3.4);
        float reach = 1.2 + 1.8 * hash31(float3(word, hand, 1.0));
        if (x - word * 3.4 >= reach) return 9.0;
        float k = floor(x * 1.6);
        float h = hash31(float3(k, hand, 2.0));
        float t = (x * 1.6 - k) * 6.2831853;
        // Some letters stand up, some hang down
        float high = 0.15 + 0.38 * smoothstep(0.62, 0.80, h) - 0.36 * (1.0 - smoothstep(0.12, 0.26, h));
        float slope = high * 0.5 * abs(sin(t)) * 10.05;
        return abs(y + 0.10 - high * (0.5 - 0.5 * cos(t))) / sqrt(1.0 + slope * slope);
    }

    // How far a point is from one of the figures people draw on a board
    float pageFigure(float pick, float x, float y, float a)
    {
        float r = sqrt(x * x + y * y);
        if (pick < 0.5)
        {
            // Two axes and a hill
            float d = min(standLine(x, y, -0.40, -0.34, 0.42, -0.34), standLine(x, y, -0.34, -0.40, -0.34, 0.42));
            float p = (x - 0.02) * 4.2;
            float hill = 0.62 * exp(-p * p);
            float slope = hill * 35.3 * (x - 0.02);
            return abs(x) < 0.36 ? min(d, abs(y + 0.30 - hill) / sqrt(1.0 + slope * slope)) : d;
        }
        if (pick < 1.5)
            return min(abs(r - 0.36), min(standLine(x, y, 0.0, 0.0, 0.36 * cos(a * 6.0), 0.36 * sin(a * 6.0)), standLine(x, y, -0.42, 0.0, 0.42, 0.0)));
        if (pick < 2.5)
        {
            float tip = -0.2 + 0.5 * a;
            float d = min(standLine(x, y, -0.40, -0.30, 0.40, -0.30), standLine(x, y, 0.40, -0.30, tip, 0.36));
            return min(d, min(standLine(x, y, tip, 0.36, -0.40, -0.30), standLine(x, y, tip, 0.36, tip, -0.30)));
        }
        if (pick < 3.5)
        {
            // A box seen from one corner
            float d = abs(max(abs(x + 0.06), abs(y + 0.06)) - 0.27);
            if (x > -0.33 && y > -0.33) d = min(d, abs(max(abs(x - 0.09), abs(y - 0.09)) - 0.27));
            return min(d, min(standLine(x, y, 0.21, 0.21, 0.36, 0.36), min(standLine(x, y, -0.33, 0.21, -0.18, 0.36), standLine(x, y, 0.21, -0.33, 0.36, -0.18))));
        }
        // Three orbits
        float px = x * 0.5 + y * 0.866;
        float py = y * 0.5 - x * 0.866;
        float qx = x * 0.5 - y * 0.866;
        float qy = y * 0.5 + x * 0.866;
        float d = min(abs(sqrt(x * x + 7.0 * y * y) - 0.38), min(abs(sqrt(px * px + 7.0 * py * py) - 0.38), abs(sqrt(qx * qx + 7.0 * qy * qy) - 0.38))) * 0.6;
        return min(d, max(r - 0.05, 0.0));
    }

    // Where the star of one square of the chart stands, and how big it is
    float3 pageStar(float i, float j, float many)
    {
        float k = i - many * floor(i / many);
        return float3(i + 0.5 + 0.7 * (hash31(float3(k, j + _PageSeed, 1.0)) - 0.5), j + 0.5 + 0.7 * (hash31(float3(k, j + _PageSeed, 2.0)) - 0.5), hash31(float3(k, j + _PageSeed, 3.0)));
    }

    half4 computePage(float3 dir)
    {
        if (_PageStrength < 0.001) return half4(0.0, 0.0, 0.0, 1.0);
        float ground = max(sqrt(dir.x * dir.x + dir.z * dir.z), 1e-3);
        float up = dir.y / ground - _PageHeight;
        float many = floor(_PageCount + 0.5);
        float u = (atan2(dir.x, dir.z + 1e-6) / 6.2831853 + 0.5) * many;
        float v = up * many / 6.2831853;
        float edge = 1.0 - smoothstep(_PageTall - 0.02, _PageTall, abs(up));
        float rim = 0.25 * exp(-abs(abs(up) - _PageTall) / 0.012);
        if (edge < 0.001) return half4(_CellOverlayColor.rgb * (rim * _PageStrength), 1.0);
        // It shrinks so, above and below
        float far = 1.0 / (1.0 + up * up);
        // The width of a line, in squares
        float pen = 0.0022 * many / 6.2831853 / max(far, 0.15);
        float cu = floor(u);
        float cv = floor(v);
        float x = u - cu - 0.5;
        float y = v - cv - 0.5;
        cu -= many * floor(cu / many);
        float r1 = hash31(float3(cu, cv + _PageSeed, 1.0));
        float r2 = hash31(float3(cu, cv + _PageSeed, 2.0));
        float r3 = hash31(float3(cu, cv + _PageSeed, 3.0));
        float ax = abs(x);
        float ay = abs(y);
        float g = 0.5 - max(ax, ay);
        float cool = 0.0;
        float warm = 0.0;
        float dark = 1.0;
        if (_PageKind < 0.5)
        {
            // A blackboard, never quite wiped
            float row = floor(v * 4.0);
            float d = ax < 0.47 ? pageWriting(u * 6.0, (v * 4.0 - row - 0.5) * 1.3, row + 40.0 * floor(u / 3.0) + _PageSeed) / 5.2 : 9.0;
            if (r1 < 0.45) d = pageFigure(floor(r2 * 5.0), x * 1.12, y * 1.12, r3) / 1.12;
            float dust = valueNoise(float3(u * 1.3, v * 2.6, 5.0)) * 0.6 + valueNoise(float3(u * 5.0, v * 9.0, 8.0)) * 0.4;
            float chalk = exp(-d / (pen * 1.1)) * (0.45 + 0.9 * valueNoise(float3(u * 60.0, v * 60.0, 2.0)));
            cool = 0.035 + 0.10 * max(dust - 0.35, 0.0) + 0.40 * chalk;
            warm = (r3 > 0.75 ? 0.32 : 0.10) * chalk;
        }
        else if (_PageKind < 1.5)
        {
            // A drawing office's sheet, ruled fine and coarse
            float fine = min(abs(x * 8.0 - floor(x * 8.0 + 0.5)), abs(y * 8.0 - floor(y * 8.0 + 0.5))) / 8.0;
            float ruled = exp(-g / (pen * 0.7));
            cool = 0.10 + 0.05 * exp(-fine / (pen * 0.6)) + 0.10 * ruled;
            warm = 0.03 * ruled;
            if (r1 < 0.75)
            {
                float ink = exp(-pageFigure(floor(r2 * 5.0), x * 1.12, y * 1.12, r3) / 1.12 / (pen * 1.1));
                float cross = min(ax < 0.47 ? ay : 9.0, ay < 0.47 ? ax : 9.0);
                cool += 0.42 * ink + (sin((x + y) * 90.0) > -0.3 ? 0.10 * exp(-cross / (pen * 0.7)) : 0.0);
                warm += 0.20 * ink;
            }
        }
        else if (_PageKind < 2.5)
        {
            // A circuit board: tracks from square to square, pads, and chips six squares apart
            float run = min(ax, ay);
            if (r1 < 0.36) run = min(standLine(x, y, -0.5, 0.0, 0.0, 0.5), standLine(x, y, 0.5, 0.0, 0.0, -0.5));
            else if (r1 < 0.72) run = min(standLine(x, y, -0.5, 0.0, 0.0, -0.5), standLine(x, y, 0.5, 0.0, 0.0, 0.5));
            float r = sqrt(x * x + y * y);
            float pad = 0.0;
            if (r2 > 0.80)
            {
                pad = exp(-max(abs(r - 0.20) - 0.06, 0.0) / pen);
                if (r < 0.20) run = 9.0;
            }
            float U = floor(u / 6.0);
            float V = floor(v / 6.0);
            float X = abs(u - (U + 0.5) * 6.0);
            float Y = v - (V + 0.5) * 6.0;
            float left = u - (U + 0.5) * 6.0;
            U -= floor(many / 6.0) * floor(U / floor(many / 6.0));
            float track = 0.26 * exp(-max(run - 0.05, 0.0) / pen);
            float clear = 1.0;
            cool = 0.035;
            if (hash31(float3(U, V + _PageSeed, 5.0)) >= 0.55)
            {
                float c2 = hash31(float3(U, V + _PageSeed, 6.0));
                float w = 0.9 + 1.2 * c2;
                float h = 0.9 + 1.2 * hash31(float3(U, V + _PageSeed, 7.0));
                float body = max(X - w, abs(Y) - h);
                float pins = max(max(X - w - 0.45, abs(Y) - h), abs(Y * 2.0 - floor(Y * 2.0) - 0.5) / 2.0 - 0.10);
                clear = smoothstep(0.4, 0.6, body);
                cool += 0.20 * exp(-max(pins, 0.0) / pen) * smoothstep(-0.01, 0.01, body) + 0.30 * exp(-abs(body) / pen) + (body < 0.0 ? 0.02 : 0.0);
                float light = sqrt((left + w - 0.25) * (left + w - 0.25) + (Y - h + 0.25) * (Y - h + 0.25));
                if (c2 > 0.4) warm = 0.9 * exp(-max(light - 0.06, 0.0) / (pen * 2.0));
            }
            cool += (track + 0.35 * pad) * clear;
            warm += 0.12 * pad * clear;
        }
        else if (_PageKind < 3.5)
        {
            // A chart of the stars, with somebody's lines between them
            float drawn_ = 9.0;
            float star = 9.0;
            float U = floor(u);
            for (float i = -1.0; i < 1.5; i += 1.0)
            for (float j = -1.0; j < 1.5; j += 1.0)
            {
                float3 a = pageStar(U + i, cv + j, many);
                if (a.z < 0.62)
                {
                    float3 b = pageStar(U + i + 1.0, cv + j, many);
                    drawn_ = min(drawn_, standLine(u, v, a.x, a.y, b.x, b.y));
                }
                if (a.z > 0.42 && a.z < 0.80)
                {
                    float3 c = pageStar(U + i, cv + j + 1.0, many);
                    drawn_ = min(drawn_, standLine(u, v, a.x, a.y, c.x, c.y));
                }
                star = min(star, sqrt((u - a.x) * (u - a.x) + (v - a.y) * (v - a.y)) - 0.03 - 0.05 * a.z);
            }
            float net = min(abs(u / 3.0 - floor(u / 3.0 + 0.5)), abs(v / 3.0 - floor(v / 3.0 + 0.5))) * 3.0;
            float drawn = exp(-drawn_ / (pen * 0.9)) * smoothstep(0.10, 0.16, star);
            star = max(star, 0.0);
            cool = 0.02 + 0.10 * exp(-net / (pen * 0.7)) + 0.45 * drawn + 0.25 * exp(-star / (pen * 2.5));
            warm = 0.75 * exp(-star / pen) + 0.10 * drawn;
            dark = 0.75;
        }
        else if (_PageKind < 4.5)
        {
            // Tiles, a few with a pattern on
            float q = sqrt((ax - 0.5) * (ax - 0.5) + (ay - 0.5) * (ay - 0.5));
            float shine = max((dir.z * 0.85 - dir.x * 0.5) * 0.5 + 0.5, 0.0);
            shine = shine * shine * shine;
            float flower = r2 > 0.72 ? exp(-min(abs(q - 0.36), abs(ax + ay - 0.16)) / (pen * 1.6)) : 0.0;
            float bevel = exp(-g / 0.05) * (x + y > 0.0 ? 1.0 : 0.25);
            float tile = smoothstep(0.012, 0.030, g);
            cool = ((0.04 + 0.07 * r1) * (0.5 + 1.2 * shine) + 0.16 * bevel * (0.35 + shine)) * tile + 0.22 * flower * (0.5 + shine);
            warm = (0.06 * r1 * shine + 0.05 * bevel * shine) * tile + 0.10 * flower;
        }
        else if (_PageKind < 5.5)
        {
            // Patchwork, and the stitches that hold it
            float side = (r2 > 0.5 ? x + y : x - y) > 0.0 ? 1.0 : 0.0;
            if (r3 >= 0.85) side = ax + ay < 0.36 ? 1.0 : 0.0;
            else if (r3 >= 0.6) side = x * y < 0.0 ? 1.0 : 0.0;
            float tone = 0.05 + 0.20 * pow(max(abs(side - r1), 1e-6), 1.5);
            if (hash31(float3(cu, cv + _PageSeed, 4.0)) > 0.5) tone *= 1.0 + 0.35 * sin((x + y * 0.5) * 60.0) * sin((y - x * 0.5) * 60.0);
            tone *= 0.75 + 0.5 * smoothstep(0.0, 0.10, g);
            float along = (ax > ay ? y : x) * 14.0;
            float stitch = exp(-abs(g - 0.05) / (pen * 0.9));
            cool = tone + (abs(along - floor(along) - 0.5) < 0.30 ? 0.32 * stitch : 0.0);
            warm = (hash31(float3(cu, cv + _PageSeed, 7.0)) > 0.70 ? 0.30 * tone : 0.0) + 0.08 * stitch;
        }
        else if (_PageKind < 6.5)
        {
            // A letter, in sheets side by side
            float row = floor(v * 2.0);
            float y2 = v * 2.0 - row - 0.5;
            float sheet = floor(u / 12.0);
            float gap = u / 12.0 - sheet;
            float ink = gap > 0.08 && gap < 0.90 ? exp(-pageWriting(u * 3.0, y2 * 1.25, row * 3.0 + sheet * 7.0 + _PageSeed) / 2.6 / (pen * 1.2)) : 0.0;
            cool = 0.05 + 0.03 * valueNoise(float3(u * 2.0, v * 2.0, 4.0)) + 0.05 * exp(-abs(y2 + 0.18) / 2.0 / (pen * 0.6)) + 0.46 * ink + 0.10 * exp(-max(min(gap, 1.0 - gap) * 12.0 - 0.02, 0.0) / pen);
            warm = 0.16 * exp(-abs(gap - 0.055) * 12.0 / (pen * 0.8)) + 0.13 * ink;
        }
        else
        {
            // A control room: dials, lamps, screens and sliders
            float thin = 0.0;
            float i = floor(x * 5.0);
            if (r1 < 0.3)
            {
                float r = sqrt(x * x + y * y);
                float t = (hash31(float3(cu, cv + _PageSeed, 4.0)) - 0.5) * 4.0;
                float a = atan2(x, y + 1e-6) / 6.2831853 * 20.0;
                thin = 0.32 * exp(-min(abs(r - 0.34), standLine(x, y, 0.0, 0.0, 0.30 * sin(t), 0.30 * cos(t))) / pen);
                if (r > 0.27 && r < 0.34 && abs(a) < 7.0) thin += 0.2 * exp(-abs(a - floor(a + 0.5)) / 20.0 * 6.2831853 * 0.3 / (pen * 0.8));
            }
            else if (r1 < 0.6)
            {
                float j = floor(y * 5.0);
                float lx = x * 5.0 - i - 0.5;
                float ly = y * 5.0 - j - 0.5;
                float lamp = ax < 0.4 && ay < 0.4 ? sqrt(lx * lx + ly * ly) / 5.0 : 9.0;
                thin = 0.12 * exp(-abs(lamp - 0.055) / (pen * 0.8));
                if (hash31(float3(cu * 5.0 + i, cv * 5.0 + j, 9.0 + _PageSeed)) > 0.80 - 0.35 * r2) warm = (0.35 + 0.6 * r3) * exp(-max(lamp - 0.040, 0.0) / (pen * 1.4));
            }
            else if (r1 < 0.8)
            {
                thin = 0.22 * exp(-abs(max(ax - 0.40, ay - 0.30)) / pen);
                if (ax < 0.38 && ay < 0.28) thin += 0.42 * exp(-abs(y - 0.16 * sin(x * (14.0 + 30.0 * r2)) * exp(-x * x * 6.76 * r3 * 2.0)) * 0.45 / (pen * 1.4));
            }
            else if (ax < 0.4)
            {
                float lx = abs(x * 5.0 - i - 0.5) / 5.0;
                float knob = max(lx - 0.055, abs(y - 0.4 * (hash31(float3(cu * 5.0 + i, cv, 3.0)) - 0.5)) - 0.03);
                thin = (ay < 0.25 ? 0.12 * exp(-lx / (pen * 0.8)) : 0.0) + 0.30 * exp(-max(knob, 0.0) / pen);
            }
            cool = 0.04 + 0.03 * r2 + 0.10 * exp(-abs(g - 0.02) / (pen * 0.8)) + thin;
            warm += 0.22 * thin;
        }
        float bright = (0.35 + 0.65 * far) * edge;
        return half4((_CellOverlayColor.rgb * (cool * bright + rim) + _CoreColor.rgb * (warm * bright * _PageWarm)) * _PageStrength, 1.0 - edge * dark * saturate(_PageStrength));
    }

    // ================================================================
    // SHARED FRAGMENT
    // ================================================================

    // The open sky: what every world has, behind all scenery.
    half3 computeOpenSky(float3 dir, float time)
    {
        // 1. Base atmosphere - the living medium
        half3 color = computeAmbient(dir, time);

        // 2. Galactic plane - the bright milky band
        color += computeGalacticPlane(dir, time);

        // 3. Star field - bioluminescent plankton
        color += computeStars(dir, time);

        // 4. Nebulae - ink clouds in the medium
        color += computeNebulae(dir, time);

        // 5. Dust lanes - murky silt (multiplicative)
        color *= computeDust(dir, time);

        // 6. Galactic core - brightness enhancement graded into the plane
        color += computeCore(dir);

        // 7. Andromeda - inline procedural computation
        color += computeAndromeda(dir);

        // 8. Cellular overlay - geometric Voronoi pattern bridging membrane aesthetic
        color += computeCellOverlay(dir, time);

        // 9. Atmosphere bridge - directional haze in membrane palette
        color += computeAtmosphereBridge(dir);
        return color;
    }

    // Lays one piece of scenery over what is behind it, and keeps count of how much of the open sky still shows.
    void lay(half4 layer, inout half3 color, inout half open)
    {
        color = color * layer.w + layer.rgb;
        open *= layer.w;
    }

    // The scenery is worked out first, back to front, and the open sky last and only where it still shows: behind the
    // ground, a hill or a wall it costs nothing. A sky compiles only the scenery it has (its material's keywords, written
    // by the cell kit from its numbers), so what another world wears costs this one neither compile time nor GPU time.
    half4 hyperSeaFrag(float3 viewDir)
    {
        float3 dir = normalize(viewDir);
        float time = _Time.y;
        half3 color = half3(0.0, 0.0, 0.0);
        half open = 1.0;

        #if defined(_SKY_HEAVENS)
        // Shafts of light, curtains and currents: lit water
        color += computeShafts(dir, time);
        color += computeCurtains(dir, time);
        color += computeCurrents(dir, time);
        // Sister cells - they stand before the rest, so they shut some of it out
        lay(computeSisters(dir), color, open);
        color += computeHalos(dir);
        lay(computeGlobe(dir), color, open);
        #endif
        #if defined(_SKY_LAND)
        lay(computeRidges(dir), color, open);
        #endif
        #if defined(_SKY_HEAVENS)
        lay(computeClouds(dir), color, open);
        #endif
        #if defined(_SKY_SEA)
        lay(computeSea(dir), color, open);
        #endif
        #if defined(_SKY_LAND)
        lay(computeTown(dir), color, open);
        lay(computeTrunks(dir), color, open);
        lay(computeRock(dir), color, open);
        #endif
        #if defined(_SKY_ROOMS)
        lay(computePanes(dir), color, open);
        lay(computePipe(dir), color, open);
        #endif
        #if defined(SKY_STAND_PART)
        lay(computeStand(dir), color, open);
        #endif
        #if defined(_SKY_ROOMS)
        lay(computePage(dir), color, open);
        lay(computeArches(dir), color, open);
        lay(computeShelves(dir), color, open);
        #endif
        #if defined(_SKY_LAND)
        lay(computeWheels(dir, time), color, open);
        lay(computeGrass(dir, time), color, open);
        #endif
        #if defined(_SKY_ROOMS)
        lay(computeCanvas(dir), color, open);
        lay(computeDrapes(dir), color, open);
        #endif

        if (open > 0.0) color += computeOpenSky(dir, time) * open;
        return half4(color, 1.0);
    }

    ENDCG

    // ================================================================
    // SUBSHADER 1: Unity Skybox (RenderSettings.skybox)
    // Used when assigned as a skybox material in Lighting settings.
    // Vertex positions ARE the view directions.
    // ================================================================

    SubShader
    {
        Tags
        {
            "Queue"="Background"
            "RenderType"="Background"
            "PreviewType"="Skybox"
            "RenderPipeline"="UniversalPipeline"
        }

        Cull Off
        ZWrite Off

        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.0
            // What this sky is made of. shader_feature: a build holds only what some material asks for.
            #pragma shader_feature_local_fragment _ _SKY_HEAVENS
            #pragma shader_feature_local_fragment _ _SKY_LAND
            #pragma shader_feature_local_fragment _ _SKY_SEA
            #pragma shader_feature_local_fragment _ _SKY_ROOMS
            #pragma shader_feature_local_fragment _ _SKY_STAND_0 _SKY_STAND_1 _SKY_STAND_2 _SKY_STAND_3 _SKY_STAND_4 _SKY_STAND_5 _SKY_STAND_6 _SKY_STAND_7 _SKY_STAND_8 _SKY_STAND_9 _SKY_STAND_10 _SKY_STAND_11 _SKY_STAND_12 _SKY_STAND_13 _SKY_STAND_14 _SKY_STAND_15 _SKY_STAND_16 _SKY_STAND_17 _SKY_STAND_18 _SKY_STAND_19 _SKY_STAND_20 _SKY_STAND_21 _SKY_STAND_22 _SKY_STAND_23
            #pragma shader_feature_local_fragment _ _SKY_SLOT_1 _SKY_SLOT_2 _SKY_SLOT_3 _SKY_SLOT_4 _SKY_SLOT_5 _SKY_SLOT_6 _SKY_SLOT_7 _SKY_SLOT_8 _SKY_SLOT_9 _SKY_SLOT_10 _SKY_SLOT_11 _SKY_SLOT_12 _SKY_SLOT_13 _SKY_SLOT_14 _SKY_SLOT_15

            v2f vert(appdata v)
            {
                v2f o;
                o.pos = UnityObjectToClipPos(v.vertex);
                o.viewDir = v.vertex.xyz;
                return o;
            }

            half4 frag(v2f i) : SV_Target
            {
                return hyperSeaFrag(i.viewDir);
            }

            ENDCG
        }
    }

    Fallback Off
}
