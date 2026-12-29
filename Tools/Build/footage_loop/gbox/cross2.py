# cross2.py (E019: XSPEED=N drives the victim on the exact line through the trail point instead of aiming it)
# cross.py NAME "MODE P I CLASS" SEC [cam] [victim] [behind] [side] [slowmo] [frames]
# Two-stage staging for "trail stops someone": stage A starts the match and reports where the trail-layer (local) is,
# twice 0.4 s apart; stage B sets the victim down beside a point of that fresh trail, aims it straight across it and
# films the crossing from a camera placed in world space next to the crossing point.
import sys, re, time, os, math, subprocess
name, arc, sec = sys.argv[1], sys.argv[2], float(sys.argv[3])
cam = sys.argv[4] if len(sys.argv) > 4 else "side"
victim = sys.argv[5] if len(sys.argv) > 5 else "ai0"
side = float(sys.argv[6]) if len(sys.argv) > 6 else 70
slow = sys.argv[7] if len(sys.argv) > 7 else "4"
frames = sys.argv[8] if len(sys.argv) > 8 else "600"
TQ = None
EXTRA = sys.argv[9].split(";") if len(sys.argv) > 9 else []
layer = "local" if victim != "local" else "ai0"
D = "D:/FootageLoop/trailer-e019"; LOG = D + "/director.log"; IN = D + "/inbox/"
HDR = "menu\nlook reset\nhud off\nshields off\ngamevol 0.5 1\ncolorset photic\nsky _CellOverlayStrength 0\narcade %s\nhud off\ngamevol 0.5 1\ncolorset photic\nsky _CellOverlayStrength 0\nsky _CoreBrightness 0.3\nsky _GalacticBrightness 0.25\n" % arc

def drop(n, body):
    k0 = open(LOG, encoding="utf-8", errors="ignore").read().count("=== end %s.txt" % n) if os.path.exists(LOG) else 0
    open(IN + n + ".txt", "w").write(body)
    t0 = time.time()
    while time.time() - t0 < 400:
        if os.path.exists(LOG) and open(LOG, encoding="utf-8", errors="ignore").read().count("=== end %s.txt" % n) > k0: break
        time.sleep(0.3)
    txt = open(LOG, encoding="utf-8", errors="ignore").read()
    i = txt.rfind("=== script %s.txt" % n)
    return txt[i:]

a = drop(name + "-a", HDR + "sec %g\nstatus\nwait 24\nstatus\n" % sec)
st = re.findall(r"Sparrow|.*", "")  # placeholder
blocks = a.split("status: scene")[1:]
def poses(b):
    out = []
    for m in re.finditer(r"\(Clone\) (\w+) local (True|False) speed (\d+) at \(([-\d.]+), ([-\d.]+), ([-\d.]+)\)", b):
        out.append((m.group(2) == "True", tuple(float(m.group(i)) for i in (4, 5, 6))))
    return out
p1, p2 = poses(blocks[-2]), poses(blocks[-1])
if layer == "local":
    L1 = [p for l, p in p1 if l][0]; L2 = [p for l, p in p2 if l][0]
else:
    L1 = [p for l, p in p1 if not l][0]; L2 = [p for l, p in p2 if not l][0]
d = [L2[i] - L1[i] for i in range(3)]; n = math.sqrt(sum(x * x for x in d)) or 1; d = [x / n for x in d]
if os.environ.get("FLAT") and (abs(d[1]) > 0.5 or abs(L2[1]) > float(os.environ.get("YMAX", "15"))):
    print("STEEP trail dir %.2f,%.2f,%.2f" % tuple(d)); drop(name + "-x", "menu\n"); sys.exit(3)
if abs(d[1]) > 0.1:   # E019: a sloped trail still gets a level crossing through the trail point (the wall leans)
    print("flattened trail dir %.2f,%.2f,%.2f" % tuple(d)); d = [d[0], 0.0, d[2]]; n = math.hypot(d[0], d[2]) or 1; d = [x / n for x in d]
up = [0, 1, 0]
perp = [d[2], 0, -d[0]]; pn = math.sqrt(perp[0] ** 2 + perp[2] ** 2) or 1; perp = [x / pn for x in perp]
P = L2
V = [P[i] + perp[i] * side + (float(os.environ.get("YOFF", "0")) if i == 1 else 0) for i in range(3)]
Far = [P[i] - perp[i] * 300 for i in range(3)]
f = lambda v: "%.1f,%.1f,%.1f" % tuple(v)
if cam == "side":     # beside the trail, 45 down it, on the victim's side, looking at the victim coming in
    C0 = [P[i] - d[i] * 45 + perp[i] * 22 + up[i] * 9 for i in range(3)]
    C1 = [P[i] - d[i] * 40 + perp[i] * 18 + up[i] * 11 for i in range(3)]
elif cam == "wide":
    C0 = [P[i] - d[i] * 80 + perp[i] * 40 + up[i] * 25 for i in range(3)]
    C1 = [P[i] - d[i] * 70 + perp[i] * 35 + up[i] * 28 for i in range(3)]
elif cam == "behind":  # behind the victim, the wall ahead of it
    C0 = [P[i] + perp[i] * (side + 28) + d[i] * 10 + up[i] * 8 for i in range(3)]
    C1 = [P[i] + perp[i] * (side + 20) + d[i] * 12 + up[i] * 9 for i in range(3)]
elif cam.startswith("chase"):
    TQ = "CHASE"; CH = cam[5:].replace("_", " "); C0 = C1 = P
elif cam.startswith("tq"):
    TQ = cam[2:].replace("_", " "); C0 = C1 = P
else:                  # far side: the victim comes through the wall at camera
    C0 = [P[i] - perp[i] * 45 - d[i] * 25 + up[i] * 6 for i in range(3)]
    C1 = [P[i] - perp[i] * 40 - d[i] * 22 + up[i] * 8 for i in range(3)]
off0 = [C0[i] - V[i] for i in range(3)]; off1 = [C1[i] - V[i] for i in range(3)]
camcmd = "crane %s %s %s %s 5" % (victim, f(off0), f(off1), frames)
if TQ == "CHASE": camcmd = "chase %s %s" % (victim, CH)
elif TQ: camcmd = "tq %s %s" % (victim, TQ)
cmds = ([("wait %s" % os.environ["DELAY"])] if os.environ.get("DELAY") else []) + (["place %s %s %s" % (victim, f(V), f(P)), "aim %s %s" % (victim, f(Far))] if not os.environ.get("XSPEED") else
         ["drive %s %s %s %s" % (victim, f(V), f(Far), os.environ["XSPEED"])]) + [camcmd,
        "slowmo %s" % slow] + EXTRA + ["record %s %s" % (name, frames), "drive off", "status", "menu"]
print([l for l in a.splitlines() if "status:" in l or "Clone" in l]); print("trail point", f(P), "dir", f(d), "victim at", f(V))
b = drop(name, "\n".join(cmds) + "\n")
print("\n".join(l for l in b.splitlines() if "/" + frames not in l and "volume" not in l))
