"""
Agent generator ucenika.                         *** KLJUCNI AGENT (LLM) ***   (sugestija profesora)

Ulaz:  oblast i ciljna grupa (analiza potreba), tipicno predznanje po nivou (analiza predznanja)
Izlaz: {"students": [{"id": "student_1", "name": "Ana", "level": "beginner",
                      "description": "...", "prior_knowledge": ["..."],
                      "learning_probability": 0.47, "prior_outcomes_share": 0.0}],
        "distribution": {"beginner": 1, "intermediate": 2, "advanced": 1}}

Ranije su tri ucenika bila rucno zakucana u course.yaml (sa predznanjem iz masinskog ucenja).
Sada ih pravi ovaj agent ZA OBLAST KURSA:

  KOD odlucuje KOLIKO i KAKVIH (params u config/agents.yaml):
      count   - broj ucenika
      mix     - udeo slabijih / prosecnih / boljih (npr. 25% / 50% / 25%)
      levels  - za svaki nivo: verovatnoca usvajanja dela casa i udeo ishoda koje zna unapred
      spread  - raznorodnost unutar nivoa: verovatnoca usvajanja se nasumicno pomeri za +- spread
  LLM pravi da budu RAZNORODNI i iz OBLASTI: ime, kratak opis licnosti/nacina ucenja i
      predznanje (tekst) iz ove oblasti, uskladjeno sa nivoom.

Rezim "manual" (material_source: manual u course.yaml): ucenici se prave od rucnih profila
(student_profiles), bez LLM-a - da bi se rucni i generisani materijal mogli uporediti.

Svi ucenici koriste istu klasu (config/agents.yaml -> students.class), pa ih aktivnosti
(slusanje casa, test) dobijaju preko istog interfejsa kao ranije.
"""
import random

from engine.llm import ask_json, to_text

SYSTEM = (
    "Ti pravis realisticne, RAZNORODNE profile ucenika za simulaciju nastave. Ucenici istog nivoa "
    "se ipak razlikuju (nacin ucenja, motivacija, tipicne greske, interesovanja)."
)

LEVELS = ("beginner", "intermediate", "advanced")
DEFAULT_PARAMS = {
    "count": 3,
    "mix": {"beginner": 1 / 3, "intermediate": 1 / 3, "advanced": 1 / 3},
    "levels": {"beginner": {"learning_probability": 0.45, "prior_outcomes_share": 0.0},
               "intermediate": {"learning_probability": 0.7, "prior_outcomes_share": 0.25},
               "advanced": {"learning_probability": 0.9, "prior_outcomes_share": 0.5}},
    "spread": 0.05,
}
LEVEL_TEXT = {"beginner": "slabiji ucenik", "intermediate": "prosecan ucenik", "advanced": "bolji ucenik"}


def allocate(count: int, mix: dict) -> list:
    """Koliko ucenika kog nivoa (metoda najveceg ostatka) -> ['beginner', 'intermediate', ...]."""
    total = sum(float(mix.get(lv, 0)) for lv in LEVELS) or 1.0
    exact = {lv: count * float(mix.get(lv, 0)) / total for lv in LEVELS}
    n = {lv: int(x) for lv, x in exact.items()}
    for lv in sorted(LEVELS, key=lambda lv: exact[lv] - n[lv], reverse=True)[: count - sum(n.values())]:
        n[lv] += 1
    return [lv for lv in LEVELS for _ in range(n[lv])]


