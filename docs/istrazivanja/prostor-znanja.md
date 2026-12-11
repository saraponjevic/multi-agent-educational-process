# Relacija preduslova i prostor znanja

Beleška o tome šta su relacija preduslova i prostor znanja, šta od toga sistem već ima i šta treba dodati
da bi simulirani učenik učio realno (sugestija profesora, posle prve evaluacije na tri studije slučaja).

## 1. Problem koji rešavamo

U prvoj evaluaciji simulirani učenik je učio nasumično: za svaki deo časa „bacao je kockicu“ i nije gledao
da li zna ono što je pre toga potrebno. Zato je mogao da „nauči“ treći korak, a da drugi nije
(u istoriji kod 13 od 22 naučena dela časa). Pravi učenik ne može da razume nešto ako ne zna ono na čemu to počiva.

Rešenje dolazi iz **teorije prostora znanja** (Knowledge Space Theory, Doignon i Falmagne): znanje iz jedne oblasti
ima strukturu – neke stvari se moraju naučiti pre drugih.

## 2. Tri pitanja koja treba razdvojiti

| Pitanje | Šta ga rešava | Stanje u sistemu |
|---|---|---|
| 1. Šta od čega zavisi? | relacija preduslova i prostor znanja (ovaj dokument) | skoro sve postoji |
| 2. Kako učenik uči na času? | pravilo: uči se samo ono za šta su preduslovi savladani | treba dodati |
| 3. Kako učenik odgovara na testu? | BLIM (vidi [blim.md](blim.md)) | treba dodati |

BLIM ne rešava redosled učenja. Redosled rešavaju relacija preduslova i pravilo učenja (pitanja 1 i 2).

## 3. Osnovni pojmovi

**Stavka (item)** – jedna stvar koju učenik zna ili ne zna. U našem sistemu stavke su **nastavni ishodi**
(npr. „Učenik razlikuje fizičku i hemijsku promenu“).

**Relacija preduslova** (u literaturi: *surmise relation*) – za svaki ishod se zna koje ishode mora znati pre njega.
Ako O3 zahteva O2, onda iz toga što učenik zna O3 „zaključujemo“ da zna i O2. Relacija je tranzitivna:
ako O3 zahteva O2, a O2 zahteva O1, onda O3 zahteva i O1.

**Stanje znanja** – skup ishoda koje jedan učenik zna u nekom trenutku, npr. {O1, O2}.

**Prostor znanja** – skup **svih stanja znanja koja imaju smisla**, tj. koja poštuju preduslove. Stanje u kome
učenik zna O3, a ne zna O2, nije u prostoru znanja – takav učenik ne postoji.

**Spoljna ivica** (*outer fringe*) – ishodi koje učenik **sme sledeće da nauči**: one koje još ne zna,
a sve njihove preduslove zna.

**Unutrašnja ivica** (*inner fringe*) – ishodi koje je učenik poslednje naučio (ništa od onoga što zna ne zavisi od njih).

## 4. Primer: prostor znanja zavisi od predmeta

Relaciju preduslova za svaki kurs pravi agent za ishode (polje `prerequisites` uz svaki ishod), pa je ona
**različita u svakom predmetu**. Primer iz prve evaluacije:

**Hemija – lanac** (svaki ishod zahteva prethodni):
```
O1 → O2 → O3 → O4
```
Moguća stanja znanja (prostor znanja ima 5 stanja):
```
{ }  →  {O1}  →  {O1,O2}  →  {O1,O2,O3}  →  {O1,O2,O3,O4}
```
Stanje {O1, O3} nije moguće, jer O3 zahteva O2.

**Biologija – grananje** (posle O1 tri nezavisna ishoda, pa sve zajedno):
```
        → O2 (koren)  →
O1      → O3 (stablo) →     O5 (sve zajedno)
        → O4 (list)   →
```
Moguća stanja: { }, {O1}, pa svaka kombinacija od O2, O3, O4 uz O1 (npr. {O1,O3}, {O1,O2,O4}…),
i na kraju {O1,O2,O3,O4,O5}. Ovde ima mnogo više mogućih stanja, jer uloga korena, stabla i lista
ne zavise jedna od druge.

Zaključak: oblik prostora znanja se automatski prilagođava predmetu, jer nastaje iz preduslova koje je agent
napisao baš za taj kurs.

## 5. Šta sistem već ima

| Deo | Gde je |
|---|---|
| Preduslovi među ishodima, posebno za svaki kurs | agent za ishode – `agents/phase1_curriculum/learning_outcomes.py` (polje `prerequisites`; dozvoljeni su samo raniji ishodi, pa nema kruga) |
| Preduslovi u grafu znanja | veza `:ishodImaPreduslov` (tranzitivna) – `knowledge/ontologija.ttl` |
| Struktura znanja i redosled ishoda | `agents/knowledge_model.py` |
| „Šta je učeniku sledeće“ (spoljna ivica) | upit `knowledge/upiti/spoljna_ivica.rq`, agent za adaptivno prilagođavanje |
| Stanje znanja učenika (procena po ishodu) | klasa `:ProcenaZnanja`, agent za stanje znanja |
| Predznanje koje poštuje preduslove | učenik unapred zna **prve** ishode po redosledu preduslova – `agents/students/base.py` (`set_prior_outcomes`) |
| Verovatnoća učenja po učeniku | `learning_probability` u profilu učenika (generator učenika) |

