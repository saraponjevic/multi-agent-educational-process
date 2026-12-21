"""
Agent za generisanje zavrsnog izvestaja.

STATUS: pravi agent (bez LLM-a) - sklapa izvestaj od rezultata drugih agenata.

Izlaz: {"summary": "...",
        "files": {"test.md": "...", "izvestaj.md": "..."}}
Fajlove iz polja "files" upisuje main.py u  output/materijali_<vreme>/.
"""


def run(data: dict) -> dict:
    inp = data["inputs"]
    course = data["course"]
    fb = inp.get("feedback_manager") or {}
    grader = inp.get("answer_grader") or {}
    quality = inp.get("quality_evaluator") or {}
    questions = (inp.get("test_generator") or {}).get("questions", [])

    summary = (f"Prolaz {data['iteration'] + 1}: ocena kvaliteta {fb.get('score')}, "
               f"prosek na testu {grader.get('average')}, potrebna dorada: {'da' if fb.get('needs_rework') else 'ne'}")
    return {
        "summary": summary,
        "files": {
            "test.md": test_md(course, questions),
            "izvestaj.md": report_md(data, inp, questions, grader, quality, fb, summary),
        },
    }


# ----------------------------------------------------------------------
def test_md(course, questions) -> str:
    lines = [f"# Test: {course.get('topic', '')}", ""]
    for i, q in enumerate(questions, 1):
        kind = {"visestruki_izbor": "ponudjeni odgovori", "kod": "kod"}.get(q.get("type"), "otvoreno")
        lines += [f"**{i}. ({q.get('id')}, ishod {q.get('outcome')}, {kind})** {q.get('text', '')}", ""]
        if q.get("options"):
            lines += [f"   - {o}" for o in q["options"]] + [""]
    lines += ["---", "", "## Kljuc (ocekivani odgovori)", ""]
    for q in questions:
        lines.append(f"- **{q.get('id')}:** {q.get('expected_answer', '')}")
    return "\n".join(lines) + "\n"


def report_md(data, inp, questions, grader, quality, fb, summary) -> str:
    course = data["course"]
    teacher = inp.get("teacher") or {}
    lines = [f"# Izvestaj o simulaciji nastave: {course.get('topic', '')}", "", summary, ""]

    # --- ulaz: oblast, materijal (rucni ili generisan) i ucenici ---
    gen = inp.get("student_generator") or {}
    scope = course.get("scope") or {}
    proposed = set(course.get("proposed_by_system") or [])
    src = lambda field: " *(predlog sistema)*" if field in proposed else ""   # noqa: E731
    lines += ["## 0. Kurs i ucenici", "",
              f"- **Zadao korisnik:** {', '.join(course.get('user_given') or []) or 'samo tema'}",
              f"- **Oblast:** {course.get('domain') or '-'}{src('domain')}",
              f"- **Ciljna grupa:** {course.get('target_group') or '-'}{src('target_group')}",
              f"- **Broj casova:** {course.get('num_units', '-')}",
              f"- **Obavezno ulazi:** {_cell('; '.join(scope.get('include') or []) or '-')}",
              f"- **Ne ulazi:** {_cell('; '.join(scope.get('exclude') or []) or '-')}",
              f"- **Materijal (studija slucaja, ogranicenja, ucenici):** "
              f"{'rucno zadat u course.yaml' if course.get('material_source') == 'manual' else 'napravili agenti Faze 1'}",
              f"- **Studija slucaja:** {_cell(course.get('case_study') or '-')}", ""]
    if gen.get("students"):
        lines += ["| Ucenik | Ime | Nivo | Verovatnoca usvajanja | Predznanje | Opis |", "|---|---|---|---|---|---|"]
        for st in gen["students"]:
            lines.append(f"| {st.get('id')} | {_cell(st.get('name'))} | {st.get('level')} | "
                         f"{st.get('learning_probability')} | {_cell(', '.join(st.get('prior_knowledge') or []))} | "
                         f"{_cell(st.get('description'))} |")
        lines.append("")

    # --- Faza 3: cas (nastavnik isporucuje delove, ucenici usvajaju ili ne) ---
    knowledge = (inp.get("knowledge_state") or {}).get("knowledge", {})
    lines += ["## 1. Cas (Faza 3)", "", "### Delovi lekcije koje je nastavnik isporucio", ""]
    for s in teacher.get("segments", []):
        who = [sid for sid, k in knowledge.items() if s.get("concept") in k.get("learned_concepts", [])]
        lines.append(f"- **{s.get('id')} [{s.get('concept')}]** {s.get('content', '')}  ")
        lines.append(f"  *usvojili:* {', '.join(who) if who else 'niko'}")
    lines += ["", "### Stanje znanja posle casa", "",
              "| Ucenik | Usvojio delova | Nivo znanja | Usvojene teme |", "|---|---|---|---|"]
    for sid, k in knowledge.items():
        lines.append(f"| {sid} | {k.get('learned')}/{k.get('heard')} | {k.get('estimate')} | "
                     f"{_cell(', '.join(k.get('mastered_topics', [])) or '-')} |")
    lines.append("")

    # --- Faza 4: test (aktivnost test_taking) ---
    grades = grader.get("grades", {})
    taking = (inp.get("test_taking") or {}).get("participants") or {}
    lines += ["## 2. Rezultati testa (Faza 4)", "",
              "| Ucenik | Ocena (0-100) | Komentar ocenjivaca |", "|---|---|---|"]
    for sid, g in grades.items():
        lines.append(f"| {sid} | {g.get('score')} | {_cell(g.get('comment'))} |")
    lines += ["", f"**Prosek:** {grader.get('average')}", ""]
    by = grader.get("graded_by") or {}
    if by:
        n_code = sum(v == "kod" for v in by.values())
        lines += [f"Ocenjivanje po tipu pitanja: {n_code} pitanja sa ponudjenim odgovorima proverio je KOD, "
                  f"{len(by) - n_code} otvorenih/kod pitanja ocenio je LLM.", ""]

    q_text = {q.get("id"): q.get("text", "") for q in questions}
    for sid, st in taking.items():
        g = grades.get(sid) or {}
        if not st:
            continue
        pts = {p.get("question_id"): p for p in g.get("points", []) if isinstance(p, dict)}
        plan = st.get("answer_plan") or {}
        self_a = st.get("self_assessment") or {}
        lines += [f"### {sid}", ""]
        if st.get("consistency") is not None:
            lines += [f"Rezim odgovaranja: {st.get('answer_mode')} - slaganje samoprocene ucenika (LLM) "
                      f"sa memorijom: {st.get('consistency')}", ""]
        for a in st.get("answers", []):
            qid = a.get("question_id")
            p = pts.get(qid, {})
            lines += [f"- **{qid}** {q_text.get(qid, '')}",
                      f"  - odgovor: {a.get('answer', '')}",
                      f"  - ocekivano iz memorije: {plan.get(qid, '?')}"
                      + (f"; ucenik se procenio: {self_a.get(qid)} (osnov: {', '.join(a.get('osnov') or []) or '-'})"
                         if qid in self_a else "")
                      + (f"; odgovarao: {(st.get('final_plan') or {}).get(qid)}" if st.get("final_plan") else ""),
                      f"  - poeni: {p.get('points', '?')}/2 - {p.get('reason', '')}"]
        lines.append("")

    lines += knowledge_md(inp)

    # --- Evaluacija i povratna sprega ---
    lines += ["## 4. Evaluacija i povratna sprega", "",
              f"- Ocena kvaliteta: {quality.get('score')}",
              f"- Potrebna dorada: {fb.get('needs_rework')}",
              f"- Vracanje na fazu: {fb.get('return_to') or '-'}",
              f"- Razlog: {fb.get('reason', '')}", ""]
    return "\n".join(lines)


