# Rezime: kako se proveravaju delovi sistema

Kratka i jednostavna verzija sekcija 2 i 3 iz [kako-evaluirati-sistem.md](kako-evaluirati-sistem.md).

---

## Deo 1: Osam načina provere

Svaki način je odgovor na jedno pitanje: **odakle znamo da je nešto tačno?**

### A. Provera kodom
**Ideja:** program sam proveri nešto što ima jasno pravilo.
**Primer:** da li ocena kvaliteta stvarno iznosi 0.5 × test + 0.5 × materijali, i da li svaki ishod ima pokazatelj.
**Dobro:** uvek isti rezultat, potpuno pouzdano.
**Loše:** radi samo kada postoji jasno pravilo, pa ne može da proveri da li je lekcija tačna.

### B. Poređenje sa izvorom istine
**Ideja:** ono što je napisao LLM uporedimo sa nečim za šta znamo da je tačno.
**Primer:** lekcija se poredi sa udžbenikom (eBook), a ishodi sa zvaničnim programom za 5. razred.
**Dobro:** najpouzdaniji način da se proveri tačnost sadržaja.
**Loše:** udžbenik treba nabaviti i ubaciti, a poređenje traje.

### C. LLM kao sudija
**Ideja:** jedan LLM ocenjuje šta je napisao drugi LLM.
**Primer:** evaluator lekcije čita lekciju i traži greške. To već postoji u sistemu.
**Dobro:** brzo i automatski.
**Loše:** sudija može i sam da pogreši ili da ne vidi grešku, jer je isti model.

### D. Ručna ocena
**Ideja:** čovek (ja ili nastavnik) pročita i oceni, npr. od 1 do 5.
**Primer:** evaluacije 01 i 02 su rađene ovako.
**Dobro:** čovek vidi ono što kod i LLM ne vide.
**Loše:** sporo i zavisi od toga ko ocenjuje.

### E. Ubacivanje grešaka
**Ideja:** u ispravan tekst namerno ubacimo greške za koje znamo i gledamo koliko ih proveravač pronađe.
**Primer:** u lekciju ubacimo 10 grešaka. Ako evaluator nađe 7, njegova uspešnost je 70%.
**Dobro:** tačno znamo koliko je proveravač dobar, jer znamo šta je trebalo da nađe.
**Loše:** ubačene greške nisu uvek iste kao one koje LLM sam napravi.

### F. Provera smislenosti
**Ideja:** kada nema „tačnog odgovora“, proveravamo da li se nešto ponaša logično.
**Primer:** bolji učenik mora imati bolji rezultat od slabijeg, i niko ne sme da nauči nešto bez preduslova.
**Dobro:** jedini način da se proveri simulirani učenik.
**Loše:** pokazuje da je model logičan, ali ne i da liči na prave učenike.

### G. Isključivanje delova
**Ideja:** sistem pokrenemo sa nekim delom i bez njega, pa vidimo šta se promeni.
**Primer:** sa evaluatorima i bez njih. Poređenje evaluacija 01 i 02 je baš to.
**Dobro:** pokazuje koliko svaki deo pomaže.
**Loše:** traži više pokretanja.

### H. Poređenje sa jednim promptom
**Ideja:** isti zadatak damo jednom LLM-u jednim promptom i uporedimo sa celim sistemom.
**Primer:** „napravi ishode, lekciju i test za Građu biljke“, pa oba rezultata ocenimo istim kriterijumima.
**Dobro:** odgovara na pitanje da li više agenata uopšte vredi.
**Loše:** proverava ceo sistem, a ne pojedinačne delove.

---

## Deo 2: Kako se proverava svaki deo sistema

**Oznake težine:**
- **lako**: proveri kod ili se nešto jednostavno izbroji
- **srednje**: treba udžbenik ili ručni rad
- **teško**: nema jednog tačnog odgovora
- **ne može**: ne može se proveriti u ovom radu

Slova u zagradi (A–H) su načini provere iz Dela 1.

### Faza 1 – Kurikulum

**Studija slučaja** (srednje)
- Proverava se da li su činjenice tačne (B, D).
- U evaluaciji 02: u istoriji su 2 greške nađene i ispravljene, a u biologiji je ispravljena dužina korena. U hemiji je ostala formula CO₂ jer je evaluator nije video.

**Ishodi učenja** (lako)
- Proverava se da li se poklapaju sa zvaničnim programom, da li su merljivi i da li su primereni uzrastu (B).
- U evaluaciji 02: biologija više nema nemerljiv ishod, a hemija i dalje ima jedan pretežak ishod („sinteza“).

**Preduslovi među ishodima** (lako)
- Proverava se da li redosled ima smisla (D), a kod proverava da nema kruga (A).
- U evaluaciji 02: u istoriji su preduslovi ispravljeni.

**Kompetencije i predznanje** (teško)
- Mogu se oceniti samo ručno (D), jer ne postoji zvanična „tačna lista“.
- U evaluaciji 02: uglavnom samo prepričavaju zadatu temu.

