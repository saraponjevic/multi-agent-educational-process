"""Pomocne funkcije koje koristi vise agenata."""


def hello(data: dict, who: str, **extra) -> dict:
    """Vraca standardan hello world odgovor + spisak od koga je agent dobio ulaz."""
    return {
        "message": f"Zdravo, ja sam {who}.",
        "received_from": list(data.get("inputs", {}).keys()),
        **extra,
    }


def lessons_brief(lessons: list, full_lessons: list | None = None,
                  keep=("objasnjenje", "reseni_primer", "kod"), max_chars: int = 2200) -> list:
    """
    SKRACENE lekcije za prompt (besplatni LLM nalozi imaju limit tokena po zahtevu):
    zadrzava naslov, jedinicu, teme, ishode i samo bitne delove (objasnjenje, reseni primer, kod).

    lessons       - lekcije iz grafa (imaju ishode i teme) ili od agenta za lekcije
    full_lessons  - lekcije od agenta za lekcije (imaju delove 'sections'); ako ih nema, koristi se 'text'
    """
    sections = {l.get("unit"): l.get("sections", []) for l in (full_lessons or lessons)}
    out = []
    for l in lessons:
        secs = [s for s in sections.get(l.get("unit"), []) if isinstance(s, dict) and s.get("type") in keep]
        content = "\n\n".join(f"[{s.get('type')}] {s.get('content', '')}" for s in secs) or str(l.get("text", ""))
        if len(content) > max_chars:
            content = content[:max_chars] + " ..."
        out.append({k: l.get(k) for k in ("unit", "title", "topics", "outcomes") if l.get(k)} | {"content": content})
    return out


def uses_code(course: dict) -> bool:
    """Da li oblast kursa koristi programski kod (odlucuje agent za analizu potreba; rucni kurs = da)."""
    return course.get("uses_code", True) is not False


def scope_text(course: dict) -> str:
    """
    Tekst za prompt: OBUHVAT kursa koji je zadao korisnik (polja "sta ulazi" / "sta ne ulazi").
    Prazno ako korisnik nije zadao obuhvat. Isti tekst dobijaju svi agenti koji prave sadrzaj.
    """
    scope = course.get("scope") or {}
    lines = []
    if scope.get("include"):
        lines.append("- OBAVEZNO obradi: " + "; ".join(scope["include"]))
    if scope.get("exclude"):
        lines.append("- NE obradjuj (van obuhvata, ni kao dodatak ili primer): " + "; ".join(scope["exclude"]))
    if not lines:
        return ""
    return "OBUHVAT KURSA (zadao korisnik - obavezno postuj, ne siri temu van ovoga):\n" + "\n".join(lines)


def given_note(course: dict, field: str) -> str:
    """' (zadao korisnik - ne menjaj)' ako je korisnik sam popunio ovo polje ulaza."""
    return " (zadao korisnik - ne menjaj)" if field in (course.get("user_given") or []) else ""


def course_context(course: dict) -> str:
    """
    Tekst za prompt: OBLAST, STUDIJA SLUCAJA i OGRANICENJA kursa.
    Pravi ih agent za analizu potreba (Faza 1) za bilo koju temu, ili su rucno zadati u course.yaml
    (material_source: manual). Isti tekst dobijaju lekcije, zadaci i test - zato pricaju o istom primeru.
    """
    lines = []
    if course.get("domain"):
        lines.append(f"OBLAST: {course['domain']}")
    if scope_text(course):
        lines.append(scope_text(course))
    if not uses_code(course):
        lines.append("Ova oblast NE koristi programiranje - bez programskog koda u materijalima.")
    if course.get("case_study"):
        lines.append("STUDIJA SLUCAJA (koristi je kao primer kroz ceo kurs):\n" + str(course["case_study"]).strip())
    else:
        lines.append("Izaberi JEDAN konkretan, realan primer iz ove oblasti i koristi ga kroz ceo kurs.")
    if course.get("constraints"):
        lines.append("OGRANICENJA (obavezno postuj):\n" + "\n".join(f"- {c}" for c in course["constraints"]))
    return "\n\n".join(lines)
