# Evaluacija agenata po studijama slučaja

Ispravljeno: 08.12.2026.

## Pokretanja

| Studija slučaja | Ulaz | Osnovna verzija (run_*.json) | Sa dopunjenim grafom | Materijali (osnovna verzija) |
|---|---|---|---|---|
| Istorija | config/cases/istorija.yaml | run_20261205_124221 | run_20261205_134717 | output/materijali_20261205_124221 |
| Biologija | config/cases/biologija.yaml | run_20261205_125234 | | output/materijali_20261205_125234 |
| Hemija | config/cases/hemija.yaml | run_20261205_130001 | | output/materijali_20261205_130001 |




## Faza 1 - Dizajn kurikuluma

Gde gledam: kurikulum.md, izvestaj.md (odeljak 0)

| Agent | | Istorija | Biologija | Hemija |
|---|---|---|---|---|
| **Agent za analizu obrazovnih potreba** (LLM) | Dobro | Oblast, ciljnu grupu, broj casova i potrebe prepisuje iz ulaza. Sam smislja studiju slucaja i ogranicenja. | Postuje zadata polja. Ono sto preformulise iz izlaza jesu potrebe, dodaje primenu znanja na praktican zadatak. Takodje sam smislja studiju slucaja i ogranicenja. | Poštuje zadata polja. Pored obuhvata dodaje i jednu smislenu potrebu (razlika između sagorevanja i rđanja). Studija slučaja je realna i bliska učenicima (drvo u kaminu). Ograničenja su dosledna obuhvatu (bez formula i računa) i uključuju bezbednost sa plamenom. |
| | Problemi | Potrebe su iste kao ono što sam zadala u „ulazi“, samo drugačije napisane – agent ništa ne dodaje. Studija slučaja ima činjenične greške, a na njoj se zasnivaju lekcija, zadaci i test. | Studija slučaja je izmišljena i nerealna. Brojevi (dužina korena, visina stabla, dužina lista) ne pomažu u učenju. | Studija slučaja sadrži formulu (CO2), iako formule ne ulaze u kurs. Opis rđanja nije tačan. Ima i jezičkih grešaka (bez slova č, ć, š, ž i pogrešne reči). |
| | Primer / dokaz | „Lepenski Vir, koji datira iz kasnog paleolita“ – Lepenski Vir je iz mezolita. | „5-metarska jabuka … dužina korena 30 cm“ – koren tako velikog drveta je mnogo duži i ne može se izmeriti u dvorištu. | „pepeo i gasovi (CO2, vodena para)“ – formula. Za rđanje piše da oslobađa toplotu i gas, a to se ne vidi – rđanje je vrlo sporo. „Ucioci“, „rdzanja“ – jezičke greške. |
| | Domenska zavisnost | **Srednja.** U istoriji agent pravi činjenične greške u studiji slučaja, jer model ne zna dovoljno dobro ovu oblast. Potrebe samo prepisuje iz ulaza. | **Srednja.** Ponaša se isto kao u ostalim oblastima, ali u studiju slučaja ubacuje brojeve koji biologiji ovde ne trebaju – zato je primer nerealan. | **Srednja.** Ovde mu najbolje ide: studija slučaja je realna i svakodnevna. Ipak, nije poštovao da formule ne ulaze (CO2). |
| | Šta mu treba | Kad korisnik zada šta ulazi u kurs, agent samo prepisuje potrebe. Treba da doda nešto svoje (npr. veštine predmeta) ili da se pojednostavi. Studiju slučaja treba proveriti (udžbenik ili poseban agent za tačnost). | Ne treba ga terati da u svaki primer stavlja brojeve – samo tamo gde oblast to prirodno koristi. Studiju slučaja treba proveriti da li je realna. | Treba da proveri da li studija slučaja poštuje šta ne ulazi u kurs (npr. formule). Treba mu i provera tačnosti i jezika. |
| **Agent za analizu predznanja** (LLM) | Dobro | Predznanje se oslanja na ono što su učenici radili ranije (priroda i društvo: priroda, životinje, biljke) i na čitanje slika i mapa, što je realno za 5. razred. | Preduslovi su realni za 5. razred (kruženje vode, značaj vode, disanje živih bića). | Najbolji od tri predmeta: preduslovi su tačno ono što učenik 5. razreda zna (materija, boja, miris, topljenje leda), a nivoi se jasno razlikuju. |
| | Problemi | Deo predznanja je zapravo gradivo samog časa, a to ne bi smelo. Pominje i civilizacije, koje ne ulaze u kurs. | Nivoi učenika već znaju gradivo časa: bolji učenik unapred zna sve što čas treba da nauči, pa mu čas ništa ne donosi. | Mali problem: promene boje i mirisa i fizičke promene su delom već gradivo časa. Jezička greška („svesna je“). |
| | Primer / dokaz | „osnovno poznavanje pojmova lov, sakupljanje i uzgoj biljaka“ i kod boljeg učenika „razume arheološke nalaze kao izvore“ – to je baš ono što čas uči. „pojam civilizacije“ – civilizacije ne ulaze. | Početnik: „zna da biljka ima koren, stablo i list“; bolji učenik: „razume kako stablo prenosi vodu i kako list proizvodi hranu“ – to su ishodi časa. | Početnik: „prepoznaje promene boje i mirisa“ – to su znaci hemijske reakcije, deo časa. |
| | Domenska zavisnost | **Srednja do visoka.** Koliko dobro radi zavisi od toga da li je tema već delom učena ranije. Ovde meša predznanje sa gradivom časa. | **Visoka.** Delovi biljke se uče već u nižim razredima, pa agent ne ume da odvoji šta učenik zna od ranije, a šta je novo na ovom času. | **Niska.** Hemija je nova za 5. razred, pa je lako odvojiti predznanje od gradiva – ovde agent radi najbolje. |
| | Šta mu treba | Treba da zna šta tačno ulazi u čas, da to ne bi navodio kao predznanje (provera prema ishodima ili obuhvatu). | Izvor o tome šta se učilo u ranijim razredima (program prethodnih razreda), da bi znao šta je zaista predznanje. | Uglavnom radi dobro; treba mu samo provera da ne meša predznanje sa gradivom časa. |
| **Agent generator ucenika** (LLM) | Dobro | Napravio je 4 učenika sa traženim odnosom (1 slabiji, 2 prosečna, 1 bolji). Opisi ličnosti su raznoliki i realni za 5. razred. | Isto kao kod istorije: dobar odnos nivoa i različite, uverljive ličnosti. | Isto: dobar odnos nivoa i različite ličnosti; opis boljeg učenika je vezan za hemiju („pita o uzrocima reakcija“). |
| | Problemi | Predznanje učenika je samo prepisano iz agenta za predznanje: oba prosečna učenika imaju potpuno isto predznanje. Bolja učenica unapred zna deo gradiva časa (arheološki nalazi). | Prepisano predznanje, oba prosečna učenika ista. Nasleđuje problem agenta za predznanje: bolja učenica unapred zna celo gradivo časa. | Prepisano predznanje, oba prosečna učenika ista – i greška se prepisala („svesna je“ i za Nikolu). Učenici nemaju prezimena, za razliku od druga dva predmeta. |
| | Primer / dokaz | Jelena i Nikola: „razume razliku između prirodnih i veštačkih materijala, zna osnovne pojmove o vatri“ – isto, reč po reč. Ana: „razume … arheološke nalaze kao izvore“. | Ana: „razume kako stablo prenosi vodu … i kako list proizvodi hranu“ – to su ishodi časa. | Marija i Nikola imaju isto predznanje, sa istom greškom. Verovatnoće usvajanja su u sva tri predmeta iste (0.51, 0.64, 0.77, 0.88). |
| | Domenska zavisnost | **Niska.** Učenici su napravljeni isto kao u ostalim predmetima; od istorije zavisi samo tekst predznanja. | **Niska.** Isti broj učenika, isti nivoi i iste šanse za učenje kao u ostalim predmetima; menja se samo predznanje. | **Niska.** I ovde je sve isto (čak i imena se ponavljaju); od hemije zavisi samo predznanje. |
| | Šta mu treba | Prosečni učenici treba da imaju različito predznanje, a ne isto. | Bolji učenik ne bi smeo unapred da zna celo gradivo časa. | Opis ličnosti (npr. „brzoplet“) treba stvarno da utiče na to kako učenik uči i odgovara. |
| **Agent za analizu postojecih kurikuluma** (LLM) | Dobro | Jasno piše da radi iz znanja modela i ne izmišlja nazive programa ni dokumenata. Ishodi su primereni 5. razredu. | Jasno označen izvor. Dobro navodi šta se uči kasnije (tkiva, ksilem i floem, pigmenti), što pomaže da kurs ostane jednostavan. | Jasno označen izvor. Ishodi i sadržaji odgovaraju zadatom obuhvatu i primereni su uzrastu (sve rečima, bez formula). |
| | Problemi | Uglavnom ponavlja ono što sam zadala u „ulazi“ i „ne ulazi“. Nije dao nijedno upozorenje o obuhvatu (npr. da li uz kameno doba ide i mezolit). Jezičke greške. | Uglavnom ponavlja zadati obuhvat, bez upozorenja. Jezičke greške. | Tvrdi da se ovo poklapa sa „tipičnim programom za 5. razred“, iako se hemija kao predmet uči tek od 7. razreda – trebalo je da upozori. Ono što „ne ulazi“ je samo prepisano. |
| | Primer / dokaz | „pećine, pećine“ (ponovljena reč), „Kamenо“, „bakarenog“. Upozorenja o obuhvatu: prazno. | „privanju biljke“ (nepostojeća reč). Upozorenja o obuhvatu: prazno. | „Obuhvat se poklapa sa tipičnim programom za 5. razred“. Upozorenja o obuhvatu: prazno. |
| | Domenska zavisnost | **Niska.** U sva tri predmeta se ponaša isto: potvrdi ono što je korisnik zadao i ne upozori ni na šta. | **Niska.** Isto ponašanje; jedino ovde doda nešto korisno o tome šta se uči kasnije. | **Niska po ponašanju, ali ovde se najviše vidi problem:** bez pravog programa ne zna da hemija nije predmet u 5. razredu. |
| | Šta mu treba | Pravi izvod iz nastavnog programa (polje curriculum_source) – bez njega samo ponavlja ulaz. | Da kritički proveri obuhvat, a ne samo da ga potvrdi. | Da zna za koji razred se predmet uči i da upozori kad tema ne odgovara razredu. |
| **Agent za identifikaciju kompetencija** (LLM) | Dobro | Tri kompetencije, sve potrebe su pokrivene, formulacija je dobra („Učenik je sposoban da…“). | Sve potrebe su pokrivene. K3 je dobro označena kao međupredmetna (saradnja u grupi). | Sve potrebe su pokrivene, kompetencije su jasne i primerene uzrastu. Nije ubacio međupredmetnu kompetenciju na silu. |
| | Problemi | Kompetencije su samo potrebe prepisane drugim rečima – nisu šire od ishoda, kako bi trebalo. K3 je pogrešno označena kao međupredmetna (tumačenje arheoloških nalaza je istorija). | K2 je vezana za studiju slučaja („u školskom dvorištu“), a kompetencija treba da bude opšta. K3 (grupna diskusija) je aktivnost, a ne sposobnost – zato je iz nje nastao ishod bez zadatka (O5). | Kompetencije su skoro iste kao potrebe i ishodi – ne dodaju ništa šire. K3 spaja tri potrebe u jednu dugu rečenicu. |
| | Primer / dokaz | K1 „prepozna i objasni razliku između paleolita i neolita“ i ishod O1 „razume i objasni razlike između paleolita i neolita“ – skoro isto. K3: tip „međupredmetna“. | K2: „…u realnoj situaciji u školskom dvorištu“; K3: „u grupi diskutuje i zajednički opiše…“. | K1 „razlikuje fizičku i hemijsku promenu“ = potreba 1 = ishod O1. |
| | Domenska zavisnost | **Niska.** U sva tri predmeta radi isto: preuzme potrebe i prepiše ih kao kompetencije. | **Niska.** Isti obrazac; ovde je problem što prenosi studiju slučaja u kompetencije. | **Niska.** Isti obrazac; ovde radi najčistije. |
| | Šta mu treba | Treba da pravi zaista šire kompetencije, npr. „rad sa istorijskim izvorima“ ili „snalaženje u vremenu“, a ne da ponavlja potrebe. | Ne bi smeo da vezuje kompetencije za konkretan primer, niti da aktivnost (diskusiju) predstavlja kao sposobnost. | Izvor: zvanične predmetne i međupredmetne kompetencije iz programa, umesto da ih izvodi samo iz potreba. |
| **Agent za definisanje nastavnih ishoda** (LLM) | Dobro | Ishodi su primereni 5. razredu i poštuju obuhvat. Pokazatelji su konkretni (šta učenik pokazuje). Ishodi idu od lakših ka težim. | Najbolji od tri predmeta: ishodi su jasni i merljivi, a preduslovi logični (prvo delovi biljke, pa uloga svakog dela, pa sve zajedno). | Ishodi poštuju obuhvat za 5. razred (sve rečima, bez formula) i lepo idu korak po korak. |
| | Problemi | Redosled ishoda nije uvek logičan: da bi učenik uporedio paleolit i neolit, prvo mora da zna kakav je paleolit – a agent je postavio obrnuto. Tekst o prelazu u neolit (O4) ne traži da učenik prvo nauči šta se menja u neolitu (O3). Neki ishodi su označeni kao teži nego što jesu. | Ishod „u grupi diskutuje“ (O5) je aktivnost na času, a ne nešto što se može proveriti zadatkom – zato za njega nema zadatka. | Dva ishoda kažu skoro isto (oba: opiši reakciju rečima). Jedan od njih je označen kao mnogo teži nego što jeste. |
| | Primer / dokaz | Opis paleolita (O2) zavisi od poređenja paleolita i neolita (O1), a treba obrnuto. | O5: „u grupi diskutuje i zajednički opiše…“ – sistem je i sam prijavio da ovaj ishod nema zadatak. | O3: „verbalno opiše jednostavne hemijske reakcije“ i O4: „formuliše opis reakcije rečima“ – isto; O4 je označen kao sinteza (najteži nivo). |
| | Domenska zavisnost | **Srednja.** Oblik zavisnosti prati predmet (istorija lanac sa grananjem), ali preduslovi su ovde najlošiji. | **Srednja.** Prepoznao je da su uloge korena, stabla i lista nezavisne (grananje) – to odgovara biologiji. | **Srednja.** Za hemiju je napravio lanac korak po korak, što odgovara postupnom gradivu, ali ponegde nepotrebno strog. |
| | Šta mu treba | Provera preduslova (da li zavisnost stvarno ima smisla i u kom smeru). | Pravilo da ishod mora biti merljiv – aktivnosti (diskusija, rad u grupi) nisu ishodi. | Provera da se ishodi ne ponavljaju i da je Blumov nivo tačan. |
| **Agent za strukturiranje nastavnog plana** (LLM) | Dobro | Jedan čas, svi ishodi su pokriveni. Teme idu logičnim redom: podela kamenog doba, paleolit, neolit, pa nalazi. Ovaj redosled je čak logičniji od redosleda u ishodima. | Svi ishodi pokriveni. Teme idu logično: prvo delovi biljke, pa uloga svakog dela, pa kako rade zajedno. | Svi ishodi pokriveni. Teme idu od lakšeg ka težem i završavaju se primerima iz svakodnevnog života. |
| | Problemi | Teme su iste kao ono što sam zadala u „ulazi“. Ne piše koliko vremena ide na koju temu. | Teme su skoro iste kao „ulazi“. Pet tema za jedan čas, a ne piše koliko vremena ide na koju. | Teme su skoro iste kao „ulazi“. Pet tema za jedan čas, a ne piše koliko vremena ide na koju. |
| | Primer / dokaz | 4 teme = 4 stavke iz „ulazi“, npr. „Promene u neolitu – zemljoradnja, stočarstvo, stalna naselja“. | 4 teme iz „ulazi“ i jedna nova: „Međuzavisnost korena, stabla i lista“. | 4 stavke iz „ulazi“, samo je jedna podeljena na dve teme (primeri su izdvojeni). |
| | Domenska zavisnost | **Niska.** Kurs ima samo 1 čas, pa agent nema šta da raspoređuje: sve stavi u taj čas. | **Niska.** Isto kao kod istorije – sve u jedan čas, teme iz ulaza. | **Niska.** Isto kao kod istorije i biologije. |
| | Šta mu treba | Treba ga probati sa više časova (npr. 3–4), da se vidi kako raspoređuje gradivo. | Da odredi koliko minuta ide na koju temu. | Da ne prepisuje samo ulaz, nego da sam podeli gradivo na smislene celine. |
| **Agent za definisanje pokazatelja ostvarenosti ishoda** (kod) | Šta zapravo radi | **Ništa ne smišlja sam.** Pokazatelj (po čemu se vidi da je učenik naučio ishod) napiše već agent za ishode. Ovaj agent ga samo prepiše i upiše u graf – ne menja ga i ne proverava. Zato je kvalitet pokazatelja zasluga (ili greška) agenta za ishode. | Isto kao kod istorije: samo prepiše pokazatelj od agenta za ishode. | Isto kao kod istorije: samo prepiše pokazatelj od agenta za ishode. |
| | Dobro | Svaki ishod u grafu dobija pokazatelj, i pokazatelji su konkretni – ali to je zasluga agenta za ishode, ne ovog agenta. | Pokazatelji su jasni – ali ih je napisao agent za ishode. | Pokazatelji su konkretni i primereni uzrastu – ali ih je napisao agent za ishode. |
| | Problemi | Ne proverava pokazatelje, pa samo prenosi i greške. | Ne proverava pokazatelje: prenosi i pokazatelj koji se ne može proveriti testom (O5). | Ne proverava pokazatelje: prenosi pokazatelj koji meša dve stvari (O4). |
| | Primer / dokaz | O1: „upoređuje ih u rećenju“ (greška preneta bez provere). | O5: „u grupnoj diskusiji i na posteru prikazuje…“. | O4: „napisuje verbalni zapis reakcije … i proverava da li su svi ključni znakovi prisutni“. |
| | Domenska zavisnost | **Nema.** Ne zavisi od predmeta, jer samo prenosi ono što je dobio. | **Nema.** Isto kao kod istorije. | **Nema.** Isto kao kod istorije. |
| | Šta mu treba | Da stvarno radi svoj posao: da proveri da li je pokazatelj merljiv, ili da ga sam napiše preko LLM-a. | Da odbaci pokazatelje koji se ne mogu proveriti (npr. „na posteru“, „u grupnoj diskusiji“). | Da proveri da pokazatelj meri tačno jedan ishod. |
| **Agent za validaciju kurikuluma** (kod) | Šta zapravo radi | Proverava da li kurikulumu nešto **fali**: da li svaki ishod ima kompetenciju, pokazatelj i čas u kome se uči. Ne proverava da li je to što postoji **dobro**. Ne koristi LLM. | Isto kao kod istorije. | Isto kao kod istorije. |
| | Dobro | Ništa ne fali – svaki ishod ima sve što treba. | Ništa ne fali. | Ništa ne fali. |
| | Problemi | Rekao je da je sve u redu, a nije primetio da je redosled ishoda pogrešan. | Rekao je da je sve u redu, a nije primetio ishod koji se ne može proveriti (grupna diskusija). | Rekao je da je sve u redu, a nije primetio dva ishoda koja kažu isto. |
| | Primer / dokaz | Rezultat: „sve u redu“, 0 problema. | Rezultat: „sve u redu“, 0 problema – a kasnije je baš taj ishod ostao bez zadatka. | Rezultat: „sve u redu“, 0 problema. |
| | Domenska zavisnost | **Nema.** Proverava isto u svakom predmetu. | **Nema.** | **Nema.** |
| | Šta mu treba | Da proverava i da li ishodi imaju smisla, a ne samo da li postoje. | Da proveri da li se ishod može proveriti zadatkom ili pitanjem. | Da proveri da se ishodi ne ponavljaju. |
| **Agent za generisanje dokumentacije kurikuluma** | hello world – nije implementiran | – | – | – |

