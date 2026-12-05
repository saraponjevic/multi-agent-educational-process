# Evaluacija agenata po studijama slučaja

Napravljeno: 05.12.2026. (`python make_evaluation_sheet.py`)

## Pokretanja

| Studija slučaja | Ulaz | Pokretanje (run_*.json) | Materijali |
|---|---|---|---|
| Istorija | config/cases/istorija.yaml | | |
| Biologija | config/cases/biologija.yaml | | |
| Hemija | config/cases/hemija.yaml | | |

Provera: `python check_runs.py ...` (sva tri kompletna i uporediva). Brojke: `python compare_runs.py ...` (output/poredjenje_*.md).

## Kako se ocenjuje

- **Ocena 1–5** po oblasti: 5 = na sva kontrolna pitanja DA, upotrebljivo bez izmena; 3 = upotrebljivo, ali 1–2 problema; 1 = netačno, van teme ili neupotrebljivo.
- Uz ocenu **jedna rečenica zašto** (npr. "3 – zadatak 2 ima pogrešno rešenje").
- **Domenska zavisnost**: niska (ocene slične u sve tri oblasti) / visoka (ocene jako različite).
- **Problem / šta mu treba**: npr. izvor znanja (udžbenik, RAG), tipovi zadataka po oblasti, bolji model.
- Hello world agenti su već upisani: nisu implementirani, pa se ne ocenjuju.

## Faza 1 - Dizajn kurikuluma

Gde gledam: kurikulum.md, izvestaj.md (odeljak 0)

| Agent | Tip | Istorija | Biologija | Hemija | Domenska zavisnost | Problem / šta mu treba |
|---|---|---|---|---|---|---|
| Agent za analizu obrazovnih potreba | LLM | | | | | |
| Agent za analizu predznanja | LLM | | | | | |
| Agent generator ucenika | LLM | | | | | |
| Agent za analizu postojecih kurikuluma | LLM | | | | | |
| Agent za identifikaciju kompetencija | LLM | | | | | |
| Agent za definisanje nastavnih ishoda | LLM | | | | | |
| Agent za strukturiranje nastavnog plana | LLM | | | | | |
| Agent za definisanje pokazatelja ostvarenosti ishoda | kod | | | | | |
| Agent za validaciju kurikuluma | kod | | | | | |
| Agent za generisanje dokumentacije kurikuluma | hello world | – | – | – | – | nije implementiran |

<details><summary>Kontrolna pitanja</summary>

- **Agent za analizu obrazovnih potreba**: Poštuje polja koja sam zadala (ne menja ih)? · Potrebe su realne za taj uzrast? · Studija slučaja je tačna, konkretna i unutar obuhvata? · Ograničenja imaju smisla za oblast?
- **Agent za analizu predznanja**: Predznanje je realno za taj razred? · Ne navodi gradivo same teme kao predznanje? · Razlika između slabijeg, prosečnog i boljeg učenika ima smisla?
- **Agent generator ucenika**: Učenici su raznorodni i realni za tu publiku? · Udeo slabijih/prosečnih/boljih je poštovan?
- **Agent za analizu postojecih kurikuluma**: Izvor je jasno označen (dokument / znanje modela)? · Ishodi i sadržaji odgovaraju programu za taj razred (proveri u udžbeniku/programu)? · Ne izmišlja nazive programa i dokumenata? · Upozorenja o obuhvatu su opravdana?
- **Agent za identifikaciju kompetencija**: Kompetencije su šire od ishoda, a uže od cele oblasti? · Svaka potreba je pokrivena? · Primerene su uzrastu i broju časova?
- **Agent za definisanje nastavnih ishoda**: Ishodi su merljivi (aktivni glagol)? · Primereni su razredu? · Svi su unutar obuhvata (ništa iz "ne ulazi")? · Preduslovi među ishodima imaju smisla?
- **Agent za strukturiranje nastavnog plana**: Svaki ishod je pokriven? · Redosled poštuje preduslove? · Staje u zadati broj časova?
- **Agent za definisanje pokazatelja ostvarenosti ishoda**: Pokazatelji su konkretni (šta učenik pokazuje)? · Odgovaraju ishodima?
- **Agent za validaciju kurikuluma**: Pronađeni problemi su stvarni problemi? · Promaklo mu je nešto očigledno?

</details>

**Zaključak za fazu:** 

## Faza 2 - Kreiranje nastavnih sadrzaja

Gde gledam: lekcije.md, zadaci.md

| Agent | Tip | Istorija | Biologija | Hemija | Domenska zavisnost | Problem / šta mu treba |
|---|---|---|---|---|---|---|
| Agent za generisanje lekcija | LLM | | | | | |
| Agent za izbor instrukcione strategije | hello world | – | – | – | – | nije implementiran |
| Agent za planiranje nastavnih aktivnosti | hello world | – | – | – | – | nije implementiran |
| Agent za generisanje primera | kod | | | | | |
| Agent za generisanje zadataka | LLM | | | | | |
| Agent za resavanje zadataka | LLM | | | | | |
| Agent za proveru kvaliteta materijala | kod | | | | | |
| Agent za formatiranje i eksport | kod | | | | | |
| Agent za organizaciju i distribuciju materijala | hello world | – | – | – | – | nije implementiran |

<details><summary>Kontrolna pitanja</summary>

