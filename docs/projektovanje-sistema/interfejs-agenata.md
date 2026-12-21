# Interfejs između faza i agenata

Kako se agent dodaje, menja ili zamenjuje tuđim rešenjem, i kako se u sistem ubacuje drugi model učenika (npr. digitalni blizanac).

---

## Ukratko

- **Koji agent radi u kojoj fazi** određuje jedan konfiguracioni fajl: [config/agents.yaml](../../prototype/config/agents.yaml). U kodu ništa nije zakucano.
- **Svaki agent poštuje isti ugovor:** dobija jedan rečnik (`data`) i vraća jedan rečnik (JSON).
- Agent može biti **lokalni** (Python funkcija) ili **udaljeni** (HTTP servis koji prima i vraća JSON).
- **Simulirani učenik** ima svoj interfejs, `StudentInterface`, sa metodama `receive`, `take_test` i `knowledge`. Model učenika se bira **jednim redom** u konfiguraciji.
- **Kolega ne mora da piše LangGraph agenta.** Engine sam pravi LangGraph graf iz konfiguracije, pa je dovoljno da kolegin agent poštuje ugovor.

---

## 1. Kako sistem zna koji agent radi u kojoj fazi

### 1.1 Registar agenata (`agents.yaml`)

Svi agenti su upisani u [config/agents.yaml](../../prototype/config/agents.yaml). To je **jedino mesto** gde se agent prijavljuje sistemu.

Primer, agent koji piše lekcije:

```yaml
- id: lesson_generator
  name: "Agent za generisanje lekcija"
  phase: content_creation          # u kojoj fazi radi
  step: 1                          # u kom koraku te faze
  type: local                      # local ili remote_http
  function: "agents.phase2_content.lesson_generator"   # koji kod se poziva
  params:
    self_review: true              # podešavanja samo za ovog agenta
  requires: [curriculum_structure, learning_outcomes]  # bez čijih rezultata ne može
  optional: [optimizer]            # čije rezultate koristi ako postoje
```

Šta znači svako polje:

| Polje | Značenje |
|---|---|
| `id` | jedinstveno ime agenta; pod tim imenom drugi agenti dobijaju njegov rezultat |
| `name` | čitljiv naziv (za ispis i platformu) |
| `phase` | faza: `curriculum_design`, `content_creation`, `teaching` ili `evaluation` |
| `step` | redni broj koraka unutar faze |
| `type` | `local` (Python funkcija) ili `remote_http` (spoljni servis) |
| `function` | za lokalnog agenta: modul i funkcija, npr. `agents.x.moj_agent` ili `agents.x.moj_agent:run` (podrazumevano `run`) |
| `endpoint` | za udaljenog agenta: adresa, npr. `http://127.0.0.1:8001/run` |
| `params` | podešavanja koja agent dobija u `data["params"]` |
| `requires` | agenti čiji rezultati moraju postojati |
| `optional` | agenti čiji se rezultati koriste ako postoje |
| `enabled` | `false` isključuje agenta bez brisanja |

### 1.2 Kako od ovoga nastaje LangGraph graf

Pri pokretanju engine pročita `agents.yaml` i **sam napravi LangGraph graf** ([engine/orchestrator.py](../../prototype/engine/orchestrator.py)):

- **Glavni graf:** faza 1 → faza 2 → faza 3 → faza 4 → povratna sprega.
- **Svaka faza** je poseban podgraf.
- **Unutar faze** agenti idu po broju koraka (`step`):
  - agenti sa **istim** brojem koraka rade **paralelno**;
  - sledeći korak čeka da se **svi** iz prethodnog završe.
- **Petlja** unutar faze se zadaje kod faze. Primer je faza 3: nastavnik i učenici se smenjuju dok nastavnik ne preda sve delove lekcije (`until: teacher.done`).

Zato premeštanje agenta u drugi korak, ubacivanje novog agenta ili isključivanje postojećeg znači samo izmenu u `agents.yaml`.

---

## 2. Ugovor agenta: šta dobija i šta vraća

### 2.1 Ulaz

Svaki agent dobija **jedan rečnik** `data` ([engine/invoker.py](../../prototype/engine/invoker.py), funkcija `build_inputs`):

