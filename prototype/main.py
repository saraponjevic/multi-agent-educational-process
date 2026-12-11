"""
GLAVNI PROGRAM - pokretanje celog sistema.

    python main.py              -> pokreni ceo nastavni proces
    python main.py --list       -> samo prikazi registrovane agente
    python main.py --graph      -> sacuvaj dijagram grafa (docs/graph.md)
    python main.py --course "Osnove SQL upita"   -> druga tema (inace se cita config/course.yaml)
    python main.py --no-kg      -> pokreni BEZ grafa znanja (kao ranije)
    python main.py --material manual     -> rucno napisan materijal iz course.yaml (za poredjenje)
    python main.py --material generated  -> materijal i ucenike prave agenti (podrazumevano)
    python main.py --course "Praistorija" --target-group "ucenici 5. razreda" --units 1 --exclude "metalno doba"
                                -> ULAZ SA POLJIMA (sve osim teme je opciono; zadato polje agenti ne menjaju)
    python main.py --input config/cases/primer_praistorija.yaml   -> ista polja iz fajla
    python main.py --course "Praistorija" --session praistorija
                                -> ako se potrosi limit, isto ovo pokreni ponovo (npr. sutra): vec dobijeni
                                   odgovori modela se citaju iz output/llm_cache/praistorija/, ne trose limit
    python compare_runs.py A.json B.json -> uporedi dva pokretanja (npr. rucni i generisani materijal)

Vizuelna platforma (pregledac):  python app.py
"""
import argparse
import sys
from pathlib import Path

import yaml

from engine import llm
from engine.orchestrator import build_main_graph
from engine.registry import AgentRegistry
from engine.simulation import run_simulation

ROOT = Path(__file__).parent

# Da Windows terminal ne pravi problem sa nasim slovima
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--course", help="tema kursa (ako se ne navede, cita se iz config/course.yaml)")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--graph", action="store_true")
    parser.add_argument("--test-llm", action="store_true", help="samo jedan probni poziv modela")
    parser.add_argument("--no-kg", action="store_true", help="bez grafa znanja")
    parser.add_argument("--material", choices=["generated", "manual"],
                        help="ko pravi studiju slucaja, ogranicenja i ucenike (inace material_source iz course.yaml)")
    parser.add_argument("--session", help="ime pokretanja; ponovno pokretanje sa istim imenom NASTAVLJA "
                                          "(vec dobijeni odgovori modela se citaju sa diska, ne trose limit)")
    # ULAZ SA POLJIMA (sve opciono; prazno polje popunjava agent za analizu potreba)
    parser.add_argument("--input", help="YAML fajl sa poljima ulaza (npr. config/cases/primer_praistorija.yaml)")
    parser.add_argument("--target-group", help="kome je kurs namenjen")
    parser.add_argument("--subject", help="predmet / oblast")
    parser.add_argument("--units", type=int, help="broj nastavnih casova")
    parser.add_argument("--include", help="sta OBAVEZNO ulazi (odvojeno zarezom)")
    parser.add_argument("--exclude", help="sta NE ulazi (odvojeno zarezom)")
    parser.add_argument("--requirements", help="dodatni zahtevi")
    parser.add_argument("--curriculum-source", help="izvod iz nastavnog programa: tekst ili putanja do .txt/.md")
    parser.add_argument("--textbook-source", help="izvod iz udzbenika za evaluator lekcije: tekst ili putanja do .txt/.md")
    args = parser.parse_args()

    if args.test_llm:
        llm.test_connection()
        return

    # 1) ENGINE: ucitaj sve agente iz config fajla
    registry = AgentRegistry(ROOT / "config" / "agents.yaml")
    registry.print_summary()
    print(llm.describe())
    if args.list:
        return

    # 2) GRAF (samo crtez) - dijagram toka sa fazama, koracima, petljama i aktivnostima
    if args.graph:
        graph = build_main_graph(registry, None)
        mermaid = graph.get_graph(xray=True).draw_mermaid()
        out = ROOT / "docs" / "graph.md"
        out.parent.mkdir(exist_ok=True)
        out.write_text("```mermaid\n" + mermaid + "\n```\n", encoding="utf-8")
        print(f"Dijagram grafa sacuvan u {out}")
        return

    # 3) POKRENI ceo nastavni proces (engine/simulation.py)
    user_input = (yaml.safe_load(Path(args.input).read_text(encoding="utf-8")) or {}) if args.input else {}
    flags = {"topic": args.course, "target_group": args.target_group, "subject": args.subject,
             "num_units": args.units, "include": args.include, "exclude": args.exclude,
             "requirements": args.requirements, "curriculum_source": args.curriculum_source,
             "textbook_source": args.textbook_source}
    user_input.update({k: v for k, v in flags.items() if v is not None})      # zastavice imaju prednost
    session = args.session or user_input.pop("session", None)
    run_simulation(use_kg=not args.no_kg, verbose=False, material=args.material,
                   session=session, user_input=user_input)


if __name__ == "__main__":
    main()
