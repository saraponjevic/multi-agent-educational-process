# Evaluacija sistema na tri studije slučaja – rezime (evaluacija 02)

Datum: 15.12.2026. · Prethodna evaluacija: [../01/rezime-evaluacije.md](../01/rezime-evaluacije.md)

## 1. Glavni zaključci

1. **Simulirani učenik sada uči kao pravi učenik – najveći napredak.**
   U prvoj evaluaciji učenik je za svaki deo časa „bacao kockicu“ i mogao je da nauči nešto bez onoga što mu prethodi.
   Sada uči po prostoru znanja: ne može da savlada ishod ako ne zna njegove preduslove, a ono što zna od ranije
   ne „zaboravlja“. Učenje bez preduslova je praktično nestalo.
   Na testu odgovara po BLIM modelu, pa se tačno vidi zašto je neko pitanje tačno ili netačno.

2. **Greške se sada ispravljaju tamo gde nastanu – kad ih evaluator vidi.**
   U istoriji je ispravljena glavna greška (Lepenski Vir je sada „iz kasnog mezolita“, a neolitski nalazi su premešteni
   na Vinču), u biologiji nerealan podatak o korenu, a preduslovi među ishodima su logičniji.
   Nestala je i greška o disanju biljke i ishod koji se nije mogao proveriti zadatkom.

3. **Ali evaluatori ne vide sve greške, a ispravka je ponekad delimična.**
   U hemiji evaluatori nisu našli nijednu grešku (formula CO₂ koja ne ulazi u kurs, netačna tvrdnja o rđanju),
   pa je ceo kurs ostao isti kao u prvoj evaluaciji. U istoriji je lekcija ispravljena samo delimično: uvod kaže
   da je Lepenski Vir mezolitski, a primer i zadaci ga i dalje koriste kao dokaz paleolitskog života.

4. **Sistem sada pošteno ocenjuje sebe – koliko mu evaluatori dozvole.**
   Rezultati su niži, ali realniji (početnik sada ima 12–17 poena), manje ishoda je „ostvareno“ (granica 70%),
   a ocena kvaliteta pada kad sistem vidi greške (istorija 53). Tamo gde evaluatori ništa nisu našli (hemija),
   ocena je i dalje lažno visoka (84.4).

5. **Kursevi iz različitih predmeta i dalje izgledaju slično** (isti oblik lekcije, 4–5 zadataka, 3–4 ishoda),
   jer to određuju uputstva agentima – to je svojstvo sistema, a ne greška.

---

## 2. Šta je urađeno

Iste tri studije slučaja kao u evaluaciji 01 (5. razred: istorija – praistorija, biologija – građa biljke,
hemija – hemijske reakcije), sa istim ulazom i istim uslovima (model `openai/gpt-oss-120b`, seed 42, 4 učenika,
1 čas, bez dorade). Između dve evaluacije sistem je promenjen ovako (po sugestijama profesora i asistenta):

| Izmena | Na šta odgovara |
|---|---|
| Novi simulirani učenik: **prostor znanja** nad ishodima + učenje po preduslovima | „učenik usvoji treći korak, a drugi nije“ |
| Odgovori na testu po modelu **BLIM** (slučajna greška / srećan pogodak) | simulacija iz literature, ne „kako je model odglumio“ |
| **Evaluator kurikuluma** (studija slučaja, ishodi) i **evaluator lekcije** | „greška se provuče kroz ceo sistem, niko je ne primeti“ |
| Agenti za studiju slučaja, ishode i lekciju **pre predaje isprave** ono što evaluator nađe | greška se ispravlja tamo gde je nastala |
| **Ocena kvaliteta** = pola rezultat učenika, pola kvalitet materijala; ishod ostvaren tek od **70%** | „sistem misli da je sve prošlo dobro“ |
| Stanje znanja dosledno u celom sistemu; popravljena greška u redosledu agenata | pouzdanost rezultata |

