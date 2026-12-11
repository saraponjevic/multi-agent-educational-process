"""
AKTIVNOSTI - cvorovi LangGraph grafa koji NISU agenti.

Profesorova ideja: "polaganje testa" nije novi agent, nego AKTIVNOST koju sprovode
POSTOJECI agenti ucenici nad POSTOJECIM resursom (testom). Isto vazi za "slusanje casa".

Aktivnost se opisuje u config/agents.yaml:
    - id: test_taking
      action: take_test                  # STA se radi        (funkcija iz ACTIONS ispod)
      participants: all                  # KO to radi         (all = svi ucenici koje je napravio
                                         #                     generator ucenika; ili spisak id-jeva)
      resource: test_generator           # NAD CIM se radi    (izlaz agenta test_generator)

Engine za svakog ucesnika:
    1. ucita ucenika iz zajednickog stanja (njegovu MEMORIJU);
       pre prvog dela casa ucenik dobija PREDZNANJE po ishodima (set_prior_outcomes) -
       iste delove znanja kao sa casa, samo unapred (predznanje i cas se tretiraju isto),
    2. pozove odgovarajucu funkciju interfejsa (receive / take_test);
       za test uceniku preda CELU MEMORIJU + procene po ishodu IZ GRAFA (predznanje + cas),
    3. sacuva memoriju nazad u stanje,
    4. rezultat aktivnosti upise u results[<id aktivnosti>] - kao da je agent
       (zato ga sledeci agent, npr. answer_grader, dobija kao obican ulaz).
"""
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

from agents import graph_context, knowledge_model as km
from engine.events import emit
from engine.invoker import say


# ----------------------------------------------------------------------
#  AKCIJE: sta ucenik radi u aktivnosti
# ----------------------------------------------------------------------
def act_learn(student, resource: dict, ctx: dict) -> dict | None:
    """Ucenik prima deo lekcije koji je nastavnik upravo isporucio (resource = izlaz nastavnika)."""
    piece = (resource or {}).get("segment")
    if not piece:
        return None
    if ctx.get("structure") is not None:
        # STRUKTURA ZNANJA (preduslovi + redosled delova casa) - koristi je ucenik zasnovan na prostoru znanja
        student.set_knowledge_structure(ctx["structure"], (resource or {}).get("segments"))
    if ctx.get("outcome_order") is not None:
        # predznanje - samo prvi put; isti delovi znanja kao sa casa, samo dobijeni unapred
        student.set_prior_outcomes(ctx["outcome_order"], (resource or {}).get("segments"),
                                   ctx.get("outcome_text"))
    res = student.receive(piece)
    summary = student.summary()
    emit("student_learned", student=student.id, piece=piece.get("id"), concept=piece.get("concept"),
         absorbed=res["absorbed"], reason=res.get("reason"), learned=summary["learned"],
         heard=summary["heard"], phase=ctx["phase"], round=ctx["round"])
    # delovi casa koje je ucenik do sada usvojio (za graf: :usvojioDeo) - iz memorije, bez predznanja
    known = (getattr(student, "memory", None) or {}).get("known") or []
    learned_segments = [k["id"] for k in known
                        if isinstance(k, dict) and k.get("id") and k.get("source", "cas") == "cas"]
    return {"piece": piece.get("id"), "concept": piece.get("concept"), **res, **summary,
            "outcome_order": ctx.get("outcome_order") or [], "learned_segments": learned_segments}


def act_take_test(student, resource: dict, ctx: dict) -> dict:
    """
    Ucenik radi test (resource = izlaz test_generator-a) U SKLADU SA SVOJIM ZNANJEM.
    Aktivnost uzme CELU MEMORIJU ucenika (predznanje + cas) i pitanja i preda ih uceniku:
    "on zna to i to, pa u skladu s tim odgovori". Sa grafom se uz memoriju dodaju i
    procene po ishodu PROCITANE IZ GRAFA (predznanje + cas).
    """
    questions = (resource or {}).get("questions", [])
    knowledge = student.knowledge()
    estimates = (ctx.get("knowledge") or {}).get(student.id)
    if estimates:
        knowledge["estimates"] = estimates
    result = student.take_test(questions, knowledge)
    emit("student_answered", student=student.id, answers=result.get("answers", []),
         plan=result.get("answer_plan"), self_assessment=result.get("self_assessment"),
         consistency=result.get("consistency"), phase=ctx["phase"])
    return result


