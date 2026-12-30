# Istraživački dnevnik

## Nedelja 1

**Period:** 21.10.2026 – 27.10.2026.

### Realizovane aktivnosti

- Analiziran je **projektni zadatak** i definisane su četiri faze nastavnog procesa: **dizajn nastave, kreiranje sadržaja, izvođenje nastave i evaluacija**.
- Razmatrane su **uloge AI agenata** u svakoj fazi i započeta je analiza **naučne literature**.

### Sledeći korak

Detaljnije istraživanje **arhitektura multiagentskih sistema**, kao i identifikacija agenata po fazama nastavnog procesa.

---

## Nedelja 2

**Period:** 28.10.2026 – 03.11.2026.

### Realizovane aktivnosti

**28.10.2026. – Identifikacija agenata i organizacija repozitorijuma**

- Identifikovani su agenti za sve četiri faze nastavnog procesa i definisane njihove **uloge, ulazni i izlazni podaci**.
- Organizovana je projektna dokumentacija i postavljeni su istraživački materijali na **GitHub repozitorijum**.

**29.10.2026. – Istraživanje framework-a**

- Istraženi su framework-i za razvoj multiagentskih sistema: **LangGraph, CrewAI i Microsoft Agent Framework**.
- Analizirane su njihove mogućnosti za **orkestraciju, komunikaciju i povezivanje agenata**.

**30.10.2026. – Projektovanje početne arhitekture**

- Razmatrana je arhitektura sistema i izrađen **početni arhitektonski predlog**.
- Definisane su glavne komponente: **generički engine, Agent Registry, glavni orkestrator i fazni orkestratori**.
- Kao početni izbor za orkestraciju predložen je **LangGraph**.

---

## Nedelja 3 i 4

**Period:** 04.11.2026 – 10.11.2026; 11.11.2026 - 17.11.2026.

### Realizovane aktivnosti

**08.11.2026. – Ispravljanje arhitekture i agenata po fazama**

- Identifikovane su sugestije koje je profesor rekao na terminu vezbi
- Ispravljen spisak agenata po fazama kao i slika arhitekture sistema

**10.11.2026. – Početak implementacije prototipa**

- Postavljeno razvojno okruženje (Python 3.13, `.venv`, LangGraph); kod smešten u folder `prototype/`.
- Realizovan generički engine: registracija agenata preko konfiguracionog fajla (`config/agents.yaml`), pozivanje lokalnih i eksternih (HTTP) agenata, evidencija izvršavanja i obrada grešaka.
- Realizovana orkestracija u LangGraph-u: faze se izvršavaju sekvencijalno, agenti unutar faze paralelno, a povratna sprega vraća tok na fazu 2 kada je ocena ispod praga.
- Napravljeno svih 36 agenata kao „hello world" verzije, svaki u zasebnom fajlu.
- Ključni agenti po fazama povezani sa jezičkim modelom (Groq, `gpt-oss-120b`): nastavni ishodi i nastavni plan, lekcije i zadaci, nastavnik i tri simulirana učenika, test i ocenjivanje.

**15.11.2026. – Eksport nastavnih materijala**
- Agent za formatiranje i eksport (faza 2) više nije hello world. Od rezultata drugih agenata pravi kurikulum.md, lekcije.md i zadaci.md (bez LLM-a).
- Agent za generisanje završnog izveštaja (faza 4) više nije hello world. Pravi test.md (pitanja i ključ) i izvestaj.md (tok časa, ocene i odgovori učenika, odluka povratne sprege).
- Materijali se posle svakog pokretanja čuvaju u output/materijali_<vreme>/, pored JSON evidencije.

---

## Nedelja 5

**Period:** 18.11.2026 – 24.11.2026.

### Realizovane aktivnosti

**19.11.2026. – Nova implementacija realizacije nastave - dodate aktivnosti, faza poducavanja, unapredjenje ucenika**

