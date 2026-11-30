# Budžet Crne Gore 2027 - otvoreni podaci i provjerljiva analiza

Predlog zakona o budžetu Crne Gore za 2027. godinu, rastavljen do posljednje stavke. Svaka brojka u ovom repozitorijumu nosi broj stranice zvaničnog PDF-a, a 52 automatske provjere ruše objavu ako se bilo koji zbir ne slaže.

- Izvor: PDF od 1.805 stranica sa portala Skupštine Crne Gore, preuzet 30.11.2026. ([link](https://zakoni.skupstina.me/download/364aeb45-f6c1-4586-a399-9a8e244baba8))
- SHA-256: `84ef196f79f90390ef63d5ded7f6b6542efa2929fcbdf75e81207d0817779e1d`
- Interaktivni prikaz: `web/index.html` (GitHub Pages se objavljuje automatski sa grane `main`)

## Ključne brojke

| Pokazatelj | Iznos | Stranica PDF-a |
|---|---:|---:|
| Ukupan budžet (primici i depoziti = izdaci) | 5.031.783.662,05 EUR | 3-6 |
| Izvorni prihodi, centralni nivo | 3.272,3 mil EUR | 660 |
| Izdaci bez otplate duga, centralni nivo | 3.811,7 mil EUR | 660 |
| Deficit centralnog budžeta | 539,4 mil EUR, 5,4% BDP-a | 660 |
| Deficit opšteg nivoa države (sa opštinama) | 590,2 mil EUR, 5,9% BDP-a | 662 |
| Primarni deficit, centralni nivo | 310,7 mil EUR, 3,1% BDP-a | 660 |
| Otplata glavnice duga | 1.193,4 mil EUR | 6, 660 |
| Nedostajuća sredstva (tabela projekcija) | 1.759,5 mil EUR | 660 |
| Nedostajuća sredstva (član 12 zakona) | 1.800,0 mil EUR | 16 |
| Novo zaduženje u primicima | 1.343,7 mil EUR | 3 |
| Korišćenje depozita | 400,0 mil EUR | 3 |
| Ovlašćenje za projektne kredite (37 projekata) | 4.230,07 mil EUR | 12-15 |
| Ovlašćenje za garancije (10 aranžmana) | 164,65 mil EUR | 15-16 |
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

`pipeline/check.py` pokreće 52 provjere, među njima:
- zbir 10.600 stavki posebnog dijela = ukupni izdaci iz člana 3 (razlika 0,20 EUR, zaokruživanje u izvoru);
- svaka od 102 potrošačke jedinice: zbir stavki = "Ukupni izdaci" jedinice;
- svih 97 ekonomskih šifara: posebni dio = opšti dio;
- tabele-slike (str. 660-662): prihodi - izdaci = deficit, deficit + kamate = primarni deficit, finansiranje = nedostajuća sredstva, i poređenje sa tekstom zakona;
- zbir 37 projektnih kredita = limit iz člana 11; zbir 10 garancija = limit.

Rezultat posljednjeg pokretanja: [docs/check_izvjestaj.json](docs/check_izvjestaj.json).

## Metodologija i ograničenja

[METODOLOGIJA.md](METODOLOGIJA.md). Ukratko: tekstualni sloj izvučen je dva puta (pdftotext i pdfplumber); tri tabele koje su u PDF-u slike prepisane su ručno uz OCR kao pomoćni sloj i provjerene identitetima. Ništa nije procijenjeno: kad brojka nije u dokumentu, to je navedeno.

## Istorija verzija

[CHANGELOG.md](CHANGELOG.md). Planirano: v1.1 posle amandmana u Skupštini, v2.0 za usvojeni zakon, zatim mjesečno poređenje sa izvršenjem.

## Licence i citiranje

Kod: MIT ([LICENSE](LICENSE)). Podaci i tekstovi: CC BY 4.0 ([LICENSE-DATA.md](LICENSE-DATA.md)). Citiranje: [CITATION.cff](CITATION.cff).

Greška? Otvorite Issue sa brojem stranice i ispravka ide u CHANGELOG, javno.

---

Schule je konsultantska kuća sa dvije decenije rada s lokalnim kompanijama. Analiza je nezavisna i zasnovana isključivo na zvaničnom dokumentu.

### English summary

Open, verifiable data for Montenegro's 2027 draft state budget (1,805-page PDF). Every figure carries its PDF page; 52 automated checks (sums, identities, cross-table reconciliation) must pass before publication. Central-government deficit 5.4% of GDP, general-government 5.9% (limit 3%); debt principal due in 2027: EUR 1.19bn; financing need EUR 1.76bn (EUR 1.8bn in Art. 12). Data CC BY 4.0, code MIT.
