"""
PRAZNA TABELA ZA RUCNU EVALUACIJU AGENATA (za studije slucaja).

    python make_evaluation_sheet.py               -> napravi ../docs/evaluacija-agenata.md
    python make_evaluation_sheet.py --force       -> napravi ponovo (BRISE ono sto je vec popunjeno!)

Spisak agenata, aktivnosti i modela ucenika cita iz config/agents.yaml, a TIP svakog agenta iz njegovog koda:
    hello world  - kod nosi oznaku "STATUS: hello world" (jos nije implementiran) -> red je vec popunjen
    LLM          - agent pita jezicki model (ask_json)
    kod          - pravi agent bez LLM-a (pravila, racun, graf)
Za svakog implementiranog agenta dodaje kontrolna pitanja (da/ne) po kojima se daje ocena 1-5.
Tabelu popunjava COVEK - skripta samo pravi kostur.
"""
import argparse
import sys
from datetime import date
from pathlib import Path

import yaml

ROOT = Path(__file__).parent
OUT = ROOT.parent / "docs" / "evaluacija-agenata.md"
CASES = ("Istorija", "Biologija", "Hemija")

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# Gde se u rezultatima pokretanja vidi rad agenata pojedine faze (output/materijali_<vreme>/)
WHERE = {
    "curriculum_design": "kurikulum.md, izvestaj.md (odeljak 0)",
    "content_creation": "lekcije.md, zadaci.md",
    "teaching": "platforma: snimak pokretanja (ucionica), izvestaj.md",
    "evaluation": "test.md, izvestaj.md",
}

# Kontrolna pitanja (da/ne). Ocena: 5 = sve DA, upotrebljivo bez izmena; 3 = 1-2 problema; 1 = netacno / neupotrebljivo.
QUESTIONS = {
    "needs_analysis": ["Poštuje polja koja sam zadala (ne menja ih)?", "Potrebe su realne za taj uzrast?",
                       "Studija slučaja je tačna, konkretna i unutar obuhvata?", "Ograničenja imaju smisla za oblast?"],
    "prior_knowledge_analysis": ["Predznanje je realno za taj razred?", "Ne navodi gradivo same teme kao predznanje?",
                                 "Razlika između slabijeg, prosečnog i boljeg učenika ima smisla?"],
    "existing_curricula_analysis": ["Izvor je jasno označen (dokument / znanje modela)?",
                                    "Ishodi i sadržaji odgovaraju programu za taj razred (proveri u udžbeniku/programu)?",
                                    "Ne izmišlja nazive programa i dokumenata?",
                                    "Upozorenja o obuhvatu su opravdana?"],
    "student_generator": ["Učenici su raznorodni i realni za tu publiku?", "Udeo slabijih/prosečnih/boljih je poštovan?"],
    "competency_identification": ["Kompetencije su šire od ishoda, a uže od cele oblasti?",
                                  "Svaka potreba je pokrivena?", "Primerene su uzrastu i broju časova?"],
    "learning_outcomes": ["Ishodi su merljivi (aktivni glagol)?", "Primereni su razredu?",
                          "Svi su unutar obuhvata (ništa iz \"ne ulazi\")?", "Preduslovi među ishodima imaju smisla?"],
    "curriculum_structure": ["Svaki ishod je pokriven?", "Redosled poštuje preduslove?", "Staje u zadati broj časova?"],
    "achievement_indicators": ["Pokazatelji su konkretni (šta učenik pokazuje)?", "Odgovaraju ishodima?"],
    "curriculum_validation": ["Pronađeni problemi su stvarni problemi?", "Promaklo mu je nešto očigledno?"],
    "lesson_generator": ["Činjenično tačno?", "Primereno uzrastu (jezik, dužina, složenost)?",
                         "Prati ishode i studiju slučaja?", "Ne izlazi van obuhvata?"],
    "example_generator": ["Primeri su tačni?", "Odgovaraju oblasti i uzrastu?"],
    "exercise_generator": ["Rešenja su tačna?", "Vrsta zadataka odgovara oblasti (nema veštačkog računa)?",
                           "Težina odgovara uzrastu?", "Zadaci su unutar obuhvata?"],
    "exercise_solver": ["Kad se ne slaže sa rešenjem, da li je stvarno greška u zadatku?"],
    "material_quality_check": ["Primedbe su opravdane?", "Promaklo mu je nešto očigledno?"],
    "formatting_export": ["Dokumenti su pregledni i potpuni?"],
    "teacher": ["Delovi časa su logičnim redom?", "Objašnjenja su primerena uzrastu?", "Pokriva celu lekciju?"],
    "knowledge_state": ["Procena znanja odgovara onome što je učenik stvarno usvojio?"],
    "test_generator": ["Svako pitanje proverava neki ishod?", "Tačan odgovor je zaista tačan?",
                       "Pitanja su primerena uzrastu i unutar obuhvata?"],
    "scope_check": ["Pogoci \"van obuhvata\" su stvarni (proveri citate)?",
                    "Nije prijavio pogrešne ponuđene odgovore i usputna pominjanja kao izlazak van obuhvata?",
                    "Nije propustio očigledan izlazak van obuhvata (uporedi sa svojim čitanjem materijala)?"],
    "answer_grader": ["Da li bih ja dala iste poene?", "Komentari su opravdani?"],
    "objective_achievement": ["Ostvarenost ishoda odgovara rezultatima testa?"],
    "adaptive_adjustment": ["Predlozi prilagođavanja imaju smisla?"],
    "curriculum_evaluation": ["Ocena kurikuluma je opravdana?"],
    "quality_evaluator": ["Ocena kvaliteta je opravdana?"],
    "optimizer": ["Predlozi poboljšanja su konkretni i izvodljivi?"],
    "feedback_manager": ["Odluka o doradi je opravdana?"],
    "final_report": ["Izveštaj je tačan i potpun?"],
    "_students": ["Usvajanje ima logiku (preduslovi, redosled) ili je nasumično? (vidi compare_runs: \"propušten RANIJI deo\")",
                  "Odgovori na testu odgovaraju onome što učenik \"zna\"?",
                  "Napredni ima bolji rezultat od početnika? (compare_runs: redosled po nivou)"],
    "learning": ["Usvajanje delova lekcije izgleda realno za taj nivo učenika?"],
    "test_taking": ["Odgovori učenika liče na odgovore pravih učenika tog nivoa?"],
}


