"""
Agent za analizu ostvarenosti nastavnih ciljeva.

STATUS: pravi agent bez LLM-a. Radi na dva nivoa:

1) RAZRED - jednim SPARQL upitom (AVG + GROUP BY) koliko je razred uspesan na pitanjima za svaki ishod:
       ishod <- proveravaIshod - pitanje <- naPitanje - odgovor (poeni)
   Ishod je ostvaren ako je prosecan uspeh bar 50%.

2) SVAKI UCENIK - STANJE ZNANJA POSLE TESTA (agents/knowledge_model.py).
   Isti upit, ali grupisan po uceniku i ishodu - to je primena Q-MATRICE (pitanje -> ishod):
       procena(ucenik, ishod) = poeni ucenika na pitanjima za taj ishod / max poena
   Konacna procena: test (ako ima pitanja za taj ishod), inace procena posle casa (predznanje + cas).
   Upis: :Procena_test_<ucenik>_<ishod> a :ProcenaZnanja ; :izvor "test" ...
         :Ucenik_<id> :savladaoIshod :Ishod_<id>   (konacno stanje znanja)
"""
from agents import knowledge_model as km
from agents.phase3_teaching.knowledge_state import write_estimates

USPEH_PO_ISHODU = """
SELECT ?ishod ?naziv (AVG(?poeni) / 2 AS ?uspeh) (COUNT(?odgovor) AS ?odgovora) WHERE {
  ?ishod a :NastavniIshod ; rdfs:label ?naziv .
  OPTIONAL { ?pitanje :proveravaIshod ?ishod .
             ?odgovor :naPitanje ?pitanje ; :poeni ?poeni . }
}
GROUP BY ?ishod ?naziv
ORDER BY ?ishod
"""


def run(data: dict) -> dict:
    kg = data.get("kg")
    inp = data["inputs"]
    class_state = (inp.get("knowledge_state") or {})

    # --- 1) razred ---
    # ishod je OSTVAREN ako razred osvoji bar `achievement_threshold` poena na pitanjima za njega (config: 0.7)
    threshold = float(data["settings"].get("achievement_threshold", 0.7))
    achieved, details = {}, []
    if kg is not None:
        for r in kg.query(USPEH_PO_ISHODU):
            oid = r["ishod"].removeprefix(":Ishod_")
            uspeh = float(r["uspeh"]) if r["uspeh"] is not None else None
            achieved[oid] = uspeh is not None and uspeh >= threshold
            details.append({"outcome": oid, "text": r["naziv"], "success": None if uspeh is None else round(uspeh, 2),
                            "answers": int(r["odgovora"])})
            print(f"      [ishodi] {oid}: uspeh {'-' if uspeh is None else f'{uspeh:.0%}'}")

    # --- 2) svaki ucenik: stanje znanja posle testa ---
    if kg is not None:
        structure = km.structure_from_graph(kg)
        test_values = km.values_from_test_graph(kg)
    else:
        structure = class_state.get("structure") or {"nodes": [], "requires": {}, "edges": []}
        questions = (inp.get("test_generator") or {}).get("questions", [])
        test_values = km.values_from_test_results(questions, (inp.get("answer_grader") or {}).get("grades", {}))

    class_knowledge = class_state.get("knowledge", {})
    students = {}
    for sid in sorted(set(test_values) | set(class_knowledge)):
        before = class_knowledge.get(sid) or {}
        cas = before.get("values", {})                # posle casa = predznanje + cas
        test = test_values.get(sid, {})
        final = {**cas, **test}                       # test ima prednost nad casom
        students[sid] = {"prior": before.get("prior", {}), "class": cas, "test": test,
                         **km.analyze(final, structure)}
        print(f"      [stanje znanja] {sid}: savladao {students[sid]['mastered'] or '-'}, "
              f"sledece {students[sid]['fringe'] or '-'}")

    return {"achieved": achieved, "details": details,
            "knowledge": students, "structure": structure, "source": "test",
            "message": "Ostvarenost ishoda za razred i stanje znanja svakog ucenika posle testa."}


def write_graph(result: dict, g):
    for sid, st in result.get("knowledge", {}).items():
        write_estimates(g, sid, st.get("test", {}), "test")
        for oid in st.get("mastered", []):
            g.link(g.ref(f"Ucenik_{sid}"), "savladaoIshod", g.ref(f"Ishod_{oid}"))
