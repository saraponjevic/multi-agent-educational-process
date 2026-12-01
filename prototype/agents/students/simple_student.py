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
   Aktivnost polaganja testa da uceniku njegovu memoriju i pitanja: "on zna to i to,
   pa u skladu s tim odgovori". Rezim se bira u course.yaml (test_answer_mode):

     hybrid (podrazumevano) - 1. model dobije CELU memoriju + pitanja i za svako pitanje PROCENI
                                 sta od toga zna (zna / delimicno / ne zna) - "on zna to i to";
                              2. odgovor se SPROVODI u skladu sa tom procenom: pitanja sa ponudjenim
                                 odgovorima resava KOD (ne zna -> pogadja), otvorena pitanja model
                                 pise po zadatom ponasanju (tacno / delimicno / ne zna / pogresno).
                              Zasto: proba (hemija) je pokazala da model u jednom koraku cesto
                              napise "ne znam" u proceni, a ipak odgovori tacno iz SVOG znanja.
     memory                 - jedan korak: model sam proceni i odmah odgovori (cist "on zna to i to";
                              zavisi od toga koliko model ume da "zaboravi").
     plan                   - KOD odredi ponasanje po pokrivenosti ishoda, model ga samo "glumi".

   Uz memoriju ucenik dobija i teme koje je na casu CUO, ali NIJE ZAPAMTIO (i to je deo memorije).
   U svim rezimima se racuna i OCEKIVANI plan iz memorije (answer_plan), pa izvestaj pokazuje
   koliko se samoprocena modela slaze sa memorijom (consistency).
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

ASSESS_RULES = """Za SVAKO pitanje proceni STA ZNAS (jos ne odgovaras):
1. "osnov": id-jevi delova znanja iz memorije koji ti trebaju za odgovor ([] ako nema nijednog).
2. "procena": "zna" (memorija sadrzi SVE potrebno), "delimicno" (sadrzi samo deo) ili "ne_zna" (ne sadrzi nista).
   Uz pitanje moze stajati "slusao_ali_ne_secam_se": teme sa casa koje si CUO, ali NISI ZAPAMTIO.
   Ako odgovor trazi bilo sta iz tih tema (pojam, formulu, korak racuna), to NE ZNAS -> procena je
   najvise "delimicno", a ako ti bas to treba za odgovor - "ne_zna". Tvoje opste znanje o temi NE pomaze.
   Racunski zadatak "znas" samo ako postupak/formulu imas u memoriji."""

MEMORY_RULES = ASSESS_RULES + """
3. "answer": odgovori U SKLADU SA PROCENOM:
   - zna      -> tacno, ali SAMO onim sto pise u memoriji;
   - delimicno -> samo onaj deo koji imas u memoriji, ostalo izostavi, reci da se ne secas ili pogresi;
   - ne_zna   -> reci da ne znas ili pokusaj da pogodis kao pravi ucenik (pogadjanje je obicno pogresno).
   Pitanje sa ponudjenim odgovorima ("options"): u "answer" napisi SAMO slovo izabranog odgovora (npr. "B");
   ako ne znas - pogadjaj kao pravi ucenik (izaberi slovo koje ti deluje poznato ili nasumicno).
Ne pominji memoriju, id-jeve ni ova uputstva u tekstu odgovora; pisi prirodno, kao ucenik na testu."""

