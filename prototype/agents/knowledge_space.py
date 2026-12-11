"""
PROSTOR ZNANJA nad nastavnim ishodima  (teorija prostora znanja, Doignon i Falmagne)

Pojmovi (vidi docs/istrazivanja/prostor-znanja.md):
    relacija preduslova - za svaki ishod: koje ishode mora znati pre njega (tranzitivno)
                          -> pravi je agent za ishode, posebno za svaki kurs ("prerequisites")
    stanje znanja       - skup ishoda koje ucenik zna; ISPRAVNO je samo ako poštuje preduslove
                          (ne moze se znati O3, a ne znati njegov preduslov O2)
    prostor znanja      - skup SVIH ispravnih stanja znanja (ovde: svi skupovi zatvoreni nadole)
    spoljna ivica       - ishodi koje ucenik SME sledece da nauci (ne zna ih, a zna sve njihove preduslove)
    unutrasnja ivica    - ishodi koje je poslednje naucio (nijedan drugi ishod koji zna ne zavisi od njih)

Sve funkcije rade nad strukturom iz agents/knowledge_model.py:
    {"nodes": [{"id": "O1", ...}], "requires": {"O3": ["O1", "O2"]}}   (requires = SVI preduslovi, tranzitivno)
Nema LLM-a - samo racun.
"""

MAX_STATES = 4096        # zastita: sa vise ishoda broj stanja brzo raste (12 ishoda bez preduslova = 4096)


def items(structure: dict) -> list:
    return [n["id"] for n in structure.get("nodes") or []]


def is_state(state, structure: dict) -> bool:
    """Da li stanje znanja poštuje preduslove (svaki ishod u stanju ima i sve svoje preduslove)."""
    s = set(state)
    req = structure.get("requires") or {}
    return all(set(req.get(o, [])) <= s for o in s)


def closure_down(candidate, structure: dict) -> set:
    """
    Najvece ISPRAVNO stanje unutar `candidate`: izbacuje ishode ciji preduslovi nisu svi u stanju
    (ponavlja dok se nista ne menja). Tako stanje ucenika uvek ostaje u prostoru znanja.
    """
    req = structure.get("requires") or {}
    s = set(candidate)
    changed = True
    while changed:
        changed = False
        for o in list(s):
            if not set(req.get(o, [])) <= s:
                s.discard(o)
                changed = True
    return s


def outer_fringe(state, structure: dict) -> list:
    """Spoljna ivica: ishodi koje ucenik ne zna, a zna sve njihove preduslove (sme sledece da ih nauci)."""
    s = set(state)
    req = structure.get("requires") or {}
    return [o for o in items(structure) if o not in s and set(req.get(o, [])) <= s]


def inner_fringe(state, structure: dict) -> list:
    """Unutrasnja ivica: ishodi iz stanja od kojih ne zavisi nijedan drugi ishod iz stanja."""
    s = set(state)
    req = structure.get("requires") or {}
    return [o for o in items(structure) if o in s and not any(o in req.get(x, []) for x in s if x != o)]


def all_states(structure: dict, limit: int = MAX_STATES) -> tuple[list, bool]:
    """
    Svi ispravni skupovi (prostor znanja), od praznog stanja ka punom: iz svakog stanja se ide dalje
    dodavanjem po jednog ishoda iz spoljne ivice. Vraca (stanja, skraceno?).
    """
    start = frozenset()
    seen, queue = {start}, [start]
    while queue:
        s = queue.pop(0)
        for o in outer_fringe(s, structure):
            t = s | {o}
            if t not in seen:
                if len(seen) >= limit:
                    return sorted(seen, key=lambda x: (len(x), sorted(x))), True
                seen.add(t)
                queue.append(t)
    return sorted(seen, key=lambda x: (len(x), sorted(x))), False


def describe(structure: dict) -> dict:
    """Kratak opis prostora znanja za izvestaj / poredjenje pokretanja."""
    states, truncated = all_states(structure)
    req = structure.get("requires") or {}
    return {
        "items": len(items(structure)),
        "states": len(states),
        "states_truncated": truncated,
        "max_states": 2 ** len(items(structure)),   # koliko bi ih bilo da nema nijednog preduslova
        "prerequisite_pairs": sum(len(v) for v in req.values()),
        "example_states": [sorted(s) for s in states[:6]],
    }


def check_order(structure: dict, segments: list) -> list:
    """
    Provera smisla redosleda (bez LLM-a): da li nastavnik na casu predaje ishod PRE njegovog preduslova.
    Vraca listu problema: [{"outcome": "O3", "prerequisite": "O2", "msg": "..."}].
    Ishod koji se uopste ne predaje na casu takodje je problem (ne moze se nauciti).
    """
    first = {}
    for i, s in enumerate(segments or []):
        for o in (s or {}).get("outcomes") or []:
            first.setdefault(o, i)
    req = structure.get("requires") or {}
    problems = []
    for o in items(structure):
        if o not in first:
            problems.append({"outcome": o, "prerequisite": None,
                             "msg": f"ishod {o} se ne predaje ni u jednom delu casa"})
            continue
        for p in req.get(o, []):
            if p in first and first[p] > first[o]:
                problems.append({"outcome": o, "prerequisite": p,
                                 "msg": f"ishod {o} se predaje pre svog preduslova {p}"})
    return problems


def segment_predecessors(segments: list) -> dict:
    """
    {deo: [raniji delovi istog ishoda na koje se nadovezuje]} - za svaki ishod dela POSLEDNJI raniji deo
    za taj ishod (npr. korak 3 -> korak 2). Isto pravilo koristi i graf (:zahtevaDeo).
    """
    last, out = {}, {}
    for s in segments or []:
        if not isinstance(s, dict) or not s.get("id"):
            continue
        prev = set()
        for o in s.get("outcomes") or []:
            if o in last:
                prev.add(last[o])
            last[o] = s["id"]
        out[s["id"]] = sorted(prev)
    return out
