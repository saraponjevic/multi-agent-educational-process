"""
Agent za generisanje testova.                    *** KLJUCNI AGENT (LLM) ***

Ulaz:  nastavni ishodi, nastavni plan, LEKCIJE
Izlaz: {"questions": [{"id": "T1", "outcome": "O1", "type": "visestruki_izbor",
                       "text": "...", "options": ["A) ...", "B) ...", "C) ...", "D) ..."], "correct": "B",
                       "expected_answer": "B) ..."},
                      {"id": "T2", "outcome": "O1", "type": "otvoreno", "text": "...", "expected_answer": "..."}]}

TIPOVI PITANJA (od tipa zavisi ocenjivanje - agent answer_grader):
    visestruki_izbor - ponudjeni odgovori A-D, tacno jedan tacan -> proverava KOD (bez LLM-a)
    otvoreno         - kratak odgovor ili racun sa rezultatom       -> ocenjuje LLM
    kod              - napisi / dopuni kratak kod                   -> ocenjuje LLM
                       (samo ako oblast koristi programiranje)
Koliko pitanja kog tipa po ishodu: params.per_outcome u config/agents.yaml.

Konstruktivno uskladjivanje: pitanja i ocekivani odgovori moraju se zasnivati
ISKLJUCIVO na onome sto je predavano u lekcijama (inace test kaznjava ucenike
za gradivo koje nisu ni ucili).
"""
import re

from agents import graph_context
from agents.common import course_context, lessons_brief, uses_code
from engine.llm import ask_json, to_text

SYSTEM = (
    "Ti si strucnjak za proveru znanja. Pravis pitanja koja direktno proveravaju nastavne ishode "
    "(konstruktivno uskladjivanje: svako pitanje mora imati vezu sa ishodom). "
    "Pitanja i ocekivani odgovori se zasnivaju ISKLJUCIVO na sadrzaju lekcija koje su predavane."
)

MC = "visestruki_izbor"
QUESTION_TYPES = {
    MC: "4 ponudjena odgovora (A-D), TACNO JEDAN tacan; netacni su uverljivi (tipicne greske ucenika)",
    "otvoreno": "kratak odgovor (1-3 recenice) ili racun sa konacnim rezultatom",
    "kod": "napisi ili dopuni kratak kod (do 10 linija)",
}
DEFAULT_PER_OUTCOME = [MC, "otvoreno"]
LETTERS = "ABCDEF"


