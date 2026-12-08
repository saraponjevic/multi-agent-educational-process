# Evaluacija sistema na tri studije slučaja – rezime

Ispravljeno: 08.12.2026.

## 1. Glavni zaključci

1. **Sistem poštuje ono što korisnik zada, ali tada prvi agenti nemaju šta da rade.**
   Kad na početku precizno navedemo šta ulazi u kurs, sistem se toga drži. Međutim, agenti koji na početku treba da
   osmisle šta je učenicima potrebno i koje sposobnosti kurs razvija tada samo prepričaju ono što smo već zadali.
   Na kraju se ista misao ponovi tri puta, samo drugim rečima.

2. **Kursevi iz različitih predmeta izgledaju isto.**
   U istoriji, biologiji i hemiji dobili smo isti broj ishoda, lekciju sa istim delovima, po četiri zadatka i test
   iste dužine. Razlog je to što ovo određuju uputstva koja agenti dobijaju, a ne sam predmet. Predmet se vidi samo
   u tome kojim redom se gradivo uči (u hemiji korak po korak, u biologiji deo po deo) i na koliko delova se čas deli.

3. **Ono što se najviše razlikuje od predmeta do predmeta je tačnost.**
   Agenti koji pišu sadržaj (primer za kurs, lekciju, zadatke i test) prave činjenične greške, i to u svakom predmetu
   drugačije. Na primer, u istoriji je arheološko nalazište smešteno u pogrešan period, a u biologiji piše da biljka
   pri disanju izdiše kiseonik.

4. **Jedna greška se provuče kroz ceo kurs, a niko je ne primeti.**
   Ako je greška u primeru na početku, ona se ponovi u lekciji, pa u zadacima, pa na testu. Sistem ima nekoliko
   provera, ali sve one gledaju samo da li nešto postoji (ima li lekcija sve delove, ima li zadatak rešenje),
   a nijedna ne proverava da li je to što piše tačno.

5. **Simulirani učenik ne uči kao pravi učenik.**
   Za svaki deo časa on praktično „baci kockicu“ da li ga je razumeo. Ne gleda da li je razumeo prethodni korak,
   niti koristi ono što već zna. Zato se dešava da „razume“ treći korak, a da drugi nije. U istoriji se to desilo
   kod 13 od 22 naučena dela časa.

6. **Sistem misli da je sve prošlo dobro, iako nije.**
   Prema sistemu, učenici su ostvarili sve ishode, a kurs je dobio ocenu kvaliteta između 74 i 77. Ali ta ocena je samo
   prosek učenika na testu – ne govori ništa o tome da li su materijali tačni. Test je čak nagrađivao netačne odgovore
   preuzete iz lekcije.

7. **Neki agenti postoje samo na papiru.**
   Od 37 agenata, 10 još ne radi ništa stvarno. Pored toga, neki agenti koji rade zapravo samo prepisuju ono što je
   napravio neko drugi – na primer, agent za primere samo kopira primer iz lekcije.

---

## 2. Šta je urađeno

Sistem je pokrenut na **tri nastavne jedinice za 5. razred osnovne škole**, iz tri različita
predmeta, sa precizno zadatim ulazom (ciljna grupa, predmet, broj časova, šta ulazi i šta ne ulazi u kurs).
Zatim je za **svaki agent i svaku fazu** ručno ocenjeno šta radi dobro, koji su problemi, koliko zavisi od predmeta
i šta mu treba.

### Studije slučaja

| | Istorija | Biologija | Hemija |
|---|---|---|---|
| Nastavna jedinica | Praistorija – kameno doba | Građa biljke – koren, stablo i list | Hemijske reakcije |
| Vrsta znanja | činjenice, hronologija, izvori | opisno, delovi jedne celine | postupno, korak po korak |
| Ulazi | paleolit i neolit, način života, promene u neolitu, arheološki nalazi | delovi biljke i uloga svakog dela | fizička i hemijska promena, znaci reakcije, reaktanti i produkti, zapis rečima |
| Ne ulazi | metalno doba, prve civilizacije i pismo | cvet i razmnožavanje, jednačina fotosinteze, ćelije i tkiva | hemijske formule, izjednačavanje jednačina, mol i računski zadaci |

**Isti uslovi za sva tri slučaja:** model `openai/gpt-oss-120b`, isti `random_seed` (42), 4 generisana učenika
(1 slabiji, 2 prosečna, 1 bolji), 1 čas od 45 minuta, bez povratne sprege (dorada isključena, da se oceni prvi prolaz).
Sva tri pokretanja su kompletna (bez grešaka i preskočenih agenata) i uporediva.