**Pokazatelji, validacija i plan** (lako)
- Kod proverava da li ništa ne fali (A).
- U evaluaciji 02: sve je u redu u sva tri predmeta.

### Faza 2 – Sadržaji

**Tačnost lekcije (profesorova ideja)** (srednje)
- Lekcija se podeli na rečenice-tvrdnje i svaka se proveri u udžbeniku: *potvrđena*, *u suprotnosti* ili *nema je u udžbeniku* (B).
- Rezultat je **procenat tačnih tvrdnji**.
- U evaluaciji 02: istorija je delimično ispravljena, a biologija ima grešku o floemu. Polje za udžbenik u sistemu već postoji, samo treba ubaciti tekst.

**Uzrast i obuhvat lekcije** (srednje)
- Proverava se da li u lekciji ima pojmova koji ne ulaze u gradivo 5. razreda (B, C).
- U evaluaciji 02: u biologiji ksilem i floem (preteško), a u hemiji formule koje ne ulaze u gradivo.

**Pokrivenost ishoda** (lako)
- Proverava se da li svaki ishod ima svoj deo lekcije i zadatak (A).
- U evaluaciji 02: u sva tri predmeta svaki ishod ima zadatak.

**Zadaci i rešenja** (lako)
- Rešavač već sam rešava zadatke i poredi svoja rešenja sa rešenjima autora. Da bismo proverili i njega, ubacimo pogrešna rešenja (E).
- U evaluaciji 02: u istoriji jedno neslaganje, u biologiji i hemiji nijedno.

**Primeri, provera kvaliteta i formatiranje** (lako)
- Kod proverava da li su svi delovi na mestu (A).

### Faza 3 – Nastava

**Agent nastavnik** (lako)
- Proverava se da li je lekcija podeljena na delove logičnim redom i u dozvoljenom broju (A, F).
- U evaluaciji 02: u istoriji je napravio 14 delova, a uputstvo dozvoljava 8.

**Simulirani učenik** (srednje)
- Proverava se da li se ponaša logično (F):
  - bolji učenik ima bolji rezultat
  - nema učenja bez preduslova
  - rezultati su slični kad se sistem pokrene više puta
  - šta se dešava kad se promene brojevi 0.1 i 0.5
- U evaluaciji 02: sve ovo važi, ali se početnik brzo „zaglavi“ i ne nauči ništa.

**Stanje znanja** (lako)
- Kod proverava da li stanje poštuje preduslove i da li je isto u celom sistemu (A).
- U evaluaciji 02: posle časa je u redu, ali posle testa stanje ne poštuje preduslove. To je nov problem.

**Da li simulirani učenik liči na pravog** (ne može)
- Ne može se proveriti bez pravih učenika. To je ograničenje rada.

### Faza 4 – Evaluacija

**Test** (lako)
- Proverava se da li svako pitanje proverava neki ishod i da li je „tačan odgovor“ zaista tačan (B, D).
- U evaluaciji 02: u hemiji se netačan odgovor („rđanje stvara gasove“) boduje kao tačan.

**Ocenjivač odgovora (nova ideja)** (lako)
- BLIM unapred odluči da li učenik odgovara tačno, pa znamo šta je ocenjivač trebalo da da. Brojimo koliko puta se slažu (A).
- Još nije mereno, ali podaci već postoje.

**Ocena kvaliteta** (srednje)
- Proverava se da li je račun tačan (A) i da li je ocena niska kad materijal ima greške (D).
- U evaluaciji 02: istorija je dobila 53, što je realno jer je sistem video greške. Hemija je dobila 84.4, što je **lažno visoko** jer evaluator nije video greške.

**Povratna sprega** (lako)
- Kod proverava da li dorada kreće kad je ocena ispod 60 (A).
- U evaluaciji 02: u istoriji je dorada tražena.

### Pomoćni delovi

**Evaluatori** (srednje)
- Njihove nalaze poredimo sa ručnom ocenom (D), ubacujemo im poznate greške (E) i gledamo da li nalaze više grešaka kad imaju udžbenik (G).
- U evaluaciji 02: od 10 poznatih grešaka evaluatori su uočili 6, a 4 su propustili. Jednom su i sami pogrešili.

**Graf znanja** (lako)
- SPARQL pravila proveravaju da li je graf ispravan (A).
- U evaluaciji 02: nijedno pravilo nije prekršeno.

**Ponovljivost** (lako)
- Isti ulaz se pokrene više puta i rezultati se porede (compare_runs.py).

---

## Ukratko

- **Lako se proverava** sve što računa kod: ocene, graf, stanje znanja, pravila.
- **Srednje je teško** proveriti ono što piše LLM, jer treba udžbenik ili ručni rad: lekcija, studija slučaja, evaluatori.
- **Teško je** proveriti ono za šta nema jednog tačnog odgovora: kompetencije, predznanje.
- **Ne može se proveriti** da li bi pravi učenici naučili gradivo.
- **Najvažnije za dalje:** provera lekcija prema udžbeniku, jer je tačnost sadržaja najslabija tačka sistema.
