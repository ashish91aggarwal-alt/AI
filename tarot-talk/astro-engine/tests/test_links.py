import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "rules"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "engine"))
from links import mulank, bhagyank, name_number, planet_links, mulank_card, MULANK_PLANET, DIRECTION_PLANET, LK_PAKKA_GHAR, PLANETS

def test_numbers():
    assert [mulank(d) for d in (4, 13, 22, 31)] == [4, 4, 4, 4]
    assert bhagyank(2000, 1, 13) == 7
    assert name_number("TAROT TALK")["number"] == 1
    assert name_number("AB", "pythagorean")["number"] == 3 and name_number("AB")["number"] == 3

def test_maps_complete():
    assert set(MULANK_PLANET.values()) == set(PLANETS)
    assert len(DIRECTION_PLANET) == 8 and set(LK_PAKKA_GHAR) == set(PLANETS)
    assert sorted(h for v in LK_PAKKA_GHAR.values() for h in v if h not in (5, 9, 11, 6)) == [1, 2, 3, 4, 7, 7, 8, 8, 10, 12]   # 12th is Rahu only (house karaka table)

def test_rahu_chain():
    c = mulank_card(4)
    assert c["planet"] == "Rahu" and "toilet" in " ".join(c["why_chain"]) and c["birth_days"] == [4, 13, 22, 31]
    assert planet_links("Rahu")["direction"] == ["South-West"]

def test_remedy_answer_has_links():
    from chart import BirthData
    from remedy_answer import answer
    a = answer("karz bahut hai", BirthData(2000, 1, 13, 12, 0, 5.5, 28.6139, 77.2090))
    assert "Mulank 4 -> Rahu" in a and "Vastu" in a and "not guaranteed" in a
