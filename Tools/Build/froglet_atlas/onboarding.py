"""The Onboarding tree: load Docs/Onboarding/concepts.yaml, build its question tables, check it, and draw tests.

A concept's test is a list of question generators (`pick` from a table, `num` over random whole numbers), so a
concept never runs out of questions. The page (Docs/LoopAtlas/page/froglet.template.html, `QZ`) draws questions with
the same rules as `draw()` here; the self-test draws many from every concept to prove each one is answerable.
Docs/Onboarding/README.md is the guide.
"""
from __future__ import annotations

import ast
import random
import re
from pathlib import Path

SRC = "Docs/Onboarding/concepts.yaml"
PASS_N = 5  # a test is five questions, drawn at random; all five right is a pass
GEN_KEYS = {"pick": {"type", "table", "ask", "answer", "where", "among", "wrong", "cross"},
            "num": {"type", "vars", "ask", "answer", "when"}}
CONCEPT_KEYS = {"id", "name", "subject", "kind", "needs", "what", "does", "use", "examples", "test", "src"}
FIELD_RE = re.compile(r"\{(\w+)\}")


# ---------------------------------------------------------------------------------------------------- arithmetic
def _check_expr(expr: str, names: set[str]) -> ast.AST:
    tree = ast.parse(str(expr), mode="eval")
    ok = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Compare, ast.Call, ast.Name, ast.Constant, ast.Load,
          ast.Add, ast.Sub, ast.Mult, ast.Div, ast.USub, ast.Lt, ast.LtE, ast.Gt, ast.GtE, ast.Eq, ast.NotEq)
    for node in ast.walk(tree):
        if not isinstance(node, ok):
            raise ValueError(f"{expr!r}: only + - * / ( ) comparisons, min and max are allowed")
        if isinstance(node, ast.Call) and not (isinstance(node.func, ast.Name) and node.func.id in ("min", "max")):
            raise ValueError(f"{expr!r}: the only functions are min and max")
        if isinstance(node, ast.Compare) and len(node.ops) != 1:
            raise ValueError(f"{expr!r}: one comparison at a time")
        if isinstance(node, ast.Name) and node.id not in names | {"min", "max"}:
            raise ValueError(f"{expr!r}: {node.id} is not a variable")
        if isinstance(node, ast.Constant) and not isinstance(node.value, (int, float)):
            raise ValueError(f"{expr!r}: numbers only")
    return tree


def evaluate(expr: str, env: dict):
    """The same small language the page evaluates: + - * / ( ), one comparison, min and max."""
    tree = _check_expr(expr, set(env))
    return eval(compile(tree, "<expr>", "eval"), {"__builtins__": {}}, dict(env, min=min, max=max))  # noqa: S307


def show(v) -> str:
    if isinstance(v, bool):
        return "yes" if v else "no"
    if isinstance(v, float):
        return str(int(v)) if v == int(v) else f"{v:.2f}".rstrip("0")
    return str(v)


def fill(text: str, fields: dict) -> str:
    return FIELD_RE.sub(lambda m: str(fields.get(m.group(1), m.group(0))), text)


