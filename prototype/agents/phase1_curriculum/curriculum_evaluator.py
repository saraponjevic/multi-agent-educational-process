"""
Evaluator kurikuluma.                            *** LLM ***   (sugestija profesora - "evaluator u svakoj fazi")

Problem iz prve evaluacije: greska je cesto NASTALA u fazi 1 (npr. studija slucaja "Lepenski Vir iz kasnog paleolita",
nerealni podaci, pogresan smer preduslova medju ishodima), a onda se prenela u lekciju, zadatke i test.
Novi ucenik (prostor znanja) STROGO postuje preduslove - pa pogresan preduslov sada direktno kvari simulaciju.

Ovaj modul ima dve provere koje se koriste na dva mesta:
  1. U SAMIM AGENTIMA, pre nego sto predaju rezultat (napisi -> oceni -> ispravi, agents/revision.py):
       analiza potreba   -> evaluate_case_study  -> ispravi studiju slucaja
       agent za ishode   -> evaluate_outcomes    -> ispravi ishode i preduslove
  2. KAO POSEBAN AGENT na kraju faze 1 (run): nezavisno proveri KONACNU studiju slucaja i ishode
     i prijavi sta je ostalo - to se meri u evaluaciji.

Kao i evaluator lekcije: ako korisnik da izvod iz udzbenika (textbook_source), cinjenice se proveravaju prema njemu,
inace iz znanja modela (oznaceno u izlazu).
"""
from agents.phase2_content.lesson_evaluator import source_text
from engine.llm import ask_json, to_text

SYSTEM = (
    "Ti si strog recenzent nastavnih planova i kurikuluma za osnovnu i srednju skolu. "
    "Proveravas tudji rad i prijavljujes samo STVARNE probleme, jasno i konkretno."
)
CASE_TYPES = ("cinjenica", "realnost", "uzrast", "obuhvat")
OUTCOME_TYPES = ("preduslov", "merljivost", "nivo", "ponavljanje", "obuhvat", "uzrast")


def _facts(course: dict) -> tuple[str, str]:
    name, text = source_text(course)
    if text:
        return "udzbenik", (f"IZVOD IZ UDZBENIKA ({name}) - cinjenice proveravaj PREMA OVOM TEKSTU:\n\"\"\"\n{text}\n\"\"\"")
    return "znanje modela", "Nemas udzbenik - cinjenice proveravaj strogo iz svog znanja."


def _scope(course: dict) -> str:
    scope = course.get("scope") or {}
    return (f"Obuhvat - ulazi: {'; '.join(scope.get('include') or []) or '-'}\n"
            f"Obuhvat - NE ulazi: {'; '.join(scope.get('exclude') or []) or '-'}")


def _clean(items, allowed: tuple, extra: tuple = ()) -> list:
    out = []
    for it in items if isinstance(items, list) else []:
        if not isinstance(it, dict) or not str(it.get("problem") or "").strip():
            continue
        kind = str(it.get("type") or "").lower().replace("č", "c")
        row = {"type": kind if kind in allowed else allowed[0], "problem": str(it["problem"]),
               "suggestion": str(it.get("suggestion") or "")}
        row.update({k: it.get(k) for k in extra})
        out.append(row)
    return out


# ----------------------------------------------------------------------
#  STUDIJA SLUCAJA
# ----------------------------------------------------------------------
def evaluate_case_study(course: dict, case_study: str | None = None) -> dict:
    case_study = case_study if case_study is not None else course.get("case_study")
    if not case_study:
        return {"issues": [], "source": None}
    source, facts = _facts(course)
    user = f"""Kurs: {course['topic']}
Ciljna grupa: {course.get('target_group', '')}
{_scope(course)}

STUDIJA SLUCAJA (jedan primer koji se provlaci kroz celu lekciju, zadatke i test):
\"\"\"
{case_study}
\"\"\"

{facts}

Prijavi probleme ovih vrsta:
- "cinjenica": netacna tvrdnja (npr. pogresan period, pogresno objasnjen proces);
- "realnost": izmisljeni ili nerealni podaci (brojevi, mere, dogadjaji koji nemaju smisla);
- "uzrast": pretesko ili neprimereno za ovu ciljnu grupu;
- "obuhvat": sadrzi nesto sto NE ulazi u kurs (npr. formule, kad formule ne ulaze).
Za svaki: "quote" = doslovan citat, "problem", "suggestion". Ako je u redu, vrati prazan spisak.
Pisi na jeziku: {course['language']}.
Vrati JSON: {{"issues": [{{"type": "cinjenica", "quote": "...", "problem": "...", "suggestion": "..."}}]}}"""
    result = ask_json(SYSTEM, user, {"issues": []})
    return {"issues": _clean(result.get("issues"), CASE_TYPES, ("quote",)), "source": source}