| Studija slučaja | Evaluacija 01 | Evaluacija 02 |
|---|---|---|
| Istorija | run_20261205_124221 | run_20261213_221326 |
| Biologija | run_20261205_125234 | run_20261214_103425 |
| Hemija | run_20261205_130001 | run_20261214_103634 |

Detaljna ocena svakog agenta: [evaluacija-agenata.md](evaluacija-agenata.md).

---

## 3. Stanje implementacije agenata po fazama


### Faza 1 - Dizajn kurikuluma  (10 od 11 implementirano)

| Agent | Šta radi | Stanje |
|---|---|---|
| Agent za analizu obrazovnih potreba | određuje oblast, potrebe, studiju slučaja i ograničenja; studiju slučaja pre predaje proveri evaluator i ona se ispravi | implementiran (LLM) |
| Agent za analizu predznanja | procenjuje šta učenici znaju pre časa, po nivoima | implementiran (LLM) |
| Agent generator ucenika | pravi simulirane učenike (ime, opis, nivo, predznanje) | implementiran (LLM) |
| Agent za analizu postojecih kurikuluma | opisuje šta nastavni program predviđa za temu i uzrast | implementiran (LLM) |
| Agent za identifikaciju kompetencija | iz potreba izvodi kompetencije koje kurs razvija | implementiran (LLM) |
| Agent za definisanje nastavnih ishoda | piše merljive ishode, nivo težine i preduslove; pre predaje ih proveri evaluator i oni se isprave | implementiran (LLM) |
| Agent za strukturiranje nastavnog plana | raspoređuje ishode i teme po časovima | implementiran (LLM) |
| Agent za definisanje pokazatelja ostvarenosti ishoda | dodaje uz svaki ishod po čemu se vidi da je ostvaren | implementiran (bez LLM-a) – ali samo prenosi pokazatelj od agenta za ishode |
| Agent za validaciju kurikuluma | proverava da kurikulumu ništa ne fali (pravila nad grafom) | implementiran (bez LLM-a) |
| Evaluator kurikuluma | NOV: proverava studiju slučaja i ishode (činjenice, realnost, preduslovi, merljivost, nivo) | implementiran (LLM) |
| Agent za generisanje dokumentacije kurikuluma | trebalo bi da napravi dokument kurikuluma | hello world – nije implementiran |

### Faza 2 - Kreiranje nastavnih sadrzaja  (7 od 10 implementirano)

| Agent | Šta radi | Stanje |
|---|---|---|
| Agent za generisanje lekcija | piše lekciju; pre predaje je proveri evaluator lekcije i ona se ispravi | implementiran (LLM) |
| Agent za izbor instrukcione strategije | trebalo bi da izabere način predavanja | hello world – nije implementiran |
| Agent za planiranje nastavnih aktivnosti | trebalo bi da isplanira aktivnosti na času | hello world – nije implementiran |
| Agent za generisanje primera | pravi zbirku rešenih primera | implementiran (bez LLM-a) – ali samo kopira rešeni primer iz lekcije |
| Agent za generisanje zadataka | pravi zadatke za vežbu sa rešenjima | implementiran (LLM) |
| Agent za resavanje zadataka | sam rešava zadatke i proverava da li se slaže sa autorom | implementiran (LLM) |
| Evaluator lekcije | NOV: proverava lekciju (činjenice, uzrast, obuhvat, logika) sa citatom | implementiran (LLM) |
| Agent za proveru kvaliteta materijala | proverava da materijali imaju sve delove i rešenja; uključuje i primedbe evaluatora lekcije | implementiran (bez LLM-a) |
| Agent za formatiranje i eksport | slaže materijale u dokumente (kurikulum, lekcije, zadaci) | implementiran (bez LLM-a) |
| Agent za organizaciju i distribuciju materijala | trebalo bi da organizuje i podeli materijale | hello world – nije implementiran |

### Faza 3 - Realizacija nastave  (2 od 7 implementirano)

