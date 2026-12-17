# Kako evaluirati sistem

Plan evaluacije višeagentnog sistema za simulaciju nastavnog procesa

Datum: 17.12.2026. · Osnova: evaluacija 02 (poslednja pokretanja: istorija, biologija, hemija, 5. razred) ·
Detaljni podaci: [evaluacija 01](../docs/evaluacija/01/rezime-evaluacije.md), [evaluacija 02](../docs/evaluacija/02/rezime-evaluacije.md)

> **Ovaj dokument odgovara na tri pitanja:**
> 1. Kako se mogu evaluirati **pojedinačni delovi** sistema i koji se delovi proveravaju lakše, a koji teže?
> 2. Kako se može evaluirati **ceo sistem**?
> 3. Da li evaluacija svih delova znači i **evaluaciju celog sistema**?
>
> **Kratak odgovor:** skoro svaki deo sistema može se proveriti na neki način, ali ne jednako lako. Delovi koje
> računa kod proveravaju se lako i tačno. Delovi koje piše LLM (ishodi, lekcija, test) teže, jer im treba spoljni
> izvor istine, kao što su udžbenik i nastavni program. Model učenika može da se proveri samo po tome da li se ponaša smisleno.
> **Evaluacija svih delova nije isto što i evaluacija celog sistema**, jer greške prelaze iz jedne faze u drugu.
> Zato ceo sistem treba proveriti i posebno.

---

## 1. Šta tačno evaluiramo

Sistem ima četiri faze. Agenti u svakoj fazi prave nešto što koristi sledeća faza.

| Faza 1 – Kurikulum | Faza 2 – Sadržaji | Faza 3 – Nastava | Faza 4 – Evaluacija |
|---|---|---|---|
| analiza potreba i studija slučaja, predznanje, kompetencije, ishodi i preduslovi, plan, pokazatelji, validacija | lekcija, primeri, zadaci, rešavač zadataka, provera kvaliteta, formatiranje | agent nastavnik deli lekciju na delove, simulirani učenici ih usvajaju (prostor znanja), stanje znanja | test, ocenjivanje (BLIM), ostvarenost ishoda, ocena kvaliteta, povratna sprega, izveštaj |

**Pomoćni delovi** se protežu kroz sve faze:
- **Evaluatori** (evaluator kurikuluma i evaluator lekcije): LLM proverava rad drugog LLM agenta.
- **Model učenika**: prostor znanja i BLIM.
- **Graf znanja**: ontologija i SPARQL pravila.

Od 39 agenata, **29 je implementirano**, a 10 je „hello world“. Evaluirati se mogu samo implementirani agenti.

---

## 2. Načini evaluacije

Isti deo sistema može da se proveri na različite načine. Ovo su načini koji dolaze u obzir za ovaj sistem:

| Način | Šta znači | Za koje delove |
|---|---|---|
| **A. Automatska provera (kod)** | Program proveri da li je nešto ispravno: račun, pravila nad grafom, da li postoje svi delovi. Rezultat je uvek isti i potpuno pouzdan. | ocena kvaliteta, ostvarenost, validacija, graf |
| **B. Poređenje sa izvorom istine** | Izlaz se poredi sa nečim za šta znamo da je tačno, npr. udžbenikom (eBook) ili zvaničnim planom i programom. | studija slučaja, ishodi, lekcija, test |
| **C. LLM kao sudija** | Drugi LLM ocenjuje izlaz. To već rade evaluator kurikuluma i evaluator lekcije. Brzo je, ali sudija može i sam da pogreši. | studija slučaja, ishodi, lekcija |
| **D. Ručna (ekspertska) ocena** | Čovek (ja ili nastavnik) oceni izlaz po unapred zadatim kriterijumima, npr. ocenom od 1 do 5. Tako su rađene evaluacije 01 i 02. | sve što piše LLM |
| **E. Ubacivanje grešaka** | U ispravan materijal namerno ubacimo poznate greške i gledamo koliko ih proveravač pronađe. | evaluatori, rešavač, ocenjivač |
| **F. Provera smislenosti** | Kada ne postoji „tačan odgovor“, proverava se da li se deo ponaša logično (npr. bolji učenik ima bolji rezultat). | model učenika, agent nastavnik |
| **G. Isključivanje delova** | Sistem se pokrene sa nekim delom i bez njega, pa se poredi šta taj deo donosi. | evaluatori, samoispravka, model učenika |
| **H. Poređenje sa jednostavnijim rešenjem** | Isti zadatak uradi jedan LLM jednim promptom, pa se oba rezultata ocenjuju istim kriterijumima. | ceo sistem |

