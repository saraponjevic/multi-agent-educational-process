"""
POREDJENJE POKRETANJA - uporedna tabela za 2 ili vise pokretanja (npr. tri studije slucaja).

    python compare_runs.py output/run_A.json output/run_B.json output/run_C.json

Pravi output/poredjenje_<vreme>.md: jedna kolona po pokretanju, redovi grupisani po fazama:
    Ulaz       - sta je zadao korisnik, a sta je predlozio sistem
    Faza 1     - granularnost kurikuluma: kompetencije, ishodi (po Blumu), preduslovi, jedinice, teme
    Faza 2     - granularnost materijala: lekcije (reci, delovi), zadaci (vrste, tezine), provere
    Obuhvat    - da li se pojmovi iz "ne ulazi" ipak pojavljuju u materijalima (HEURISTIKA - proveri rucno)
    Faza 3     - cas: koliko delova je ucenik usvojio i koliko je usvojio BEZ PREDUSLOVA
                 (znak da model ucenika usvaja nasumicno, a ne po strukturi znanja)
    Faza 4     - test: proseci po nivou ucenika i da li je redosled pocetnik < prosecni < napredni
    Proces     - model, dorade, greske, pozivi modela
Bez LLM-a - samo cita sacuvane rezultate, pa se moze pokrenuti koliko god puta.
Ovo su BROJKE za evaluaciju; ocenu kvaliteta (tacnost, primerenost uzrastu...) daje covek.
Pre poredjenja proveri da su pokretanja kompletna i uporediva:  python check_runs.py A.json B.json C.json
"""
import json
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

LEVEL_ORDER = ("beginner", "intermediate", "advanced")
_SR = str.maketrans("čćšžđČĆŠŽĐ", "ccszdCCSZD")
STOP = {"i", "u", "na", "za", "od", "do", "sa", "se", "je", "ili", "kao", "koji", "koja", "koje", "nije", "bez"}


def words(text) -> int:
    return len(str(text or "").split())


def norm(text) -> str:
    return str(text or "").translate(_SR).lower()


def count(items, key) -> str:
    out = {}
    for x in items:
        k = (x.get(key) if isinstance(x, dict) else None) or "?"
        out[k] = out.get(k, 0) + 1
    return ", ".join(f"{k}: {v}" for k, v in sorted(out.items())) or "-"


def longest_chain(outcomes: list) -> int:
    """Najduzi lanac preduslova medju ishodima (1 = nema preduslova)."""
    req = {o["id"]: o.get("prerequisites") or [] for o in outcomes if isinstance(o, dict) and o.get("id")}
    memo = {}

    def depth(oid, seen=()):
        if oid in memo:
            return memo[oid]
        if oid in seen:
            return 0
        memo[oid] = 1 + max((depth(p, seen + (oid,)) for p in req.get(oid, []) if p in req), default=0)
        return memo[oid]
    return max((depth(o) for o in req), default=0)


def scope_leaks(course: dict, texts: dict) -> str:
    """
    HEURISTIKA: za svaku stavku iz "ne ulazi" trazi njene kljucne reci (koren od 5 slova) u tekstu
    lekcija, zadataka i testa. Pogodak ne mora biti greska (rec moze biti pomenuta u drugom smislu) -
    zato se rezultat proverava rucno.
    """
    scope = course.get("scope") or {}
    exclude = scope.get("exclude") or []
    if not exclude:
        return "- (nije zadato)"
    stems_of = lambda text: {w[:5] for w in re.findall(r"[a-z]+", norm(text))   # noqa: E731
                             if len(w) >= 5 and w not in STOP}
    # reci koje su deo SAME TEME ili onoga sto ULAZI (npr. "hemijsk-" u kursu o hemijskim reakcijama)
    # nisu znak izlaska van obuhvata - ne broje se
    allowed = stems_of(" ".join([course.get("topic", ""), course.get("domain") or "", *(scope.get("include") or [])]))
    allowed |= {"zadat", "zadac", "ucenik", "ucenic"}          # opste reci iz svakog materijala
    out = []
    for item in exclude:
        stems = sorted(stems_of(item) - allowed)
        per_stem = []
        for s in stems:
            hits = {name: len(re.findall(r"\b" + s, norm(t))) for name, t in texts.items()}
            if any(hits.values()):
                per_stem.append(f"{s}- (" + ", ".join(f"{k} {v}" for k, v in hits.items() if v) + ")")
        out.append(f"\"{item}\": {'; '.join(per_stem) or 'nema pogodaka'}")
    return " ‖ ".join(out)


