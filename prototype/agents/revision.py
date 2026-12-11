"""
ISPRAVKA PO PRIMEDBAMA EVALUATORA  (napisi -> oceni -> ispravi)

Agent koji pise sadrzaj, pre nego sto ga preda dalje, pozove evaluatora i - ako on nadje probleme - JEDNOM
ispravi svoj rezultat. Tako se greska ispravlja TAMO GDE JE NASTALA, pre nego sto stigne do zadataka i testa.

    analiza potreba   : studija slucaja   (evaluator: agents/phase1_curriculum/curriculum_evaluator.py)
    agent za ishode   : ishodi + preduslovi
    agent za lekcije  : lekcija           (evaluator: agents/phase2_content/lesson_evaluator.py)

Ukljucuje se parametrom agenta u config/agents.yaml:  params: {self_review: true}
Ispravka menja SAMO ono sto je evaluator prijavio; ostalo (oblik, delovi, oznake) ostaje isto.
U izlazu agenta ostaje zapis "review": sta je evaluator nasao i da li je ispravljeno.
"""
from engine.llm import ask_json, to_text

SYSTEM = (
    "Ti si autor nastavnog materijala koji ispravlja svoj rad po primedbama recenzenta. "
    "Ispravljas SAMO ono na sta se primedbe odnose, a sve ostalo ostavljas isto."
)


def _issues_text(issues: list) -> str:
    return to_text([{k: i.get(k) for k in ("outcome", "unit", "type", "quote", "problem", "suggestion") if i.get(k)}
                    for i in issues])


def revise_case_study(course: dict, case_study: str, issues: list) -> str:
    user = f"""Kurs: {course['topic']} (ciljna grupa: {course.get('target_group', '')})

STUDIJA SLUCAJA:
\"\"\"
{case_study}
\"\"\"

PRIMEDBE RECENZENTA:
{_issues_text(issues)}

Ispravi studiju slucaja tako da resis SVE primedbe. Zadrzi istu ideju primera, duzinu (3-6 recenica)
i konkretne podatke ako su tacni i prirodni za oblast; netacno ili nerealno ispravi ili izbaci.
Pisi na jeziku: {course['language']}.
Vrati JSON: {{"case_study": "..."}}"""
    result = ask_json(SYSTEM, user, {"case_study": case_study})
    text = str(result.get("case_study") or "").strip()
    return text or case_study


def revise_outcomes(course: dict, outcomes: list, issues: list) -> list:
    user = f"""Kurs: {course['topic']} (ciljna grupa: {course.get('target_group', '')})

NASTAVNI ISHODI:
{to_text(outcomes)}

PRIMEDBE RECENZENTA:
{_issues_text(issues)}

Ispravi ishode tako da resis SVE primedbe: popravi preduslove (samo stvarne zavisnosti; preduslov uvek mora biti
ishod sa MANJIM rednim brojem - ako treba, promeni redosled ishoda), preformulisi ishod koji nije merljiv,
ispravi nivo, spoji ishode koji se ponavljaju. Oznake neka budu O1, O2, ... redom; svaki ishod zadrzava
polja "competency", "text", "level", "indicator", "prerequisites". Ostalo ne menjaj.
Pisi na jeziku: {course['language']}.
Vrati JSON: {{"outcomes": [{{"id": "O1", "competency": "K1", "text": "...", "level": "...", "indicator": "...", "prerequisites": []}}]}}"""
    result = ask_json(SYSTEM, user, {"outcomes": outcomes})
    fixed = [o for o in result.get("outcomes") or [] if isinstance(o, dict) and o.get("id") and o.get("text")]
    return fixed or outcomes


def revise_lessons(course: dict, lessons: list, issues: list) -> list:
    slim = [{"unit": l.get("unit"), "title": l.get("title"), "sections": l.get("sections")} for l in lessons]
    user = f"""Kurs: {course['topic']} (ciljna grupa: {course.get('target_group', '')})

LEKCIJE (JSON):
{to_text(slim)}

PRIMEDBE RECENZENTA:
{_issues_text(issues)}

Ispravi lekcije tako da resis SVE primedbe (netacne cinjenice, preteske pojmove, sadrzaj van obuhvata, nelogicnosti).
Zadrzi iste delove (polje "type" i redosled delova), iste naslove i isti primer iz studije slucaja - menjaj samo
recenice na koje se primedbe odnose.
Pisi na jeziku: {course['language']}.
Vrati JSON: {{"lessons": [{{"unit": 1, "title": "...", "sections": [{{"type": "uvod", "title": "...", "content": "..."}}]}}]}}"""
    result = ask_json(SYSTEM, user, {"lessons": slim})
    fixed = [l for l in result.get("lessons") or [] if isinstance(l, dict) and l.get("sections")]
    return fixed or lessons
