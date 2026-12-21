# Graf znanja u sistemu

Graf znanja je **zajednička memorija svih agenata, opisana ontologijom**. Agenti u njega upisuju ono što su napravili, drugi agenti iz njega čitaju, a pravila nad grafom proveravaju da li je sve u redu.

Delovi grafa:
- **ontologija:** [ontologija.ttl](../prototype/knowledge/ontologija.ttl)
- **pravila za agente** (ko sme šta da upiše): [agenti.ttl](../prototype/knowledge/agenti.ttl)
- **SPARQL pravila** za proveru kvaliteta: [pravila/](../prototype/knowledge/pravila/)
- **SPARQL upiti:** [upiti/](../prototype/knowledge/upiti/)
- **kod:** [knowledge_graph.py](../prototype/engine/knowledge_graph.py) (graf i provere) i [graph_context.py](../prototype/agents/graph_context.py) (čitanje iz grafa)

---

## 1. Šta se nalazi u izlazu

Posle svakog pokretanja u `prototype/output/` nastaju tri fajla:

| Fajl | Šta je | Čime se otvara |
|---|---|---|
| `graf_<vreme>.ttl` | sam graf u RDF formatu | Protégé |
| `graf_<vreme>.html` | interaktivni prikaz grafa | pregledač |
| `graf_<vreme>.md` | crtež grafa (Mermaid) | VS Code ili GitHub |

### Slojevi grafa

U HTML prikazu graf je podeljen na slojeve koji se uključuju i isključuju:

| Sloj | Čvorovi | Primer veze |
|---|---|---|
| **Kurikulum** | Kurs, Kompetencija, Nastavni ishod | kompetencija `imaIshod` ishod; ishod `imaPreduslov` drugi ishod |
| **Plan** | Nastavna jedinica (čas), Tema | ishod je raspoređen na čas |
| **Materijali** | Lekcija, Zadatak | zadatak proverava ishod |
| **Čas** | Deo časa | deo `zahtevaDeo` prethodni deo; deo je `zaIshod` |
| **Obuhvat** | Pojam (šta ulazi i šta ne ulazi u kurs) | lekcija `pokrivaPojam` pojam |
| **Test** | Test, Pitanje | pitanje proverava ishod |

### Učenici u grafu

Graf čuva i znanje simuliranih učenika:
- koje delove časa je svaki učenik usvojio (`usvojioDeo`);
- koje ishode je savladao (`savladaoIshod`);
- procenu znanja po ishodu (`ProcenaZnanja`) iz tri izvora: predznanje, čas i test.

U prikazu se bira učenik i graf se oboji po njegovom znanju:
- **zeleno**: usvojeno;
- **crveno**: propust, tj. deo usvojen bez prethodnog dela;
- **sivo**: nije usvojeno.

### Agenti i faze

U grafu su i agenti i faze, pa se za svaki čvor zna **koji agent ga je napravio** i u kojoj fazi.

---

## 2. Za šta sistem koristi graf znanja

### 2.1 Agenti čitaju iz grafa, a ne iz teksta drugih agenata

Mnogi agenti ne dobijaju rezultat prethodnog agenta kao JSON tekst, nego ga uzimaju iz grafa SPARQL upitima:

| Agent | Šta uzima iz grafa |
|---|---|
| Strukturiranje nastavnog plana | ishode |
| Generator lekcija | plan kursa |
| Generator zadataka | ishode i lekcije |
| Agent nastavnik | lekcije |
| Generator testa | ishode i lekcije |
| Ocenjivanje odgovora | pitanja i odgovore učenika |
| Adaptivno prilagođavanje | stanje znanja i preduslove ishoda |
| Optimizator | ishode |

Tako svi agenti rade nad **istom, proverenom strukturom**. Ako se sistem pokrene bez grafa (`python main.py --no-kg`), agenti rade po starom, preko JSON-a.

### 2.2 Kontrola upisa: ko sme šta da upiše

U [agenti.ttl](../prototype/knowledge/agenti.ttl) za svakog agenta piše:
- **`:kreira`**: koje čvorove sme da pravi;
- **`:dopunjuje`**: koja svojstva sme da doda na tuđe čvorove.

Engine pri svakom upisu proverava:
1. da li agent pravi samo čvorove klasa koje sme;
2. da li koristi samo svojstva koja postoje u ontologiji;
3. da li tuđe čvorove menja samo dozvoljenim svojstvima;
4. da li veze poštuju domen i opseg (`rdfs:domain`, `rdfs:range`).

Agent koji nije naveden u `agenti.ttl` ne sme ništa da upiše u graf.

### 2.3 Provera kvaliteta pomoću SPARQL pravila

U [pravila/](../prototype/knowledge/pravila/) ima 11 pravila. Svako pravilo nalazi određeni problem i kaže **koji agent je odgovoran** za njega.

