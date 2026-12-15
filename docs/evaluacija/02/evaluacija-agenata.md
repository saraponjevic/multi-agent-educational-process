# Evaluacija agenata po studijama slučaja – evaluacija 02

Datum: 15.12.2026.

Druga evaluacija istog sistema na iste tri studije slučaja (isti ulaz kao u evaluaciji 01), posle izmena:
novi simulirani učenik (prostor znanja + BLIM), evaluatori koji proveravaju i ispravljaju materijale
(napiši → oceni → ispravi), nova ocena kvaliteta i strožija granica za ostvaren ishod.
Uz svakog agenta dodat je red **„Promena u odnosu na 01“**.

## Pokretanja

| Studija slučaja | Ulaz | Evaluacija 01 (run_*.json) | Evaluacija 02 (run_*.json) | Materijali (02) |
|---|---|---|---|---|
| Istorija | config/cases/istorija.yaml | run_20261205_124221 | run_20261213_221326 | output/materijali_20261213_221326 |
| Biologija | config/cases/biologija.yaml | run_20261205_125234 | run_20261214_103425 | output/materijali_20261214_103425 |
| Hemija | config/cases/hemija.yaml | run_20261205_130001 | run_20261214_103634 | output/materijali_20261214_103634 |

Isti uslovi kao u 01: model `openai/gpt-oss-120b`, `random_seed` 42, 4 učenika (1 slabiji, 2 prosečna, 1 bolji), 1 čas,
bez povratne sprege (dorada isključena). Novo: model učenika `KnowledgeSpaceStudent`, uključena ispravka po evaluatoru
(`self_review`) za analizu potreba, ishode i lekciju, granica za ostvaren ishod 70%.
Sva tri pokretanja su kompletna i uporediva (`check_runs.py`). Vizualizacija grafa: `output/graf_<vreme>.html`.

Važno za čitanje: kod **hemije** evaluatori nisu našli nijednu grešku, pa ništa nije ispravljeno – studija slučaja,
ishodi, lekcija, zadaci i test su **isti kao u 01**. Razlika je samo u času i testu (novi učenik) i u ocenama.

## Faza 1 - Dizajn kurikuluma

Gde gledam: kurikulum.md, izvestaj.md (odeljak 0), run_*.json (review)