### Zaključci iz fajla poredjenje.md – Faza 1

1. **Svi predmeti dobijaju kurikulum iste veličine.** U sva tri predmeta ima 3 kompetencije i 4–5 ishoda.
   To ne zavisi od predmeta, nego od uputstava koja agenti dobijaju.

2. **Agent dobro prepoznaje kako se gradivo uči u svakom predmetu.**
   - Hemija: ishodi idu jedan za drugim, kao stepenice – svaki zahteva prethodni.
   - Biologija: prvo se nauče delovi biljke, zatim uloga korena, stabla i lista (mogu bilo kojim redom), pa na kraju kako rade zajedno.
   - Istorija: nešto između ova dva.

3. **Ali redosled ishoda nije uvek tačan.** U istoriji je postavljeno da učenik prvo upoređuje paleolit i neolit,
   pa tek onda uči kakav je paleolit – a treba obrnuto. U hemiji jedan ishod bez potrebe zavisi od drugog.
   Samo je biologija bez greške. Ovo je važno jer se taj redosled koristi i kasnije (na času i u znanju učenika).

4. **Agent ponekad precenjuje koliko je ishod težak.** U istoriji i hemiji jedan ishod je označen kao najteži nivo,
   a zapravo traži nešto jednostavno (npr. da učenik zapiše reakciju rečima). U biologiji je težina primerena 5. razredu.

