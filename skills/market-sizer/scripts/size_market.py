#!/usr/bin/env python3
"""Check a market model and compute TAM and SAM from it.

Usage: python3 size_market.py model.json [--json result.json]

Exit code 0: computed (read the warnings). 1: the model has errors, nothing computed.
Standard library only. See references/model-format.md for the input format.
"""
import argparse
import json
import random
import sys
from collections import Counter

KINDS = {"sourced", "user", "assumption"}
DRAWS = 20000
STALE_YEARS = 3


def parse_unit(text):
    """'unit/household/year' -> Counter({'unit': 1, 'household': -1, 'year': -1})"""
    parts = [p.strip().lower() for p in str(text).split("/")]
    out = Counter()
    for i, part in enumerate(parts):
        for name in part.split("*"):
            name = name.strip()
            if name and name not in ("share", "1"):
                out[name] += 1 if i == 0 else -1
    return Counter({k: v for k, v in out.items() if v})


def show_unit(c):
    top = [k for k, v in sorted(c.items()) for _ in range(max(v, 0))]
    low = [k for k, v in sorted(c.items()) for _ in range(max(-v, 0))]
    return "/".join(["*".join(top) or "1"] + low)


def split_ref(ref):
    return (ref[1:], -1) if ref.startswith("/") else (ref, 1)