| Agent | | Istorija | Biologija | Hemija |
|---|---|---|---|---|
| **Agent za analizu obrazovnih potreba** (LLM) | Dobro | Evaluator je u studiji slučaja našao obe činjenične greške i agent ih je ispravio: Lepenski Vir je sada „iz kasnog mezolita“, a neolitski nalazi su premešteni na drugo nalazište (Vinča). | Evaluator je našao nerealan podatak (koren od 30 cm kod drveta od 5 m) i agent ga je ispravio. | Poštuje zadata polja; studija slučaja je i dalje realna i bliska učenicima (drvo u kaminu). |
| | Problemi | Potrebe su i dalje samo prepisan obuhvat. | Učenici i dalje „mere“ koren u dvorištu, što nije izvodljivo (koren se ne vidi). | Evaluator nije našao ništa, pa su ostale greške iz 01: formula CO2 (formule ne ulaze), rđanje „oslobađa gas i toplotu“, jezičke greške. |
| | Primer / dokaz | Pre: „Lepenski Vir, koje datira iz kasnog paleolita … na istom mestu temelji kuća“. Posle: „iz kasnog mezolita … na drugom mestu – lokalitetu Vinča“. | Pre: „dužinu korena (30 cm)“. Posle: „dubinu glavnog korena (1,5 m)“. | „ostaje pepeo i otpušteni gasovi (CO2, vodena para)“, „oslobađanje toplote i male količine gasa“, „Ucioci“ – isto kao u 01. |
| | Domenska zavisnost | **Srednja.** Ispravka je uspela jer je greška bila očigledna. | **Srednja.** | **Srednja.** Evaluator ne vidi greške koje se tiču obuhvata (formula) i sitnije činjenice. |
| | Šta mu treba | Izvod iz udžbenika, da evaluator pouzdano proveri činjenice. | Proveru izvodljivosti primera (šta učenik stvarno može da uradi). | Strožu proveru obuhvata (formule) i tačnosti. |
| | Promena u odnosu na 01 | **Bolje** – glavna greška ispravljena na izvoru. | **Bolje** – nerealan podatak ispravljen. | **Nema promene.** |
| **Agent za analizu predznanja** (LLM) | Dobro | Predznanje se oslanja na ranije školovanje i čitanje slika i mapa. | Preduslovi su realni za 5. razred. | Najbolji od tri predmeta: preduslovi su tačno ono što učenik 5. razreda zna. |
| | Problemi | Deo predznanja je i dalje gradivo časa; pominje civilizacije. | Bolji učenik i dalje unapred zna gradivo časa. | Mali problem: promene boje i mirisa su delom gradivo časa. |
| | Primer / dokaz | „osnovno poznavanje pojmova lov, sakupljanje“ – isto kao u 01. | „razume kako stablo prenosi vodu i kako list proizvodi hranu“ – isto kao u 01. | Isto kao u 01. |
| | Domenska zavisnost | **Srednja do visoka.** | **Visoka.** | **Niska.** |
| | Šta mu treba | Proveru da ne navodi gradivo časa kao predznanje. | Program prethodnih razreda kao izvor. | Uglavnom radi dobro. |
| | Promena u odnosu na 01 | **Nema promene** (isti izlaz). Uticaj je manji: novi učenik predznanje dobija po ishodima, a ne iz ovog teksta. | **Nema promene.** | **Nema promene.** |
| **Agent generator ucenika** (LLM) | Dobro | 4 učenika, tačan odnos nivoa, raznoliki opisi. | Isto. | Isto. |
| | Problemi | Prosečni učenici imaju isto predznanje; opis ličnosti ne utiče na učenje. | Isto. | Isto; učenici bez prezimena. |
| | Primer / dokaz | Isti učenici kao u 01 (Marko, Jelena, Nikola, Ana). | Isti kao u 01. | Isti kao u 01. |
| | Domenska zavisnost | **Niska.** | **Niska.** | **Niska.** |
| | Šta mu treba | Različito predznanje za učenike istog nivoa. | Da opis ličnosti utiče na ponašanje. | Isto. |
| | Promena u odnosu na 01 | **Nema promene.** | **Nema promene.** | **Nema promene.** |
| **Agent za analizu postojecih kurikuluma** (LLM) | Dobro | Jasno označava da radi iz znanja modela, ne izmišlja dokumente. | Isto; dobro navodi šta se uči kasnije. | Isto. |
| | Problemi | Samo potvrđuje zadati obuhvat, bez upozorenja. | Isto. | I dalje tvrdi da se obuhvat „poklapa sa programom za 5. razred“, iako se hemija uči od 7. razreda. |
| | Primer / dokaz | Upozorenja o obuhvatu: prazno. | Upozorenja: prazno. | „Obuhvat se poklapa sa tipičnim programom za 5. razred“. |
| | Domenska zavisnost | **Niska.** | **Niska.** | **Niska.** |
| | Šta mu treba | Pravi izvod iz nastavnog programa (`curriculum_source`). | Isto. | Isto. |
| | Promena u odnosu na 01 | **Nema promene.** | **Nema promene.** | **Nema promene.** |
| **Agent za identifikaciju kompetencija** (LLM) | Dobro | Tri kompetencije, sve potrebe pokrivene. | **Nestala je kompetencija „u grupi diskutuje“** – sada je K3 primena znanja na primeru, što je merljivo. | Sve potrebe pokrivene, jasne kompetencije. |
| | Problemi | Kompetencije su i dalje potrebe drugim rečima; K3 je i dalje pogrešno označena kao međupredmetna. | K2 spaja sve uloge delova biljke u jednu dugu kompetenciju. | Isto kao u 01: skoro iste kao potrebe i ishodi. |
| | Primer / dokaz | K3: „tumači arheološke nalaze (npr. Lepenski Vir)…“ – tip „medjupredmetna“. | K3: „primeni stečeno znanje … kod jabuke u školskom dvorištu“. | Isto kao u 01. |
| | Domenska zavisnost | **Niska.** | **Niska.** | **Niska.** |
| | Šta mu treba | Šire kompetencije (npr. rad sa istorijskim izvorima). | Da ne vezuje kompetencije za konkretan primer. | Zvanične kompetencije iz programa. |
| | Promena u odnosu na 01 | Skoro isto. | **Bolje** (posredno: nova studija slučaja dala je drugačije kompetencije). | **Nema promene.** |
| **Agent za definisanje nastavnih ishoda** (LLM) | Dobro | Evaluator je našao da O4 ne zahteva O1, i agent je to ispravio. Više nema pogrešnog smera (opis paleolita više ne zavisi od poređenja). Nema više naduvane „sinteze“. | 3 jasna, merljiva ishoda (pamćenje → razumevanje → primena). **Nema više nemerljivog ishoda** (grupna diskusija), pa svaki ishod ima zadatak. | Ishodi poštuju obuhvat za 5. razred. |
| | Problemi | Jezički „kvarovi“ u tekstu ishoda. | Ishodi su sada lanac O1 → O2 → O3 (izgubljeno je grananje koren / stablo / list iz 01); O2 spaja sve uloge u jedan ishod. | Evaluator nije našao ništa, pa su ostali problemi iz 01: O3 i O4 kažu skoro isto, O4 je i dalje označen kao „sinteza“. |
| | Primer / dokaz | Pre: O4 preduslovi [O2, O3]; posle: [O1, O2, O3]. „kamenô oruđe“, „izmȇdu“. | O2: „objasni funkciju svakog dela – kako koren …, kako stablo …, i kako list …“. | O3 „verbalno opiše reakcije“ i O4 „formuliše opis reakcije rečima“ – isto kao u 01. |
| | Domenska zavisnost | **Srednja.** | **Srednja.** | **Srednja.** |
| | Šta mu treba | Proveru jezika. | Da zadrži razdvojene ishode kad su delovi gradiva nezavisni. | Strožeg evaluatora (ponavljanje ishoda, Blumov nivo). |
| | Promena u odnosu na 01 | **Bolje** – preduslovi logičniji. | **Bolje** – nema nemerljivog ishoda. | **Nema promene.** |
| **Agent za strukturiranje nastavnog plana** (LLM) | Dobro | Svi ishodi pokriveni, teme idu logičnim redom; nova tema o tipovima oruđa. | Svi ishodi pokriveni. | Isto kao u 01. |
| | Problemi | Teme su i dalje uglavnom obuhvat; nema podele vremena. | Isto. | Isto. |
| | Primer / dokaz | 5 tema za 1 čas. | 5 tema za 1 čas. | 5 tema za 1 čas. |
| | Domenska zavisnost | **Niska** (1 čas – nema šta da raspoređuje). | **Niska.** | **Niska.** |
| | Šta mu treba | Proba sa više časova. | Podela vremena po temama. | Isto. |
| | Promena u odnosu na 01 | Bez bitne promene. Popravljena je greška u redosledu agenata (plan sada uvek dobija ishode sa pokazateljima). | Bez bitne promene. | **Nema promene.** |
| **Agent za definisanje pokazatelja ostvarenosti ishoda** (kod) | Šta zapravo radi | Samo prenosi pokazatelj koji je napisao agent za ishode. | Isto. | Isto. |
| | Dobro | Pokazatelji su konkretni (zasluga agenta za ishode). | Isto. | Isto. |
| | Problemi | Ne proverava ih; prenosi i jezičku grešku. | – | Prenosi pokazatelj za O4 koji meša dve stvari. |
| | Primer / dokaz | O1: „opisuje u rečenju“. | O3: „kreira kratki opis (ili crtež uz napomene)“. | Isto kao u 01. |
| | Domenska zavisnost | **Nema.** | **Nema.** | **Nema.** |
| | Šta mu treba | Da proveri merljivost pokazatelja. | Isto. | Isto. |
| | Promena u odnosu na 01 | **Nema promene.** | **Nema promene.** | **Nema promene.** |
| **Agent za validaciju kurikuluma** (kod) | Šta zapravo radi | Proverava da kurikulumu ništa ne fali (pravila nad grafom). | Isto. | Isto. |
| | Dobro | 0 problema – ništa ne fali. | Isto. | Isto. |
| | Problemi | Ne proverava smisao (to sada radi evaluator kurikuluma). | Isto. | Isto. |
| | Primer / dokaz | Prekršena pravila: 0. | 0. | 0. |
| | Domenska zavisnost | **Nema.** | **Nema.** | **Nema.** |
| | Šta mu treba | Ništa posebno – deo provere smisla sada je preuzeo evaluator kurikuluma. | | |
| | Promena u odnosu na 01 | **Nema promene.** | **Nema promene.** | **Nema promene.** |
| **Evaluator kurikuluma** (LLM) – NOV | Šta zapravo radi | Proverava studiju slučaja (činjenice, realnost, uzrast, obuhvat) i ishode (preduslovi, merljivost, nivo, ponavljanje). Koriste ga analiza potreba i agent za ishode pre predaje (ispravka), a na kraju faze 1 još jednom nezavisno proveri konačnu verziju. | Isto. | Isto. |
| | Dobro | Pre predaje: našao 2 činjenične greške u studiji slučaja i 1 grešku u preduslovima – sve su ispravljene. Na kraju: „nema problema“. | Pre predaje: našao nerealan podatak u studiji slučaja – ispravljen. | – |
| | Problemi | – | Nije primetio da merenje korena u dvorištu nije izvodljivo. | **Nije našao ništa**, iako studija slučaja ima formulu i netačnost o rđanju, a O3 i O4 se ponavljaju. |
| | Primer / dokaz | „Lepenski Vir se datira iz mezolita…“; „Na Lepenskom Viru nisu otkriveni neolitski nalazi…“; „Dodati O1 u preduslove za O4“. | „Za drvo visine 5 m koren od samo 30 cm je nerealno kratak“. | Primedbe: 0 (studija slučaja), 0 (ishodi). |
| | Domenska zavisnost | **Visoka.** Najbolje hvata krupne činjenične greške (istorija), a propušta greške obuhvata i sitnije netačnosti (hemija). | **Visoka.** | **Visoka.** |
| | Šta mu treba | Izvod iz udžbenika i programa (`textbook_source`). | Proveru izvodljivosti. | Izričitu proveru obuhvata (formule). |
| | Promena u odnosu na 01 | **Nov agent.** | **Nov agent.** | **Nov agent.** |
| **Agent za generisanje dokumentacije kurikuluma** | hello world – nije implementiran | – | – | – |