---

## 3. Evaluacija pojedinačnih delova

Za svaki deo navodim **šta se proverava**, **kako**, **koliko je to teško** i **šta je pokazala evaluacija 02**.

Težina:
- **lako**: kod ili jednostavno brojanje
- **srednje**: treba izvor istine ili ručni rad
- **teško**: nema jasnog „tačnog odgovora“
- **ne može**: u okviru ovog rada

### Faza 1 – Dizajn kurikuluma

| Deo | Šta i kako proveriti | Mera | Težina | Evaluacija 02 |
|---|---|---|---|---|
| Studija slučaja (analiza potreba) | Svaku činjeničnu tvrdnju uporediti sa udžbenikom (B), uz ručnu proveru (D). | broj netačnih tvrdnji | srednje | Istorija: 2 greške pronađene i ispravljene (Lepenski Vir, Vinča). Biologija: koren ispravljen. Hemija: formula CO₂ ostala, evaluator je nije video. |
| Ishodi učenja | Uporediti sa zvaničnim planom i programom za 5. razred (B): da li su merljivi, da li je nivo po Blumu primeren uzrastu. | koliko ishoda se poklapa sa programom, koliko je nemerljivih | lako | 4 / 3 / 4 ishoda. Biologija više nema nemerljiv ishod. Hemija i dalje ima „sintezu“ (preteško) i dva slična ishoda. |
| Preduslovi među ishodima | Ručno proveriti da li redosled ima smisla (D). Pravila nad grafom proveravaju da nema kruga (A). | broj nelogičnih veza | lako | Istorija ispravljena (O4 sada traži O1). Biologija: manje grananja (2 veze umesto 6). |
| Kompetencije, predznanje, postojeći kurikulum | Ručno (D). Ne postoji zvanična „tačna lista“ kompetencija. | ocena 1–5 | teško | Uglavnom prepričavaju zadati obuhvat; nije se menjalo. |
| Pokazatelji, validacija, plan | Kod: da li svaki ishod ima pokazatelj i čas (A). | da / ne | lako | Prošlo u sva tri predmeta. |

### Faza 2 – Kreiranje nastavnih sadržaja

| Deo | Šta i kako proveriti | Mera | Težina | Evaluacija 02 |
|---|---|---|---|---|
| **Lekcija – tačnost** | Profesorova ideja: lekciju podeliti na pojedinačne tvrdnje i svaku uporediti sa udžbenikom (eBook): *potvrđena / u suprotnosti / nije u udžbeniku* (B). | **% tvrdnji potvrđenih udžbenikom** | srednje | Ručno: istorija delimično ispravljena (uvod da, zadaci ne); biologija ima grešku o floemu. Polje `textbook_source` postoji, samo treba ubaciti tekst iz udžbenika. |
| Lekcija – uzrast i obuhvat | Da li ima pojmova koji nisu u programu za 5. razred (B). Obuhvat već proverava agent scope_check (C). | broj pojmova van programa | srednje | Biologija: ksilem, floem, hloroplasti (preteško). Hemija: formule koje ne ulaze u gradivo. |
| Lekcija – pokrivenost ishoda | Da li je svaki ishod obrađen u lekciji i ima zadatak (A ili D). | % pokrivenih ishoda | lako | U sva tri predmeta svaki ishod ima zadatak. |
| Zadaci i rešenja | Rešavač već nezavisno rešava zadatke i poredi rešenja sa autorom. Da bi se proverio sam rešavač, ubaciti pogrešna rešenja (E). | broj neslaganja; % uhvaćenih ubačenih grešaka | lako | Istorija: 1 neslaganje. Biologija i hemija: 0. |
| Primeri, provera kvaliteta, formatiranje | Kod (A): da li postoje svi delovi. | da / ne | lako | Provera kvaliteta u istoriji sada daje 4 primedbe (ranije 0). |

