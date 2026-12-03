"""
MODEL ZNANJA UCENIKA  (teorija prostora znanja, verzija sa vestinama - CbKST)

Kako predstavljamo znanje ucenika:

    1. DOKAZ        - sta smo videli: usvojeni delovi casa, poeni na pitanjima testa
    2. Q-MATRICA    - koji dokaz govori o kom ishodu:
                        deo casa  -> "outcomes": ["O2"]
                        pitanje   -> :proveravaIshod :Ishod_O2
    3. STANJE ZNANJA - za svakog ucenika i svaki ishod PROCENA 0-1;
                       ishod je SAVLADAN ako je procena >= 0.5.
                       Stanje znanja = SKUP savladanih ishoda.
    4. STRUKTURA ZNANJA - graf preduslova medju ishodima.
                          GLAVNI NACIN: preduslove za svaki ishod navodi agent za ishode
                            (:Ishod_O3 :ishodImaPreduslov :Ishod_O1) - STVARNA zavisnost,
                            pa graf moze da se racva (O2 i O3 zavise od O1, a ne jedan od drugog).
                          REZERVA (ako ih agent nije naveo, npr. mock): izvodi se iz preduslova
                            medju temama (:imaPreduslov) preko jedinica (:sadrziTemu, :pokrivaIshod):
                            ishod A zahteva ishod B  <=>  neka tema prve jedinice ishoda A
                            (posredno) zahteva temu prve jedinice ishoda B, a ta jedinica je ranije.
                            To je GRUBO: sve iz kasnije jedinice zavisi od svega iz ranije (lanac).

Iz stanja + strukture racunamo (sve bez LLM-a):
    fringe        - SPOLJNA IVICA: nije savladan, a svi preduslovi jesu -> "sledece za ucenje"
    nedoslednosti - savladan, a neki preduslov nije -> verovatno pogadjanje / slucajnost
    uzroci        - za nesavladan ishod: koji preduslovi nedostaju (od kojih treba poceti)

Sve sto ovde ulazi i izlazi su obicni recnici, pa isti kod radi i sa grafom (SPARQL)
i bez njega (python main.py --no-kg).
"""
from agents import graph_context

MASTERY = 0.5           # prag: procena >= 0.5 -> ishod je savladan


# ======================================================================
#  STRUKTURA ZNANJA (graf preduslova medju ishodima)
# ======================================================================
def structure_from_graph(kg) -> dict:
    """Ishodi + preduslovi medju njima, iz grafa znanja (SPARQL)."""
    outcomes = graph_context.outcomes(kg)
    first_unit = {graph_context._id(r["i"], "Ishod_"): int(r["u"]) for r in kg.query("""
        SELECT ?i (MIN(?rb) AS ?u) WHERE {
          ?j :pokrivaIshod ?i ; :redniBroj ?rb .
        } GROUP BY ?i""")}
    nodes = [{"id": o["id"], "text": o["text"], "unit": first_unit.get(o["id"])} for o in outcomes]
    # GLAVNI NACIN: preduslovi koje je naveo agent za ishode (neposredne veze Ishod -> Ishod)
    explicit = {}
    for r in kg.query("SELECT ?a ?b WHERE { ?a :ishodImaPreduslov ?b }"):
        explicit.setdefault(graph_context._id(r["a"], "Ishod_"), []).append(graph_context._id(r["b"], "Ishod_"))
    if explicit:
        return build_structure(nodes, requires=explicit)
    # REZERVA: jedinica A zahteva jedinicu B ako neka tema iz A (posredno) zahteva temu iz B
    unit_requires = {(int(r["ua"]), int(r["ub"])) for r in kg.query("""
        SELECT DISTINCT ?ua ?ub WHERE {
          ?ja :redniBroj ?ua ; :sadrziTemu ?ta .
          ?jb :redniBroj ?ub ; :sadrziTemu ?tb .
          ?ta :imaPreduslov+ ?tb .
        }""")}
    return build_structure(nodes, unit_requires)


