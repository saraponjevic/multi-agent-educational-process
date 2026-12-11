"""
Agent za definisanje nastavnih ishoda.          *** KLJUCNI AGENT (LLM) ***

Ulaz:  tema kursa, kompetencije, predznanje, obuhvat,
       opciono: ishodi iz nastavnog programa (agent za analizu postojecih kurikuluma)
Izlaz: {"outcomes": [{"id": "O1", "competency": "K1", "text": "...", "level": "...", "indicator": "...",
                      "prerequisites": []},
                     {"id": "O3", ..., "prerequisites": ["O1"]}]}
Graf:  Kompetencija --imaIshod--> NastavniIshod
       NastavniIshod --ishodImaPreduslov--> NastavniIshod      (vidi write_graph na dnu)

PREDUSLOVI MEDJU ISHODIMA (struktura znanja):
  Model za svaki ishod navodi od kojih ISHODA OVOG KURSA on STVARNO zavisi (bez kog ishoda se ovaj
  ne moze savladati) - to NIJE isto sto i "prethodni ishod": dva ishoda mogu oba zavisiti od O1,
  a ne zavisiti jedan od drugog (racvanje, a ne lanac).
  Kod posle proveri: dozvoljeni su samo RANIJI ishodi (manji redni broj) -> nema kruga.
  Ako model ne navede preduslove (npr. mock rezim), sistem ih kao ranije izvodi iz redosleda tema.

OVO JE UZOR kako izgleda "pravi" agent:
  1. iz `data` uzmes sta ti treba
  2. napises SYSTEM poruku (ko je agent) i USER poruku (sta tacno da uradi + format)
  3. pozoves ask_json(...) i das mu FALLBACK (hello world odgovor za mock rezim)
"""
from agents.common import scope_text
from engine.llm import ask_json, to_text

SYSTEM = (
    "Ti si strucnjak za dizajn kurikuluma i instrukcioni dizajn. "
    "Formulises MERLJIVE nastavne ishode koristeci aktivne glagole (Blumova taksonomija)."
)


