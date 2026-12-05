"""
Agent za analizu predznanja.                     *** KLJUCNI AGENT (LLM) ***

Ulaz:  tema, oblast i ciljna grupa (dopunio ih je agent za analizu potreba)
Izlaz: {"prerequisites": ["..."],                 - sta kurs pretpostavlja da publika zna
        "levels": {"beginner": ["..."], "intermediate": [...], "advanced": [...]}}
                                                  - TIPICNO predznanje slabijeg / prosecnog / boljeg
                                                    ucenika IZ OVE OBLASTI (koristi generator ucenika)
Ranije je predznanje bilo zakucano (Python, scikit-learn...) - sada zavisi od oblasti.
"""
from agents.common import scope_text
from engine.llm import ask_json

SYSTEM = (
    "Ti si nastavnik koji dobro poznaje svoju publiku. Procenjujes sta ucenici realno znaju "
    "PRE pocetka kursa i koliko se u tome razlikuju slabiji i bolji ucenici."
)

LEVELS = ("beginner", "intermediate", "advanced")


def run(data: dict) -> dict:
    course = data["course"]
    user = f"""Kurs: {course['topic']}
Oblast: {course.get('domain') or '(odredi sam)'}
Ciljna grupa: {course.get('target_group', '')}
{scope_text(course)}

1. "prerequisites": 3-5 stvari koje kurs PRETPOSTAVLJA da publika vec zna (preduslovi iz ranijeg skolovanja).
2. "levels": tipicno predznanje IZ OVE OBLASTI za tri nivoa ucenika iz ove publike, po 2-4 kratke stavke:
   beginner = slabiji ucenik (zna samo deo preduslova), intermediate = prosecan (zna vecinu preduslova),
   advanced = bolji (zna sve preduslove sigurno i povezuje ih).
   VAZNO: NE navodi gradivo SAME TEME kursa ("{course['topic']}") - to sto ucenik unapred zna iz teme
   kursa sistem dodeljuje posebno. Ovde ide samo ono sto se uci PRE ovog kursa.
Pisi na jeziku: {course['language']}.
Vrati JSON:
{{"prerequisites": ["..."], "levels": {{"beginner": ["..."], "intermediate": ["..."], "advanced": ["..."]}}}}"""

    fallback = {
        "prerequisites": ["osnovni pojmovi iz ranijeg skolovanja", "citanje tabela", "osnovna aritmetika"],
        "levels": {"beginner": ["osnovna aritmetika"],
                   "intermediate": ["osnovna aritmetika", "osnovni pojmovi oblasti"],
                   "advanced": ["osnovni pojmovi oblasti", "samostalno resavao jednostavne zadatke iz oblasti"]},
    }
    result = ask_json(SYSTEM, user, fallback)
    levels = result.get("levels") if isinstance(result.get("levels"), dict) else {}
    return {"prerequisites": result.get("prerequisites", []),
            "levels": {lv: list(levels.get(lv) or []) for lv in LEVELS},
            "_source": result.get("_source")}
