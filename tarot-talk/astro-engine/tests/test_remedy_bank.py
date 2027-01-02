"""Remedy bank completeness gate (Dec 2026, after the owner found neem's Saturn/Ketu tree row missing from the bank).

Every table in rules/ or engine/ that holds remedy text must be either a bank SOURCE, COVERED (already in the bank
through the rulebook or catalog), or IGNORED with a reason. A new remedy table that nobody registers fails this test.
Also checks that every row of the live sources is in remedy_bank.csv, so the CSV can never fall behind.
Run: python3 tests/test_remedy_bank.py
"""
import csv, importlib, os, re, subprocess, sys, types

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "rules")); sys.path.insert(0, os.path.join(ROOT, "engine"))
KW = re.compile(r"\b(donat|daan|offer|feed|chant|recite|mantra|stotra|chalisa|puja|worship|fast|vrat|wear|plant|lamp|diya|serve|seva|bury|float|flow|throw|give|temple|tree|vastu|arghya|japa|rin\b|gem)\w*", re.I)
NAME = re.compile(r"REMED|DAAN|MANTRA|STOTRA|PRACTICE|VASTU|TREE|RIN$|VRAT|FESTIV|GEM|ANIMAL|ROOM|DEITY|WORSHIP|PERSONA|SAMIDH|BPHS84", re.I)
COVERED = {  # in the bank through remedy_rulebook.json / remedy_catalog.json / ontology (same objects or compiled copies)
    "lal_kitab.LK", "lal_kitab.GENERAL", "links.FREE_REMEDY", "links.VASTU_TIP", "trees.NAK_TREE", "trees.PLANET_TREE",
    "remedy_catalog.PLANET_ENTRIES", "remedy_catalog.AREA_ACTIONS", "remedy_catalog.UNIVERSAL", "remedy_catalog.MANDATORY",
    "remedy_ontology.SUBSTANCE", "remedy_ontology.RECIPIENT", "remedy_ontology.TREE", "remedy_ontology.SYMBOL", "remedy_ontology.BEEJA",
    "remedy_ontology.GEM", "jyotish_diagnosis.DEITY", "jyotish_diagnosis.WORRY_STOTRA", "jyotish_diagnosis.BOOK", "jyotish_diagnosis.CAT",
    "life_plan.CAT", "fault_funnel.PERSONA", "domain_model.DOMAINS", "domain_model.PLANETS", "analysis.PLANET_REMEDIES",
    "analysis.LAL_KITAB_RULES", "solver.REMEDIES", "ontology_domains.DOMAINS"}
