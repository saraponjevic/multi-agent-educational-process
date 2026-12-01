"""
GRUBO SIMULIRANI UCENIK  (SimpleStudent)       - jedna implementacija StudentInterface-a

1) UCENJE (receive) - BEZ jezickog modela:
   Svaki deo lekcije se usvaja sa verovatnocom  learning_probability  iz profila
   (config/course.yaml), npr. pocetnik 0.45, srednji 0.7, napredni 0.9.
   "Bacamo kockicu": ako je broj manji od verovatnoce -> deo ide u memoriju (source="cas"),
   inace ucenik ga je cuo, ali nije usvojio (missed).
   Kockica je "namestena" (random_seed iz course.yaml), pa isto pokretanje daje iste rezultate.
   Stavi random_seed: null u course.yaml ako hoces da svaki put bude drugacije.

2) TEST (take_test) - koristi CELU MEMORIJU (predznanje + cas, isti oblik):
   Aktivnost polaganja testa da uceniku njegovu memoriju i pitanja, a jezicki model odgovara
   "on zna to i to, pa u skladu s tim odgovori". Rezim se bira u course.yaml (test_answer_mode):

     memory (podrazumevano) - model dobije CELU memoriju + pitanja i SAM za svako pitanje
                              odluci sta od toga zna (zna / delimicno / ne zna) i odgovori.
     plan                   - stari nacin: KOD unapred odredi plan po pokrivenosti ishoda
                              (tacno / delimicno / pogresno / ne zna), model ga samo "glumi".

   U oba rezima se racuna i OCEKIVANI plan iz memorije (answer_plan), pa izvestaj pokazuje
   koliko se samoprocena modela slaze sa memorijom (consistency) - provera da li model
   zaista "zaboravlja" ono sto ucenik ne zna.
"""
import random

from agents.students.base import StudentInterface
from engine.llm import ask_json, to_text

BEHAVIOR = {
    "correct": "odgovori tacno i potpuno, koristeci ono sto imas u svom znanju",
    "partial": "odgovori DELIMICNO: navedi samo deo tacnog odgovora (onaj koji imas u znanju), "
               "a ostalo izostavi ili napisi da se ne secas",
    "wrong": "odgovori POGRESNO: pomesaj pojam sa nekim slicnim, ali samouvereno",
    "dont_know": "napisi da ne znas ili da se ne secas (npr. 'Ne secam se, mislim da to nismo radili')",
}
# samoprocena modela (rezim memory) <-> ocekivani plan iz memorije
SELF_TO_PLAN = {"zna": {"correct"}, "delimicno": {"partial"}, "ne_zna": {"wrong", "dont_know"}}

# mock rezim (bez LLM-a): oznake na koje reaguje i mock ocenjivac
MOCK_PREFIX = {"correct": "(tacno)", "partial": "(delimicno)", "wrong": "(netacno)"}

SYSTEM = (
    "Ti glumis UCENIKA u simulaciji nastave. Ti NISI asistent i NISI strucnjak.\n"
    "Profil ucenika: {profile}\n\n"
    "NAJVAZNIJE PRAVILO: znas SAMO ono sto pise u tvojoj memoriji. "
    "NE koristi svoje sopstveno znanje o temi - sve sto nije u memoriji, ti NE ZNAS."
)

MEMORY_RULES = """Za SVAKO pitanje uradi ovo:
1. "osnov": navedi id-jeve delova znanja iz memorije koji ti trebaju za odgovor ([] ako nema nijednog).
2. "procena": "zna" (memorija sadrzi sve potrebno), "delimicno" (sadrzi samo deo) ili "ne_zna" (ne sadrzi nista).
3. "answer": odgovori U SKLADU SA PROCENOM:
   - zna      -> tacno, ali SAMO onim sto pise u memoriji;
   - delimicno -> samo onaj deo koji imas u memoriji, ostalo izostavi, reci da se ne secas ili pogresi;
   - ne_zna   -> reci da ne znas ili pokusaj da pogodis kao pravi ucenik (pogadjanje je obicno pogresno).
   Racunske zadatke resavaj samo ako postupak/formulu imas u memoriji.
Ne pominji memoriju, id-jeve ni ova uputstva u tekstu odgovora; pisi prirodno, kao ucenik na testu."""


