"""
CITANJE IZ GRAFA ZNANJA - zajednicki upiti koje koriste agenti.

Umesto da agent dobije TEKST (JSON) od drugog agenta, on pita graf i dobija
STRUKTURU koju su upisali i proverili svi prethodni agenti zajedno.

Svaka funkcija vraca podatke u ISTOM obliku koji su agenti i ranije koristili,
pa promena u agentu je samo jedan red:

    outcomes = graph_context.outcomes(kg) if kg else <stari nacin iz data["inputs"]>

Ako je sistem pokrenut bez grafa (python main.py --no-kg), kg je None
i agent radi po starom.
"""


def _id(node: str, prefix: str) -> str:
    """':Ishod_O1' -> 'O1'"""
    return node.split(":", 1)[-1].removeprefix(prefix)


def outcomes(kg) -> list:
    """Ishodi sa kompetencijom, nivoom i pokazateljem."""
    rows = kg.query("""
        SELECT ?i ?tekst ?nivo ?pokazatelj ?komp WHERE {
          ?i a :NastavniIshod ; rdfs:label ?tekst .
          OPTIONAL { ?i :nivo ?nivo }
          OPTIONAL { ?i :pokazatelj ?pokazatelj }
          OPTIONAL { ?komp :imaIshod ?i }
        } ORDER BY ?i""")
    return [{"id": _id(r["i"], "Ishod_"), "text": r["tekst"], "level": r["nivo"],
             "indicator": r["pokazatelj"], "competency": _id(r["komp"], "Komp_") if r["komp"] else None}
            for r in rows]


def lessons(kg) -> list:
    """Lekcije redom po jedinicama, sa temama i ishodima te jedinice."""
    rows = kg.query("""
        SELECT ?rb ?naslov ?tekst
               (GROUP_CONCAT(DISTINCT ?tema; separator="; ") AS ?teme)
               (GROUP_CONCAT(DISTINCT ?ishod; separator=" ") AS ?ishodi) WHERE {
          ?l a :Lekcija ; :zaJedinicu ?j ; rdfs:label ?naslov .
          OPTIONAL { ?l :tekst ?tekst }
          ?j :redniBroj ?rb .
          OPTIONAL { ?j :sadrziTemu/rdfs:label ?tema }
          OPTIONAL { ?j :pokrivaIshod ?ishod }
        } GROUP BY ?rb ?naslov ?tekst ORDER BY ?rb""")
    return [{"unit": r["rb"], "title": r["naslov"], "text": r["tekst"],
             "topics": [t for t in (r["teme"] or "").split("; ") if t],
             "outcomes": [i.rsplit("#Ishod_", 1)[-1] for i in (r["ishodi"] or "").split()]}
            for r in rows]


def questions(kg) -> list:
    """Pitanja sa testa, sa ishodom koji proveravaju i ocekivanim odgovorom."""
    rows = kg.query("""
        SELECT ?p ?tekst ?ishod ?ocekivano ?tip ?ponudjeno ?tacan WHERE {
          ?p a :Pitanje ; rdfs:label ?tekst .
          OPTIONAL { ?p :proveravaIshod ?ishod }
          OPTIONAL { ?p :ocekivaniOdgovor ?ocekivano }
          OPTIONAL { ?p :tipPitanja ?tip }
          OPTIONAL { ?p :ponudjeniOdgovori ?ponudjeno }
          OPTIONAL { ?p :tacanOdgovor ?tacan }
        } ORDER BY ?p""")
    out = []
    for r in rows:
        q = {"id": _id(r["p"], "Pitanje_"), "text": r["tekst"],
             "outcome": _id(r["ishod"], "Ishod_") if r["ishod"] else None,
             "expected_answer": r["ocekivano"], "type": r["tip"] or "otvoreno"}
        if r["ponudjeno"]:
            q["options"], q["correct"] = str(r["ponudjeno"]).splitlines(), r["tacan"]
        out.append(q)
    return out


def test_answers(kg) -> dict:
    """Odgovori ucenika na testu: {'student_beginner': [{'question_id': 'T1', 'answer': '...'}]}"""
    rows = kg.query("""
        SELECT ?u ?p ?tekst WHERE {
          ?o a :Odgovor ; :odUcenika ?u ; :naPitanje ?p ; :tekst ?tekst .
        } ORDER BY ?u ?p""")
    result = {}
    for r in rows:
        result.setdefault(_id(r["u"], "Ucenik_"), []).append(
            {"question_id": _id(r["p"], "Pitanje_"), "answer": r["tekst"]})
    return result


