# Rezime evaluacije – poređenje tri studije slučaja

Datum: 16.12.2026. · Detaljni podaci: [evaluacija 01](../docs/evaluacija/01/rezime-evaluacije.md), [evaluacija 02](../docs/evaluacija/02/rezime-evaluacije.md)

Sve tri studije slučaja su za 5. razred i po jednu lekciju:
- **istorija** – Praistorija, kameno doba
- **biologija** – Građa biljke
- **hemija** – Hemijske reakcije

Brojevi su iz evaluacije 02.

---

## 1. Ukratko

- **Sistem se na sva tri predmeta ponaša isto.**
- **Greške su iste vrste.**
- **Razlika između slučajeva je u domenu**, odnosno u vrsti znanja koju predmet traži.

---

## 2. Šta je isto u sva tri slučaja

| | Istorija | Biologija | Hemija |
|---|---|---|---|
| Ishodi | 4 | 3 | 4 |
| Zadaci u lekciji | 5 | 5 | 4 |
| Učenje bez preduslova (delovi časa) | 0 od 34 | 0 od 18 | 1 od 24 |
| Prosek na testu: slabiji / prosečni / bolji | 12.5 / 71.9 / 87.5 | 16.7 / 79.2 / 100 | 12.5 / 81.2 / 100 |
| Stanje znanja početnika posle časa | {} | {} | {} |

- **Isti tok i isti oblik kursa:** isti agenti, 3–4 ishoda, lekcija od 401 do 462 reči i 4–5 zadataka. Oblik kursa
  određuju uputstva agentima, pa se kursevi iz različitih predmeta ne razlikuju po izgledu.
- **Simulirani učenici se ponašaju isto:** redosled slabiji < prosečni < bolji važi svuda, u sva tri predmeta
  učenik skoro nikad ne nauči nešto bez preduslova, a početnik se „zaglavi“ ako propusti prve delove časa.
- **Iste vrste grešaka:**
  1. LLM napiše netačnu činjenicu ili sadržaj koji je pretežak za uzrast.
  2. Evaluator (koji je i sam LLM) neke greške ne vidi.
  3. Kada evaluator nađe grešku, agent ispravi rečenicu koju je evaluator naveo, ali ne i ostatak lekcije.
  4. Greška koja nije ispravljena prelazi dalje: iz studije slučaja u lekciju, pa iz lekcije u test.

---

## 3. Šta je različito: domen

| | Istorija | Biologija | Hemija |
|---|---|---|---|
| Vrsta znanja | činjenice, periodi, nalazišta | građa i funkcija delova | pojmovi i procesi |
| Tipična greška | pogrešno datiranje (Lepenski Vir kao paleolitsko nalazište) | pogrešni ili preteški pojmovi (ksilem i floem, smer floema) | netačan opis procesa (rđanje „oslobađa gas“), formule koje ne ulaze u gradivo |
| Da li je evaluator našao grešku | da, delimično ispravljeno | delimično (koren i disanje jesu, ksilem i floem nisu) | ne, ništa nije našao |
| Ocena kvaliteta | 53.0 | 84.4 | 84.4 (lažno visoka) |

- **Istorija** je najosetljivija jer se oslanja na tačne činjenice. Greške su lako uočljive, pa ih evaluator najčešće nađe.
- **Biologija** ima greške u pojmovima i u tome šta je primereno uzrastu. Evaluator hvata krupne greške,
  a propušta pojmove koji su preteški.
- **Hemija** na prvi pogled izgleda najbolje, ali samo zato što evaluator ništa nije našao. Greške su u tome
  kako je proces objašnjen, a ne u imenima i datumima, pa ih je teže primetiti.

---

## 4. Zaključak

Sistem radi isto bez obzira na predmet. Razlike u rezultatima ne dolaze od sistema, nego od domena:
koliko predmet zavisi od tačnih činjenica i koliko je greške lako primetiti.
Zato je **tačnost sadržaja** najslabija tačka u sva tri slučaja. Odatle dolazi i profesorova ideja da se lekcije
proveravaju prema udžbeniku (eBook-u), a ne samo prema znanju LLM-a.
