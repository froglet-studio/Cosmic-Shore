"""model.json for the page: learned fields (weights), held-out list, per-creature scores, summary rows."""
import json, sys, pickle, numpy as np
from data import TEST
args = dict(a.split("=", 1) for a in sys.argv[1:])
fields = {}
for spec in args["fields"].split(","):            # key:run:label
    key, run, label = spec.split(":", 2)
    m = pickle.load(open(run+"/model.pkl", "rb")); P = m["P"]
    fields[key] = dict(label=label, M=m["cfg"]["M"], param=m["cfg"].get("param", "disp"),
                       W={k: np.round(np.asarray(v, float), 6).ravel().tolist() for k, v in P.items()})
scores = {}
for fn in args.get("scores", "").split(","):
    if not fn: continue
    for k, v in json.load(open(fn)).items():
        name, meth = k.split("|"); meth = {"game_lag": "lag"}.get(meth, meth)
        if meth.startswith("field:"):
            for key, f in fields.items():
                if meth == "field:" + args["runs_"+key] if "runs_"+key in args else False: meth = key
        scores.setdefault(name, {})[meth] = v
out = dict(fields=fields, heldOut=TEST, best=args.get("best", list(fields)[0]), scores=scores,
           summary=json.load(open(args["summary"])) if "summary" in args else None)
json.dump(out, open("page/model.json", "w"), separators=(",", ":"))
print("model.json", round(len(json.dumps(out))/1e3), "KB")