def learned_without_prereq(student: dict, outcomes: list) -> tuple[int, int]:
    """
    (usvojenih delova casa, od toga usvojenih BEZ PREDUSLOVA): deo casa je za ishod X, a ucenik nije
    usvojio nijedan deo za neki preduslov ishoda X (niti ga zna od ranije).
    """
    req = {o["id"]: o.get("prerequisites") or [] for o in outcomes if isinstance(o, dict) and o.get("id")}
    known = [k for k in student.get("known") or [] if isinstance(k, dict)]
    from_class = [k for k in known if k.get("source", "cas") == "cas"]
    covered = {o for k in known for o in k.get("outcomes") or []} | set(student.get("prior_outcomes") or [])
    bad = sum(1 for k in from_class
              if any(p not in covered for o in k.get("outcomes") or [] for p in req.get(o, [])))
    return len(from_class), bad


def learned_after_missed(student: dict, segments: list) -> int:
    """
    Koliko delova casa je ucenik usvojio iako je PROPUSTIO RANIJI deo za isti ishod
    (npr. usvojio "Korak 3", a propustio "Korak 1"). Mera unutar jednog ishoda - dopuna merama po ishodima.
    """
    order = {s.get("id"): i for i, s in enumerate(segments) if isinstance(s, dict)}
    missed = [m for m in student.get("missed") or [] if isinstance(m, dict) and m.get("id") in order]
    count = 0
    for k in student.get("known") or []:
        if not isinstance(k, dict) or k.get("source", "cas") != "cas" or k.get("id") not in order:
            continue
        outs = set(k.get("outcomes") or [])
        if any(order[m["id"]] < order[k["id"]] and outs & set(m.get("outcomes") or []) for m in missed):
            count += 1
    return count


GRAPH_CLASSES = ("Kompetencija", "NastavniIshod", "NastavnaJedinica", "Tema", "Lekcija", "Zadatak", "DeoCasa",
                 "Pitanje", "Ucenik", "Odgovor", "ProcenaZnanja", "Pojam")


def graph_summary(path: Path, log: dict) -> dict:
    """
    GRAF ZNANJA pokretanja: cita output/graf_<vreme>.ttl (sacuvan uz run_<vreme>.json) i nad njim pokrece
    TRENUTNA pravila iz knowledge/pravila - pa se i stara pokretanja proveravaju novim pravilima.
    Odbijeni upisi (agent je prekrsio ontologiju) citaju se iz loga pokretanja.
    """
    ttl = path.parent / f"graf_{path.stem.removeprefix('run_')}.ttl"
    rejected = {}
    for entry in log.values():
        report = entry.get("graph") or {}
        if report.get("odbijeno"):
            rejected[entry.get("agent")] = rejected.get(entry.get("agent"), 0) + len(report["odbijeno"])
    out = {"Odbijeni upisi u graf (po agentu)": ", ".join(f"{a}: {n}" for a, n in sorted(rejected.items())) or "0"}
    if not ttl.exists():                 # isti redovi kao inace, da tabela ostane poravnata
        return {**out, **{k: f"- (nema {ttl.name})" for k in (
            "Cvorovi po klasi", "Trojki ukupno (sa ontologijom)",
            "Prekrsena pravila (dorada)", "Prekrsena pravila (informativna)")}}
    from rdflib import Graph
    from engine.knowledge_graph import KnowledgeGraph, PREFIXES
    g = Graph()
    g.parse(ttl, format="turtle")
    counts = {r[0].split("#")[-1]: int(r[1]) for r in g.query(PREFIXES + """
        SELECT ?c (COUNT(DISTINCT ?x) AS ?n) WHERE { ?x a ?c . FILTER(STRSTARTS(STR(?c), STR(:))) } GROUP BY ?c""")}
    out["Cvorovi po klasi"] = ", ".join(f"{c}: {counts[c]}" for c in GRAPH_CLASSES if counts.get(c)) or "-"
    out["Trojki ukupno (sa ontologijom)"] = len(g)
    rules = KnowledgeGraph._load_rules(ROOT / "knowledge" / "pravila")
    broken = {}
    for name, rule in rules.items():
        n = len(list(g.query(rule["query"])))
        if n:
            broken[name] = (n, rule["vrsta"])
    out["Prekrsena pravila (dorada)"] = ", ".join(f"{k}: {n}" for k, (n, v) in sorted(broken.items())
                                                  if v != "informativno") or "0"
    out["Prekrsena pravila (informativna)"] = ", ".join(f"{k}: {n}" for k, (n, v) in sorted(broken.items())
                                                       if v == "informativno") or "0"
    return out


