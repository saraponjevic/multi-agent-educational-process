"""
Agent za adaptivno prilagodjavanje nastave.

STATUS: pravi agent (bez LLM-a). Na osnovu STANJA ZNANJA posle testa
(agent za ostvarenost ishoda) i STRUKTURE ZNANJA (graf preduslova medju ishodima)
predlaze sta svaki ucenik dalje treba da radi:

    sledece   - SPOLJNA IVICA stanja znanja: ishodi koje nije savladao, a svi preduslovi jesu
                (to je ono sto je ucenik "spreman" da nauci)
    otkljucava - koje teze ishode ucenik otkljucava kad savlada ishod sa ivice
                 (krece se od preduslova, ne od tezeg ishoda)
    proveriti - ishodi koje je "savladao" bez preduslova (verovatno pogadjanje -> dodatno pitanje)

Za razred: ishodi koje vecina nije savladala -> predlog za doradu lekcije.
"""


def run(data: dict) -> dict:
    inp = data["inputs"]
    after_test = inp.get("objective_achievement") or {}
    source = after_test if after_test.get("knowledge") else (inp.get("knowledge_state") or {})
    knowledge = source.get("knowledge", {})
    structure = source.get("structure") or {"nodes": []}
    text = {n["id"]: n.get("text", n["id"]) for n in structure.get("nodes", [])}

    plans, counts = {}, {}
    for sid, st in knowledge.items():
        missing = st.get("missing", {})
        plans[sid] = {
            "sledece": st.get("fringe", []),
            # za svaki ishod sa ivice: koje kasnije ishode otkljucava
            "otkljucava": {f: [o for o, miss in missing.items() if f in miss] for f in st.get("fringe", [])},
            "proveriti": [x["outcome"] for x in st.get("inconsistent", [])],
            "savladano": st.get("mastered", []),
        }
        for o in text:
            counts[o] = counts.get(o, 0) + (o not in st.get("mastered", []))

    n = max(len(knowledge), 1)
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
    return {"plans": plans, "weak_outcomes": weak, "suggestion": " | ".join(lines),
            "message": "Predlog daljeg ucenja za svakog ucenika na osnovu stanja znanja i preduslova."}
