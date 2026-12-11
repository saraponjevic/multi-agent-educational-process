"""
POKRETANJE JEDNE SIMULACIJE - zajednicko za terminal (main.py) i vizuelnu platformu (app.py).

    result = run_simulation(topic="Osnove SQL upita")

Tok:  registar -> graf znanja -> LangGraph graf -> pokretanje -> cuvanje u output/
Usput engine salje DOGADJAJE (engine/events.py) koje platforma crta uzivo.
"""
import json
from datetime import datetime
from pathlib import Path

import yaml

from engine import events, llm
from engine.knowledge_graph import KnowledgeGraph
from engine.orchestrator import build_main_graph
from engine.registry import AgentRegistry

ROOT = Path(__file__).resolve().parent.parent


# Polja course.yaml koja su RUCNO napravljen materijal za jednu oblast (masinsko ucenje).
# U rezimu "generated" ih prave agenti Faze 1 (analiza potreba, generator ucenika).
MANUAL_MATERIAL = ("case_study", "constraints", "student_profiles")
# Polja koja opisuju publiku/zahteve za temu iz course.yaml - za DRUGU temu ne vaze.
TOPIC_SPECIFIC = ("target_group", "requirements")


# ULAZ SA POLJIMA - sta korisnik moze da zada (forma na platformi, main.py ili fajl --input).
# Popunjeno polje je PRAVILO: agenti ga ne menjaju (engine/invoker.py dopunjuje samo prazna polja).
# Prazno polje popunjava agent za analizu potreba i ono se belezi u course["proposed_by_system"].
USER_FIELDS = {
    "target_group": "kome je kurs namenjen",
    "subject":      "predmet / oblast (u opisu kursa: 'domain')",
    "num_units":    "broj nastavnih casova",
    "include":      "sta OBAVEZNO ulazi (spisak)",
    "exclude":      "sta NE ulazi - granica obuhvata (spisak)",
    "requirements": "dodatni zahtevi (slobodan tekst)",
    "curriculum_source": "izvod iz zvanicnog nastavnog programa (tekst ili putanja do .txt/.md fajla)",
    "textbook_source": "izvod iz udzbenika za evaluator lekcije (tekst ili putanja do .txt/.md fajla)",
}


def as_list(value) -> list[str]:
    """'a, b' ili 'a\\nb' ili ['a', 'b'] -> ['a', 'b']"""
    if value is None:
        return []
    items = value if isinstance(value, list) else str(value).replace("\n", ",").split(",")
    return [str(x).strip() for x in items if str(x).strip()]


def clean_user_input(user_input: dict | None) -> dict:
    """Ostavlja samo popunjena polja ulaza, u ispravnom obliku."""
    out = {}
    for key, value in (user_input or {}).items():
        if key in ("include", "exclude"):
            value = as_list(value)
        elif key == "num_units":
            value = int(value) if str(value).strip().isdigit() and int(value) > 0 else None
        elif isinstance(value, str):
            value = value.strip()
        if key in ("topic", *USER_FIELDS) and value not in (None, "", []):
            out[key] = value
    return out


def load_course(topic: str | None = None, material: str | None = None,
                user_input: dict | None = None) -> dict:
    """
    material:  "generated" (podrazumevano) - studiju slucaja, ogranicenja i ucenike prave agenti
               "manual"    - koristi se rucno napisan materijal iz course.yaml (za poredjenje)
    user_input: polja koja je korisnik zadao (USER_FIELDS + topic); imaju prednost nad course.yaml.
    Za temu razlicitu od one u course.yaml rucni materijal se nikad ne koristi.
    """
    given = clean_user_input(user_input)
    topic = given.pop("topic", None) or topic
    course = yaml.safe_load((ROOT / "config" / "course.yaml").read_text(encoding="utf-8"))
    material = (material or course.get("material_source") or "generated").lower()
    if topic and topic.strip() != str(course.get("topic", "")).strip():
        course["topic"] = topic.strip()
        for key in TOPIC_SPECIFIC:
            course.pop(key, None)
        material = "generated"
    if material != "manual":
        for key in MANUAL_MATERIAL:
            course.pop(key, None)
    course["material_source"] = material

    if "subject" in given:
        given["domain"] = given.pop("subject")
    if given.get("include") or given.get("exclude"):
        course["scope"] = {"include": given.pop("include", []), "exclude": given.pop("exclude", [])}
    course.update(given)
    course["user_given"] = sorted([*given, *(["scope"] if course.get("scope") else [])])
    return course


