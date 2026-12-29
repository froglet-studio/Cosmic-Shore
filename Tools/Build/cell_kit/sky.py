#!/usr/bin/env python3
"""See skies in the REAL game with no Unity: Amoebius boots the game and each sky of parts/skies.py is tried on in turn,
photographed four ways round from open water and once from inside the world. No asset and no rebuild between two tries.

    dotnet build Port/src/CosmicShore.Player -c Release       # once
    python3 Tools/Build/cell_kit/sky.py                       # every sky, one sheet
    python3 Tools/Build/cell_kit/sky.py Abyss Hearth --out /tmp/skies

Offline and silent, on fly.py's throwaway profile. Run ONE game at a time."""
import argparse
import os
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "Port/tools"), str(pathlib.Path(__file__).resolve().parent), str(ROOT / "Tools/Build")]
import amoebius_markers_run as game  # noqa: E402
import look  # noqa: E402
from parts import skies  # noqa: E402

FAR = 4000                                         # outside every wall, so nothing stands before the sky
VIEWS = [((FAR, 0, 0), (2 * FAR, 0, 0)), ((0, 0, FAR), (0, 0, 2 * FAR)), ((-FAR, 0, 0), (-2 * FAR, 0, 0)), ((0, 0, -FAR), (0, FAR * 0.6, -2 * FAR)),
         ((700, 260, 500), (0, 0, 0))]


def numbers(sky):
    return " ".join(f"{k}=" + (",".join(f"{x:g}" for x in v) if isinstance(v, tuple) else f"{v:g}") for k, v in sky.items())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", nargs="*", help="skies of parts/skies.py; none: all of them")
    ap.add_argument("--out", default="/tmp/cell_skies")
    ap.add_argument("--port", type=int, default=47834)
    a = ap.parse_args()
    names = a.names or list(skies.SKIES)
    lost = [n for n in names if n not in skies.SKIES]
    if lost:
        sys.exit(f"no such sky: {', '.join(lost)}")
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    exe = ROOT / "Port/src/CosmicShore.Player/bin/Release/net10.0/CosmicShore"
    if not exe.exists():
        sys.exit("build the player first: dotnet build Port/src/CosmicShore.Player -c Release")
    env = dict(os.environ, COSMIC_SHORE_PROFILE="cellflight", COSMIC_SHORE_NET="off", COSMIC_SHORE_AUDIO="off")
    with open(out / "game.log", "w") as log:
        proc = subprocess.Popen(["xvfb-run", "-a", "-s", "-screen 0 1280x720x24", str(exe), "--frames", "2000000", "--render-from", "2000000000",
                                 "--size", "1280x720", "--control-port", str(a.port)], env=env, stdout=log, stderr=subprocess.STDOUT)
        p = game.Player(a.port)
        shots = []
        try:
            p.wait_scene({"Authentication", "Menu_Main"}, 240)
            game.first_run_prompts(p)
            p.wait_scene({"Menu_Main"}, 240)
            p.wait(120)
            for n in names:
                p.do("sky " + numbers(skies.SKIES[n]))
                for i, (at, to) in enumerate(VIEWS):
                    p.do("camera cell:" + ",".join(f"{k}={v:.1f}" for k, v in zip(("x", "y", "z", "tx", "ty", "tz", "fov"), (*at, *to, 90))))
                    p.wait(3)
                    shots.append(out / f"{n}_{i}.png")
                    p.cmd("screenshot", str(shots[-1]))
        finally:
            try:
                p.cmd("quit", timeout=10)
            except Exception:
                pass
            try:
                proc.wait(30)
            except subprocess.TimeoutExpired:
                proc.terminate()
    print(look.sheet([str(s) for s in shots], str(out / "skies.png"), len(VIEWS), [s.stem for s in shots], 380))


if __name__ == "__main__":
    main()