def knowledge_md(inp) -> list:
    """Stanje znanja po ishodima: procena sa casa -> sa testa, savladano, spoljna ivica."""
    after = inp.get("objective_achievement") or {}
    knowledge, structure = after.get("knowledge") or {}, after.get("structure") or {}
    if not knowledge:
        return []
    nodes = structure.get("nodes", [])
    lines = ["## 3. Stanje znanja ucenika (posle testa)", "",
             "Stanje znanja = skup savladanih ishoda (procena >= 0.5). Procena: predznanje -> posle casa -> test.", "",
             "**Preduslovi medju ishodima:** " +
             (", ".join(f"{e['from']} -> {e['to']}" for e in structure.get("edges", [])) or "nema"), "",
             "| Ucenik | " + " | ".join(n["id"] for n in nodes) + " | Novo naucio | Sledece za ucenje |",
             "|---|" + "---|" * len(nodes) + "---|---|"]
    for sid, st in knowledge.items():
        cells = []
        for n in nodes:
            o = n["id"]
            p, c, t = st.get("prior", {}).get(o), st.get("class", {}).get(o), st.get("test", {}).get(o)
            mark = "**✓**" if o in st.get("mastered", []) else ("◐" if o in st.get("fringe", []) else "")
            cells.append(f"{_pct(p)} → {_pct(c)} → {_pct(t)} {mark}".strip())
        new = [o for o in st.get("mastered", []) if (st.get("prior", {}).get(o) or 0) < 0.5]
        lines.append(f"| {sid} | " + " | ".join(cells) +
                     f" | {', '.join(new) or '-'} | {', '.join(st.get('fringe', [])) or '-'} |")
    lines += ["", "✓ = savladano, ◐ = spoljna ivica (svi preduslovi savladani, sledece za ucenje)", ""]
    for sid, st in knowledge.items():
        for x in st.get("inconsistent", []):
            lines.append(f"- {sid}: {x['outcome']} savladan bez preduslova {', '.join(x['missing'])} "
                         f"(moguce pogadjanje)")
    adapt = (inp.get("adaptive_adjustment") or {}).get("suggestion")
    if adapt:
        lines += ["", "**Predlog adaptacije:** " + _cell(adapt)]
    return lines + [""]


def _pct(v) -> str:
    return "-" if v is None else f"{round(v * 100)}%"


def _cell(x) -> str:
    return str(x or "").replace("|", "/").replace("\n", " ")
