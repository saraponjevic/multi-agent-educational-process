"""
Agent za evaluaciju kvaliteta (Evaluator Agent).           (bez LLM-a)

Ranije: ocena kvaliteta = SAMO prosek ucenika na testu - nije gledala materijale, pa je kurs sa netacnim
cinjenicama mogao da dobije najvisu ocenu (prva evaluacija: istorija 76.6).
Sada ocena ima DVA DELA (tezine u config/agents.yaml -> settings.quality_weights):

    ucenje      = prosek ucenika na testu (0-100)
    materijali  = 100 - kazneni poeni za probleme u materijalima (najmanje 0):
                    - problem koji je nasao EVALUATOR LEKCIJE: cinjenica -15, uzrast / obuhvat / logika -10
                    - problem koji je nasao EVALUATOR KURIKULUMA (studija slucaja, ishodi): cinjenica -15, ostalo -10
                    - primedba PROVERE KVALITETA (npr. ishod bez zadatka, zadatak bez resenja): -10
    ocena       = tezina_ucenja x ucenje + tezina_materijala x materijali

U mock rezimu (nema pravog LLM-a): demo ocena - prvi prolaz 60, posle dorade 90 (da se vidi povratna sprega).
"""
from agents.common import hello

PENALTY = {"cinjenica": 15, "uzrast": 10, "obuhvat": 10, "logika": 10}
PENALTY_STRUCTURE = 10


def run(data: dict) -> dict:
    inp = data["inputs"]
    grader = inp.get("answer_grader") or {}
    if not (str(grader.get("_source", "")).startswith("llm") and grader.get("average") is not None):
        score = 60 if data["iteration"] == 0 else 90
        return hello(data, "agent za evaluaciju kvaliteta (Evaluator)", score=score, basis="demo ocena (mock rezim)")

    weights = data["settings"].get("quality_weights") or {"learning": 0.5, "materials": 0.5}
    learning = float(grader["average"])
    evaluator_issues = (inp.get("lesson_evaluator") or {}).get("issues", [])
    quality_issues = (inp.get("material_quality_check") or {}).get("issues", [])
    structural = max(0, len(quality_issues) - len(evaluator_issues))   # primedbe kvaliteta koje nisu od evaluatora
    curriculum_issues = (inp.get("curriculum_evaluator") or {}).get("issues", [])
    penalty = (sum(PENALTY.get(i.get("type"), 10) for i in evaluator_issues)
               + sum(PENALTY.get(i.get("type"), 10) for i in curriculum_issues)
               + PENALTY_STRUCTURE * structural)
    materials = max(0.0, 100.0 - penalty)
    total = weights.get("learning", 0.5) + weights.get("materials", 0.5) or 1.0
    score = round((weights.get("learning", 0.5) * learning + weights.get("materials", 0.5) * materials) / total, 1)
    return hello(data, "agent za evaluaciju kvaliteta (Evaluator)", score=score,
                 basis="ucenje (prosek testa) + materijali (evaluatori lekcije i kurikuluma, provera kvaliteta)",
                 components={"learning": round(learning, 1), "materials": round(materials, 1),
                             "weights": weights, "penalty": penalty,
                             "evaluator_issues": len(evaluator_issues), "curriculum_issues": len(curriculum_issues),
                             "structural_issues": structural})