5. **Automatska provera kaže da je sve u redu, a nije.** Proverava samo da li nešto fali, ne i da li je dobro.
   Zato joj je promaklo sve što smo našli čitanjem: pogrešan redosled, ishod koji se ne može proveriti (biologija)
   i dva ista ishoda (hemija).

6. **Agent za plan nije pravo testiran.** Pošto kurs ima samo jedan čas, plan je u sva tri predmeta isti:
   sve gradivo u jedan čas. Da bi se ocenio, treba ga probati sa više časova.

**Zaključak za fazu:**

Faza 1 pravi kurikulum koji je **potpun i primeren 5. razredu** u sva tri predmeta: ništa ne fali, ishodi su jasni
i uglavnom poštuju ono što sam zadala da ulazi i ne ulazi u kurs.

Ali agenti **malo toga dodaju sami**. Kad korisnik precizno zada šta ulazi u kurs, agenti to samo prenose jedan drugom,
drugim rečima: obuhvat postaje potrebe, potrebe postaju kompetencije, a kompetencije ishodi – skoro ista rečenica tri puta.
Neki agenti samo prepisuju (pokazatelji, generator učenika), a neki samo potvrde ono što im je rečeno (analiza postojećih
kurikuluma nikad ne upozori ni na šta).

Ono što agenti stvarno smisle sami ima greške:
- **studija slučaja** – činjenične greške (Lepenski Vir u paleolitu), nerealni podaci (biologija) i formula koja ne ulazi u kurs (hemija);
- **redosled ishoda** – dobro prati predmet (hemija lanac, biologija grananje), ali u istoriji i hemiji ima pogrešnih zavisnosti;
- **predznanje** – u biologiji učenici unapred znaju gradivo časa, pa im čas ništa ne donosi.

Automatska provera to ne vidi: kaže „sve u redu“, jer proverava samo da li nešto postoji, a ne da li je dobro.

**Domen najviše utiče** na studiju slučaja (koliko model zna predmet) i na predznanje (koliko je tema već učena ranije).
Ostali agenti se ponašaju isto u svakom predmetu.

**Šta fazi 1 najviše treba:** pravi izvori (nastavni program, udžbenik) umesto znanja modela, provera tačnosti studije
slučaja i provera smisla (redosled ishoda, težina, da li se ishod može proveriti) – a ne samo provera da li nešto fali.

## Faza 2 - Kreiranje nastavnih sadrzaja

Gde gledam: lekcije.md, zadaci.md