# ----------------------------------------------------------------------
#  ISHODI I PREDUSLOVI
# ----------------------------------------------------------------------
def evaluate_outcomes(course: dict, outcomes: list) -> dict:
    outcomes = [o for o in outcomes or [] if isinstance(o, dict) and o.get("id")]
    if not outcomes:
        return {"issues": [], "source": None}
    source, facts = _facts(course)
    rows = [{k: o.get(k) for k in ("id", "text", "level", "prerequisites")} for o in outcomes]
    user = f"""Kurs: {course['topic']}
Ciljna grupa: {course.get('target_group', '')}
{_scope(course)}

NASTAVNI ISHODI (sa nivoom po Blumu i preduslovima - "prerequisites" = ishodi koji se MORAJU savladati pre ovog):
{to_text(rows)}

{facts}

Proveri ishode i prijavi probleme ovih vrsta:
- "preduslov": preduslov je u pogresnom smeru (osnovno zavisi od slozenijeg), nepotreban, ili nedostaje ocigledan;
  npr. "uporedi A i B" ne moze biti preduslov za "opisi A" - treba obrnuto;
- "merljivost": ishod je aktivnost (npr. "u grupi diskutuje"), a ne nesto sto se moze proveriti zadatkom ili pitanjem;
- "nivo": nivo po Blumu ne odgovara onome sto ishod trazi (npr. jednostavan zapis oznacen kao "sinteza");
- "ponavljanje": dva ishoda traze prakticno isto;
- "obuhvat": ishod izlazi van onoga sto ulazi u kurs;
- "uzrast": ishod je pretezak ili neprimeren za ciljnu grupu.
Za svaki problem: "outcome" = oznaka ishoda (npr. "O2"), "problem", "suggestion" (konkretno kako ispraviti,
npr. "O1 treba da zavisi od O2 i O3, a O2 ne treba da zavisi od O1"). Ako je sve u redu, vrati prazan spisak.
Pisi na jeziku: {course['language']}.
Vrati JSON: {{"issues": [{{"outcome": "O2", "type": "preduslov", "problem": "...", "suggestion": "..."}}]}}"""
    result = ask_json(SYSTEM, user, {"issues": []})
    return {"issues": _clean(result.get("issues"), OUTCOME_TYPES, ("outcome",)), "source": source}


# ----------------------------------------------------------------------
#  KAO AGENT: nezavisna provera KONACNE studije slucaja i ishoda (na kraju faze 1)
# ----------------------------------------------------------------------
def run(data: dict) -> dict:
    course = data["course"]
    outcomes = (data["inputs"].get("learning_outcomes") or {}).get("outcomes", [])
    case = evaluate_case_study(course)
    outs = evaluate_outcomes(course, outcomes)
    issues = ([{**i, "area": "studija slucaja"} for i in case["issues"]]
              + [{**i, "area": "ishodi"} for i in outs["issues"]])
    counts = {}
    for i in issues:
        counts[i["type"]] = counts.get(i["type"], 0) + 1
    return {
        "source": outs["source"] or case["source"],
        "verdict": "ima problema" if issues else "u redu",
        "issues": issues,
        "counts": counts,
        "message": "Evaluator kurikuluma: " + (", ".join(f"{t} {n}" for t, n in counts.items()) or "nema problema"),
    }