def knowledge_space_rows(r: dict, d: dict, level_of: dict) -> dict:
    """
    PROSTOR ZNANJA (iz preduslova medju ishodima - radi i za stara pokretanja) i BLIM (samo za ucenika
    zasnovanog na prostoru znanja): stanja znanja ucenika posle casa i tabela odgovora (1 tacno, 0 netacno).
    """
    from agents import knowledge_space as ks
    from agents.knowledge_model import build_structure
    outcomes = [o for o in (r.get("learning_outcomes") or {}).get("outcomes", []) if isinstance(o, dict) and o.get("id")]
    structure = build_structure([{"id": o["id"], "unit": 1} for o in outcomes],
                                requires={o["id"]: list(o.get("prerequisites") or []) for o in outcomes})
    desc = ks.describe(structure)
    segments = (r.get("teacher") or {}).get("segments", [])
    order = ks.check_order(structure, segments)
    tt = ((r.get("test_taking") or {}).get("participants") or {})
    blim = {sid: out.get("blim") for sid, out in tt.items() if isinstance(out, dict) and out.get("blim")}
    states, table = [], []
    for sid in sorted(blim):
        b = blim[sid]
        states.append(f"{sid} ({level_of.get(sid, '?')}): {{{', '.join(b.get('knowledge_state') or [])}}}")
        resp = b.get("responses") or {}
        table.append(f"{sid}: " + " ".join(f"{q}={v}" for q, v in sorted(resp.items(), key=lambda x: (len(x[0]), x[0]))))
    return {
        "Prostor znanja (ishodi / moguca stanja / bez preduslova bi bilo)":
            f"{desc['items']} / {desc['states']}{'+' if desc['states_truncated'] else ''} / {desc['max_states']}",
        "Cas predaje ishod pre njegovog preduslova": "; ".join(p["msg"] for p in order) or "ne",
        "Stanje znanja posle casa (BLIM)": "; ".join(states) or "- (stari model ucenika)",
        "Tabela odgovora po BLIM-u (1 tacno, 0 netacno)": " ‖ ".join(table) or "- (stari model ucenika)",
    }