def number(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def check(model):
    errors, warnings, facts = [], [], {}
    currency = str(model.get("currency", "")).lower()
    year = model.get("year")
    if not currency:
        errors.append("model: 'currency' is missing")
    if not isinstance(year, int):
        errors.append("model: 'year' must be a whole number")

    for f in model.get("facts", []):
        fid = f.get("id", "?")
        if fid in facts:
            errors.append(f"{fid}: used for two facts")
        facts[fid] = f
        base = f.get("base")
        if not number(base):
            errors.append(f"{fid}: 'base' must be a number")
            continue
        ranged = "low" in f and "high" in f
        f.setdefault("low", base)
        f.setdefault("high", base)
        if not (number(f["low"]) and number(f["high"]) and f["low"] <= base <= f["high"]):
            errors.append(f"{fid}: needs low <= base <= high")
            continue
        if f["low"] < 0:
            errors.append(f"{fid}: cannot be negative")
        if not f.get("unit"):
            errors.append(f"{fid}: 'unit' is missing")
        if str(f.get("unit", "")).strip().lower() == "share" and f["high"] > 1:
            errors.append(f"{fid}: a share must be 0 to 1 (write 43% as 0.43)")
        kind = f.get("kind")
        if kind not in KINDS:
            errors.append(f"{fid}: 'kind' must be sourced, user or assumption")
        if kind == "sourced":
            if not f.get("url"):
                errors.append(f"{fid}: a sourced fact needs a 'url'")
            if not isinstance(f.get("data_year"), int):
                errors.append(f"{fid}: a sourced fact needs a 'data_year'")
            elif isinstance(year, int) and year - f["data_year"] > STALE_YEARS:
                warnings.append(f"{fid}: data is from {f['data_year']}, look for newer or say so")
        if kind == "assumption":
            if not f.get("note"):
                errors.append(f"{fid}: an assumption needs a 'note' with its reason")
            if not ranged or f["low"] == f["high"]:
                errors.append(f"{fid}: an assumption needs a real low and high")

    methods = model.get("methods", [])
    primary = [m for m in methods if m.get("primary")]
    if len(primary) != 1:
        errors.append("methods: mark exactly one as \"primary\": true")
    if len(methods) < 2:
        warnings.append("only one method: the TAM has no cross-check, so say this in the report")

    want = Counter({currency: 1, "year": -1})
    used, method_facts = set(), {}
    for m in methods:
        mid = m.get("id", "?")
        method_facts[mid] = set()
        if not m.get("segments"):
            errors.append(f"{mid}: has no segments")
        for s in m.get("segments", []):
            where = f"{mid} / {s.get('name', '?')}"
            sam = s.get("sam")
            refs = [split_ref(r) for r in s.get("chain", [])]
            sam_ids = [split_ref(r)[0] for r in (sam or [])]
            if not refs:
                errors.append(f"{where}: 'chain' is empty")
                continue
            missing = [i for i in [r for r, _ in refs] + sam_ids if i not in facts]
            if missing:
                errors.append(f"{where}: unknown fact {', '.join(missing)}")
                continue
            ids = [r for r, _ in refs] + sam_ids
            used.update(ids)
            method_facts[mid].update(ids)
            for i, n in Counter(ids).items():
                if n > 1:
                    errors.append(f"{where}: {i} is applied {n} times")
            for r, sign in refs:
                if sign < 0 and not (number(facts[r].get("low")) and facts[r]["low"] > 0):
                    errors.append(f"{where}: cannot divide by {r}, its low is not above 0")
            unit = Counter()
            for r, sign in refs:
                for k, v in parse_unit(facts[r].get("unit", "")).items():
                    unit[k] += v * sign
            unit = Counter({k: v for k, v in unit.items() if v})
            if unit != want:
                errors.append(f"{where}: units give '{show_unit(unit)}', must be "
                              f"'{currency}/year'. A step is missing or in the wrong place")
            for i in sam_ids:
                if str(facts[i].get("unit", "")).strip().lower() != "share":
                    errors.append(f"{where}: SAM filter {i} must have unit 'share'")
    if len(primary) == 1:
        main = method_facts.get(primary[0].get("id", "?"), set())
        for m in methods:
            mid = m.get("id", "?")
            both = main & method_facts.get(mid, set())
            if not m.get("primary") and both:
                warnings.append(f"{mid}: shares {', '.join(sorted(both))} with the primary "
                                "method, so the cross-check is not fully independent")
    for fid in facts:
        if fid not in used:
            warnings.append(f"{fid}: is not used in any method")
    return facts, errors, warnings


def run(method, val):
    """Return TAM, SAM and rows for one method, given a function id -> value."""
    rows = []
    for s in method["segments"]:
        tam = 1.0
        for r in s["chain"]:
            i, sign = split_ref(r)
            tam = tam * val(i) if sign > 0 else tam / val(i)
        sam = 0.0
        if s.get("sam") is not None:
            sam = tam
            for r in s["sam"]:
                sam *= val(r)
        rows.append((s["name"], tam, sam))
    return sum(r[1] for r in rows), sum(r[2] for r in rows), rows


def compute(model, facts):
    base = lambda i: facts[i]["base"]
    methods = model["methods"]
    rng = random.Random(7)  # fixed seed: same model, same numbers
    draws = {m["id"]: ([], []) for m in methods}
    for _ in range(DRAWS):
        pick = {i: rng.triangular(f["low"], f["high"], f["base"]) if f["high"] > f["low"]
                else f["base"] for i, f in facts.items()}
        for m in methods:
            t, s, _rows = run(m, pick.__getitem__)
            draws[m["id"]][0].append(t)
            draws[m["id"]][1].append(s)
    out = {"methods": [], "sensitivity": []}
    for m in methods:
        t, s, rows = run(m, base)
        ts, ss = (sorted(x) for x in draws[m["id"]])
        lo, hi = int(DRAWS * 0.1), int(DRAWS * 0.9)
        out["methods"].append({
            "id": m["id"], "label": m.get("label", m["id"]), "primary": bool(m.get("primary")),
            "tam": t, "tam_low": ts[lo], "tam_high": ts[hi],
            "sam": s, "sam_low": ss[lo], "sam_high": ss[hi],
            "segments": [{"name": n, "tam": a, "sam": b} for n, a, b in rows]})
    main = next(m for m in methods if m.get("primary"))
    for i, f in facts.items():
        if f["high"] == f["low"]:
            continue
        ends = []
        for end in ("low", "high"):
            t, s, _rows = run(main, lambda k: facts[k][end] if k == i else facts[k]["base"])
            ends.append((t, s))
        dt, ds = abs(ends[1][0] - ends[0][0]), abs(ends[1][1] - ends[0][1])
        if dt or ds:
            out["sensitivity"].append({"fact": i, "label": f.get("label", ""),
                                       "kind": f["kind"], "tam_swing": dt, "sam_swing": ds})
    out["sensitivity"].sort(key=lambda r: (r["sam_swing"], r["tam_swing"]), reverse=True)
    return out


def money(x, cur):
    for size, tag in ((1e12, "T"), (1e9, "B"), (1e6, "M"), (1e3, "K")):
        if abs(x) >= size:
            return f"{cur} {x / size:.3g}{tag}"
    return f"{cur} {x:.3g}"


def report(model, res, warnings):
    cur = model["currency"].upper()
    m = lambda x: money(x, cur)
    main = next(r for r in res["methods"] if r["primary"])
    lines = [f"# {model.get('market', 'Market')} ({model['year']})", "",
             "| Method | TAM | TAM range | SAM | SAM range |", "|---|---|---|---|---|"]
    for r in res["methods"]:
        # A cross-check method may size the TAM only
        has_sam = r["sam"] > 0
        lines.append(f"| {r['label']}{' (primary)' if r['primary'] else ''} | {m(r['tam'])} | "
                     f"{m(r['tam_low'])} to {m(r['tam_high'])} | "
                     + (f"{m(r['sam'])} | {m(r['sam_low'])} to {m(r['sam_high'])} |"
                        if has_sam else "not sized | |"))
    lines += ["", "## Segments (primary method)", "", "| Segment | TAM | SAM |", "|---|---|---|"]
    lines += [f"| {s['name']} | {m(s['tam'])} | {m(s['sam']) if s['sam'] else 'out of SAM'} |"
              for s in main["segments"]]
    lines += ["", "## Cross-check"]
    others = [r for r in res["methods"] if not r["primary"]]
    for r in others:
        if min(r["tam"], main["tam"]) <= 0:
            lines.append(f"- {r['label']}: a TAM is zero, cannot compare")
            continue
        ratio = max(r["tam"], main["tam"]) / min(r["tam"], main["tam"])
        verdict = ("AGREES (within 2x)" if ratio <= 2 else
                   "EXPLAIN (2x to 3x apart)" if ratio <= 3 else
                   "CONFLICT (over 3x apart): fix this before giving a headline number")
        side = "higher" if r["tam"] > main["tam"] else "lower"
        lines.append(f"- {r['label']}: {ratio:.2f}x apart, {side} than primary. {verdict}")
    if not others:
        lines.append("- none")
    lines += ["", "## What moves the answer most (primary method)", "",
              "| Fact | Kind | SAM swing | TAM swing |", "|---|---|---|---|"]
    lines += [f"| {r['fact']} {r['label']} | {r['kind']} | {m(r['sam_swing'])} | {m(r['tam_swing'])} |"
              for r in res["sensitivity"][:6]]
    lines += ["", "## Warnings"] + ([f"- {w}" for w in warnings] or ["- none"])
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("model")
    ap.add_argument("--json", help="also save the full result here")
    args = ap.parse_args()
    try:
        with open(args.model, encoding="utf-8") as fh:
            model = json.load(fh)
    except (OSError, json.JSONDecodeError) as e:
        sys.exit(f"ERROR: cannot read {args.model}: {e}")
    facts, errors, warnings = check(model)
    if errors:
        print("ERRORS (nothing was computed):")
        print("\n".join(f"- {e}" for e in errors))
        sys.exit(1)
    res = compute(model, facts)
    res["warnings"] = warnings
    print(report(model, res, warnings))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(res, fh, indent=2)


if __name__ == "__main__":
    main()