IGNORED = {  # not remedies: descriptions, effects, evidence notes, safety patterns, copies made at run time
    "remedy_calendar.FAST": "a caution beside the fasts, not a remedy",
    "remedy_calendar.MANTRA": "full text of the graha-shanti mantras already in the bank",
    "corpus_loader.GATE": "regex of never-advise words",
    "graha_shanti_texts.NAIVEDYA_REJECTED": "what the text gives that we never advise",
    "numbers_more.CYCLE": "numerology year themes, not remedies",
    "scouted_knowledge.ADOPTED": "teacher-scout ledger (claims, not remedies)",
    "scouted_knowledge.KNOWN": "teacher-scout ledger",
    "scouted_knowledge.REJECTED": "teacher-scout ledger of rejected claims",
    "variants.BY_ID": "book-vs-engine fallback rules (muhurta, vastu layout), not remedies",
    "variants.VARIANTS": "same table as variants.BY_ID",
    "ask.DAAN_HI": "Hindi labels",
    "ask.DAAN_PLANET": "parser words",
    "ask.DAAN_Q": "regex",
    "ask.DEITY_HI": "Hindi labels",
    "ask.EVENT_EN": "muhurta event names",
    "ask.GEM_HI": "Hindi gem names, only to warn",
    "ask.GEM_PLANET": "parser words",
    "ask.GUARD": "safety answers",
    "ask.LAYOUT_DISCLAIMER": "disclaimer",
    "ask.MANTRA_Q": "regex",
    "ask.REMEDY_AFTER": "wording",
    "ask.REMEDY_Q": "regex",
    "ask.TREE_HI": "Hindi names of trees already in the bank",
    "ask.VASTU16_HI": "Hindi labels",
    "ask.VASTU_ZONE_HI": "Hindi labels",
    "bhavat_bhavam.CARE_LINES": "safety wording",
    "career_fit.CAPITAL": "occupation keys",
    "career_fit.META": "occupation labels",
    "career_fit.WORK": "occupation labels",
    "life_story.ROLES": "occupation labels",
    "muhurta.SOURCES": "source notes",
    "nakshatra_lore.MUKHA_USE": "kinds of work a star suits",
    "nakshatra_lore.STAR_CLASS_WORK": "kinds of work a star suits",
    "prashna.SPOT": "places in a prashna answer",
    "prashna.TYPES": "regex",
    "profession_combos.LIVELIHOOD": "kinds of livelihood",
    "profession_combos.LIVELIHOOD_JP_ONLY": "kinds of livelihood",
    "profession_money.GAIN_LINES": "occupation keys",
    "paths.MODERN": "ids of the modern books, to group them by school",
    "remedy_path.HOUSE": "house meanings",
    "sacred.HANDLE": "how the astrologer should handle a held-back theme (what never to say), not remedies",
    "remedy_path.PERSONA": "import of rules/planet_persona.json (already in the bank)",
    "remedy_texts.DAAN": "regex",
    "remedy_texts.DAAN_PLANET": "parser words",
    "remedy_texts.GEM": "regex of gem words (never advised)",
    "remedy_texts.HI_NAMES": "Hindi names of stotras",
    "role_assessment.ARRANGEMENTS": "ways of working",
    "rule_registry.R": "registry of reading rules (descriptions, not remedies)",
    "birth_panchang.DATA": "Mansagari birth traits (tithi, vara, nakshatra, yoga, karana), descriptions not remedies", "path_rules.RULES": "registry of reading rules for the path reports (sources and what each rule allows), not remedies; remedies come from remedy_universe via the balance engine", "yoga_rules_more.RULES": "yoga definitions (words like 'feeds others' describe a trait, not a remedy)", "coverage.SITUATION": "report checklist of real-life facts (debt, law, tax), not remedies", "life_path.GATES": "job-to-business money gates, not remedies", "life_path.PROF": "kinds of work", "life_path.NUM_PLANET": "numerology map",
    "consult_guide.PERSONA": "import of rules/planet_persona.json (already in the bank via fault_funnel)", "bphs34.TABLE": "yoga descriptions", "analysis.BPHS34": "yoga descriptions", "factors.FACTORS": "factor registry",
    "factors.IN_REPORT": "factor ids", "lal_kitab.EFFECT": "effects of a placement, not remedies", "analysis.LK_EFFECT": "effects",
    "remedies.LK_EFFECT": "effects", "remedy_why.GENERAL": "why gems, pujas and fasts are left out (never advice)", "remedy_why.GEM_NAME": "gem names, only ever listed as left out", "remedy_why.REASON": "reasons why a remedy is left out", "remedy_why.EXCESS_OF": "what too much of a planet looks like", "lal_kitab.EXCLUDED_REASONS": "why unsafe items were removed", "links.DIRECTION_TIER": "source note",
    "ontology_domains.SAFETY_FIRST": "safety wording", "ontology_domains.SIDES": "area wording", "remedy_catalog.DIMENSIONS": "labels",
    "remedy_catalog.EVIDENCE": "study notes", "remedy_ontology.NAKSHATRA_TREE_NOTE": "note", "source_registry.SOURCES": "source list",
    "teacher_notes.ADOPTED": "rules", "texts.PH8_NOTES": "rules", "arbiter.CONTRA": "safety filters", "arbiter.NEVER": "safety wording",
    "arbiter.PRO": "professional help wording", "arbiter.RITUAL": "regex", "arbiter.STOP_RULES": "plan rules", "life_plan.DIM_EN": "labels",
    "notes_layer.AK_THEME": "soul themes", "rashi_week.SCREEN": "reel screen text", "remedy_eval.ACTION_WORDS": "parser words",
    "report_pack.AREA": "labels", "report_pack.YOGA_MEANING": "yoga meanings", "safety_gate.FIRST": "regex", "safety_gate.PROFILE": "regex",
    "remedies.KIND_INFO": "labels", "analysis.KIND_INFO": "labels", "remedies.UNIVERSAL_CAUTIONS": "cautions", "analysis.UNIVERSAL_CAUTIONS": "cautions",
    "festivals.KALA": "time windows", "reels.THEME": "reel themes", "reels.HOUSE_THEME": "reel themes", "reels.EVENT_HI": "labels",
    "planet_persona.AXES": "labels", "planet_persona.SEVERITY": "labels", "notes_layer.KARAKA_BHAVA": "rules", "rashi_week.GOOD": "weights",
    "analysis.KARAKA": "karaka list", "notes_layer.SUBJECT": "labels", "links.DIRECTION_PLANET": "direction map (in Vastu rows)",
    "links.LK_FRIENDS": "planet friendships", "links.LK_PAKKA_GHAR": "houses", "links.LK_RELATIVES": "in bank as Lal Kitab relatives",
    "links.DAY": "in bank as Colour and day", "jyotish_diagnosis.GROUP_HOUSE": "house words", "jyotish_diagnosis.LENS_DIMS": "labels",
    "notes_layer.NAKSHATRAS": "names", "factors.NOT_IN_REPORT_ON_PURPOSE": "factor decisions",
    "links.LK_ANIMAL_TIER": "source note", "weights.REMEDY": "weights", "weights.REMEDY_EASE": "weights",
    "weights.REMEDY_EFFICACY": "weights", "arbiter.WORSHIP": "kind labels",
    "ontology_planets.REMEDY_KINDS": "rules for each remedy kind (in bank as notes)",
    "remedy_universe.PLANET": "a view built from remedies.PLANET_REMEDIES, trees and links (no own data)",
    "remedy_universe.NAKSHATRA": "deities plus trees.NAK_TREE (in bank)", "remedy_universe.PLANET_SOURCES": "source notes",
    "granth_remedies.NO_REMEDY": "sentences that say a side has no granth remedy", "granth_remedies.SAV_MONTH": "the point counts of BPHS 72.11-28 a report can use, read only by granth_remedies.views",
    "granth_readings.SIGN_RX": "a pattern of sign names",
    "granth_remedies.BOOKS": "corpus file names whose rows are already in the bank's corpus", "granth_remedies.DAAN": "a word pattern, no remedy", "remedy_universe.NAKSHATRA_SOURCE": "source note", "remedy_universe.MISSING_TODO": "to-do list", "remedy_universe.NAVAGRAHA_STOTRA_SOURCE": "source note", "remedy_universe.JAIMINI_AK": "source note", "remedy_universe.KP_SIG": "source note", "remedy_audit.PRACTICE_NAME": "regex of practice names for dedupe", "remedy_audit.TAGS": "audit tags", "remedy_audit.HINDI_SUBST": "audit word map", "remedy_audit.SUBST": "audit word map", "remedy_audit.SKIP": "audit keys",
    "remedy_systems.SYSTEMS": "registry of systems", "remedy_checklist.CHECKLIST": "reference checklist",
    "vastu16.ZONES": "zone names and meanings", "vastu16.ZONE_TIER": "source note", "vastu16.AVOID": "what we never advise",
    "vastu16.HOW_TO_MEASURE": "how to read a compass", "vastu16.ELEMENT": "element map", "vastu16.MAIN": "labels",
    "vastu_layout.ROOMS": "room placement rules with verse refs (layout check, not remedies)", "vastu_layout.ROOM_ALIAS": "labels"}


