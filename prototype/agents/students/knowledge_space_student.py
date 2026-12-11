"""
UCENIK ZASNOVAN NA PROSTORU ZNANJA I BLIM-u  (KnowledgeSpaceStudent)   - implementacija StudentInterface-a

Odgovor na glavni nalaz prve evaluacije: grubi ucenik (SimpleStudent) je za svaki deo casa "bacao kockicu",
pa je "naucio" treci korak bez drugog, i "propustao" ono sto zna od ranije.
Ovaj ucenik koristi dva modela iz literature (vidi docs/istrazivanja/):

1) PROSTOR ZNANJA (prostor-znanja.md) - STANJE ZNANJA ucenika je skup ishoda koje zna, i ono UVEK
   postuje preduslove (agents/knowledge_space.py, closure_down). Na casu:
     - deo koji vec zna (predznanje)                      -> zna ga, ne "propusta" ga
     - deo ciji su ishodi u SPOLJNOJ IVICI (zna preduslove)
       i zna raniji deo istog ishoda                      -> usvaja ga sa svojom verovatnocom (learning_probability)
     - ne zna PREDUSLOV ishoda (strogo, prostor znanja)  -> verovatnoca * prerequisite_factor (npr. 0.7 * 0.1)
     - zna preduslove, ali je propustio RANIJI KORAK
       istog ishoda (blaze)                               -> verovatnoca * step_factor (npr. 0.7 * 0.5)
   Ishod je savladan kad je usvojio bar polovinu njegovih delova koje je cuo - i to samo ako su
   savladani i svi njegovi preduslovi.

2) BLIM - Basic Local Independence Model (blim.md) - na testu, za pitanje o ishodu q:
     q je u stanju znanja    -> tacno sa verovatnocom 1 - beta   (beta  = slucajna greska)
     q NIJE u stanju znanja  -> tacno sa verovatnocom eta        (eta   = srecan pogodak:
                                                                  1/broj ponudjenih odgovora, ili mala za otvorena)
   Odluku tacno/netacno donosi KOD (BLIM), a jezicki model samo napise tekst odgovora u skladu sa njom
   (isti mehanizam kao test_answer_mode "plan" kod SimpleStudent-a).
   Rezultat je TABELA ODGOVORA: za svakog ucenika red, za svako pitanje 1 (tacno) ili 0 (netacno).

Parametri (config/course.yaml, student_model): careless_error (beta), lucky_guess_open (eta za otvorena pitanja),
prerequisite_factor, step_factor. Ukljucuje se u config/agents.yaml:
    students:
      class: "agents.students.knowledge_space_student:KnowledgeSpaceStudent"
"""
from agents import knowledge_space as ks
from agents.knowledge_model import MASTERY
from agents.students.simple_student import SimpleStudent

DEFAULTS = {"careless_error": 0.1, "lucky_guess_open": 0.05, "prerequisite_factor": 0.1, "step_factor": 0.5}


