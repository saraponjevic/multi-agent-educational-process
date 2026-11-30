"""
Agent za adaptivno prilagodjavanje nastave.

STATUS: pravi agent (bez LLM-a). STANJE ZNANJA cita DIREKTNO IZ GRAFA
(agents/graph_context.py -> knowledge_states, outcome_prerequisites), a ne kao JSON od prethodnog agenta:

    savladano  - :Ucenik :savladaoIshod :Ishod               (upisao agent za ostvarenost ishoda)
    sledece    - SPOLJNA IVICA, upit knowledge/upiti/spoljna_ivica.rq:
                 ishodi koje nije savladao, a svi preduslovi jesu (to je ono sto je ucenik "spreman" da nauci)
    otkljucava - koje teze ishode ucenik otkljucava kad savlada ishod sa ivice (:ishodImaPreduslov+)
                 (krece se od preduslova, ne od tezeg ishoda)
    proveriti  - ishodi koje je "savladao" bez preduslova (verovatno pogadjanje -> dodatno pitanje)

Za razred: ishodi koje vecina nije savladala -> predlog za doradu lekcije.
Bez grafa (python main.py --no-kg) isto racuna iz rezultata agenta za ostvarenost ishoda.
"""
from agents import graph_context


def run(data: dict) -> dict:
    kg = data.get("kg")
    if kg is not None:
        states = graph_context.knowledge_states(kg)
        requires = graph_context.outcome_prerequisites(kg)
        text = {o["id"]: o["text"] for o in graph_context.outcomes(kg)}
        source = "graf znanja (SPARQL)"
    else:
        states, requires, text = from_inputs(data["inputs"])
        source = "rezultat agenta za ostvarenost ishoda (bez grafa)"

    plans, counts = {}, {o: 0 for o in text}
    for sid, st in states.items():
        mastered = set(st["mastered"])
        plans[sid] = {
            "sledece": st["fringe"],
            "otkljucava": {f: [o for o, ps in requires.items() if f in ps and o not in mastered]
                           for f in st["fringe"]},
            "proveriti": [x["outcome"] for x in st["inconsistent"]],
            "savladano": st["mastered"],
        }
        for o in counts:
            counts[o] += o not in mastered

    n = max(len(states), 1)
    weak = [o for o, c in counts.items() if c / n > 0.5]
    lines = []
    for sid, p in plans.items():
        if p["sledece"]:
            lines.append(f"{sid}: sledece " + ", ".join(
                f + (f" (otkljucava {', '.join(p['otkljucava'][f])})" if p["otkljucava"][f] else "")
                for f in p["sledece"]))
        else:
            lines.append(f"{sid}: savladao sve ishode")
        if p["proveriti"]:
            lines.append(f"{sid}: proveriti {', '.join(p['proveriti'])} (savladano bez preduslova)")
    if weak:
        lines.append("Vecina razreda nije savladala: " + ", ".join(f"{o} ({text[o]})" for o in weak)
                     + " -> doraditi lekcije za te ishode, vise primera.")
    print(f"      [adaptacija] stanje znanja procitano iz: {source}")
    return {"plans": plans, "weak_outcomes": weak, "suggestion": " | ".join(lines), "read_from": source,
            "message": "Predlog daljeg ucenja za svakog ucenika na osnovu stanja znanja i preduslova."}


def from_inputs(inp: dict):
    """Rezerva bez grafa: stanje znanja iz JSON-a agenta za ostvarenost ishoda (ili za stanje znanja)."""
    after_test = inp.get("objective_achievement") or {}
    src = after_test if after_test.get("knowledge") else (inp.get("knowledge_state") or {})
    structure = src.get("structure") or {"nodes": [], "requires": {}}
    states = {sid: {"mastered": st.get("mastered", []), "fringe": st.get("fringe", []),
                    "inconsistent": st.get("inconsistent", [])}
              for sid, st in (src.get("knowledge") or {}).items()}
    text = {nd["id"]: nd.get("text", nd["id"]) for nd in structure.get("nodes", [])}
    return states, structure.get("requires", {}), text