- Realizovana je **faza podučavanja**: nastavnik deli lekciju na delove i isporučuje ih učenicima jedan po jedan.
- Engine je proširen mogućnošću sekvencioniranja agenata unutar faze: pored redosleda po koracima i paralelnog izvršavanja, faza može imati **petlju** (LangGraph uslovna ivica) koja ponavlja korake dok se ne ispuni uslov.
- Simulirani učenik je modelovan kao **generički interfejs** sa memorijom znanja (početno predznanje + usvojeno na času) i operacijama za prijem novog znanja i rešavanje testa. Implementirana je grubo simulirana verzija u kojoj učenik deo lekcije usvaja sa verovatnoćom koja zavisi od nivoa, pa rezultat na testu zavisi od onoga što je zaista naučio.
- Uveden je pojam **aktivnosti**, čvora u grafu koji nije novi agent, već radnja postojećih agenata nad postojećim resursom. Polaganje testa je modelovano kao aktivnost u kojoj simulirani učenici rade test, a njihovi odgovori se prosleđuju agentu za ocenjivanje.

**20.11.2026. – Razrada nastavnih materijala na primeru mašinskog učenja + vizualizacija simulacije**

- Za kurs iz klasifikacije definisani su **studija slučaja** (klasifikacija e-poruka na spam / nije spam) i **ograničenja** kursa, koje koriste svi agenti.
- Lekcije su strukturirane kao prave lekcije: uvod, objašnjenje, rešen primer korak po korak, kod, česte greške, rezime i pitanja za proveru.
- Zadaci su različitih vrsta (pojmovni, računski, programski, pronalaženje greške), sa konkretnim podacima i rešenjima. Uvedena je nezavisna provera zadataka i provera kvaliteta materijala po pravilima.
- Razvijena je veb aplikacija za vizualizaciju simulacije (backend **FastAPI**, frontend **React**). Korisnik zadaje temu kursa, a aplikacija prikazuje trenutnu fazu, rad agenata i aktivnosti, isporuku delova lekcije učenicima i artefakte koje su agenti napravili.
- Svako pokretanje se čuva i može se kasnije reprodukovati.

---


## Nedelja 6

**Period:** 25.11.2026 – 01.12.2026.

### Sugestije profesora

- Predznanje i naučeno na času treba tretirati isto. Oba su deo memorije učenika. Predznanje je samo dobijeno unapred, a ostalo nastaje tokom časa.
- Polaganje testa treba da koristi celu memoriju. Aktivnost uzme znanje učenika i pitanje i odgovara u skladu s tim: „on zna to i to, pa u skladu s tim odgovori”. Iz toga se dobijaju rezultati testa.
- Materijal za fazu 3 -ručno je napravljen. Sledeći korak je da agenti iz faza 1 i 2, uz dobra uputstva, sami naprave sličan materijal, pa da uporedim ručni i generisani.
- Generalizacija na druge oblasti. Sve što je zakucano za klasifikaciju treba da postane generičko. Potreban je agent generator učenika: od ranije faze dobije domen i napravi raznorodne učenike za taj domen (sa udelom boljih i slabijih). Proba: ulaz iz potpuno druge oblasti, npr. hemija.
Ocenjivanje zavisi od tipa testa. Pitanja sa ponuđenim odgovorima se proveravaju jednostavno, a otvorena pitanja i kod ocenjuje LLM.

### Realizovane aktivnosti

**28.11.2026. – Realizacija sugestija profesora**

- Predznanje i naučeno na času čine jedinstvenu memoriju učenika (razlikuju se samo po izvoru); test se radi na osnovu cele memorije.
- Agenti faze 1 sami generišu oblast, studiju slučaja i ograničenja.
- Sistem je generalizovan na proizvoljnu oblast.
- Dodat je agent generator učenika koji za datu oblast pravi raznorodne učenike sa udelom slabijih, prosečnih i boljih.
- Pitanja sa ponuđenim odgovorima ocenjuje kod, a otvorena pitanja i kod ocenjuje LLM.

**29.11.2026. – Pravi preduslovi izmedju ishoda (struktura znanja)**
- Agent za ishode (LLM) za svaki ishod navodi od kojih ranijih ishoda stvarno zavisi;
  kod dozvoljava samo ranije ishode (nema kruga) i upisuje ih u graf znanja.
- Stanje znanja (sledece za ucenje, provera pogadjanja) koristi te preduslove,
  pa graf moze da se racva; stari nacin (lanac po redosledu tema) ostaje kao rezerva.
- Agent za plan postuje preduslove (ishod nije na ranijem casu od svog preduslova).