def run_simulation(topic: str | None = None, use_kg: bool = True, verbose: bool = True,
                   material: str | None = None, session: str | None = None,
                   user_input: dict | None = None) -> dict:
    """
    session:    ime pokretanja za NASTAVAK POSLE LIMITA (engine/llm.py, use_cache). Ponovno pokretanje
                sa istim imenom cita vec dobijene odgovore modela sa diska i salje modelu samo ono sto fali.
    user_input: ULAZ SA POLJIMA (vidi USER_FIELDS) - npr. {"topic": "Praistorija",
                "target_group": "ucenici 5. razreda", "num_units": 1, "exclude": ["metalno doba"]}
    """
    events.reset()
    cache_dir = llm.use_cache(session) if llm.ENABLED else None
    if cache_dir:
        saved = sum(1 for _ in cache_dir.glob("*.json"))
        print(f"Sesija '{cache_dir.name}': {saved} sacuvanih odgovora modela (ponovo se koriste, ne trose limit)")
    registry = AgentRegistry(ROOT / "config" / "agents.yaml")
    if verbose:
        registry.print_summary()
        print(llm.describe())

    course = load_course(topic, material, user_input)
    kg = None
    if use_kg:
        kg = KnowledgeGraph(ROOT / "knowledge")
        kg.register_system(registry, course)
        print(f"Graf znanja: ucitana ontologija i {len(kg.rules)} pravila ({', '.join(kg.rules)})")

    graph = build_main_graph(registry, kg)
    print(f"Kurs koji se simulira: {course['topic']}   (materijal: {course['material_source']})")
    if course["user_given"]:
        print(f"Zadao korisnik (agenti ne menjaju): {', '.join(course['user_given'])}")
    events.emit("run_start", topic=course["topic"], course=course, system=registry.describe(),
                llm=llm.describe())

    initial_state = {"course": course, "settings": registry.settings, "iteration": 0,
                     "results": {}, "log": {}, "abort": {}, "students": {}, "rounds": {}}
    final_state = graph.invoke(initial_state, config={"recursion_limit": 500})
    # koji model je radio i koliko je odgovora doslo iz kesa (bitno za poredjenje pokretanja)
    final_state["llm"] = {"description": llm.describe(), "model": llm.MODEL if llm.ENABLED else "mock",
                          **llm.cache_stats()}
    final_state["student_model"] = getattr(registry.student_class, "__name__", None)   # koji model ucenika

    # ---------------- EVIDENCIJA ----------------
    out_dir = ROOT / "output"
    out_dir.mkdir(exist_ok=True)
    stamp = f"{datetime.now():%Y%m%d_%H%M%S}"
    out_file = out_dir / f"run_{stamp}.json"
    out_file.write_text(json.dumps(final_state, ensure_ascii=False, indent=2), encoding="utf-8")

    errors = [v for v in final_state["log"].values() if v["status"] == "error"]
    skipped = [v for v in final_state["log"].values() if v["status"] == "skipped"]
    print("\n================ KRAJ ================")
    print(f"Pokrenuto agenata/aktivnosti (ukupno poziva): {len(final_state['log'])}")
    print(f"Broj dorada (povratna sprega):     {final_state['iteration']}")
    if final_state["llm"]["session"]:
        print(f"LLM (sesija '{final_state['llm']['session']}'):   "
              f"{final_state['llm']['from_cache']} odgovora iz kesa, "
              f"{final_state['llm']['new_llm_calls']} novih poziva modela")
    print(f"Greske:                            {len(errors)}")
    for e in errors:
        print(f"   - {e['agent']}: {str(e['error'])[:200]}")
    if skipped:
        print(f"Preskoceno (zbog prekida):         {len(skipped)}")
    report = final_state["results"].get("final_report", {}).get("summary")
    if report:
        print(f"Zavrsni izvestaj:                  {report}")
    print(f"Ceo rezultat sacuvan u:            {out_file.relative_to(ROOT)}")

    # MATERIJALI: agenti koji vrate polje "files" dobijaju fajlove u output/materijali_<vreme>/
    docs = {}
    for result in final_state["results"].values():
        if isinstance(result, dict) and isinstance(result.get("files"), dict):
            docs.update(result["files"])
    if docs:
        mat_dir = out_dir / f"materijali_{stamp}"
        mat_dir.mkdir(exist_ok=True)
        for name, content in docs.items():
            (mat_dir / Path(name).name).write_text(str(content), encoding="utf-8")
        print(f"Materijali (markdown) sacuvani u:  {mat_dir.relative_to(ROOT)}  ({', '.join(docs)})")

    violations = []
    if kg is not None:
        files = kg.save(out_dir, f"graf_{stamp}")
        print("\n================ GRAF ZNANJA ================")
        for name, n in kg.stats().items():
            print(f"   {name:<28} {n:>4} trojki")
        violations = kg.check()
        print(f"Prekrsena pravila na kraju:        {len(violations)}")
        for v in violations:
            kind = " [informativno]" if v.get("vrsta") == "informativno" else ""
            print(f"   - [{v['pravilo']}]{kind} {v['poruka']}  (odgovoran: {v['odgovoran']})")
        print(f"Graf sacuvan u:                    {', '.join(str(f.relative_to(ROOT)) for f in files)}")
        print("   (.ttl fajl moze da se otvori u Protege-u; upiti: python kg_query.py)")
        try:                                  # interaktivna vizualizacija grafa (ne sme da obori pokretanje)
            from engine.graph_view import write_html
            ttl = next((f for f in files if str(f).endswith(".ttl")), None)
            if ttl:
                print(f"Vizualizacija grafa:               {write_html(ttl).relative_to(ROOT)}  (otvori u pregledacu)")
        except Exception as e:
            print(f"   (vizualizacija grafa nije napravljena: {e})")

    events.emit("run_end", summary=report, errors=len(errors), iterations=final_state["iteration"],
                files=docs, violations=violations, students=final_state.get("students", {}))

    events_file = out_dir / f"events_{stamp}.json"
    events_file.write_text(json.dumps(events.all_events(), ensure_ascii=False, indent=1, default=str),
                           encoding="utf-8")
    print(f"Dogadjaji (za reprodukciju u app.py): {events_file.relative_to(ROOT)}")
    return {"state": final_state, "stamp": stamp, "events_file": events_file}