| Ključ | Šta sadrži |
|---|---|
| `course` | opis kursa: tema, ciljna grupa, predmet, broj časova, šta ulazi i šta ne ulazi |
| `params` | podešavanja ovog agenta iz `agents.yaml` |
| `inputs` | rezultati agenata iz `requires` i `optional`, po njihovom `id`: `{"learning_outcomes": {...}, ...}` |
| `settings` | opšta podešavanja sistema (pragovi, težine ocene...) |
| `iteration` | redni broj prolaza (0 = prvi; veći broj = dorada posle povratne sprege) |
| `previous` | sopstveni rezultat iz prethodnog poziva (bitno u petlji) |
| `kg` | graf znanja (samo za lokalne agente; `None` ako je graf isključen) |

### 2.2 Izlaz

Agent vraća **običan rečnik (JSON)**. Sistem ga čuva pod id-jem agenta, a drugi agenti ga dobijaju u `inputs`.

Pravila:
- izlaz **mora** biti rečnik, inače se agent beleži kao neuspešan;
- polja zavise od agenta; npr. agent za ishode vraća `{"outcomes": [...]}`;
- ako agent pukne, sistem ne pada: greška se upiše i rad ide dalje, ili se prekida ako je uključeno `stop_on_error`;
- opciono, agent može da vrati `course_update` da dopuni opis kursa (npr. studiju slučaja).

### 2.3 Najmanji mogući agent

```python
# agents/phase2_content/moj_agent.py
def run(data: dict) -> dict:
    ishodi = data["inputs"]["learning_outcomes"]["outcomes"]
    return {"broj_ishoda": len(ishodi)}
```

I blok u `agents.yaml`:

```yaml
- id: moj_agent
  name: "Moj agent"
  phase: content_creation
  step: 2
  type: local
  function: "agents.phase2_content.moj_agent"
  requires: [learning_outcomes]
```

To je sve: posle ponovnog pokretanja agent je u grafu, dobija ishode i njegov rezultat je dostupan drugima.

---

## 3. Kako neko treći ubacuje svog agenta

### 3.1 Novi agent (nova uloga)

1. Napiše fajl sa funkcijom `run(data)` koja vraća rečnik.
2. Doda blok u `agents.yaml` (faza, korak, zavisnosti).
3. Pokrene sistem ponovo.

### 3.2 Zamena postojećeg agenta (ista uloga, drugo rešenje)

Ako kolega ima bolji generator lekcija:

1. U bloku `lesson_generator` promeni **samo** `function`, tako da pokazuje na njegov kod.
2. **`id` ostaje isti.** Ostali agenti i dalje traže `lesson_generator` u `requires`, pa ništa drugo ne mora da se menja.
3. Njegov agent treba da vrati **ista polja** kao stari (npr. `lessons`), jer ih sledeći agenti čitaju.

Stari kod se ne briše, pa se lako vraća.

### 3.3 Agent iz drugog sistema (preko HTTP-a)

Agent ne mora da bude u Pythonu niti u ovom projektu. Može biti poseban web servis:

```yaml
- id: answer_grader
  type: remote_http
  endpoint: "http://127.0.0.1:8001/run"
  timeout_seconds: 60
  requires: [test_generator, test_taking]
```

- Engine šalje **POST** zahtev sa istim `data` rečnikom u JSON-u (bez `kg`).
- Servis vraća JSON rečnik.
- Primer takvog servisa je [external_agent/server.py](../../prototype/external_agent/server.py): spoljni agent za ocenjivanje. Pokreće se sa `python external_agent/server.py`, pa se kod `answer_grader` stavi `type: remote_http`.

### 3.4 Upis u graf znanja (opciono)

Ako agent želi da upisuje u graf znanja:
- u svom modulu doda funkciju `write_graph(result, g)`;
- u [knowledge/agenti.ttl](../../prototype/knowledge/agenti.ttl) dobije dozvolu: koje čvorove sme da pravi (`:kreira`) i koja svojstva da dopunjuje (`:dopunjuje`).

Agent bez dozvole i dalje radi normalno, samo ne upisuje ništa u graf. Udaljeni agenti ne pišu u graf.

---

## 4. Simulirani učenik: zamenljiv model

### 4.1 Interfejs učenika (`StudentInterface`)

Učenik nije običan agent nego **klasa** koja ispunjava interfejs iz [agents/students/base.py](../../prototype/agents/students/base.py). Engine sa učenikom razgovara **samo preko ovih metoda**:

