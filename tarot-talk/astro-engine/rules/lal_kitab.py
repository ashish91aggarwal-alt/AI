"""
Lal Kitab house remedies (Dec 2026), curated for client use.

Source (free, public web): AstroSage's Lal Kitab e-book pages, one per planet, house by house
(https://astrosage.com/lalkitab/LK<Planet>.asp, edited by Surinder Shanker), read in Dec 2026.
The Lal Kitab itself (five Urdu editions, 1939-1952, Pt. Roop Chand Joshi) is still under copyright in
India, so no copy of the book is kept here: these are the remedy IDEAS, written in our own words.

How the engine uses them
- Lal Kitab reads the house a planet sits in (counted from the lagna; signs step back). A house remedy is
  for a planet that is troubling the native, so the engine offers it only for a planet it is calming in the
  client's problem area, in that planet's own house.
- Tier D (folk tradition), kind 'tradition'. Never ranked above research, professional or classical steps.
- Every item passed the same gates as the rest of the catalog. LEFT OUT, by rule (not by taste):
    * sexual or intimate instructions, and rules imposed on a spouse or child (nose piercing, washing,
      'wife should ...', marriage-age or remarriage orders)
    * anything thrown into rivers, canals or gutters (lead, rum, coins, coconuts, pitchers): water pollution
    * milk to snakes, feeding monkeys, keeping a deer: harm to animals or illegal (Wildlife Protection Act)
    * drinking cow urine, milk with a heated gold piece, giving out medicines, carrying lead: health risk
    * cremation-ground rituals, building and breaking walls, rules about widows, disabled or 'untouchable'
      people, or keeping relatives away from each other: unsafe, wasteful or discriminatory
  Animal feeding is routed through shelters and gaushalas; giving is small and affordable.
Each cell keeps 1-3 safe items; 'avoid' items (alcohol, lies, quarrels) are conduct and always safe.
"""
from __future__ import annotations

SRC = "https://astrosage.com/lalkitab/LK{p}.asp"
from links import LK_PAKKA_GHAR as PAKKA_GHAR   # one table for the whole engine (Mercury 6-7, Jupiter 2,5,9,11: astrobix fixed-house table)