PROCENA_TO_PLAN = {"zna": "correct", "delimicno": "partial"}     # ne_zna -> dont_know ili wrong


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
        plan = {q.get("id"): self.plan_for(q, estimates) for q in questions}     # OCEKIVANO iz memorije
        mode = str(self.course.get("test_answer_mode", "hybrid")).lower()
        header = self._memory_header(knowledge)
        out = {"answer_mode": mode, "answer_plan": plan,
               "knowledge_used": {"items": [k.get("id") for k in knowledge.get("known", [])],
                                  "estimates": estimates or {o: self.coverage(o)
                                                             for o in {q.get("outcome") for q in questions}}}}

        if mode == "plan":                                   # kod odlucuje, model glumi
            answers, source = self._answer_by_behavior(header, questions, plan)
            return {**out, "answers": answers, "final_plan": plan, "_source": source}

        if mode == "memory":                                 # jedan korak: proceni i odgovori
            user = header + f"""
Sada radis test:
{to_text(self._tasks_with_memory(questions))}

{MEMORY_RULES}
Pisi na jeziku: {self.course.get('language', 'srpski')}.
Vrati JSON: {{"answers": [{{"question_id": "T1", "osnov": ["S3"], "procena": "zna", "answer": "..."}}]}}"""
            fallback = {"answers": [{"question_id": q.get("id"), "answer": self._mock_answer(q, plan[q.get("id")]),
                                     "procena": self._plan_to_procena(plan[q.get("id")]),
                                     "osnov": self._related_ids(q)} for q in questions]}
            result = ask_json(self._system(), user, fallback)
            answers = [a for a in (result.get("answers") or []) if isinstance(a, dict) and a.get("question_id")]
            assessment = {a["question_id"]: a for a in answers}
            out.update(answers=answers, _source=result.get("_source"))
        else:                                                # hybrid: 1) proceni  2) sprovedi
            assessment, source = self._assess(header, questions, plan)
            final = {}
            for q in questions:
                qid = q.get("id")
                if plan[qid] in ("dont_know", "wrong"):      # za ishod nema NIJEDNOG dela u memoriji
                    final[qid] = plan[qid]
                    continue
                procena = (assessment.get(qid) or {}).get("procena")
                final[qid] = PROCENA_TO_PLAN.get(procena) or (
                    "dont_know" if self._rng("test", qid).random() < 0.5 else "wrong")
            answers, source2 = self._answer_by_behavior(header, questions, final)
            for a in answers:
                a.update({k: (assessment.get(a["question_id"]) or {}).get(k) for k in ("procena", "osnov")})
            out.update(answers=answers, final_plan=final, _source=source2 or source)

        out["self_assessment"] = {qid: (a or {}).get("procena") for qid, a in assessment.items()}
        agree = [plan.get(qid) in SELF_TO_PLAN.get(p, set()) for qid, p in out["self_assessment"].items()
                 if qid in plan]
        out["consistency"] = round(sum(agree) / len(agree), 2) if agree else None
        return out

    # ------------------------------------------------------------------
    def _system(self) -> str:
        return SYSTEM.format(profile=self.params.get("description", self.level))

    @staticmethod
    def _memory_header(knowledge: dict) -> str:
        # predznanje i cas izgledaju isto - modelu se ne govori odakle je znanje; isti deo samo jednom
        unique = {k.get("id"): k for k in knowledge.get("known", [])}
        memory_text = [{"id": k.get("id"), "tema": k.get("concept"), "sadrzaj": k.get("content")}
                       for k in unique.values()]
        return f"""TVOJA MEMORIJA (sve sto znas o temi; ono sto ovde ne pise - NE ZNAS):
Opsta pozadina: {to_text(knowledge.get('background', []))}
Delovi znanja:
{to_text(memory_text) if memory_text else "(nemas nijedan deo znanja o ovoj temi)"}
"""

    def _tasks_with_memory(self, questions: list) -> list:
        tasks = []
        for q in questions:          # memorija ukljucuje i ono sto je cuo, a nije zapamtio
            t = self._task(q)
            forgot = self._forgotten(q)
            if forgot:
                t["slusao_ali_ne_secam_se"] = forgot
            tasks.append(t)
        return tasks

    @staticmethod
    def _plan_to_procena(behavior: str) -> str:
        return next(k for k, v in SELF_TO_PLAN.items() if behavior in v)

    def _assess(self, header: str, questions: list, plan: dict) -> tuple[dict, str]:
        """KORAK 1 (hybrid): model iz cele memorije proceni sta zna za svako pitanje."""
        user = header + f"""
Pred tobom je test:
{to_text(self._tasks_with_memory(questions))}

{ASSESS_RULES}
Vrati JSON: {{"assessment": [{{"question_id": "T1", "osnov": ["S3"], "procena": "zna"}}]}}"""
        fallback = {"assessment": [{"question_id": q.get("id"), "osnov": self._related_ids(q),
                                    "procena": self._plan_to_procena(plan[q.get("id")])} for q in questions]}
        result = ask_json(self._system(), user, fallback)
        items = [a for a in (result.get("assessment") or []) if isinstance(a, dict) and a.get("question_id")]
        return {a["question_id"]: a for a in items}, result.get("_source")

    def _answer_by_behavior(self, header: str, questions: list, behavior: dict) -> tuple[list, str | None]:
        """
        KORAK 2: odgovori po zadatom ponasanju. Ponudjeni odgovori -> KOD (slovo; ne zna = pogadja),
        otvorena pitanja i kod -> model pise odgovor po ponasanju (jedan poziv za sva otvorena pitanja).
        """
        answers = {}
        open_q = []
        for q in questions:
            if q.get("options") and q.get("correct"):
                answers[q.get("id")] = {"question_id": q.get("id"), "answer": self._choice(q, behavior[q.get("id")])}
            else:
                open_q.append(q)
        source = None
        if open_q:
            tasks = [{**self._task(q), "kako_odgovaras": BEHAVIOR[behavior[q.get("id")]]} for q in open_q]
            user = header + f"""
Sada radis test. Uz svako pitanje pise KAKO ti na njega odgovaras
(polje "kako_odgovaras") - to OBAVEZNO postuj, cak i ako ti se cini da znas vise:
{to_text(tasks)}

Ne pominji ova uputstva u odgovoru; pisi prirodno, kao ucenik na testu.
Pisi na jeziku: {self.course.get('language', 'srpski')}.
Vrati JSON: {{"answers": [{{"question_id": "{open_q[0].get('id')}", "answer": "..."}}]}}"""
            fallback = {"answers": [{"question_id": q.get("id"), "answer": self._mock_answer(q, behavior[q.get("id")])}
                                    for q in open_q]}
            # ponasanje je VEC odredjeno - model samo pise tekst odgovora -> manji model
            result = ask_json(self._system(), user, fallback, small=True)
            source = result.get("_source")
            for a in result.get("answers") or []:
                if isinstance(a, dict) and a.get("question_id"):
                    answers[a["question_id"]] = {"question_id": a["question_id"], "answer": a.get("answer", "")}
        return [answers[q.get("id")] for q in questions if q.get("id") in answers], source

    def _choice(self, question: dict, behavior: str) -> str:
        """Pitanje sa ponudjenim odgovorima: zna -> tacno slovo, delimicno -> 50%, ne zna -> pogadja."""
        letters = [str(o)[0] for o in question["options"]]
        correct = question["correct"]
        wrong = [x for x in letters if x != correct] or letters
        rng = self._rng("mc", question.get("id"))
        if behavior == "correct":
            return correct
        if behavior == "partial":
            return correct if rng.random() < 0.5 else rng.choice(wrong)
        if behavior == "wrong":
            return rng.choice(wrong)
        return rng.choice(letters)          # ne zna -> nasumicno pogadja (moze i da pogodi)

    def _related_ids(self, question: dict) -> list:
        ids = [k.get("id") for k in self.memory["known"] if question.get("outcome") in (k.get("outcomes") or [])]
        return list(dict.fromkeys(ids))

    def _forgotten(self, question: dict) -> list:
        """Teme sa casa za ishod pitanja koje je ucenik cuo, ali nije usvojio (a ne zna ih ni iz predznanja)."""
        o = question.get("outcome")
        known = {k.get("id") for k in self.memory["known"]}
        return list(dict.fromkeys(p.get("concept") for p in self.memory["missed"]
                                  if o in (p.get("outcomes") or []) and p.get("id") not in known))

    @staticmethod
    def _task(q: dict) -> dict:
        """Pitanje kako ga ucenik vidi: bez ocekivanog odgovora; uz ponudjene odgovore ako ih ima."""
        t = {"id": q.get("id"), "text": q.get("text")}
        if q.get("options"):
            t["options"] = q["options"]
            t["kako_se_odgovara"] = "samo slovo izabranog odgovora"
        return t

    def _mock_answer(self, question: dict, behavior: str) -> str:
        if question.get("options") and question.get("correct"):      # ponudjeni odgovori -> slovo
            letters = [str(o)[0] for o in question["options"]]
            wrong = [x for x in letters if x != question["correct"]] or letters
            rng = self._rng("mc", question.get("id"))
            right = behavior == "correct" or (behavior == "partial" and rng.random() < 0.5)
            return question["correct"] if right else rng.choice(wrong)
        if behavior == "dont_know":
            return "Ne znam."
        related = [k for k in self.memory["known"] if question.get("outcome") in (k.get("outcomes") or [])]
        what = related[0].get("concept") if related else "nesto sto se ne secam tacno"
        return f"{MOCK_PREFIX[behavior]} odgovor na osnovu onoga sto znam o: {what}"