def summarize(path: Path) -> dict:
    d = json.loads(path.read_text(encoding="utf-8"))
    r, c = d.get("results", {}), d.get("course", {})
    outcomes = (r.get("learning_outcomes") or {}).get("outcomes", [])
    units = (r.get("curriculum_structure") or {}).get("units", [])
    lessons = (r.get("lesson_generator") or {}).get("lessons", [])
    exercises = (r.get("exercise_generator") or {}).get("exercises", [])
    questions = (r.get("test_generator") or {}).get("questions", [])
    grades = (r.get("answer_grader") or {}).get("grades", {})
    students = (r.get("student_generator") or {}).get("students", [])
    competencies = (r.get("competency_identification") or {}).get("competencies", [])
    level_of = {s["id"]: s.get("level") for s in students} or {sid: sid.replace("student_", "") for sid in grades}
    proposed = set(c.get("proposed_by_system") or [])
    mark = lambda f: " *(predlog sistema)*" if f in proposed else ""   # noqa: E731

    # --- test po nivou ucenika ---
    by_level = {}
    for sid, g in grades.items():
        by_level.setdefault(level_of.get(sid, "?"), []).append(g.get("score") or 0)
    avg = {lv: round(sum(v) / len(v), 1) for lv, v in by_level.items()}
    ordered = [avg[lv] for lv in LEVEL_ORDER if lv in avg]
    order_ok = "-" if len(ordered) < 2 else ("DA" if ordered == sorted(ordered) else "NE")

    # --- cas: usvojeno i usvojeno bez preduslova ---
    segments = (r.get("teacher") or {}).get("segments", [])
    total_segments = len(segments)
    class_rows, bad_total, learned_total, skipped_total = [], 0, 0, 0
    for sid, st in sorted((d.get("students") or {}).items()):
        learned, bad = learned_without_prereq(st, outcomes)
        learned_total, bad_total = learned_total + learned, bad_total + bad
        skipped_total += learned_after_missed(st, segments)
        class_rows.append(f"{sid} ({level_of.get(sid, '?')}): {learned}/{total_segments}"
                          + (f", bez preduslova {bad}" if bad else ""))

    achieved = (r.get("objective_achievement") or {}).get("achieved") or {}
    lesson_text = " ".join(str(l.get("text", "")) for l in lessons)
    exercise_text = " ".join(f"{e.get('text', '')} {e.get('solution', '')}" for e in exercises)
    test_text = " ".join(f"{q.get('text', '')} {q.get('expected_answer', '')} {' '.join(q.get('options') or [])}"
                         for q in questions)
    errors = [v for v in d.get("log", {}).values() if v.get("status") == "error"]
    qc = r.get("material_quality_check") or {}
    llm = d.get("llm") or {}
    scope = c.get("scope") or {}

    return {
        "# Ulaz": None,
        "Tema": c.get("topic"),
        "Zadao korisnik": ", ".join(c.get("user_given") or []) or "samo tema / stari zapis",
        "Oblast": f"{c.get('domain') or '-'}{mark('domain')}",
        "Ciljna grupa": f"{c.get('target_group') or '-'}{mark('target_group')}",
        "Broj casova": c.get("num_units"),
        "Obavezno ulazi": "; ".join(scope.get("include") or []) or "-",
        "Ne ulazi": "; ".join(scope.get("exclude") or []) or "-",
        "Koristi kod": c.get("uses_code", "-"),
        "Studija slucaja": f"{c.get('case_study') or '-'}{mark('case_study')}",

        "# Faza 1 - kurikulum": None,
        "Kompetencije (broj)": len(competencies),
        "Kompetencije": "; ".join(f"{x.get('id')}: {x.get('text')}" if isinstance(x, dict) else str(x)
                                  for x in competencies) or "-",
        "Ishodi (broj)": len(outcomes),
        "Ishodi po Blumu": count(outcomes, "level"),
        "Veza preduslova medju ishodima": sum(len(o.get("prerequisites") or []) for o in outcomes),
        "Najduzi lanac preduslova": longest_chain(outcomes),
        "Nastavne jedinice / teme": f"{len(units)} / {sum(len(u.get('topics') or []) for u in units)}",
        "Prekrsena pravila (validacija)": len((r.get("curriculum_validation") or {}).get("violations") or []),

        "# Faza 2 - materijali": None,
        "Lekcije (broj / reci)": f"{len(lessons)} / {sum(words(l.get('text')) for l in lessons)}",
        "Delovi lekcija": count([s for l in lessons for s in l.get("sections", []) if isinstance(s, dict)], "type"),
        "Zadaci (broj)": len(exercises),
        "Zadaci po vrsti": count(exercises, "type"),
        "Zadaci po tezini": count(exercises, "difficulty"),
        "Resavac se ne slaze sa resenjem": len((r.get("exercise_solver") or {}).get("mismatches") or []),
        "Primedbe provere kvaliteta": len(qc.get("issues") or []),
        "Ispravke pre predaje (napisi -> oceni -> ispravi)": "; ".join(
            f"{name}: {len((r.get(a) or {}).get('review', {}).get('issues', []))} primedbi"
            + (", ispravljeno" if (r.get(a) or {}).get("review", {}).get("revised") else "")
            for a, name in (("needs_analysis", "studija slucaja"), ("learning_outcomes", "ishodi"),
                            ("lesson_generator", "lekcija")) if (r.get(a) or {}).get("review") is not None)
            or "- (nije postojalo)",
        "Evaluator kurikuluma - preostalo (konacna verzija)": (
            "; ".join(f"[{i['area']}/{i['type']}] {i['problem']}" for i in (r.get('curriculum_evaluator') or {}).get('issues', []))
            or "nema problema") if r.get("curriculum_evaluator") else "- (nije postojao)",
        "Evaluator lekcije (izvor / problemi)": (
            f"{(r.get('lesson_evaluator') or {}).get('source')}: "
            + ("; ".join(f"[{i['type']}] {i['problem']}" for i in (r.get('lesson_evaluator') or {}).get('issues', []))
               or "nema problema")) if r.get("lesson_evaluator") else "- (nije postojao)",

        "# Obuhvat (heuristika - proveri rucno)": None,
        "Pojmovi iz \"ne ulazi\" u materijalima": scope_leaks(
            c, {"lekcije": lesson_text, "zadaci": exercise_text, "test": test_text}),

        "# Faza 3 - cas": None,
        "Model ucenika": d.get("student_model") or "SimpleStudent (stari zapis)",
        "Delova casa": total_segments,
        "Usvojeno na casu po uceniku": "; ".join(class_rows) or "-",
        "Usvojeno BEZ preduslova (ukupno)": f"{bad_total} od {learned_total}" if learned_total else "-",
        "Usvojeno, a propusten RANIJI deo istog ishoda": f"{skipped_total} od {learned_total}" if learned_total else "-",

        "# Faza 4 - test i evaluacija": None,
        "Pitanja po tipu": count(questions, "type") if questions else "-",
        "Prosek na testu": (r.get("answer_grader") or {}).get("average"),
        "Prosek po nivou": ", ".join(f"{lv}: {avg[lv]}" for lv in [*LEVEL_ORDER, *sorted(set(avg) - set(LEVEL_ORDER))]
                                     if lv in avg) or "-",
        "Redosled pocetnik < prosecni < napredni": order_ok,
        **knowledge_space_rows(r, d, level_of),
        "Ostvareni ishodi": f"{sum(1 for v in achieved.values() if v)} od {len(achieved)}" if achieved else "-",
        "Ocena kvaliteta (evaluator)": (r.get("quality_evaluator") or {}).get("score"),

        "# Graf znanja (pravila iz knowledge/pravila, i za stara pokretanja)": None,
        **graph_summary(path, d.get("log") or {}),
        "Obuhvat - agent za proveru (van obuhvata / neobradjeni obavezni)":
            f"{(r.get('scope_check') or {}).get('outside_total')} / "
            f"{len((r.get('scope_check') or {}).get('uncovered_include') or [])}"
            if (r.get("scope_check") or {}).get("items") else "- (agent nije radio u ovom pokretanju)",

        "# Proces": None,
        "Model": llm.get("model") or (r.get("lesson_generator") or {}).get("_source", "-"),
        "Pozivi modela (novi / iz kesa)": f"{llm.get('new_llm_calls')} / {llm.get('from_cache')}"
                                          if llm.get("session") else "-",
        "Broj dorada": d.get("iteration"),
        "Greske agenata": len(errors),
    }


