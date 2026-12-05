"""
Agent za analizu postojecih kurikuluma.          *** KLJUCNI AGENT (LLM) ***

Ulaz:  tema, ciljna grupa (razred), predmet i obuhvat - polja koja je zadao korisnik,
       opciono: IZVOD IZ ZVANICNOG PROGRAMA (polje "curriculum_source": tekst ili putanja do .txt/.md fajla)
Izlaz: {"source": "dokument" | "znanje modela",
        "source_name": "...",                     - naziv izvora (samo ako je dat dokument)
        "outcomes": ["..."],                      - ishodi koje program predvidja za ovu temu i uzrast
        "key_content": ["..."],                   - kljucni pojmovi / sadrzaji teme na ovom uzrastu
        "not_at_this_level": ["..."],             - sta se uci KASNIJE (pomaze da se kurs ne siri)
        "scope_warnings": ["..."],                - neslaganje zadatog obuhvata sa programom
        "notes": "..."}
Koriste ga: agent za kompetencije (requires) i agent za ishode (optional).

DVA REZIMA (zbog pouzdanosti - agent NE SME da izmisli kurikulum):
  1. "dokument"      - korisnik je dao izvod iz zvanicnog programa -> agent analizira SAMO taj tekst.
  2. "znanje modela" - izvoda nema -> agent opisuje sta se TIPICNO uci na tom uzrastu, bez izmisljenih
                       naziva programa i dokumenata, i to je jasno oznaceno u izlazu (nije provereno).
Ranije je agent vracao izmisljene nazive "Kurikulum A" i "Kurikulum B" za svaku temu.
"""
from pathlib import Path

from engine.llm import ask_json

ROOT = Path(__file__).resolve().parents[2]
MAX_SOURCE_CHARS = 4000            # besplatni LLM nalozi imaju limit tokena po zahtevu

SYSTEM = (
    "Ti si strucnjak za nastavne programe i kurikulume osnovnog i srednjeg obrazovanja. "
    "Analiziras sta program predvidja za datu temu i uzrast. Nikad ne izmisljas nazive dokumenata, "
    "programa ni institucija: ako nemas dokument, govoris samo o tome sta se tipicno uci na tom uzrastu."
)


def load_source(value) -> tuple[str, str]:
    """(naziv izvora, tekst). Vrednost moze biti tekst ili putanja do .txt/.md fajla (relativno na prototype/)."""
    text = str(value or "").strip()
    if not text:
        return "", ""
    if text.lower().endswith((".txt", ".md")) and "\n" not in text:
        path = (ROOT / text) if not Path(text).is_absolute() else Path(text)
        if path.exists():
            return path.name, path.read_text(encoding="utf-8").strip()
        raise FileNotFoundError(f"curriculum_source: fajl ne postoji: {path}")
    return "izvod koji je dao korisnik", text


def run(data: dict) -> dict:
    course = data["course"]
    source_name, source = load_source(course.get("curriculum_source"))
    if len(source) > MAX_SOURCE_CHARS:
        source = source[:MAX_SOURCE_CHARS] + "\n[... skraceno ...]"

    if source:
        task = f"""IZVOD IZ NASTAVNOG PROGRAMA ({source_name}):
\"\"\"
{source}
\"\"\"

Analiziraj ISKLJUCIVO ovaj izvod. Ne dodaji nista sto u njemu ne pise.
Ako izvod ne pominje nesto od trazenog, ostavi taj spisak prazan."""
    else:
        task = """Nemas zvanicni dokument. Opisi sta se TIPICNO uci iz ove teme na ovom uzrastu,
na osnovu opsteg znanja o nastavnim programima. NE navodi nazive programa, dokumenata ni institucija.
Budi konzervativan: navedi samo ono sto je uobicajeno za ovaj uzrast."""

    # Obuhvat korisnika se ovde NE sledi nego UPOREDJUJE sa programom (zato nije scope_text "obavezno postuj"):
    # agent treba da javi ako program predvidja nesto sto obuhvat izostavlja, ili obrnuto.
    scope = course.get("scope") or {}
    scope_cmp = ""
    if scope.get("include") or scope.get("exclude"):
        scope_cmp = ("OBUHVAT KOJI JE ZADAO KORISNIK (samo za poredjenje u \"scope_warnings\" - ne menjaj zbog njega "
                     "ono sto pise u programu):\n"
                     f"- ulazi: {'; '.join(scope.get('include') or []) or '-'}\n"
                     f"- ne ulazi: {'; '.join(scope.get('exclude') or []) or '-'}")

    user = f"""Tema: {course['topic']}
Predmet / oblast: {course.get('domain') or '(nije zadat)'}
Ciljna grupa: {course.get('target_group') or '(nije zadata)'}
Broj casova: {course.get('num_units', 1)}

{task}

{scope_cmp}

Odredi:
1. "outcomes": 3-6 ishoda koje program predvidja za ovu temu i uzrast ("Ucenik ce moci da ...").
2. "key_content": kljucni pojmovi i sadrzaji teme na ovom uzrastu.
3. "not_at_this_level": sta iz ove oblasti se uci KASNIJE (u starijim razredima) i ne treba ulaziti u kurs.
4. "scope_warnings": ako je zadat obuhvat korisnika, uporedi ga sa programom: sta program predvidja za ovu
   temu a obuhvat izostavlja (ili iskljucuje), i sta obuhvat trazi a prevazilazi uzrast ili ga program nema.
   Prazan spisak ako se slazu ili obuhvat nije zadat.
5. "notes": jedna-dve recenice zapazanja.
Pisi na jeziku: {course['language']}.
Vrati JSON:
{{"outcomes": ["..."], "key_content": ["..."], "not_at_this_level": ["..."], "scope_warnings": [], "notes": "..."}}"""

    fallback = {
        "outcomes": [f"Ucenik ce moci da objasni osnovne pojmove teme '{course['topic']}'"],
        "key_content": ["osnovni pojmovi teme"],
        "not_at_this_level": ["napredni sadrzaji iz starijih razreda"],
        "scope_warnings": [],
        "notes": "(hello world) primer odgovora u mock rezimu",
    }
    result = ask_json(SYSTEM, user, fallback)
    as_list = lambda v: [str(x) for x in v] if isinstance(v, list) else ([str(v)] if v else [])  # noqa: E731
    return {
        "source": "dokument" if source else "znanje modela",
        "source_name": source_name or None,
        "outcomes": as_list(result.get("outcomes")),
        "key_content": as_list(result.get("key_content")),
        "not_at_this_level": as_list(result.get("not_at_this_level")),
        "scope_warnings": as_list(result.get("scope_warnings")),
        "notes": str(result.get("notes") or ""),
        "_source": result.get("_source"),
    }