### Zaključci iz fajla poredjenje.md – Faza 1

1. **Veličina kurikuluma je i dalje skoro ista** (3 kompetencije, 3–4 ishoda) – to određuju uputstva agentima.
2. **Ispravka na izvoru radi kad evaluator nađe grešku.** U istoriji je ispravljena studija slučaja (Lepenski Vir) i
   preduslovi (O4 sada zahteva O1, O2 i O3), u biologiji nerealan podatak o korenu.
3. **Nema više nemerljivog ishoda** (biologija O5 iz 01), pa nema ni prekršenog pravila „ishod bez zadatka“.
4. **Težina ishoda je realnija:** istorija više nema „sintezu“ (razumevanje 2, primena 1, analiza 1).
5. **Hemija je ostala ista** – evaluator kurikuluma nije našao nijednu grešku, pa nije ni bilo ispravke.
6. **Biologija je izgubila grananje:** umesto 5 ishoda (delovi → koren, stablo, list → sve zajedno) sada su 3 ishoda u lancu.

**Zaključak za fazu:**

Faza 1 je bolja nego u 01 tamo gde je evaluator našao grešku: studija slučaja u istoriji i biologiji je ispravljena
pre nego što je stigla do lekcije, preduslovi u istoriji su logičniji, a u biologiji nema više nemerljivog ishoda.
Uspeh ispravke zavisi od toga da li evaluator grešku **vidi**: krupne činjenične greške (pogrešan period) hvata,
a greške obuhvata (formula u hemiji) i sitnije netačnosti (rđanje) propušta – zato je hemija ostala ista kao u 01.
Ostali agenti faze 1 rade isto kao u 01 (potrebe i kompetencije i dalje samo prepričavaju ulaz).
**Šta fazi 1 najviše treba:** pravi izvor (udžbenik, program), da evaluator ne zavisi samo od znanja modela.

## Faza 2 - Kreiranje nastavnih sadrzaja

Gde gledam: lekcije.md, zadaci.md, run_*.json (review, lesson_evaluator)