| Oblast | Pravila |
|---|---|
| Kurikulum | ishod bez kompetencije, ishod bez časa, ishod bez pokazatelja, ciklus preduslova |
| Materijali | čas bez lekcije, ishod bez zadatka, ishod bez pitanja na testu |
| Obuhvat | materijal van obuhvata, obavezan pojam koji nije obrađen |
| Učenici | usvojeno bez prethodnog dela, slabo ostvaren ishod |

### 2.4 Pravila pokreću doradu

Pravila nad grafom puštaju dva agenta:
- **agent za validaciju kurikuluma**, u fazi 1;
- **agent za evaluaciju celokupnog kurikuluma**, u fazi 4.

Svako pravilo je jedne od dve vrste:
- **dorada**: ako je prekršeno, povratna sprega vraća tok na **fazu agenta koji je odgovoran**;
- **informativno**: samo se prijavljuje i ne pokreće doradu.

### 2.5 Struktura znanja i model učenika

Preduslovi među ishodima (`ishodImaPreduslov`) i redosled delova časa (`zahtevaDeo`) nalaze se u grafu. Iz grafa se zato vidi i:
- **struktura znanja**, odnosno prostor znanja: koji ishod zavisi od kog;
- **šta je koji učenik naučio** i šta mu fali.

Za to služe upiti iz [upiti/](../prototype/knowledge/upiti/):

| Upit | Šta vraća |
|---|---|
| `stanje_znanja.rq` | koje ishode učenik zna |
| `spoljna_ivica.rq` | šta učenik može sledeće da uči (svi preduslovi su mu savladani) |
| `svi_preduslovi.rq` | sve preduslove nekog ishoda, i posredne |
| `plan_kursa.rq` | plan kursa po časovima |
| `ishodi_i_pitanja.rq` | koja pitanja na testu proveravaju koji ishod |

Upit se pokreće sa `python kg_query.py knowledge/upiti/<ime>.rq`.

### 2.6 Evaluacija i objašnjivost

Pomoću grafa se meri i napredak sistema. Na primer, pravilo `usvojeno_bez_prethodnog_dela` je pokazalo 7 propusta sa starim modelom učenika, a posle uvođenja prostora znanja ostao je 1.

U HTML prikazu se vidi **gde** je propust i **koji agent** je za njega odgovoran, pa je jasno zašto sistem traži doradu.

---

## 3. Učenik i stanje znanja u grafu

Svi primeri su iz pokretanja biologije (`output/graf_20261214_103425.ttl`, tema „Građa biljke“).

### 3.1 Osnovna ideja

Znanje učenika je u grafu opisano na **tri nivoa**, od najsitnijeg do konačnog:

| Nivo | Pitanje | Kako je zapisano |
|---|---|---|
| 1. Delovi časa | Šta je učenik usvojio na času? | veza `:usvojioDeo` od učenika ka delu časa |
| 2. Procena po ishodu | Koliko učenik zna svaki ishod? | poseban čvor `:ProcenaZnanja` sa vrednošću od 0 do 1 |
| 3. Stanje znanja | Koje ishode je učenik savladao? | veza `:savladaoIshod` od učenika ka ishodu |

**Stanje znanja** je skup ishoda koje je učenik savladao. U grafu je to skup svih ishoda sa kojima je učenik povezan vezom `:savladaoIshod`.

### 3.2 Učenik kao čvor

Svaki simulirani učenik je jedan čvor klase `:Ucenik`. Ovo je Marko, slabiji učenik:

```turtle
:Ucenik_student_1 a :Ucenik ;
    rdfs:label "Marko Petrović" ;    # ime
    :profil "beginner" ;             # nivo učenika (slabiji)
    :nivoZnanja 0.0 ;                # koliko zna pre časa
    :usvojioDeo :Deo_S1 ;            # na času je usvojio samo 1. deo
    :savladaoIshod :Ishod_O2 .       # STANJE ZNANJA = { O2 }
```

Za poređenje, ovo je Jelena, prosečna učenica:

```turtle
:Ucenik_student_2 a :Ucenik ;
    rdfs:label "Jelena Nikolić" ;
    :profil "intermediate" ;
    :usvojioDeo :Deo_S1, :Deo_S2, :Deo_S3, :Deo_S4, :Deo_S5, :Deo_S6, :Deo_S7 ;
    :savladaoIshod :Ishod_O1, :Ishod_O2, :Ishod_O3 .   # STANJE ZNANJA = { O1, O2, O3 }
```

Jelena je usvojila 7 delova časa i savladala sva tri ishoda. Marko je usvojio samo uvodni deo.

### 3.3 Procena znanja: poseban čvor za svaki ishod

Koliko učenik zna neki ishod ne može da bude jedno obično svojstvo učenika, iz dva razloga:
- učenik ima **više ishoda** (O1, O2, O3);
- za svaki ishod postoje **tri procene**, iz tri izvora: predznanje (pre časa), čas (posle časa) i test (posle testa).

Zato je svaka procena **poseban čvor** `:ProcenaZnanja`, koji kaže čija je, za koji ishod, iz kog izvora i koliko iznosi:

