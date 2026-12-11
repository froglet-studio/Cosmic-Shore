# Burrowing grazer fauna: bestiary

12 learned species (evolved neural controllers, ParetoSearch over score vs params) and 113 designed species (procedural rule controllers, MAP-Elites over depth x cohesion x signature).

Legend for GIFs: green = flora, brown = tunnels/soil, cream dots = fauna on the surface, red dots = fauna underground.

## Learned species

| Species | Held-out score | Train score | Params (hidden) | Signature metrics |
|---|---|---|---|---|
| **seedcache_squirrow** | 1.000 | 1.000 | 21 (1) | survival 1.0, sustain 1.0, spread 1.0 |
| **rootvole_tunneler** | 0.996 | 1.000 | 21 (1) | survival 0.986, sustain 1.0, tunnels 1.0 |
| **prairie_sentinel** | 0.989 | 1.000 | 181 (11) | survival 1.0, sustain 1.0, fidelity 0.971 |
| **lattice_digger** | 0.983 | 0.985 | 149 (9) | survival 1.0, sustain 1.0, lattice 0.966 |
| **dunghopper** | 0.980 | 1.000 | 21 (1) | survival 0.986, sustain 1.0, hotspots 0.968 |
| **moss_sifter** | 0.979 | 1.000 | 21 (1) | survival 0.944, sustain 1.0, switching 1.0 |
| **ringmouth_grazer** | 0.933 | 1.000 | 69 (4) | survival 1.0, sustain 1.0, ring 0.866 |
| **glasscud_herd** | 0.872 | 0.964 | 149 (9) | survival 0.646, sustain 1.0, cohesion 0.894 |
| **crystal_molerat** | 0.714 | 0.706 | 21 (1) | survival 0.986, sustain 1.0, evenness 0.435 |
| **plowsnout_swarm** | 0.711 | 0.796 | 117 (7) | survival 0.875, sustain 1.0, front 0.662, cohesion 0.0 |
| **furrow_ox** | 0.577 | 0.615 | 53 (3) | survival 1.0, sustain 1.0, furrows 0.049, tunnels 1.0 |
| **loamback_aerator** | 0.534 | 0.534 | 21 (1) | survival 1.0, sustain 1.0, fertility 0.184 |

- **crystal_molerat**: Pruner that only bites the densest flora, keeping prismscape meadows even and stable.
- **dunghopper**: Hopping surface grazer whose dung piles become fertility hotspots that flora rushes to colonise.
- **furrow_ox**: Heavy plough-beast that digs long straight furrows; flora grows in rows along them.
- **glasscud_herd**: Herd ruminant with crystalline cud-plates; grazes in tight herds that move on before a patch collapses.
- **lattice_digger**: Engineer burrower that tunnels specifically beneath flora patches, stitching them into a root-tunnel lattice.
- **loamback_aerator**: Slow segmented loam-swimmer; barely eats, churns soil into rich loam.
- **moss_sifter**: Amphibious-in-soil sifter that switches layers constantly, grazing moss on top and roots below.
- **plowsnout_swarm**: Ground murmuration: a swarm of snouted grazers that sweeps across the map as a moving grazing front.
- **prairie_sentinel**: Colonial burrower that forages near the colony mouth and dives underground to rest; colonies form grazing lawns.
- **ringmouth_grazer**: Grazes in an expanding ring around its burrow, leaving fairy-ring annuli of fresh growth.
- **rootvole_tunneler**: Small blind vole that lives in tunnels and eats roots from below; its tunnels aerate soil so flora above regrows thicker.
- **seedcache_squirrow**: Burrowing seed-hoarder: eats flora, pockets seeds, buries caches that sprout into new meadows on bare ground.

## Designed species

### Herders (cohesion, 12 species)

