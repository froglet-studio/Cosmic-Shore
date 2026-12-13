#!/bin/sh
# Rebuild the fauna ladder page and run every check ENGINE owns. Usage: sh Tools/Build/fauna_kit/ladder/test/run.sh
set -e
K=$(cd "$(dirname "$0")/.." && pwd)        # the ladder folder this script lives in
W=${LADDER_WORK:-/tmp/ladder}               # data, results and pictures (the kit's exporters write to "$W"/out)
T=$K/test
mkdir -p "$W/out" "$W/test/shots"
cd "$K"
python3 ladder.py check                                   # 20 of 20 counts have a body
python3 export.py                                         # "$W"/out/ladder.json (bodies, crystals, transitions)
python3 morph.py | tail -1                                # the transition plan's bars
python3 export.py --parity "$W"/test/parity.json | tail -1
node "$T"/parity.js | tail -1                 # JS wire builder against the kit, every grown body
node build.js "$W"/out/ladder.html >/dev/null      # a first build, for the choreography test to measure
node "$T"/choreo.js                           # FLOAT, ROOTED, PLAN: every prism on wire, every limb rooted, the page's matching = the kit's
node build.js "$W"/out/ladder.html                 # inlines ladder.json (with the measured bars), and colony.json / nca.json when they exist
node "$T"/page.js full plume                  # headless: transitions, prisms, colonies, page errors, pictures in shots/
node "$T"/colony_motion.js | tail -n +2       # the page's colony motion against the kit's own (colony.posed)
node "$T"/colony_kind.js quick                # a colony's change of kind member by member, which kind, the swarm, the walks
node "$T"/extras.js                           # rungs marked new, the watch toggle, a click on a prism
node "$T"/nca_band.js "$W"/out/ladder.html    # the learned-ladder band: rungs, kill and feed, a cut regrows, the table = nca.json
node "$T"/reduce.js                           # the page under prefers-reduced-motion
