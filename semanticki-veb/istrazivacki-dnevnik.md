# Istraživački dnevnik

## Nedelja 1

**Period:** 02.11.2026 – 08.11.2026.

### Realizovane aktivnosti

**05.11.2026. – Istraživanje grafova znanja i RAG sistema u multiagentskim sistemima**

- Proučila osnove semantičkog veba (RDF, RDFS, OWL, SPARQL) i RAG/GraphRAG pristup
- Uradila pregled literature o grafovima i RAG-u u multiagentskim sistemima i u obrazovanju
- Predložila arhitekturu u kojoj je graf znanja zajednička memorija agenata, a RAG služi za utemeljenje sadržaja u izvorima
- Nacrtala skice grafa kurikuluma i arhitekture sistema
- Analizirala alate, rizike i ograničenja i definisala dalje korake

---

## Nedelja 2

**Period:** 09.11.2026 – 15.11.2026.

### Realizovane aktivnosti

**10.11.2026. – Graf znanja kao zajednička memorija agenata u simulaciji nastavnog procesa**

- Implementacija osnovnih agenata u svakoj od 4 faze nastavnog procesa
- Napravila sam ontologiju kurikuluma u RDFS/OWL-u (ontologija.ttl), sa klasama, vezama, domenom i opsegom.
- Definisala sam pravila za agente u grafu: ko sme šta da upiše.
- Implementirala sam zajednički graf znanja (rdflib) kao memoriju za sve četiri faze. Svaki upis se proverava prema ontologiji.
- Agenti iz svih faza upisuju rezultate u graf kao trojke, a kasniji agenti čitaju strukturu iz grafa SPARQL upitima umesto teksta.
- Napisala sam 8 SPARQL pravila za proveru kurikuluma. Ona se koriste u validaciji, evaluaciji i povratnoj sprezi.
- Ostvarenost ishoda se računa SPARQL upitom nad grafom.
- Graf sam vizualizovala (HTML prikaz, Mermaid) i proverila u Protégé-u.

---

## Nedelja 3

**Period:** 16.11.2026 – 22.11.2026.

### Realizovane aktivnosti

**16.11.2026. – Termin sa asistentom**

- Dobila sam pitanja o ulozi grafa: šta je izlaz sistema, da li se graf koristi kao ulaz u sledeću fazu, za šta će služiti i kako voditi računa o ograničenjima LLM modela.
- Zadatak: osmisliti upotrebu grafa koja ima jasnu svrhu, a ne ubacivati ga na silu.

**19.11.2026. – Usklađivanje grafa sa novom arhitekturom sistema**

- U ontologiju sam dodala klasu **Aktivnost**. Aktivnosti (učenje na času, polaganje testa) nisu agenti, nego radnje postojećih agenata, i sada su opisane u grafu.
- Pravila za upis u graf (`agenti.ttl`) sam prebacila sa posebnih agenata-učenika na aktivnosti, koje sada upisuju učenike i njihove odgovore na testu.
- Proverila sam da svi upisi u graf prolaze proveru prema ontologiji i pravilima: nijedan upis nije odbijen.

**20.11.2026. – Analiza uloge grafa i ideje za dalji rad**

- Analizirala sam kako se graf trenutno koristi: kao **ulaz za agente** (8 agenata čita strukturu SPARQL upitima umesto teksta), za **kontrolu kvaliteta i povratnu spregu** (8 SPARQL pravila) i za **sledljivost** (svaki agent piše u svoj imenovani graf).
- Uočila sam da faza 3 u grafu nije dovoljno detaljna: nema delova časa, ni koji je učenik usvojio koji deo.
- Predložila sam načine da graf ima stvarnu svrhu: preduslovi koji utiču na učenje simuliranog učenika, ciljana dorada slabo ostvarenih ishoda, objašnjenje rezultata testa iz grafa, kao i RAG graf nad uzorcima materijala.
- Analizirala sam ograničenja LLM modela: od oko 36 agenata model koristi samo desetak, a dostignut je limit tokena besplatnog nivoa. Graf tu pomaže jer agentu može da se da samo deo strukture koji mu treba.
- Napravila sam fajl `beleske-i-ideje.md` za zaključke, ideje i sugestije asistenta na jednom mestu.


---

## Nedelja 4

**Period:** 23.11.2026 – 29.11.2026.

### Realizovane aktivnosti

**28.11.2026. – Stanje znanja učenika u grafu znanja + agent za adaptivno prilagođavanje + predznanje**