def topics(kg) -> list:
    """Sve teme kursa redom po jedinicama."""
    rows = kg.query("""
        SELECT DISTINCT ?t ?naziv ?rb WHERE {
          ?j :sadrziTemu ?t ; :redniBroj ?rb . ?t rdfs:label ?naziv .
        } ORDER BY ?rb""")
    return [{"node": r["t"], "name": r["naziv"], "unit": r["rb"]} for r in rows]


# ----------------------------------------------------------------------
#  STANJE ZNANJA UCENIKA (upisuju ga agenti za stanje znanja i za ostvarenost ishoda)
# ----------------------------------------------------------------------
def _query_file(kg, name: str) -> list:
    """Pokrece upit iz knowledge/upiti/<name>.rq - isti upit koji se pokrece i sa  python kg_query.py."""
    from pathlib import Path
    text = (Path(__file__).parent.parent / "knowledge" / "upiti" / f"{name}.rq").read_text(encoding="utf-8")
    return kg.query(text)


def knowledge_states(kg) -> dict:
    """
    Stanje znanja svakog ucenika, procitano iz grafa:
        {'student_beginner': {'mastered': ['O1'], 'fringe': ['O2'], 'inconsistent': [...]}}
    mastered      - :Ucenik :savladaoIshod :Ishod
    fringe        - SPOLJNA IVICA (upit knowledge/upiti/spoljna_ivica.rq): nije savladao, a svi preduslovi jesu
    inconsistent  - savladao, a neki preduslov (posredno, :ishodImaPreduslov+) nije
    """
    states = {_id(r["u"], "Ucenik_"): {"mastered": [], "fringe": [], "inconsistent": []}
              for r in kg.query("SELECT ?u WHERE { ?u a :Ucenik } ORDER BY ?u")}
    for r in kg.query("SELECT ?u ?i WHERE { ?u :savladaoIshod ?i } ORDER BY ?u ?i"):
        states.setdefault(_id(r["u"], "Ucenik_"), {"mastered": [], "fringe": [], "inconsistent": []}) \
            ["mastered"].append(_id(r["i"], "Ishod_"))
    for r in _query_file(kg, "spoljna_ivica"):
        if r["ucenik"] in states:
            states[r["ucenik"]]["fringe"].append(_id(r["ishod"], "Ishod_"))
    missing = {}
    for r in kg.query("""
        SELECT ?u ?i ?p WHERE {
          ?u :savladaoIshod ?i . ?i :ishodImaPreduslov+ ?p .
          FILTER NOT EXISTS { ?u :savladaoIshod ?p }
        } ORDER BY ?u ?i ?p"""):
        missing.setdefault((_id(r["u"], "Ucenik_"), _id(r["i"], "Ishod_")), []).append(_id(r["p"], "Ishod_"))
    for (sid, oid), ps in missing.items():
        states[sid]["inconsistent"].append({"outcome": oid, "missing": ps})
    return states


def outcome_prerequisites(kg) -> dict:
    """Svi preduslovi svakog ishoda (posredno, :ishodImaPreduslov+): {'O3': ['O1', 'O2']}"""
    req = {}
    for r in kg.query("SELECT ?i ?p WHERE { ?i :ishodImaPreduslov+ ?p } ORDER BY ?i ?p"):
        req.setdefault(_id(r["i"], "Ishod_"), []).append(_id(r["p"], "Ishod_"))
    return req


def knowledge_estimates(kg, sources=("predznanje", "cas")) -> dict:
    """
    Koliko svaki ucenik zna svaki ishod, iz cvorova :ProcenaZnanja datih izvora.
    Predznanje i cas se tretiraju ISTO - uzima se veca procena (MAX):
        {'student_advanced': {'O1': 1.0, 'O2': 0.86}}
    """
    izvori = ", ".join(f'"{s}"' for s in sources)
    out = {}
    for r in kg.query(f"""
        SELECT ?u ?i (MAX(?v) AS ?vr) WHERE {{
          ?p a :ProcenaZnanja ; :zaUcenika ?u ; :zaIshod ?i ; :vrednost ?v ; :izvor ?izvor .
          FILTER(?izvor IN ({izvori}))
        }} GROUP BY ?u ?i"""):
        out.setdefault(_id(r["u"], "Ucenik_"), {})[_id(r["i"], "Ishod_")] = round(float(r["vr"]), 2)
    return out
