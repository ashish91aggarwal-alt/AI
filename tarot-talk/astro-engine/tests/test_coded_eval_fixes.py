"""Two coded_eval bugs found by the sacred-report review (22 Dec 2026), and the condition words of 26 Dec 2026."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "engine"))
import coded_eval as CE
from chart import BirthData, vedic_chart


def _chart():
    return CE.FullChart.from_vedic(vedic_chart(BirthData(1990, 6, 15, 10, 30, 5.5, 28.61, 77.21)))


def test_empty_condition_is_unknown():
    c = _chart()
    assert CE.evaluate({"domain": "natal", "cond": {"all": []}}, c) is None
    assert CE.evaluate({"domain": "natal", "cond": []}, c) is None


def test_lal_kitab_house_is_checked_with_extra_cond():
    c = _chart()
    p = "Saturn"; h = c.house(p); other = h % 12 + 1
    always = {"any": [{"in_house": [p, h]}, {"not": {"in_house": [p, h]}}]}
    assert CE.evaluate({"domain": "lal_kitab", "planet": p, "house": other, "cond": [always]}, c) is False
    assert CE.evaluate({"domain": "lal_kitab", "planet": p, "house": h}, c) is True


def _made(lagna="Aries", **deg):
    """A made-up chart: planet=(sign, degree)."""
    from chart import SIGNS
    pos = dict(Sun=("Aries", 10), Moon=("Taurus", 5), Mars=("Gemini", 7), Mercury=("Aries", 25), Jupiter=("Leo", 12),
               Venus=("Pisces", 20), Saturn=("Libra", 3), Rahu=("Virgo", 9), Ketu=("Pisces", 9))
    pos.update(deg)
    L = SIGNS.index(lagna)
    c = CE.FullChart.__new__(CE.FullChart)
    v = vedic_chart(BirthData(1990, 6, 15, 10, 30, 5.5, 28.61, 77.21))
    v["lagna"]["sign"] = lagna; v["lagna"]["longitude"] = L * 30 + 15.0
    for p in v["planets"]:
        s, d = pos[p["name"]]
        i = SIGNS.index(s)
        p.update(sign=s, longitude=i * 30 + d, degree=d, house=(i - L) % 12 + 1, retrograde=p["name"] in ("Rahu", "Ketu"))
    return CE.FullChart.from_vedic(v)


def test_house_lord_tokens():
    c = _made()                                   # Aries lagna: L1 Mars, L5 Sun, L9 Jupiter, L10 = L11 Saturn
    h = lambda x: CE.holds(c, x)
    assert h({"in_house": ["@L5", 1]}) and h({"dignity": ["@L5", "exalted"]}) and h({"in_house": ["@L1", 3]})
    assert h({"with": ["@L5", "Mercury"]}) and not h({"with": ["@L5", "@L9"]})
    assert h({"aspected_by": ["@L10", "@L5"]})    # Sun in Aries looks at Saturn in Libra
    assert h({"in_house": ["@L10/Moon", 7]})      # Moon in Taurus: the 10th from it is Aquarius, lord Saturn, in the 7th
    assert not h({"with": ["@L10", "@L11"]}) and not h({"aspected_by": ["@L10", "@L11"]})   # one planet rules both
    assert not h({"with": ["Mars", "Mars"]})
    for bad in ("@L13", "@Lx", "@L5/Pluto"):
        assert CE.evaluate({"domain": "natal", "cond": {"in_house": [bad, 1]}}, c) is None


def test_count_signs_and_divisions():
    c = _made(); h = lambda x: CE.holds(c, x)
    ex = [{"dignity": [p, "exalted"]} for p in CE.SEVEN]          # Sun, Moon, Venus, Saturn exalted here
    assert h({"count_at_least": [4, ex]}) and not h({"count_at_least": [5, ex]})
    signs = ["Aries", "Taurus", "Gemini", "Leo", "Pisces", "Libra"]
    assert h({"all_in_signs": signs}) and not h({"all_in_signs": signs[:-1]})     # Rahu in Virgo is not counted
    from nakshatra_lore import good_vargas
    n = good_vargas("Sun", c.L("Sun"))
    assert n >= 1 and h({"good_vargas_min": ["Sun", n]}) and not h({"good_vargas_min": ["@L5", n + 1]})


def test_bhava_kutuhalam_d_on_made_charts():
    import json
    E = json.load(open(os.path.join(os.path.dirname(__file__), "..", "rules", "coded", "bhava_kutuhalam_d.json")))["entries"]
    on = lambda n, c: CE.evaluate(E["bhava_kutuhalam_d_" + n], c)
    assert on("14_11", _made(Sun=("Sagittarius", 5), Jupiter=("Leo", 5))) is True and on("14_11", _made()) is False
    leo = dict(Sun=("Leo", 10), Jupiter=("Leo", 12), Mars=("Leo", 20))
    assert on("14_21", _made("Leo", **leo)) is True and on("14_21", _made("Leo", **dict(leo, Mars=("Virgo", 1)))) is False
    fall = dict(Mars=("Cancer", 5), Venus=("Cancer", 8), Moon=("Gemini", 5), Jupiter=("Gemini", 5), Mercury=("Aries", 25))
    assert on("14_32", _made(**fall)) is True         # Aries lagna: Mars in its fall with the 2nd lord Venus
    assert on("14_32", _made(**dict(fall, Jupiter=("Pisces", 5)))) is False    # Jupiter looks at it
    assert on("14_15", _made("Cancer", Mars=("Virgo", 5))) is True       # Mars in the 3rd looks at the 9th, Pisces
    assert on("14_15", _made("Cancer", Mars=("Gemini", 5))) is False
    assert on("7_32_b", _made(Sun=("Aries", 2), Moon=("Aries", 20))) is True
    assert on("7_32_b", _made(Sun=("Aries", 20), Moon=("Aries", 2))) is False     # dark Moon
    assert on("14_1", _made()) is False                                  # Saturn alone is not joined by a malefic


if __name__ == "__main__":
    for f in [v for k, v in sorted(globals().items()) if k.startswith("test_")]: f()
    print("ok test_coded_eval_fixes")