# ---------------------------------------------------------------------------------------------------- tables
def built_tables(ctx, concepts: list[dict]) -> dict:
    """Tables read from the repo at build time, so the questions follow the game as it changes."""
    import froglet_atlas as fa
    from froglet_atlas import glossary
    from froglet_atlas.views import fleet, games
    out: dict[str, list[dict]] = {}
    fv = fleet.build(ctx)
    ab, up = [], []
    for rid, r in fv.records.items():
        if r.get("k") != "ability" or not str(r.get("p", "")).startswith("V:"):
            continue
        f = dict((x[0], x[1]) for x in r.get("f", []) if len(x) >= 2)
        vessel = fv.records.get(r["p"], {}).get("n", r["p"][2:])
        el, trig = f.get("Element", ""), str(f.get("Trigger", ""))
        if el not in ("Time", "Charge", "Mass", "Space") or not r.get("n") or len(r["n"]) > 40:
            continue
        ab.append({"vessel": vessel, "element": el, "ability": r["n"], "trigger": trig or "unknown",
                   "trigger_kind": "passive" if trig.lower().startswith("passive") else "active"})
        if f.get("Level-5 upgrade"):
            up.append({"vessel": vessel, "element": el, "ability": r["n"], "upgrade": f["Level-5 upgrade"]})
    out["abilities"], out["upgrades"] = ab, up
    gv = games.build(ctx)
    gm = []
    for rid, r in gv.records.items():
        par = str(r.get("p", ""))
        if r.get("k") != "game" or not par.startswith(("games/arcade/", "games/arena")):
            continue
        f = dict((x[0], x[1]) for x in r.get("f", []) if len(x) >= 2)
        arcade = par.startswith("games/arcade/")
        cat = gv.records.get(par, {}).get("n", "")
        el = par.rsplit("/", 1)[-1] if arcade else f.get("Element", "")
        gm.append({"game": r["n"], "list": "Arcade" if arcade else "Arena", "category": cat if arcade else "Arena",
                   "element": el, "party": "yes" if el == "Party" else "no"})
    out["games"] = gm
    g = glossary.load(ctx.repo / "Docs/LoopAtlas/glossary.yaml")
    terms = []
    for t in g["terms"]:
        words = [t["term"]] + list(t.get("aka") or [])
        is_ = " ".join(str(t["is"]).split())
        for w in sorted(words, key=len, reverse=True):  # the definition must not give its own word away
            is_ = re.sub(rf"(?i)\b{re.escape(str(w))}\b", "___", is_)
        terms.append({"term": t["term"], "group": t["group"], "is": is_[:240] + ("…" if len(is_) > 240 else "")})
    out["terms"] = terms
    voc = ctx.yaml("Docs/LoopAtlas/model/vocabulary.yaml", default={}) or {}
    out["tiers"] = [{"term": t["term"], "is": " ".join(str(t["is"]).split()), "ask": t.get("ask", "")}
                    for t in voc.get("tiers") or [] if isinstance(t, dict) and t.get("term")]
    names = {c["id"]: c["name"] for c in concepts}
    out["prereqs"] = [{"name": names[c["id"]], "needs": names[n]} for c in concepts for n in c.get("needs") or []
                      if n in names]
    _ = fa
    return out


# ---------------------------------------------------------------------------------------------------- loading
def load(path: Path) -> dict:
    import yaml
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    for key in ("subjects", "concepts"):
        if not isinstance(data.get(key), list) or not data[key]:
            raise ValueError(f"{path}: needs a non-empty `{key}` list")
    data.setdefault("tables", {})
    return data


def check(data: dict, tables: dict) -> list[str]:
    """Everything the page relies on. Returns the problems (empty when it is sound)."""
    problems: list[str] = []
    subjects = {s.get("id") for s in data["subjects"]}
    ids: dict[str, dict] = {}
    for c in data["concepts"]:
        cid = c.get("id")
        if not isinstance(cid, str) or not re.fullmatch(r"[a-z][a-z0-9-]*", cid) or cid in ids:
            problems.append(f"bad or repeated id {cid!r}")
            continue
        ids[cid] = c
        if set(c) - CONCEPT_KEYS:
            problems.append(f"{cid}: unknown keys {sorted(set(c) - CONCEPT_KEYS)}")
        if c.get("subject") not in subjects:
            problems.append(f"{cid}: subject {c.get('subject')!r} is not in `subjects`")
        for key in ("name", "what", "src"):
            if not c.get(key):
                problems.append(f"{cid}: needs `{key}`")
        if c.get("kind", "concept") not in ("concept", "fact"):
            problems.append(f"{cid}: kind is concept (the default) or fact")
        if c.get("kind") == "fact":
            for key in ("does", "use", "examples", "test"):
                if c.get(key):
                    problems.append(f"{cid}: a fact is only stated; it has no `{key}` (make it a concept instead)")
            continue
        for key in ("does", "use"):
            if not c.get(key):
                problems.append(f"{cid}: a concept's description needs `{key}` (what it is, what it does, how to use it)")
        if not c.get("examples"):
            problems.append(f"{cid}: a concept needs examples")
        if not c.get("test"):
            problems.append(f"{cid}: a concept needs a test")
    for cid, c in ids.items():
        for n in c.get("needs") or []:
            if n not in ids:
                problems.append(f"{cid}: needs {n!r}, which is not in the tree")
    # no circles: what you need first can never need you
    state: dict[str, int] = {}

    def visit(cid: str, trail: list[str]):
        if state.get(cid) == 2:
            return
        if state.get(cid) == 1:
            problems.append("prerequisites go round in a circle: " + " -> ".join(trail + [cid]))
            return
        state[cid] = 1
        for n in ids[cid].get("needs") or []:
            if n in ids:
                visit(n, trail + [cid])
        state[cid] = 2
    for cid in ids:
        visit(cid, [])
    for cid, c in ids.items():
        if c.get("kind") == "fact":
            continue
        total = 0
        for i, gen in enumerate(c.get("test") or []):
            where = f"{cid} test {i + 1}"
            try:
                total += capacity(gen, tables)
            except ValueError as e:
                problems.append(f"{where}: {e}")
        if c.get("test") and total < PASS_N:
            problems.append(f"{cid}: its test can ask only {total} different questions; it needs at least {PASS_N}"
                            " (add a generator or rows to its table)")
    return problems


