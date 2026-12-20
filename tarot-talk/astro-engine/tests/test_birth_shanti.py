"""Tests for engine/birth_shanti.py (fictional birth moments, Delhi unless noted)."""
import json, os, re, sys
ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "engine")); sys.path.insert(0, os.path.join(ROOT, "rules"))
from chart import BirthData
from birth_shanti import birth_shanti

DEL = (5.5, 28.61, 77.21)


def bd(y, mo, d, h, mi, where=DEL):
    return BirthData(y, mo, d, h, mi, *where)


# fictional moments found by scanning Jan-Feb 1990 (Delhi), each hitting the named condition
CASES = {
    "Bhadra (Vishti karana) birth": bd(1990, 1, 1, 0, 0),
    "Lagna gandanta": bd(1990, 1, 1, 6, 10),
    "Vyatipata yoga birth": bd(1990, 1, 2, 4, 59),
    "Tithi gandanta": bd(1990, 1, 2, 7, 27),
    "Avama (kshaya) tithi birth": bd(1990, 1, 2, 8, 4),
    "Harsh yoga birth": bd(1990, 1, 4, 0, 9),
    "Gandmool star": bd(1990, 1, 4, 10, 38),
    "Nakshatra gandanta": bd(1990, 1, 5, 3, 54),
    "Yamaghanta birth": bd(1990, 1, 10, 0, 27),
    "Vaidhriti yoga birth": bd(1990, 1, 10, 23, 16),
    "Minor ganda star": bd(1990, 1, 12, 3, 38),
    "Sankranti birth": bd(1990, 1, 14, 3, 44),
    "Abhukta Mula": bd(1990, 1, 23, 14, 40),
    "Krishna Chaturdashi birth": bd(1990, 1, 25, 5, 31),
    "Amavasya birth": bd(1990, 1, 26, 1, 15),
    "Birth during lunar eclipse": bd(1990, 2, 9, 23, 32),
    "Birth during solar eclipse": bd(2019, 12, 26, 9, 30, (5.5, 13.08, 80.27)),   # annular eclipse seen from Chennai
}


def _names(b):
    return [c["condition"] for c in birth_shanti(b)]


def test_each_condition_fires():
    for name, b in CASES.items():
        assert any(n.startswith(name) for n in _names(b)), (name, _names(b))


def test_shape_and_safety():
    bad = re.compile(r"\b(gem|gems|gold|cow|bullock|homa|curse|death|die|danger|abandon)\b", re.I)
    seen = 0
    for b in CASES.values():
        for c in birth_shanti(b):
            assert {"condition", "why", "remedies", "sensitive"} <= set(c)
            assert isinstance(c["sensitive"], bool) and c["remedies"]
            costs = [r["cost"] for r in c["remedies"]]
            assert set(costs) <= {"free", "cheap", "costly"} and costs[0] == "free"   # free part first
            for r in c["remedies"]:
                assert r["text"] and r["ref"]
                if r["cost"] == "costly":
                    assert r["text"].startswith("Astrologer may suggest; costly")
                else:
                    assert not bad.search(r["text"]), r["text"]
                seen += 1
            assert not re.search(r"\b(curse|will die|death)\b", c["why"], re.I)
    assert seen > 50


def _corpus_ranges():
    out = []
    for f in ("bphs_85_90", "bphs_91_97", "hora_ratnam"):
        for r in json.load(open(os.path.join(ROOT, "rules", "corpus", f + ".json"), encoding="utf-8"))["rules"]:
            m = re.match(r"(BPHS|Hora Ratnam) (\d+)\.(\d+)(?:-(\d+))?", r["ref"])
            if m:
                out.append((m[1], int(m[2]), int(m[3]), int(m[4] or m[3])))
    return out


def test_refs_exist_in_corpus():
    rng = _corpus_ranges()
    covered = lambda book, ch, v: any(b == book and c == ch and a <= v <= z for b, c, a, z in rng)  # noqa: E731
    for b in CASES.values():
        for c in birth_shanti(b):
            for r in c["remedies"]:
                for part in r["ref"].split(";"):
                    m = re.match(r"\s*(BPHS|Hora Ratnam) (\d+)\.(\d+)(?:-(\d+))?", part)
                    assert m, part
                    book, ch, v1, v2 = m[1], int(m[2]), int(m[3]), int(m[4] or m[3])
                    assert covered(book, ch, v1) and covered(book, ch, v2), part


def test_relatives_optional():
    b = CASES["Gandmool star"]
    nak = next(c for c in birth_shanti(b) if c["condition"].startswith("Gandmool"))["condition"].split("(")[1].split(" pada")[0]
    assert not any("parent's or sibling's" in n for n in _names(b))
    with_rel = birth_shanti(b, relatives={"father": nak, "sibling": ["Rohini"]})
    hit = [c for c in with_rel if "parent's or sibling's" in c["condition"]]
    assert hit and "father" in hit[0]["why"] and "sibling" not in hit[0]["why"] and hit[0]["sensitive"]
    other = birth_shanti(b, relatives={"mother": bd(1990, 1, 4, 10, 38)})   # BirthData works too
    assert any("parent's or sibling's" in c["condition"] for c in other)


def test_plain_birth_quiet_and_krishna_part1_skipped():
    # Krishna Chaturdashi part 1 needs no shanti (BPHS 87.1-3)
    from birth_shanti import _edge, _tithi_i
    b = CASES["Krishna Chaturdashi birth"]
    start = _edge(b.jd_ut(), _tithi_i, forward=False)
    import swisseph as swe
    y, m, d, h = swe.revjul(start + 5.5 / 24 + 0.02)
    b1 = bd(y, m, d, int(h), int((h % 1) * 60))
    assert not any(n.startswith("Krishna Chaturdashi") for n in _names(b1))


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f(); print("ok", k)