- **Umbushrew Herder**, fitness 0.951, 40% of time underground, group of 15, 0.73 m, 3 segments, 4 limbs, spade claws, wide muzzle, prism scutes, seed pouch. In game it moves as a herd that can be pinged as one unit.
- **Umbakin Herder**, fitness 0.947, 100% of time underground, group of 14, 1.12 m, 6 segments, 0 limbs, spade claws, drill-snout, fur. In game it moves as a herd that can be pinged as one unit.
- **Zirydrake Herder**, fitness 0.941, 0% of time underground, group of 16, 0.89 m, 4 segments, 4 limbs, pads, probe, prism scutes, seed pouch. In game it moves as a herd that can be pinged as one unit.
- **Pellopod Herder**, fitness 0.938, 61% of time underground, group of 20, 0.61 m, 3 segments, 4 limbs, spade claws, wide muzzle, prism scutes. In game it moves as a herd that can be pinged as one unit.
- **Vespukin Herder**, fitness 0.932, 38% of time underground, group of 20, 0.4 m, 3 segments, 6 limbs, spade claws, wide muzzle, prism scutes. In game it moves as a herd that can be pinged as one unit.
- **Umbiworm Herder**, fitness 0.899, 0% of time underground, group of 17, 0.57 m, 3 segments, 6 limbs, hooves, wide muzzle, prism scutes. In game it moves as a herd that can be pinged as one unit.
- **Skoodrake Herder**, fitness 0.898, 68% of time underground, group of 24, 0.64 m, 4 segments, 4 limbs, spade claws, probe, prism scutes, seed pouch. In game it moves as a herd that can be pinged as one unit.
- **Pellitapir Herder**, fitness 0.898, 100% of time underground, group of 20, 0.83 m, 6 segments, 0 limbs, spade claws, probe, fur. In game it moves as a herd that can be pinged as one unit.
- **Draidrake Herder**, fitness 0.897, 53% of time underground, group of 24, 0.64 m, 3 segments, 4 limbs, spade claws, probe, prism scutes, seed pouch. In game it moves as a herd that can be pinged as one unit.
- **Morudrake Herder**, fitness 0.845, 21% of time underground, group of 39, 0.16 m, 2 segments, 6 limbs, hooves, probe, prism scutes, seed pouch. In game it moves as a herd that can be pinged as one unit.
- **Siliox Herder**, fitness 0.773, 0% of time underground, group of 38, 0.17 m, 2 segments, 6 limbs, hooves, probe, prism scutes, seed pouch. In game it moves as a herd that can be pinged as one unit.
- **Fenuloper Herder**, fitness 0.522, 99% of time underground, group of 12, 1.14 m, 4 segments, 0 limbs, spade claws, wide muzzle, fur. In game it moves as a herd that can be pinged as one unit.

### Pruners (evenness, 3 species)

- **Umbidrake Pruner**, fitness 0.751, 0% of time underground, group of 16, 0.52 m, 2 segments, 6 limbs, hooves, probe, leathery. In game it keeps meadows uniform so prisms read cleanly.
- **Thraoloper Pruner**, fitness 0.751, 0% of time underground, group of 38, 0.18 m, 2 segments, 6 limbs, hooves, probe, prism scutes, seed pouch. In game it keeps meadows uniform so prisms read cleanly.
- **Glimrasnout Pruner**, fitness 0.455, 20% of time underground, group of 15, 0.53 m, 2 segments, 6 limbs, hooves, wide muzzle, leathery. In game it keeps meadows uniform so prisms read cleanly.

### Aerators (fertility, 3 species)

- **Fenushrew Aerator**, fitness 1.0, 15% of time underground, group of 38, 0.2 m, 4 segments, 4 limbs, pads, wide muzzle, leathery. In game it thickens flora that feeds crystal growth.
- **Quorimole Aerator**, fitness 1.0, 27% of time underground, group of 30, 0.24 m, 3 segments, 6 limbs, hooves, drill-snout, prism scutes, seed pouch. In game it thickens flora that feeds crystal growth.
- **Moreldrake Aerator**, fitness 0.932, 8% of time underground, group of 27, 0.33 m, 3 segments, 6 limbs, hooves, wide muzzle, prism scutes. In game it thickens flora that feeds crystal growth.

### Sentinels (fidelity, 1 species)

- **Kelelback Sentinel**, fitness 0.934, 0% of time underground, group of 39, 0.17 m, 2 segments, 6 limbs, hooves, probe, prism scutes, seed pouch. In game it guards a burrow mouth inside the bonded cell.

### Frontsweepers (front, 5 species)