def structure_from_segments(segments: list, outcomes: list | None = None) -> dict:
    """
    Bez grafa: ishodi iz delova casa. Preduslovi iz rezultata agenta za ishode (outcomes),
    a ako ih nema - jedinice idu redom (kao u agentu za nastavni plan).
    """
    first_unit = {}
    for s in segments:
        for o in s.get("outcomes") or []:
            u = s.get("unit")
            if u is not None and (o not in first_unit or u < first_unit[o]):
                first_unit[o] = u
    text = {o.get("id"): o.get("text") for o in outcomes or [] if isinstance(o, dict)}
    nodes = [{"id": o, "text": text.get(o) or o, "unit": u} for o, u in sorted(first_unit.items())]
    explicit = explicit_requires(outcomes)
    if explicit:
        return build_structure(nodes, requires=explicit)
    units = sorted(set(first_unit.values()))
    unit_requires = {(a, b) for a in units for b in units if b < a}
    return build_structure(nodes, unit_requires)


def explicit_requires(outcomes: list | None) -> dict:
    """{'O3': ['O1']} iz rezultata agenta za ishode; prazno ako model nije naveo preduslove."""
    return {o["id"]: list(o.get("prerequisites") or []) for o in outcomes or []
            if isinstance(o, dict) and o.get("id") and "prerequisites" in o}


def build_structure(nodes: list, unit_requires: set | None = None, requires: dict | None = None) -> dict:
    """
    nodes:          [{"id": "O2", "text": "...", "unit": 2}]
    requires:       {"O3": ["O1"]} = NEPOSREDNI preduslovi koje je naveo agent za ishode (glavni nacin)
    unit_requires:  {(2, 1)} = jedinica 2 zahteva jedinicu 1 (rezerva, ako nema `requires`)
    Vraca:
        {"nodes": [...],
         "requires": {"O2": ["O1"]},            - SVI preduslovi (tranzitivno)
         "edges": [{"from": "O1", "to": "O2"}]} - samo NEPOSREDNI (Hasse dijagram, za crtanje)
    """
    unit = {n["id"]: n["unit"] for n in nodes}
    req = {}
    for a in unit:
        if requires is not None:
            req[a] = {b for b in requires.get(a, []) if b in unit and b != a}
        else:
            req[a] = {b for b in unit if b != a and unit[a] is not None and unit[b] is not None
                      and unit[b] < unit[a] and (unit[a], unit[b]) in (unit_requires or set())}
    # tranzitivno zatvorenje (preduslov preduslova je takodje preduslov)
    changed = True
    while changed:
        changed = False
        for a in req:
            extra = set().union(*(req[b] for b in req[a])) - req[a] if req[a] else set()
            if extra:
                req[a] |= extra
                changed = True
    for a in req:                     # zastita: ishod nikad nije sam sebi preduslov
        req[a].discard(a)
    # neposredni preduslovi: b je preduslov od a, ali NE preko nekog treceg c
    edges = [{"from": b, "to": a} for a in req for b in sorted(req[a])
             if not any(b in req[c] for c in req[a] if c != b)]
    depth = {}
    for n in sorted(nodes, key=lambda n: len(req[n["id"]])):
        depth[n["id"]] = 1 + max((depth[b] for b in req[n["id"]] if b in depth), default=-1)
    return {"nodes": [{**n, "level": depth[n["id"]]} for n in nodes],
            "requires": {a: sorted(bs) for a, bs in req.items()},
            "edges": edges}


# ======================================================================
#  STANJE ZNANJA
# ======================================================================
def values_from_class(segments: list, learned_ids: list) -> dict:
    """Posle casa: za svaki ishod, koliki deo delova casa za taj ishod je ucenik usvojio."""
    learned = set(learned_ids)
    heard, got = {}, {}
    for s in segments:
        for o in s.get("outcomes") or []:
            heard[o] = heard.get(o, 0) + 1
            got[o] = got.get(o, 0) + (s.get("id") in learned)
    return {o: round(got[o] / heard[o], 2) for o in heard}


