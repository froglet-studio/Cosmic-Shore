#!/usr/bin/env python3
"""Fly cells in the REAL game, with no Unity: Amoebius (Port/) boots the game's own code under xvfb, the Toy Box swaps
the world in, and pictures are taken as the vessel flies. `cell.py look` draws the prisms and stops there; this shows the
membrane, the shards, the lighting, the plants as they GROW and the creatures as they MOVE.

    dotnet build Port/src/CosmicShore.Player -c Release      # once, and again after C# changes (a few minutes)
    python3 Tools/Build/cell_kit/fly.py medusae plumes       # one boot, one cell after another, from each cell's own SHOTS
    python3 Tools/Build/cell_kit/fly.py medusae --grow 60    # give the plants a minute to grow first

It also prints a census: how many plants of each species stand, and how many prisms each has grown. A picture can miss a plant.
Growth has 3 ms of each frame (FloraGrowthPump), and this machine gets less done in it than a player's: a cell of sixty plants took over
two minutes here to grow what a check on a plant alone does in one. Give it --grow 200 before calling a plant slow.

Pictures: <out>/<key>_<shot>.png and <key>_game.png: the game on the right, `cell.py look`'s picture of the same shot on
the left when there is one. Offline and silent (COSMIC_SHORE_NET=off), on a throwaway profile, at the High preset. Run
ONE at a time: two copies ran a 16 GB machine out of memory. It is not Unity (no Burst, another renderer), so it says
nothing about frame rate on a real machine."""
import argparse, json, math, os, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "Port/tools"), str(pathlib.Path(__file__).resolve().parent)]
import amoebius_markers_run as game  # noqa: E402  (its Player drives the control port)
import sky_look  # noqa: E402


HIGH = {"gfx.Preset": 3, "gfx.BasePreset": 3, "gfx.Adaptive": 0}     # a slow software renderer would drop to Low by itself
PREFS = pathlib.Path.home() / ".local/share/CosmicShore-cellflight/prefs.json"
LOOKS = pathlib.Path(os.environ.get("CELL_LOOK_DIR", "/tmp/cell_looks"))
ASPECT = 16 / 9


def film(shot):
    """The film camera that stands where a SHOTS entry of a cell file does."""
    cam = sky_look.stand(shot)
    a, b, fov = cam["pos"], cam["target"], cam["fov"]
    sideways = min(125, 2 * math.degrees(math.atan(math.tan(math.radians(fov) / 2) * ASPECT)))
    return "camera cell:" + ",".join(f"{k}={v:.2f}" for k, v in zip(("x", "y", "z", "tx", "ty", "tz", "fov"), (*a, *b, sideways)))


def sheet(key, shots, out, width=960):
    from PIL import Image
    h = round(width / ASPECT)
    page = Image.new("RGB", (width * 2, h * len(shots)))
    for i, (name, path) in enumerate(shots):
        for x, p in ((0, LOOKS / f"{key}_{name}.png"), (width, path)):
            if p.exists():
                page.paste(Image.open(p).convert("RGB").resize((width, h)), (x, h * i))
    page.save(out)


KEPT = 12                                                                    # how many of each list stay for a flight
MENU_CATALOG = "Assets/_SO_Assets/Cell Catalogs/Menu Cell Catalog.asset"     # the menu Cell's worlds (author_cell_catalog.py)
LISTS = (MENU_CATALOG, "Assets/Resources/WorldLibrary.asset", "Assets/_SO_Assets/Lifeforms/EcologySpeciesCatalog.asset",
         "Assets/_SO_Assets/Toys/Toy_SpawnMatrix.asset", "Assets/_SO_Assets/Shapeshifters/Shapeshifter Shapes.asset")