def cell(x) -> str:
    return str(x if x is not None else "-").replace("|", "/").replace("\n", " ")


def main():
    files = [Path(f) for f in sys.argv[1:]]
    if len(files) < 2:
        print(__doc__)
        sys.exit(1)
    runs = [summarize(f) for f in files]
    names = [f"{r['Tema']} ({f.stem.removeprefix('run_')})" for r, f in zip(runs, files)]
    lines = ["# Poredjenje pokretanja", "",
             f"Pokretanja: {', '.join(f.name for f in files)}", "",
             "Brojke za evaluaciju po fazama. Red \"Obuhvat\" je heuristika (trazi reci iz \"ne ulazi\") - proveri rucno.",
             "\"Usvojeno BEZ preduslova\" = ucenik je usvojio deo casa, a nije usvojio nijedan deo za preduslov tog ishoda.",
             "\"Propusten RANIJI deo\" = ucenik je usvojio deo casa, a propustio raniji deo za isti ishod (npr. korak 3 bez koraka 1).", "",
             "| | " + " | ".join(cell(n) for n in names) + " |",
             "|---|" + "---|" * len(runs)]
    for key in runs[0]:
        if key.startswith("# "):
            lines.append(f"| **{key[2:].upper()}** |" + " |" * len(runs))
        else:
            lines.append(f"| {key} | " + " | ".join(cell(r.get(key)) for r in runs) + " |")
    out = ROOT / "output" / f"poredjenje_{datetime.now():%Y%m%d_%H%M%S}.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nSacuvano u: {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
