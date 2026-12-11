"""Every named yoga / factor in the outside checklist (rules/yoga_catalogue_outside.txt) gets one status:

  built        the engine computes it (yoga_registry, report_pack, strength, dashas, transits ...)
  family       covered by a whole-family rule (all 66 lord pairs, all parivartana pairs, Malika, yuti, Shubha/Papa forms,
               varga charts, karakas, arudha padas)
  kept_out     deliberately not computed for clients (longevity, death, illness, disability, adultery, child loss, curses,
               divorce): Tarot Talk safety rules; never shown
  not_built    a real gap, listed by name so it is never silent

  python3 yoga_catalogue.py          prints the counts and the not_built list
"""
from __future__ import annotations
import os, re

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "rules", "yoga_catalogue_outside.txt")

KEPT_OUT = re.compile(r"ayu\b|arishta|mriti|jara|chumbana|vyabhichara|shanda|vikalang|putranasha|sutakshaya|anapatya|aputra\b|vamsacheda|shapa|"
                      r"matrunasha|sodaranasha|viyoga|vivaha bhanga|kalatra nasha|bandhana|roga|krishanga|dehakashta|mooka|jada|asatyavadi|kapata|"
                      r"matibhramana|apakeerti|dushkriti|pamara|kuhu|asura|bahu stree|dvivivaha|punarvivaha|kalatraheena|deerghayu|matrudeerghayu|"
                      r"vanchana chora|grihanasha|vahana nasha|bhoomi nasha|nishturabhashi|durmukha|parihasaka", re.I)
FAMILY = re.compile(r"(lagnesha|dhanesha|sahajesha|chaturthesha|panchamesha|shashtesha|saptamesha|ashtamesha|navamesha|dashamesha|labhesha|vyayesha)-"
                    r"|kendra-trikona|parivartana|malika|yuti\b|^(shubha|papa) (sunapha|anapha|durudhara|vesi|vasi|ubhayachari)|"
                    r"(chandra|surya) (shubha|papa) kartari|karaka|arudha pada|^upapada$|dhana-|labha-|trika lord", re.I)
# names the engine computes (aliases normalised: lower case, no 'yoga'/'dosha', no spaces or hyphens)
BUILT = """raja dharmakarmadhipati yogakaraka neechabhangaraja neechabhanga viparitaraja harsha sarala vimala adhi lagnadhi mahabhagya chamara parvata
kahala srinatha shankha bheri mridanga parijata kalpadruma indra dhana lakshmi vasumati pushkala kusuma gauri saraswati daridra ruchaka bhadra hamsa
malavya shasha sunapha anapha durudhara kemadruma kemadrumabhanga chandramangala gajakesari kesari shakatalunar chatussagara vesi vasi ubhayachari
budhaditya nipuna rajju musala nala mala sarpa gada shakata vihaga shringataka hala vajra yava kamala vapi yupa shara shakti danda nauka kuta chhatra
chapa ardhachandra chakra samudra veena dama pasha kedara shula yuga gola mahaparivartana khalaparivartana dainyaparivartana shubha ashubha amala
shubhakartari papakartari matsya kurma brahma vishnu shiva ravi bhaskara marut budha pravrajya avayoga atmakarakaamatyakarakaraja arudhadhana
kaalsarp mangal guruchandal angaraka grahan shrapit vish pitru gandanta bhrigubindu yogipoint duplicateyogi gulika mandi horalagna ghatilagna
bhavalagna indulagna pushkaranavamsa shadbala sthanabala digbala kalabala chestabala naisargikabala drikbala bhavabala ishtaphala kashtaphala
vimshopakabala shodashavarga ashtakavarga sarvashtakavarga avasthasbaladi jagradadi deeptadi grahayuddha combustion retrograde vargottama
vimshottari yogini ashtottari kalachakra charadasha narayanadasha dwisaptatisama shodashottari muddadasha tajikavarshaphal sudarshanachakradasha
gocharafrommoon gocharafromlagna vedha ashtakavargatransit sadesati ashtamashani kantakashani saturnreturn doubletransit rahuketutransit
eclipsesonnatalpoints tarabala chandrabala transitovernataldegrees nadi bhakoot upapada arudhapadas sandhi avayogi
dhuma vyatipata parivesha indrachapa upaketu 64thnavamsa 22nddrekkana lajjitadi vipareetavedha jupiterreturn
mahadhana bhagya mahalakshmi kalanidhi swaveeryaddhana akasmikadhana dhananasha rina rinamukti duryoga nirbhagya nisswa mahaviparitaraja
shashteshaviparita ashtameshaviparita vyayeshaviparita mahaparivartanaraja rajabhanga rajayogacancellation viparitarajabhanga mahaaraja maharaja
simhasana rajalakshana khadga trilochana go gurumangala parakrama bhoomi bhoomiprapti grihaprapti uttamagriha bhoomilabha vahana vahanaprapti
paitrikasampatti daridrabhanga ashtalakshmi dhanalakshmi rajayogaactivation dhanayogabhanga dhanakaraka dhanabhava labhabhava""".split()


def norm(n: str) -> str:
    return re.sub(r"[\s\-()]|yoga|dosha", "", n.lower().replace("—", "-").replace("–", "-"))


def load() -> list[tuple[str, str]]:
    out, sec = [], ""
    for line in open(SRC, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("# "): continue
        if line.startswith("## "): sec = line[3:]; continue
        for n in line.split("|"):
            if n == "PAIR_PARIVARTANA_66":
                out += [(sec, f"{i}-{k} Parivartana") for i in range(1, 13) for k in range(i + 1, 13)]
            elif n.strip(): out.append((sec, n.strip()))
    return out


def status(name: str) -> str:
    n = norm(name)
    if KEPT_OUT.search(name): return "kept_out"
    if n in BUILT: return "built"
    if FAMILY.search(name) or re.match(r"^\d+-\d+parivartana$", n): return "family"
    return "not_built"


def catalogue() -> dict:
    rows = [{"section": s, "name": n, "status": status(n)} for s, n in load()]
    cnt = {}
    for r in rows: cnt[r["status"]] = cnt.get(r["status"], 0) + 1
    return {"rows": rows, "counts": cnt, "not_built": [r["name"] for r in rows if r["status"] == "not_built"]}


if __name__ == "__main__":
    c = catalogue()
    print("total", len(c["rows"]), c["counts"])
    print("NOT BUILT:", ", ".join(c["not_built"]))
