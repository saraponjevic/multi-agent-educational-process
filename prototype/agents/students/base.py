"""
GENERICKI INTERFEJS UCENIKA  (StudentInterface)

Ovo je "ugovor": SVAKI simulirani ucenik u sistemu mora da ume ove 3 stvari:

    1. knowledge()          -> CELA MEMORIJA ucenika (sve sto zna):
                               PREDZNANJE + ono sto je USVOJIO na casu, u ISTOM obliku
    2. receive(piece)       -> PRIMI novo znanje ("e, sad imas i ovu vestinu")
                               i odluci da li ga je usvojio
    3. take_test(questions, knowledge) -> odgovori na pitanja U SKLADU SA ZNANJEM:
                               "zna to i to, pa u skladu s tim odgovori"

Engine (aktivnosti "learn" i "take_test" u engine/activities.py) razgovara sa ucenikom
SAMO preko ove 3 funkcije. Zato se implementacija moze zameniti, a da se nista drugo ne menja:

    - agents/students/simple_student.py  -> nas GRUBO simulirani ucenik (random usvajanje)
    - neki drugi simulirani ucenik       -> nova klasa koja nasledjuje StudentInterface
                                            i u config/agents.yaml (sekcija students) promeni 'class'

DEO ZNANJA (stavka memorije) izgleda ovako:
    {"id": "S3", "unit": 1, "concept": "trening i test skup",
     "content": "Podatke delimo na ...", "outcomes": ["O2"], "source": "cas"}

PREDZNANJE I NAUCENO NA CASU SE TRETIRAJU ISTO (sugestija profesora):
    oba su stavke u istoj listi memory["known"]; razlikuju se SAMO po polju "source":
        "predznanje" - dobijeno unapred (pre casa)
        "cas"        - nastalo tokom casa (usvojen deo lekcije)
    Koje ishode zna unapred odredjuje profil (prior_outcomes_share); za te ishode ucenik
    dobija iste delove znanja koje bi inace dobio na casu.

MEMORIJA ucenika je obican recnik (JSON), da bi mogla da putuje kroz LangGraph stanje
iz faze u fazu (ucenik u fazi 4 je ISTI onaj koji je slusao cas u fazi 3).
"""
from abc import ABC, abstractmethod

PRIOR, CLASS = "predznanje", "cas"