- **Thraupod Frontsweeper**, fitness 0.851, 0% of time underground, group of 12, 0.64 m, 3 segments, 6 limbs, hooves, probe, leathery, seed pouch. In game it sweeps a cell edge clean of flora.
- **Orookin Frontsweeper**, fitness 0.833, 0% of time underground, group of 38, 0.18 m, 2 segments, 6 limbs, hooves, wide muzzle, prism scutes, seed pouch. In game it sweeps a cell edge clean of flora.
- **Brinelvole Frontsweeper**, fitness 0.608, 20% of time underground, group of 26, 0.27 m, 2 segments, 6 limbs, hooves, probe, fur. In game it sweeps a cell edge clean of flora.
- **Talagrub Frontsweeper**, fitness 0.576, 29% of time underground, group of 17, 0.53 m, 3 segments, 6 limbs, hooves, probe, leathery. In game it sweeps a cell edge clean of flora.
- **Thraaesnout Frontsweeper**, fitness 0.576, 24% of time underground, group of 17, 0.53 m, 3 segments, 6 limbs, hooves, probe, leathery. In game it sweeps a cell edge clean of flora.

### Dungsowers (hotspots, 20 species)

- **Goragrub Dungsower**, fitness 1.0, 0% of time underground, group of 35, 0.24 m, 2 segments, 6 limbs, hooves, wide muzzle, fur. In game it plants fertility mines that regrow cover.
- **Zirradrake Dungsower**, fitness 1.0, 0% of time underground, group of 12, 0.64 m, 3 segments, 6 limbs, hooves, probe, leathery, seed pouch. In game it plants fertility mines that regrow cover.
- **Talivole Dungsower**, fitness 1.0, 0% of time underground, group of 26, 0.39 m, 3 segments, 6 limbs, hooves, drill-snout, fur. In game it plants fertility mines that regrow cover.
- **Thraurat Dungsower**, fitness 1.0, 0% of time underground, group of 32, 0.37 m, 4 segments, 4 limbs, pads, drill-snout, prism scutes, seed pouch. In game it plants fertility mines that regrow cover.
- **Orouworm Dungsower**, fitness 1.0, 34% of time underground, group of 29, 0.25 m, 3 segments, 6 limbs, spade claws, drill-snout, prism scutes. In game it plants fertility mines that regrow cover.
- **Orouloper Dungsower**, fitness 1.0, 35% of time underground, group of 40, 0.15 m, 3 segments, 6 limbs, spade claws, drill-snout, prism scutes. In game it plants fertility mines that regrow cover.
- **Morrahopper Dungsower**, fitness 1.0, 37% of time underground, group of 29, 0.3 m, 3 segments, 6 limbs, spade claws, wide muzzle, fur, seed pouch. In game it plants fertility mines that regrow cover.
- **Caviworm Dungsower**, fitness 1.0, 21% of time underground, group of 31, 0.3 m, 3 segments, 6 limbs, hooves, probe, prism scutes. In game it plants fertility mines that regrow cover.
- **Morraloper Dungsower**, fitness 1.0, 44% of time underground, group of 13, 0.97 m, 5 segments, 4 limbs, spade claws, probe, leathery, seed pouch. In game it plants fertility mines that regrow cover.
- **Brinoback Dungsower**, fitness 1.0, 42% of time underground, group of 29, 0.36 m, 3 segments, 4 limbs, spade claws, wide muzzle, fur, seed pouch. In game it plants fertility mines that regrow cover.
- **Oroyloper Dungsower**, fitness 1.0, 48% of time underground, group of 30, 0.28 m, 4 segments, 6 limbs, spade claws, drill-snout, prism scutes. In game it plants fertility mines that regrow cover.
- **Brinelpod Dungsower**, fitness 1.0, 53% of time underground, group of 32, 0.37 m, 5 segments, 4 limbs, spade claws, drill-snout, prism scutes, seed pouch. In game it plants fertility mines that regrow cover.
- **Morelsnout Dungsower**, fitness 1.0, 69% of time underground, group of 12, 0.92 m, 4 segments, 4 limbs, spade claws, probe, prism scutes. In game it plants fertility mines that regrow cover.
- **Fenravole Dungsower**, fitness 1.0, 78% of time underground, group of 31, 0.32 m, 4 segments, 0 limbs, spade claws, wide muzzle, fur. In game it plants fertility mines that regrow cover.
- **Goraeox Dungsower**, fitness 1.0, 77% of time underground, group of 33, 0.27 m, 5 segments, 0 limbs, spade claws, probe, fur, seed pouch. In game it plants fertility mines that regrow cover.
- **Pellychit Dungsower**, fitness 1.0, 62% of time underground, group of 32, 0.39 m, 6 segments, 4 limbs, spade claws, drill-snout, prism scutes, seed pouch. In game it plants fertility mines that regrow cover.
- **Zirelox Dungsower**, fitness 1.0, 85% of time underground, group of 23, 0.47 m, 4 segments, 0 limbs, spade claws, wide muzzle, fur, seed pouch. In game it plants fertility mines that regrow cover.
- **Glimitapir Dungsower**, fitness 1.0, 84% of time underground, group of 31, 0.32 m, 4 segments, 0 limbs, spade claws, wide muzzle, fur, seed pouch. In game it plants fertility mines that regrow cover.
- **Cavelchit Dungsower**, fitness 1.0, 100% of time underground, group of 23, 0.54 m, 6 segments, 0 limbs, spade claws, probe, prism scutes. In game it plants fertility mines that regrow cover.
- **Glimrakin Dungsower**, fitness 1.0, 100% of time underground, group of 20, 0.83 m, 7 segments, 0 limbs, spade claws, probe, fur. In game it plants fertility mines that regrow cover.