LK = {
 "Sun": {
  1: ["Keep a small hand pump or water source working at the family home", "Leave a small dark store-room at the left end of the house"],
  2: ["Give coconut, mustard oil or almonds at a place of worship", "Stay out of quarrels over money, property and women; do not take free rice, silver or milk"],
  3: ["Keep your mother happy and serve others rice or milk", "Avoid wrong deeds and misuse of power"],
  4: ["Give food to the needy", "Prefer gold, silver or cloth trade over iron and wood"],
  5: ["Keep the kitchen in the east of the home"],
  6: ["Follow family customs and rites", "After dinner, cool the kitchen stove with a sprinkle of milk-water", "Keep Ganga water at home"],
  7: ["Cut down on salt", "Take something sweet and water before starting work", "Offer a small piece of roti to the stove before meals"],
  8: ["Do not keep white clothes piled up at home; avoid a south-facing house", "Take something sweet and water before new work"],
  9: ["Keep and use the family's old brass vessels; do not sell them", "Give silver items now and then; do not accept silver gifts", "Avoid both extreme anger and extreme softness"],
  10: ["Avoid blue and black clothes", "Avoid alcohol and meat"],
  11: ["Avoid meat and alcohol", "Keep almonds or radish by your bedside at night and give them at a temple next day"],
  12: ["Keep an open courtyard or open space at home", "Be truthful and forgive opponents"],
 },
 "Moon": {
  1: ["Use silver vessels for water and food rather than glass", "Avoid a green-dominant wardrobe and decor"],
  2: ["Give silver or rice; respect your mother and older women", "Avoid building a temple inside the house"],
  3: ["Serve guests water and milk", "Honour young girls (kanya pujan) on Durga festivals"],
  4: ["Never sell milk for profit or waste it", "Keep a pot of water or milk at hand before starting new work", "Touch your mother's or elders' feet for blessings"],
  5: ["Guard your tongue; no abuse, greed or deceit", "Do some public service"],
  6: ["Serve milk to your father; avoid milk at night yourself", "Help build or maintain a water source at a hospital"],
  7: ["Keep your mother happy", "Never sell milk or water for profit"],
  8: ["Avoid gambling and flirting", "Perform shraddha for ancestors", "Give gram and pulses at a place of worship"],
  9: ["Keep a small square piece of silver in your cupboard", "Give milk to workers"],
  10: ["Visit a place of worship", "Avoid milk at night; avoid alcohol and meat"],
  11: ["Give milk at a Bhairav temple or to the needy"],
  12: ["Visit places of worship", "Avoid funding free schools or feeding sadhus as a remedy"],
 },
 "Mars": {
  1: ["Avoid taking things free when you can pay; keep away from lies and wrong deeds"],
  2: ["A trade linked to the Moon (cloth, dairy) suits you", "Help provide drinking water for the public"],
  3: ["Be soft-hearted, never arrogant; treat brothers well", "Wear a silver ring on the left hand"],
  4: ["Offer sweetened milk at the roots of a banyan tree", "Keep a square piece of silver"],
  5: ["Keep a clean moral life", "Keep a pot of water by your bed at night and pour it on a plant in the morning", "Offer shraddha to ancestors and plant a neem tree"],
  6: ["Give salt instead of sweets on a son's birth", "Worship Ganesha"],
  7: ["Keep a solid piece of silver at home", "Give sweets to daughters, sisters and their families"],
  8: ["Wear a silver chain", "Give sweet tandoori roti to dogs through a shelter", "Eat meals in the kitchen"],
  9: ["Respect your elder brother and his family", "Follow family customs; give rice, milk and jaggery at a place of worship"],
  10: ["Never sell ancestral property or the family's gold", "Do not let milk boil over onto the fire"],
  11: ["Never sell ancestral property", "Keep sindoor or honey in an earthen pot at home"],
  12: ["Start the day with a little honey (not if you are diabetic)", "Share sweets with others"],
 },
 "Mercury": {
  1: ["Avoid meat, eggs and alcohol", "Prefer steady desk work over running around"],
  2: ["Avoid meat, eggs and alcohol"],
  3: ["Feed birds", "Avoid a south-facing house"],
  4: ["Apply a saffron tilak for 43 days", "Wear a silver chain for peace of mind"],
  5: ["Wear a copper coin on a white thread", "Serve cows through a gaushala"],
  6: ["Begin important work in front of your daughter or holding flowers", "Avoid a north-facing house"],
  7: ["Avoid partnership business and speculation"],
  8: ["Keep rainwater or milk in a container on the roof"],
  9: ["Avoid green-dominant clothes", "Do not accept amulets (tabeez) from wandering sadhus"],
  10: ["Avoid meat, eggs and alcohol", "Give rice and milk at a place of worship"],
  11: ["Wear a copper coin on a white thread or a silver chain", "Do not accept amulets; avoid emerald"],
  12: ["Wear a stainless-steel ring", "Apply a saffron tilak and visit places of worship", "Take advice before any new or important work"],
 },
 "Jupiter": {
  1: ["Serve cows through a gaushala", "Give Mercury, Venus and Saturn items (green gram, curd, mustard oil) at a place of worship"],
  2: ["Give in charity regularly", "Get potholes in front of your house filled (report them to the municipality)"],
  3: ["Honour young girls (kanya pujan) with sweets and fruit", "Keep away from flatterers"],
  4: ["Serve your elders", "Avoid a temple with idols inside the house"],
  5: ["Serve priests and teachers", "Do not accept donations or gifts"],
  6: ["Give Jupiter items (yellow cloth, turmeric, gram) at a temple", "Give clothes to a priest"],
  7: ["Worship Shiva", "Keep a little gold wrapped in yellow cloth"],
  8: ["Plant or water a peepal tree", "Give ghee, potatoes and camphor at a temple"],
  9: ["Visit a temple daily", "Avoid alcohol"],
  10: ["Apply a saffron tilak", "Give almonds at a place of worship", "Avoid an idol temple inside the house"],
  11: ["Keep a little gold on your body; wear a copper bangle", "Water a peepal tree"],
  12: ["Never give false evidence", "Serve sadhus and water a peepal tree", "Keep water and fennel by your bedside at night"],
 },
 "Venus": {
  1: ["Take advice from others before big decisions", "Serve cows through a gaushala"],
  2: ["Give cow ghee at a temple", "Stay faithful in marriage"],
  3: ["Respect your wife; never insult her", "Stay faithful in marriage"],
  4: ["Keep the roof clean", "Give kheer or milk to elderly women"],
  5: ["Serve cows and mother-like women", "Stay faithful in marriage"],
  6: ["Do not leave work unfinished"],
  7: ["Serve cows through a gaushala", "Give jowar at a temple"],
  8: ["Do not accept daan", "Bow your head at places of worship"],
  9: ["Keep silver and honey in the house foundation or a corner", "Wear silver with a touch of red"],
  10: ["Avoid alcohol and meat"],
  11: ["Follow the Mercury remedies; give oil on Saturdays"],
  12: ["Show your spouse love, respect and honour", "Serve cows; give in charity"],
 },
 "Saturn": {
  1: ["Avoid alcohol and meat", "Offer sweetened milk at the roots of a banyan tree"],
  2: ["Apply a curd or milk tilak; visit a temple regularly"],
  3: ["Feed dogs through a shelter", "Keep a dark store-room in the house", "Avoid alcohol and meat"],
  4: ["Feed crows; give milk or rice to animals in a gaushala", "Avoid alcohol; avoid laying foundations at night; avoid milk at night"],
  5: ["Give salty snacks on your son's birthday", "Give almonds at a temple and keep half at home"],
  6: ["Feed a black dog through a shelter", "Do not bring home new leather or iron goods when Saturn troubles you"],
  7: ["Serve a black cow through a gaushala", "Avoid alcohol and adultery"],
  8: ["Keep a square piece of silver", "Sit on a stone or wooden seat while bathing"],
  9: ["Work with gold or saffron, or silver or cloth, if you trade"],
  10: ["Visit a temple; avoid meat, alcohol and eggs", "Feed the blind or give to a blind school"],
  11: ["Keep a vessel of water before important work", "Avoid alcohol; keep a clean moral life"],
  12: ["Tie twelve almonds in black cloth in an iron box and keep it in a dark room", "Do not start alcohol or meat"],
 },
 "Rahu": {
  1: ["Wear a silver necklace", "Do not accept electrical goods or blue/black clothes from in-laws"],
  2: ["Keep a small solid silver ball in your pocket", "Use Jupiter items (gold, yellow cloth, saffron); keep good ties with your mother"],
  3: ["Do not keep ivory at home"],
  4: ["Wear silver"],
  5: ["Keep a small silver elephant at home", "Avoid alcohol, meat and adultery"],
  6: ["Never harm your brothers or sisters", "Care for a black dog (your own or through a shelter)"],
  7: [],   # source items here are a marriage-age order and coconuts in a river: both left out
  8: ["Keep a square piece of silver", "Keep fennel under your pillow at night"],
  9: ["Apply a saffron tilak daily; wear a little gold", "Keep good ties with your in-laws"],
  10: ["Keep your head covered (a cap)", "Feed the blind or give to a blind school"],
  11: ["Drink water from a silver glass", "Do not accept electrical gifts; avoid blue sapphire and ivory"],
  12: ["Eat meals in the kitchen", "Keep fennel and rock sugar under your pillow for sleep"],
 },
 "Ketu": {
  1: ["Apply a saffron tilak", "If children are troubled, give a black-and-white blanket at a temple"],
  2: ["Apply a turmeric or saffron tilak; visit temples and bow your head"],
  3: ["Apply a saffron tilak; wear a little gold"],
  4: ["Wear silver", "Care for a dog (your own or through a shelter)"],
  5: ["Give milk and sugar", "Follow the Jupiter remedies"],
  6: ["Wear a gold ring on a finger of the left hand", "Care for a dog (your own or through a shelter)"],
  7: ["Apply a saffron tilak", "Avoid false promises, pride and harsh speech"],
  8: ["Give a black-and-white blanket at a temple", "Worship Ganesha"],
  9: ["Keep a small rectangular piece of gold at home", "Respect elders, especially your father-in-law"],
  10: ["Keep honey in a silver pot at home", "Follow the Moon and Jupiter remedies; stay faithful"],
  11: ["Care for a black dog (your own or through a shelter)"],
  12: ["Worship Ganesha", "Keep fennel and rock sugar under your pillow for sleep"],
 },
}

