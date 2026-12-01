"""
Agent za ocenjivanje odgovora.                   *** KLJUCNI AGENT (LLM) ***

Ulaz:  pitanja sa ocekivanim odgovorima + odgovori svih ucenika na testu
Ulaz dolazi od AKTIVNOSTI 'test_taking' (ucenici rade test), ne od posebnih agenata.
Izlaz: {"grades": {"student_1": {"score": 0-100, "comment": "...", "points": [...]}},
        "average": 0-100, "graded_by": {"T1": "kod", "T2": "llm"}}

OCENJIVANJE ZAVISI OD TIPA PITANJA (sugestija profesora):
    visestruki_izbor - KOD uporedi izabrano slovo sa tacnim: 2 ili 0 poena (bez LLM-a, uvek isto)
    otvoreno, kod    - LLM boduje 0 / 1 / 2 prema ocekivanom odgovoru
    Ako test ima samo pitanja sa ponudjenim odgovorima, model se uopste ne poziva.

Da bi LLM ocenjivanje bilo objektivno:
  1. ucenici su ANONIMNI za ocenjivaca (S1, S2, S3) - ne zna ko je slabiji a ko bolji,
  2. svako pitanje se boduje 0 / 1 / 2 poena prema ocekivanom odgovoru,
  3. konacnu ocenu (0-100) racuna KOD, a ne model.

Napomena: ovaj agent moze da radi i kao EKSTERNI (external_agent/server.py),
samo promenis  type: local -> type: remote_http  u config/agents.yaml.
"""
import re

from agents import graph_context
from engine.llm import ask_json, to_text

SYSTEM = (
    "Ti si strog i objektivan ispitivac. Boduj svaki odgovor ISKLJUCIVO u odnosu na ocekivani odgovor:\n"
    "  2 poena = tacan i potpun odgovor (sve kljucne stavke iz ocekivanog odgovora)\n"
    "  1 poen  = delimicno tacan ili nepotpun odgovor\n"
    "  0 poena = netacan, nejasan, 'ne znam' ili bez odgovora\n"
    "Za pitanja tipa 'kod': boduj da li kod radi ono sto se trazi (ne mora biti identican ocekivanom).\n"
    "Ne nagradjuj opsirnost, samouverenost ni dodatne informacije - samo tacnost i potpunost."
)

MAX_POINTS = 2
MC = "visestruki_izbor"


def chosen_letter(answer, options: list) -> str | None:
    """Koje slovo je ucenik izabrao: 'B', 'B)', 'Odgovor je B.' ili ceo tekst ponudjenog odgovora."""
    text = str(answer or "").strip()
    letters = [str(o)[0].upper() for o in options if str(o)]
    m = re.match(r"^\(?([A-Fa-f])\)?(?:[).:\s]|$)", text)
    if m and m.group(1).upper() in letters:
        return m.group(1).upper()
    found = [x for x in re.findall(r"(?<![A-Za-z])([A-F])(?![A-Za-z])", text) if x in letters]
    if len(set(found)) == 1:
        return found[0]
    for o in options:                      # napisao je tekst odgovora umesto slova
        body = re.sub(r"^[A-F][).:]\s*", "", str(o)).strip().lower()
        if body and body in text.lower():
            return str(o)[0].upper()
    return None


def grade_choice(q: dict, answer) -> dict:
    letter = chosen_letter(answer, q.get("options") or [])
    ok = letter is not None and letter == str(q.get("correct", "")).upper()
    reason = (f"izabrao {letter}, tacno je {q.get('correct')}" if letter
              else f"nije izabrao nijedan ponudjeni odgovor (tacno je {q.get('correct')})")
    return {"question_id": q["id"], "points": MAX_POINTS if ok else 0, "reason": reason + " [proverio kod]"}


