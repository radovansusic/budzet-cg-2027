# Budžet Crne Gore 2027 - otvoreni podaci i provjerljiva analiza

![Budžet Crne Gore 2027 - Schule](docs/naslovna.png)

Predlog zakona o budžetu Crne Gore za 2027. godinu, od ukupnih brojki do posljednje stavke: zarade, penzije, socijalna davanja, kapitalna ulaganja, finansiranje i fiskalni okvir 2026-2029. Svaka brojka nosi broj stranice zvaničnog PDF-a, a 65 automatskih provjera ruši objavu ako se bilo koji zbir ili navod ne slaže.

- Izvor: PDF od 1.805 stranica sa portala Skupštine Crne Gore, preuzet 30.11.2026. ([link](https://zakoni.skupstina.me/download/364aeb45-f6c1-4586-a399-9a8e244baba8))
- SHA-256: `84ef196f79f90390ef63d5ded7f6b6542efa2929fcbdf75e81207d0817779e1d`
- Interaktivni prikaz: **https://radovansusic.github.io/budzet-cg-2027/** (objavljuje se automatski sa grane `main`)

| Najveće promjene | Namjena: gdje ide novac |
|---|---|
| ![Zarade prije i poslije](docs/poruka.png) | ![Treemap po namjeni](docs/namjena.png) |
| **Tok novca: 5,03 mlrd EUR** | **Finansiranje: doprinosi i porezi** |
| ![Tok novca](docs/tok-novca.png) | ![Vodopad prihoda](docs/finansiranje.png) |
| **Fiskalni okvir 2026-2029** | **Kapitalna ulaganja** |
| ![Deficit, dug, otplate](docs/fiskalni-okvir.png) | ![Kapitalni projekti i okvir zaduženja](docs/ulaganja.png) |

Grafikoni na stranici su interaktivni: klik na oblast u prikazu po namjeni otvara njene grupe, klik na grupu ili na namjenu u toku novca filtrira pretragu svih stavki.

## Ključne brojke

| Pokazatelj | Iznos | Stranica PDF-a |
|---|---:|---:|
| Minimalna neto zarada (osnovno / srednje / visoko obrazovanje) | 1.000 / 1.250 / 1.400 EUR | 525, 545 |
| Prosječna neto zarada | 1.040 → 1.400 EUR (+35%) | 529 |
| Zaposleni obuhvaćeni Euro modelom | više od 280.000 | 526 |
| Doprinos za penziju na teret zaposlenog | 0% | 544 |
| Izdaci za penzije | 996,2 mil EUR (+165,0 mil) | 5, 660 |
| Kapitalni budžet | 304,4 mil EUR | 635 |
| Ovlašćenje za razvojne projekte (37) | 4.230,07 mil EUR | 12-15 |
| Ukupan budžet (primici i depoziti = izdaci) | 5.031.783.662,05 EUR | 3-6 |
| Izvorni prihodi, centralni nivo | 3.272,3 mil EUR | 660 |
| Deficit centralni / opšti nivo | 5,4% / 5,9% BDP-a | 660, 662 |
| Bruto javni dug 2026 → 2029 | 64,2% → 62,5% BDP-a | 541 |
| Otplata glavnice duga 2027 | 1.193,4 mil EUR | 6, 660 |
| Potreba za finansiranjem (tabela / član 12) | 1.759,5 / 1.800,0 mil EUR | 660, 16 |
| Nominalni BDP 2027 (pretpostavka Predloga) | 9.993,7 mil EUR | 659 |

Detaljni nalazi sa obrazloženjem: [docs/NALAZI.md](docs/NALAZI.md).

## Kako provjeriti jednu brojku za 60 sekundi

1. Otvorite `podaci/final/posebni_dio_stavke.csv` i nađite red (npr. filtrirajte `ekonomska_kod = 4193`).
2. Kolona `pdf_stranica` kaže gdje je stavka u PDF-u.
3. Otvorite PDF na toj stranici: link iznad + `#page=N`.

## Podaci

| Fajl | Sadržaj | Redova |
|---|---|---:|
| `podaci/final/opsti_dio_ekonomska.csv` | Član 3: primici i izdaci po ekonomskoj klasifikaciji | 168 |
| `podaci/final/posebni_dio_stavke.csv` | Posebni dio: svaka stavka po potrošačkoj jedinici, programu, aktivnosti, ekonomskoj i funkcionalnoj klasifikaciji | 10.600 |
| `podaci/final/fiskalne_projekcije_2026_2029.csv` | Fiskalne projekcije, centralni, lokalni i opšti nivo, 2026 rebalans - 2029 | 328 |
| `podaci/final/zaduzivanje_garancije.csv` | Članovi 11 i 12: krediti, garancije, ovlašćenja | 53 |
| `podaci/final/makro_projekcije_2026_2029.csv` | Makroekonomske projekcije, osnovni scenario | 152 |
| `podaci/final/srednjorocni_okvir_2027_2029.csv` | Sumarni pregled N, N+1, N+2 po ekonomskoj i funkcionalnoj klasifikaciji | 120 |

Opis kolona: [docs/DATA_CONTRACTS.md](docs/DATA_CONTRACTS.md). Šta nije pronađeno ili nedostaje u izvoru: [docs/NIJE_PRONADJENO.md](docs/NIJE_PRONADJENO.md).

## Ponavljanje cijelog postupka

```bash
pip install -r requirements.txt   # pdfplumber; potreban je i poppler-utils (pdftotext)
make sve                          # ekstrakcija, provjere, web podaci
make provjera                     # samo provjere; izlazni kod 1 ako nešto padne
```

## Provjere

`pipeline/check.py` pokreće 65 provjera, među njima:
- zbir 10.600 stavki posebnog dijela = ukupni izdaci iz člana 3 (razlika 0,20 EUR, zaokruživanje u izvoru);
- svaka od 102 potrošačke jedinice: zbir stavki = "Ukupni izdaci" jedinice;
- svih 97 ekonomskih šifara: posebni dio = opšti dio;
- tabele-slike (str. 660-662): prihodi - izdaci = deficit, deficit + kamate = primarni deficit, finansiranje = nedostajuća sredstva, i poređenje sa tekstom zakona;
- zbir 37 projektnih kredita = limit iz člana 11; zbir 10 garancija = limit;
- svaki navod iz obrazloženja (plate, penzije, porez, dug, kapitalni budžet) pronađen je doslovno na navedenoj stranici.

Rezultat posljednjeg pokretanja: [docs/check_izvjestaj.json](docs/check_izvjestaj.json).

## Metodologija i ograničenja

[METODOLOGIJA.md](METODOLOGIJA.md). Ukratko: tekstualni sloj izvučen je dva puta (pdftotext i pdfplumber); tri tabele koje su u PDF-u slike prepisane su ručno uz OCR kao pomoćni sloj i provjerene identitetima. Ništa nije procijenjeno: kad brojka nije u dokumentu, to je navedeno.

## Istorija verzija

[CHANGELOG.md](CHANGELOG.md). Planirano: v1.1 posle amandmana u Skupštini, v2.0 za usvojeni zakon, zatim mjesečno poređenje sa izvršenjem.

## Licence i citiranje

Kod: MIT ([LICENSE](LICENSE)). Podaci i tekstovi: CC BY 4.0 ([LICENSE-DATA.md](LICENSE-DATA.md)). Citiranje: [CITATION.cff](CITATION.cff).

Greška? Otvorite Issue sa brojem stranice i ispravka ide u CHANGELOG, javno.

---

Napravio [Schule](https://schule.co.me), konsultantska kuća iz Podgorice, osnovano 2015. · office@schule.co.me

Analiza je nezavisna i zasnovana isključivo na zvaničnom dokumentu.

### English summary

Open, verifiable data for Montenegro's 2027 draft state budget (1,805-page PDF). The "Euro model" raises minimum net wages to EUR 1,000-1,400 and the average to EUR 1,400, removes employee pension contributions and indexes pensions four times a year; pension spending rises by EUR 165m. Capital budget EUR 304m. Deficit 5.4% of GDP (central) / 5.9% (general government), declining to 4.0% by 2029; gross public debt 64.2% to 62.5% of GDP. Every figure carries its PDF page; 65 automated checks must pass before publication. Data CC BY 4.0, code MIT.