def run(data: dict) -> dict:
    course = data["course"]
    params = {**DEFAULT_PARAMS, **(data.get("params") or {})}
    levels_cfg = {lv: {**DEFAULT_PARAMS["levels"][lv], **(params["levels"].get(lv) or {})} for lv in LEVELS}

    # --- rucni rezim: profili iz course.yaml ---
    manual = course.get("student_profiles") if course.get("material_source") == "manual" else None
    if manual:
        students = [{"id": f"student_{lv}", "name": lv, "level": lv,
                     "description": (p.get("description") or "").strip(),
                     "prior_knowledge": list(p.get("prior_knowledge") or []),
                     "learning_probability": float(p.get("learning_probability", levels_cfg.get(lv, {}).get("learning_probability", 0.5))),
                     "prior_outcomes_share": float(p.get("prior_outcomes_share", 0))}
                    for lv, p in manual.items()]
        return {"students": students, "distribution": _distribution(students), "source": "manual (course.yaml)",
                "message": f"{len(students)} ucenika iz rucnih profila"}

    # --- generisanje: kod odredi nivoe, LLM ih popuni ---
    plan = allocate(int(params["count"]), params["mix"])
    slots = [{"id": f"student_{i}", "level": lv, "nivo": LEVEL_TEXT[lv]} for i, lv in enumerate(plan, 1)]
    prior = data["inputs"].get("prior_knowledge_analysis") or {}

    user = f"""Kurs: {course['topic']}
Oblast: {course.get('domain', '')}
Ciljna grupa: {course.get('target_group', '')}
Tipicno predznanje po nivou (iz analize predznanja):
{to_text(prior.get('levels') or {})}

Napravi profil za SVAKOG od ovih ucenika (isti id i nivo, istim redom):
{to_text(slots)}

Za svakog ucenika:
- "name": ime (razlicita imena),
- "description": 1-2 recenice - ko je, kako uci i kako odgovara na pitanjima
  (ucenici istog nivoa neka se RAZLIKUJU: npr. jedan nesiguran, drugi brzoplet, treci vredan ali spor),
- "prior_knowledge": 1-4 stavke sta zna IZ OVE OBLASTI pre kursa, u skladu sa nivoom
  (slabiji zna manje od tipicnog, bolji vise; NE stavljaj gradivo same teme kursa - samo ono sto se uci pre njega).
Pisi na jeziku: {course['language']}.
Vrati JSON:
{{"students": [{{"id": "student_1", "name": "...", "description": "...", "prior_knowledge": ["..."]}}]}}"""

    fallback = {"students": [{"id": s["id"], "name": f"Ucenik {i}",
                              "description": f"(hello world) {s['nivo']} u oblasti '{course['topic']}'",
                              "prior_knowledge": list((prior.get("levels") or {}).get(s["level"]) or [])}
                             for i, s in enumerate(slots, 1)]}
    result = ask_json(SYSTEM, user, fallback)
    by_id = {s.get("id"): s for s in result.get("students", []) if isinstance(s, dict)}
    llm_list = [s for s in result.get("students", []) if isinstance(s, dict)]

    seed = course.get("random_seed", 42)
    students = []
    for i, slot in enumerate(slots):
        gen = by_id.get(slot["id"]) or (llm_list[i] if i < len(llm_list) else {})
        lv = slot["level"]
        rng = random.Random(f"{seed}|{slot['id']}") if seed is not None else random.Random()
        p = levels_cfg[lv]["learning_probability"] + rng.uniform(-1, 1) * float(params.get("spread", 0))
        pk = gen.get("prior_knowledge") or []
        students.append({
            "id": slot["id"], "name": gen.get("name") or slot["id"], "level": lv,
            "description": gen.get("description") or slot["nivo"],
            "prior_knowledge": [pk] if isinstance(pk, str) else list(pk),
            "learning_probability": round(min(0.98, max(0.05, p)), 2),
            "prior_outcomes_share": float(levels_cfg[lv]["prior_outcomes_share"]),
        })
    return {"students": students, "distribution": _distribution(students), "source": "generisano",
            "message": f"{len(students)} ucenika: " + ", ".join(f"{s['name']} ({s['level']})" for s in students),
            "_source": result.get("_source")}


def _distribution(students: list) -> dict:
    out = {}
    for s in students:
        out[s["level"]] = out.get(s["level"], 0) + 1
    return out