def run(data: dict) -> dict:
    course = data["course"]
    competencies = (data["inputs"].get("competency_identification") or {}).get("competencies", [])
    prior = (data["inputs"].get("prior_knowledge_analysis") or {}).get("prerequisites", [])
    # ishodi iz nastavnog programa (agent za analizu postojecih kurikuluma) - polazna tacka, ne izmisljamo
    program = data["inputs"].get("existing_curricula_analysis") or {}
    program_text = ""
    if program.get("outcomes"):
        origin = ("iz zvanicnog programa" if program.get("source") == "dokument"
                  else "tipicni za ovaj uzrast (znanje modela, nije provereno)")
        program_text = (f"Ishodi {origin} - osloni se na njih i prilagodi ih kursu:\n{to_text(program['outcomes'])}\n"
                        + (f"NE ulazi (uci se kasnije): {to_text(program['not_at_this_level'])}\n"
                           if program.get("not_at_this_level") else ""))

    # broj ishoda raste sa obuhvatom: 1 cas -> 3 do 5 (isto kao ranije), vise casova -> vise ishoda,
    # da bi prostor znanja nad ishodima bio dovoljno bogat (sugestija profesora)
    units = int(course.get("num_units") or 1)
    count = "3 do 5" if units <= 1 else f"{2 * units + 2} do {3 * units + 3}"

    user = f"""Kurs: {course['topic']}
Ciljna grupa: {course.get('target_group', '')}
Broj nastavnih jedinica: {course['num_units']}
Zahtevi: {course.get('requirements', '')}
Kompetencije koje treba razviti: {to_text(competencies)}
Predznanje ucenika: {to_text(prior)}
{scope_text(course)}
{program_text}
Definisi {count} merljivih nastavnih ishoda, poredjanih od osnovnijih ka slozenijim.
Svaki ishod vezi za jednu kompetenciju (polje "competency" = oznaka kompetencije, npr. K1).
Za svaki ishod navedi i "prerequisites": oznake RANIJIH ishoda ovog kursa bez kojih se taj ishod
STVARNO ne moze savladati (npr. da bi izracunao brzinu, mora znati sta je brzina).
  - Navedi samo stvarnu zavisnost, NE samo zato sto je ishod ranije u spisku.
  - Dva ishoda mogu zavisiti od istog osnovnog ishoda, a ne zavisiti jedan od drugog.
  - Prvi ishod i ishodi koji se mogu nauciti nezavisno imaju prazan spisak [].
Pisi na jeziku: {course['language']}.
Vrati JSON u formatu:
{{"outcomes": [{{"id": "O1", "competency": "K1", "text": "Ucenik ce moci da ...", "level": "pamcenje|razumevanje|primena|analiza|sinteza|evaluacija", "indicator": "sta ucenik konkretno pokazuje/predaje", "prerequisites": []}}]}}"""

    fallback = {"outcomes": [
        {"id": "O1", "competency": "K1", "text": "Ucenik objasnjava osnovni pojam teme", "level": "razumevanje",
         "indicator": "daje definiciju i primer", "prerequisites": []},
        {"id": "O2", "competency": "K2", "text": "Ucenik primenjuje znanje na jednostavnom zadatku", "level": "primena",
         "indicator": "resava zadatak", "prerequisites": ["O1"]},
    ]}
    result = ask_json(SYSTEM, user, fallback)
    clean_prerequisites(result.get("outcomes") or [])

    # NAPISI -> OCENI -> ISPRAVI: evaluator kurikuluma proveri ishode i preduslove, pa se oni jednom isprave
    if (data.get("params") or {}).get("self_review") and result.get("outcomes"):
        from agents.phase1_curriculum.curriculum_evaluator import evaluate_outcomes
        from agents.revision import revise_outcomes
        found = evaluate_outcomes(course, result["outcomes"])
        result["review"] = {"issues": found["issues"], "source": found["source"], "revised": False,
                            "before": result["outcomes"]}
        if found["issues"]:
            fixed = revise_outcomes(course, result["outcomes"], found["issues"])
            clean_prerequisites(fixed)
            result["outcomes"] = fixed
            result["review"]["revised"] = True
    return result


def clean_prerequisites(outcomes: list):
    """
    Preduslovi smeju biti samo RANIJI ishodi iz istog spiska (zato graf preduslova nikad nema krug).
    Ako model nije dao preduslove ni za jedan ishod, polje se brise -> sistem koristi stari nacin
    (izvodjenje iz redosleda tema u planu).
    """
    outcomes[:] = [o for o in outcomes if isinstance(o, dict) and o.get("id")]
    if not any("prerequisites" in o for o in outcomes):
        return
    seen = []
    for o in outcomes:
        given = o.get("prerequisites") or []
        given = [given] if isinstance(given, str) else given
        o["prerequisites"] = [p for p in dict.fromkeys(str(x).strip() for x in given) if p in seen]
        seen.append(o["id"])

def write_graph(result: dict, g):
    """
    GRAF: rezultat agenta -> cvorovi i veze.
        :Komp_K1  :imaIshod  :Ishod_O1 .
        :Ishod_O1 a :NastavniIshod ; rdfs:label "..." ; :nivo "primena" .
        :Ishod_O3 :ishodImaPreduslov :Ishod_O1 .        (preduslovi koje je naveo model)
    Pokazatelj (indicator) NE upisuje ovaj agent - to je posao agenta za pokazatelje.
    """
    outcomes = [o for o in result.get("outcomes", []) if isinstance(o, dict) and o.get("id")]
    for o in outcomes:
        ishod = g.node("NastavniIshod", f"Ishod_{o['id']}", label=o.get("text"))
        g.value(ishod, "nivo", o.get("level"))
        if o.get("competency"):
            g.link(g.ref(f"Komp_{o['competency']}"), "imaIshod", ishod)
    for o in outcomes:
        for p in o.get("prerequisites") or []:
            g.link(g.ref(f"Ishod_{o['id']}"), "ishodImaPreduslov", g.ref(f"Ishod_{p}"))