def run(data: dict) -> dict:
    course = data["course"]
    kg = data.get("kg")
    units = (data["inputs"].get("curriculum_structure") or {}).get("units", [])
    if kg:   # ishodi i lekcije iz grafa (lekcije vec nose svoje teme i ishode)
        outcomes, lessons = graph_context.outcomes(kg), graph_context.lessons(kg)
    else:
        outcomes = (data["inputs"].get("learning_outcomes") or {}).get("outcomes", [])
        lessons = (data["inputs"].get("lesson_generator") or {}).get("lessons", [])

    per_outcome = (data.get("params") or {}).get("per_outcome") or DEFAULT_PER_OUTCOME
    allowed = {k: v for k, v in QUESTION_TYPES.items() if k != "kod" or uses_code(course)}
    types_text = "\n".join(f'  - "{k}": {v}' for k, v in allowed.items())
    per_text = ", ".join(per_outcome)
    code_note = ('Ako ishod trazi programiranje, umesto "otvoreno" mozes dati pitanje tipa "kod".'
                 if uses_code(course) else 'Oblast ne koristi programiranje - NEMA pitanja tipa "kod".')

    user = f"""Kurs: {course['topic']}
Nastavni ishodi:
{to_text(outcomes)}
Nastavni plan:
{to_text(units)}
Lekcije koje su ucenici slusali - bitni delovi (jedini izvor gradiva):
{to_text(lessons_brief(lessons, (data["inputs"].get("lesson_generator") or {}).get("lessons")))}

{course_context(course)}

Tipovi pitanja:
{types_text}
Za SVAKI ishod napravi po jedno pitanje ovih tipova: {per_text}. {code_note}
Bar jedno pitanje neka bude PRIMENJENO: mali konkretan slucaj iz studije slucaja (brojevi, kratka tabela, recenica ili tekst u samom pitanju)
na kome ucenik nesto izracuna, odredi ili odluci; ocekivani odgovor tada sadrzi tacan rezultat.
Za pitanje "{MC}": polje "options" = lista od 4 odgovora ("A) ...", "B) ...", ...), "correct" = slovo tacnog.
Za ostale: "expected_answer" = ocekivani tacan odgovor koji se zasniva SAMO na lekcijama iznad
(isti pojmovi, iste formule, isti nacin - ne uvodi metode koje nisu predavane).
Pisi na jeziku: {course['language']}.
Vrati JSON:
{{"questions": [
  {{"id": "T1", "outcome": "O1", "type": "{MC}", "text": "...", "options": ["A) ...", "B) ...", "C) ...", "D) ..."], "correct": "B"}},
  {{"id": "T2", "outcome": "O1", "type": "otvoreno", "text": "...", "expected_answer": "..."}}]}}"""

    fallback = {"questions": []}
    for o in outcomes:
        for t in per_outcome:
            n = len(fallback["questions"]) + 1
            q = {"id": f"T{n}", "outcome": o.get("id"), "type": t,
                 "text": f"(hello world {t} pitanje za {o.get('id')})", "expected_answer": "(ocekivani odgovor)"}
            if t == MC:
                q.update(options=[f"{c}) (odgovor {c})" for c in "ABCD"], correct="B")
            fallback["questions"].append(q)
    result = ask_json(SYSTEM, user, fallback)
    questions = [normalize(q, i, course) for i, q in enumerate(result.get("questions", []), 1) if isinstance(q, dict)]
    return {"questions": questions,
            "types": {t: sum(q["type"] == t for q in questions) for t in QUESTION_TYPES},
            "_source": result.get("_source")}


def normalize(q: dict, i: int, course: dict) -> dict:
    """Sredi pitanje: poznat tip, ponudjeni odgovori 'A) ...', ispravno slovo tacnog odgovora."""
    q = dict(q)
    q["id"] = q.get("id") or f"T{i}"
    t = str(q.get("type") or "otvoreno").lower().replace(" ", "_")
    if t not in QUESTION_TYPES or (t == "kod" and not uses_code(course)):
        t = "otvoreno"
    if t == MC:
        options = [str(o).strip() for o in (q.get("options") or []) if str(o).strip()]
        options = [o if re.match(r"^[A-F][).:]\s", o) else f"{LETTERS[k]}) {o}" for k, o in enumerate(options)]
        correct = str(q.get("correct") or "").strip().upper()[:1]
        valid = [o[0] for o in options]
        if 2 <= len(options) <= 6 and correct in valid:
            q["options"], q["correct"] = options, correct
            q["expected_answer"] = next(o for o in options if o[0] == correct)
        else:                                  # neispravno pitanje sa izborom -> otvoreno pitanje
            t = "otvoreno"
            q.pop("options", None)
            q.pop("correct", None)
    q["type"] = t
    q.setdefault("expected_answer", "")
    return q


def write_graph(result: dict, g):
    """
    GRAF:  :Test_1 :zaKurs :Kurs_... ; :imaPitanje :Pitanje_T1 .
           :Pitanje_T1 :proveravaIshod :Ishod_O1 ; :tipPitanja "visestruki_izbor" ;
                       :ponudjeniOdgovori "A) ...\nB) ..." ; :tacanOdgovor "B" .
    """
    test = g.node("Test", "Test_1", label="Zavrsni test")
    g.link(test, "zaKurs", g.course)
    for q in result.get("questions", []):
        p = g.node("Pitanje", f"Pitanje_{q['id']}", label=q.get("text"))
        g.link(test, "imaPitanje", p)
        g.value(p, "ocekivaniOdgovor", q.get("expected_answer"))
        g.value(p, "tipPitanja", q.get("type"))
        if q.get("options"):
            g.value(p, "ponudjeniOdgovori", "\n".join(q["options"]))
            g.value(p, "tacanOdgovor", q.get("correct"))
        if q.get("outcome"):
            g.link(p, "proveravaIshod", g.ref(f"Ishod_{q['outcome']}"))