def _rows(gen: dict, tables: dict) -> list[dict]:
    t = tables.get(gen.get("table"))
    if not isinstance(t, list) or not t:
        raise ValueError(f"table {gen.get('table')!r} is missing or empty")
    rows = [r for r in t if all(str(r.get(k)) == str(v) for k, v in (gen.get("where") or {}).items())]
    if not rows:
        raise ValueError(f"no row of {gen['table']} matches {gen.get('where')}")
    return rows


def capacity(gen: dict, tables: dict) -> int:
    """How many different questions a generator can ask (and a check that it can ask them)."""
    kind = gen.get("type")
    if kind not in GEN_KEYS:
        raise ValueError(f"type is pick or num, not {kind!r}")
    if set(gen) - GEN_KEYS[kind]:
        raise ValueError(f"unknown keys {sorted(set(gen) - GEN_KEYS[kind])}")
    if not gen.get("ask") or gen.get("answer") in (None, ""):
        raise ValueError("needs ask and answer")
    if kind == "pick":
        rows = _rows(gen, tables)
        fields = set().union(*(r.keys() for r in rows))
        if gen.get("cross"):
            fields |= {k + "2" for k in fields}
            if len(rows) < 2:
                raise ValueError("cross needs two rows")
        for name in FIELD_RE.findall(gen["ask"]) + [gen["answer"]] + ([gen["among"]] if gen.get("among") else []):
            if name not in fields:
                raise ValueError(f"{name!r} is not a field of {gen['table']}")
        if gen.get("cross"):
            return len(rows) * (len(rows) - 1)
        texts = {fill(gen["ask"], r) for r in rows}
        answers = {str(r[gen["answer"]]) for r in tables[gen["table"]]} | {str(w) for w in gen.get("wrong") or []}
        if len(answers) < 2:
            raise ValueError("every row has the same answer, so there is nothing to choose between")
        return len(texts)
    vs = gen.get("vars") or {}
    if not vs or not all(isinstance(r, list) and len(r) == 2 and all(isinstance(x, int) for x in r) and r[0] <= r[1]
                         for r in vs.values()):
        raise ValueError("vars are {name: [lo, hi]} whole numbers")
    for name in FIELD_RE.findall(gen["ask"]):
        if name not in vs:
            raise ValueError(f"{{{name}}} is not a variable")
    _check_expr(str(gen["answer"]), set(vs))
    if gen.get("when"):
        _check_expr(str(gen["when"]), set(vs))
    n = 0
    combos = [{}]
    for k, (lo, hi) in vs.items():
        combos = [dict(c, **{k: x}) for c in combos for x in range(lo, hi + 1)]
        if len(combos) > 20000:
            return 20000
    seen = set()
    for c in combos:
        if gen.get("when") and not evaluate(str(gen["when"]), c):
            continue
        seen.add(fill(gen["ask"], c))
        n = len(seen)
    return n