---

## Nedelja 7

**Period:** 02.12.2026 – 08.12.2026.

### Sugestije profesora
- Ulaz u sistem treba da bude precizniji: ciljna grupa i obuhvat ("dokle se ide") zadaju se na početku.
- Definisati precizan ulaz za uvodne agente (ishodi, plan): ako nije zadat, agent ga sam smišlja,
  a ako želimo da ga ograničimo, to treba eksplicitno zadati.
- Za 3 studije slučaja proizvesti materijal i simulaciju, pa analizirati rezultate: granularnost materijala
  i koliko varira po oblastima.
- Ručno oceniti kvalitet svake faze, aktivnosti i agenta: koliko je koji agent domenski zavisan i šta mu treba.
  Na primer, da li je model učenika previše primitivan (nasumično usvaja, bez logike i preduslova),
  pa ga treba zameniti modelom svesnim strukture znanja.
- Ako je moguća automatska evaluacija, napraviti više studija slučaja. Ručno nije realno više od 3.

### Realizovane aktivnosti

**04.12.2026. – Agent za identifikaciju kompetencija i agent za analizu postojecih kurikuluma**
- Kompetencije se više ne zadaju fiksno, nego ih agent izvodi iz oblasti, obrazovnih potreba
  i studije slučaja koje daje agent za analizu potreba. Svaka je vezana za potrebe koje pokriva.
- Implementiran agent za analizu postojećih kurikuluma (LLM). Ako dobije izvod iz zvaničnog programa,
  analizira samo taj tekst. Ako ga ne dobije, iz znanja modela opisuje šta se tipično uči iz teme na tom
  uzrastu, bez izmišljenih naziva dokumenata, i označava da izvor nije proveren.

**05.12.2026. – Ulaz sa poljima, nastavak posle limita i analiza agenata i faza**
- Ulaz u sistem više nije samo tema. Korisnik može da zada ciljnu grupu, predmet, broj časova,
  šta obavezno ulazi, šta ne ulazi i dodatne zahteve
  Zadato polje je pravilo koje agenti ne menjaju, a prazno polje predlaže sistem i označava ga kao predlog.
  Granice obuhvata dobijaju svi agenti koji prave kurikulum i sadržaj.
- Za tri studije slučaja (istorija, biologija, hemija, 5. razred) ručno je ocenjen svaki agent po fazama:
  šta radi dobro, problemi, domenska zavisnost i šta mu treba (docs/evaluacija-agenata.md).
- Napravljen je rezime (docs/rezime-evaluacije.md) sa zaključcima po fazama i predlozima.
- Nastavak posle limita: odgovori modela se pamte pod imenom pokretanja, pa ponovno pokretanje
  nastavlja od mesta gde je stalo i ne troši limit za već urađene korake.


---

## Nedelja 8

**Period:** 09.12.2026 – 15.12.2026.


### Sugestije profesora -> predlog sta odraditi

- Prostor znanja nad ishodima
Od preduslova među ishodima formirati sva moguća stanja znanja koja ih poštuju (npr. nema O3 bez O1). Proveriti da li preduslovi imaju smisla, jer smo u istoriji videle da nemaju uvek. Tu se odlučuje i o proširenju obuhvata (2–3 časa, oko 8–12 ishoda), da prostor ne bude premali.

- Novi simulirani učenik (prostor znanja + BLIM)
Svaki učenik ima stanje znanja: skup poznatih ishoda koji poštuje preduslove.
Na času može da nauči samo ishod čije preduslove zna (spoljna ivica), što rešava problem „naučio treći korak, a drugi nije“.
Na testu se odgovori generišu po BLIM-u: poznat ishod daje tačan odgovor sa verovatnoćom 1 − slučajna greška, a nepoznat samo srećnim pogotkom (npr. 25% kod 4 odgovora). Rezultat je tabela odgovora.
Sistem već ima test režim u kome kod odlučuje o tačnosti, a model piše tekst odgovora. Tu odluku bi donosio BLIM, pa se ne pravi sve ispočetka.

- Evaluator lekcije (prvi evaluator agent)
Novi agent u fazi 2 proverava lekciju: uzrast, obuhvat, logičnost i činjenice. U početku jednostavan, ali sa „mestom“ za izvor (elektronski udžbenik) radi kasnijeg proširenja. U radu se predstavlja kao začetak ideje „evaluator u svakoj fazi“.