class KnowledgeSpaceStudent(SimpleStudent):

    # ------------------------------------------------------------------
    #  struktura znanja (cuva se u memoriji, da bi ucenik i na testu u fazi 4 znao preduslove)
    # ------------------------------------------------------------------
    def set_knowledge_structure(self, structure: dict, segments: list | None = None):
        self.memory["structure"] = {
            "items": ks.items(structure),
            "requires": {k: list(v) for k, v in (structure.get("requires") or {}).items()},
            "segment_predecessors": ks.segment_predecessors(segments or []),
        }

    def _structure(self) -> dict:
        st = self.memory.get("structure") or {}
        return {"nodes": [{"id": o} for o in st.get("items", [])], "requires": st.get("requires", {})}

    def _param(self, name: str) -> float:
        cfg = self.course.get("student_model") or {}
        return float(cfg.get(name, DEFAULTS[name]))

    # ------------------------------------------------------------------
    #  STANJE ZNANJA (uvek ispravno - u prostoru znanja)
    # ------------------------------------------------------------------
    def knowledge_state(self) -> list:
        structure = self._structure()
        known_ids = {k.get("id") for k in self.memory["known"]}
        candidate = set(self.memory.get("prior_outcomes") or [])
        for o in ks.items(structure):
            have = {k.get("id") for k in self.memory["known"] if o in (k.get("outcomes") or [])}
            lost = {m.get("id") for m in self.memory["missed"] if o in (m.get("outcomes") or [])} - known_ids
            if have and len(have) / (len(have) + len(lost)) >= MASTERY:
                candidate.add(o)
        return sorted(ks.closure_down(candidate, structure))

    # ------------------------------------------------------------------
    #  CAS - uci samo ono za sta zna preduslove
    # ------------------------------------------------------------------
    def receive(self, piece: dict) -> dict:
        pid = piece.get("id")
        known_ids = {k.get("id") for k in self.memory["known"]}
        if pid in known_ids:                                  # vec zna (npr. iz predznanja) - ne zaboravlja
            self.remember(piece, "cas")
            return {"absorbed": True, "reason": "vec zna ovaj deo od ranije", "missing_prerequisites": []}

        structure = self._structure()
        state = set(self.knowledge_state())
        req = structure["requires"]
        missing_outcomes = sorted({p for o in piece.get("outcomes") or [] for p in req.get(o, []) if p not in state})
        preds = (self.memory.get("structure") or {}).get("segment_predecessors", {}).get(pid, [])
        missing_steps = [s for s in preds if s not in known_ids]

        base = float(self.params.get("learning_probability", 0.5))
        blocked = bool(missing_outcomes or missing_steps)
        # STROGO: ne zna preduslov ishoda (prostor znanja) -> prerequisite_factor (npr. x0.1)
        # BLAZE:  zna preduslove, ali je propustio raniji korak ISTOG ishoda -> step_factor (npr. x0.5)
        factor = self._param("prerequisite_factor") if missing_outcomes else             self._param("step_factor") if missing_steps else 1.0
        p = base * factor
        roll = self._rng("learn", pid, self.memory.get("iteration", 0)).random()
        absorbed = roll < p
        if absorbed:
            self.remember(piece, "cas")
        else:
            self.memory["missed"].append(piece)
        why = []
        if missing_outcomes:
            why.append(f"ne zna preduslov {', '.join(missing_outcomes)}")
        if missing_steps:
            why.append(f"nije usvojio raniji korak {', '.join(missing_steps)}")
        reason = (("; ".join(why) + f" -> verovatnoca {base} x {factor} = {p:.2f}; ")
                  if blocked else "") + (f"kockica {roll:.2f} < {p:.2f} -> usvojio" if absorbed
                                         else f"kockica {roll:.2f} >= {p:.2f} -> nije usvojio")
        return {"absorbed": absorbed, "reason": reason,
                "missing_prerequisites": missing_outcomes + missing_steps}

    def summary(self) -> dict:
        out = super().summary()
        out["knowledge_state"] = self.knowledge_state()
        return out

    # ------------------------------------------------------------------
    #  TEST - odluka po BLIM-u, tekst odgovora pise model
    # ------------------------------------------------------------------
    def blim_decisions(self, questions: list) -> dict:
        """Za svako pitanje: da li ishod zna, verovatnoca tacnog odgovora i odluka (1 = tacno, 0 = netacno)."""
        state = set(self.knowledge_state())
        beta = self._param("careless_error")
        out = {}
        for q in questions:
            qid = q.get("id")
            knows = q.get("outcome") in state
            options = q.get("options") or []
            eta = 1 / len(options) if options and q.get("correct") else self._param("lucky_guess_open")
            p_correct = 1 - beta if knows else eta
            correct = self._rng("blim", qid).random() < p_correct
            out[qid] = {"outcome": q.get("outcome"), "knows": knows, "p_correct": round(p_correct, 3),
                        "correct": 1 if correct else 0}
        return out

    def take_test(self, questions: list[dict], knowledge: dict | None = None) -> dict:
        knowledge = knowledge or self.knowledge()
        decisions = self.blim_decisions(questions)
        behavior = {}
        for q in questions:
            d = decisions[q.get("id")]
            if q.get("options") and q.get("correct"):           # ponudjeni odgovori: tacno ili pogresno slovo
                behavior[q.get("id")] = "correct" if d["correct"] else "wrong"
            elif d["correct"]:
                behavior[q.get("id")] = "correct"
            elif d["knows"]:                                    # zna, ali slucajna greska -> delimican odgovor
                behavior[q.get("id")] = "partial"
            else:                                               # ne zna -> "ne znam" ili pogresno
                behavior[q.get("id")] = "dont_know" if self._rng("test", q.get("id")).random() < 0.5 else "wrong"
        answers, source = self._answer_by_behavior(self._memory_header(knowledge), questions, behavior)
        return {"answer_mode": "blim", "answer_plan": behavior, "final_plan": behavior,
                "answers": answers, "_source": source,
                "blim": {"knowledge_state": self.knowledge_state(),
                         "params": {"careless_error": self._param("careless_error"),
                                    "lucky_guess_open": self._param("lucky_guess_open")},
                         "decisions": decisions,
                         "responses": {qid: d["correct"] for qid, d in decisions.items()}}}