- **Agent za generisanje lekcija**: Činjenično tačno? · Primereno uzrastu (jezik, dužina, složenost)? · Prati ishode i studiju slučaja? · Ne izlazi van obuhvata?
- **Agent za generisanje primera**: Primeri su tačni? · Odgovaraju oblasti i uzrastu?
- **Agent za generisanje zadataka**: Rešenja su tačna? · Vrsta zadataka odgovara oblasti (nema veštačkog računa)? · Težina odgovara uzrastu? · Zadaci su unutar obuhvata?
- **Agent za resavanje zadataka**: Kad se ne slaže sa rešenjem, da li je stvarno greška u zadatku?
- **Agent za proveru kvaliteta materijala**: Primedbe su opravdane? · Promaklo mu je nešto očigledno?
- **Agent za formatiranje i eksport**: Dokumenti su pregledni i potpuni?

</details>

**Zaključak za fazu:** 

## Faza 3 - Realizacija nastave

Gde gledam: platforma: snimak pokretanja (ucionica), izvestaj.md

| Agent | Tip | Istorija | Biologija | Hemija | Domenska zavisnost | Problem / šta mu treba |
|---|---|---|---|---|---|---|
| Agent za pripremu nastavnog scenarija | hello world | – | – | – | – | nije implementiran |
| Agent za upravljanje ucionicom (Classroom Controller) | hello world | – | – | – | – | nije implementiran |
| Agent nastavnik (Teaching Agent) | LLM | | | | | |
| Agent za upravljanje stanjem znanja ucenika | kod | | | | | |
| Agent za pracenje nastavnih aktivnosti | hello world | – | – | – | – | nije implementiran |
| Agent za proveru tacnosti materijala | hello world | – | – | – | – | nije implementiran |
| Agent za izvestavanje o realizaciji nastave | hello world | – | – | – | – | nije implementiran |
| Aktivnost: ucenici usvajaju deo lekcije | aktivnost (kod) | | | | | |
| Model ucenika (SimpleStudent) | LLM + kod | | | | | |

<details><summary>Kontrolna pitanja</summary>

- **Agent nastavnik (Teaching Agent)**: Delovi časa su logičnim redom? · Objašnjenja su primerena uzrastu? · Pokriva celu lekciju?
- **Agent za upravljanje stanjem znanja ucenika**: Procena znanja odgovara onome što je učenik stvarno usvojio?
- **Aktivnost: ucenici usvajaju deo lekcije**: Usvajanje delova lekcije izgleda realno za taj nivo učenika?
- **Model ucenika (SimpleStudent)**: Usvajanje ima logiku (preduslovi, redosled) ili je nasumično? (vidi compare_runs: "propušten RANIJI deo") · Odgovori na testu odgovaraju onome što učenik "zna"? · Napredni ima bolji rezultat od početnika? (compare_runs: redosled po nivou)

</details>

**Zaključak za fazu:** 

## Faza 4 - Evaluacija i unapredjenje

Gde gledam: test.md, izvestaj.md

| Agent | Tip | Istorija | Biologija | Hemija | Domenska zavisnost | Problem / šta mu treba |
|---|---|---|---|---|---|---|
| Agent za generisanje testova | LLM | | | | | |
| Agent za proveru obuhvata | LLM | | | | | |
| Agent za ocenjivanje odgovora | LLM | | | | | |
| Agent za analizu gresaka ucenika | hello world | – | – | – | – | nije implementiran |
| Agent za analizu ostvarenosti nastavnih ciljeva | kod | | | | | |
| Agent za adaptivno prilagodjavanje nastave | kod | | | | | |
| Agent za evaluaciju celokupnog kurikuluma | kod | | | | | |
| Agent za evaluaciju kvaliteta (Evaluator Agent) | kod | | | | | |
| Agent za optimizaciju (Optimizer Agent) | kod | | | | | |
| Agent za upravljanje povratnom spregom | kod | | | | | |
| Agent za generisanje zavrsnog izvestaja | kod | | | | | |
| Aktivnost: polaganje testa | aktivnost (kod) | | | | | |

<details><summary>Kontrolna pitanja</summary>

- **Agent za generisanje testova**: Svako pitanje proverava neki ishod? · Tačan odgovor je zaista tačan? · Pitanja su primerena uzrastu i unutar obuhvata?
- **Agent za proveru obuhvata**: Pogoci "van obuhvata" su stvarni (proveri citate)? · Nije prijavio pogrešne ponuđene odgovore i usputna pominjanja kao izlazak van obuhvata? · Nije propustio očigledan izlazak van obuhvata (uporedi sa svojim čitanjem materijala)?
- **Agent za ocenjivanje odgovora**: Da li bih ja dala iste poene? · Komentari su opravdani?
- **Agent za analizu ostvarenosti nastavnih ciljeva**: Ostvarenost ishoda odgovara rezultatima testa?
- **Agent za adaptivno prilagodjavanje nastave**: Predlozi prilagođavanja imaju smisla?
- **Agent za evaluaciju celokupnog kurikuluma**: Ocena kurikuluma je opravdana?
- **Agent za evaluaciju kvaliteta (Evaluator Agent)**: Ocena kvaliteta je opravdana?
- **Agent za optimizaciju (Optimizer Agent)**: Predlozi poboljšanja su konkretni i izvodljivi?
- **Agent za upravljanje povratnom spregom**: Odluka o doradi je opravdana?
- **Agent za generisanje zavrsnog izvestaja**: Izveštaj je tačan i potpun?
- **Aktivnost: polaganje testa**: Odgovori učenika liče na odgovore pravih učenika tog nivoa?

</details>

**Zaključak za fazu:** 

## Zaključci

- **Agenti koji rade dobro u sve tri oblasti (domenski nezavisni):** 
- **Agenti koji zavise od domena i šta im treba:** 
- **Obuhvat (da li je nešto iz "ne ulazi" procurelo):** 
- **Model učenika:** 
- **Prioritet za zamenu / poboljšanje:** 