### Latticewrights (lattice, 18 species)

- **Draoloper Latticewright**, fitness 1.0, 35% of time underground, group of 24, 0.28 m, 3 segments, 6 limbs, spade claws, probe, fur. In game it links flora patches into a defensible root mesh.
- **Umbasnout Latticewright**, fitness 1.0, 39% of time underground, group of 19, 0.36 m, 3 segments, 6 limbs, spade claws, wide muzzle, prism scutes. In game it links flora patches into a defensible root mesh.
- **Talykin Latticewright**, fitness 1.0, 37% of time underground, group of 37, 0.25 m, 6 segments, 4 limbs, spade claws, drill-snout, prism scutes, seed pouch. In game it links flora patches into a defensible root mesh.
- **Nubuworm Latticewright**, fitness 1.0, 41% of time underground, group of 15, 0.93 m, 3 segments, 4 limbs, spade claws, wide muzzle, prism scutes, seed pouch. In game it links flora patches into a defensible root mesh.
- **Kelaedrake Latticewright**, fitness 1.0, 43% of time underground, group of 33, 0.31 m, 4 segments, 4 limbs, spade claws, drill-snout, leathery. In game it links flora patches into a defensible root mesh.
- **Quorelkin Latticewright**, fitness 1.0, 58% of time underground, group of 20, 0.69 m, 5 segments, 4 limbs, spade claws, wide muzzle, prism scutes. In game it links flora patches into a defensible root mesh.
- **Nubirat Latticewright**, fitness 1.0, 44% of time underground, group of 31, 0.36 m, 5 segments, 4 limbs, spade claws, probe, prism scutes. In game it links flora patches into a defensible root mesh.
- **Oroatapir Latticewright**, fitness 1.0, 67% of time underground, group of 13, 1.01 m, 6 segments, 4 limbs, spade claws, probe, prism scutes, seed pouch. In game it links flora patches into a defensible root mesh.
- **Silushrew Latticewright**, fitness 1.0, 69% of time underground, group of 33, 0.31 m, 4 segments, 4 limbs, spade claws, drill-snout, leathery. In game it links flora patches into a defensible root mesh.
- **Oroaemole Latticewright**, fitness 1.0, 60% of time underground, group of 20, 0.69 m, 5 segments, 4 limbs, spade claws, wide muzzle, prism scutes. In game it links flora patches into a defensible root mesh.
- **Pellavole Latticewright**, fitness 1.0, 84% of time underground, group of 33, 0.34 m, 5 segments, 0 limbs, spade claws, drill-snout, leathery. In game it links flora patches into a defensible root mesh.
- **Umbachit Latticewright**, fitness 1.0, 85% of time underground, group of 33, 0.34 m, 5 segments, 0 limbs, spade claws, drill-snout, leathery. In game it links flora patches into a defensible root mesh.
- **Brinoback Latticewright**, fitness 1.0, 87% of time underground, group of 16, 0.53 m, 4 segments, 0 limbs, spade claws, drill-snout, leathery, seed pouch. In game it links flora patches into a defensible root mesh.
- **Brinusnout Latticewright**, fitness 1.0, 100% of time underground, group of 20, 0.9 m, 7 segments, 0 limbs, spade claws, probe, fur. In game it links flora patches into a defensible root mesh.
- **Zirrasnout Latticewright**, fitness 0.995, 74% of time underground, group of 24, 0.75 m, 4 segments, 0 limbs, spade claws, probe, prism scutes. In game it links flora patches into a defensible root mesh.
- **Gorraloper Latticewright**, fitness 0.975, 18% of time underground, group of 29, 0.32 m, 2 segments, 6 limbs, hooves, drill-snout, prism scutes. In game it links flora patches into a defensible root mesh.
- **Skoelback Latticewright**, fitness 0.962, 17% of time underground, group of 40, 0.15 m, 3 segments, 6 limbs, hooves, wide muzzle, fur, seed pouch. In game it links flora patches into a defensible root mesh.
- **Draamole Latticewright**, fitness 0.893, 19% of time underground, group of 39, 0.16 m, 2 segments, 6 limbs, hooves, probe, prism scutes, seed pouch. In game it links flora patches into a defensible root mesh.