ACTIONS = {"learn": act_learn, "take_test": act_take_test}


# ----------------------------------------------------------------------
#  UPIS U GRAF ZNANJA (isto kao write_graph kod agenata)
# ----------------------------------------------------------------------
def graph_learn(result: dict, g, profiles: dict):
    """
    :Ucenik_student_beginner a :Ucenik ; :profil "beginner" .
    PREDZNANJE (isto kao znanje sa casa, samo izvor "predznanje"):
    :Procena_predznanje_student_advanced_O1 a :ProcenaZnanja ; :zaUcenika ... ; :zaIshod :Ishod_O1 ;
                                            :vrednost 1.0 ; :izvor "predznanje" .
    """
    from agents.phase3_teaching.knowledge_state import write_estimates
    for sid, out in result["participants"].items():
        prof = profiles.get(sid) or {}
        u = g.node("Ucenik", f"Ucenik_{sid}", label=prof.get("name") or sid)
        g.value(u, "profil", prof.get("level") or sid)
        if out:
            prior = set(out.get("prior_outcomes", []))
            write_estimates(g, sid, {o: 1.0 if o in prior else 0.0 for o in out.get("outcome_order", [])},
                            "predznanje")
            # :Ucenik_x :usvojioDeo :Deo_S3 - SVI do sada usvojeni delovi casa (ceo dosadasnji cas,
            # jer svaki krug petlje zamenjuje prethodni upis ove aktivnosti)
            for seg_id in out.get("learned_segments", []):
                g.link(u, "usvojioDeo", g.ref(f"Deo_{seg_id}"))


def graph_take_test(result: dict, g, profiles: dict):
    """:Odgovor_student_beginner_T1 a :Odgovor ; :odUcenika :Ucenik_student_beginner ; :naPitanje :Pitanje_T1 ."""
    for sid, out in result["participants"].items():
        for a in (out or {}).get("answers", []):
            if not isinstance(a, dict):        # zastita: odgovor mora biti {"question_id", "answer"}
                continue
            o = g.node("Odgovor", f"Odgovor_{sid}_{a.get('question_id')}")
            g.link(o, "odUcenika", g.ref(f"Ucenik_{sid}"))
            g.link(o, "naPitanje", g.ref(f"Pitanje_{a.get('question_id')}"))
            g.value(o, "tekst", a.get("answer"))


GRAPH_WRITERS = {"learn": graph_learn, "take_test": graph_take_test}


# ----------------------------------------------------------------------
def student_profiles(registry, state: dict) -> dict:
    """
    Svi ucenici: {id: profil}. GENERISANI (izlaz agenta generatora ucenika) ili STATICKI
    (stari nacin - spisak u agents.yaml + profil po nivou iz course.yaml).
    """
    out = {}
    if registry.student_generator:
        gen = (state.get("results") or {}).get(registry.student_generator) or {}
        for p in gen.get("students") or []:
            if isinstance(p, dict) and p.get("id"):
                out[p["id"]] = {**p, "_class": registry.student_class}
    course = state.get("course", {})
    for sid, spec in registry.students.items():
        profile = (course.get("student_profiles") or {}).get(spec.params.get("level"), {})
        if isinstance(profile, str):
            profile = {"description": profile}
        out[sid] = {"name": spec.name, **profile, **spec.params, "_class": spec.klass}
    return out


def resolve_participants(spec, profiles: dict) -> list:
    """participants: all -> svi ucenici (generisani); inace spisak iz agents.yaml."""
    return list(profiles) if "all" in spec.participants else list(spec.participants)


def load_student(profiles: dict, sid: str, state: dict, iteration: int):
    """Napravi objekat ucenika i vrati mu memoriju iz stanja (ili mu da pocetnu memoriju)."""
    if sid not in profiles:
        raise ValueError(f"Ucenik '{sid}' ne postoji (da li je generator ucenika napravio ucenike?)")
    profile = dict(profiles[sid])
    klass = profile.pop("_class")
    course = state.get("course", {})
    params = profile

    memory = (state.get("students") or {}).get(sid)
    if memory is not None and memory.get("iteration") != iteration:
        memory = None   # nova dorada (povratna sprega) = nova generacija ucenika, krecu od nule
    student = klass(sid, params, course, memory)
    student.memory.setdefault("iteration", iteration)
    return student