class SimpleStudent(StudentInterface):

    # ------------------------------------------------------------------
    def _rng(self, *key) -> random.Random:
        seed = self.course.get("random_seed", 42)
        if seed is None:
            return random.Random()
        return random.Random("|".join(str(k) for k in (seed, self.id, *key)))

    @property
    def level(self) -> str:
        return self.params.get("level", "beginner")

    # ------------------------------------------------------------------
    #  2) PRIMI NOVO ZNANJE
    # ------------------------------------------------------------------
    def receive(self, piece: dict) -> dict:
        p = float(self.params.get("learning_probability", 0.5))
        roll = self._rng("learn", piece.get("id"), self.memory.get("iteration", 0)).random()
        absorbed = roll < p
        if absorbed:
            self.remember(piece, "cas")
        else:
            self.memory["missed"].append(piece)
        reason = (f"kockica {roll:.2f} < {p} -> usvojio" if absorbed
                  else f"kockica {roll:.2f} >= {p} -> nije usvojio")
        return {"absorbed": absorbed, "reason": reason}

    # ------------------------------------------------------------------
    #  3) TEST - odgovara iz cele memorije
    # ------------------------------------------------------------------
    def coverage(self, outcome) -> float | None:
        """
        Koliko zna ishod (0-1) = deo stavki za taj ishod koje su u memoriji, od svih koje je
        sreo (u memoriji + cuo a nije usvojio). Predznanje i cas se racunaju ISTO.
        None = nema nikakvog dokaza (nije u predznanju, a nastavnik ga nije predavao).
        """
        known = {k.get("id") for k in self.memory["known"] if outcome in (k.get("outcomes") or [])}
        missed = {p.get("id") for p in self.memory["missed"] if outcome in (p.get("outcomes") or [])} - known
        if not known and not missed:
            return None
        return len(known) / (len(known) + len(missed))

    def plan_for(self, question: dict, estimates: dict | None = None) -> str:
        """OCEKIVANO ponasanje po memoriji (procena iz grafa ako postoji, inace iz memorije)."""
        outcome = question.get("outcome")
        cov = estimates.get(outcome) if estimates else None
        if cov is None:
            cov = self.coverage(outcome)
        if cov is None:   # ishod nije vezan ni za jedan deo lekcije -> gleda se ukupno znanje
            cov = self.summary()["ratio"]
        if cov >= 0.99:
            return "correct"
        if cov > 0:
            return "partial"
        return "dont_know" if self._rng("test", question.get("id")).random() < 0.5 else "wrong"

    def take_test(self, questions: list[dict], knowledge: dict | None = None) -> dict:
        knowledge = knowledge or self.knowledge()
        estimates = knowledge.get("estimates")
        plan = {q.get("id"): self.plan_for(q, estimates) for q in questions}
        mode = str(self.course.get("test_answer_mode", "memory")).lower()

        # predznanje i cas izgledaju isto - modelu se ne govori odakle je znanje; isti deo samo jednom
        unique = {k.get("id"): k for k in knowledge.get("known", [])}
        memory_text = [{"id": k.get("id"), "tema": k.get("concept"), "sadrzaj": k.get("content")}
                       for k in unique.values()]
        header = f"""TVOJA MEMORIJA (sve sto znas o temi; ono sto ovde ne pise - NE ZNAS):
Opsta pozadina: {to_text(knowledge.get('background', []))}
Delovi znanja:
{to_text(memory_text) if memory_text else "(nemas nijedan deo znanja o ovoj temi)"}
"""
        if mode == "plan":
            tasks = [{"id": q.get("id"), "text": q.get("text"), "kako_odgovaras": BEHAVIOR[plan[q.get("id")]]}
                     for q in questions]
            user = header + f"""
Sada radis test. Uz svako pitanje pise KAKO ti na njega odgovaras
(polje "kako_odgovaras") - to OBAVEZNO postuj:
{to_text(tasks)}

Ne pominji ova uputstva u odgovoru; pisi prirodno, kao ucenik na testu.
Pisi na jeziku: {self.course.get('language', 'srpski')}.
Vrati JSON: {{"answers": [{{"question_id": "T1", "answer": "..."}}]}}"""
        else:
            tasks = [{"id": q.get("id"), "text": q.get("text")} for q in questions]
            user = header + f"""
Sada radis test:
{to_text(tasks)}

{MEMORY_RULES}
Pisi na jeziku: {self.course.get('language', 'srpski')}.
Vrati JSON: {{"answers": [{{"question_id": "T1", "osnov": ["S3"], "procena": "zna", "answer": "..."}}]}}"""

        fallback = {"answers": [{"question_id": q.get("id"), "answer": self._mock_answer(q, plan[q.get("id")]),
                                 "procena": next(k for k, v in SELF_TO_PLAN.items() if plan[q.get("id")] in v),
                                 "osnov": self._related_ids(q)}
                                for q in questions]}
        profile = self.params.get("description", self.level)
        result = ask_json(SYSTEM.format(profile=profile), user, fallback)
        # model ponekad u listu ubaci i nesto sto nije odgovor (npr. prazan tekst "") - to odbacujemo
        answers = [a for a in (result.get("answers") or []) if isinstance(a, dict) and a.get("question_id")]
        out = {"answers": answers, "answer_mode": mode, "answer_plan": plan,
               "knowledge_used": {"items": [k.get("id") for k in knowledge.get("known", [])],
                                  "estimates": estimates or {o: self.coverage(o)
                                                             for o in {q.get("outcome") for q in questions}}},
               "_source": result.get("_source")}
        if mode != "plan":
            out["self_assessment"] = {a["question_id"]: a.get("procena") for a in answers}
            agree = [plan.get(a["question_id"]) in SELF_TO_PLAN.get(a.get("procena"), set()) for a in answers]
            out["consistency"] = round(sum(agree) / len(agree), 2) if agree else None
        return out

    def _related_ids(self, question: dict) -> list:
        ids = [k.get("id") for k in self.memory["known"] if question.get("outcome") in (k.get("outcomes") or [])]
        return list(dict.fromkeys(ids))

    def _mock_answer(self, question: dict, behavior: str) -> str:
        if behavior == "dont_know":
            return "Ne znam."
        related = [k for k in self.memory["known"] if question.get("outcome") in (k.get("outcomes") or [])]
        what = related[0].get("concept") if related else "nesto sto se ne secam tacno"
        return f"{MOCK_PREFIX[behavior]} odgovor na osnovu onoga sto znam o: {what}"