### Ringgrazers (ring, 20 species)

- **Glimelback Ringgrazer**, fitness 1.0, 0% of time underground, group of 18, 0.54 m, 3 segments, 6 limbs, hooves, drill-snout, leathery, seed pouch. In game it clears rings around the ark cell.
- **Fenidrake Ringgrazer**, fitness 1.0, 0% of time underground, group of 13, 1.16 m, 2 segments, 4 limbs, pads, drill-snout, prism scutes. In game it clears rings around the ark cell.
- **Zirosnout Ringgrazer**, fitness 1.0, 16% of time underground, group of 12, 0.77 m, 3 segments, 4 limbs, pads, drill-snout, prism scutes, seed pouch. In game it clears rings around the ark cell.
- **Glimashrew Ringgrazer**, fitness 1.0, 0% of time underground, group of 15, 0.74 m, 3 segments, 4 limbs, pads, wide muzzle, prism scutes, seed pouch. In game it clears rings around the ark cell.
- **Moroworm Ringgrazer**, fitness 1.0, 24% of time underground, group of 19, 0.55 m, 3 segments, 4 limbs, hooves, wide muzzle, leathery, seed pouch. In game it clears rings around the ark cell.
- **Nubaeox Ringgrazer**, fitness 1.0, 33% of time underground, group of 22, 0.31 m, 3 segments, 6 limbs, spade claws, drill-snout, fur. In game it clears rings around the ark cell.
- **Draraback Ringgrazer**, fitness 1.0, 27% of time underground, group of 22, 0.31 m, 3 segments, 6 limbs, hooves, drill-snout, fur, seed pouch. In game it clears rings around the ark cell.
- **Ziryhopper Ringgrazer**, fitness 1.0, 54% of time underground, group of 13, 0.75 m, 4 segments, 4 limbs, spade claws, drill-snout, prism scutes. In game it clears rings around the ark cell.
- **Ziryloper Ringgrazer**, fitness 1.0, 44% of time underground, group of 22, 0.3 m, 3 segments, 6 limbs, spade claws, drill-snout, fur, seed pouch. In game it clears rings around the ark cell.
- **Kelorat Ringgrazer**, fitness 1.0, 40% of time underground, group of 22, 0.29 m, 3 segments, 6 limbs, spade claws, drill-snout, fur, seed pouch. In game it clears rings around the ark cell.
- **Draaehopper Ringgrazer**, fitness 1.0, 75% of time underground, group of 14, 1.06 m, 4 segments, 0 limbs, spade claws, probe, prism scutes. In game it clears rings around the ark cell.
- **Pelluchit Ringgrazer**, fitness 1.0, 61% of time underground, group of 22, 0.31 m, 3 segments, 6 limbs, spade claws, wide muzzle, fur. In game it clears rings around the ark cell.
- **Moripod Ringgrazer**, fitness 1.0, 99% of time underground, group of 13, 0.75 m, 6 segments, 0 limbs, spade claws, drill-snout, prism scutes. In game it clears rings around the ark cell.
- **Skoutapir Ringgrazer**, fitness 1.0, 100% of time underground, group of 16, 1.05 m, 5 segments, 0 limbs, spade claws, drill-snout, prism scutes. In game it clears rings around the ark cell.
- **Nubramole Ringgrazer**, fitness 1.0, 100% of time underground, group of 12, 0.74 m, 6 segments, 0 limbs, spade claws, drill-snout, prism scutes. In game it clears rings around the ark cell.
- **Pellrapod Ringgrazer**, fitness 0.998, 23% of time underground, group of 13, 0.75 m, 3 segments, 4 limbs, pads, drill-snout, prism scutes. In game it clears rings around the ark cell.
- **Oroelloper Ringgrazer**, fitness 0.998, 94% of time underground, group of 19, 0.6 m, 5 segments, 0 limbs, spade claws, wide muzzle, prism scutes. In game it clears rings around the ark cell.
- **Oroiworm Ringgrazer**, fitness 0.994, 61% of time underground, group of 19, 0.6 m, 5 segments, 4 limbs, spade claws, probe, prism scutes. In game it clears rings around the ark cell.
- **Silyshrew Ringgrazer**, fitness 0.992, 47% of time underground, group of 19, 0.55 m, 4 segments, 4 limbs, spade claws, wide muzzle, leathery, seed pouch. In game it clears rings around the ark cell.
- **Skoushrew Ringgrazer**, fitness 0.955, 63% of time underground, group of 17, 0.87 m, 4 segments, 4 limbs, spade claws, probe, prism scutes. In game it clears rings around the ark cell.

