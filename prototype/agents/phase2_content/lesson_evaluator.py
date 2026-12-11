"""
Evaluator lekcije.                               *** LLM ***   (sugestija profesora - prvi "evaluator u fazi")

Problem iz prve evaluacije: greske u lekciji (netacne cinjenice, pojmovi preteski za uzrast, sadrzaj van obuhvata)
prenosile su se dalje u zadatke i test, a nijedan agent nije proveravao da li je sadrzaj TACAN.
Ovaj agent dobije gotovu lekciju i oceni je - NE menja je (samo meri, pa ostali agenti rade isto).

Ulaz:  lekcije (lesson_generator), nastavni ishodi, obuhvat kursa (ulazi / ne ulazi), ciljna grupa,
       opciono: IZVOD IZ UDZBENIKA (polje ulaza "textbook_source": tekst ili putanja do .txt/.md fajla)
Izlaz: {"source": "udzbenik" | "znanje modela",
        "verdict": "u redu" | "ima problema",
        "issues": [{"unit": 1, "type": "cinjenica|uzrast|obuhvat|logika",
                    "quote": "doslovan citat iz lekcije", "problem": "...", "suggestion": "..."}],
        "counts": {"cinjenica": 1, ...}}

DVA REZIMA (tako je napravljen da se moze prosiriti, kako je profesor predlozio):
  1. "udzbenik"      - korisnik je dao izvod iz udzbenika -> cinjenice se proveravaju PREMA NJEMU
                       (npr. udzbenik kaze da je Lepenski Vir mezolitsko naselje -> lekcija koja kaze "paleolit" je netacna).
  2. "znanje modela" - izvoda nema -> model kao strogi recenzent proverava iz svog znanja;
                       to je slabije (isti model je mozda napravio gresku), pa je u izlazu jasno oznaceno.
Kasnije: izvor moze biti pretraga po elektronskim udzbenicima (RAG) - menja se samo funkcija source_text().
"""
from agents.phase1_curriculum.existing_curricula_analysis import load_source
from engine.llm import ask_json, to_text

SYSTEM = (
    "Ti si strog recenzent udzbenika za osnovnu i srednju skolu. Proveravas lekciju koju je napisao neko drugi: "
    "da li su cinjenice tacne, da li je primerena uzrastu, da li postuje zadati obuhvat i da li je logicna. "
    "Prijavljujes samo STVARNE probleme, uvek sa doslovnim citatom iz lekcije."
)
TYPES = ("cinjenica", "uzrast", "obuhvat", "logika")
MAX_SOURCE_CHARS = 4000
MAX_LESSON_CHARS = 5000


def source_text(course: dict) -> tuple[str, str]:
    """(naziv izvora, tekst) - izvod iz udzbenika. Ovde se kasnije moze dodati pretraga po udzbenicima (RAG)."""
    name, text = load_source(course.get("textbook_source"))
    if len(text) > MAX_SOURCE_CHARS:
        text = text[:MAX_SOURCE_CHARS] + "\n[... skraceno ...]"
    return name, text


def lesson_text(lesson: dict) -> str:
    parts = [f"[{s.get('type')}] {s.get('title', '')}\n{s.get('content', '')}"
             for s in lesson.get("sections") or [] if isinstance(s, dict)]
    text = "\n\n".join(parts) or str(lesson.get("text", ""))
    return text if len(text) <= MAX_LESSON_CHARS else text[:MAX_LESSON_CHARS] + "\n[... skraceno ...]"


def run(data: dict) -> dict:
    course = data["course"]
    lessons = (data["inputs"].get("lesson_generator") or {}).get("lessons", [])
    outcomes = (data["inputs"].get("learning_outcomes") or {}).get("outcomes", [])
    scope = course.get("scope") or {}
    source_name, source = source_text(course)

    if source:
        facts = f"""IZVOD IZ UDZBENIKA ({source_name}) - cinjenice proveravaj PREMA OVOM TEKSTU:
\"\"\"
{source}
\"\"\"
Cinjenica u lekciji koja se ne slaze sa udzbenikom je greska tipa "cinjenica"."""
    else:
        facts = """Nemas udzbenik. Cinjenice proveravaj iz svog znanja, strogo: svaku tvrdnju za koju znas da je netacna
ili sumnjiva prijavi kao "cinjenica" (npr. pogresan period, pogresno objasnjen proces)."""

    user = f"""Kurs: {course['topic']}
Ciljna grupa: {course.get('target_group', '')}
Obuhvat - ulazi: {'; '.join(scope.get('include') or []) or '-'}
Obuhvat - NE ulazi: {'; '.join(scope.get('exclude') or []) or '-'}
Nastavni ishodi:
{to_text([o.get('text') for o in outcomes if isinstance(o, dict)])}

{facts}

LEKCIJE:
{chr(10).join(f'=== Lekcija {l.get("unit")}: {l.get("title")} ==={chr(10)}{lesson_text(l)}' for l in lessons)}

Proveri lekcije i prijavi probleme ovih vrsta:
- "cinjenica": netacna ili sumnjiva tvrdnja;
- "uzrast": pojam, objasnjenje ili primer pretezak (ili nerealan) za ovu ciljnu grupu;
- "obuhvat": lekcija obradjuje nesto sto NE ulazi u kurs, ili ne obradjuje nesto sto ulazi;
- "logika": lekcija protivreci sama sebi ili ishodima, ili primer ne dokazuje ono sto tvrdi.
Za svaki problem: "quote" = DOSLOVAN citat iz lekcije, "problem" = sta ne valja (jedna recenica),
"suggestion" = kako ispraviti. Ne prijavljuj stil ni sitnice. Ako je lekcija u redu, vrati prazan spisak.
Pisi na jeziku: {course['language']}.
Vrati JSON:
{{"issues": [{{"unit": 1, "type": "cinjenica", "quote": "...", "problem": "...", "suggestion": "..."}}]}}"""

    result = ask_json(SYSTEM, user, {"issues": []})
    issues = []
    for it in result.get("issues") or []:
        if not isinstance(it, dict) or not str(it.get("problem") or "").strip():
            continue
        kind = str(it.get("type") or "").lower().replace("č", "c")
        issues.append({"unit": it.get("unit"), "type": kind if kind in TYPES else "logika",
                       "quote": str(it.get("quote") or ""), "problem": str(it["problem"]),
                       "suggestion": str(it.get("suggestion") or "")})
    counts = {t: sum(1 for i in issues if i["type"] == t) for t in TYPES}
    return {
        "source": "udzbenik" if source else "znanje modela",
        "source_name": source_name or None,
        "verdict": "ima problema" if issues else "u redu",
        "issues": issues,
        "counts": counts,
        "message": f"Evaluator lekcije ({'udzbenik' if source else 'znanje modela'}): "
                   + (", ".join(f"{t} {n}" for t, n in counts.items() if n) or "nema problema"),
        "_source": result.get("_source"),
    }
