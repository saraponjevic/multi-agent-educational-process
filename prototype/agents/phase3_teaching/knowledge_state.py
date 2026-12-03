"""
Agent za upravljanje stanjem znanja ucenika.

STATUS: pravi agent (bez LLM-a). Cita STVARNO stanje iz memorije ucenika posle casa
(izlaz aktivnosti 'learning') i predstavlja ga kao STANJE ZNANJA (agents/knowledge_model.py):

    predznanje     = 1.0 za ishode koje je znao pre casa (CITA IZ GRAFA - upisala ga aktivnost ucenja)
    procena casa   = usvojeni delovi casa za taj ishod / svi delovi za taj ishod
    procena ishoda = veca od te dve (predznanje i cas se tretiraju ISTO)
    savladan ishod = procena >= 0.5
    NOVO NAUCENO   = savladano posle casa, a nije bilo u predznanju
    stanje znanja  = skup savladanih ishoda
    spoljna ivica  = nesavladani ishodi ciji su svi preduslovi savladani (sledece za ucenje)

Struktura znanja (graf preduslova medju ishodima): preduslovi koje je naveo agent za ishode;
ako ih nema - izvodi se iz grafa preduslova medju temama (agents/knowledge_model.py).

Upis u graf (isti zajednicki graf - stanje znanja su samo nove veze od cvora :Ucenik):
    :Ishod_O2 :ishodImaPreduslov :Ishod_O1 .
    :Procena_cas_student_beginner_O2 a :ProcenaZnanja ;
        :zaUcenika :Ucenik_student_beginner ; :zaIshod :Ishod_O2 ; :vrednost 0.5 ; :izvor "cas" .
    :Ucenik_student_beginner :nivoZnanja 0.5 ; :usvojioTemu :Tema_osnovni_pojmovi .
"""
from agents import graph_context, knowledge_model as km


def run(data: dict) -> dict:
    learning = data["inputs"].get("learning") or {}
    segments = (data["inputs"].get("teacher") or {}).get("segments", [])
    kg = data.get("kg")
    topics = graph_context.topics(kg) if kg else []
    outcomes = (data["inputs"].get("learning_outcomes") or {}).get("outcomes")
    structure = km.structure_from_graph(kg) if kg else km.structure_from_segments(segments, outcomes)

    units = {}
    for s in segments:
        units.setdefault(s.get("unit"), []).append(s.get("id"))

    prior_values = graph_context.knowledge_estimates(kg, ("predznanje",)) if kg else {}

    state, prior_state = {}, {}
    for sid, st in (learning.get("participants") or {}).items():
        if not st:
            continue
        learned = set(st.get("learned_ids", []))
        mastered_units = [u for u, ids in units.items() if ids and len(learned & set(ids)) / len(ids) >= 0.5]
        prior = prior_values.get(sid) if kg else km.values_from_prior(st.get("prior_outcomes", []), structure)
        prior = prior or {}
        class_values = km.values_from_class(segments, learned)
        prior_state[sid] = km.analyze(prior, structure)
        known = km.analyze(km.combine(prior, class_values), structure)
        state[sid] = {
            "estimate": st.get("ratio", 0.0),
            "learned": st.get("learned", 0),
            "heard": st.get("heard", 0),
            "mastered_units": mastered_units,
            "mastered_topics": [t["name"] for t in topics if t["unit"] in mastered_units],
            "learned_concepts": st.get("learned_concepts", []),
            "missed_concepts": st.get("missed_concepts", []),
            # STANJE ZNANJA po ishodima (predznanje + cas)
            "prior": prior, "class": class_values,
            **known,
            "new": [o for o in known["mastered"] if o not in prior_state[sid]["mastered"]],
        }
    return {"knowledge": state, "prior": prior_state, "structure": structure, "source": "cas",
            "message": "Stanje znanja (skup savladanih ishoda) procitano iz memorije simuliranih ucenika."}


def write_graph(result: dict, g):
    for e in result.get("structure", {}).get("edges", []):
        g.link(g.ref(f"Ishod_{e['to']}"), "ishodImaPreduslov", g.ref(f"Ishod_{e['from']}"))
    for sid, st in result.get("knowledge", {}).items():
        if not isinstance(st, dict):
            continue
        u = g.ref(f"Ucenik_{sid}")
        g.value(u, "nivoZnanja", float(st["estimate"]))
        for name in st["mastered_topics"]:
            g.link(u, "usvojioTemu", g.ref(f"Tema_{name}"))
        write_estimates(g, sid, st.get("class", {}), "cas")


def write_estimates(g, sid: str, values: dict, source: str):
    """Jedan cvor :ProcenaZnanja po (ucenik, ishod). Koristi ga i agent za ostvarenost ishoda (izvor 'test')."""
    for oid, v in values.items():
        p = g.node("ProcenaZnanja", f"Procena_{source}_{sid}_{oid}")
        g.link(p, "zaUcenika", g.ref(f"Ucenik_{sid}"))
        g.link(p, "zaIshod", g.ref(f"Ishod_{oid}"))
        g.value(p, "vrednost", float(v))
        g.value(p, "izvor", source)
