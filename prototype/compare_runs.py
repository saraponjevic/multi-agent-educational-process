"""
POREDJENJE DVA POKRETANJA  (npr. RUCNI i GENERISANI materijal - sugestija profesora)

    python main.py --material manual                      -> output/run_A.json
    python main.py --material generated                   -> output/run_B.json
    python compare_runs.py output/run_A.json output/run_B.json

Pravi output/poredjenje_<vreme>.md: tabela "A | B" za ulaz (oblast, studija slucaja, ogranicenja,
ucenici), materijal (ishodi, lekcije, zadaci, provere kvaliteta), cas i test (proseci po nivou ucenika).
Bez LLM-a - samo cita sacuvane rezultate, pa se moze pokrenuti koliko god puta.
"""
import json
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def words(text) -> int:
    return len(str(text or "").split())


def summarize(path: Path) -> dict:
    d = json.loads(path.read_text(encoding="utf-8"))
    r, c = d.get("results", {}), d.get("course", {})
    lessons = (r.get("lesson_generator") or {}).get("lessons", [])
    exercises = (r.get("exercise_generator") or {}).get("exercises", [])
    questions = (r.get("test_generator") or {}).get("questions", [])
    grades = (r.get("answer_grader") or {}).get("grades", {})
    students = (r.get("student_generator") or {}).get("students", [])
    level_of = {s["id"]: s.get("level") for s in students}
    if not level_of:                        # starija pokretanja: fiksni ucenici student_<nivo>
        level_of = {sid: sid.replace("student_", "") for sid in grades}
    by_level = {}
    for sid, g in grades.items():
        by_level.setdefault(level_of.get(sid, "?"), []).append(g.get("score") or 0)

    def count(items, key):
        out = {}
        for x in items:
            out[x.get(key) or "?"] = out.get(x.get(key) or "?", 0) + 1
        return ", ".join(f"{k}: {v}" for k, v in sorted(out.items())) or "-"

    errors = [v for v in d.get("log", {}).values() if v.get("status") == "error"]
    qc = r.get("material_quality_check") or {}
    return {
        "Fajl": path.name,
        "Tema": c.get("topic"),
        "Materijal": c.get("material_source", "manual (stari run)"),
        "LLM": (r.get("lesson_generator") or {}).get("_source", "-"),
        "Oblast": c.get("domain") or "-",
        "Ciljna grupa": c.get("target_group") or "-",
        "Koristi kod": c.get("uses_code", "-"),
        "Studija slucaja": c.get("case_study") or "-",
        "Ogranicenja": "; ".join(c.get("constraints") or []) or "-",
        "Ucenici": "; ".join(f"{s.get('name')} ({s.get('level')}, p={s.get('learning_probability')})"
                             for s in students) or ", ".join(grades) or "-",
        "Broj ishoda": len((r.get("learning_outcomes") or {}).get("outcomes", [])),
        "Ishodi": "; ".join(o.get("text", "") for o in (r.get("learning_outcomes") or {}).get("outcomes", [])),
        "Lekcije (broj / reci)": f"{len(lessons)} / {sum(words(l.get('text')) for l in lessons)}",
        "Delovi lekcija": count([s for l in lessons for s in l.get("sections", []) if isinstance(s, dict)], "type"),
        "Zadaci po vrsti": count(exercises, "type"),
        "Zadaci po tezini": count(exercises, "difficulty"),
        "Resavac se ne slaze": len((r.get("exercise_solver") or {}).get("mismatches", [])),
        "Primedbe provere kvaliteta": len(qc.get("issues", [])),
        "Delova casa": len((r.get("teacher") or {}).get("segments", [])),
        "Pitanja na testu po tipu": count(questions, "type") if questions and "type" in questions[0] else len(questions),
        "Prosek na testu": (r.get("answer_grader") or {}).get("average"),
        "Prosek po nivou": ", ".join(f"{lv}: {round(sum(v) / len(v), 1)}" for lv, v in sorted(by_level.items())) or "-",
        "Ocena kvaliteta": (r.get("quality_evaluator") or {}).get("score"),
        "Broj dorada": d.get("iteration"),
        "Greske agenata": len(errors),
    }


def cell(x) -> str:
    return str(x if x is not None else "-").replace("|", "/").replace("\n", " ")


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    a, b = summarize(Path(sys.argv[1])), summarize(Path(sys.argv[2]))
    lines = ["# Poredjenje dva pokretanja", "",
             "A i B su dva pokretanja istog sistema (npr. A = rucni materijal, B = materijal koji su napravili agenti).", "",
             "| | A | B |", "|---|---|---|"]
    lines += [f"| **{k}** | {cell(a[k])} | {cell(b.get(k))} |" for k in a]
    out = ROOT / "output" / f"poredjenje_{datetime.now():%Y%m%d_%H%M%S}.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nSacuvano u: {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
