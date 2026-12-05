"""
Agent za optimizaciju (Optimizer Agent).

Pravi PRIMEDBE ZA DORADU koje u sledecem prolazu citaju agenti za lekcije i zadatke.

CILJANA DORADA - ne dorađuje se "sve naslepo", nego tacno ishodi sa kojima je problem:
  1. prekrsena pravila iz GRAFA ZNANJA (agent za evaluaciju kurikuluma),
     npr. "Ishod O3 je slabo ostvaren (uspeh 17%)"
  2. ishodi koje VECINA RAZREDA NIJE SAVLADALA - iz STANJA ZNANJA ucenika
     (agent za adaptivno prilagodjavanje: weak_outcomes, plans)
  Za svaki takav ishod: uspeh razreda, koliko ucenika ga je savladalo i konkretno uputstvo.

Uz to, kao i ranije:
  - ako je ocena kvaliteta ispod praga: komentari ocenjivaca za slabije ucenike,
  - primedbe provere materijala (material_quality_check).
"""
from agents import graph_context

WEAK_RULE = "ishod_slabo_ostvaren"


def run(data: dict) -> dict:
    inp = data["inputs"]
    kg = data.get("kg")
    score = (inp.get("quality_evaluator") or {}).get("score", 100)
    threshold = data["settings"].get("quality_threshold", 75)
    grades = (inp.get("answer_grader") or {}).get("grades", {})
    violations = (inp.get("curriculum_evaluation") or {}).get("violations", [])
    adapt = inp.get("adaptive_adjustment") or {}
    success = {d["outcome"]: d.get("success") for d in (inp.get("objective_achievement") or {}).get("details", [])}
    text = {o["id"]: o["text"] for o in graph_context.outcomes(kg)} if kg else {}

    # --- 1) + 2) ciljani ishodi: iz pravila grafa i iz stanja znanja ---
    focus = {}
    for v in violations:
        if v.get("pravilo") == WEAK_RULE and v.get("cvor"):
            oid = v["cvor"].removeprefix(":Ishod_")
            focus.setdefault(oid, set()).add("pravilo grafa: slabo ostvaren na testu")
    for oid in adapt.get("weak_outcomes", []):
        focus.setdefault(oid, set()).add("stanje znanja: vecina ucenika ga nije savladala")

    plans = adapt.get("plans", {})
    focus_outcomes = []
    for oid in sorted(focus):
        mastered = sum(oid in p.get("savladano", []) for p in plans.values())
        focus_outcomes.append({
            "outcome": oid, "text": text.get(oid, ""), "success": success.get(oid),
            "mastered_by": f"{mastered}/{len(plans)}" if plans else None,
            "reasons": sorted(focus[oid]),
        })

    corrections = []
    for f in focus_outcomes:
        uspeh = "" if f["success"] is None else f", uspeh razreda na testu {round(f['success'] * 100)}%"
        savladalo = f", savladalo ucenika {f['mastered_by']}" if f["mastered_by"] else ""
        naziv = f" ({f['text']})" if f["text"] else ""
        corrections.append(
            f"CILJANA DORADA ishoda {f['outcome']}{naziv}{uspeh}{savladalo}. "
            f"Doradi lekciju i zadatke za OVAJ ishod: jednostavnije objasnjenje, jos jedan reseni primer "
            f"korak po korak i proveri da su preduslovi objasnjeni. Ostale ishode ne menjaj bez potrebe.")
    # ostala prekrsena pravila grafa (npr. ishod bez pitanja) - njihova poruka je vec konkretna
    corrections += [v["poruka"] for v in violations
                    if v.get("pravilo") != WEAK_RULE and v.get("poruka") and v.get("vrsta") != "informativno"]

    # --- kao ranije ---
    if score < threshold:
        corrections += [f"{sid}: {g.get('comment')}" for sid, g in grades.items()
                        if isinstance(g, dict) and g.get("score", 100) < threshold]
        corrections.append("Pojednostaviti objasnjenja i dodati vise konkretnih primera za slabije ucenike.")
    corrections += (inp.get("material_quality_check") or {}).get("issues", [])

    for f in focus_outcomes:
        print(f"      [optimizacija] ciljana dorada: {f['outcome']} ({'; '.join(f['reasons'])})")
    return {"corrections": corrections, "focus_outcomes": focus_outcomes,
            "message": (f"Ciljana dorada ishoda: {', '.join(f['outcome'] for f in focus_outcomes)}"
                        if focus_outcomes else "Nema ishoda za ciljanu doradu.")}