def values_from_test_graph(kg) -> dict:
    """
    Posle testa, PRIMENA Q-MATRICE kao SPARQL upit:
        ucenik <- odUcenika - odgovor - naPitanje -> pitanje - proveravaIshod -> ishod
    {'student_beginner': {'O1': 0.5, 'O2': 1.0}}
    """
    out = {}
    for r in kg.query("""
        SELECT ?u ?ishod (AVG(?poeni) / 2 AS ?uspeh) WHERE {
          ?o :odUcenika ?u ; :naPitanje ?p ; :poeni ?poeni .
          ?p :proveravaIshod ?ishod .
        } GROUP BY ?u ?ishod"""):
        out.setdefault(graph_context._id(r["u"], "Ucenik_"), {})[graph_context._id(r["ishod"], "Ishod_")] = \
            round(float(r["uspeh"]), 2)
    return out


def values_from_test_results(questions: list, grades: dict) -> dict:
    """Isto kao values_from_test_graph, ali bez grafa (iz rezultata agenata)."""
    outcome_of = {q.get("id"): q.get("outcome") for q in questions}
    sums = {}
    for sid, g in grades.items():
        for p in g.get("points", []):
            o = outcome_of.get(p.get("question_id")) if isinstance(p, dict) else None
            if o:
                s = sums.setdefault(sid, {}).setdefault(o, [0, 0])
                s[0] += min(2, max(0, int(p.get("points", 0))))
                s[1] += 2
    return {sid: {o: round(a / b, 2) for o, (a, b) in per.items()} for sid, per in sums.items()}


def analyze(values: dict, structure: dict) -> dict:
    """
    values: {"O1": 0.8, "O2": 0.3}  (ishod bez dokaza se ne navodi)
    Vraca stanje znanja jednog ucenika:
        mastered      - savladani ishodi (STANJE ZNANJA)
        fringe        - spoljna ivica: sledece za ucenje
        inconsistent  - savladan bez savladanih preduslova
        missing       - za nesavladan ishod van ivice: koji preduslovi nedostaju
    """
    req = structure["requires"]
    ids = [n["id"] for n in structure["nodes"]] or list(values)
    mastered = [o for o in ids if (values.get(o) or 0) >= MASTERY]
    ms = set(mastered)
    fringe = [o for o in ids if o not in ms and all(b in ms for b in req.get(o, []))]
    inconsistent = [{"outcome": o, "missing": [b for b in req.get(o, []) if b not in ms]}
                    for o in mastered if any(b not in ms for b in req.get(o, []))]
    missing = {o: [b for b in req.get(o, []) if b not in ms]
               for o in ids if o not in ms and o not in fringe}
    return {"values": {o: values[o] for o in ids if o in values},
            "mastered": mastered, "fringe": fringe,
            "inconsistent": inconsistent, "missing": missing}


def ordered_outcomes(structure: dict) -> list:
    """Ishodi redom po preduslovima (prvo oni bez preduslova). Prvih k uvek cini ispravno stanje znanja."""
    return [n["id"] for n in sorted(structure["nodes"],
                                    key=lambda n: (n.get("level", 0), n.get("unit") or 0, n["id"]))]


def values_from_prior(prior_outcomes: list, structure: dict) -> dict:
    """Predznanje kao procene: 1.0 za ishode koje zna pre casa, 0.0 za ostale."""
    known = set(prior_outcomes)
    return {o: 1.0 if o in known else 0.0 for o in ordered_outcomes(structure)}


def combine(*values: dict) -> dict:
    """Predznanje i cas se tretiraju isto: za svaki ishod uzima se veca procena."""
    out = {}
    for v in values:
        for o, x in v.items():
            out[o] = max(out.get(o, 0.0), x)
    return out