| Agent | | Istorija | Biologija | Hemija |
|---|---|---|---|---|
| **Agent za generisanje lekcija** (LLM) | Dobro | Lekcija ima sve delove (uvod, objašnjenje, rešen primer, česte greške, rezime, pitanja). Pojmovi su jasno objašnjeni, a česte greške su dobro izabrane (npr. da su kuće postojale u paleolitu, da je vatra otkrivena tek u neolitu). | Ima sve delove. Osnovne uloge korena, stabla i lista su jasno objašnjene. Dobra česta greška: učenik misli da list „pije“ vodu iz zemlje. | Najbolja od tri lekcije: jasna, primerena 5. razredu, reakcije su opisane rečima kako je zadato. Rešeni primer (drvo u kaminu) ide lepo korak po korak, a česta greška (topljenje leda nije hemijska promena) je odlična. |
| | Problemi | Preuzela je greške iz studije slučaja i dodala nove – celo „rešenje“ primera se oslanja na netačne podatke o Lepenskom Viru. Ima i jezičkih grešaka. | Ima činjeničnu grešku o disanju biljke. Koristi pojmove koji su preteški za 5. razred (ksilem, floem), a „računa“ sa izmišljenim merama iz studije slučaja. Sama sebi protivreči: kaže da je greška reći da list pravi „hranu“, a to je baš ono što je zadato da učenici nauče. | Ima formulu (CO₂), iako formule ne ulaze u kurs. Kaže da reakcija mora imati svih pet znakova da bi bila potvrđena, što nije tačno. Rđanje opisuje netačno (ima miris i gas). |
| | Primer / dokaz | „na sloju iz kasnog paleolita pronađeni su kameni sekiri“, „drveni temelji kuća i žito u žitaricama“; „kameno doba“ umesto „kamenog doba“, „Samoprovjera“. | „diše (izdaha kiseonik)“ – pri disanju se kiseonik troši, a ne izdiše; „ksilemnih i floemnih kanala“; „koren, iako kratak (30 cm), dovoljno je dublji da zakopča drvo“. | „gasovi (CO₂ i vodena para)“; „da li su svi znakovi prisutni? Da … pa je reakcija potvrđena“; „miris rđanja“. |
| | Domenska zavisnost | **Srednja do visoka.** Oblik lekcije je isti u sva tri predmeta (isti šablon), ali tačnost zavisi od predmeta: u istoriji ima najviše činjeničnih grešaka. | **Visoka.** Ovde greši u osnovnoj činjenici i ne drži se nivoa 5. razreda. | **Niska do srednja.** Ovde je najtačnija; greške su manje (formula, preterano pravilo o znacima). |
| | Šta mu treba | Proveru činjenica (iz udžbenika ili nekog izvora), i da ne prenosi slepo greške iz studije slučaja. | Da se drži nivoa razreda i zadatog obuhvata (bez stručnih pojmova kao ksilem i floem). | Proveru da u lekciji nema ničega što ne ulazi u kurs (npr. formula), i proveru jezika. |
| **Agent za izbor instrukcione strategije** | hello world – nije implementiran | – | – | – |
| **Agent za planiranje nastavnih aktivnosti** | hello world – nije implementiran | – | – | – |
| **Agent za generisanje primera** (kod) | Šta zapravo radi | **Ne smišlja nove primere.** Iz lekcije samo izvuče deo „rešeni primer“ i stavi ga u posebnu zbirku primera. Ne koristi LLM. Pošto kurs ima jednu lekciju, zbirka ima samo jedan primer – isti onaj koji je već u lekciji. | Isto kao kod istorije. | Isto kao kod istorije. |
| | Dobro | Primer u zbirci je isti kao primer na času, pa se nikad ne razlikuju (npr. ne mogu imati različite podatke). | Isto: primer je isti kao u lekciji. | Isto: primer je isti kao u lekciji; ovde je primer i dobar (drvo u kaminu, korak po korak). |
| | Problemi | Ništa ne dodaje – učenik ne dobija nijedan novi primer. Prenosi i greške iz lekcije (netačni podaci o Lepenskom Viru). | Ništa ne dodaje. Prenosi grešku o disanju biljke i izmišljene mere iz lekcije. | Ništa ne dodaje. Prenosi formulu CO₂ iz lekcije. |
| | Primer / dokaz | Zbirka: 1 primer, „Kako iz Lepenskog Vira zaključujemo prelaz iz paleolita u neolit?“ – isti tekst kao u lekciji. | Zbirka: 1 primer, „Rešeni primer – korak po korak“ – isti tekst kao u lekciji. | Zbirka: 1 primer, „Sagorevanje drveta u kaminu“ – isti tekst kao u lekciji. |
| | Domenska zavisnost | **Nema.** Samo kopira, pa radi isto u svakom predmetu. | **Nema.** | **Nema.** |
| | Šta mu treba | Da pravi nove primere (preko LLM-a), drugačije od onog u lekciji, da bi učenik imao više primera za vežbu. | Da proveri primer pre nego što ga stavi u zbirku. | Da napravi više primera različite težine, npr. za slabije i za bolje učenike. |
| **Agent za generisanje zadataka** (LLM) | Dobro | Četiri zadatka, svaki ishod ima zadatak, a vrste su različite (objasni, primeni, nađi grešku). Zadatak sa greškom (Z3) je odličan: učenik treba da primeti da su pomešani paleolit i neolit. | Prvi zadatak je lak i primeren. Zadatak sa greškom (Z4) je dobar i zanimljiv: visina stabla nije izvor energije, nego sunce. | Prvi zadatak (razlika fizičke i hemijske promene na primeru drveta) je jasan i primeren 5. razredu. |
| | Problemi | Svi zadaci se oslanjaju na netačne podatke o Lepenskom Viru, pa učenik vežba na pogrešnim činjenicama. Zadatak kaže „na slici“, a slike nema – samo izmišljena tabela. | Ishod O5 nema nijedan zadatak. Rešenje Z2 je netačno: tvrdi da je koren od 30 cm dovoljan za drvo od 5 m. Brojevi iz studije slučaja su ubačeni bez potrebe. Opet ksilem i floem (preteško za 5. razred). | Najviše problema od tri predmeta: rešenja su puna hemijskih formula, iako formule ne ulaze u kurs. Za rđanje netačno tvrdi da oslobađa gas i toplotu. Z3 je zbunjujući i pretežak za 5. razred. |
| | Primer / dokaz | Z2: „Na slici arheološkog sloja… identifikuj“ + tabela „Paleolit: kameni sekiri… Neolit: drveni temelji kuća, žito“. | Z2: „dužina (30 cm) omogućava da dopre do vodonosnih slojeva … dovoljno je da zakopča jabuku u zemlju“. | Z4 rešenje: „gvožđe (Fe)“, „kiseonik (O₂)“, „hrđa (Fe₂O₃·nH₂O)“; tačan odgovor „gvožđe + kiseonik → hrđa + gasovi“ – rđanje ne stvara gas. |
| | Domenska zavisnost | **Visoka.** Vrste i broj zadataka su isti svuda (zadati uputstvom), ali tačnost jako zavisi od predmeta. U istoriji su greške nasleđene iz studije slučaja. | **Visoka.** U biologiji „računa“ sa brojevima koji ništa ne znače, jer uputstvo traži konkretne podatke. | **Visoka.** Zanimljivo: lekcija iz hemije je bila najbolja, a zadaci najgori – agent u zadacima ne poštuje da formule ne ulaze. |
| | Šta mu treba | Proveru činjenica (izvor, udžbenik), a ne samo da zadatak prati studiju slučaja. | Da pokrije sve ishode i da ne ubacuje brojeve tamo gde predmetu ne trebaju. | Proveru da rešenja poštuju obuhvat (bez formula) i da su hemijski tačna. |
| **Agent za resavanje zadataka** (LLM) | Šta zapravo radi | Sam reši svaki zadatak, bez gledanja u rešenje autora, pa uporedi svoj odgovor sa autorovim. Ako se ne slažu, prijavi to kao moguću grešku u zadatku. | Isto kao kod istorije. | Isto kao kod istorije. |
| | Dobro | Rešio je sva 4 zadatka, odgovori su jasni i kraći od autorovih. | Rešio je sva 4 zadatka; rešenja su jednostavnija i jasnija za učenika nego autorova. | Rešio je sva 4 zadatka. |
| | Problemi | Složio se sa autorom u svim zadacima, iako su svi zasnovani na netačnim podacima o Lepenskom Viru. Proverava samo da li odgovor odgovara datim podacima, a ne da li su podaci tačni. | Složio se sa netačnim rešenjem Z2 (koren od 30 cm „stabilizuje“ drvo od 5 m) – ponovio je istu grešku. | Ponovio je iste greške kao autor: rđanje „oslobađa gas i toplotu“ i „gvožđe + kiseonik → hrđa + gasovi“. I sam piše formule (O2, CO2), iako ne ulaze u kurs. |
| | Primer / dokaz | „Provereno 4 zadataka, neslaganja: 0“; u rešenju ponavlja „u paleolitnom sloju su nađeni kameni sekiri“. | „Provereno 4 zadataka, neslaganja: 0“; Z2: „Koren od 30 cm stabilizuje drvo“. | „Provereno 4 zadataka, neslaganja: 0“; Z1: „drvo + O2 → pepeo + gasovi“; Z4: „oslobađanje male količine gasa“. |
| | Domenska zavisnost | **Niska.** U sva tri predmeta se uvek složi sa autorom (0 neslaganja od 12 zadataka) – ponaša se isto bez obzira na predmet. | **Niska.** | **Niska.** |
| | Šta mu treba | Da ne bude „isti mozak“ kao autor: drugi model ili pristup izvoru znanja (udžbenik), da bi stvarno mogao da uhvati grešku. | Da proverava i da li rešenje ima smisla u stvarnosti, ne samo da li prati podatke iz zadatka. | Da proveri i da li rešenje poštuje obuhvat (bez formula). |
| **Agent za proveru kvaliteta materijala** (kod) | Šta zapravo radi | Ne koristi LLM. Proverava 5 pravila: lekcija ima sve delove, svaki ishod ima zadatak, zadaci imaju podatke i rešenje, i rešavač se slaže sa autorom. Kao i validacija, proverava da li nešto **postoji**, a ne da li je **tačno**. | Isto kao kod istorije. | Isto kao kod istorije. |
| | Dobro | Proverio je sve; lekcija ima sve delove i svaki zadatak ima rešenje. | Tačno je pronašao stvaran problem: ishod O5 nema nijedan zadatak. Isti problem je nezavisno našlo i pravilo u grafu. | Proverio je sve; ništa ne fali. |
| | Problemi | Rekao je „0 primedbi“, a nije video netačne činjenice o Lepenskom Viru ni zadatak koji traži sliku koje nema. | Pronašao je samo ishod bez zadatka; nije video grešku o disanju biljke ni netačno rešenje zadatka Z2. | Rekao je „0 primedbi“, a zadaci su puni formula koje ne ulaze u kurs i imaju netačno rešenje o rđanju. |
| | Primer / dokaz | Primedbe provere kvaliteta: 0. | Primedbe: 1 – „Ishod O5 nema nijedan zadatak“. | Primedbe: 0, iako u zadatku Z4 piše „hrđa (Fe₂O₃·nH₂O)“. |
| | Domenska zavisnost | **Nema.** Ista pravila za svaki predmet. Oslanja se i na rešavača, koji se uvek slaže sa autorom, pa ni tu ne može ništa da nađe. | **Nema.** | **Nema.** |
| | Šta mu treba | Proveru sadržaja, ne samo forme: da li su činjenice tačne (preko LLM-a ili izvora). | Da proveri i da li je nešto preteško ili prelako za razred. | Da proveri da li materijal poštuje šta ne ulazi u kurs (npr. formule). |
| **Agent za formatiranje i eksport** (kod) | Šta zapravo radi | Ne koristi LLM i ništa ne smišlja. Uzme ono što su napravili drugi agenti (ishode, plan, lekciju, primere, zadatke, rešenja) i složi to u tri pregledna dokumenta: kurikulum.md, lekcije.md i zadaci.md. To su fajlovi koje čitam u evaluaciji. | Isto kao kod istorije. | Isto kao kod istorije. |
| | Dobro | Dokumenti su pregledni i potpuni: kurikulum ima studiju slučaja, ograničenja, tabelu ishoda i plan; lekcija i zadaci su lepo podeljeni na delove. Lako se čitaju i mogu se dati nastavniku. | Isto: pregledno i potpuno. | Isto: pregledno i potpuno. |
| | Problemi | Nema svojih grešaka, ali sve greške drugih agenata prenosi u dokumente bez ikakve oznake. | Isto – prenosi greške (npr. o disanju biljke) bez upozorenja. | Isto – prenosi formule i netačno rešenje o rđanju bez upozorenja. |
| | Primer / dokaz | U kurikulum.md je prepisana studija slučaja „Lepenski Vir, koji datira iz kasnog paleolita“. | lekcije.md sadrži „diše (izdaha kiseonik)“. | zadaci.md sadrži „hrđa (Fe₂O₃·nH₂O)“. |
| | Domenska zavisnost | **Nema.** Isti format za svaki predmet. | **Nema.** | **Nema.** |
| | Šta mu treba | Radi ono što treba. Korisno bi bilo da u dokument doda i upozorenja koja su našle provere (npr. „ishod O5 nema zadatak“), da ih nastavnik vidi. | Isto. | Mogao bi da pravi i druge formate (npr. PDF ili Word) za nastavnike. |
| **Agent za organizaciju i distribuciju materijala** | hello world – nije implementiran | – | – | – |