### Faza 3 – Realizacija nastave

| Deo | Šta i kako proveriti | Mera | Težina | Evaluacija 02 |
|---|---|---|---|---|
| Agent nastavnik | Da li delovi časa pokrivaju celu lekciju, idu logičnim redom i poštuju zadato ograničenje (F, A). | broj delova; pokriveni ishodi | lako | Istorija: 14 delova, iako uputstvo dozvoljava 8. Biologija 8, hemija 10. |
| **Model učenika** (prostor znanja + BLIM) | Ne može se porediti sa pravim učenicima, ali može da se proveri da li se ponaša smisleno (F): bolji učenik ima bolji rezultat; nema učenja bez preduslova; rezultati su slični kroz više pokretanja; kako se rezultat menja kad se promene parametri (0.1, 0.5, β, η). | redosled rezultata; broj usvajanja bez preduslova; rasipanje kroz N pokretanja | srednje | Redosled slabiji < prosečni < bolji važi svuda. Bez preduslova: 0/34, 0/18, 1/24. Početnik se „zaglavi“ (stanje {}) u sva tri predmeta. |
| Stanje znanja | Kod (A): stanje mora biti dozvoljeno u prostoru znanja i isto u celom sistemu. | da / ne | lako | Isto u času, testu, izveštaju i grafu. Ali stanje **posle testa** ne poštuje preduslove (nov problem). |
| Da li model učenika liči na prave učenike | Za to su potrebni pravi podaci (rezultati pravih učenika). | – | ne može | Ograničenje rada. |

### Faza 4 – Evaluacija i unapređenje

| Deo | Šta i kako proveriti | Mera | Težina | Evaluacija 02 |
|---|---|---|---|---|
| Test | Da li svako pitanje proverava neki ishod i da li je ponuđeni „tačan odgovor“ zaista tačan (D, B). | % pitanja povezanih sa ishodom; broj pogrešnih ključeva | lako | Hemija: „rđanje stvara gasove“ se boduje kao tačno. Test nema evaluatora. |
| **Ocenjivač odgovora** | BLIM unapred odluči da li učenik odgovara tačno, pa znamo kakav odgovor je trebalo da bude. Ocenjivač treba da da isti rezultat (A). | **% slaganja ocenjivača sa BLIM odlukom** | lako | Nije posebno mereno, a podaci postoje u izlazu („blim“ deo). Lako se doda. |
| Ostvarenost ishoda, ocena kvaliteta | Proveriti da je račun tačan (A) i da ocena prati stvarni kvalitet, tj. da je niska kad materijali imaju greške (D). | da li ocena odgovara ručnoj oceni | srednje | Istorija 53.0 (sistem video greške). Hemija 84.4, a to je lažno visoko jer evaluator nije video greške. |
| Povratna sprega, optimizacija, izveštaj | Kod (A): da li dorada kreće kad je ocena ispod granice. | da / ne | lako | Istorija: dorada tražena (53 < 60). |

### Pomoćni delovi

| Deo | Šta i kako proveriti | Mera | Težina | Evaluacija 02 |
|---|---|---|---|---|
| **Evaluatori (LLM sudije)** | (1) Uporediti nalaze evaluatora sa ručnom evaluacijom (D). (2) U ispravnu lekciju ubaciti 5–10 poznatih grešaka i brojati koliko ih evaluator pronađe (E). (3) Uporediti nalaze evaluatora sa udžbenikom i bez njega (G). | koliko pravih grešaka je pronašao; koliko je lažnih primedbi dao | srednje | Od 10 poznatih grešaka iz evaluacije 01 uočeno je 6 (5 ispravljeno, 1 delimično), a propuštene su 4. Bar jedna primedba je bila pogrešna („prije nove ere“). |
| Graf znanja | SPARQL pravila proveravaju da li je graf ispravan (A). | broj prekršenih pravila | lako | 0 / 0 / 0 (biologija ranije 1). |
| Ponovljivost | Isti ulaz pokrenuti više puta i porediti rezultate (compare_runs.py). | razlika između pokretanja | lako | Keš i seed omogućavaju ista pokretanja; za rasipanje treba N pokretanja bez keša. |