| Agent | | Istorija | Biologija | Hemija |
|---|---|---|---|---|
| **Agent za generisanje lekcija** (LLM) | Dobro | Lekcija se oslanja na ispravljenu studiju slučaja; evaluator je našao da je Lepenski Vir predstavljen kao paleolitski i lekcija je delimično ispravljena (u uvodu je sada „mezolitsko nalazište“). | **Nema više greške o disanju** („izdiše kiseonik“ iz 01). Lekcija koristi ispravljen podatak o korenu. | Ista lekcija kao u 01: jasna, primerena, sve rečima. |
| | Problemi | Ispravka je **delimična i protivrečna**: uvod kaže da je Lepenski Vir mezolitski, a rešeni primer i rezime i dalje kažu da on dokazuje paleolitski način života. Jezičke greške. | I dalje preteški pojmovi za 5. razred (ksilem, floem, hloroplasti, stome) i netačnost: šećeri se ne „vraćaju kroz floem ka listovima“ (idu iz lista ka ostatku biljke). | Iste greške kao u 01: formula CO₂, „svih pet znakova potvrđuje reakciju“, „miris rđanja“. |
| | Primer / dokaz | Uvod: „poznato mesolitsko nalazište Lepenski Vir“; rezime: „Lepenski Vir pruža konkretan dokaz o paleolitickom načinu života“; „kamenô oruđa“, „ugniježđene vatre“. | „putuju … kroz ksilem, dok se fotosintetski proizvodi (šećeri) vraćaju nazad kroz floem ka listovima i korenu“. | „gasovi (CO₂ i vodena para)“; „da li su svi znakovi prisutni? Da … pa je reakcija potvrđena“. |
| | Domenska zavisnost | **Visoka.** | **Visoka.** | **Srednja.** |
| | Šta mu treba | Ispravku cele lekcije dosledno (ne samo citiranog dela), ili drugi krug ispravke. | Proveru uzrasta (stručni pojmovi). | Evaluatora koji vidi greške obuhvata. |
| | Promena u odnosu na 01 | **Delimično bolje.** | **Bolje** (glavna greška nestala; uzrast i dalje problem). | **Nema promene.** |
| **Evaluator lekcije** (LLM) – NOV | Šta zapravo radi | Proverava lekciju (činjenice, uzrast, obuhvat, logika) sa citatom. Koristi ga agent za lekcije pre predaje (ispravka), a posle još jednom nezavisno proveri konačnu lekciju. | Isto. | Isto. |
| | Dobro | Pre predaje: našao grešku o Lepenskom Viru – lekcija ispravljena. Na konačnoj lekciji ponovo je uočio da Lepenski Vir „ne može dokazivati paleolitski način života“ – tačno. | – | – |
| | Problemi | Jedna pogrešna primedba: tvrdi da je ispravno „prije nove ere“ umesto „pre n.e.“ (u ekavici je „pre“ ispravno). | **Nije našao ništa**, iako lekcija ima preteške pojmove i netačnost o floemu. | **Nije našao ništa**, iako lekcija ima formulu CO₂ i tvrdnju o pet znakova. |
| | Primer / dokaz | 3 primedbe na konačnoj lekciji: 1 tačna (Lepenski Vir), 1 delimično tačna (Vinča nije najraniji neolit, ali nije ni bronzano doba, kako evaluator tvrdi), 1 pogrešna („prije“). | „nema problema“. | „nema problema“. |
| | Domenska zavisnost | **Visoka.** Hvata krupne činjenične greške, propušta uzrast i obuhvat, a ponekad sam pogreši. | **Visoka.** | **Visoka.** |
| | Šta mu treba | Izvod iz udžbenika (`textbook_source`). | Strožu proveru uzrasta. | Izričitu proveru onoga što ne ulazi (formule). |
| | Promena u odnosu na 01 | **Nov agent.** | **Nov agent.** | **Nov agent.** |
| **Agent za izbor instrukcione strategije** | hello world – nije implementiran | – | – | – |
| **Agent za planiranje nastavnih aktivnosti** | hello world – nije implementiran | – | – | – |
| **Agent za generisanje primera** (kod) | Šta zapravo radi | Samo kopira rešeni primer iz lekcije. | Isto. | Isto. |
| | Dobro | Primer je isti kao na času. | Isto. | Isto. |
| | Problemi | Ništa ne dodaje; prenosi grešku iz primera (Lepenski Vir kao paleolit). | Ništa ne dodaje; prenosi ksilem / floem. | Prenosi CO₂. |
| | Primer / dokaz | 1 primer, isti tekst kao u lekciji. | 1 primer. | 1 primer, isti kao u 01. |
| | Domenska zavisnost | **Nema.** | **Nema.** | **Nema.** |
| | Šta mu treba | Da pravi nove primere. | Isto. | Isto. |
| | Promena u odnosu na 01 | **Nema promene.** | **Nema promene.** | **Nema promene.** |
| **Agent za generisanje zadataka** (LLM) | Dobro | 5 zadataka (ranije 4), svaki ishod ima zadatak; dobar zadatak sa tabelom nalazišta (Z5) i zadatak sa greškom (Z4). | 5 zadataka; **svaki ishod ima zadatak** (u 01 O5 nije imao); dobar zadatak sa greškom („dubina korena ne određuje visinu drveta“). | Isti zadaci kao u 01. |
| | Problemi | Zadaci i dalje tretiraju Lepenski Vir kao paleolitsko nalazište – greška iz lekcije se prenela. | Z1 traži „sliku jabuke“, a slike nema. | Iste greške kao u 01: formule (Fe, O₂, Fe₂O₃·nH₂O), rđanje „oslobađa gas“. |
| | Primer / dokaz | Z1: „Paleolit (Lepenski Vir)“; Z5 tabela: „Lepenski Vir – kameni čekić, sekira, ostaci vatre – Paleolit“. | Z3: „koren dubok 1,5 m … ne određuje maksimalnu visinu“. | Z4 rešenje: „hrđa (Fe₂O₃·nH₂O)“, odgovor „gvožđe + kiseonik → hrđa + gasovi“. |
| | Domenska zavisnost | **Visoka.** | **Visoka.** | **Visoka.** |
| | Šta mu treba | Sopstvenog evaluatora (zadaci se ne proveravaju). | Isto. | Isto + proveru obuhvata. |
| | Promena u odnosu na 01 | **Bolje** (više zadataka, dobri tipovi), ali greška iz lekcije i dalje prisutna. | **Bolje** (svi ishodi pokriveni). | **Nema promene.** |
| **Agent za resavanje zadataka** (LLM) | Šta zapravo radi | Sam reši zadatak i uporedi sa autorom. | Isto. | Isto. |
| | Dobro | Prvi put se nije složio sa autorom (Z2) – primetio je da autorov odgovor ne radi sve što zadatak traži. | Rešio sve zadatke. | Rešio sve zadatke. |
| | Problemi | Neslaganje se tiče potpunosti odgovora, ne tačnosti činjenica (Lepenski Vir mu je promakao). | 0 neslaganja. | 0 neslaganja, iako je rešenje o rđanju netačno. |
| | Primer / dokaz | „Autor je dao veoma skraćen odgovor koji ne navodi pojedinačne rečenice za svaki način.“ | Neslaganja: 0. | Neslaganja: 0. |
| | Domenska zavisnost | **Niska.** | **Niska.** | **Niska.** |
| | Šta mu treba | Drugi model ili izvor znanja. | Isto. | Isto. |
| | Promena u odnosu na 01 | **Malo bolje.** | **Nema promene.** | **Nema promene.** |
| **Agent za proveru kvaliteta materijala** (kod) | Šta zapravo radi | Proverava formu materijala, a od sada uključuje i primedbe evaluatora lekcije. | Isto. | Isto. |
| | Dobro | 4 primedbe: 3 od evaluatora lekcije i 1 od rešavača. | 0 primedbi (u 01 je bila 1 – ishod bez zadatka, sada rešeno). | 0 primedbi. |
| | Problemi | Sadržaj vidi samo onoliko koliko ga vidi evaluator. | Ne vidi preteške pojmove. | Ne vidi formule i netačno rešenje. |
| | Primer / dokaz | „Lekcija 1 [cinjenica]: Lepenski Vir je mesolitsko…“; „Zadatak Z2: rešavač se ne slaže sa autorom“. | Primedbe: 0. | Primedbe: 0. |
| | Domenska zavisnost | **Nema.** | **Nema.** | **Nema.** |
| | Šta mu treba | Evaluatora i za zadatke. | Isto. | Isto. |
| | Promena u odnosu na 01 | **Bolje** – sada vidi i sadržaj (preko evaluatora). | **Bolje**. | Isto. |
| **Agent za formatiranje i eksport** (kod) | Šta zapravo radi | Slaže materijale u dokumente. | Isto. | Isto. |
| | Dobro | Pregledni dokumenti. | Isto. | Isto. |
| | Problemi | Prenosi greške bez oznake; primedbe evaluatora ne ulaze u dokument. | Isto. | Isto. |
| | Primer / dokaz | lekcije.md bez napomene o primedbama evaluatora. | – | – |
| | Domenska zavisnost | **Nema.** | **Nema.** | **Nema.** |
| | Šta mu treba | Da u dokument doda primedbe evaluatora. | Isto. | Isto. |
| | Promena u odnosu na 01 | **Nema promene.** | **Nema promene.** | **Nema promene.** |
| **Agent za organizaciju i distribuciju materijala** | hello world – nije implementiran | – | – | – |

