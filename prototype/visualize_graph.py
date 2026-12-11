"""
VIZUALIZACIJA GRAFA ZNANJA - interaktivna HTML stranica iz sacuvanog grafa.

    python visualize_graph.py output/graf_20261211_025621.ttl       -> output/graf_20261211_025621.html
    python visualize_graph.py                                        -> za poslednje pokretanje u output/

Stranica se otvara u pregledacu (dvoklik na .html). Posle svakog novog pokretanja pravi se i automatski.
Detalji: engine/graph_view.py
"""
import sys
from pathlib import Path

from engine.graph_view import write_html

ROOT = Path(__file__).parent

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def main():
    if len(sys.argv) > 1:
        ttl = Path(sys.argv[1])
    else:
        found = sorted((ROOT / "output").glob("graf_*.ttl"))
        if not found:
            print("Nema sacuvanog grafa u output/ (pokreni prvo: python main.py ...)")
            return
        ttl = found[-1]
    out = write_html(ttl)
    print(f"Vizualizacija grafa: {out}  (otvori u pregledacu)")


if __name__ == "__main__":
    main()