### Zaključci iz fajla poredjenje.md – Faza 2

1. **Sve lekcije imaju isti oblik.** U sva tri predmeta lekcija ima istih 6 delova (uvod, objašnjenje, rešen primer,
   česte greške, rezime, pitanja) i dužinu od oko 370 do 500 reči – što je primereno za jedan čas.
   Oblik određuje šablon iz uputstva, a ne predmet.

2. **Zadaci su skoro isti u svakom predmetu.** Uvek 4 zadatka: 1 lak, 2 srednja, 1 težak, i tri vrste zadataka.
   Agent pravi tačno najmanje što uputstvo traži. Jedina razlika: hemija ima dva zadatka primene, jer je to postupno gradivo.

3. **Rešavač se nijednom nije usprotivio autoru (0 neslaganja u sva tri predmeta).** To ne znači da su rešenja dobra –
   ručno sam našla netačna rešenja u biologiji i hemiji. Rešavač ponavlja greške autora.

4. **Provera kvaliteta je našla samo jedan problem** (biologija: ishod O5 nema zadatak), jer proverava samo da li nešto fali,
   a ne da li je tačno.

5. **Automatska provera obuhvata (brojanje reči) uglavnom daje lažne uzbune** (npr. „metalno“ u pogrešnim ponuđenim
   odgovorima, „pronađeni“ umesto „pronalazak pisma“). Pravi izlazak van obuhvata našla sam ručno: hemijske formule
   u zadacima iz hemije (CO₂, Fe₂O₃).

**Zaključak za fazu:**

Faza 2 pravi **potpune i uredne materijale**: lekcija ima sve delove, svaki ishod (osim jednog u biologiji) ima zadatak,
svaki zadatak ima rešenje, a dokumenti su pregledni. Po obliku i broju materijali su isti u sva tri predmeta – to
određuju uputstva agentima, a ne predmet.

Najveći problem je **tačnost sadržaja**:
- greška iz studije slučaja (faza 1) prenosi se u lekciju, primer i zadatke i tu se još proširuje (Lepenski Vir);
- agenti prave i nove činjenične greške (disanje biljke, rđanje „oslobađa gas“);
- ne poštuju uvek uzrast i obuhvat (ksilem i floem u biologiji, hemijske formule u zadacima iz hemije).

Tačnost **zavisi od predmeta**, i to različito za različite agente: u hemiji je lekcija bila najbolja, a zadaci najgori.

**Nijedan agent ne proverava da li je sadržaj tačan.** Rešavač koristi isto znanje kao autor pa se uvek složi, provera kvaliteta
gleda samo da li nešto fali, a agent za primere samo kopira primer iz lekcije. Zato su sve greške koje sam našla čitanjem
promakle automatskim proverama.

**Šta fazi 2 najviše treba:** provera činjenica iz pravog izvora (udžbenik), provera da li materijal poštuje uzrast i šta
ne ulazi u kurs, i rešavač koji je zaista nezavisan od autora (drugi model ili izvor znanja).

## Faza 3 - Realizacija nastave

Gde gledam: platforma: snimak pokretanja (ucionica), izvestaj.md

| Agent | | Istorija | Biologija | Hemija |
|---|---|---|---|---|
| **Agent za pripremu nastavnog scenarija** | hello world – nije implementiran | – | – | – |
| **Agent za upravljanje ucionicom (Classroom Controller)** | hello world – nije implementiran | – | – | – |
| **Agent nastavnik (Teaching Agent)** (LLM) | Dobro | Podelio je lekciju na 9 malih delova i predaje ih redom kao u lekciji (uvod, pojmovi, primer korak po korak, provera). Rešeni primer je lepo podeljen na korake. | 8 delova, logičan redosled: prvo koren, stablo i list, pa primer za svaki, pa rezime. | 10 delova, logičan redosled od pojmova ka primeru i proveri; svaki deo je jedna mala celina. |
| | Problemi | Napravio je više delova nego što uputstvo dozvoljava (najviše 8), a delovi su kraći nego što treba (oko 30 reči umesto 60–100). Na času ponavlja netačne podatke o Lepenskom Viru iz lekcije. Neki delovi su povezani sa pogrešnim ishodom. | Delovi su kratki. Uvod je povezan sa ishodom O5 (grupna diskusija), iako ga ne obrađuje. | Najviše delova (10, a dozvoljeno je 8). Delovi su kratki (23–45 reči). |
| | Primer / dokaz | 9 delova; npr. „Korak 1 – identifikacija paleolitnih artefakata“ (28 reči); deo o arheološkim nalazima je povezan sa O2 i O4, a ne sa O3. | S1 „Uvod i motivacija“ → ishodi O1 i O5. | 10 delova; S5 „Verbalni zapis reakcije“ ima samo 23 reči. |
| | Domenska zavisnost | **Srednja.** Broj delova zavisi od predmeta (biologija 8, istorija 9, hemija 10 – postupno gradivo se deli na više koraka), ali greške su iste svuda: previše i prekratki delovi. | **Srednja.** | **Srednja.** |
| | Šta mu treba | Da poštuje uputstvo o broju i dužini delova. | Da tačno poveže svaki deo sa ishodom koji stvarno obrađuje. | Da ne prenosi greške iz lekcije – nastavnik bi trebalo da proveri ono što predaje. |
| **Agent za upravljanje stanjem znanja ucenika** (kod) | Šta zapravo radi | Ne koristi LLM. Za svakog učenika izračuna koliko je delova časa usvojio od onih koje je čuo, i na osnovu toga proceni koje ishode, teme i časove je savladao (savladano = bar polovina). | Isto kao kod istorije. | Isto kao kod istorije. |
| | Dobro | Računa ispravno i dosledno; slabiji učenik ima najnižu procenu (0.44). | Računa ispravno. | Računa ispravno; slabiji učenik ima najnižu procenu. |
| | Problemi | Ne računa predznanje: bolja učenica dobija nižu procenu (0.67) od prosečne (0.78), iako zna više. | Granica „bar pola“ je preblaga: i slabiji učenik koji je usvojio samo polovinu (4 od 8) „savladao“ je ceo čas i svih 5 tema. | Isto: svi učenici „savladali“ su ceo čas i svih 5 tema, pa procena ne razlikuje učenike. |
| | Primer / dokaz | Ana (bolja): procena 0.67; Jelena (prosečna): 0.78. | Marko (slabiji): 4/8 → savladane teme: 5 od 5. | Luka (slabiji): 5/10 → savladane teme: 5 od 5. |
| | Domenska zavisnost | **Nema.** Isto računanje u svakom predmetu. | **Nema.** | **Nema.** |
| | Šta mu treba | Da uračuna i ono što učenik zna od ranije (predznanje). | Strožiju granicu za „savladano“. | Da gleda i redosled: deo usvojen bez prethodnog ne bi trebalo da se računa kao pravo znanje. |
| **Agent za pracenje nastavnih aktivnosti** | hello world – nije implementiran | – | – | – |
| **Agent za proveru tacnosti materijala** | hello world – nije implementiran | – | – | – |
| **Agent za izvestavanje o realizaciji nastave** | hello world – nije implementiran | – | – | – |
| **Aktivnost: ucenici usvajaju deo lekcije** (aktivnost (kod)) | Šta zapravo radi | Nije agent, nego korak u simulaciji: posle svakog dela koji nastavnik preda, svaki od 4 učenika „odluči“ da li ga je usvojio. Samu odluku donosi model učenika. | Isto kao kod istorije. | Isto kao kod istorije. |
| | Dobro | Radi kako treba: svaki deo stigne do svih učenika, a sve se beleži (ko je šta usvojio) i vidi se na snimku časa. | Isto. | Isto. |
| | Problemi | Sama aktivnost nema grešaka – problemi su u modelu učenika (vidi red ispod). | Isto. | Isto. |
| | Primer / dokaz | Na snimku simulacije se za svaki deo vidi koji učenik ga je usvojio, a koji nije. | Isto. | Isto. |
| | Domenska zavisnost | **Nema.** | **Nema.** | **Nema.** |
| | Šta mu treba | Ništa posebno – radi svoj posao. | Ništa posebno. | Ništa posebno. |
| **Model ucenika (SimpleStudent)** (LLM + kod) | Dobro | Slabiji učenik uvek usvoji najmanje (4 od 9), a na testu je redosled ispravan: slabiji < prosečni < bolji. | Isto: slabiji usvoji najmanje, redosled na testu je ispravan. | Isto: slabiji usvoji najmanje, redosled na testu je ispravan. |
| | Problemi | Uči nasumično („kockica“ za svaki deo): često usvoji kasniji korak, a propusti raniji. Ne koristi ono što već zna: bolja učenica „propušta“ delove koje zna od ranije, pa na času naizgled nauči manje od prosečne. | Ista nasumičnost, ali ovde se manje vidi jer su delovi časa nezavisni (koren, stablo, list). Bolja učenica i ovde „propušta“ ono što zna. | Ista nasumičnost – skoro polovina usvojenih delova je usvojena bez prethodnog koraka. Bolji učenik „propušta“ 3 dela koja zna od ranije. |
| | Primer / dokaz | 13 od 22 usvojena dela su usvojena iako je raniji deo istog ishoda propušten; bolja učenica 6/9, prosečna 7/9. | 2 od 20 usvojenih delova bez prethodnog dela; bolja 5/8, prosečna 6/8. | 11 od 26 usvojenih delova bez prethodnog dela; bolji 7/10, prosečna 8/10; propušteni delovi koje zna: S2, S6, S8. |
| | Domenska zavisnost | **Niska.** Uči isto u svakom predmetu („kockica“). U istoriji se problem jako vidi, jer gradivo ide korak po korak. | **Niska.** Ista „kockica“, ali se problem ovde slabo vidi, jer su delovi časa nezavisni (koren, stablo, list). | **Niska.** Ista „kockica“; problem se jako vidi, jer i hemija ide korak po korak. |
| | Šta mu treba | **Treba ga zameniti** modelom koji je svestan strukture znanja: da teško usvaja deo ako ne zna prethodni. | Da koristi sopstvenu memoriju: ono što već zna ne može da „propusti“. | Da opis ličnosti (npr. „brzoplet“) stvarno utiče na to kako uči i odgovara. |