#### Predstavljanje znanja učenika
- Znanje učenika predstavljam kao **stanje znanja**: skup nastavnih ishoda koje je savladao (teorija prostora znanja).
- Preko **Q-matrice** (veze pitanje / deo lekcije → ishod, u grafu `proveravaIshod`) za svakog učenika i ishod računam procenu 0–1, posle časa i posle testa. Ishod je savladan ako je procena ≥ 0.5.
- **Predznanje** je predstavljeno isto kao znanje sa časa, kao procena po ishodima (izvor „predznanje”), pa se vidi i šta je učenik **novo naučio**.

#### Graf znanja
- Stanje znanja je u **istom zajedničkom grafu**. U ontologiju sam dodala klasu `ProcenaZnanja` i veze `savladaoIshod` i `ishodImaPreduslov`.
- Preduslovi među ishodima se izvode iz preduslova među temama. Iz njih se dobija šta je učeniku **sledeće za učenje** (spoljna ivica).
- Dodala sam SPARQL upite `stanje_znanja.rq` i `spoljna_ivica.rq`.

#### Agenti
- Agenti za stanje znanja, ostvarenost ishoda i adaptivno prilagođavanje čitaju podatke direktno iz grafa (SPARQL), a ne kao JSON od prethodnog agenta.
- Agent za adaptivno prilagođavanje preko upita za spoljnu ivicu predlaže svakom učeniku sledeći ishod.
- Aktivnost polaganja testa čita znanje učenika iz grafa (predznanje + čas), pa učenik odgovara u skladu sa onim što zna.
- **Dorada je ciljana:** optimizator iz prekršenih pravila grafa i iz stanja znanja određuje koje ishode treba doraditi i agentima za lekcije i zadatke šalje konkretnu primedbu za te ishode.

#### Prikaz
- Stanje znanja je prikazano u aplikaciji (graf preduslova obojen po učeniku: predznanje / posle časa / posle testa) i u završnom izveštaju.


---

## Nedelja 5

**Period:** 30.11.2026 – 06.12.2026.

### Realizovane aktivnosti

- Pokrenute su tri studije slučaja za 5. razred (istorija, biologija, hemija). Sva tri pokretanja su
  kompletna i uporediva i čine osnovnu liniju za evaluaciju.
- U graf su dodati delovi časa i šta je koji učenik usvojio. Pravilo `usvojeno_bez_prethodnog_dela`
  pokazuje da model učenika usvaja nasumično (kasniji deo bez ranijeg).
- U graf je dodat obuhvat kursa (pojmovi koji ulaze i ne ulaze). Novi agent za proveru obuhvata utvrđuje
  koje pojmove obrađuju lekcije, zadaci i pitanja, a pravila proveravaju izlazak van obuhvata.
- Ponovno pokretanje sa dopunjenim grafom daje iste materijale (keš), pa je poređenje „pre i posle“ fer.


### Sledeći koraci
- Model učenika svestan strukture znanja: učenik pre usvajanja dela proverava u grafu (`zahtevaDeo`)
  da li zna raniji deo. Uporediti pravilo `usvojeno_bez_prethodnog_dela` pre i posle.
- Pravi preduslovi među temama: sada je preduslov teme samo prethodna tema u planu.
- Potrebe u grafu: `ObrazovnaPotreba` i veza kompetencija → potreba, sa pravilima `potreba_bez_kompetencije`
  i `kompetencija_bez_ishoda`, da bi ceo lanac potreba → kompetencija → ishod bio proverljiv.
- Poreklo podataka (PROV-O): šta je zadao korisnik, šta je predložio sistem, da li je ishod iz programa ili iz znanja modela.



---

## Nedelja 6

**Period:** 07.12.2026 – 13.12.2026.

### Sugestije asistenta

- Deo sa učenikom i njegovim znanjem je bitan, ali rešen previše jednostavno. Ne treba uvoditi složenost radi
  složenosti, nego proveriti da li trenutni način predstavljanja znanja ograničava sistem.
- Propust koji se vidi u grafu (učenik usvoji kasniji deo časa, a nije raniji) treba rešiti, a ne samo prikazati.
- Verovatnoća usvajanja ne treba da bude ista za sve i ne treba da bude „čista“ verovatnoća: treba da zavisi od onoga
  što je učenik već usvojio i od predznanja, tj. da to ulazi u formulu. Formula treba jače da izrazi da učenik ne može
  da zna nešto ako ne zna ono što mu prethodi.

### Realizovane aktivnosti

**11.12.2026. – Znanje učenika i graf (realizacija sugestija)**