Od 37 agenata u sistemu, **10 je još „hello world“** (nisu implementirani) – oni se ne ocenjuju.


---

## 3. Stanje implementacije agenata po fazama


### Faza 1 - Dizajn kurikuluma  (9 od 10 implementirano)

| Agent | Šta radi | Stanje |
|---|---|---|
| Agent za analizu obrazovnih potreba | određuje oblast, potrebe učenika, studiju slučaja i ograničenja kursa | implementiran (LLM) |
| Agent za analizu predznanja | procenjuje šta učenici znaju pre časa, po nivoima (slabiji, prosečni, bolji) | implementiran (LLM) |
| Agent generator ucenika | pravi simulirane učenike (ime, opis, nivo, predznanje) | implementiran (LLM) |
| Agent za analizu postojecih kurikuluma | opisuje šta nastavni program predviđa za temu i uzrast | implementiran (LLM) |
| Agent za identifikaciju kompetencija | iz potreba izvodi kompetencije koje kurs razvija | implementiran (LLM) |
| Agent za definisanje nastavnih ishoda | piše merljive ishode, njihov nivo težine i redosled (preduslove) | implementiran (LLM) |
| Agent za strukturiranje nastavnog plana | raspoređuje ishode i teme po časovima | implementiran (LLM) |
| Agent za definisanje pokazatelja ostvarenosti ishoda | dodaje uz svaki ishod po čemu se vidi da je ostvaren | implementiran (bez LLM-a) – ali samo prenosi pokazatelj koji je napisao agent za ishode |
| Agent za validaciju kurikuluma | proverava da kurikulumu ništa ne fali (pravila nad grafom) | implementiran (bez LLM-a, pravila/račun) |
| Agent za generisanje dokumentacije kurikuluma | trebalo bi da napravi dokument kurikuluma | hello world – nije implementiran |

### Faza 2 - Kreiranje nastavnih sadrzaja  (6 od 9 implementirano)

| Agent | Šta radi | Stanje |
|---|---|---|
| Agent za generisanje lekcija | piše lekciju (uvod, objašnjenje, rešen primer, česte greške, rezime, pitanja) | implementiran (LLM) |
| Agent za izbor instrukcione strategije | trebalo bi da izabere način predavanja | hello world – nije implementiran |
| Agent za planiranje nastavnih aktivnosti | trebalo bi da isplanira aktivnosti na času | hello world – nije implementiran |
| Agent za generisanje primera | pravi zbirku rešenih primera | implementiran (bez LLM-a) – ali samo kopira rešeni primer iz lekcije |
| Agent za generisanje zadataka | pravi zadatke za vežbu sa rešenjima | implementiran (LLM) |
| Agent za resavanje zadataka | sam rešava zadatke i proverava da li se slaže sa autorom | implementiran (LLM) |
| Agent za proveru kvaliteta materijala | proverava da materijali imaju sve delove i rešenja | implementiran (bez LLM-a, pravila/račun) |
| Agent za formatiranje i eksport | slaže materijale u dokumente (kurikulum, lekcije, zadaci) | implementiran (bez LLM-a, pravila/račun) |
| Agent za organizaciju i distribuciju materijala | trebalo bi da organizuje i podeli materijale | hello world – nije implementiran |

### Faza 3 - Realizacija nastave  (2 od 7 implementirano)

| Agent | Šta radi | Stanje |
|---|---|---|
| Agent za pripremu nastavnog scenarija | trebalo bi da napravi scenario časa | hello world – nije implementiran |
| Agent za upravljanje ucionicom (Classroom Controller) | trebalo bi da upravlja tokom časa | hello world – nije implementiran |
| Agent nastavnik (Teaching Agent) | deli lekciju na delove i predaje ih učenicima jedan po jedan | implementiran (LLM) |
| Agent za upravljanje stanjem znanja ucenika | računa šta je svaki učenik naučio na času | implementiran (bez LLM-a, pravila/račun) |
| Agent za pracenje nastavnih aktivnosti | trebalo bi da prati aktivnosti na času | hello world – nije implementiran |
| Agent za proveru tacnosti materijala | trebalo bi da proveri da li je sadržaj tačan | hello world – nije implementiran |
| Agent za izvestavanje o realizaciji nastave | trebalo bi da napiše izveštaj o času | hello world – nije implementiran |
| Aktivnost: ucenici usvajaju deo lekcije | posle svakog dela časa svaki učenik ga usvoji ili ne | aktivnost (korak simulacije, nije agent) |
| Model učenika (SimpleStudent) | simulirani učenik: uči na času i odgovara na testu | implementiran (kod + LLM) – učenje „kockicom“, test preko LLM-a |