### Zaključci iz fajla poredjenje.md – Faza 2

1. **Oblik lekcije je isti** (6 delova, oko 400–460 reči), kao u 01.
2. **Zadataka je sada 5 u istoriji i biologiji** (ranije uvek 4), i svaki ishod ima zadatak – u 01 je biologija imala ishod bez zadatka.
3. **Provera kvaliteta sada vidi sadržaj:** u istoriji 4 primedbe (ranije 0), jer u nju ulaze nalazi evaluatora lekcije.
4. **Rešavač se prvi put nije složio sa autorom** (istorija, Z2), ali oko potpunosti odgovora, ne oko činjenica.
5. **Evaluator lekcije je našao probleme samo u istoriji**; u biologiji i hemiji kaže „nema problema“, iako ih ima.

**Zaključak za fazu:**

Materijali su bolji nego u 01 tamo gde je greška uočena: u biologiji je nestala greška o disanju, a svi ishodi imaju
zadatak; u istoriji je lekcija delimično ispravljena. Ali dva problema ostaju. Prvo, **ispravka je delimična**:
agent ispravi rečenicu koju evaluator citira, a ne celu lekciju, pa istorijska lekcija sama sebi protivreči, a zadaci
i dalje koriste staru grešku. Drugo, **evaluator lekcije propušta** greške uzrasta (ksilem i floem u 5. razredu) i
obuhvata (formule u hemiji), pa tu nema ni ispravke. Zadaci i test nemaju svog evaluatora, pa greške iz lekcije
u njih i dalje mogu da prođu.
**Šta fazi 2 najviše treba:** izvod iz udžbenika za evaluatora, ispravka cele lekcije (ili drugi krug), i evaluator za zadatke.

## Faza 3 - Realizacija nastave

Gde gledam: snimak pokretanja (učionica), graf_<vreme>.html (sloj „čas“ + izbor učenika), izvestaj.md