| Agent | Šta radi | Stanje |
|---|---|---|
| Agent za pripremu nastavnog scenarija | trebalo bi da napravi scenario časa | hello world – nije implementiran |
| Agent za upravljanje ucionicom (Classroom Controller) | trebalo bi da upravlja tokom časa | hello world – nije implementiran |
| Agent nastavnik (Teaching Agent) | deli lekciju na delove i predaje ih učenicima jedan po jedan | implementiran (LLM) |
| Agent za upravljanje stanjem znanja ucenika | preuzima stanje znanja svakog učenika posle časa (od modela učenika) | implementiran (bez LLM-a) |
| Agent za pracenje nastavnih aktivnosti | trebalo bi da prati aktivnosti na času | hello world – nije implementiran |
| Agent za proveru tacnosti materijala | trebalo bi da proveri da li je sadržaj tačan | hello world – nije implementiran |
| Agent za izvestavanje o realizaciji nastave | trebalo bi da napiše izveštaj o času | hello world – nije implementiran |
| Aktivnost: ucenici usvajaju deo lekcije | posle svakog dela časa svaki učenik ga usvoji ili ne (po modelu učenika) | aktivnost (korak simulacije, nije agent) |
| Model učenika (KnowledgeSpaceStudent) | NOV: stanje znanja po prostoru znanja, učenje po preduslovima, test po BLIM-u | implementiran (kod + LLM za tekst odgovora) |

### Faza 4 - Evaluacija i unapredjenje  (10 od 11 implementirano)

| Agent | Šta radi | Stanje |
|---|---|---|
| Agent za generisanje testova | pravi završni test (pitanja sa ponuđenim i otvorenim odgovorima) | implementiran (LLM) |
| Agent za proveru obuhvata | proverava da li materijali obrađuju ono što ne ulazi u kurs | implementiran (LLM) |
| Agent za ocenjivanje odgovora | boduje odgovore učenika na testu | implementiran (LLM) |
| Agent za analizu gresaka ucenika | trebalo bi da analizira greške učenika | hello world – nije implementiran |
| Agent za analizu ostvarenosti nastavnih ciljeva | računa koliko je razred uspešan po ishodu (ostvaren od 70%) | implementiran (bez LLM-a) |
| Agent za adaptivno prilagodjavanje nastave | predlaže svakom učeniku šta da uči sledeće | implementiran (bez LLM-a) |
| Agent za evaluaciju celokupnog kurikuluma | pokreće sva pravila nad grafom i nalazi problem i odgovornog | implementiran (bez LLM-a) |
| Agent za evaluaciju kvaliteta (Evaluator Agent) | ocena kvaliteta: pola rezultat učenika, pola kvalitet materijala | implementiran (bez LLM-a) |
| Agent za optimizaciju (Optimizer Agent) | predlaže šta treba doraditi | implementiran (bez LLM-a) |
| Agent za upravljanje povratnom spregom | odlučuje da li treba dorada i na koju fazu | implementiran (bez LLM-a) |
| Agent za generisanje zavrsnog izvestaja | pravi završni izveštaj simulacije | implementiran (bez LLM-a) |
| Aktivnost: polaganje testa | učenici rade test; odluku tačno/netačno donosi BLIM | aktivnost (korak simulacije, nije agent) |

**Ukupno:** 29 od 39 agenata je implementirano, 10 su hello world (isto kao u 01). Dodata su dva nova agenta (evaluator kurikuluma, evaluator lekcije) i novi model učenika.

---

## 4. Faza 1 – Dizajn kurikuluma

| | Istorija 01 → 02 | Biologija 01 → 02 | Hemija 01 → 02 |
|---|---|---|---|
| Kompetencije / ishodi | 3 / 4 → 3 / 4 | 3 / 5 → 3 / 3 | 3 / 4 → 3 / 4 |
| Ishodi po Blumu | ima „sintezu“ → razumevanje 2, primena 1, analiza 1 | pamćenje 1, razumevanje 3, analiza 1 → pamćenje, razumevanje, primena | isto (i dalje „sinteza“) |
| Veze preduslova / najduži lanac | 3 / 3 → 4 / 3 | 6 / 3 → 2 / 3 | 3 / 4 → 3 / 4 |
| Ispravke pre predaje | – → studija slučaja (2 greške), ishodi (1 greška) | – → studija slučaja (1 greška) | – → ništa nije nađeno |
| Evaluator kurikuluma na kraju faze | – → nema problema | – → nema problema | – → nema problema |