*Predstavljanje znanja*
- Znanje učenika je stanje znanja: skup nastavnih ishoda koje zna (predznanje + naučeno na času). Stanje uvek
  poštuje preduslove među ishodima (prostor znanja, teorija prostora znanja).
- Deo časa je i dalje „usvojio / nije usvojio“, što je dovoljno. Uzrok propusta nije bio odgovor DA/NE, nego to što
  je svaki deo učen nezavisno, bez obzira na prethodno znanje.
- Ishod je savladan tek kad je učenik usvojio bar polovinu njegovih delova i zna sve njegove preduslove (jači uslov).

*Formula učenja*
- P(usvoji deo) = verovatnoća učenika (različita za svakog, po nivou) × faktor:
  1 ako zna preduslove i prethodni korak, 0.5 ako je propustio prethodni korak istog ishoda,
  0.1 ako ne zna preduslov ishoda. Deo koji zna od ranije usvaja sigurno.
- Odgovori na testu po BLIM modelu: tačno sa 90% ako zna ishod, inače samo srećan pogodak.

*Graf*
- Graf već sadrži delove časa, redosled delova i šta je koji učenik usvojio. Pravilo u grafu koje meri propust
  (usvojen deo bez prethodnog) palo je sa 7 na 1 slučaj; preskakanje koraka sa 13 na 4 od oko 20.
- Obuhvat kursa (šta ulazi / ne ulazi) je u grafu, a agent za proveru obuhvata utvrđuje šta koji materijal obrađuje.
- Napravljena je interaktivna vizualizacija grafa (HTML): slojevi kurikulum, čas, obuhvat, test, uz bojenje
  po znanju izabranog učenika (propusti označeni crveno).
- U grafu je učenik čvor `Ucenik`, povezan sa delovima časa koje je usvojio (`usvojioDeo`) i sa ishodima koje
  je savladao (`savladaoIshod`). Za svaki ishod postoji procena znanja (`ProcenaZnanja`) iz tri izvora:
  predznanje, čas i test. Preduslovi među ishodima (`ishodImaPreduslov`) i redosled delova časa (`zahtevaDeo`)
  su takođe u grafu, pa se iz grafa vidi i struktura znanja i šta je koji učenik naučio.


---

## Nedelja 7

**Period:** 14.12.2026 – 20.12.2026.

### Sugestije asistenta

Istraživanje kako se sistem može evaluirati:
- kako se mogu evaluirati pojedinačni delovi sistema, gde se neki proveravaju lakše, a neki teže
- kako se može evaluirati ceo sistem
- da li evaluacija svih delova znači i evaluaciju celog sistema



### Realizovane aktivnosti

**16.12.2026. – Kako se sistem moze evaluirati**

- Dodat rezime tri studije slučaja. Sistem se na svim predmetima ponaša isto, a razlika je u domenu.
- Istražila sam kako evaluirati sistem: opisala sam 8 načina provere i za svaki deo sistema napisala kako se proverava i koliko je to teško.
- Zaključak: delovi koje računa kod lako se proveravaju, a sadržaj koji piše LLM teže, jer za njega treba udžbenik. Evaluacija delova nije isto što i evaluacija celog sistema, jer se greške prenose između faza.

---


## Nedelja 7

**Period:** 21.12.2026 – 27.12.2026.

### Realizovane aktivnosti

**26.12.2026. – Završna evaluacija projekta**

- Nacini evaluacije koji su urađeni su: provera kodom (A), LLM kao sudija (C), ručna ocena (D) i provera smislenosti (F). Isključivanje delova (G) je urađeno delimično, kroz poređenje evaluacija 01 i 02.
- Tri načina nisu urađena:
  - **Poređenje sa udžbenikom (B):** udžbenici za 5. razred nisu slobodno dostupni u digitalnom obliku, pa ih treba nabaviti i ručno prepisati delove za svaku temu. Sistem je za to pripremljen (polje `textbook_source`), ali tekst udžbenika još nije ubačen.
  - **Ubacivanje grešaka (E):** traži ručno pripremljenu ispravnu lekciju, osmišljavanje grešaka i više pokretanja evaluatora.
  - **Poređenje sa jednim promptom (H):** zahteva da se rezultat jednog prompta ručno oceni istim kriterijumima kao ceo sistem za sva tri predmeta, a to je velik dodatni ručni posao. Uz to, besplatni limit modela ograničava broj pokretanja.
- Na osnovu urađenih načina napravljena je završna evaluacija projekta na tri studije slučaja: istorija, biologija i hemija.