### Realizovane aktivnosti

**11.12.2026. – Simulirani učenik zasnovan na prostoru znanja i BLIM-u + evaluatori za materijale**

*Prostor znanja*
- Od preduslova među ishodima formira se prostor znanja: sva stanja znanja koja poštuju preduslove.
- Dodata je provera da li nastavnik na času predaje ishod pre njegovog preduslova.

*Novi simulirani učenik*
- Na času usvaja deo samo ako zna preduslove ishoda (strogo), a propušten raniji korak istog ishoda
  mu samo smanjuje šansu (blaže). Ne „propušta“ ono što zna od ranije, a stanje znanja mu uvek poštuje preduslove.
- Odgovori na testu se generišu po BLIM modelu: tačno sa 90% ako zna ishod, inače samo srećan pogodak.
  Dobija se tabela odgovora (učenik × pitanje).

*Evaluatori*
- Dodat je evaluator lekcije, koji proverava tačnost činjenica, uzrast, obuhvat i logiku i prijavljuje probleme sa citatom.
  Za sada radi iz znanja modela, a kasnije može da proverava prema udžbeniku. Na lekcijama iz prve evaluacije
  pronašao je dve od tri glavne greške (Lepenski Vir, disanje biljke).
- Dodat je evaluator kurikuluma na kraju faze 1, koji proverava konačnu studiju slučaja i ishode.
- Agenti koji pišu sadržaj (analiza potreba, ishodi, lekcija) sada pre predaje pozovu evaluatora i jednom isprave
  ono što on nađe. Tako se greška ispravlja tamo gde je nastala, pre nego što stigne do zadataka i testa.

*Ocena uspeha*
- Ocena kvaliteta više nije samo prosek testa: pola ocene je rezultat učenika, a pola kvalitet materijala
  (umanjuje se za greške koje nađu evaluatori i provera kvaliteta).
- Ishod se smatra ostvarenim tek kad razred osvoji bar 70% poena (ranije 50%).

*Ostalo*
- Popravljena je greška u redosledu agenata zbog koje su se plan i lekcija ponekad razlikovali za isti ulaz.
- Agent za stanje znanja sada preuzima stanje znanja od simuliranog učenika, pa faza 3, test i izveštaj
  prikazuju isto stanje (ranije je agent računao svoje, po drugom pravilu).


---

## Nedelja 9

**Period:** 16.12.2026 – 22.12.2026.


### Sugestije profesora

- Spakovati rad: novi simulirani učenik (prostor znanja i BLIM), evaluatori i rezultati iz obe evaluacije.
- Opisati interfejs između faza i agenata:
šta neko treći treba da uradi da bi zamenio agenta ili ubacio svog, npr. digitalnog blizanca učenika;
kakav ulaz i izlaz agent mora da ima;
gde se u konfiguraciji određuje koji agent radi u kojoj fazi.
- Proveriti da li je dovoljno da kolega svoj sistem napravi kao LangGraph agenta.
- Zadržati oba modela učenika (stari i novi sa BLIM-om) i u tekstu objasniti da se zamena radi samo u konfiguraciji, bez promene koda.


### Realizovane aktivnosti

**21.12.2026. – Interfejs izmedju faza i agenata**

- Dodat je dokument interfejs-agenata.md.
- Koji agent radi u kojoj fazi određuje se u agents.yaml, a LangGraph graf se pravi automatski iz tog fajla.
- Agent dobija data i vraća JSON, lokalno ili preko HTTP-a. Zamena agenta se radi promenom polja function, bez menjanja koda.
- Oba modela učenika su zadržana (bez BLIM-a i sa BLIM-om) i biraju se jednim redom u konfiguraciji.


---

## Nedelja 10

**Period:** 23.12.2026 – 29.12.2026.

### Realizovane aktivnosti

**26.12.2026. – Rad**

- Napisan je rad „Simulacija nastavnog procesa pomoću AI agenata“ (10 strana), prema predlozenoj strukturi: uvod, srodna istraživanja, metodologija, evaluacija i rezultati, prikaz aplikacije i zaključak.