**Zaključci:**
- **Istorija:** studija slučaja je ispravljena na izvoru (Lepenski Vir iz mezolita, neolit na Vinči), a O4 sada zahteva
  i O1 – redosled ishoda je logičniji nego u 01, i više nema precenjene težine („sinteza“).
- **Biologija:** ispravljen je nerealan podatak o korenu (30 cm → 1,5 m). Nova studija slučaja dala je drugačije
  kompetencije i ishode: **nema više ishoda „u grupi diskutuje“** koji se nije mogao proveriti, ali je izgubljeno
  grananje (koren, stablo i list sada su jedan ishod).
- **Hemija:** evaluator nije našao ništa, pa je sve ostalo kao u 01 (formula u studiji slučaja, dva ista ishoda).
- Potrebe i kompetencije i dalje uglavnom prepričavaju zadati obuhvat; to se nije menjalo.

---

## 5. Faza 2 – Kreiranje nastavnih sadržaja

| | Istorija 01 → 02 | Biologija 01 → 02 | Hemija 01 → 02 |
|---|---|---|---|
| Lekcija (reči) | 370 → 401 | 502 → 428 | 462 → 462 (ista lekcija) |
| Zadaci (broj) | 4 → 5 | 4 → 5 | 4 → 4 (isti zadaci) |
| Ispravka lekcije pre predaje | – → 1 greška, ispravljeno | – → ništa nije nađeno | – → ništa nije nađeno |
| Evaluator lekcije na konačnoj lekciji | – → 3 primedbe | – → nema problema | – → nema problema |
| Primedbe provere kvaliteta | 0 → 4 | 1 → 0 | 0 → 0 |
| Rešavač se ne slaže sa autorom | 0 → 1 | 0 → 0 | 0 → 0 |

**Zaključci:**
- **Biologija je najviše napredovala:** nema više greške „biljka pri disanju izdiše kiseonik“, svaki ishod ima zadatak.
  Ali lekcija i dalje koristi pojmove preteške za 5. razred (ksilem, floem, hloroplasti) i ima netačnost o floemu,
  a evaluator to nije primetio.
- **Istorija – ispravka je delimična:** evaluator je našao grešku i lekcija je ispravljena u uvodu („mezolitsko
  nalazište Lepenski Vir“), ali rešeni primer, rezime i zadaci i dalje kažu da Lepenski Vir dokazuje paleolitski
  način života. Agent ispravlja rečenicu koju evaluator citira, a ne celu lekciju.
- **Evaluator lekcije** hvata krupne činjenične greške (istorija), a propušta uzrast i obuhvat (biologija, hemija);
  jednom je i sam pogrešio (tvrdio je da je ispravno „prije nove ere“ umesto „pre nove ere“).
- **Provera kvaliteta sada vidi i sadržaj** (preko evaluatora) – u istoriji 4 primedbe umesto 0.

### Greške iz evaluacije 01 – šta je ispravljeno

| Predmet | Greška iz 01 | Stanje u 02 |
|---|---|---|
| Istorija | Lepenski Vir „iz kasnog paleolita“ u studiji slučaja | **ispravljeno** („iz kasnog mezolita“) |
| Istorija | neolitske kuće i žito „na istom mestu“ (Lepenski Vir) | **ispravljeno** (Vinča) |
| Istorija | Lepenski Vir kao primer paleolitskog života u lekciji i zadacima | **delimično** – uvod ispravljen, primer, rezime i zadaci nisu |
| Biologija | biljka pri disanju „izdiše kiseonik“ (lekcija i test) | **ispravljeno** – test sada: „disanje – otpuštanje ugljen-dioksida“ |
| Biologija | koren od 30 cm kod drveta od 5 m | **ispravljeno** (1,5 m) |
| Biologija | ishod „u grupi diskutuje“ bez zadatka | **ispravljeno** (ishod više ne postoji, svi ishodi imaju zadatak) |
| Biologija | ksilem i floem (preteško za 5. razred) | **nije ispravljeno** |
| Hemija | formula CO₂ i Fe₂O₃, iako formule ne ulaze | **nije ispravljeno** (evaluator nije primetio) |
| Hemija | rđanje „oslobađa gas i toplotu“ (i „tačan odgovor“ na testu) | **nije ispravljeno** |
| Hemija | „reakcija mora imati svih 5 znakova“ | **nije ispravljeno** |

