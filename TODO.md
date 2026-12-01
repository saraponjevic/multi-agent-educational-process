# TODO – Plan daljeg rada

## 1. Istraživanje
- [x] Istražiti postojeće multiagentske arhitekture i framework-e.

## 2. Identifikacija agenata
- [x] Identifikovati agente za sve četiri faze nastavnog procesa.
- [x] Definisati njihove odgovornosti, ulazne i izlazne podatke.
- [x] Odrediti redosled izvršavanja i zavisnosti između agenata.

## 3. Projektovanje arhitekture
- [x] Osmisliti generički engine za registraciju i izvršavanje agenata.
- [x] Definisati orkestratore i komunikaciju između agenata.
- [x] Predvideti mogućnost povezivanja eksternih agenata putem API-ja.
- [x] Nacrtati početni dijagram arhitekture.

## 4. Početna implementacija
- [x] Implementirati osnovni engine.
- [x] Napraviti jednostavne Hello World agente i testirati njihovu komunikaciju.
- [x] Iz svake faze razviti najbitnije agente u pocetnoj implementaciji.

## 5. Sugestije profesora (21.11.2026)
- [x] Sekvencioniranje agenata unutar faze: petlja u LangGraph-u (nastavnik ↔ učenici).
- [x] Polaganje testa kao **aktivnost** (ne novi agent): postojeći učenici + postojeći test → odgovori → ocenjivač.
- [x] Faza 3 kao faza podučavanja: nastavnik isporučuje delove lekcije, učenici ih (ne)usvajaju.
- [x] Učenik kao generički interfejs sa memorijom znanja (`receive`, `take_test`) – implementacija se može zameniti drugom klasom bez izmena ostatka sistema.
- [x] Vizuelna platforma: unos teme, faze, tok agenata, učionica, artefakti, snimci pokretanja.
- [x] Razraditi lekciju iz mašinskog učenja da liči na pravu lekciju: studija slučaja i ograničenja u `course.yaml`, lekcija po delovima (uvod, objašnjenje, rešen primer, kod, česte greške, rezime, provera), zbirka rešenih primera, zadaci sa podacima i rešenjima, nezavisna provera zadataka.