### Zaključci iz fajla poredjenje.md – Faza 3

1. **Čas ima 8 do 10 delova, zavisno od predmeta.** Hemija ima najviše (10), jer se postupno gradivo prirodno deli na
   više koraka, a biologija najmanje (8). Ovo je jedna od retkih stvari koja zaista zavisi od predmeta.

2. **Slabiji učenik uvek nauči najmanje** (4 od 9, 4 od 8, 5 od 10), što je očekivano.

3. **Bolji učenik na času nauči manje od prosečnog** u sva tri predmeta (npr. istorija 6 od 9 prema 7 od 9).
   To nije logično. Razlog: model učenika „propušta“ i delove koje bolji učenik već zna od ranije, a i „kockica“
   na samo 8–10 delova jako utiče na rezultat.

4. **Učenici često uče preskačući korake.** U istoriji je 13 od 22 usvojena dela usvojeno iako je raniji korak istog
   ishoda propušten, a u hemiji 11 od 26. Pravi učenik ne bi razumeo treći korak bez prvog.
   U biologiji je to samo 2 od 20, jer su delovi časa nezavisni (koren, stablo, list) – nema mnogo koraka koji se nadovezuju.

5. **Između ishoda je preskakanje ređe** (3 od 22, 4 od 20, 3 od 26), jer je dovoljno da učenik usvoji bar jedan deo
   prethodnog ishoda. Prava slika se vidi tek kad se gleda korak po korak (tačka 4).

**Zaključak za fazu:**

Čas tehnički radi: nastavnik lekciju deli na male delove i predaje ih logičnim redom, svaki deo stigne do svih učenika,
a sve se beleži i vidi na snimku. Broj delova prati prirodu predmeta.

Ali **simulacija učenja nije realna**, i to je najvažniji nalaz ove faze:
- **Model učenika uči nasumično** – za svaki deo „baci kockicu“ i ne gleda da li zna prethodni korak. Zato u istoriji i hemiji
  skoro polovina usvojenih delova dolazi bez prethodnog koraka.
- **Ne koristi ono što već zna** – bolji učenik „propušta“ delove koje zna od ranije, pa na času naizgled nauči manje od prosečnog.
- **Opis ličnosti ne utiče na učenje** – ponašanje zavisi samo od nivoa i kockice.
- **Procena znanja to ne ispravlja** – ne računa predznanje, a granica za „savladano“ je toliko blaga da su skoro svi učenici
  „savladali“ sve.

Nastavnik pravi manje greške: previše i prekratke delove, i na času ponavlja netačne podatke iz lekcije, jer ništa ne proverava.

Domen ovde malo utiče: model učenika i procena znanja rade isto u svakom predmetu. Od predmeta zavisi samo **koliko se
problem vidi** – više kad gradivo ide korak po korak (istorija, hemija).

Važno je i da je **5 od 9 agenata ove faze samo „hello world“** – među njima i agent za proveru tačnosti materijala,
a upravo provera tačnosti sistemu najviše nedostaje (vidi fazu 2).

**Šta fazi 3 najviše treba:** novi model učenika svestan strukture znanja (teško usvaja deo ako ne zna prethodni,
koristi ono što već zna, ponaša se u skladu sa svojim opisom), realnija procena znanja i implementiran agent za proveru tačnosti.

## Faza 4 - Evaluacija i unapredjenje

Gde gledam: test.md, izvestaj.md