# ---------------------------------------------------------------------------------------------------- drawing
def question(gen: dict, tables: dict, rnd: random.Random) -> dict | None:
    """One question: {q, options, answer}. The page's QZ.question() follows the same rules."""
    if gen["type"] == "pick":
        rows = _rows(gen, tables)
        r = dict(rnd.choice(rows))
        if gen.get("cross"):
            s = rnd.choice([x for x in rows if x is not r and x != r])
            r.update({k + "2": v for k, v in s.items()})
        q, ans = fill(gen["ask"], r), str(r[gen["answer"]])
        if gen.get("cross"):
            valid = {ans}
            pool = [str(x[gen["answer"][:-1] if gen["answer"].endswith("2") else gen["answer"]]) for x in rows]
        else:
            valid = {str(x[gen["answer"]]) for x in rows if fill(gen["ask"], x) == q}
            base = tables[gen["table"]]
            if gen.get("among"):
                near = [x for x in base if x.get(gen["among"]) == r.get(gen["among"])]
                pool = [str(x[gen["answer"]]) for x in near]
                if len(set(pool) - valid) < 3:
                    pool += [str(x[gen["answer"]]) for x in base]
            else:
                pool = [str(x[gen["answer"]]) for x in base]
        pool += [str(w) for w in gen.get("wrong") or []]
        wrong = []
        for w in rnd.sample(pool, len(pool)):
            if w not in valid and w not in wrong:
                wrong.append(w)
            if len(wrong) == 3:
                break
    else:
        env = None
        for _ in range(400):
            c = {k: rnd.randint(lo, hi) for k, (lo, hi) in gen["vars"].items()}
            if not gen.get("when") or evaluate(str(gen["when"]), c):
                env = c
                break
        if env is None:
            return None
        q, val = fill(gen["ask"], env), evaluate(str(gen["answer"]), env)
        ans = show(val)
        if isinstance(val, bool):
            wrong = [show(not val)]
        else:
            near = [val + d for d in (-3, -2, -1, 1, 2, 3, 5, -5, 10)] + [val * 2, val // 2 if val > 1 else val + 4]
            wrong = []
            for w in rnd.sample(near, len(near)):
                if (val < 0 or w >= 0) and show(w) != ans and show(w) not in wrong:
                    wrong.append(show(w))
                if len(wrong) == 3:
                    break
    if not wrong:
        return None
    options = wrong + [ans]
    rnd.shuffle(options)
    return {"q": q, "options": options, "answer": ans}


def draw(concept: dict, tables: dict, rnd: random.Random, n: int = PASS_N) -> list[dict]:
    """A test: n different questions, the generators taken in turn from a shuffled order."""
    gens = list(concept.get("test") or [])
    rnd.shuffle(gens)
    out, seen = [], set()
    for i in range(n * 30):
        if len(out) == n or not gens:
            break
        qn = question(gens[i % len(gens)], tables, rnd)
        if qn and qn["q"] not in seen:
            seen.add(qn["q"])
            out.append(qn)
    return out


def depths(concepts: list[dict]) -> dict[str, int]:
    """Each node's row on the ladder: 0 needs nothing, otherwise one more than the deepest thing it needs."""
    by = {c["id"]: c for c in concepts}
    memo: dict[str, int] = {}

    def d(cid: str) -> int:
        if cid not in memo:
            memo[cid] = 0
            memo[cid] = 1 + max((d(n) for n in by[cid].get("needs") or [] if n in by), default=-1)
        return memo[cid]
    return {cid: d(cid) for cid in by}


def self_test() -> list[tuple[bool, str]]:
    """Negative controls: the checks refuse what they must, and every generator draws answerable questions."""
    out = []
    subj = [{"id": "s", "name": "S"}]
    base = {"id": "a", "name": "A", "subject": "s", "what": "w", "does": "d", "use": "u", "examples": ["e"], "src": "x",
            "test": [{"type": "num", "vars": {"x": [1, 9]}, "ask": "{x}+1?", "answer": "x + 1"}]}

    def probs(concepts, tables=None):
        return check({"subjects": subj, "concepts": concepts}, tables or {})
    out.append((not probs([base]), "a sound concept passes"))
    out.append((any("circle" in p for p in probs([dict(base, needs=["b"]), dict(base, id="b", needs=["a"])])),
                "refuses prerequisites that go round in a circle"))
    out.append((any("not in the tree" in p for p in probs([dict(base, needs=["nope"])])), "refuses a missing prerequisite"))
    out.append((any("only 2" in p for p in probs([dict(base, test=[{"type": "num", "vars": {"x": [1, 2]}, "ask": "{x}?",
                                                                       "answer": "x"}])])),
                "refuses a test that cannot ask five different questions"))
    out.append((any("no `test`" in p for p in probs([dict(base, kind="fact")])), "refuses a fact with a test"))
    out.append((any("only + -" in p or "only functions" in p or "functions are" in p
                    for p in probs([dict(base, test=[{"type": "num", "vars": {"x": [1, 9]}, "ask": "{x}",
                                                      "answer": "__import__('os')"}])])),
                "refuses an answer that is not plain arithmetic"))
    t = {"t": [{"a": "1", "b": "x"}, {"a": "2", "b": "x"}, {"a": "3", "b": "y"}]}
    rnd = random.Random(1)
    qs = [question({"type": "pick", "table": "t", "ask": "b is {b}?", "answer": "a"}, t, rnd) for _ in range(40)]
    out.append((all(not (q["answer"] in ("1", "2") and ({"1", "2"} - {q["answer"]}) & set(q["options"])) for q in qs),
                "never offers another right answer as a wrong one"))
    return out