### Faza 4 - Evaluacija i unapredjenje  (10 od 11 implementirano)

| Agent | Šta radi | Stanje |
|---|---|---|
| Agent za generisanje testova | pravi završni test (pitanja sa ponuđenim i otvorenim odgovorima) | implementiran (LLM) |
| Agent za proveru obuhvata | proverava da li materijali obrađuju ono što ne ulazi u kurs | implementiran (LLM) |
| Agent za ocenjivanje odgovora | boduje odgovore učenika na testu | implementiran (LLM) |
| Agent za analizu gresaka ucenika | trebalo bi da analizira greške učenika | hello world – nije implementiran |
| Agent za analizu ostvarenosti nastavnih ciljeva | računa koliko je razred uspešan po ishodu | implementiran (bez LLM-a, pravila/račun) |
| Agent za adaptivno prilagodjavanje nastave | predlaže svakom učeniku šta da uči sledeće | implementiran (bez LLM-a, pravila/račun) |
| Agent za evaluaciju celokupnog kurikuluma | pokreće sva pravila nad grafom i nalazi problem i odgovornog | implementiran (bez LLM-a, pravila/račun) |
| Agent za evaluaciju kvaliteta (Evaluator Agent) | daje ocenu kvaliteta kursa (prosek testa) | implementiran (bez LLM-a, pravila/račun) |
| Agent za optimizaciju (Optimizer Agent) | predlaže šta treba doraditi | implementiran (bez LLM-a, pravila/račun) |
| Agent za upravljanje povratnom spregom | odlučuje da li treba dorada i na koju fazu | implementiran (bez LLM-a, pravila/račun) |
| Agent za generisanje zavrsnog izvestaja | pravi završni izveštaj simulacije | implementiran (bez LLM-a, pravila/račun) |
| Aktivnost: polaganje testa | učenici rade test u skladu sa onim što znaju | aktivnost (korak simulacije, nije agent) |

**Ukupno:** 27 od 37 agenata je implementirano, 10 su hello world. Najviše neimplementiranih je u fazi 3 (realizacija nastave). Dva implementirana agenta (pokazatelji, primeri) samo prenose podatke.

---

## 4. Faza 1 – Dizajn kurikuluma

| | Istorija | Biologija | Hemija |
|---|---|---|---|
| Kompetencije / ishodi | 3 / 4 | 3 / 5 | 3 / 4 |
| Ishodi po Blumu | razumevanje, primena, analiza, sinteza (po 1) | pamćenje 1, razumevanje 3, analiza 1 | razumevanje 2, primena 1, sinteza 1 |
| Veze preduslova među ishodima | 3 | 6 | 3 |
| Najduži lanac preduslova | 3 | 3 | 4 |
| Prekršena pravila (validacija) | 0 | 0 | 0 |

**Zaključci:**
- **Kurikulum je potpun i odgovara 5. razredu.** Ništa ne fali, a ishodi uglavnom poštuju ono što je zadato da ulazi u kurs.
- **Agent dobro prepoznaje kako se predmet uči:** u hemiji ishodi idu jedan za drugim (kao stepenice), a u biologiji
  se prvo nauče delovi biljke, pa uloga svakog dela posebno, pa sve zajedno.
- **Ali redosled ishoda nije uvek tačan.** U istoriji učenik prvo treba da uporedi paleolit i neolit, a tek posle da
  nauči kakav je paleolit – a treba obrnuto. Neki ishodi su označeni kao teži nego što stvarno jesu.
- **Agenti malo toga dodaju sami.** Kad korisnik zada šta ulazi u kurs, agenti to samo prepričavaju jedan drugom:
  ono što ulazi postaje „potrebe“, potrebe postaju kompetencije, a kompetencije ishodi – skoro ista rečenica tri puta.
  Agent koji treba da poredi sa nastavnim programom samo potvrdi ono što je zadato (u hemiji nije upozorio da se hemija
  kao predmet uči tek od 7. razreda).