| Metoda | Kada se poziva | Šta radi |
|---|---|---|
| `receive(deo)` | posle svakog dela časa | odluči da li je učenik usvojio deo; vrati `{"absorbed": True/False, "reason": "..."}` |
| `take_test(pitanja, znanje)` | na testu | odgovori na pitanja u skladu sa znanjem; vrati `{"answers": [{"question_id": "T1", "answer": "..."}]}` |
| `knowledge()` | kad treba znanje učenika | vrati celu memoriju: predznanje i ono što je naučio na času |
| `set_knowledge_structure(...)` | pre časa (opciono) | dobija preduslove među ishodima i redosled delova časa |

Memorija učenika je običan rečnik, pa putuje kroz sistem iz faze 3 u fazu 4. Na testu je to isti učenik koji je slušao čas.

### 4.2 Dva modela koja već postoje

| Model | Fajl | Kako uči na času | Kako radi test |
|---|---|---|---|
| **SimpleStudent** (stari, bez BLIM-a) | [simple_student.py](../../prototype/agents/students/simple_student.py) | svaki deo nezavisno, „kockicom“ | LLM odgovara po ponašanju učenika |
| **KnowledgeSpaceStudent** (novi, sa BLIM-om) | [knowledge_space_student.py](../../prototype/agents/students/knowledge_space_student.py) | po prostoru znanja: šansa zavisi od preduslova i prethodnog koraka | odluku tačno/netačno donosi BLIM, a LLM samo piše tekst |

Novi model je nadogradnja starog: nasleđuje `SimpleStudent` i menja samo učenje i test.

**Evaluacija 01** je urađena sa starim modelom, a **evaluacija 02** sa novim. Oba modela su, dakle, proverena u praksi.

### 4.3 Kako se bira model

U `agents.yaml`, u odeljku `students`, menja se **jedan red**:

```yaml
students:
  class: "agents.students.knowledge_space_student:KnowledgeSpaceStudent"   # sada: sa BLIM-om
  # class: "agents.students.simple_student:SimpleStudent"                  # stari, bez BLIM-a
  generator: student_generator
```

Za stari model zakomentariše se prvi red, a otkomentariše drugi. Kod se ne menja. Ako nekome BLIM nije potreban ili ga usporava, vrati se na stari model i sve ostalo radi isto.

### 4.4 Digitalni blizanac učenika

Ako kolega napravi digitalnog blizanca učenika, na primer model naučen na podacima pravih učenika:

1. Napiše klasu koja nasleđuje `StudentInterface` i ima metode `receive`, `take_test` i `knowledge`.
2. U `agents.yaml` upiše svoju klasu u `students: class:`.
3. Pokrene sistem.

Nastavnik, test, ocenjivanje i evaluacija rade isto, samo sa njegovim učenikom.

---

## 5. Da li kolega treba da napravi LangGraph agenta?

**Ne.** LangGraph se kod nas koristi samo za **orkestraciju**, tj. redosled, paralelizam, petlje i povratnu spregu. Graf se pravi automatski iz `agents.yaml`, a svaki agent u njemu postaje jedan čvor.

Kolegi je dovoljno da napravi jedno od ovoga:
- **Python funkciju** `run(data) -> dict`, ili
- **HTTP servis** koji prima i vraća JSON, ili
- **klasu učenika** koja ispunjava `StudentInterface`.

Ako kolega **već ima** LangGraph agenta, ne mora da ga prepravlja. Dovoljno je da ga pozove iz jedne funkcije `run(data)`, ili da ga pokrene kao HTTP servis. Sistem ga tada vidi kao bilo kog drugog agenta.

---

## 6. Pregled: šta se menja za koju izmenu

| Želim da... | Šta menjam | Kod sistema |
|---|---|---|
| dodam novog agenta | novi fajl + blok u `agents.yaml` | ne menja se |
| zamenim agenta drugim rešenjem | `function` u bloku agenta (isti `id`) | ne menja se |
| koristim agenta iz drugog sistema | `type: remote_http` + `endpoint` | ne menja se |
| premestim agenta u drugi korak ili fazu | `phase` / `step` | ne menja se |
| isključim agenta | `enabled: false` | ne menja se |
| promenim model učenika | `students: class:` | ne menja se |
| ubacim digitalnog blizanca | nova klasa + `students: class:` | ne menja se |
| dozvolim agentu upis u graf | `write_graph` u agentu + dozvola u `agenti.ttl` | ne menja se |