def shorten(text):
    """One of LISTS with only its first few entries, where it still names them by reference. The menu loaded everything
    these named: every listed cell and every creature and plant there is. On 2026-12-26 that was 24,700 meshes: over ten
    minutes and 11 GB before a flight began. Since 2026-12-28 the cells and creatures are named by KEY and load when they
    are chosen (Docs/ON_DEMAND_ASSETS.md), so those lists pass through here whole; the plants and the shapeshifters'
    shapes are still references and are still cut. A cell brings its own creatures with it, so a flight misses nothing."""
    one = r"  - .*\n(?:    .*\n)*"
    return re.sub(rf"(?m)^(  (?:worlds|faunas|floras|faunaSpecies|floraSpecies|species):\n)((?:{one})+)",
                  lambda e: e[1] + "".join(re.findall(rf"(?m)^{one}", e[2])[:KEPT]), text)


def offer(cell, keys):
    """A WAITING cell is in no list, so the Toy Box cannot find it, and its files are in Parked/, where the game does not
    look (parked.py): move them into Assets/ and list the cell in the menu's catalog, with the handle the game loads it
    through, until the flight is over. Returns what puts the files back as they were: called with `lists_only` once the
    menu has read its catalog (the lists go back early, so a `cell.py list` run meanwhile is not undone), and whole after
    the last flight. The game loads a cell when it is CHOSEN, through its handle, so the handle and the files stay until
    then: taken away with the lists, every flight of a waiting cell ended in "The world did not change"."""
    wanted = cell.cells(keys)                                                # stops here on a key that is no cell, before a list is touched
    was = {ROOT / p: (ROOT / p).read_bytes() for p in LISTS}
    cell.parked.bring([(m.KEY, m.NAME) for m in wanted], str(ROOT))
    cell.on_demand.forget_index(str(ROOT))
    for p, b in was.items():
        p.write_text(shorten(b.decode()), newline="")
    made = cell.on_demand.ensure([cell.enlist(m, cell.SCENES[:1]) for m in wanted], str(ROOT))
    ours = {p: p.read_bytes() for p in was}

    def put_back(lists_only=False):
        for p, b in was.items():
            # only if nobody has written the file since: a `cell.py list` run while the game loads was undone this way once
            if ours[p] != b and p.read_bytes() == ours[p]:
                p.write_bytes(b)
        if lists_only:
            return
        # Only a cell that still waits: one a `cell.py list` listed during the flight keeps its handle and its files.
        still = [m for m in wanted if m.KEY in cell.waiting.folders()]
        guids = {cell.parked.config_guid(m.KEY, m.NAME) for m in still}
        for handle in made:                                                  # a waiting cell's handle goes with its listing
            if os.path.basename(handle).split(".")[0] in guids and os.path.exists(handle):
                os.remove(handle)
        said = []                                                            # back to Parked/, unless a list names it now
        if cell.parked.settle([m.KEY for m in still], root=str(ROOT), say=said.append, staged=False):
            print("\n".join(said), flush=True)
    return put_back


def set_up(p, query, tries=120):
    """Ask the Toy Box for a world and wait until it is flying. Returns what it could not do, or ''."""
    said = p.cmd("toybox", query).get("output", "").strip()
    print(said)
    if "setting up" not in said:                                             # refused: the world before it is still flying, and would be filmed in its place
        return said or "the Toy Box did not answer"
    for _ in range(tries):
        p.wait(30)
        s = p.cmd("state")
        phase = str(s.get("toybox", ""))
        if any(w in phase for w in ("flying", "stopped")):
            return s.get("toyboxNotes", "") if phase == "flying" else f"{phase}: {s.get('toyboxNotes')}"
    return f"never started flying: {p.cmd('state')}"


