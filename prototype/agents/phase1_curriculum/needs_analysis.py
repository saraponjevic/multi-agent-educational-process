"""
Agent za analizu obrazovnih potreba.             *** KLJUCNI AGENT (LLM) ***

Ulaz:  SAMO tema kursa (i opciono ciljna grupa, broj casova, zahtevi iz course.yaml)
Izlaz: {"domain": "hemija", "needs": [...], "uses_code": false,
        "course_update": {"target_group": "...", "case_study": "...", "constraints": [...],
                          "domain": "...", "uses_code": false}}

ZASTO JE BITAN (sugestija profesora - generalizacija):
    Ranije su STUDIJA SLUCAJA i OGRANICENJA bili rucno napisani u course.yaml, i to samo za
    klasifikaciju. Sada ih pravi ovaj agent za BILO KOJU oblast (hemija, istorija, SQL...).
    Polje "course_update" engine upisuje u opis kursa (engine/invoker.py), pa ga svi kasniji
    agenti (lekcije, zadaci, nastavnik, test) dobijaju isto kao ranije rucni materijal.
    Rucno zadato u course.yaml (material_source: manual) uvek ima prednost - zbog poredjenja.

Uputstva ispod opisuju KAKAV treba da bude dobar materijal (osobine rucnog materijala),
a ne sadrzaj za jednu oblast - tako agent pravi "slican" materijal za bilo koju temu.
"""
from agents.common import given_note, scope_text
from engine.llm import ask_json

SYSTEM = (
    "Ti si iskusan metodicar nastave koji priprema kratke kurseve iz BILO KOJE oblasti "
    "(prirodne nauke, programiranje, jezici, drustvene nauke...). Prvo prepoznas oblast i publiku, "
    "pa osmislis jedan konkretan primer koji ce se provlaciti kroz ceo kurs i realna ogranicenja."
)

CASE_STUDY_RULES = """STUDIJA SLUCAJA = JEDAN konkretan, realan primer iz oblasti koji se provlaci kroz SVE lekcije,
zadatke i test (zato kurs lici na pravi kurs, a ne na niz nepovezanih definicija). Dobra studija slucaja:
  - je konkretna situacija iz zivota/prakse te oblasti (ne apstraktna definicija),
  - ima MALE KONKRETNE PODATKE u obliku PRIRODNOM ZA OBLAST - npr. prirodne nauke: merenja i brojevi;
    jezik i knjizevnost: recenice ili kratak tekst; istorija: dogadjaji, datumi, izvori; programiranje: podaci i kod
    (na njima se kasnije racuna, analizira ili zakljucuje RUCNO); NE ubacuj brojeve i tabele ako ih oblast ne koristi,
  - je dovoljno bogata da pokrije sve teme kursa, a dovoljno mala da stane u 3-6 recenica,
  - ima tacne podatke (bez izmisljenih cinjenica koje nisu tacne u toj oblasti)."""

CONSTRAINTS_RULES = """OGRANICENJA = 3-5 kratkih pravila koja sve lekcije i zadaci moraju postovati, npr.:
  - trajanje (broj casova x 45 minuta),
  - koliko matematike/formula je dozvoljeno za ovu publiku,
  - ako oblast koristi programiranje: jezik i najveca duzina koda; ako NE koristi - nema koda,
  - ako oblast ima racuna: mali brojevi koji se mogu izracunati rucno (ako nema - izostavi ovo pravilo),
  - bezbednost / etika ako je bitno za oblast (npr. hemijski eksperimenti)."""


def run(data: dict) -> dict:
    course = data["course"]
    units = course.get("num_units", 2)
    scope = scope_text(course)
    user = f"""Tema kursa: {course['topic']}
Oblast / predmet: {(course.get('domain') or '(nije zadata - odredi je)') + given_note(course, 'domain')}
Ciljna grupa: {(course.get('target_group') or '(nije zadata - predlozi realnu publiku za ovu temu)') + given_note(course, 'target_group')}
Broj nastavnih jedinica (casova): {units}
Dodatni zahtevi: {course.get('requirements') or '(nema)'}
{scope}

Polja koja je zadao korisnik su PRAVILA - prepisi ih u odgovor bez izmena, ne predlazi drugacije.
1. Odredi OBLAST (domen) kojoj tema pripada i da li se u ovoj oblasti prirodno koristi programski kod.
2. Navedi 3-5 obrazovnih potreba (sta publika treba da ume posle kursa){' - SAMO unutar zadatog obuhvata' if scope else ''}.
3. Osmisli studiju slucaja{' koja pokriva ono sto OBAVEZNO ulazi i ne izlazi van obuhvata' if scope else ''}.
{CASE_STUDY_RULES}
4. Postavi ogranicenja.
{CONSTRAINTS_RULES}

Pisi na jeziku: {course['language']}.
Vrati JSON:
{{"domain": "naziv oblasti", "target_group": "publika", "uses_code": false,
  "needs": ["..."], "case_study": "3-6 recenica sa konkretnim podacima", "constraints": ["..."]}}"""

    fallback = {
        "domain": f"oblast teme '{course['topic']}'",
        "target_group": course.get("target_group") or "ucenici kojima je tema nova",
        "uses_code": False,
        "needs": ["razumevanje osnovnih pojmova", "prakticna primena"],
        "case_study": f"(hello world) jedan konkretan primer za temu '{course['topic']}' sa malom tabelom podataka",
        "constraints": [f"{units} casa po 45 minuta", "zadaci koriste podatke iz studije slucaja"],
    }
    result = ask_json(SYSTEM, user, fallback)
    uses_code = result.get("uses_code")
    uses_code = uses_code if isinstance(uses_code, bool) else str(uses_code).lower() in ("true", "da", "yes")
    constraints = result.get("constraints") or []
    if isinstance(constraints, str):
        constraints = [constraints]

    # NAPISI -> OCENI -> ISPRAVI: evaluator kurikuluma proveri studiju slucaja, pa se ona jednom ispravi
    review = None
    if (data.get("params") or {}).get("self_review") and result.get("case_study"):
        from agents.phase1_curriculum.curriculum_evaluator import evaluate_case_study
        from agents.revision import revise_case_study
        ctx = {**course, "target_group": course.get("target_group") or result.get("target_group")}
        found = evaluate_case_study(ctx, result["case_study"])
        review = {"issues": found["issues"], "source": found["source"], "revised": False,
                  "before": result["case_study"]}
        if found["issues"]:
            result["case_study"] = revise_case_study(ctx, result["case_study"], found["issues"])
            review["revised"] = True

    return {
        "domain": result.get("domain"),
        "needs": result.get("needs", []),
        "uses_code": uses_code,
        "course_update": {
            "domain": result.get("domain"),
            "target_group": result.get("target_group"),
            "case_study": result.get("case_study"),
            "constraints": [str(c) for c in constraints],
            "uses_code": uses_code,
        },
        "review": review,
        "_source": result.get("_source"),
    }