| Agent | | Istorija | Biologija | Hemija |
|---|---|---|---|---|
| **Agent za pripremu nastavnog scenarija** | hello world – nije implementiran | – | – | – |
| **Agent za upravljanje ucionicom (Classroom Controller)** | hello world – nije implementiran | – | – | – |
| **Agent nastavnik (Teaching Agent)** (LLM) | Dobro | Logičan redosled; rešeni primer razbijen na korake. | 8 delova, logičan redosled. | Isti čas kao u 01 (10 delova). |
| | Problemi | **14 delova** (uputstvo dozvoljava najviše 8), vrlo kratki (16–43 reči). Ponavlja grešku iz lekcije (Lepenski Vir kao paleolit). | Delovi kratki (16–39 reči). | Više delova od dozvoljenog, kratki. |
| | Primer / dokaz | „Korak 1 – opis Lepenskog Vira“ (16 reči), „Korak 3 – zaključak o paleolitnom načinu života“. | S8 (16 reči). | Isto kao u 01. |
| | Domenska zavisnost | **Srednja.** | **Srednja.** | **Srednja.** |
| | Šta mu treba | Da poštuje broj i dužinu delova. | Isto. | Isto. |
| | Promena u odnosu na 01 | Lošije po broju delova (9 → 14), jer je lekcija drugačija. | Isto. | **Nema promene.** |
| **Agent za upravljanje stanjem znanja ucenika** (kod) | Šta zapravo radi | Preuzima stanje znanja od simuliranog učenika (ranije je računao svoje). | Isto. | Isto. |
| | Dobro | Stanje znanja posle časa je **isto** kao stanje po kome učenik odgovara na testu; nema nedoslednosti; nivo znanja = udeo savladanih ishoda. | Isto. | Isto. |
| | Problemi | – | – | – |
| | Primer / dokaz | Ana: {O1, O2, O3}, nivo 0.75; Marko: {}, nivo 0. | Bolja i prosečna Jelena: {O1, O2, O3}; Luka: {O1}. | Marija i Ana: {O1–O4}; Nikola: {O1, O2}. |
| | Domenska zavisnost | **Nema.** | **Nema.** | **Nema.** |
| | Šta mu treba | Ništa posebno. | | |
| | Promena u odnosu na 01 | **Bolje** – u 01 je bolji učenik imao nižu procenu od prosečnog, a „savladano“ je bilo već sa pola. | **Bolje.** | **Bolje.** |
| **Agent za pracenje nastavnih aktivnosti** | hello world – nije implementiran | – | – | – |
| **Agent za proveru tacnosti materijala** | hello world – nije implementiran | – | – | – |
| **Agent za izvestavanje o realizaciji nastave** | hello world – nije implementiran | – | – | – |
| **Aktivnost: ucenici usvajaju deo lekcije** (aktivnost (kod)) | Šta zapravo radi | Posle svakog dela časa svaki učenik ga usvoji ili ne; sada učeniku predaje i strukturu znanja (preduslovi, redosled delova). | Isto. | Isto. |
| | Dobro | Radi kako treba; sve se beleži i vidi na snimku i u vizualizaciji grafa. | Isto. | Isto. |
| | Problemi | – | – | – |
| | Primer / dokaz | 14 delova × 4 učenika. | 8 × 4. | 10 × 4. |
| | Domenska zavisnost | **Nema.** | **Nema.** | **Nema.** |
| | Šta mu treba | Ništa posebno. | Ništa posebno. | Ništa posebno. |
| | Promena u odnosu na 01 | Nema promene u ulozi. | | |
| **Model ucenika (KnowledgeSpaceStudent)** (kod + LLM) – NOV | Šta zapravo radi | Stanje znanja = skup ishoda koje zna, uvek poštuje preduslove. Na času: P(usvoji deo) = verovatnoća učenika × 1 / 0.5 (propušten raniji korak) / 0.1 (ne zna preduslov); deo koji zna od ranije usvaja sigurno. Na testu: BLIM (tačno 90% ako zna ishod, inače srećan pogodak). | Isto. | Isto. |
| | Dobro | **Nijednom nije usvojio deo bez preduslova** (0 od 34; u 01: 3 od 22). Ne „propušta“ ono što zna od ranije. Odgovori na testu tačno prate stanje znanja: Jelena zna sve → 8 od 8 tačno; Marko ne zna ništa → tačno samo 1 pitanje (srećan pogodak). | 0 od 18 bez preduslova (u 01: 4 od 20). Bolja učenica i Jelena znaju sve i imaju 100%. | 1 od 24 bez preduslova (u 01: 3 od 26). Bolja učenica usvojila svih 10 delova. |
| | Problemi | Unutar istog ishoda i dalje se dešava da usvoji kasniji korak bez ranijeg (15 od 34), jer je to pravilo namerno blaže (šansa × 0.5), a lekcija ima mnogo koraka po ishodu. | Početnik je usvojio samo 1 od 8 delova: kad propusti prve delove, blokiran je za sve što sledi (možda prestrogo). | Isto: početnik 1 od 10, stanje {}. |
| | Primer / dokaz | Propušten raniji korak: 15 od 34 (44%; u 01: 13 od 22 = 59%). Pravilo u grafu: 10 informativnih prekršaja. | 2 od 18 (11%; u 01: 10%). | 6 od 24 (25%; u 01: 11 od 26 = 42%). |
| | Domenska zavisnost | **Niska.** Od predmeta zavisi samo koliko se vidi preskakanje koraka (više kad ishod ima mnogo koraka). | **Niska.** | **Niska.** |
| | Šta mu treba | Eventualno strožije pravilo za korake unutar ishoda (step_factor). | Blaži ulazak za početnika (npr. veća šansa za prve, osnovne delove). | Isto. |
| | Promena u odnosu na 01 | **Bitno bolje** – učenje poštuje preduslove, test je objašnjiv (BLIM). | **Bitno bolje.** | **Bitno bolje.** |

### Zaključci iz fajla poredjenje.md – Faza 3

1. **Učenje bez preduslova je praktično nestalo:** 0 od 34, 0 od 18 i 1 od 24 (u 01: 3 od 22, 4 od 20, 3 od 26).
2. **Preskakanje koraka unutar istog ishoda je ređe** u istoriji (59% → 44%) i hemiji (42% → 25%), u biologiji isto (oko 10%).
   Ono nije nula jer je pravilo za korake namerno blaže od pravila za preduslove.
3. **Bolji učenik više ne zaostaje za prosečnim zbog „zaboravljanja“** onoga što zna od ranije.
4. **Razlike među učenicima su veće:** početnik sada usvoji vrlo malo (1 od 8, 1 od 10), jer mu propušteni prvi delovi
   zatvore put do ostalih; bolji učenici usvoje skoro sve.
5. **Stanje znanja iz faze 3 i stanje po kome se odgovara na testu su sada isti** (u 01 su se računali različito).

**Zaključak za fazu:**

Faza 3 je najviše napredovala. Simulirani učenik više ne uči nasumično: zna samo ono za šta zna preduslove,
ne zaboravlja ono što zna od ranije, a na testu odgovara statistički u skladu sa svojim znanjem (BLIM).
Stanje znanja je dosledno u celom sistemu (čas, test, izveštaj, graf). Ostaje da se podesi koliko strogo važe pravila
(početnik se brzo „zaglavi“, a koraci unutar ishoda se i dalje ponekad preskaču) i da nastavnik poštuje uputstvo o broju delova.
I dalje je 5 od 7 agenata ove faze „hello world“.

## Faza 4 - Evaluacija i unapredjenje

Gde gledam: test.md, izvestaj.md, run_*.json