- **Ono što agenti sami izmisle ima greške:** primer koji se provlači kroz kurs (studija slučaja) ima netačne činjenice
  u istoriji, nerealne brojeve u biologiji i hemijsku formulu u hemiji, iako formule ne ulaze u kurs.
  U biologiji bolji učenik već unapred zna celo gradivo časa.
- **Automatska provera kaže „sve u redu“**, jer proverava samo da li nešto postoji, a ne da li je dobro.
- **Agent za plan časova nije pravo testiran**, jer kurs ima samo jedan čas, pa nema šta da raspoređuje.

---

## 5. Faza 2 – Kreiranje nastavnih sadržaja

| | Istorija | Biologija | Hemija |
|---|---|---|---|
| Lekcija (reči) | 370 | 502 | 462 |
| Delovi lekcije | 6 (uvod, objašnjenje, rešen primer, česte greške, rezime, provera) | isto | isto |
| Zadaci (lako / srednje / teško) | 4 (1 / 2 / 1) | 4 (1 / 2 / 1) | 4 (1 / 2 / 1) |
| Rešavač se ne slaže sa autorom | 0 | 0 | 0 |
| Primedbe provere kvaliteta | 0 | 1 (ishod O5 nema zadatak) | 0 |

**Zaključci:**
- **Materijali su potpuni i uredni**: lekcija ima sve delove, zadaci imaju rešenja. Po obliku i broju su isti u sva
  tri predmeta – to određuju uputstva agentima, a ne predmet.
- **Najveći problem je tačnost.** Greška iz primera koji se provlači kroz kurs prenosi se u lekciju i zadatke,
  a agenti dodaju i nove greške. Koliko je sadržaj tačan zavisi od predmeta – u hemiji je lekcija bila najbolja,
  a zadaci najgori.
- **Nijedan agent ne proverava da li je sadržaj tačan.** Agent koji sam rešava zadatke koristi isto znanje kao autor,
  pa se uvek složi sa njim (12 od 12 zadataka). Provera kvaliteta gleda samo da li nešto fali, a agent za primere
  samo prepiše primer iz lekcije.

### Primeri grešaka i kako su se prenele kroz sistem

| Predmet | Greška | Nastala u | Prenela se u |
|---|---|---|---|
| Istorija | Lepenski Vir smešten u „kasni paleolit“ (mezolitsko nalazište), „drveni temelji kuća“ | studija slučaja (faza 1) | lekcija, primer, zadaci, test |
| Biologija | biljka pri disanju „izdiše kiseonik“ | lekcija (faza 2) | test – kao **tačan** odgovor |
| Biologija | jabuka od 5 m sa korenom od 30 cm | studija slučaja (faza 1) | lekcija, zadaci, test |
| Biologija | ishod „u grupi diskutuje“ – aktivnost, ne merljiv ishod | kompetencije (faza 1) | ishod bez zadatka |
| Hemija | hemijske formule (CO₂, Fe₂O₃·nH₂O), iako ne ulaze u kurs | studija slučaja, zadaci | lekcija, zadaci, test |
| Hemija | rđanje „oslobađa gas i toplotu“ | studija slučaja (faza 1) | zadaci, test – kao **tačan** odgovor |

Nijednu od ovih grešaka nije uhvatila nijedna automatska provera.

---

## 6. Faza 3 – Realizacija nastave

| | Istorija | Biologija | Hemija |
|---|---|---|---|
| Delova časa | 9 | 8 | 10 |
| Usvojeno na času (slabiji / prosečni / prosečni / bolji) | 4, 7, 5, 6 od 9 | 4, 6, 5, 5 od 8 | 5, 8, 6, 7 od 10 |
| Usvojeno, a **propušten raniji korak** istog ishoda | **13 od 22** | 2 od 20 | **11 od 26** |
| Usvojeno bez preduslova (između ishoda) | 3 od 22 | 4 od 20 | 3 od 26 |

**Zaključci:**
- **Čas tehnički radi:** nastavnik deli lekciju na male delove i predaje ih logičnim redom, a posle svakog dela
  svaki učenik ga „usvoji“ ili ne. Hemija ima najviše delova, jer se gradivo prirodno deli na više koraka.
