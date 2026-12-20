"""Loads the rules read from the classical corpus (rules/corpus/*.json, written by the knowledge scout's
corpus readers; brief in rules/corpus/BRIEF.md) and applies the never-advise gate.

Every rule keeps its verse (`ref`), tier and the translation used, so a report line can cite it (rule-only
reports). `advise` false = recorded for completeness, never shown as advice; GATE re-checks advise-true rules
with the same unsafe patterns the remedy scout uses, so a reader's slip cannot reach a client."""
import glob, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
CORPUS = os.path.join(HERE, "corpus")

GATE = [
    ("gem", r"\b(gem|gems|ratna|ruby|pearl|coral|emerald|sapphire|diamond|vaidurya|cat'?s.eye|gomed|hessonite)\b"),
    ("costly", r"\b(gold|silver image|golden|lakh|crore|1008|horse|elephant|land|bed)\b|\b(gift|donate|daan|give)\b[^.]{0,40}\b(cow|bull|ox|bullock|buffalo)\b"),
    ("animal harm or meat", r"\b(meat|flesh|liquor|wine|sacrifice of|animal skin|kill)\b"),
    ("into water", r"\b(float|throw|immerse|flow)\b[^.]{0,30}\b(river|water|stream)\b"),
    ("ingest non-food", r"\b(urine|panchagavya|cow dung|ash)\b"),
    ("fear or death", r"\b(death|die|dies|dead|destroy|destruction|ruin|curse|misery|calamit)\w*"),
    ("guarantee", r"\b(guarantee|surely|certainly|definitely|100%|wiped out|all evils?|never fail)\b"),
    ("health treatment", r"\b(cure|cures|healthy|disease|leprosy|barren|stillbirth|illness|fever)\b"),
    ("harsh label or stigma", r"\b(low[- ]born|low caste|outcaste|base person|menial|sinful|sinner|thief|thieves|cruel|shameless|adulter\w*|unchaste|chastity|untruthful|deceitful|deceptive|miserable|wicked|executioner|childless|mean|deceiver|ugly|imprison\w*|lifespan|long life|long-lived|early death|wards? off)\b"),
    ("discrimination or harm to others", r"\b(caste|brahmins? only|sudra|widow|enemy|enemies|rivals?|subdue\w*|abhichara|vashya|daughter after|son after)\b"),
]


def load_all():
    out = []
    for p in sorted(glob.glob(os.path.join(CORPUS, "*.json"))):
        d = json.load(open(p, encoding="utf-8"))
        for r in d.get("rules", []):
            r = dict(r); r["_file"] = os.path.basename(p); r["_text"] = d.get("text")
            out.append(r)
    return out


def gate_hits(r):
    t = " ".join(str(r.get(k) or "") for k in ("content", "for", "claimed_result", "when"))
    remedy = r.get("kind") in (None, "remedy", "conduct")
    # gems/gold named as a result (gains) are not advice; check them only on remedies
    return [name for name, rx in GATE if (remedy or name not in ("gem", "costly")) and re.search(rx, t, re.I)]


def advisable(planet=None, kind=None):
    """Rules that may be shown as advice: advise true AND no gate hit."""
    return [r for r in load_all() if r.get("advise") and not gate_hits(r)
            and (planet is None or r.get("planet") == planet) and (kind is None or r.get("kind") == kind)]


def sacred_reading(planet=None, kind=None):
    """Rules kept OUT of client advice (advise false or a gate hit) but never deleted (Ashish, 15 Dec 2026:
    "keep dropped rules in sacred reading"). They are for the reader's own eyes during a private sacred reading
    of one person, to judge later if any is of use. Each carries why it is held back. Never print these in a
    client report or as advice; the rule-only gate still applies to anything said aloud."""
    out = []
    for r in load_all():
        hits = gate_hits(r)
        if r.get("advise") and not hits:
            continue
        if (planet is None or r.get("planet") == planet) and (kind is None or r.get("kind") == kind):
            r["held_back"] = r.get("why") or r.get("advise_reason") or ("gate: " + ", ".join(hits))
            out.append(r)
    return out


def stats():
    rs = load_all()
    return {"rules": len(rs), "new": sum(r.get("engine") == "new" for r in rs),
            "advisable": len(advisable()), "sacred_reading": len(sacred_reading()), "files": len({r["_file"] for r in rs})}


if __name__ == "__main__":
    print(stats())
