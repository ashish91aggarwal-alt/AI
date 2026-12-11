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

KEPT_OUT = re.compile(r"marana|beeja|kshetra sphuta|mrityu|\b(alp|madhy|purn|deergh|amit)ayu\b|arishta|mriti|jara|chumbana|vyabhichara|shanda|vikalang|putranasha|sutakshaya|anapatya|aputra\b|vamsacheda|shapa|"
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
paitrikasampatti daridrabhanga ashtalakshmi dhanalakshmi rajayogaactivation dhanayogabhanga dhanakaraka dhanabhava labhabhava
srilagna varnadalagna pranapada pushkarabhaga mrityubhaga shayanadi sthiradasha shooladasha patyayinidasha kakshya murtinirnaya latta
griharirmana grihanirmana grihalabha bhratrumooladdhanaprapti arudhadarapadaraja horalagnaraja lagnahoraghatisambandha shubhaargalaraja
arudhalagnadhana
shadvargaraja vaiseshikamsarajas labha dhanapada kaalamrita mangalbhanga shanirahu shaniketu shanimangal ikkabala induvara ithasala isarafa nakta yamaya
manau kamboola gairikamboola khallasara radda duhphalikutha dutthotthadavira tambira kuttha durupha naisargikadasha kunda mrityusphuta pranasphuta
dehasphuta trisphuta chatussphuta panchasphuta beejasphuta kshetrasphuta kalaupagraha mrityuupagraha ardhaprahara yamaghantaka dhanasaham karmasaham
vivahasaham putrasaham vidyasaham punyasaham rajyasaham rogasaham 64thnavamsafrommoon kharadrekkana grahaarudha muntha parijatamsa uttamamsa gopuramsa
simhasanamsa paravatamsa devalokamsa brahmalokamsa airavatamsa trikonashodhana ekadhipatyashodhana shodhyapinda""".split()


def norm(n: str) -> str:
    n = re.sub(r"\b(yoga|dosha)\b", "", n.lower().replace("—", "-").replace("–", "-"))
    return re.sub(r"[\s\-()]", "", n)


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


def _more_names():
    import yoga_rules_more as YM
    out = set()
    for R in YM.RULES:
        base = R["name"].split(" (")[0]
        for part in base.split("/"):
            out.add(norm(part.strip()))
    return out


MORE = None
ALIAS = {"chhatrabhava": "chhatra", "rajachakra": "chakra", "dwadashottari": "x", "panchottari": "x", "shatabdika": "x", "chaturashitisama": "x",
         "shashtihayani": "x", "shattrimshasama": "x", "trimurti": "hari", "suparijata": "suparijata", "sannyasa": "pravrajya", "astra": "astra",
         "vahanaprapti": "vahana", "rajasambandha": "raja", "dhanaprapti": "dhana", "dhanavriddhi": "dhana", "dhanalakshmi": "lakshmi",
         "chandraadhi": "adhi", "chandradhana": "dhana", "harihara brahma": "hari", "hariharabrahma": "hari", "khadga": "khadga",
         "mahaviparitaraja": "mahaviparitaraja", "shashteshaviparita": "harsha", "ashtameshaviparita": "sarala", "vyayeshaviparita": "vimala",
         "rajayogacancellation": "rajabhanga", "rajacancellation": "rajabhanga", "vaiseshikamsarajayogas": "vaiseshikamsarajas", "vayu": "marut", "rajabhrashta": "rajabhanga", "rajabhanga": "rajabhanga", "viparitarajabhanga": "viparitarajabhanga",
         "musalabhavavariant": "musala", "chapanonnabhasavariant": "chapa", "golanonnabhasavariant": "gola", "kemadrumadosha": "kemadruma",
         "alpayu": "ayu", "madhyayu": "ayu", "purnayu": "ayu", "amitayu": "ayu", "deerghayu": "ayu", "arishta": "balarishta",
         "vivahabhanga": "kalatranasha", "dampatyaviyoga": "kalatranasha", "dampatyasukha": "kalatrasukha", "aputra": "anapatya", "vamsacheda": "anapatya",
         "satputra": "putrasukha", "nishturabhashi": "durmukha", "jada": "buddhijada", "dvivivaha": "dvivivaha", "punarvivaha": "dvivivaha",
         "dwadashasahodara": "dwadasha", "saptasankhyasahodara": "dwadasha", "bhoominasha": "bhoominasha", "kalanirdeshatputranasha": "kalanirdeshatputranasha"}
# rare_more.py (Dec 2026): sign and planet dashas, longevity spans (sensitive), Sarvatobhadra, Dagdha, Vighati, Tajika balas, Prastara AV
RARE = set("""drigdasha mooladasha taradasha sudasha mandookadasha trikonadasha brahmadasha varnadadasha kaladasha yogardhadasha chakradasha
padanadhamsadasha kendradidasha panchaswaradasha pindayudasha amsayudasha ashtakavargadasha niryanashooladasha sarvatobhadrachakra vighatilagna
dagdharashi dagdhanakshatra harshabala panchavargeeyabala dwadashavargeeyabala prastaraashtakavarga""".split())
# names whose rule could not be checked against a source we may use; they wait for the owner's purchased book (BVR 300 Combinations)
# or for data we do not have. Never guessed.
WAITING = {"mudrika": "definition not in any free source we may use: waits for the BVR book",
           "vahanalabha": "BVR wording needed (differs from Vahana yoga): waits for the book",
           "matrugami": "BVR wording needed: waits for the book", "sahodareesangama": "BVR wording needed: waits for the book",
           "satkathadishravana": "BVR wording needed: waits for the book", "jananatpurvampitrumarana": "BVR wording needed: waits for the book",
           "upapadacancellation": "school-specific rule set: waits for a named source",
           "drekkananavamsalagnaraja": "source not identified: waits for a named source",
           "sahayogi": "term not defined the same way in two sources: waits for a named source",
           "adhanalagna": "needs the conception time, which nobody has"}
COND_DASHA = {"dwadashottari", "panchottari", "shatabdika", "chaturashitisama", "shashtihayani", "shattrimshasama"}


def status(name: str) -> str:
    global MORE
    if MORE is None: MORE = _more_names()
    n = norm(name)
    if n in COND_DASHA or n in RARE: return "built_sensitive" if n in ("pindayudasha", "amsayudasha", "ashtakavargadasha", "niryanashooladasha") else "built"
    if n in WAITING: return "waiting"
    a = ALIAS.get(n, n)
    if n in BUILT or a in BUILT or n in MORE or a in MORE:
        return "built_sensitive" if KEPT_OUT.search(name) else "built"
    # nothing is kept out any more (owner, 2026-12-11): an unbuilt sensitive name is simply not built yet
    if FAMILY.search(name) or re.match(r"^\d+-\d+parivartana$", n): return "family"
    return "not_built"


def catalogue() -> dict:
    rows = [{"section": s, "name": n, "status": status(n)} for s, n in load()]
    cnt = {}
    for r in rows: cnt[r["status"]] = cnt.get(r["status"], 0) + 1
    return {"rows": rows, "counts": cnt, "not_built": [r["name"] for r in rows if r["status"] == "not_built"],
            "waiting": {r["name"]: WAITING[norm(r["name"])] for r in rows if r["status"] == "waiting"}}


if __name__ == "__main__":
    c = catalogue()
    print("total", len(c["rows"]), c["counts"])
    print("NOT BUILT:", ", ".join(c["not_built"]))
    print("WAITING:", c["waiting"])
