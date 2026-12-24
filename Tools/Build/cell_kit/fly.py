#!/usr/bin/env python3
"""
See a cell in the REAL GAME, without Unity: Amoebius (Port/) plays the Toy Box in a cell and this takes the pictures.

    dotnet build Port/src/CosmicShore.Player                             # once, and again after a C# change
    python3 Tools/Build/cell_kit/fly.py Snowfall ["Orb Webs" ...] [--out DIR]

Names are the cells' NAMEs. Each cell gets three shots: facing the nucleus from the wall, close to the nucleus, and off to
one side. About a minute to start and one for each cell (it renders in software). The pictures have the game's own shaders,
sky, bloom and grading, which `cell.py look` only imitates: judge colour and brightness here, form there.

It always plays offline (COSMIC_SHORE_NET=off): without that the game signs in to the live backend. Run one copy at a time.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import urllib.request

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
PLAYER = os.path.join(REPO, "Port/src/CosmicShore.Player/bin/Debug/net10.0/CosmicShore")
PORT = 47823
VESSEL = '"Sparrow(Clone)" Transform '
SHOTS = {"wall": (1000, 0, 0), "nucleus": (560, 150, 60), "side": (1000, 700, 200)}    # back from the centre, right, up


def ask(cmd, arg="", timeout=120):
    req = urllib.request.Request(f"http://127.0.0.1:{PORT}/", data=json.dumps({"cmd": cmd, "arg": arg}).encode())
    with urllib.request.urlopen(req, timeout=timeout) as answer:
        return json.loads(answer.read())


def until(done, seconds, what):
    end = time.time() + seconds
    while time.time() < end:
        try:
            if done(ask("state")):
                return
        except OSError:
            pass
        time.sleep(2)
    raise SystemExit(f"gave up waiting for {what}")


def axis(name):
    text = ask("get", VESSEL + name)["output"]
    return np.array([float(x) for x in re.search(r"= \((.*)\)", text).group(1).split(",")])


def shoot(cell, out):
    ask("toybox", f"vessel=Sparrow&cell={cell}")
    time.sleep(8)
    until(lambda s: s.get("toybox") == "flying", 90, f"{cell} to be laid")
    ask("wait", "15")
    paths = []
    for shot, (back, right, up) in SHOTS.items():
        # the ship keeps its own heading, so it is moved rather than turned: the centre is always dead ahead
        p = -axis("forward") * back + axis("right") * right + axis("up") * up
        ask("set", VESSEL + "position (%f,%f,%f)" % tuple(p))
        ask("wait", "4")
        paths.append(os.path.join(out, f"{cell.replace(' ', '')}_{shot}.png"))
        ask("screenshot", paths[-1])
    return paths


def main(argv):
    out = os.path.join(tempfile.gettempdir(), "cell_flights")
    if "--out" in argv:
        i = argv.index("--out")
        out = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    if not argv:
        print(__doc__)
        return 2
    if not os.path.exists(PLAYER):
        raise SystemExit("build the player first: dotnet build Port/src/CosmicShore.Player")
    out = os.path.abspath(out)
    os.makedirs(out, exist_ok=True)
    env = {**os.environ, "COSMIC_SHORE_NET": "off", "COSMIC_SHORE_AUDIO": "off", "COSMIC_SHORE_PROFILE": "cellkit"}
    game = [PLAYER, "--control-port", str(PORT), "--unattended"]
    if not env.get("DISPLAY") and shutil.which("xvfb-run"):
        game = ["xvfb-run", "-a", "-s", "-screen 0 1700x1000x24", *game]
    with open(os.path.join(out, "game.log"), "w") as log:
        run = subprocess.Popen(game, env=env, stdout=log, stderr=subprocess.STDOUT, start_new_session=True, cwd=REPO)
    paths = []
    try:
        until(lambda s: s.get("scene") == "Menu_Main" and s.get("time", 0) > 25, 180, "the menu")
        for n, cell in enumerate(argv):
            if n == 0:
                ask("do", "key F7")                            # the development overlay
            paths += shoot(cell, out)
            print("\n".join(paths[-len(SHOTS):]), flush=True)
    finally:
        try:
            ask("quit", timeout=10)
            run.wait(20)
        except (OSError, subprocess.TimeoutExpired):
            os.killpg(run.pid, signal.SIGKILL)
    import look
    print(look.sheet(paths, os.path.join(out, "flight_sheet.png"), len(SHOTS), None, 660))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
