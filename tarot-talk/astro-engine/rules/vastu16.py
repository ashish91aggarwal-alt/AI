"""
16-zone Vastu layer (owner's ask, 12 Dec 2026), on top of the 8-direction roster in links.py.

- 16 zones of 22.5 degrees each, measured with a compass from the centre of the home or shop.
- Zone meanings follow the modern 16-zone school (MahaVastu style). They are a modern system, not a classical
  text: tier C. The 8 main directions, their planets and the 5 elements are classical: tier B.
- Remedies here are free or cheap objects, colours, cleaning and placement only. No structural changes,
  no costly yantra installation, nothing that frightens.
These are tradition links for remedies and content; they were not tested as predictors.
"""
from links import DIRECTION_PLANET

ZONES = [  # (code, name, centre degree, meaning in the 16-zone school)
    ("N", "North", 0, "money and new chances"),
    ("NNE", "North of North-East", 22.5, "health and the body's resistance"),
    ("NE", "North-East", 45, "clear thinking and prayer"),
    ("ENE", "East of North-East", 67.5, "fun and family ease"),
    ("E", "East", 90, "contacts, name and support from people"),
    ("ESE", "East of South-East", 112.5, "worry and over-thinking (keep it light)"),
    ("SE", "South-East", 135, "cash flow"),
    ("SSE", "South of South-East", 157.5, "strength and confidence"),
    ("S", "South", 180, "fame and rest"),
    ("SSW", "South of South-West", 202.5, "letting go of waste and costs"),
    ("SW", "South-West", 225, "skills, family bonds and stability"),
    ("WSW", "West of South-West", 247.5, "study and savings"),
    ("W", "West", 270, "gains and profit"),
    ("WNW", "West of North-West", 292.5, "letting go of sadness"),
    ("NW", "North-West", 315, "support, banking and things that must move (goods to sell)"),
    ("NNW", "North of North-West", 337.5, "attraction and closeness"),
]
ZONE_TIER = ("C", "Modern 16-zone Vastu school (MahaVastu style); not in classical texts")
ELEMENT = {"NE": "water", "SE": "fire", "SW": "earth", "NW": "air", "centre": "space"}   # classical corner elements (tier B)
MAIN = {"N": "North", "NE": "North-East", "E": "East", "SE": "South-East", "S": "South", "SW": "South-West", "W": "West", "NW": "North-West"}


def zone_of(deg: float) -> dict:
    """Compass degree (0-360, North = 0) -> zone."""
    i = int(((deg % 360) + 11.25) // 22.5) % 16
    c, n, mid, m = ZONES[i]
    return {"code": c, "name": n, "from": (mid - 11.25) % 360, "to": (mid + 11.25) % 360, "meaning": m}


def degrees(code: str) -> str:
    z = next(x for x in ZONES if x[0] == code)
    return f"{(z[2] - 11.25) % 360:g} to {(z[2] + 11.25) % 360:g} degrees"


HOW_TO_MEASURE = ("Stand at the centre of the home or shop with a phone compass, away from metal. Move the phone in a figure-8 "
                  "to calibrate it, hold it flat, and read the degree. North is 0, East is 90, South is 180, West is 270.")

# planet -> (main direction code, what to do there). Free or cheap; tier C unless noted.
PLANET_ZONE = {
    "Sun": ("E", "Keep the East light and open; move black or very dark things away from the East wall; a sunrise picture or a copper or brass sun on the East wall."),
    "Moon": ("NW", "Keep a silver or steel pot of clean water in the North-West, change it daily and pour it into a plant; white or silver tones there."),
    "Mars": ("S", "Keep the South heavy and closed rather than open; red or earthy tones; no water feature in the South."),
    "Mercury": ("N", "Keep the North clutter-free with a green plant; the cash box or accounts here, opening to the North."),
    "Jupiter": ("NE", "Keep the North-East clean, light and low: prayer place, light yellow, no heavy cupboards, no dustbin."),
    "Venus": ("SE", "Keep the South-East for fire (kitchen, stove); cream or light pink decor and fragrance; no water tank here."),
    "Saturn": ("W", "Keep heavy storage and old files in the West; dark blue or grey; keep it tidy, never broken items."),
    "Rahu": ("SW", "Keep the South-West heavy and dry: no water, no clutter of broken things; the head of the family sits or sleeps here."),
    "Ketu": ("NW", "Schools disagree (North-West in temple layouts, South-West in many rosters); keep both clean and clutter-free rather than adding objects."),
}

SHOP_RULES = [
    ("NW", "Keep goods that must sell fast in the North-West zone (the air zone that keeps things moving)."),
    ("SW", "Keep heavy, slow stock and the owner's seat in the South-West; no water there."),
    ("N", "Cash box in the North, opening towards the North."),
    ("NE", "Keep the North-East light: a small prayer place, no heavy stock, no dustbin."),
    ("SSW", "Dustbin and waste in the South of South-West."),
]

AVOID = ["Breaking walls, moving doors or other building changes on astrology grounds",
         "Costly yantras or pujas sold as must-do",
         "Fear lines about the home"]


def vastu_plan(weak_planets: list, place: str = "home") -> list:
    """Free/cheap Vastu steps for the planets a chart wants strengthened or calmed."""
    out, seen = [], set()
    for p in weak_planets:
        if p not in PLANET_ZONE: continue
        code, step = PLANET_ZONE[p]
        if code in seen: continue
        seen.add(code)
        out.append({"planet": p, "zone": MAIN.get(code, code), "degrees": degrees(code), "step": step,
                    "tier": "C"})   # the steps are modern 16-zone advice even when the direction is classical
    if place == "shop":
        out += [{"planet": None, "zone": MAIN.get(c, c), "degrees": degrees(c), "step": s, "tier": "C"} for c, s in SHOP_RULES]
    return out
