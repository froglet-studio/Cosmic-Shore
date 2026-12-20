# steal.py NAME "MODE P I CLASS" SEC CAM OFF BACK SPEED SLOW FRAMES [EXTRA;..]
# PvP with a visible result: Squirrel's skimmer STEALS enemy trail prisms (SkimmerStealPrismEffect -> they turn the
# attacker's colour). Stage A reads ai0's position twice (its fresh trail line); stage B drives the local Squirrel
# straight down that line, OFF to the side, from BACK behind ai0, so the magenta wall flips blue as it passes, ai0 ahead.
# CAM is a director camera line with _ for spaces, e.g. chase_local_16_4_3 or tq_ai0_45_150_8.
import sys, re, time, os, math
name, arc, sec, cam = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
off, back, speed, slow, frames = float(sys.argv[5]), float(sys.argv[6]), sys.argv[7], sys.argv[8], sys.argv[9]
EXTRA = sys.argv[10].split(";") if len(sys.argv) > 10 and sys.argv[10] else []
D = "D:/FootageLoop/trailer-e019"; LOG = D + "/director.log"; IN = D + "/inbox/"
HDR = ("menu\nlook reset\nhud off\nshields off\ngamevol 0.5 1\ncolorset photic\nsky _CellOverlayStrength 0\narcade %s\n"
       "hud off\ngamevol 0.5 1\ncolorset photic\nsky _CellOverlayStrength 0\nsky _CoreBrightness 0.3\nsky _GalacticBrightness 0.25\n") % arc


def drop(n, body):
    k0 = open(LOG, encoding="utf-8", errors="ignore").read().count("=== end %s.txt" % n) if os.path.exists(LOG) else 0
    open(IN + n + ".txt", "w").write(body)
    t0 = time.time()
    while time.time() - t0 < 400:
        if os.path.exists(LOG) and open(LOG, encoding="utf-8", errors="ignore").read().count("=== end %s.txt" % n) > k0:
            break
        time.sleep(0.3)
    txt = open(LOG, encoding="utf-8", errors="ignore").read()
    return txt[txt.rfind("=== script %s.txt" % n):]


def poses(b):
    return [(m.group(1) == "True", tuple(float(m.group(i)) for i in (2, 3, 4))) for m in
            re.finditer(r"\(Clone\) \w+ local (True|False) speed \d+ at \(([-\d.]+), ([-\d.]+), ([-\d.]+)\)", b)]


a = drop(name + "-a", HDR + "sec %g\nstatus\nwait 24\nstatus\nhold ai0\n" % sec)
blocks = a.split("status: scene")[1:]
L1 = [p for l, p in poses(blocks[-2]) if not l][0]
L2 = [p for l, p in poses(blocks[-1]) if not l][0]
d = [L2[i] - L1[i] for i in range(3)]
n = math.sqrt(sum(x * x for x in d)) or 1
d = [x / n for x in d]
if os.environ.get("FLAT") and abs(d[1]) > float(os.environ.get("STEEPMAX", "0.25")):
    print("STEEP trail dir %.2f,%.2f,%.2f" % tuple(d)); drop(name + "-x", "hold off\nmenu\n"); sys.exit(3)
perp = [d[2], 0, -d[0]]
pn = math.sqrt(perp[0] ** 2 + perp[2] ** 2) or 1
perp = [x / pn for x in perp]
P = L2
S = [P[i] - d[i] * back + perp[i] * off for i in range(3)]
Far = [P[i] + d[i] * 2000 + perp[i] * off for i in range(3)]
f = lambda v: "%.1f,%.1f,%.1f" % tuple(v)
cmds = (["pace ai0 0.2", "drive local %s %s %s" % (f(S), f(Far), speed), cam.replace("_", " "), "slowmo %s" % slow]
        + EXTRA + ["record %s %s" % (name, frames), "drive off", "pace ai0 -1", "status", "menu"])
print("ai0 at", f(P), "dir", f(d), "local from", f(S))
b = drop(name, "\n".join(cmds) + "\n")
print("\n".join(l for l in b.splitlines() if "/" + frames not in l and "volume" not in l))