GENERAL = [  # Lal Kitab general rules on the same pages, safe forms
    "Eat meals in the kitchen, not in bed; clear out long-unused things (Rahu)",
    "Respect elders and teachers; do not upset your father (Jupiter)",
    "Keep a pot of water by your bed at night and pour it on a plant in the morning",
    "Set aside a small share of your meal for animals, through a shelter or gaushala",
]
EXCLUDED_REASONS = ["intimate or spouse/child instructions", "throwing things into water", "harm to animals or illegal",
                    "health risk from ingestion or medicines", "cremation-ground, wasteful or discriminatory rules"]


def remedies(planet: str, house: int) -> list:
    """safe items for this planet in this house; the general rules when the cell has none"""
    return LK.get(planet, {}).get(int(house), []) or GENERAL[:2]


def coverage() -> dict:
    cells = [(p, h) for p in LK for h in range(1, 13)]
    filled = sum(1 for p, h in cells if LK[p].get(h))
    return {"cells": len(cells), "filled": filled, "pct": round(100 * filled / len(cells), 1)}


if __name__ == "__main__":
    print(coverage())


# Planet-in-house effects, Lal Kitab, in our own short words (paraphrased from AstroSage's free Lal Kitab pages,
# Dec 2026); fear, health and death lines left out on purpose. Read with the remedies above; folk tradition.
EFFECT = {
 "Sun": {1: "charitable, steady earner who trusts own judgement", 2: "self-reliant, skilled, helpful to family",
         3: "independent, good with numbers and study", 4: "wise manager; steady income and trade gains",
         5: "family and children prosper; favour from authorities", 6: "good fortune and help from official quarters",
         7: "success through service or government work; keep ego out of marriage", 8: "honest, can win official favour; watch temper and money",
         9: "lucky and kind; helping others brings return", 10: "official benefits and comfort", 11: "gains from authority and a growing family",
         12: "steady income and family harmony when afflictions are absent"},
 "Moon": {1: "soft-hearted, mother's blessings help", 2: "good education; Moon-type work (milk, water, travel) helps",
          3: "long-term gains; education does well", 4: "respected, prosperous and generous", 5: "honest effort brings official favour; avoid greed and secrecy",
          6: "learning comes through effort", 7: "steady money; keep peace between spouse and mother", 8: "studies and inherited property need care; avoid gambling",
          9: "kind and devout; drawn to pilgrimage", 10: "good fortune; simple religious visits help", 11: "family matters need attention and simple remedies",
          12: "restless thoughts; charity and calm routines help"},
 "Mars": {1: "good-natured; prosperity rises from the late twenties", 2: "gains through in-laws; keep dealings straight",
          3: "humility brings reward; siblings and in-laws prosper", 4: "temper and jealousy can disturb home peace; keep calm",
          5: "children bring credit; prosperity grows with age", 6: "courageous and fair; gains through trade", 7: "ambition succeeds; family grows",
          8: "keeps commitments whatever the cost; support younger siblings", 9: "elders' blessings bring early respect", 10: "very good for prosperity and recognition",
          11: "good for trade; courage and fairness", 12: "good overall; sweets and sharing are the traditional aids"},
 "Mercury": {1: "diplomatic and persuasive", 2: "sharp mind and money sense; avoid self-centredness", 3: "sibling and father's money matters need care",
             4: "good for trade and official favour", 5: "happiness, money and wisdom, depending on other planets", 6: "self-made success through land, trade or print",
             7: "helpful to spouse's family; avoid partnership business", 8: "a demanding placement; simple remedies ease it",
             9: "restless mind; guard your reputation", 10: "official favour and good livelihood", 11: "money and reputation need care; children study well",
             12: "rest can be disturbed; calm routines help"},
 "Jupiter": {1: "wealth and self-made progress; luck through marriage and official help", 2: "gains from respect and inheritance; look after Venus matters",
             3: "learning and steady income; avoid unfriendly company", 4: "wealth, property and honour; help in hard times", 5: "prosperity grows with children; honest work pays",
             6: "piety and generosity help; avoid selfishness", 7: "luck rises after marriage; faith helps", 8: "comforts and help in hard times",
             9: "fame and money; known for keeping one's word", 10: "disciplined, shrewd conduct brings status", 11: "keep the family together; avoid debts",
             12: "good conduct and faith bring comfort and money"},
 "Venus": {1: "attractive and popular; lead the family gently", 2: "money grows over time; keep conduct clean", 3: "charm and popularity; a supportive spouse",
           4: "a comfortable life; avoid family quarrels", 5: "early ups and downs; good character brings later success", 6: "money grows when the partner is cared for; finish what you start",
           7: "good for marriage and partnership", 8: "partnerships bring strain; never stand guarantee for others", 9: "money comes through hard work",
           10: "craft and practical skill; spouse's advice protects", 11: "spouse's family, especially brothers-in-law, help", 12: "a supportive spouse; spiritual and literary talent"},
 "Saturn": {1: "mixed; depends on the 3rd, 7th and 10th houses", 2: "wise, kind and well-off; keep in-law ties warm", 3: "good intuition; avoid alcohol and meat",
            4: "devoted to parents; keep the home peaceful", 5: "take pride lightly; plan house-building carefully", 6: "good when work is steady and marriage is not rushed",
            7: "very good; work with machinery or iron and a harmonious marriage", 8: "family ties, especially brothers, need care", 9: "success in travel, trade or engineering; helping others pays",
            10: "very good: money, official favour and ambition", 11: "income through shrewdness; depends on Rahu and Ketu", 12: "money and few enemies; keep habits clean"},
 "Rahu": {1: "good for status and official dealings", 2: "money and prestige when calm; avoid family strain", 3: "progress and money; guard speech and spending by relatives",
          4: "intelligence and money; look after mother and home", 5: "wisdom and income; give time to children and spouse", 6: "intelligence and victory over rivals",
          7: "money, with care in marriage; avoid risky electrical trade", 8: "plan for legal and unexpected costs; keep family close", 9: "keep faith and family ties strong; avoid disputes",
          10: "respect when Saturn is well placed", 11: "gains with father's support; choose friends with care", 12: "restless mind and heavy spending; protect your sleep"},
 "Ketu": {1: "hard-working and well-off; travel and transfers likely", 2: "family property and fruitful travel; watch spending", 3: "good children and a devout nature",
          4: "devout, gives sound advice; keep family peace", 5: "ease with money when supported", 6: "good for children and advice; avoid needless trips and disputes",
          7: "money and respect even from rivals; avoid false promises", 8: "family stability; patience in marriage", 9: "obedient and lucky; time abroad; help the maternal family",
          10: "luck and self-reliance", 11: "very good for money", 12: "money, status and charity"},
}
assert all(len(v) == 12 for v in EFFECT.values())
