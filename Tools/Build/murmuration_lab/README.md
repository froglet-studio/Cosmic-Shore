# Murmuration lab: flock behaviours for the HyperSea flyers

`flocklab.py`: numpy 3D flocking simulator (topological k-NN boids, order-parameter metrics, random search, GIF renderer).
`species/<slug>/`: 24 flock behaviours. `species.py` re-simulates and re-renders; `card.md` gives rule, score, result
and a Unity port hint; `metrics.json` has the measured signature. GIFs live in the project files, not in git.

Families: predator-response (shoal-veil, lancet-stream, bellwave, hourglass-swarm); vortex (gyre-moths, spindle-swifts,
corkscrew-larks, halo-dancers); heterogeneous (herald-finches, kite-tail, pulsar-gnats, twinned-flock); shape-morphing
(ribbon-starlings, lattice-wrens, breather-swarm, curtain-drape); environment (thermal-kites, shear-drifters,
roost-funnel, omnicrystal-orbiters); learned, ES-trained MLP controllers (learned-starling, learned-mill,
learned-shapeshifter, learned-scatterer).

Flyer bodies are fauna_kit specs (24): murmur (starling), swift, silkmoth, mayfly, dragonfly, firefly, duskbat, swallow, locust,
hummingbird, hobby (kestrel-like falcon), albatross, butterfly, lacewing, owl, egret, crane, gull, cicada, hornet, flyingfish, pterosaur,
puffin, waxwing, in the Fauna Possession Lab as `lab_export.MURMURATION_FLYERS` (`Docs/Studios/FAUNA_LAB.md` round 12). Nothing is in Unity.
