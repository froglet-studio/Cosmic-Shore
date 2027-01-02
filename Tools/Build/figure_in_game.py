#!/usr/bin/env python3
"""See drawn plants (FigureFlora) as the REAL game grows and lights them, with no Unity: Amoebius boots, the Toy Box
releases one species at a time, and it is photographed from its front and its back once it has stopped growing.

    dotnet build Port/src/CosmicShore.Player -c Release                  # once, and again after C# changes
    python3 Tools/Build/figure_in_game.py WhaleBones BlackHole:mass      # Species[:element][@distance]; Time by default

Pictures: <out>/<Species>.png, six views of each: three from the front, three from the back, each turned so the
plant stands upright. Judge a plant only from
within 316 units: past that the game swells prisms into dark blocks, and a fine rib cage photographed from 420 looked
like a lump. A plant is released into whatever cell is flying, so something may stand in the way: run it again.

It may print "did not live": the idle autopilot flies at the crystal, and a young plant whose first ring is one prism
dies when that prism is rammed. Charge grows slowest and is caught most often. Try Time before looking for a fault.

Run ONE game at a time (7 GB). It is not Unity (another renderer), so it says nothing about frame rate."""
import argparse
import os
import pathlib
import re
import subprocess
import sys

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "Tools/Build/cell_kit"), str(ROOT / "Tools/Build")]
import fly  # noqa: E402  (its game.Player drives the control port)
import found_stone_figures  # noqa: E402  (facing: the side a figure is drawn to be seen from)

FOV = 75
TILE = (640, 360)
LIFTS = (0.0, 0.35, -0.3)                    # level, from a little above, from a little below


class Plant:
    """The biggest standing plant of a species, read through the control port."""

    def __init__(self, player, species):
        self.player, self.name = player, f"{species}Flora(Clone)"

    def ask(self, what):
        """The numbers of a component's field, one row for each standing plant."""
        said = self.player.cmd("get", f"{self.name} {what}", timeout=60).get("output", "")
        return [[float(n) for n in re.findall(r"-?\d+\.?\d*(?:[eE]-?\d+)?", line.split("=", 1)[1])] for line in said.splitlines() if " = " in line]

    def prisms(self):
        return [int(row[0]) for row in self.ask("FigureFlora HealthBlockCount")]

    def grow(self, rounds=40, quiet=3):
        """Waits until it has stopped growing for `quiet` spells: a slow plant pauses between two rings, and a half-grown
        figure looks like something else (a bee with no head yet is a skull). Returns its prisms, 0 when it died."""
        last = still = 0
        for _ in range(rounds):
            self.player.wait(300)
            most = max(self.prisms(), default=0)
            if last and not most:
                return 0
            still = still + 1 if most and most <= last + 2 else 0
            if still == quiet:
                return most
            last = most
        return last

    def pose(self):
        """Where the biggest one stands, and a function that turns its own directions into the world's."""
        prisms = self.prisms()
        one = prisms.index(max(prisms))
        turn = np.array(self.ask("Transform rotation")[one][:4])
        axis, w = turn[:3], turn[3]
        return np.array(self.ask("Transform position")[one]), lambda v: v + 2 * np.cross(axis, np.cross(axis, v) + w * v)


def lean(eye, at, up):
    """How far a plant leans to the right in the picture, in degrees: its up points into the cell, not up the screen."""
    ahead = (at - eye) / np.linalg.norm(at - eye)
    right = np.cross([0.0, 1.0, 0.0], ahead)
    right /= np.linalg.norm(right)
    return np.degrees(np.arctan2(up @ right, up @ np.cross(ahead, right)))


def photograph(player, plant, distance, out):
    front = np.array(found_stone_figures.facing(0.10)[0])
    at, world = plant.pose()
    page = Image.new("RGB", (TILE[0] * len(LIFTS), TILE[1] * 2))
    for row, side in enumerate((front, -front)):
        for column, lift in enumerate(LIFTS):
            way = side + np.array([0.0, lift, 0.0])
            eye = at + world(way / np.linalg.norm(way)) * distance
            player.do("camera cell:" + ",".join(f"{k}={v:.1f}" for k, v in zip(("x", "y", "z", "tx", "ty", "tz", "fov"), (*eye, *at, FOV))))
            player.wait(5)
            shot = out / "shot.png"
            player.cmd("screenshot", str(shot))
            upright = Image.open(shot).convert("RGB").rotate(lean(eye, at, world(np.array([0.0, 1.0, 0.0]))), Image.BICUBIC)
            page.paste(upright.resize(TILE), (TILE[0] * column, TILE[1] * row))
    player.do("camera game")
    return page


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("plants", nargs="+", metavar="Species[:element][@distance]")
    ap.add_argument("--out", type=pathlib.Path, default=pathlib.Path("/tmp/figures_in_game"))
    ap.add_argument("--port", type=int, default=47835)
    a = ap.parse_args()
    exe = ROOT / "Port/src/CosmicShore.Player/bin/Release/net10.0/CosmicShore"
    if not exe.exists():
        sys.exit("build the player first: dotnet build Port/src/CosmicShore.Player -c Release")
    a.out.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, COSMIC_SHORE_PROFILE="figureflight", COSMIC_SHORE_NET="off", COSMIC_SHORE_AUDIO="off")
    failed = []
    with open(a.out / "game.log", "w") as log:
        proc = subprocess.Popen(["xvfb-run", "-a", "-s", "-screen 0 1280x720x24", str(exe), "--frames", "2000000", "--render-from", "2000000000",
                                 "--size", "1280x720", "--control-port", str(a.port)], env=env, stdout=log, stderr=subprocess.STDOUT)
        player = fly.game.Player(a.port)
        try:
            player.wait_scene({"Authentication", "Menu_Main"}, 240)
            fly.game.first_run_prompts(player)
            player.wait_scene({"Menu_Main"}, 240)
            player.wait(60)
            for asked in a.plants:
                named, _, distance = asked.partition("@")
                species, _, element = named.partition(":")
                bad = fly.set_up(player, f"life={species}:{element or 'time'}")
                plant = Plant(player, species)
                prisms = 0 if bad else plant.grow()
                if prisms <= 0:
                    print(f"{asked}: {bad or 'did not live'}", flush=True)
                    failed.append(asked)
                    continue
                photograph(player, plant, float(distance or 240), a.out).save(a.out / f"{species}.png")
                print(f"{asked}: {prisms} prisms, {a.out / f'{species}.png'}", flush=True)
        finally:
            try:
                player.cmd("quit", timeout=10)
            except Exception:
                pass
            try:
                proc.wait(30)
            except subprocess.TimeoutExpired:
                proc.terminate()
    if failed:
        sys.exit(f"no picture of: {' '.join(failed)}")


if __name__ == "__main__":
    main()