### Sifters (switching, 20 species)

- **Umbuox Sifter**, fitness 1.0, 14% of time underground, group of 37, 0.22 m, 3 segments, 4 limbs, pads, wide muzzle, leathery, seed pouch. In game it surfaces to ambush, dives to escape.
- **Fenikin Sifter**, fitness 1.0, 16% of time underground, group of 20, 0.86 m, 5 segments, 4 limbs, pads, drill-snout, prism scutes. In game it surfaces to ambush, dives to escape.
- **Brinraloper Sifter**, fitness 1.0, 16% of time underground, group of 31, 0.35 m, 4 segments, 4 limbs, pads, drill-snout, leathery. In game it surfaces to ambush, dives to escape.
- **Glimidrake Sifter**, fitness 1.0, 24% of time underground, group of 36, 0.19 m, 3 segments, 6 limbs, hooves, drill-snout, prism scutes. In game it surfaces to ambush, dives to escape.
- **Pellipod Sifter**, fitness 1.0, 30% of time underground, group of 36, 0.19 m, 3 segments, 6 limbs, spade claws, drill-snout, prism scutes. In game it surfaces to ambush, dives to escape.
- **Lumuchit Sifter**, fitness 1.0, 34% of time underground, group of 31, 0.3 m, 4 segments, 6 limbs, spade claws, probe, prism scutes. In game it surfaces to ambush, dives to escape.
- **Morohopper Sifter**, fitness 1.0, 30% of time underground, group of 31, 0.3 m, 3 segments, 6 limbs, spade claws, probe, prism scutes. In game it surfaces to ambush, dives to escape.
- **Zirudrake Sifter**, fitness 1.0, 49% of time underground, group of 16, 0.7 m, 4 segments, 4 limbs, spade claws, probe, leathery, seed pouch. In game it surfaces to ambush, dives to escape.
- **Umbykin Sifter**, fitness 1.0, 55% of time underground, group of 19, 0.72 m, 5 segments, 4 limbs, spade claws, wide muzzle, prism scutes. In game it surfaces to ambush, dives to escape.
- **Umbelrat Sifter**, fitness 1.0, 43% of time underground, group of 31, 0.3 m, 3 segments, 6 limbs, spade claws, probe, prism scutes. In game it surfaces to ambush, dives to escape.
- **Lumelshrew Sifter**, fitness 1.0, 54% of time underground, group of 20, 0.83 m, 6 segments, 4 limbs, spade claws, probe, fur. In game it surfaces to ambush, dives to escape.
- **Pellaetapir Sifter**, fitness 1.0, 63% of time underground, group of 12, 0.92 m, 4 segments, 4 limbs, spade claws, probe, prism scutes. In game it surfaces to ambush, dives to escape.
- **Skoomole Sifter**, fitness 1.0, 73% of time underground, group of 13, 0.58 m, 4 segments, 0 limbs, spade claws, probe, leathery, seed pouch. In game it surfaces to ambush, dives to escape.
- **Umbashrew Sifter**, fitness 1.0, 65% of time underground, group of 23, 0.7 m, 4 segments, 4 limbs, spade claws, probe, leathery, seed pouch. In game it surfaces to ambush, dives to escape.
- **Fenelsnout Sifter**, fitness 1.0, 71% of time underground, group of 31, 0.44 m, 5 segments, 0 limbs, spade claws, drill-snout, fur. In game it surfaces to ambush, dives to escape.
- **Kelaekin Sifter**, fitness 1.0, 84% of time underground, group of 12, 0.42 m, 4 segments, 0 limbs, spade claws, drill-snout, leathery, seed pouch. In game it surfaces to ambush, dives to escape.
- **Umbaeshrew Sifter**, fitness 0.998, 15% of time underground, group of 14, 1.01 m, 3 segments, 4 limbs, pads, probe, prism scutes. In game it surfaces to ambush, dives to escape.
- **Nubaepod Sifter**, fitness 0.995, 81% of time underground, group of 31, 0.43 m, 5 segments, 0 limbs, spade claws, drill-snout, fur. In game it surfaces to ambush, dives to escape.
- **Kelytapir Sifter**, fitness 0.984, 83% of time underground, group of 19, 0.4 m, 4 segments, 0 limbs, spade claws, probe, prism scutes, seed pouch. In game it surfaces to ambush, dives to escape.
- **Fenyox Sifter**, fitness 0.975, 80% of time underground, group of 12, 0.62 m, 4 segments, 0 limbs, spade claws, drill-snout, leathery. In game it surfaces to ambush, dives to escape.