| Agent | | Istorija | Biologija | Hemija |
|---|---|---|---|---|
| **Agent za generisanje testova** (LLM) | Dobro | 8 pitanja, svaki ishod ima jedno pitanje sa ponuđenim odgovorima i jedno otvoreno. Ponuđeni pogrešni odgovori su smisleni (npr. „metalno oruđe u paleolitu“). | 10 pitanja, sva pitanja su jasna; prvo pitanje (koji deo biljke upija vodu) je odlično za 5. razred. | Najbolji test od tri: pitanja o fizičkoj i hemijskoj promeni i o reaktantima su jasna, tačna i primerena uzrastu. |
| | Problemi | Pitanja se oslanjaju na netačne podatke o Lepenskom Viru. Jedno pitanje traži sliku koje nema. Jedno pitanje ne proverava znanje istorije, nego „koju vrstu teksta treba napisati“. | Test „nagrađuje“ grešku iz lekcije: kao tačnu funkciju lista navodi „izdahivanje kiseonika“. Pitanja o ksilemu i pritisku korena su preteška. Opet izmišljene mere (koren 30 cm). | Pitanje o rđanju ima netačan „tačan odgovor“ (da rđanje stvara gasove). U očekivanom odgovoru je formula CO₂. |
| | Primer / dokaz | T5: „u neolitnom sloju pronađeni su drveni temelji kuća i žitarice“; T3: „Na slici je prikazan…“; T7: „Koju vrstu teksta učenik treba da napiše…“. | T7 – kao funkcija lista navedeno „Disanje – izdahivanje kiseonika“; T6: „voda pod pritiskom korena kroz ksilem“. | T7 – tačan odgovor C: „Gvožđe + kiseonik → crvena hrđa + gasovi“; T6: „gasovi (CO₂ i vodena para)“. |
| | Domenska zavisnost | **Visoka.** Oblik testa je isti svuda (2 pitanja po ishodu), ali tačnost zavisi od predmeta i od grešaka iz lekcije. | **Visoka.** Ovde test učvršćuje činjeničnu grešku. | **Visoka.** Ovde je test najbolji, ali ima jedno netačno pitanje. |
| | Šta mu treba | Proveru činjenica, i da ne pravi pitanja o slici kad slike nema. | Da ne prenosi greške iz lekcije – pitanja treba proveriti prema izvoru (udžbenik). | Proveru da tačan odgovor zaista jeste tačan, i proveru obuhvata (bez formula). |
| **Agent za proveru obuhvata** (LLM) | Šta zapravo radi | Ne menja materijale. Za svaku lekciju, zadatak i pitanje proveri koje pojmove iz „ulazi“ i „ne ulazi“ obrađuje, i to upiše u graf. Za razliku od brojanja reči, razume smisao (npr. zna da pogrešan ponuđeni odgovor nije greška). | Isto kao kod istorije. | Isto kao kod istorije. |
| | Dobro | Ispravno je zaključio da nema izlaska van obuhvata: pomen metalnog oruđa u pogrešnim ponuđenim odgovorima nije računao kao grešku. Potvrdio je da lekcija pokriva sve što ulazi. | Nije našao izlazak van obuhvata; svi obavezni pojmovi su pokriveni. | Potvrdio je da su svi obavezni pojmovi pokriveni. |
| | Problemi | Nema. Ovde je radio bolje od automatskog brojanja reči (koje je dalo lažne uzbune). | Nije primetio pojmove preteške za uzrast (ksilem, floem), jer oni formalno nisu bili na spisku „ne ulazi“. | Promakle su mu hemijske formule, iako formule ne ulaze u kurs – verovatno ih je smatrao „usputnim pominjanjem“. |
| | Primer / dokaz | Van obuhvata: 0; neobrađeni obavezni pojmovi: 0. | Van obuhvata: 0. | Van obuhvata: 0 – a u zadatku Z4 piše „hrđa (Fe₂O₃·nH₂O)“, u lekciji i testu „CO₂“. |
| | Domenska zavisnost | **Srednja.** U istoriji radi odlično, u hemiji propušta upravo ono što je isključeno. | **Srednja.** | **Srednja.** |
| | Šta mu treba | Ništa bitno – ovde je pouzdaniji od brojanja reči. | Da prijavi i pojmove koji su preteški za uzrast, ne samo one sa spiska. | Strožije uputstvo: i kratko pominjanje isključenog pojma (npr. formula u rešenju) treba prijaviti. |
| **Agent za ocenjivanje odgovora** (LLM) | Dobro | Pitanja sa ponuđenim odgovorima ocenjuje kod (uvek tačno). Otvorena pitanja ocenjuje LLM, pošteno i sa delimičnim poenima i jasnim obrazloženjem. | Ocene su poštene i obrazložene; npr. početniku daje 0 kad navede „koren, plod i cvet“ umesto „koren, stablo i list“. | Ocene su poštene; početnik dobija delimične poene kad navede samo deo odgovora. |
| | Problemi | Ocenjuje prema očekivanom odgovoru iz testa, pa ako je on zasnovan na netačnim podacima, i ocena ih prihvata. | Ako je odgovor tačan, a „tačan odgovor“ testa pogrešan (disanje lista), ocenjivač to ne može da primeti. | Isto: kod pitanja o rđanju „tačan“ je netačan odgovor, pa učenik koji zna bolje gubi poene. |
| | Primer / dokaz | Početnik, T2: 1 poen – „Naveden je samo neolit, paleolit karakteristika nedostaje.“ | Početnik, T2: 0 poena – „Navedeni delovi (plod i cvet) nisu traženi osnovni delovi.“ | Početnik, T2: 1 poen – „Naveden je primer hemijske promene, ali nedostaje primer fizičke.“ |
| | Domenska zavisnost | **Niska.** Ocenjuje jednako dobro u svakom predmetu; greške dolaze iz testa, ne od ocenjivača. | **Niska.** | **Niska.** |
| | Šta mu treba | Ništa bitno – radi dobro. | Da može da prijavi kad mu očekivani odgovor izgleda netačno. | Isto: da prijavi sumnjiv „tačan odgovor“ umesto da ga slepo prati. |
| **Agent za analizu gresaka ucenika** | hello world – nije implementiran | – | – | – |
| **Agent za analizu ostvarenosti nastavnih ciljeva** (kod) | Šta zapravo radi | Ne koristi LLM. Na osnovu poena na testu izračuna za svaki ishod koliko je razred uspešan, i da li je ishod ostvaren (bar 50%). | Isto kao kod istorije. | Isto kao kod istorije. |
| | Dobro | Za svaki ishod izračuna koliko je razred uspešan na testu (npr. O1: 88%). | Ispravno računa uspeh po ishodu. | Ispravno računa; vidi se da su O3 i O4 najslabiji (56% i 50%). |
| | Problemi | Granica je preblaga: ishod se smatra ostvarenim već sa 50%, pa su ostvareni svi ishodi u sva tri predmeta. | I ishod O5 (grupna diskusija), koji nije ni vežban, „ostvaren“ je – samo na osnovu testa. O4 je tačno na granici (50%). | O4 je tačno na granici (50%) i računa se kao ostvaren. |
| | Primer / dokaz | Ostvareno 4 od 4 (O4: 62%). | Ostvareno 5 od 5 (O4: 50%, O5: 62%). | Ostvareno 4 od 4 (O4: 50%). |
| | Domenska zavisnost | **Nema.** Isto računanje svuda. | **Nema.** | **Nema.** |
| | Šta mu treba | Strožiju granicu (npr. 70%) ili oznaku „na granici“. | Da uzme u obzir i da li je ishod uopšte vežban (zadatak). | Isto kao kod istorije. |
| **Agent za adaptivno prilagodjavanje nastave** (kod) | Šta zapravo radi | Ne koristi LLM. Za svakog učenika iz njegovog znanja i redosleda ishoda odredi šta je savladao, šta treba da uči sledeće i šta treba proveriti. | Isto kao kod istorije. | Isto kao kod istorije. |
| | Dobro | Za svakog učenika daje jasan plan: šta je savladao, šta da uči sledeće i šta to otključava. Dobra ideja za individualni rad. | Plan za svakog učenika, sa sledećim korakom. | Plan za svakog učenika, sa sledećim korakom. |
| | Problemi | Plan se oslanja na redosled ishoda, a on je u istoriji delimično pogrešan – pa i plan nasleđuje grešku. Nijedan ishod nije označen kao slab. | Nijedan ishod nije označen kao slab, iako je O4 na 50%. | Nijedan ishod nije označen kao slab, iako su O3 i O4 na 56% i 50%. |
| | Primer / dokaz | Početnik: savladano O1, O3; sledeće O2 – iako O3 po redosledu zahteva O2. | Početnik: sledeće O4; slabi ishodi: nema. | Početnik: savladano O1, O2; sledeće O3; slabi ishodi: nema. |
| | Domenska zavisnost | **Nema.** Isti postupak svuda; kvalitet plana zavisi od toga koliko je dobar redosled ishoda. | **Nema.** | **Nema.** |
| | Šta mu treba | Tačan redosled ishoda (provera preduslova u fazi 1). | Strožiju granicu za „slab ishod“. | Da plan pretvori u konkretnu preporuku (npr. koji zadatak da učenik ponovi). |
| **Agent za evaluaciju celokupnog kurikuluma** (kod) | Šta zapravo radi | Ne koristi LLM. Nad grafom znanja pokrene sva pravila (npr. „svaki ishod ima zadatak“, „učenik ne usvaja korak bez prethodnog“) i za svaki problem kaže ko je odgovoran. | Isto kao kod istorije. | Isto kao kod istorije. |
| | Dobro | Pokrene sva pravila nad grafom i za svaki problem kaže koji agent je odgovoran. Pronašao je 7 slučajeva nelogičnog učenja (učenik usvojio korak bez prethodnog). | Pronašao je stvaran problem – ishod O5 bez zadatka – i jedan slučaj nelogičnog učenja. | Pronašao je 2 slučaja nelogičnog učenja. |
| | Problemi | Kao i ostale provere, vidi samo strukturu: ne vidi činjenične greške ni izlazak van obuhvata u rešenjima. | Za O5 krivi agenta za zadatke, a pravi uzrok je agent za ishode (ishod se ne može vežbati). | Ne vidi formule i netačno rešenje o rđanju. |
| | Primer / dokaz | Prekršeno pravilo „usvojeno bez prethodnog dela“: 7 puta. | „Ishod O5 nema nijedan zadatak“ → odgovoran: agent za zadatke. | „Usvojeno bez prethodnog dela“: 2 puta. |
| | Domenska zavisnost | **Nema.** Ista pravila svuda. | **Nema.** | **Nema.** |
| | Šta mu treba | Pravila koja proveravaju i sadržaj, ne samo strukturu. | Da prepozna pravi uzrok problema (u kojoj fazi je nastao), a ne samo poslednjeg agenta u lancu. | Isto kao kod istorije. |
| **Agent za evaluaciju kvaliteta (Evaluator Agent)** (kod) | Šta zapravo radi | Ne koristi LLM. Ocena kvaliteta celog kursa = prosek poena učenika na testu. Ništa drugo ne gleda. | Isto kao kod istorije. | Isto kao kod istorije. |
| | Dobro | Daje jednu ocenu kvaliteta (76.6). | Daje ocenu (73.8). | Daje ocenu (75.0). |
| | Problemi | „Ocena kvaliteta“ je zapravo samo prosek učenika na testu – ne gleda kvalitet materijala. Istorija sa netačnim činjenicama dobija najvišu ocenu. | Ocena ne vidi grešku o disanju u lekciji i testu. | Ocena ne vidi formule ni netačno pitanje o rđanju. |
| | Primer / dokaz | „osnova: prosek učenika na testu“ – ocena 76.6 = prosek testa 76.6. | Ocena 73.8 = prosek testa 73.8. | Ocena 75.0 = prosek testa 75.0. |
| | Domenska zavisnost | **Nema.** Uvek je isto: ocena = prosek testa. | **Nema.** | **Nema.** |
| | Šta mu treba | Da ocenjuje stvarni kvalitet materijala (tačnost, uzrast, obuhvat), a ne samo rezultat učenika. | Da uključi i rezultate provera (npr. prekršena pravila). | Isto kao kod istorije. |
| **Agent za optimizaciju (Optimizer Agent)** (kod) | Šta zapravo radi | Ne koristi LLM. Na osnovu provera (prekršena pravila, slabi ishodi) napiše konkretne predloge za doradu lekcija i zadataka. | Isto kao kod istorije. | Isto kao kod istorije. |
| | Dobro | Nije predložio ništa, jer nijedna provera nije našla problem. | Predložio je doradu za ishod O5 koji nema zadatak. | Nije predložio ništa. |
| | Problemi | Predlaže samo na osnovu automatskih provera, a one ne vide činjenične greške – zato nema nijedan predlog, iako materijali imaju greške. | Predlaže da se doda zadatak za O5, a pravi problem je sam ishod (aktivnost umesto merljivog ishoda). | Nema predloga, iako zadaci imaju formule i netačno rešenje. |
| | Primer / dokaz | Predlozi za doradu: nema. | Predlog: „Ishod O5 nema nijedan zadatak“. | Predlozi za doradu: nema. |
| | Domenska zavisnost | **Nema.** Zavisi samo od toga šta su provere našle. | **Nema.** | **Nema.** |
| | Šta mu treba | Ulaz od provere tačnosti sadržaja (koja još ne postoji). | Da predlog uputi agentu koji je stvarno uzrok problema. | Isto kao kod istorije. |
| **Agent za upravljanje povratnom spregom** (kod) | Šta zapravo radi | Ne koristi LLM. Odluči da li treba dorada i na koju fazu da se tok vrati – na osnovu ocene kvaliteta i prekršenih pravila. | Isto kao kod istorije. | Isto kao kod istorije. |
| | Dobro | Ispravno je odlučio da dorada nije potrebna (ocena iznad praga, nema problema u strukturi). | Ispravno je primetio problem (O5) i tražio doradu. (Dorada je bila isključena u podešavanjima, pa nije izvršena.) | Ispravno: dorada nije potrebna. |
| | Problemi | Odluka zavisi od provera koje ne vide sadržaj – zato je „sve u redu“, iako ima činjeničnih grešaka. | Vraća na fazu 2 (materijali), a problem je nastao u fazi 1 (ishod). U obrazloženje ubacuje i informativno pravilo o učenju. | „Sve u redu“, iako zadaci imaju greške. |
| | Primer / dokaz | Odluka: „sve u redu“, dorada: ne. | Odluka: dorada, vrati na fazu „content_creation“ (materijali). | Odluka: „sve u redu“, dorada: ne. |
| | Domenska zavisnost | **Nema.** Ista pravila odlučivanja svuda. | **Nema.** | **Nema.** |
| | Šta mu treba | Proveru sadržaja kao jedan od razloga za doradu. | Da vraća tok na fazu u kojoj je problem nastao (ovde faza 1). | Isto kao kod istorije. |
| **Agent za generisanje zavrsnog izvestaja** (kod) | Šta zapravo radi | Ne koristi LLM. Sve rezultate simulacije složi u završni izveštaj (izvestaj.md). | Isto kao kod istorije. | Isto kao kod istorije. |
| | Dobro | Pravi pregledan izveštaj (izvestaj.md): kurs i učenici, rezultati testa, stanje znanja, odluka o doradi. | Isto: pregledan i potpun izveštaj. | Isto: pregledan i potpun izveštaj. |
| | Problemi | Prenosi samo ono što su drugi agenti izračunali – pa ni u izveštaju nema traga od činjeničnih grešaka. | Isto. | Isto. |
| | Primer / dokaz | Sažetak: „ocena kvaliteta 76.6, prosek na testu 76.6, potrebna dorada: False“. | „ocena kvaliteta 73.8 … potrebna dorada: True“. | „ocena kvaliteta 75.0 … potrebna dorada: False“. |
| | Domenska zavisnost | **Nema.** Isti format svuda. | **Nema.** | **Nema.** |
| | Šta mu treba | Ništa bitno – radi svoj posao. Korisno bi bilo da izveštaj ima i odeljak „Uočeni problemi“. | Isto. | Isto. |
| **Aktivnost: polaganje testa** (aktivnost (kod)) | Šta zapravo radi | Nije agent, nego korak simulacije: svaki učenik radi test u skladu sa onim što zna (svojom memorijom). Model „glumi“ učenika na osnovu njegovog znanja. | Isto kao kod istorije. | Isto kao kod istorije. |
| | Dobro | Odgovori liče na pravog učenika svog nivoa: početnik ponekad kaže „Ne sećam se“ ili pogreši, bolji učenik odgovara potpuno. | Početnik pravi realnu grešku (navodi „koren, plod i cvet“), bolji odgovara tačno. | Početnik odgovara delimično, bolji potpuno; redosled rezultata je ispravan. |
| | Problemi | Rezultati prosečnog i boljeg učenika su ponekad izmešani (prosečna Jelena ima 100, bolja Ana 87.5). | Nema većih problema. | Bolji učenik u jednom odgovoru piše o sebi u trećem licu („Učenica je primetila…“) – vidi se da model „glumi“. |
| | Primer / dokaz | Početnik: „Ne sećam se, mislim da to nismo radili.“; prosečna 100, bolja 87.5. | Početnik: „Na slici su vidljivi koren, plod i cvet.“ | Bolji učenik: „Učenica je primetila najmanje tri znaka…“. |
| | Domenska zavisnost | **Niska.** Odgovori zavise od znanja učenika (memorije), a ne od predmeta. | **Niska.** | **Niska.** |
| | Šta mu treba | Da i opis ličnosti utiče na odgovore (npr. brzoplet učenik češće greši). | Ništa posebno. | Da model ostane „u ulozi“ učenika (prvo lice). |

