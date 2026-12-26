#!/usr/bin/env python3
"""Ledger: every corpus rule id must have exactly one coded entry (tools/code_all_rules.md).

    python3 tools/rule_ledger.py                 # whole corpus: coded / missing per file and per domain
    python3 tools/rule_ledger.py --file nadi_b   # one file, with the missing ids and schema errors
    python3 tools/rule_ledger.py --seed          # write rules/coded/* entries for rules already in classical_placements.json
"""
from __future__ import annotations
import argparse, collections, glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CORPUS = os.path.join(ROOT, "rules", "corpus")
CODED = os.path.join(ROOT, "rules", "coded")

DOMAINS = {"natal": ["cond"], "period": ["cond"], "transit": ["cond"], "annual": ["cond"], "prashna": ["cond"],
           "muhurta": ["event"], "vastu": ["element"], "remedy": ["target", "steps"], "lal_kitab": [],
           "numbers": ["cond"], "swara": ["cond"], "nakshatra": ["cond"], "omen": ["observe"],
           "method": ["maps_to", "status"], "note": ["reason"]}
ATOMS = set("""in_house in_sign not_in_sign from_moon from_sun from_planet lagna dignity with not_with aspected_by
aspects_house alone lord_in lords_together lord_with lord_dignity lord_aspected_by lords_exchange benefic_in malefic_in
no_malefic_in no_benefic_in house_aspected_by_benefic house_aspected_by_malefic strong weak kendra trikona dusthana
lord_kendra lord_trikona lord_dusthana lord_strong lord_weak empty_from meets_first in_navamsa navamsa_lagna
navamsa_dignity navamsa_lord vargottama in_drekkana dasha bhukti bhukti_from_dasha dasha_lord_of in_nakshatra
nakshatra_pada degree_range combust retrograde karaka karakamsa_sign house_from_karakamsa in_varga female day_birth
night_birth paksha tithi vara house_occupants_count planets_in_kendra moon_in lagna_kind head_rising chart avastha
count_at_least all_in_signs good_vargas_min""".split())
GRAMMAR_A = {"natal", "period", "annual", "prashna"}


def corpus_ids():
    out = {}
    for f in sorted(glob.glob(os.path.join(CORPUS, "*.json"))):
        d = json.load(open(f))
        R = d["rules"] if isinstance(d, dict) else d
        out[os.path.basename(f)[:-5]] = {r["id"]: r for r in R if r.get("id")}
    return out


def load_coded(stem):
    p = os.path.join(CODED, stem + ".json")
    if not os.path.exists(p):
        return {}
    return json.load(open(p)).get("entries", {})


def atoms_ok(c, errs, rid):
    if c is None:
        return
    if isinstance(c, list):
        for x in c:
            atoms_ok(x, errs, rid)
    elif isinstance(c, dict):
        for k, v in c.items():
            if k in ("any", "all", "not"):
                atoms_ok(v, errs, rid)
            elif k == "count_at_least":
                atoms_ok(v[1], errs, rid)
            elif k not in ATOMS:
                errs.append(f"{rid}: unknown atom {k}")
    else:
        errs.append(f"{rid}: bad cond {c!r}")


def check(stem, ids, entries):
    errs, seen = [], set()
    for k, e in entries.items():
        base = re.sub(r"#.*$", "", k)
        if base not in ids:
            errs.append(f"{k}: not a corpus id")
            continue
        seen.add(base)
        d = e.get("domain")
        if d not in DOMAINS:
            errs.append(f"{k}: bad domain {d!r}")
            continue
        for f in DOMAINS[d]:
            if f not in e:
                errs.append(f"{k}: {d} needs {f}")
        if d in GRAMMAR_A and "cond" in e:
            atoms_ok(e["cond"], errs, k)
        if d == "lal_kitab" and not ("house" in e or "cond" in e or "upay" in e):
            errs.append(f"{k}: lal_kitab needs house/cond/upay")
    missing = [i for i in ids if i not in seen]
    return missing, errs


def seed():
    cp = json.load(open(os.path.join(ROOT, "rules", "classical_placements.json")))
    ids = corpus_ids()
    owner = {i: s for s, m in ids.items() for i in m}
    by = collections.defaultdict(dict)
    for r in cp["rules"]:
        rid = r["rule"]
        base = re.sub(r"#.*$", "", rid)
        s = owner.get(base)
        if not s:
            continue
        cond = r["cond"]
        flat = json.dumps(cond)
        dom = "period" if re.search(r'"(dasha|bhukti|bhukti_from_dasha|dasha_lord_of)"', flat) else "natal"
        by[s][rid] = {"domain": dom, "cond": cond, "traits": r.get("traits", []), "advisable": r.get("advisable", True),
                      "in_placements": True}
    os.makedirs(CODED, exist_ok=True)
    for s, ent in by.items():
        p = os.path.join(CODED, s + ".json")
        old = json.load(open(p)) if os.path.exists(p) else {"file": s, "coder": "seed from classical_placements", "entries": {}}
        old["entries"].update(ent)
        json.dump(old, open(p, "w"), ensure_ascii=False, indent=0)
    print("seeded", sum(len(v) for v in by.values()), "entries in", len(by), "files")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file")
    ap.add_argument("--seed", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if a.seed:
        return seed()
    ids = corpus_ids()
    stems = [a.file] if a.file else list(ids)
    tot = done = 0
    doms = collections.Counter()
    rows = []
    bad = 0
    for s in stems:
        ent = load_coded(s)
        missing, errs = check(s, ids[s], ent)
        n = len(ids[s])
        tot += n
        done += n - len(missing)
        bad += len(errs)
        for e in ent.values():
            doms[e.get("domain")] += 1
        rows.append((s, n, n - len(missing), len(errs)))
        if a.file:
            print(f"{s}: {n} rules, {n - len(missing)} coded, {len(missing)} missing, {len(errs)} schema errors")
            for m in missing[:40]:
                print("  missing", m)
            for e in errs[:40]:
                print("  error", e)
    if not a.file:
        for s, n, c, e in sorted(rows, key=lambda x: x[2] / max(1, x[1])):
            print(f"{s:34s} {c:5d}/{n:<5d}" + (f"  {e} errors" if e else ""))
        print(f"\nTOTAL coded {done} of {tot} ({100 * done / max(1, tot):.1f}%), schema errors {bad}")
        print("domains:", dict(doms.most_common()))
    return 0 if (not a.file or True) else 1


if __name__ == "__main__":
    sys.exit(main() or 0)