### Tunnelers (tunnels, 11 species)

- **Moraeshrew Tunneler**, fitness 1.0, 33% of time underground, group of 36, 0.19 m, 3 segments, 6 limbs, spade claws, drill-snout, prism scutes. In game it undermines prism walls from below.
- **Thrauhopper Tunneler**, fitness 1.0, 35% of time underground, group of 40, 0.15 m, 3 segments, 6 limbs, spade claws, drill-snout, prism scutes. In game it undermines prism walls from below.
- **Brinrachit Tunneler**, fitness 1.0, 57% of time underground, group of 29, 0.31 m, 4 segments, 6 limbs, spade claws, drill-snout, prism scutes. In game it undermines prism walls from below.
- **Moraekin Tunneler**, fitness 1.0, 55% of time underground, group of 29, 0.31 m, 4 segments, 6 limbs, spade claws, drill-snout, fur. In game it undermines prism walls from below.
- **Gorudrake Tunneler**, fitness 1.0, 53% of time underground, group of 31, 0.22 m, 3 segments, 6 limbs, spade claws, drill-snout, prism scutes. In game it undermines prism walls from below.
- **Goraekin Tunneler**, fitness 1.0, 62% of time underground, group of 29, 0.31 m, 4 segments, 6 limbs, spade claws, drill-snout, fur. In game it undermines prism walls from below.
- **Nubavole Tunneler**, fitness 1.0, 69% of time underground, group of 20, 0.69 m, 5 segments, 4 limbs, spade claws, wide muzzle, prism scutes. In game it undermines prism walls from below.
- **Caviloper Tunneler**, fitness 1.0, 68% of time underground, group of 33, 0.27 m, 4 segments, 6 limbs, spade claws, probe, leathery. In game it undermines prism walls from below.
- **Silopod Tunneler**, fitness 1.0, 82% of time underground, group of 33, 0.31 m, 5 segments, 0 limbs, spade claws, drill-snout, leathery. In game it undermines prism walls from below.
- **Drauback Tunneler**, fitness 1.0, 90% of time underground, group of 19, 0.32 m, 4 segments, 0 limbs, spade claws, probe, leathery. In game it undermines prism walls from below.
- **Fenelhopper Tunneler**, fitness 1.0, 100% of time underground, group of 23, 0.67 m, 5 segments, 0 limbs, spade claws, probe, prism scutes. In game it undermines prism walls from below.