```turtle
:Procena_cas_student_1_O1 a :ProcenaZnanja ;
    :zaUcenika :Ucenik_student_1 ;   # čija je procena (Marko)
    :zaIshod   :Ishod_O1 ;           # za koji ishod
    :izvor     "cas" ;               # odakle: "predznanje", "cas" ili "test"
    :vrednost  0.25 .                # koliko zna, od 0 do 1

:Procena_test_student_1_O2 a :ProcenaZnanja ;
    :zaUcenika :Ucenik_student_1 ;
    :zaIshod   :Ishod_O2 ;
    :izvor     "test" ;
    :vrednost  0.5 .
```

Za Marka tako postoji 9 procena (3 ishoda × 3 izvora). Iz njih se vidi kako mu se znanje menjalo: šta je znao pre časa, šta posle časa i šta je pokazao na testu.

### 3.4 Veza sa strukturom znanja

Učenik je povezan sa ishodima i delovima časa, a oni nose **strukturu znanja**, tj. šta od čega zavisi:

```turtle
:Ishod_O2 a :NastavniIshod ;
    rdfs:label "Učenik će moći da objasni funkciju svakog dela ..." ;
    :ishodImaPreduslov :Ishod_O1 ;     # O1 mora da se savlada pre O2
    :nivo "razumevanje" .              # nivo po Blumovoj taksonomiji

:Deo_S1 a :DeoCasa ;
    rdfs:label "Motivacija - zašto proučavamo koren, stablo i list" ;
    :podrzavaIshod :Ishod_O1 ;         # ovaj deo časa uči ishod O1
    :redniBroj 1 .
```

Postoje dve vrste veza za strukturu znanja:
- **`:ishodImaPreduslov`**: preduslovi među ishodima (O1 → O2 → O3). Ovo je **prostor znanja**.
- **`:zahtevaDeo`**: redosled delova časa unutar ishoda (deo 2 zahteva deo 1).

Obe veze su tranzitivne (`owl:TransitiveProperty`). Ako O3 zahteva O2, a O2 zahteva O1, onda O3 posredno zahteva i O1.

### 3.5 Sve zajedno na jednom crtežu

```
                        :savladaoIshod
   Marko  ────────────────────────────────────►  O2
     │                                           │
     │ :usvojioDeo                               │ :ishodImaPreduslov
     ▼                                           ▼
   Deo S1  ───────── :podrzavaIshod ──────────►  O1

   ProcenaZnanja (izvor: test, vrednost: 0.5)
       ├── :zaUcenika ──► Marko
       └── :zaIshod ────► O2
```

Graf se čita ovako:
- Marko je na času usvojio **deo S1**, a deo S1 uči **ishod O1**.
- **O1 je preduslov za O2.**
- Na testu je Marko za O2 dobio **0.5**, pa je zapisano da je **savladao O2**.

### 3.6 Šta se iz grafa vidi: primer propusta

Markovo stanje znanja je {O2}, iako je **O1 preduslov za O2**. To po prostoru znanja nije dozvoljeno, jer ne može da se zna O2 bez O1.

Zašto se to desilo:
1. Na času je Marko usvojio samo uvodni deo, pa nije naučio ni O1 ni O2.
2. Na testu je za O2 dobio 0.5, verovatno **srećnim pogotkom** (BLIM to dozvoljava).
3. Posle testa sistem računa savladane ishode samo iz poena, pa je upisao da je savladao O2.

U grafu se ovo vidi odmah: postoji `:savladaoIshod :Ishod_O2`, a ne postoji `:savladaoIshod :Ishod_O1`. Na platformi zato u grafu preduslova piše „O2 savladan bez O1 (moguće pogađanje)“.

Ovo je poznato ograničenje iz evaluacije 02: **stanje znanja posle testa ne poštuje prostor znanja**. Tokom časa stanje je uvek ispravno, a problem nastaje tek posle testa.

### 3.7 Kako se stanje znanja čita iz grafa

Stanje znanja se dobija SPARQL upitom, npr. [stanje_znanja.rq](../prototype/knowledge/upiti/stanje_znanja.rq):

```
python kg_query.py knowledge/upiti/stanje_znanja.rq
```

Ideja upita je jednostavna: za svakog učenika uzmi sve ishode sa kojima je povezan vezom `:savladaoIshod`.

Upit [spoljna_ivica.rq](../prototype/knowledge/upiti/spoljna_ivica.rq) vraća šta učenik može **sledeće** da uči. To su ishodi koje još nije savladao, a čije je sve preduslove savladao. Za Marka bi to bio O1, jer O1 nema preduslova.

---

## Ukratko

1. **Ontologija** opisuje domen nastave: kurikulum, materijale, čas, test i učenike.
2. **Agenti upisuju** u zajednički RDF graf, ali samo ono što smeju po `agenti.ttl`.
3. **Agenti čitaju** iz grafa SPARQL upitima, umesto da jedni drugima šalju tekst.
4. **SPARQL pravila** proveravaju kvalitet i određuju kojoj fazi se vraća dorada.
5. **Graf čuva znanje učenika**, pa se vidi šta je ko naučio i gde je propust.