class StudentInterface(ABC):

    def __init__(self, student_id: str, params: dict, course: dict, memory: dict | None = None):
        self.id = student_id
        self.params = params or {}
        self.course = course or {}
        self.memory = memory if memory is not None else self.initial_memory()
        if "known" not in self.memory:                       # stari format memorije (samo "learned")
            self.memory["known"] = [{**p, "source": CLASS} for p in self.memory.pop("learned", [])]
        self.memory.setdefault("missed", [])

    # ------------------------------------------------------------------
    #  MEMORIJA
    # ------------------------------------------------------------------
    def initial_memory(self) -> dict:
        """Sta ucenik zna PRE casa. Ishodi iz predznanja se dodaju u set_prior_outcomes()."""
        return {
            "background": list(self.params.get("prior_knowledge", [])),  # opsta pozadina iz profila (tekst)
            # "prior_outcomes": [...]  ishodi koje zna PRE casa - postavlja set_prior_outcomes()
            "known": [],        # CELA MEMORIJA: stavke znanja, source = "predznanje" | "cas"
            "missed": [],       # delovi lekcije koje je cuo, ali NIJE usvojio (nisu u memoriji)
        }

    def knowledge(self) -> dict:
        """1) Cela memorija: sve stavke znanja (predznanje + cas, isti oblik) i opsta pozadina."""
        return {"background": self.memory.get("background") or self.memory.get("prior_knowledge", []),
                "prior_outcomes": self.memory.get("prior_outcomes", []),
                "known": self.memory["known"]}

    def remember(self, piece: dict, source: str):
        """Dodaje stavku u memoriju (isto za predznanje i cas). Ista stavka iz istog izvora se ne duplira."""
        if any(k.get("id") == piece.get("id") and k.get("source") == source for k in self.memory["known"]):
            return
        self.memory["known"].append({**piece, "source": source})

    def set_prior_outcomes(self, ordered_outcomes: list, segments: list | None = None,
                           outcome_text: dict | None = None):
        """
        PREDZNANJE po ishodima. Ucenik unapred zna udeo 'prior_outcomes_share' svih ishoda, i to
        PRVE po redosledu preduslova - tako je predznanje ispravno stanje znanja
        (ne moze da zna ishod, a da ne zna njegove preduslove). Poziva se jednom, pre casa.

        Za svaki takav ishod u memoriju ulaze ISTI delovi znanja kao sa casa (delovi lekcije
        koji pokrivaju samo poznate ishode), sa source="predznanje". Ako nijedan deo ne pokriva
        ishod, u memoriju ide sam opis ishoda.
        """
        if "prior_outcomes" in self.memory:
            return
        share = float(self.params.get("prior_outcomes_share", 0))
        k = int(share * len(ordered_outcomes) + 0.5)
        prior = list(ordered_outcomes[:k])
        self.memory["prior_outcomes"] = prior
        known = set(prior)
        covered = set()
        for s in segments or []:
            outs = s.get("outcomes") or []
            if outs and set(outs) <= known:
                self.remember(s, PRIOR)
                covered |= set(outs)
        for o in prior:
            if o not in covered:
                text = (outcome_text or {}).get(o, o)
                self.remember({"id": f"P_{o}", "concept": text, "content": f"Umem: {text}",
                               "outcomes": [o]}, PRIOR)

    def set_knowledge_structure(self, structure: dict, segments: list | None = None):
        """
        STRUKTURA ZNANJA kursa (preduslovi medju ishodima + redosled delova casa). Aktivnost je predaje
        uceniku pre svakog dela casa. Podrazumevano se NE koristi (SimpleStudent uci "kockicom");
        koristi je ucenik zasnovan na prostoru znanja (agents/students/knowledge_space_student.py).
        """

    def items(self, source: str | None = None) -> list:
        return [k for k in self.memory["known"] if source is None or k.get("source") == source]

    # ------------------------------------------------------------------
    #  OBAVEZNE FUNKCIJE (svaka implementacija ih pravi na svoj nacin)
    # ------------------------------------------------------------------
    @abstractmethod
    def receive(self, piece: dict) -> dict:
        """
        2) Primi deo lekcije. Vrati {"absorbed": True/False, "reason": "..."}.
        Ako je usvojen, deo treba da zavrsi u memoriji: self.remember(piece, "cas").
        """

    @abstractmethod
    def take_test(self, questions: list[dict], knowledge: dict | None = None) -> dict:
        """
        3) Uradi test U SKLADU SA SVOJIM ZNANJEM.
        questions: [{"id": "T1", "text": "...", "outcome": "O1"}]
        knowledge: CELA MEMORIJA koju aktivnost prosledi (self.knowledge()), uz
                   "estimates": {"O1": 1.0, "O2": 0.4} - procena po ishodu IZ GRAFA (predznanje + cas)
                   None = ucenik koristi svoju memoriju
        Vrati: {"answers": [{"question_id": "T1", "answer": "..."}], ...dodatno po zelji}
        """

    # ------------------------------------------------------------------
    #  Cuvanje u stanju (engine ovo poziva sam)
    # ------------------------------------------------------------------
    def to_dict(self) -> dict:
        return self.memory

    def summary(self) -> dict:
        """Kratak pregled za izvestaje i vizualizaciju (learned/heard = samo cas)."""
        learned, missed, prior = self.items(CLASS), self.memory["missed"], self.items(PRIOR)
        heard = len(learned) + len(missed)
        return {
            "learned": len(learned),
            "heard": heard,
            "ratio": round(len(learned) / heard, 2) if heard else 0.0,
            "learned_ids": [p.get("id") for p in learned],
            "learned_concepts": [p.get("concept") for p in learned],
            "prior_outcomes": self.memory.get("prior_outcomes", []),
            "prior_items": len(prior),
            "known_total": len(self.memory["known"]),
            "missed_concepts": [p.get("concept") for p in missed],
        }