def scan():
    bad, seen = [], {}
    for d in ("rules", "engine"):
        for f in sorted(os.listdir(os.path.join(ROOT, d))):
            if not f.endswith(".py") or f == "remedy_bank.py":
                continue
            try:
                mod = importlib.import_module(f[:-3])
            except Exception:
                continue
            for k in dir(mod):
                v = getattr(mod, k)
                if k.startswith("_") or not k.isupper() or isinstance(v, (types.ModuleType, types.FunctionType, int, float)):
                    continue
                name = f"{f[:-3]}.{k}"
                hits = []
                def walk(o):
                    if isinstance(o, str):
                        if 8 < len(o) < 400 and KW.search(o): hits.append(o)
                    elif isinstance(o, dict):
                        for x in o.values(): walk(x)
                    elif isinstance(o, (list, tuple, set)):
                        for x in o: walk(x)
                walk(v)
                if not hits and not NAME.search(k):
                    continue
                if id(v) in seen and isinstance(v, (dict, list)):
                    continue      # an alias of a table already checked
                seen[id(v)] = name
                import remedy_bank as RB
                if name not in RB.SOURCES and name not in COVERED and name not in IGNORED:
                    bad.append(f"{name}: {len(hits)} remedy-like lines, e.g. {hits[0][:60] if hits else '(by name)'}")
    return bad


if __name__ == "__main__":
    out = subprocess.run([sys.executable, os.path.join(ROOT, "rules", "remedy_bank.py")], capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    bad = scan()
    rows = list(csv.DictReader(open(os.path.join(ROOT, "rules", "remedy_bank.csv"), encoding="utf-8")))
    for b in bad: print("UNREGISTERED", b)
    print(f"{len(rows)} remedies in the bank; unregistered remedy tables: {len(bad)}")
    sys.exit(1 if bad else 0)
