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

## 6. Šta treba dodati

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

## Literatura (za proveru i citiranje)

- J.-P. Doignon, J.-C. Falmagne, *Spaces for the assessment of knowledge*, International Journal of Man-Machine Studies, 1985.
- J.-P. Doignon, J.-C. Falmagne, *Knowledge Spaces*, Springer, 1999.
- J.-C. Falmagne, J.-P. Doignon, *Learning Spaces: Interdisciplinary Applied Mathematics*, Springer, 2011.