### Zaključci iz fajla poredjenje.md – Faza 4

1. **Test uvek ima 2 pitanja po ishodu** (jedno sa ponuđenim odgovorima, jedno otvoreno) – 8 pitanja u istoriji i hemiji,
   10 u biologiji. Svaki ishod je proveren na testu.

2. **Rezultati izgledaju logično:** u sva tri predmeta važi slabiji < prosečni < bolji, a slabiji učenik ima oko 44%.
   Jedino u istoriji prosečni i bolji učenik imaju isti prosek (87.5).

3. **Prosek je skoro isti u sva tri predmeta (74–77%), i svi ishodi su „ostvareni“.** Razlog je blaga granica (50%):
   i ishod koji nije ni vežban (biologija, O5) računa se kao ostvaren.

4. **„Ocena kvaliteta“ je samo prosek testa** (76.6 = 76.6, 73.8 = 73.8, 75.0 = 75.0). Ne govori ništa o tome
   da li su materijali tačni – istorija, sa najviše činjeničnih grešaka, ima najvišu ocenu.

5. **Graf znanja je našao samo probleme u strukturi:** ishod bez zadatka u biologiji i slučajeve kad učenik usvoji korak
   bez prethodnog (istorija 7, biologija 1, hemija 2). Nijedan upis u graf nije odbijen.

6. **Agent za proveru obuhvata je svuda rekao „0 izlazaka van obuhvata“.** U istoriji je u pravu, ali u hemiji su mu
   promakle formule (CO₂, Fe₂O₃) koje ne ulaze u kurs.

**Zaključak za fazu:**

Faza 4 tehnički radi dobro: test pokriva sve ishode, odgovori učenika liče na pravog učenika svog nivoa, ocenjivanje
je pošteno i obrazloženo, a rezultati imaju logičan redosled (slabiji < prosečni < bolji).

Ali **sistem sebe ocenjuje kao uspešan, a nije**:
- svi ishodi su „ostvareni“ i ocena kvaliteta je 74–77 u sva tri predmeta – iako smo ručno našle mnogo grešaka u materijalima;
- „ocena kvaliteta“ je samo prosek učenika na testu, a ne ocena materijala;
- **test čak učvršćuje greške iz lekcije** – u biologiji „izdahivanje kiseonika“ je tačan odgovor, a u hemiji je tačno
  da rđanje „stvara gasove“. Učenik koji zna bolje dobio bi manje poena.

Agenti koji treba da poboljšaju nastavu (optimizator, povratna sprega, adaptivno prilagođavanje) odlučuju samo na osnovu
automatskih provera, a one vide strukturu, ne sadržaj. Zato skoro nikad ne predlažu doradu, a kad predlože (biologija),
vraćaju tok na pogrešnu fazu: problem je nastao u fazi 1 (ishod), a dorada se traži u fazi 2 (zadaci).

Domen ovde utiče uglavnom na **test** (koliko je tačan), dok ostali agenti rade isto u svakom predmetu.

**Šta fazi 4 najviše treba:** proveru tačnosti pitanja i „tačnih odgovora“, ocenu kvaliteta koja gleda materijale
(a ne samo rezultat testa), strožiju granicu za ostvaren ishod, i da dorada ide na fazu u kojoj je problem stvarno nastao.