- **Simulirani učenik nije realan** – ovo je najvažniji nalaz faze:
  - **uči nasumično**: za svaki deo časa „baci kockicu“ i ne gleda da li je razumeo prethodni korak.
    U istoriji je više od polovine naučenih delova (13 od 22) naučeno bez prethodnog koraka, a u hemiji oko 40%
    (11 od 26). Pravi učenik ne bi razumeo treći korak bez drugog;
  - **ne koristi ono što već zna**: bolji učenik „propušta“ delove koje zna od ranije, pa na času naizgled nauči manje
    nego jedan od prosečnih učenika;
  - **opis učenika ne utiče na učenje**: generator napiše da je učenik „brzoplet“ ili „spor“, ali to ništa ne menja.
- U biologiji se problem slabo vidi samo zato što delovi časa ne zavise jedan od drugog (koren, stablo, list).
- **Procena znanja je preblaga:** ne računa ono što učenik zna od ranije, a „savladano“ je već sa polovinom,
  pa su skoro svi učenici „savladali“ sve.
- **5 od 9 agenata ove faze ne radi ništa stvarno** (hello world) – među njima i agent koji bi trebalo da proverava
  tačnost materijala, a baš to sistemu najviše nedostaje.


---

## 7. Faza 4 – Evaluacija i unapređenje

| | Istorija | Biologija | Hemija |
|---|---|---|---|
| Pitanja (ponuđeni / otvoreni) | 4 / 4 | 5 / 5 | 4 / 4 |
| Prosek – slabiji / prosečni / bolji | 43.8 / 87.5 / 87.5 | 45.0 / 77.5 / 95.0 | 43.8 / 78.2 / 100.0 |
| Ostvareni ishodi | 4 od 4 | 5 od 5 | 4 od 4 |
| „Ocena kvaliteta“ | 76.6 | 73.8 | 75.0 |
| Izlazak van obuhvata (agent za proveru) | 0 | 0 | 0 |

**Zaključci:**
- **Testiranje tehnički radi dobro:** test proverava sve ishode, odgovori simuliranih učenika liče na prave učenike
  svog nivoa, ocenjivanje je pošteno, a slabiji učenik uvek ima najlošiji rezultat.
- **Sistem misli da je sve uspešno, a nije:**
  - svi ishodi su „ostvareni“, jer je dovoljno 50% – čak i ishod za koji nije bilo nijednog zadatka;
  - „ocena kvaliteta“ je samo prosek učenika na testu, a ne ocena materijala – zato istorija, sa najviše netačnih
    činjenica, ima najvišu ocenu;
  - **test čak „nagrađuje“ greške iz lekcije** – učenik koji zna da biljka pri disanju ne izdiše kiseonik
    dobio bi manje poena.
- Agent koji proverava da li se izašlo van obuhvata je bolji od prostog brojanja reči, ali u hemiji nije primetio formule.
- **Agenti koji treba da poprave nastavu skoro nikad ništa ne predlože**, jer dobijaju samo rezultate provera koje ne vide
  greške u sadržaju. Kad predlože (biologija), šalju doradu na pogrešno mesto: problem je nastao pri pisanju ishoda (faza 1),
  a dorada se traži za zadatke (faza 2).

---

## 8. Šta dalje (predlozi po važnosti)

1. **Bolji simulirani učenik** – koji zna kojim redom se gradivo uči i koristi ono što već zna.
2. **Provera tačnosti sadržaja** – agent koji proverava činjenice prema pravom izvoru (udžbenik, nastavni program),
   i rešavač zadataka koji ne koristi isto znanje kao autor.
3. **Provere smisla, a ne samo postojanja** – da li je redosled ishoda tačan, da li odgovara uzrastu, da li se ishod
   može proveriti zadatkom i da li materijal poštuje šta ne ulazi u kurs.
4. **Poštenija ocena uspeha** – ocena kvaliteta koja gleda materijale, a ne samo test; strožija granica za „ostvaren ishod“;
   dorada tamo gde je problem stvarno nastao.
5. **Pravi izvori za agente na početku** – izvod iz nastavnog programa umesto onoga što model sam „zna“.

## 9. Ograničenja ove evaluacije

- Urađene su samo **tri studije slučaja**, svaka sa **jednim časom** – zato neki agenti (npr. plan časova) nisu pravo testirani.
- Sve je ocenila **jedna osoba**; netačne činjenice koje se navode treba još proveriti u udžbeniku.
- Sva pokretanja koriste **isti jezički model**; drugi model bi možda pravio drugačije greške.
- **Automatska evaluacija** (da model ocenjuje umesto čoveka, pa da se pokrene više studija slučaja) još nije urađena.

Detaljna ocena svakog agenta po predmetu: [evaluacija-agenata.md](evaluacija-agenata.md).
