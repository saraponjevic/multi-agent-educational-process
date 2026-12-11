# BLIM – Basic Local Independence Model

Beleška o tome šta je BLIM i zašto ga koristimo u sistemu za generisanje odgovora simuliranih učenika


## 1. Šta je BLIM

**BLIM (Basic Local Independence Model)** je osnovni verovatnosni model teorije prostora znanja
(Doignon i Falmagne). Odgovara na pitanje:

> Ako znamo **stanje znanja** učenika (koje ishode zna), sa kojom verovatnoćom će tačno odgovoriti na svako pitanje?

Ideja je jednostavna: učenik ne odgovara uvek „savršeno“ u skladu sa svojim znanjem.
- I kad nešto **zna**, može da pogreši (nepažnja, zabuna) – **slučajna greška**.
- I kad nešto **ne zna**, može da pogodi (npr. kod ponuđenih odgovora) – **srećan pogodak**.

## 2. Parametri modela

Za svako pitanje (stavku) q:

| Parametar | Značenje | Primer |
|---|---|---|
| **β_q** (beta) – slučajna greška (*careless error*) | verovatnoća da učenik pogreši, iako zna | 0.10 |
| **η_q** (eta) – srećan pogodak (*lucky guess*) | verovatnoća da učenik pogodi, iako ne zna | 0.25 kod 4 ponuđena odgovora |

I za ceo razred:

| Parametar | Značenje |
|---|---|
| **π(K)** | verovatnoća da učenik bude u stanju znanja K (koliko je koje stanje često) |

## 3. Kako model računa

Za učenika u stanju znanja K, za svako pitanje q:

- ako je q **u stanju** K (zna ga): P(tačno) = 1 − β_q
- ako q **nije u stanju** K (ne zna ga): P(tačno) = η_q

„Lokalna nezavisnost“ u imenu znači: kad je stanje znanja poznato, odgovori na različita pitanja ne zavise jedan od drugog.
Zato je verovatnoća celog niza odgovora proizvod verovatnoća za svako pitanje.

**Primer** – hemija, učenik u stanju {O1, O2}, β = 0.10, η = 0.25:

| Pitanje | Ishod | Zna ga? | P(tačno) |
|---|---|---|---|
| T1 | O1 | da | 0.90 |
| T3 | O2 | da | 0.90 |
| T5 | O3 | ne | 0.25 |
| T7 | O4 | ne | 0.25 |

## 4. Rezultat: tabela odgovora

Kad se za svakog učenika „baci kockica“ po ovim verovatnoćama, dobija se tabela odgovora
(red = učenik, kolona = pitanje, 1 = tačno, 0 = netačno), kako je profesor opisao:

| Učenik (stanje znanja) | T1 | T2 | T3 | T4 | T5 | T6 | T7 | T8 |
|---|---|---|---|---|---|---|---|---|
| Luka – {O1} | 1 | 1 | 0 | 0 | 1 | 0 | 0 | 0 |
| Marija – {O1, O2} | 1 | 0 | 1 | 1 | 0 | 0 | 0 | 1 |
| Ana – {O1, O2, O3, O4} | 1 | 1 | 1 | 1 | 1 | 1 | 0 | 1 |

(Brojke su ilustracija.) Vidi se i greška (Ana zna O4, a pogrešila je T7) i pogodak (Luka ne zna O3, a pogodio je T5).

## 5. Zašto ga koristimo u sistemu

U prvoj evaluaciji odgovore na testu je davao jezički model koji „glumi“ učenika na osnovu njegove memorije.
To je imalo dva problema:
- ne zna se tačno **zašto** je učenik odgovorio tačno ili netačno – zavisi od toga kako je model odglumio;
- model ponekad odgovori iz **svog** znanja, a ne iz znanja učenika.

BLIM to rešava:
- odluka „tačno / netačno“ je **statistička i objašnjiva**: zavisi samo od stanja znanja i parametara β i η;
- model je **poznat iz literature**, pa ne izmišljamo svoj način;
- dobija se **tabela odgovora** koja se može dalje analizirati (npr. proveriti da li rezultati odgovaraju stanjima znanja).

## 6. Kako se uklapa u sistem

1. **Prostor znanja** određuje moguća stanja znanja (vidi [prostor-znanja.md](prostor-znanja.md)).
2. **Na času** učenik uči samo ishode za koje zna preduslove → na kraju časa ima stanje znanja K (npr. {O1, O2}).
3. **Na testu** BLIM za svako pitanje odluči da li je odgovor tačan (po β i η).
4. **Jezički model** samo napiše tekst odgovora u skladu sa tom odlukom (tačan, delimičan ili pogrešan odgovor).
   Sistem već ima sličan režim: `test_answer_mode: plan` u `config/course.yaml` – kod odluči ponašanje, model ga „glumi“.

Šta se može podesiti:
- **β** – npr. ista za sve pitanja (0.1), ili veća za teža pitanja;
- **η** – zavisi od vrste pitanja: kod 4 ponuđena odgovora prirodno 0.25, kod otvorenih pitanja mnogo manja (npr. 0.05);
- **verovatnoća učenja** (`learning_probability` iz profila učenika) i dalje određuje koliko brzo učenik napreduje na času,
  a BLIM samo kako odgovara na testu.

## 7. Slični modeli (za poglavlje „Srodna istraživanja“)

- **IRT** (*Item Response Theory*, npr. Raschov model) – verovatnoća tačnog odgovora zavisi od **sposobnosti učenika**
  (jedan broj) i **težine pitanja**. Ne koristi strukturu preduslova.
- **BKT** (*Bayesian Knowledge Tracing*) – prati kako se znanje jedne veštine menja tokom vremena
  (parametri: početno znanje, učenje, slučajna greška, pogodak).
- **BLIM** – za razliku od IRT, oslanja se na **stanje znanja i preduslove**, pa se prirodno uklapa uz prostor znanja.

## Literatura (za proveru i citiranje)

- J.-P. Doignon, J.-C. Falmagne, *Knowledge Spaces*, Springer, 1999 – definicija BLIM-a.
- J.-C. Falmagne, J.-P. Doignon, *Learning Spaces*, Springer, 2011.
- J. Heller, F. Wickelmaier, *Minimum discrepancy estimation in probabilistic knowledge structures*,
  Electronic Notes in Discrete Mathematics, 2013 – procena parametara BLIM-a (R paket `pks`).
- A. T. Corbett, J. R. Anderson, *Knowledge tracing: Modeling the acquisition of procedural knowledge*,
  User Modeling and User-Adapted Interaction, 1994 – BKT.
