# Writes the tagged footage library shoot (one director script per take, and order.txt).
# python library_gen.py "colorset X;lens dof 36 2 70"  - the look lines go after "hud off" in every take.
# Take names carry their tags (hero=variety+creation, trail, blast, pvp, crowd, flow, speed).
import sys, json
look = sys.argv[1].split(";") if len(sys.argv) > 1 and sys.argv[1] else []
F = 480
def take(name, setup, cam, frames=F, slow=4, cues=()):
    L = ["menu", "hud off"] + look + setup + list(cam)
    if slow > 1: L.append(f"slowmo {slow}")
    L += [f"cue {f} {c}" for f, c in cues]
    L += [f"record {name} {frames}", "menu"]
    return name, L
T = []
for cls in ["Manta", "Rhino", "Sparrow", "Grizzly", "Squirrel", "Dolphin"]:   # roster / variety / creation
    T.append(take(f"lib-hero-{cls.lower()}", [f"vessel {cls}", "spawn vessel all 4", "autopilot on", "sec 8"],
                  ["tq local 36 30 15"]))
for cls in ["Manta", "Sparrow"]:                                               # trail leaving the hull (poop beat)
    T.append(take(f"lib-trail-{cls.lower()}", [f"vessel {cls}", "spawn vessel all 3", "autopilot on", "sec 8"],
                  ["chase local 22 7 0"], slow=2))
T.append(take("lib-blast-a", ["spawn vessel all 6", "autopilot on", "sec 10"], ["tq nearest 40 30 14"],
              cues=[(90, "blast nearest 3 40")]))
T.append(take("lib-blast-b", ["vessel Grizzly", "spawn vessel all 6", "autopilot on", "sec 12"], ["tq local 45 35 15"],
              cues=[(60, "action local Ability1 30")]))
T.append(take("lib-pvp-ots", ["spawn vessel all 2", "autopilot on", "sec 6", "headon ai0 ai1 60 4 2"], ["ots ai0 ai1 30 6 0"], slow=3))
T.append(take("lib-crowd", ["spawn vessel all 8", "autopilot on", "sec 6", "muster 0,0,0 0,0,1 12 hero", "squadron ai0 12"],
              ["tq ai0 42 30 12"], slow=2))
T.append(take("lib-flow-rail", ["vessel Manta", "spawn vessel all 3", "autopilot on", "sec 10"], ["rail local 10 18 6"], frames=720, slow=2))
T.append(take("lib-flow-orbit", ["vessel Dolphin", "spawn vessel all 3", "autopilot on", "sec 10"], ["orbit local 45 12 10"], frames=720, slow=2))
T.append(take("lib-speed", ["vessel Sparrow", "spawn vessel all 4", "autopilot on", "sec 8"], ["chase local 16 4 0"], frames=360, slow=1))
for name, L in T:
    open(name + ".txt", "w").write("\n".join(L) + "\n")
open("order.txt", "w").write("\n".join(n for n, _ in T) + "\n")
print(len(T), "takes")