def run(data: dict) -> dict:
    course = data["course"]
    kg = data.get("kg")
    generated = (data["inputs"].get("test_generator") or {}).get("questions", [])
    if kg:   # pitanja, ocekivani odgovori i odgovori ucenika - sve iz grafa
        questions, students = graph_context.questions(kg), graph_context.test_answers(kg)
    else:
        questions = generated
        # izlaz aktivnosti 'test_taking': {"participants": {id ucenika: {"answers": [...]}}}
        taking = data["inputs"].get("test_taking") or {}
        students = {sid: (out or {}).get("answers", []) for sid, out in (taking.get("participants") or {}).items()}
    # tip pitanja i ponudjeni odgovori (ako graf nema podatak, uzima se od test_generator-a)
    extra = {q.get("id"): q for q in generated}
    questions = [{**{k: v for k, v in extra.get(q["id"], {}).items() if k in ("type", "options", "correct")}, **q}
                 if not q.get("options") else q for q in questions]
    qmap = {q["id"]: q for q in questions}
    is_choice = {qid for qid, q in qmap.items() if q.get("type") == MC and q.get("options") and q.get("correct")}

    # 1) PITANJA SA PONUDJENIM ODGOVORIMA - proverava kod
    points = {sid: {} for sid in students}
    for sid, answers in students.items():
        for a in answers:
            qid = a.get("question_id")
            if qid in is_choice:
                points[sid][qid] = grade_choice(qmap[qid], a.get("answer"))

    # 2) OTVORENA PITANJA I KOD - ocenjuje LLM (anonimno)
    open_q = [q for q in questions if q["id"] not in is_choice]
    comments, source = {}, "kod"
    if open_q:
        anon = {f"S{i + 1}": sid for i, sid in enumerate(sorted(students))}
        open_ids = {q["id"] for q in open_q}
        anon_answers = {aid: [a for a in students[sid] if a.get("question_id") in open_ids] for aid, sid in anon.items()}
        q_for_llm = [{k: q.get(k) for k in ("id", "type", "text", "expected_answer")} for q in open_q]
        user = f"""Kurs: {course['topic']}
Pitanja (otvorena i kod) i ocekivani odgovori:
{to_text(q_for_llm)}

Odgovori ucenika (S1, S2, ... su anonimne oznake):
{to_text(anon_answers)}

Za SVAKOG ucenika i SVAKO od ovih pitanja dodeli 0, 1 ili 2 poena i kratko obrazlozenje.
Dodaj i jednu recenicu opsteg komentara po uceniku. Pisi na jeziku: {course['language']}.
Vrati JSON:
{{"grades": {{"S1": {{"points": [{{"question_id": "{open_q[0]['id']}", "points": 0, "reason": "..."}}], "comment": "..."}}}}}}"""

        fallback = {"grades": {
            aid: {"points": [{"question_id": a.get("question_id"), "points": mock_points(a.get("answer", "")),
                              "reason": "(mock ocena po oznaci u odgovoru)"} for a in anon_answers[aid]],
                  "comment": "(hello world)"}
            for aid in anon
        }}
        result = ask_json(SYSTEM, user, fallback)
        source = result.get("_source")
        for aid, g in (result.get("grades") or {}).items():
            sid = anon.get(aid, aid)
            if sid not in points or not isinstance(g, dict):
                continue
            comments[sid] = g.get("comment", "")
            for p in g.get("points", []):
                if isinstance(p, dict) and p.get("question_id") in open_ids:
                    points[sid][p["question_id"]] = {**p, "reason": f"{p.get('reason', '')} [ocenio LLM]"}

    # 3) konacna ocena 0-100 - racuna KOD
    grades = {}
    max_total = MAX_POINTS * max(len(questions), 1)
    for sid in students:
        pts = [points[sid][q["id"]] for q in questions if q["id"] in points[sid]]
        total = sum(min(MAX_POINTS, max(0, int(p.get("points", 0)))) for p in pts)
        choice_ok = sum(1 for p in pts if p["question_id"] in is_choice and p["points"] == MAX_POINTS)
        grades[sid] = {"score": round(100 * total / max_total, 1),
                       "comment": comments.get(sid) or (f"ponudjeni odgovori: {choice_ok}/{len(is_choice)} tacno"
                                                         if is_choice else ""),
                       "points": pts}

    scores = [g["score"] for g in grades.values()]
    return {
        "grades": grades,
        "average": round(sum(scores) / len(scores), 1) if scores else None,
        "graded_by": {q["id"]: ("kod" if q["id"] in is_choice else "llm") for q in questions},
        "_source": source,
    }


def mock_points(answer: str) -> int:
    """Mock rezim: mock ucenik oznaci odgovor sa (tacno)/(delimicno)/(netacno) - vidi simple_student.py."""
    a = str(answer).lower()
    return 2 if a.startswith("(tacno)") else 1 if a.startswith("(delimicno)") else 0


def write_graph(result: dict, g):
    """GRAF: dopunjuje odgovore ucenika poenima:  :Odgovor_student_1_T1 :poeni 1 ; :obrazlozenje "..." ."""
    for sid, grade in result.get("grades", {}).items():
        for p in grade.get("points", []):
            if not isinstance(p, dict):
                continue
            o = g.ref(f"Odgovor_{sid}_{p.get('question_id')}")
            g.value(o, "poeni", min(2, max(0, int(p.get("points", 0)))))
            g.value(o, "obrazlozenje", p.get("reason"))