def census(p, m):
    """What really stands: plants of each species against the number the cell asked for, and the prisms on each."""
    rows = []
    for species in dict.fromkeys(f["species"] for f in m.FLORA):
        asked = sum(f["count"] for f in m.FLORA if f["species"] == species)
        out = "\n".join(p.cmd("get", f"{species}Flora(Clone) {kind} HealthBlockCount").get("output", "")
                        for kind in ("PhyllotacticFlora", "FigureFlora"))
        prisms = sorted((int(float(x.rsplit("=", 1)[1])) for x in out.splitlines() if "=" in x), reverse=True)
        rows.append(f"  {species:<14} {len(prisms):>3} of {asked:<3} stand, prisms {' '.join(map(str, prisms))}")
    for what in ("FloraGrowingEnabled", "LiveVolume"):
        out = p.cmd("get", f"Cell Cell {what}").get("output", "").strip().splitlines()
        rows.append(f"  {what} {' '.join(x.rsplit('=', 1)[-1].strip() for x in out)}")
    return "\n".join(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("keys", nargs="+", help="cell keys, as in cell_kit/cells/<key>.py")
    ap.add_argument("--vessel", default="Sparrow")
    ap.add_argument("--grow", type=float, default=20, help="seconds of game time before the first picture")
    ap.add_argument("--out", default="/tmp/cell_flights")
    ap.add_argument("--port", type=int, default=47833)
    a = ap.parse_args()
    import cell
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    exe = ROOT / "Port/src/CosmicShore.Player/bin/Release/net10.0/CosmicShore"
    if not exe.exists():
        sys.exit("build the player first: dotnet build Port/src/CosmicShore.Player -c Release")
    env = dict(os.environ, COSMIC_SHORE_PROFILE="cellflight", COSMIC_SHORE_NET="off", COSMIC_SHORE_AUDIO="off")
    PREFS.parent.mkdir(parents=True, exist_ok=True)
    PREFS.write_text(json.dumps({**(json.loads(PREFS.read_text()) if PREFS.exists() else {}), **HIGH}))
    put_back = offer(cell, a.keys)
    try:                                                                     # a launch that fails must not leave the cell listed
        log = open(out / "game.log", "w")
        proc = subprocess.Popen(["xvfb-run", "-a", "-s", "-screen 0 1280x720x24", str(exe), "--frames", "2000000", "--render-from",
                                 "2000000000", "--size", "1280x720", "--control-port", str(a.port)], env=env, stdout=log, stderr=subprocess.STDOUT)
        p, failed, stopped = game.Player(a.port), [], 0
    except BaseException:
        put_back()
        raise
    try:
        p.wait_scene({"Authentication", "Menu_Main"}, 240)
        game.first_run_prompts(p)
        p.wait_scene({"Menu_Main"}, 240)
        put_back(lists_only=True)
        p.wait(60)
        for key in a.keys:
            m = cell.cells([key])[0]
            bad = set_up(p, f"vessel={a.vessel}&cell={m.NAME}")
            if bad:
                print(f"{key}: {bad}"); failed.append(key); continue
            p.wait(int(a.grow * 60))
            print(f"{m.NAME}, after {a.grow:g} s:\n{census(p, m)}", flush=True)
            thrown = (out / "game.log").read_text(errors="replace").count("PrismTrailBuilder.LayBudgetedAsync")
            if thrown > stopped:                                             # it goes on flying, with half a world and no word on the screen
                stopped = thrown
                print(f"{key}: HALF BUILT, the game threw while laying it (see {out / 'game.log'})", flush=True)
                failed.append(key)
            shots = []
            for name, shot in m.SHOTS.items():
                path = out / f"{key}_{name}.png"
                p.do(film(shot))
                p.wait(4)
                p.cmd("screenshot", str(path))
                shots.append((name, path))
            p.do("camera game")
            sheet(key, shots, out / f"{key}_game.png")
            print(f"{key}: {out / f'{key}_game.png'}", flush=True)
    finally:
        put_back()
        try:
            p.cmd("quit", timeout=10)
        except Exception:
            pass
        try:
            proc.wait(30)
        except subprocess.TimeoutExpired:
            proc.terminate()
    if failed:
        sys.exit(f"not flown, or not whole: {' '.join(failed)}")


if __name__ == "__main__":
    main()