## 6. Šta je trebalo dodati (urađeno 11.12.2026.)

1. **Pravilo učenja koje poštuje preduslove.** Učenik na času usvaja deo za neki ishod samo ako je taj ishod u njegovoj
   spoljnoj ivici (zna sve preduslove). Tada važi njegova verovatnoća učenja (npr. 0.7); inače ne može da ga usvoji
   (ili samo sa vrlo malom verovatnoćom). Tako stanje znanja učenika **uvek ostaje u prostoru znanja**.
2. **Provera smisla preduslova.** U istoriji su neki preduslovi bili u pogrešnom smeru (poređenje dva perioda pre opisa
   jednog). Preduslove treba proveriti (npr. evaluator ili posebna provera), jer ceo prostor znanja zavisi od njih.
3. **Veći obuhvat.** Sa 4–5 ishoda prostor znanja je premali. Profesor predlaže da se obuhvat malo proširi
   (npr. 2–3 časa, 8–12 ishoda), da bi struktura bila zanimljivija i rezultati realniji.
4. **Odgovori na testu po BLIM-u** – vidi [blim.md](blim.md).

## 7. Šta time dobijamo

- Učenik nikad ne nauči ishod bez njegovih preduslova; pravilo `usvojeno_bez_prethodnog_dela` treba da padne na 0.
- Svaki učenik u svakom trenutku ima jasno stanje znanja koje ima smisla za taj predmet.
- Simulacija se oslanja na poznatu teoriju iz literature, a ne na pravila koja smo sami izmislili.

## 8. Formula: kako učenik uči i odgovara (implementirano)

Implementacija: `prototype/agents/students/knowledge_space_student.py` (klasa `KnowledgeSpaceStudent`),
parametri u `prototype/config/course.yaml` (`student_model`).

### Na času – verovatnoća da učenik usvoji jedan deo časa

```
P(usvoji deo) = p_učenika × f

p_učenika = verovatnoća učenja tog učenika (zavisi od nivoa, uz malo odstupanje):
            slabiji ≈ 0.51, prosečni ≈ 0.64 i 0.77, bolji ≈ 0.88

f = 1     ako zna sve preduslove ishoda i prethodni korak istog ishoda
f = 0.5   ako zna preduslove, ali je propustio prethodni korak istog ishoda      (step_factor – blaže)
f = 0.1   ako ne zna neki preduslov ishoda                                       (prerequisite_factor – strogo)

ako deo već zna od ranije (predznanje)  ->  P = 1 (sigurno ga zna, ne može da ga „propusti“)
```

Dakle, verovatnoća učenja **nije ista za sve** (zavisi od učenika) i **zavisi od onoga što je već usvojio**
(preduslovi, prethodni korak, predznanje).

### Kada je ishod savladan

```
ishod O je savladan  ako  (usvojio je bar polovinu delova časa za O koje je čuo)
                     i    (savladao je sve preduslove ishoda O)
```

Stanje znanja učenika = skup savladanih ishoda. Druga polovina uslova garantuje da je stanje znanja **uvek u prostoru
znanja** (ne može se savladati O3 bez O2). Predznanje ulazi u stanje znanja od početka časa.

### Na testu – BLIM

```
P(tačan odgovor na pitanje o ishodu O) = 1 − β    ako je O u stanju znanja učenika    (β = 0.1, slučajna greška)
                                       = η        ako O nije u stanju znanja             (srećan pogodak)

η = 1 / broj ponuđenih odgovora   (npr. 0.25 kod 4 ponuđena odgovora)
η = 0.05                          kod otvorenih pitanja
```

Detaljnije: [blim.md](blim.md).

### Primer (istorija)

Prosečni učenik, p = 0.64, preduslovi: O3 zahteva O2.
- deo časa za O2, učenik zna sve preduslove → P = 0.64 × 1 = 0.64
- deo za O3, a O2 još nije savladao → P = 0.64 × 0.1 = 0.064
- drugi korak za O2, a prvi korak O2 je propustio → P = 0.64 × 0.5 = 0.32

### Rezultat (istorija, isti materijali kao u prvoj evaluaciji)

| | Stari učenik („kockica“) | Novi učenik (ova formula) |
|---|---|---|
| Usvojeno bez preduslova (između ishoda) | 3 od 22 | 0 od 18 |
| Usvojeno, a propušten raniji korak istog ishoda | 13 od 22 | 4 od 18 |
| Redosled rezultata slabiji < prosečni < bolji | da | da |

## Literatura (za proveru i citiranje)

- J.-P. Doignon, J.-C. Falmagne, *Spaces for the assessment of knowledge*, International Journal of Man-Machine Studies, 1985.
- J.-P. Doignon, J.-C. Falmagne, *Knowledge Spaces*, Springer, 1999.
- J.-C. Falmagne, J.-P. Doignon, *Learning Spaces: Interdisciplinary Applied Mathematics*, Springer, 2011.