Od 10 grešaka iz evaluacije 01: **5 ispravljeno, 1 delimično, 4 nije** – sve neispravljene su one koje evaluatori nisu videli.

---

## 6. Faza 3 – Realizacija nastave

| | Istorija 01 → 02 | Biologija 01 → 02 | Hemija 01 → 02 |
|---|---|---|---|
| Model učenika | „kockica“ → prostor znanja + BLIM | isto | isto |
| Delova časa | 9 → 14 | 8 → 8 | 10 → 10 |
| Usvojeno **bez preduslova** (između ishoda) | 3 od 22 → **0 od 34** | 4 od 20 → **0 od 18** | 3 od 26 → **1 od 24** |
| Usvojeno, a propušten raniji korak istog ishoda | 13 od 22 (59%) → 15 od 34 (44%) | 2 od 20 (10%) → 2 od 18 (11%) | 11 od 26 (42%) → 6 od 24 (25%) |
| Stanje znanja posle časa (slabiji / prosečni / prosečni / bolji) | – → {} / {O1–O4} / {O1} / {O1–O3} | – → {} / {O1–O3} / {O1} / {O1–O3} | – → {} / {O1–O4} / {O1, O2} / {O1–O4} |

**Zaključci:**
- **Učenje bez preduslova je praktično nestalo** – to je bio glavni problem iz evaluacije 01.
- **Preskakanje koraka unutar istog ishoda je ređe** u istoriji i hemiji; nije nula jer je to pravilo namerno blaže
  (propušten korak samo prepolovi šansu, a ne zatvara put).
- **Bolji učenik više ne „zaboravlja“** ono što zna od ranije, pa više ne zaostaje za prosečnim zbog toga.
- **Početnik se brzo „zaglavi“:** ako propusti prve, osnovne delove, ne može dalje (stanje {} u sva tri predmeta).
  To je realno, ali je možda prestrogo – parametri se mogu podesiti.
- Stanje znanja je sada isto u celom sistemu (čas, test, izveštaj, graf).
- Nastavnik u istoriji pravi 14 delova (uputstvo dozvoljava 8), jer je lekcija duža.

---

## 7. Faza 4 – Evaluacija i unapređenje

| | Istorija 01 → 02 | Biologija 01 → 02 | Hemija 01 → 02 |
|---|---|---|---|
| Prosek na testu | 76.6 → 61.0 | 73.8 → 68.8 | 75.0 → 68.8 |
| Prosek: slabiji / prosečni / bolji | 43.8 / 87.5 / 87.5 → 12.5 / 71.9 / 87.5 | 45.0 / 77.5 / 95.0 → 16.7 / 79.2 / 100 | 43.8 / 78.2 / 100 → 12.5 / 81.2 / 100 |
| Ostvareni ishodi | 4 od 4 → **1 od 4** | 5 od 5 → **2 od 3** | 4 od 4 → **2 od 4** |
| Ocena kvaliteta | 76.6 → **53.0** | 73.8 → **84.4** | 75.0 → **84.4** |
| Prekršena pravila za doradu | 0 → 0 | 1 → **0** | 0 → 0 |
| Povratna sprega traži doradu | ne → **da** (53 < 60) | ne → ne | ne → ne |

**Zaključci:**
- **Rezultati su niži, ali realniji:** razlika između početnika i boljeg učenika je mnogo veća (npr. 12.5 prema 87.5),
  a redosled slabiji < prosečni < bolji važi u sva tri predmeta.