def make_activity_node(spec, registry, phase_name: str, kg=None):
    """Pravi LangGraph cvor za AKTIVNOST."""
    action = ACTIONS.get(spec.action)
    if action is None:
        raise ValueError(f"Aktivnost '{spec.id}': nepoznata akcija '{spec.action}' (postoje: {list(ACTIONS)})")

    def node(state: dict) -> dict:
        iteration = state.get("iteration", 0)
        rnd = (state.get("rounds") or {}).get(spec.phase, 0)
        log_key = f"iter{iteration}|{spec.phase}|{spec.step}|{spec.id}|r{rnd}"
        base_log = {"agent": spec.id, "kind": "activity", "phase": phase_name, "step": spec.step,
                    "iteration": iteration, "round": rnd}

        if state.get("abort"):
            say(f"   - preskacem {spec.id:<28} (rad je prekinut zbog ranije greske)")
            return {"log": {log_key: {**base_log, "status": "skipped", "error": None, "duration_s": 0}}}

        resource = (state.get("results") or {}).get(spec.resource) if spec.resource else None
        profiles = student_profiles(registry, state)
        participants = resolve_participants(spec, profiles)
        say(f"   * aktivnost {spec.id:<27} ({spec.action}: {', '.join(participants) or '(nema ucenika)'})")
        emit("activity_start", activity=spec.id, name=spec.name, action=spec.action, phase=spec.phase,
             participants=participants, resource=spec.resource, iteration=iteration, round=rnd)
        start = time.perf_counter()
        ctx = {"phase": spec.phase, "round": rnd, "iteration": iteration}
        if spec.action == "learn":
            # redosled ishoda po preduslovima -> za predznanje ucenika (iz grafa; bez grafa iz delova casa)
            outcomes = ((state.get("results") or {}).get("learning_outcomes") or {}).get("outcomes")
            structure = km.structure_from_graph(kg) if kg is not None else \
                km.structure_from_segments((resource or {}).get("segments", []), outcomes)
            ctx["structure"] = structure
            ctx["outcome_order"] = km.ordered_outcomes(structure)
            ctx["outcome_text"] = {n["id"]: n.get("text") or n["id"] for n in structure["nodes"]}
        if spec.action == "take_test" and kg is not None:
            ctx["knowledge"] = graph_context.knowledge_estimates(kg, ("predznanje", "cas"))
            say(f"      [test] znanje ucenika procitano iz grafa: {ctx['knowledge']}")
        try:
            students = {sid: load_student(profiles, sid, state, iteration) for sid in participants}
            # ucenici rade paralelno (npr. svi istovremeno pisu test)
            with ThreadPoolExecutor(max_workers=len(students) or 1) as pool:
                futures = {sid: pool.submit(action, st, resource, ctx) for sid, st in students.items()}
                outputs = {sid: f.result() for sid, f in futures.items()}
            output = {"activity": spec.id, "action": spec.action, "resource": spec.resource,
                      "participants": outputs, "iteration": iteration, "round": rnd}
            memories = {sid: st.to_dict() for sid, st in students.items()}

            graph_report = None
            if kg is not None and spec.action in GRAPH_WRITERS:
                g = kg.writer(spec.id, iteration)
                GRAPH_WRITERS[spec.action](output, g, profiles)
                graph_report = kg.commit(spec.id, g)
            status, error = "ok", None
        except Exception as e:
            output, memories, graph_report = {"error": str(e)}, {}, None
            status, error = "error", str(e)

        duration = round(time.perf_counter() - start, 3)
        say(f"   < {'OK ' if status == 'ok' else 'GRESKA':<6}    {spec.id:<28} {duration}s"
            + (f"  -> {error}" if error else ""))
        emit("activity_end", activity=spec.id, phase=spec.phase, status=status, error=error,
             duration_s=duration, output=output, round=rnd, iteration=iteration)

        update = {
            "results": {spec.id: output},
            "students": memories,
            "log": {log_key: {**base_log, "status": status, "error": error, "duration_s": duration,
                              "finished_at": datetime.now().isoformat(timespec="seconds"),
                              "graph": graph_report}},
        }
        if status == "error" and state.get("settings", {}).get("stop_on_error", True):
            say(f"   !!! PREKIDAM rad zbog greske u aktivnosti '{spec.id}' (stop_on_error: true)")
            update["abort"] = {spec.id: error}
        return update

    return node