| Agent | | Istorija | Biologija | Hemija |
|---|---|---|---|---|
| **Agent za generisanje testova** (LLM) | Dobro | 8 pitanja, 2 po ishodu; smisleni pogrešni odgovori. | 6 pitanja; **ispravljen „tačan odgovor“ iz 01**: disanje lista je sada „otpuštanje ugljen-dioksida“. | Isti test kao u 01. |
| | Problemi | Pitanja i dalje povezuju Lepenski Vir sa paleolitom (iz lekcije). | Jedno pitanje traži značaj „visine stabla od 5 m“ – veštačko, zbog podataka iz studije slučaja. | I dalje je „tačan odgovor“ da rđanje stvara gasove; formula CO₂ u očekivanom odgovoru. |
| | Primer / dokaz | T8: „Na Lepenskom Viru su pronađeni čekići, sekire i ostaci vatre…“. | T3 opcija B: „Disanje – otpuštanje ugljen-dioksida“. | T7 tačno C: „Gvožđe + kiseonik → crvena hrđa + gasovi“. |
| | Domenska zavisnost | **Visoka.** | **Visoka.** | **Visoka.** |
| | Šta mu treba | Proveru „tačnih odgovora“. | Isto. | Isto. |
| | Promena u odnosu na 01 | Isto po kvalitetu. | **Bolje** (greška iz 01 nestala). | **Nema promene.** |
| **Agent za proveru obuhvata** (LLM) | Šta zapravo radi | Proverava koje pojmove iz obuhvata obrađuju lekcija, zadaci i pitanja. | Isto. | Isto. |
| | Dobro | 0 izlazaka van obuhvata – tačno. | 0 – tačno (fotosinteza bez jednačine je u redu). | – |
| | Problemi | – | Ne vidi preteške pojmove (nisu na spisku „ne ulazi“). | I dalje ne vidi formule koje ne ulaze u kurs. |
| | Primer / dokaz | Van obuhvata: 0. | 0. | 0, iako zadaci sadrže „Fe₂O₃·nH₂O“. |
| | Domenska zavisnost | **Srednja.** | **Srednja.** | **Srednja.** |
| | Šta mu treba | – | – | Strožije uputstvo (i kratko pominjanje isključenog pojma). |
| | Promena u odnosu na 01 | **Nema promene.** | **Nema promene.** | **Nema promene.** |
| **Agent za ocenjivanje odgovora** (LLM) | Dobro | Pošteno, sa obrazloženjem. | Isto. | Isto. |
| | Problemi | – | – | I dalje nagrađuje netačan „tačan odgovor“ o rđanju. |
| | Primer / dokaz | Marko, T2: 0 poena – „Odgovor je netačan…“. | Luka, T4: 0 – „meša funkcije delova“. | Nikola, T6: 0 – „navodi pogrešne reaktante“. |
| | Domenska zavisnost | **Niska.** | **Niska.** | **Niska.** |
| | Šta mu treba | Da prijavi sumnjiv „tačan odgovor“. | Isto. | Isto. |
| | Promena u odnosu na 01 | **Nema promene.** | **Nema promene.** | **Nema promene.** |
| **Agent za analizu gresaka ucenika** | hello world – nije implementiran | – | – | – |
| **Agent za analizu ostvarenosti nastavnih ciljeva** (kod) | Šta zapravo radi | Računa uspeh razreda po ishodu; ostvaren tek od 70% (ranije 50%). Računa i stanje znanja svakog učenika posle testa. | Isto. | Isto. |
| | Dobro | Realnija slika: ostvaren 1 od 4 ishoda (u 01: 4 od 4). | 2 od 3 (u 01: 5 od 5). | 2 od 4 (u 01: 4 od 4). |
| | Problemi | **Stanje posle testa ne poštuje prostor znanja**: računa se samo iz poena, pa srećan pogodak „savlada“ ishod bez preduslova. | Marko posle testa „zna“ O2, a ne zna O1. | Marko „zna“ O2 bez O1; Nikola O4 bez O3. |
| | Primer / dokaz | Nikola: posle časa {O1}, posle testa {O1, O2, O4} – O4 bez O3. | Marko: posle časa {}, posle testa {O2}. | Isto. |
| | Domenska zavisnost | **Nema.** | **Nema.** | **Nema.** |
| | Šta mu treba | Da stanje posle testa izvodi u skladu sa prostorom znanja i BLIM-om (najverovatnije ispravno stanje za date odgovore). | Isto. | Isto. |
| | Promena u odnosu na 01 | **Bolje** (granica), ali nov problem je vidljiv. | Isto. | Isto. |
| **Agent za adaptivno prilagodjavanje nastave** (kod) | Šta zapravo radi | Za svakog učenika predlaže šta da uči sledeće. | Isto. | Isto. |
| | Dobro | Planovi po učeniku. | Isto. | Isto. |
| | Problemi | Nijedan ishod nije označen kao slab, iako su O1, O3 i O4 ispod 70% – koristi staru granicu (50%). Plan se oslanja na nedosledno stanje posle testa. | Isto. | Isto. |
| | Primer / dokaz | Slabi ishodi: nema; ostvaren samo O2. | Marko: „savladano O2“, „sledeće O1“. | Slabi ishodi: nema. |
| | Domenska zavisnost | **Nema.** | **Nema.** | **Nema.** |
| | Šta mu treba | Istu granicu kao agent za ostvarenost (70%). | Isto. | Isto. |
| | Promena u odnosu na 01 | **Nema promene.** | **Nema promene.** | **Nema promene.** |
| **Agent za evaluaciju celokupnog kurikuluma** (kod) | Šta zapravo radi | Pokreće sva pravila nad grafom. | Isto. | Isto. |
| | Dobro | 0 prekršaja pravila za doradu (u 01 biologija: ishod bez zadatka). | 0. | 0. |
| | Problemi | 10 informativnih prekršaja „usvojeno bez prethodnog dela“ (koraci unutar ishoda). | 1. | 1. |
| | Primer / dokaz | „Nikola je usvojio deo ‘Definicija neolita’, a nije ‘Definicija paleolita’“. | – | – |
| | Domenska zavisnost | **Nema.** | **Nema.** | **Nema.** |
| | Šta mu treba | Ništa novo. | | |
| | Promena u odnosu na 01 | Isto. | **Bolje** (nema prekršaja). | Isto. |
| **Agent za evaluaciju kvaliteta (Evaluator Agent)** (kod) | Šta zapravo radi | Ocena = pola rezultat učenika, pola kvalitet materijala (umanjen za probleme koje nađu evaluatori i provera kvaliteta). | Isto. | Isto. |
| | Dobro | Ocena 53 – **sada vidi probleme u materijalima** (materijali 45, učenje 61). U 01: 76.6, iako su materijali imali greške. | Ocena 84.4 (materijali 100, učenje 68.8). | Ocena 84.4. |
| | Problemi | – | Materijali dobijaju 100 jer evaluatori nisu ništa našli, iako problema ima. | **Lažno visoka ocena**: materijali su isti kao u 01 (sa greškama), a dobijaju 100. |
| | Primer / dokaz | Kazneni poeni: 55 (3 primedbe evaluatora + 1 rešavača). | Kazneni poeni: 0. | Kazneni poeni: 0. |
| | Domenska zavisnost | **Nema** (zavisi od evaluatora). | **Nema.** | **Nema.** |
| | Šta mu treba | Pouzdaniji evaluatori (udžbenik). | Isto. | Isto. |
| | Promena u odnosu na 01 | **Bolje.** | Drugačije (više nije samo prosek testa). | Drugačije. |
| **Agent za optimizaciju (Optimizer Agent)** (kod) | Šta zapravo radi | Pravi predloge za doradu. | Isto. | Isto. |
| | Dobro | 7 predloga, među njima i primedbe evaluatora o Lepenskom Viru i Vinči. | Nema predloga. | Nema predloga. |
| | Problemi | Predloge pravi i od pogrešne primedbe („prije nove ere“). | Ne predlaže ništa jer provere nisu ništa našle. | Isto. |
| | Primer / dokaz | „Lekcija 1 [cinjenica]: Lepenski Vir je mesolitsko…“. | Predlozi: 0. | Predlozi: 0. |
| | Domenska zavisnost | **Nema.** | **Nema.** | **Nema.** |
| | Šta mu treba | Ništa novo. | | |
| | Promena u odnosu na 01 | **Bolje** (predlozi sada sadrže greške u sadržaju). | Isto. | Isto. |
| **Agent za upravljanje povratnom spregom** (kod) | Šta zapravo radi | Odlučuje da li treba dorada. | Isto. | Isto. |
| | Dobro | Traži doradu (ocena 53 < 60) – opravdano. | „Sve u redu“. | „Sve u redu“. |
| | Problemi | Dorada nije izvršena (isključena: max_feedback_iterations 0). | – | „Sve u redu“, iako materijali imaju greške iz 01. |
| | Primer / dokaz | „ocena kvaliteta 53.0 < 60“. | – | – |
| | Domenska zavisnost | **Nema.** | **Nema.** | **Nema.** |
| | Šta mu treba | Uključena dorada (1 krug) za probu. | | |
| | Promena u odnosu na 01 | **Drugačije** – sada traži doradu zbog grešaka u materijalima. | Isto. | Isto. |
| **Agent za generisanje zavrsnog izvestaja** (kod) | Šta zapravo radi | Pravi izvestaj.md. | Isto. | Isto. |
| | Dobro | Pregledan; stanje znanja dosledno sa časom i testom. | Isto. | Isto. |
| | Problemi | Nema odeljka sa primedbama evaluatora. | Isto. | Isto. |
| | Primer / dokaz | „ocena kvaliteta 53.0, prosek na testu 61.0, potrebna dorada: True“. | „84.4 … False“. | „84.4 … False“. |
| | Domenska zavisnost | **Nema.** | **Nema.** | **Nema.** |
| | Šta mu treba | Odeljak „Uočeni problemi“. | Isto. | Isto. |
| | Promena u odnosu na 01 | **Nema promene.** | **Nema promene.** | **Nema promene.** |
| **Aktivnost: polaganje testa** (aktivnost (kod)) | Šta zapravo radi | Odluku tačno / netačno donosi BLIM po stanju znanja učenika; model samo napiše tekst odgovora. | Isto. | Isto. |
| | Dobro | Odgovori tačno prate stanje znanja: ko zna ishod, odgovara tačno, ko ne zna – „ne sećam se“ ili pogrešno, uz retke srećne pogotke. | Isto. | Isto. |
| | Problemi | – | – | Model ponekad izađe iz uloge (piše o sebi u trećem licu). |
| | Primer / dokaz | Marko (stanje {}): tačno samo T3 (pogodak). Jelena (sve): 8 od 8. | Marko: tačno samo T3. | „Učenica je primetila najmanje tri znaka…“. |
| | Domenska zavisnost | **Niska.** | **Niska.** | **Niska.** |
| | Šta mu treba | Ništa posebno. | | Da model ostane u ulozi. |
| | Promena u odnosu na 01 | **Bolje** – odluka je objašnjiva (BLIM), a ne „kako je model odglumio“. | **Bolje.** | **Bolje.** |