---

## 4. Pregled: šta se lako, a šta teško evaluira

| Težina | Delovi | Zašto |
|---|---|---|
| **Lako** | validacija, pokazatelji, graf znanja, stanje znanja, ocena kvaliteta (račun), povratna sprega, pokrivenost ishoda, rešavač, ocenjivač (prema BLIM-u), ishodi (prema programu), test | Postoji jasno pravilo ili tačan odgovor, a proveru radi kod ili jednostavno brojanje. |
| **Srednje** | tačnost lekcije i studije slučaja (prema udžbeniku), uzrast i obuhvat, evaluatori, model učenika (smislenost), da li ocena kvaliteta prati stvarni kvalitet | Potreban je spoljni izvor istine (udžbenik) ili ručni rad. |
| **Teško** | kompetencije, analiza potreba, predznanje, „kvalitet“ lekcije kao nastavnog materijala | Ne postoji jedan tačan odgovor; potrebna je ocena eksperta (nastavnika). |
| **Ne može (u ovom radu)** | da li bi pravi učenici naučili iz ovih lekcija; da li model učenika liči na prave učenike; 10 agenata koji su „hello world“ | Potrebni su pravi učenici i pravi podaci, ili agent ne radi ništa. |

---

## 5. Evaluacija celog sistema

Ceo sistem se ne može oceniti jednim brojem. Predlažem pet provera koje zajedno daju dobru sliku.

### 5.1 Poređenje sa jednim promptom (najvažnije)

Jednom LLM-u se zada isti zadatak jednim promptom: „napravi ishode, lekciju i test za Građu biljke, 5. razred“.
Rezultat se oceni **istim kriterijumima** kao rezultat sistema: tačnost prema udžbeniku, uzrast, obuhvat,
pokrivenost ishoda i ispravnost testa. Ova provera odgovara na pitanje:
**da li više agenata donosi nešto što jedan LLM ne može?**

### 5.2 Isključivanje delova

Sistem se pokrene sa nekim delom i bez njega. Poređenje evaluacija 01 i 02 je zapravo već takva provera:
u 02 su dodati evaluatori, samoispravka i novi model učenika.

| Šta se promenilo (01 → 02) | Istorija | Biologija | Hemija |
|---|---|---|---|
| Usvajanje bez preduslova | 3/22 → 0/34 | 4/20 → 0/18 | 3/26 → 1/24 |
| Prosek na testu | 76.6 → 61.0 | 73.8 → 68.8 | 75.0 → 68.8 |
| Ostvareni ishodi | 4/4 → 1/4 | 5/5 → 2/3 | 4/4 → 2/4 |
| Ocena kvaliteta | 76.6 → 53.0 | 73.8 → 84.4 | 75.0 → 84.4 |
| Greške iz 01 | 2 ispravljene, 1 delimično | 3 ispravljene, 1 nije | 0 ispravljenih, 3 nisu |

Ukupno je od 10 grešaka 5 ispravljeno, 1 delimično, a 4 nisu. Sledeći korak bi bio da se svaki deo isključi
posebno (npr. samo evaluatori bez novog učenika), da bi se tačno videlo šta koji deo donosi.

### 5.3 Praćenje greške kroz faze

Za svaku pronađenu grešku zapisati u kojoj fazi je nastala, kroz koje faze je prošla i ko ju je (ili nije) uhvatio.
Primeri iz evaluacije 02:
- **Hemija:** netačan opis rđanja prošao je od lekcije do testa, gde se boduje kao tačan odgovor. Niko ga nije uhvatio.
- **Istorija:** Lepenski Vir kao paleolitsko nalazište. Ispravljeno je u studiji slučaja i u uvodu lekcije, ali ne i u zadacima.

Mera je **u kojoj fazi je greška uhvaćena**. Što ranije, to bolje.

