# Hand-over: the game sticks at 36 to 41% "Creating session" (2026-12-28, for Yash)

**State: the stopgap is on `claude/ys-startup-stopgap-1228` (first written on `claude/project-thread-fk44a0`), NOT on
`Ys-work`. Not run in Unity. Pushing to `Ys-work` needs Yash's yes. The lasting fix, load on demand, is on
`claude/ys-load-on-demand-1228` and was merged into `Ys-work` on 2026-12-28 (`Docs/ON_DEMAND_ASSETS.md` there); the two
change the same lists, so `Ys-work` takes one or the other, not both.**

## Cause (inferred for the two laptops; no log of those boots was seen)
- The bar reads 36% once signed in and 41% once the presence lobby is joined. It passes 50% only when the menu's world starts
  laying, after `Menu_Main` has loaded (`BootLoadProgress`). So a bar held at 36-41% is a boot still loading `Menu_Main`.
- `AuthenticationSceneController.LoadMainMenuNetworkedAsync` awaits that load with no time limit, and the Relay retries and the
  offline fallback come after it. A cached sign-in and a new guest take the same path.
- `Menu_Main` hard-references every listed cell and species, so all of them load with it. Listed now, against `2d2a9c5796`
  (Dec 24, which booted on both Yash's and Bidipta's machines): cells 573 / 47, world library 550 / 0, fauna 1,111 / 359,
  flora 3,533 / 621, shapeshifter forms 507 / 28. `Cell.WorldMode` calls `WorldLibrarySO.Load()` in the menu too.
- Files the menu pulls in: 42,657 (3.27 GB on disk) now, 5,644 (0.47 GB) on Dec 24. `cell_kit/fly.py` already says so.

## Measured outside Unity (Amoebius player, offline, one run each, 16 GB cloud machine, raised .NET heap limit)
| | reaches Menu_Main | the menu's load | peak memory |
|---|---|---|---|
| `Ys-work` 398eed013c | 190 s | 155.6 s | 12.8 GB |
| short lists | 32 s | 10.9 s | 4.3 GB |

## The stopgap in this commit (data only)
Cells: the menu's first 47 and the voyage scene's first 14, which are the December 24 lists in the same order (the voyage
scene was added to this stopgap on `claude/ys-startup-stopgap-1228`: it still listed 564 worlds and reached 18,707 files,
now 2,117). World library: the first 12, which did not exist on December 24 and are kept so a mode can still be played in
another world. Spawn Matrix and Shapeshifter shapes: the Dec 24 rows. Species catalog: the
Dec 24 species plus every one the game scenes and those 12 worlds use, each at its old index, with empty slots between. No
cell or creature asset is deleted.
- It takes the newer cells out of the Toy Box, so **it must not reach `bleeding-edge`**: revert it before that merge.
- Both players need it: the cell's index goes over the network.
- Not run: Unity, edit-mode tests, ship gates. The gates that hold these lists (cell kit, species catalog, Spawn Matrix) and tests
  that look for a newer cell or species are expected to fail on it.

## Checked on `claude/ys-startup-stopgap-1228` (from the files, nothing run)
- The menu's list and the voyage scene's list equal December 24's, row for row. No species slot moved, and no December 24
  species is missing.
- Every creature and plant that a build scene or a `Resources` asset reaches is still in the species list (1,051 used,
  1,063 listed), so none stops replicating.
- Files reached: `Menu_Main` 7,385 (564 MB), was 43,552 (3,281 MB). `Voyage` 2,117 (116 MB), was 18,707 with only the
  species list cut.

## The lasting fix (written since: `claude/ys-load-on-demand-1228`)
Load a cell and its species when it is picked, not with the menu. `LazyLoadReference<T>` is not enough: Unity's 6000.3 page says a
standalone player still loads all of them. Resources paths or Addressables would do it (Addressables is not in the manifest). It
touches Garrett's cell kit generators (`cell.py list`, `arenas.py`, `author_ecology_species_catalog.py`).

Seen in the code, not the cause here: `PartySessionService.CreateAsync` and the presence lobby join have no time limit, unlike the
party join (B51).

## Hand test (each laptop)
1. Pull, let Unity finish importing, press Play. Pass: the menu appears.
2. On the new laptop, choose Play as guest and give a name. Pass: the menu appears.
3. Both online: join one party and play Skim Race. Pass: each sees the other fly.