### Zaključci iz fajla poredjenje.md – Faza 4

1. **Rezultati su niži, ali realniji:** prosek 61 / 68.8 / 68.8 (u 01: 76.6 / 73.8 / 75.0). Početnik sada ima 12–17 poena
   (u 01: oko 44), bolji 87.5–100. Redosled slabiji < prosečni < bolji važi u sva tri predmeta.
2. **Manje „ostvarenih“ ishoda:** 1 od 4, 2 od 3, 2 od 4 (u 01 svi). Granica 70% daje realniju sliku.
3. **Ocena kvaliteta sada reaguje na materijale:** istorija 53 (sistem je video greške), biologija i hemija 84.4
   (evaluatori nisu ništa našli). U hemiji je ocena **lažno visoka**, jer su materijali isti kao u 01, sa greškama.
4. **Nema prekršenih pravila za doradu** ni u jednom predmetu (u 01 biologija: ishod bez zadatka).
5. **Novo uočen problem:** stanje znanja posle testa ne poštuje prostor znanja (srećan pogodak „savlada“ ishod bez preduslova).

**Zaključak za fazu:**

Faza 4 sada daje pošteniju sliku: rezultati testa prate stvarno znanje učenika (BLIM), manje ishoda je „ostvareno“,
a ocena kvaliteta pada kad sistem vidi greške u materijalima (istorija). Ali ocena je pouzdana samo onoliko koliko
su pouzdani evaluatori – u hemiji oni nisu ništa našli, pa sistem i dalje misli da je sve u redu. Test i dalje
„nagrađuje“ netačan odgovor o rđanju, jer pitanja nemaju svog evaluatora.
**Šta fazi 4 najviše treba:** stanje posle testa izvoditi u skladu sa prostorom znanja, istu granicu (70%) u adaptivnom
prilagođavanju, proveru „tačnih odgovora“ na testu i pouzdanije evaluatore (udžbenik).