def agent_type(module: str) -> str:
    source = ROOT / (module.split(":")[0].replace(".", "/") + ".py")
    if not source.exists():
        return "?"
    text = source.read_text(encoding="utf-8")
    if "STATUS: hello world" in text:
        return "hello world"
    return "LLM" if "ask_json" in text else "kod"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true", help="prepisi postojeci fajl (gubi se popunjeno!)")
    args = parser.parse_args()
    if OUT.exists() and not args.force:
        print(f"{OUT} vec postoji - ne prepisujem (da ne izgubis popunjeno). Za novi: --force")
        return

    config = yaml.safe_load((ROOT / "config" / "agents.yaml").read_text(encoding="utf-8"))
    rows = {p["id"]: [] for p in config["phases"]}
    for a in config.get("agents") or []:
        rows[a["phase"]].append((a["id"], a["name"], agent_type(a["function"])))
    for a in config.get("activities") or []:
        rows[a["phase"]].append((a["id"], a["name"], "aktivnost (kod)"))
    student_cls = (config.get("students") or {}).get("class", "")
    rows["teaching"].append(("_students", f"Model ucenika ({student_cls.split(':')[-1]})",
                             agent_type(student_cls) + " + kod"))

    head = "| Agent | Tip | " + " | ".join(CASES) + " | Domenska zavisnost | Problem / šta mu treba |"
    sep = "|---|---|" + "---|" * len(CASES) + "---|---|"
    counts = {}
    lines = [
        "# Evaluacija agenata po studijama slučaja", "",
        f"Napravljeno: {date.today():%d.%m.%Y.} (`python make_evaluation_sheet.py`)", "",
        "## Pokretanja", "",
        "| Studija slučaja | Ulaz | Pokretanje (run_*.json) | Materijali |", "|---|---|---|---|",
        *[f"| {c} | config/cases/{c.lower()}.yaml | | |" for c in CASES], "",
        "Provera: `python check_runs.py ...` (sva tri kompletna i uporediva). "
        "Brojke: `python compare_runs.py ...` (output/poredjenje_*.md).", "",
        "## Kako se ocenjuje", "",
        "- **Ocena 1–5** po oblasti: 5 = na sva kontrolna pitanja DA, upotrebljivo bez izmena; "
        "3 = upotrebljivo, ali 1–2 problema; 1 = netačno, van teme ili neupotrebljivo.",
        "- Uz ocenu **jedna rečenica zašto** (npr. \"3 – zadatak 2 ima pogrešno rešenje\").",
        "- **Domenska zavisnost**: niska (ocene slične u sve tri oblasti) / visoka (ocene jako različite).",
        "- **Problem / šta mu treba**: npr. izvor znanja (udžbenik, RAG), tipovi zadataka po oblasti, bolji model.",
        "- Hello world agenti su već upisani: nisu implementirani, pa se ne ocenjuju.", "",
    ]
    for phase in config["phases"]:
        pid = phase["id"]
        lines += [f"## {phase['name']}", "", f"Gde gledam: {WHERE.get(pid, '-')}", "", head, sep]
        for aid, name, kind in rows[pid]:
            counts[kind] = counts.get(kind, 0) + 1
            if kind == "hello world":
                lines.append(f"| {name} | hello world | – | – | – | – | nije implementiran |")
            else:
                lines.append(f"| {name} | {kind} |" + " |" * len(CASES) + " | |")
        checked = [(name, QUESTIONS.get(aid)) for aid, name, kind in rows[pid] if kind != "hello world"]
        lines += ["", "<details><summary>Kontrolna pitanja</summary>", ""]
        for name, qs in checked:
            lines.append(f"- **{name}**: " + " · ".join(qs or ["Rezultat je tačan i upotrebljiv?"]))
        lines += ["", "</details>", "", f"**Zaključak za fazu:** ", ""]

    lines += [
        "## Zaključci", "",
        "- **Agenti koji rade dobro u sve tri oblasti (domenski nezavisni):** ",
        "- **Agenti koji zavise od domena i šta im treba:** ",
        "- **Obuhvat (da li je nešto iz \"ne ulazi\" procurelo):** ",
        "- **Model učenika:** ",
        "- **Prioritet za zamenu / poboljšanje:** ", "",
    ]
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Napravljeno: {OUT}")
    print("Tipovi: " + ", ".join(f"{k}: {v}" for k, v in sorted(counts.items())))


if __name__ == "__main__":
    main()