### 5.4 Ponovljivost

Isti ulaz se pokrene N puta (npr. 5) bez keša. Gleda se koliko se razlikuju ishodi, lekcije i rezultati učenika.
Sistem koji svaki put daje bitno drugačiji kurs teško je oceniti.

### 5.5 Ocena nastavnika (opciono)

Jedan ili dva nastavnika ocene konačni kurs (ishode, lekciju i test) od 1 do 5 po kriterijumima: tačnost,
primerenost uzrastu, jasnoća, usklađenost sa programom. Ovo je najbliže pitanju „da li je kurs dobar“.

---

## 6. Da li evaluacija svih delova znači evaluaciju celog sistema?

> **Ne.** Evaluacija delova je potrebna, ali nije dovoljna.

Ovo je isto kao u programiranju: da svaka funkcija prolazi svoj test ne znači da ceo program radi.
Potrebni su i testovi koji proveravaju kako delovi rade zajedno. Kod ovog sistema postoje četiri konkretna razloga:

1. **Greške se prenose.** Mala greška u studiji slučaja postaje greška u lekciji, pa netačan „tačan odgovor“ na testu.
   Svaki deo posebno može da izgleda „u redu“, a celina da bude pogrešna.
2. **Delovi utiču jedni na druge.** Evaluator i agent koji piše koriste isti jezički model, pa često „ne vide“ iste greške.
   To se vidi tek kad se gleda celina.
3. **Primer iz hemije.** U evaluaciji 02 su svi delovi hemije „prošli“: evaluatori nisu našli ništa, pravila nisu prekršena,
   a ocena je 84.4. Ipak, kurs ima tri poznate greške. Gledanje svakog dela posebno ovo ne bi otkrilo.
4. **Neka pitanja postoje samo za celinu.** Pitanje „da li je sistem bolji od jednog LLM-a“ nema smisla postaviti za jedan agent.

**Važi i obrnuto:** dobra ocena celine ne garantuje da su svi delovi dobri. U istoriji je ocena kvaliteta pala na 53
i tako ispravno pokazala problem, ali bez provere delova ne bi se znalo **gde** je problem.
Zato su potrebne obe vrste evaluacije: **delovi pokazuju gde je greška, a celina pokazuje da li sistem radi.**

---

## 7. Šta pokazuje poslednje pokretanje (evaluacija 02) – ukratko

- **Sistem se na sva tri predmeta ponaša isto:** isti tok, isti oblik kursa (3–4 ishoda, lekcija od 401 do 462 reči,
  4–5 zadataka), isti redosled učenika.
- **Greške su iste vrste:** LLM napiše netačnu ili preteško objašnjenu stvar, evaluator je ponekad ne vidi,
  a ispravka je ponekad samo delimična.
- **Razlika je u domenu:**
  - istorija (činjenice i datumi) ima najviše vidljivih grešaka, ali ih evaluator najlakše nađe
  - biologija ima pogrešne ili preteške pojmove
  - hemija izgleda najbolje, ali samo zato što evaluator ništa nije našao
- **Najslabija tačka je tačnost sadržaja.** Zato je provera prema udžbeniku najvažniji sledeći korak.

---

## 8. Ograničenja

- Tri studije slučaja, po jedan čas i četiri učenika: premalo za statističke zaključke. Brojevi pokazuju trend, a ne dokaz.
- Ručnu ocenu je dala jedna osoba.
- Svi agenti i evaluatori koriste isti jezički model.
- Model učenika nije poređen sa pravim učenicima, pa parametri (0.1, 0.5, β, η) nisu potvrđeni podacima.
- 10 od 39 agenata nije implementirano, pa se ne mogu ni evaluirati.

---

> **Zaključak u jednoj rečenici:** sistem se evaluira na dva nivoa. Delovi se proveravaju kodom, prema udžbeniku
> i programu, ubacivanjem grešaka i proverom smislenosti, a ceo sistem poređenjem sa jednim LLM-om, isključivanjem
> delova i praćenjem grešaka kroz faze. Tek oba nivoa zajedno pokazuju da li sistem radi dobro.
