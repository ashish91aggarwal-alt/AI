"""Tree remedies: birth-star (nakshatra) trees and the nine planets' sacred woods (samidha).

Sources: the nakshatra-tree list as kept at the Sringeri Nakshatravana (Wikipedia "Nakshatravana"; regional
lists differ, so any healthy native tree is a fine substitute) and the navagraha samidha list used in homa
(popular, BPHS 84.21 tradition). Planting, watering and caring for a tree is free or cheap and safe; it is
offered as a folk-tradition remedy only. Two trees have poisonous parts (Kuchla, Aak): never eat or handle
their seeds or latex, and keep them away from children and animals.
"""
NAK_TREE = ["Kuchla (nux-vomica; poisonous seeds, plant with care or choose Amla)", "Amla (Indian gooseberry)",
            "Gular (cluster fig)", "Jamun", "Khair (cutch tree)", "Agar (agarwood)", "Bamboo", "Peepal", "Nagkesar",
            "Banyan", "Palash (flame of the forest)", "Pakar (a fig tree)", "Chameli (jasmine) or Neem", "Bel",
            "Arjun", "Kaith (wood apple)", "Bakul (maulsari)", "Cane or Semal (regional lists differ)",
            "Sal", "Jal-vetas (willow) or Giloy", "Kathal (jackfruit)", "Aak (milkweed; latex is harmful, plant with care)",
            "Shami", "Kadamb", "Mango (regional lists differ)", "Neem (regional lists differ)", "Mahua"]
PLANET_TREE = {"Sun": "Aak (milkweed; latex is harmful)", "Moon": "Palash", "Mars": "Khair", "Mercury": "Apamarg (chirchita)",
               "Jupiter": "Peepal", "Venus": "Gular (cluster fig)", "Saturn": "Shami", "Rahu": "Durva grass",
               "Ketu": "Kusha grass"}
assert len(NAK_TREE) == 27


def tree_remedy(birth_nak: int, planets: list) -> dict:
    return {"birth_star_tree": NAK_TREE[birth_nak],
            "planet_trees": {p: PLANET_TREE[p] for p in planets if p in PLANET_TREE},
            "how": "plant or adopt one and water it regularly; a small, steady act of care",
            "safety": "never eat or handle seeds, sap or latex of Kuchla or Aak"}
