"""
Agent za identifikaciju kompetencija.            *** KLJUCNI AGENT (LLM) ***

Ulaz:  tema, oblast, ciljna grupa, studija slucaja i ogranicenja (dopunio ih je agent za analizu potreba),
       obrazovne potrebe (needs) iz analize potreba,
       opciono: rezultat analize postojecih kurikuluma (koristi se samo ako nije hello world)
Izlaz: {"competencies": [{"id": "K1", "text": "...", "type": "predmetna|medjupredmetna",
                          "needs": [1, 3]}]}
Graf:  Kurs --imaKompetenciju--> Kompetencija        (vidi write_graph na dnu)

STA JE KOMPETENCIJA (a sta ishod):
  Kompetencija je SIRA sposobnost (znanje + vestina + stav) koju kurs razvija - odgovara na pitanje
  "sta ucenik UME da radi u oblasti". Ishod (sledeci agent) je USKI, MERLJIV korak ka kompetenciji.
  Zato kompetencija ne sme biti ni preuska (to je ishod), ni preopsta ("razume hemiju").

ZASTO JE BITAN:
  Ranije je agent vracao iste dve kompetencije za svaki kurs ("K1: razume osnovne pojmove"...),
  pa je vrh grafa (Kurs -> Kompetencija -> Ishod) bio isti za hemiju i istoriju.
  Sada kompetencije zavise od oblasti i potreba, a svaka je vezana za potrebe koje pokriva.
"""
from agents.common import course_context
from engine.llm import ask_json, to_text

SYSTEM = (
    "Ti si strucnjak za dizajn kurikuluma zasnovanog na kompetencijama. Iz obrazovnih potreba "
    "izvodis kompetencije: sire sposobnosti (znanje + vestina + stav) koje ucenik razvija kroz kurs, "
    "primerene uzrastu publike i obimu kursa."
)

TYPES = ("predmetna", "medjupredmetna")
MAX_COMPETENCIES = 5


def run(data: dict) -> dict:
    course = data["course"]
    needs_result = data["inputs"].get("needs_analysis") or {}
    needs = needs_result.get("needs") or []
    units = course.get("num_units", 2)
    count = "2-3" if units <= 2 else "3-4" if units <= 4 else "3-5"

    reference = _reference(data["inputs"].get("existing_curricula_analysis"))
    reference_text = (f"Analiza postojecih kurikuluma (osloni se na nju gde je primenljivo):\n{to_text(reference)}\n"
                      if reference else "")

    user = f"""Kurs: {course['topic']}
Ciljna grupa: {course.get('target_group', '')}
Broj nastavnih jedinica (casova po 45 min): {units}
Zahtevi: {course.get('requirements') or '(nema)'}
{course_context(course)}

Obrazovne potrebe (numerisane):
{_numbered(needs)}
{reference_text}
Odredi {count} kompetencije koje ovaj kurs razvija.
Pravila:
  - Kompetencija je SIRA od nastavnog ishoda: opisuje sta ucenik UME da radi u oblasti
    (npr. "Ucenik je sposoban da prepozna i opise hemijsku promenu u svakodnevnom zivotu"),
    a NE jednu cinjenicu ("zna definiciju reakcije") i NE celu oblast ("razume hemiju").
  - Mora biti OSTVARLJIVA u {units} casa za ovu publiku i u okviru teme kursa - ne izlazi van teme.
  - Formulisi je kao: "Ucenik je sposoban da ..." (aktivan glagol, jedna sposobnost po kompetenciji).
  - Svaka potreba mora biti pokrivena bar jednom kompetencijom; "needs" = redni brojevi potreba koje pokriva.
  - "type": "predmetna" (specificna za oblast) ili "medjupredmetna" (npr. rad sa podacima, argumentovanje,
    saradnja) - najvise jedna medjupredmetna, i samo ako je prirodna za temu.
  - Poredjaj ih od osnovnije ka slozenijoj.
Pisi na jeziku: {course['language']}.
Vrati JSON:
{{"competencies": [{{"id": "K1", "text": "Ucenik je sposoban da ...", "type": "predmetna", "needs": [1]}}]}}"""

    fallback = {"competencies": [
        {"id": "K1", "text": "razume osnovne pojmove", "type": "predmetna", "needs": [1]},
        {"id": "K2", "text": "primenjuje znanje u praksi", "type": "predmetna", "needs": [2]},
    ]}
    result = ask_json(SYSTEM, user, fallback)
    return {"competencies": clean_competencies(result.get("competencies"), len(needs)),
            "_source": result.get("_source")}


def clean_competencies(items, num_needs: int) -> list:
    """
    Sredjuje odgovor modela:
      - prihvata i stari oblik "K1: tekst" (string),
      - oznake prenumerise redom K1, K2, ... (agent za ishode se poziva na njih),
      - "needs" zadrzava samo postojece redne brojeve potreba,
      - najvise MAX_COMPETENCIES kompetencija.
    """
    out = []
    for item in items if isinstance(items, list) else []:
        if isinstance(item, str):
            _, sep, text = item.partition(":")
            item = {"text": text if sep else item}
        if not isinstance(item, dict) or not str(item.get("text") or "").strip():
            continue
        needs = item.get("needs") or []
        needs = needs if isinstance(needs, list) else [needs]
        needs = [int(n) for n in needs if str(n).strip().isdigit() and 1 <= int(n) <= max(num_needs, 1)]
        kind = str(item.get("type") or "predmetna").lower()
        out.append({"id": f"K{len(out) + 1}",
                    "text": str(item["text"]).strip(),
                    "type": kind if kind in TYPES else "predmetna",
                    "needs": sorted(set(needs))})
        if len(out) == MAX_COMPETENCIES:
            break
    return out


def _numbered(needs: list) -> str:
    if not needs:
        return "(nisu zadate - izvedi ih iz teme i ciljne grupe)"
    return "\n".join(f"{i}. {n}" for i, n in enumerate(needs, start=1))


def _reference(result) -> dict | None:
    """Rezultat analize postojecih kurikuluma, bez hello world odgovora i tehnickih polja."""
    if not isinstance(result, dict) or result.get("error") or result.get("message", "").startswith("Zdravo"):
        return None
    ref = {k: v for k, v in result.items() if not k.startswith("_") and k not in ("message", "received_from")}
    return ref or None


def write_graph(result: dict, g):
    """
    GRAF:
        :Kurs :imaKompetenciju :Komp_K1 .
        :Komp_K1 a :Kompetencija ; rdfs:label "Ucenik je sposoban da ..." .
    Prihvata i stari oblik "K1: opis" (string).
    """
    for i, comp in enumerate(result.get("competencies", []), start=1):
        if isinstance(comp, str):
            cid, sep, label = comp.partition(":")
            cid, label = (cid.strip(), label.strip()) if sep else (f"K{i}", comp)
        else:
            cid, label = comp.get("id") or f"K{i}", comp.get("text", "")
        k = g.node("Kompetencija", f"Komp_{cid}", label=label)
        g.link(g.course, "imaKompetenciju", k)