- **Granica od 70%** pokazuje da učenici nisu savladali sve ishode (u 01 sistem je tvrdio da jesu).
- **Ocena kvaliteta sada reaguje na materijale:** u istoriji je pala na 53, jer je sistem video greške, pa povratna
  sprega traži doradu. U biologiji i hemiji je 84.4 – u hemiji **lažno visoka**, jer su materijali isti kao u 01, sa greškama.
- **Test i dalje može da „nagradi“ grešku** (hemija: „rđanje stvara gasove“ kao tačan odgovor), jer pitanja nemaju evaluatora.
- **Nov problem:** stanje znanja **posle testa** računa se samo iz poena, pa srećan pogodak može da „savlada“ ishod bez
  njegovog preduslova (npr. početnik posle testa „zna“ O2, a ne zna O1). Ono bi trebalo da se izvodi u skladu sa
  prostorom znanja.

---

## 8. Napredak u odnosu na evaluaciju 01

| Problem iz evaluacije 01 | Evaluacija 02 | Ocena |
|---|---|---|
| Učenik uči nasumično, bez preduslova | 0–1 slučaj (ranije 3–4); stanje znanja uvek poštuje preduslove | **rešeno** |
| Učenik „zaboravlja“ ono što zna od ranije | ne zaboravlja | **rešeno** |
| Odgovori na testu zavise od toga kako je model „odglumio“ | odluka po BLIM-u, objašnjiva | **rešeno** |
| Sistem misli da je sve uspešno (svi ishodi, ocena 74–77) | granica 70%, ocena gleda i materijale | **delimično** – zavisi od evaluatora |
| Greška se provuče kroz ceo sistem, niko je ne primeti | evaluatori + ispravka na izvoru | **delimično** – 5 od 10 grešaka ispravljeno |
| Nemerljiv ishod (biologija) | nema ga | **rešeno** |
| Pogrešni preduslovi među ishodima (istorija) | ispravljeni | **rešeno** u istoriji |
| Greške obuhvata (formule u hemiji) | i dalje tu | **nije rešeno** |
| Preteški pojmovi za uzrast (biologija) | i dalje tu | **nije rešeno** |
| Kursevi izgledaju isto u svim predmetima | isto | svojstvo sistema (ne menja se) |

---

## 9. Šta dalje (predlozi po važnosti)

1. **Izvodi iz udžbenika za evaluatore** (`textbook_source`) – evaluatori iz znanja modela propuštaju greške obuhvata
   i uzrasta i ponekad i sami greše; sa udžbenikom bi provera bila pouzdanija. Kod je spreman.
2. **Ispravka cele lekcije, ne samo citirane rečenice** (ili drugi krug ispravke) – da lekcija ne protivreči sebi.
3. **Evaluator i za zadatke i test** – da „tačan odgovor“ na testu ne nagrađuje grešku.
4. **Stanje znanja posle testa po prostoru znanja** (najverovatnije ispravno stanje za date odgovore, po BLIM-u),
   i ista granica (70%) u adaptivnom prilagođavanju.
5. **Podešavanje učenika** – blaži početak za početnika; po potrebi strožije pravilo za korake unutar ishoda.
6. **Više časova i više učenika** – bogatiji prostor znanja i stabilnije brojke.

---

## 10. Ograničenja ove evaluacije

- Tri studije slučaja, po jedan čas, 4 učenika – slučajnost i dalje utiče na brojke.
- Materijali u istoriji i biologiji su se promenili (zbog ispravki), pa se rezultati učenika ne porede na istim
  materijalima; čist efekat novog učenika na **istim** materijalima pokazan je ranije (istorija: preskakanje koraka 13 → 4,
  usvajanje bez preduslova 3 → 0).
- Ocenu je dala jedna osoba; činjenične tvrdnje treba proveriti u udžbeniku.
- Svi agenti i evaluatori koriste isti jezički model – evaluator zato često ne vidi greške koje je model napravio.
