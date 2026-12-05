"""
Agent za proveru obuhvata.                       *** LLM ***

Ulaz:  obuhvat kursa (polja "sta ulazi" / "sta ne ulazi"), lekcije, zadaci i pitanja na testu
Izlaz: {"concepts": {"U1": "...", "N1": "..."},          - U = ulazi, N = ne ulazi
        "items": [{"id": "Z2", "node": "Zadatak_Z2", "kind": "zadatak",
                   "covers": ["U1"],                       - pojmovi iz "ulazi" koje obradjuje
                   "outside": [{"concept": "N1", "quote": "kratak citat"}]}],   - pojmovi iz "ne ulazi"
        "outside_total": 1, "uncovered_include": ["U3"]}
Graf:  :Lekcija_1 / :Zadatak_Z2 / :Pitanje_T3  :pokrivaPojam  :Pojam_...
       -> pravila materijal_van_obuhvata i obavezan_pojam_neobradjen (knowledge/pravila)

ZASTO: provera obuhvata brojanjem reci (compare_runs) daje lazne pogotke ("hemijske" u kursu o hemijskim
reakcijama, "metalno" kao pogresan ponudjeni odgovor). Ovaj agent SEMANTICKI odlucuje da li materijal
zaista obradjuje pojam, a graf to pamti kao vezu - pa se obuhvat proverava SPARQL pravilom za svaku oblast.
Agent NE menja materijale - samo meri (ne utice na ostale agente).
"""
from engine.llm import ask_json, to_text

SYSTEM = (
    "Ti si recenzent nastavnih materijala. Za svaki materijal utvrdjujes koje pojmove iz zadatog obuhvata "
    "kursa on zaista obradjuje. Strog si i precizan, i za svaki pojam van obuhvata navodis citat kao dokaz."
)
MAX_LESSON_CHARS = 2500
MAX_ITEM_CHARS = 500


def _short(text, limit) -> str:
    text = " ".join(str(text or "").split())
    return text if len(text) <= limit else text[:limit] + " ..."


def collect_items(inputs: dict) -> list:
    """Materijali za proveru: (kratki id za model, cvor u grafu, vrsta, tekst)."""
    items = []
    for l in (inputs.get("lesson_generator") or {}).get("lessons", []):
        items.append((f"L{l.get('unit')}", f"Lekcija_{l.get('unit')}", "lekcija",
                      _short(l.get("text"), MAX_LESSON_CHARS)))
    for e in (inputs.get("exercise_generator") or {}).get("exercises", []):
        items.append((e.get("id"), f"Zadatak_{e.get('id')}", "zadatak",
                      _short(f"{e.get('text', '')} {e.get('data') or ''} RESENJE: {e.get('solution', '')}",
                             MAX_ITEM_CHARS)))
    for q in (inputs.get("test_generator") or {}).get("questions", []):
        options = " ".join(q.get("options") or [])
        items.append((q.get("id"), f"Pitanje_{q.get('id')}", "pitanje",
                      _short(f"{q.get('text', '')} {options} OCEKIVANO: {q.get('expected_answer', '')}",
                             MAX_ITEM_CHARS)))
    return [i for i in items if i[0]]


def run(data: dict) -> dict:
    course = data["course"]
    scope = course.get("scope") or {}
    include, exclude = scope.get("include") or [], scope.get("exclude") or []
    if not (include or exclude):
        return {"skipped": "obuhvat nije zadat (polja 'ulazi' / 'ne ulazi')", "items": []}

    concepts = {**{f"U{i}": c for i, c in enumerate(include, 1)},
                **{f"N{i}": c for i, c in enumerate(exclude, 1)}}
    items = collect_items(data["inputs"])
    user = f"""Kurs: {course['topic']} (ciljna grupa: {course.get('target_group', '')})

POJMOVI KOJI ULAZE U KURS (U):
{chr(10).join(f'{k}: {v}' for k, v in concepts.items() if k.startswith('U')) or '-'}
POJMOVI KOJI NE ULAZE U KURS (N):
{chr(10).join(f'{k}: {v}' for k, v in concepts.items() if k.startswith('N')) or '-'}

MATERIJALI:
{chr(10).join(f'[{i}] ({kind}) {text}' for i, _, kind, text in items)}

Za SVAKI materijal odredi:
- "covers": oznake pojmova U koje materijal stvarno obradjuje (objasnjava ih ili trazi njihovo znanje).
- "outside": pojmovi N koje materijal ipak obradjuje - uci ih, koristi ih kao potrebno znanje ili trazi
  od ucenika da ih zna. Za svaki navedi kratak doslovan citat iz materijala ("quote").
  NE racuna se: pojam pomenut samo kao POGRESAN ponudjeni odgovor, kao suprotnost ("bez formula"),
  ili usputno ime bez ikakvog objasnjenja.
Navedi sve materijale, i one bez pogodaka (prazni spiskovi).
Vrati JSON:
{{"items": [{{"id": "L1", "covers": ["U1"], "outside": [{{"concept": "N1", "quote": "..."}}]}}]}}"""

    fallback = {"items": [{"id": i, "covers": [], "outside": []} for i, *_ in items]}
    result = ask_json(SYSTEM, user, fallback)

    node_of = {i: (node, kind) for i, node, kind, _ in items}
    out_items = []
    for r in result.get("items") or []:
        if not isinstance(r, dict) or r.get("id") not in node_of:
            continue
        node, kind = node_of[r["id"]]
        covers = [c for c in r.get("covers") or [] if str(c) in concepts and str(c).startswith("U")]
        outside = [o for o in r.get("outside") or []
                   if isinstance(o, dict) and str(o.get("concept")) in concepts and str(o["concept"]).startswith("N")]
        out_items.append({"id": r["id"], "node": node, "kind": kind, "covers": covers,
                          "outside": [{"concept": o["concept"], "quote": str(o.get("quote") or "")}
                                      for o in outside]})
    covered = {c for it in out_items if it["kind"] == "lekcija" for c in it["covers"]}
    return {
        "concepts": concepts,
        "items": out_items,
        "outside_total": sum(len(it["outside"]) for it in out_items),
        "uncovered_include": [k for k in concepts if k.startswith("U") and k not in covered],
        "_source": result.get("_source"),
    }


def write_graph(result: dict, g):
    """:Zadatak_Z2 :pokrivaPojam :Pojam_<tekst pojma> .   (cvor pojma pravi engine iz obuhvata kursa)"""
    concepts = result.get("concepts") or {}
    for it in result.get("items") or []:
        node = g.ref(it["node"])
        for cid in [*it.get("covers", []), *(o["concept"] for o in it.get("outside", []))]:
            if cid in concepts:
                g.link(node, "pokrivaPojam", g.ref(f"Pojam_{concepts[cid]}"))
