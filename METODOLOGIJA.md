# Metodologija

## Izvor
Jedan dokument: Predlog zakona o budžetu Crne Gore za 2027. godinu, 1.805 stranica, preuzet 30.11.2026. sa portala Skupštine Crne Gore. Kontrolni zbir je u `izvori/2027-predlog/SHA256SUMS`, a porijeklo u `izvori/izvori.yaml`.

Struktura dokumenta (stranice PDF-a):
- 2-17: zakon, opšti dio (član 3: primici i izdaci; članovi 9-12: krediti, garancije, finansiranje)
- 18-473: posebni dio, po potrošačkim jedinicama i programskoj, ekonomskoj i funkcionalnoj klasifikaciji
- 475-662: obrazloženje (makro i fiskalni okvir, dug, rizici, kapitalni budžet, prilozi)
- 663-1805: obrazloženje po potrošačkim jedinicama, sa projekcijama N+1 i N+2

## Ekstrakcija
1. Metod A: `pdftotext -layout` (poppler). Koristi se za član 3, članove 11-12, makro tabelu i sumarni pregled.
2. Metod B: `pdfplumber`. Koristi se za posebni dio, jer metod A na širokim redovima odsijeca iznose.
3. Posebni dio je parsiran kao stablo: potrošačka jedinica - glavni program - program - potprogram - aktivnost - ekonomska stavka. Nazivi koji se prelamaju u dva reda spajaju se; iznos koji je u PDF-u u zasebnom redu vezuje se za svoj naslov.
4. Tabele na str. 660-662 su slike bez tekstualnog sloja. Prepisane su ručno sa snimka u 200 dpi; OCR (tesseract) je korišćen samo kao pomoćni sloj jer daje loš rezultat na obojenim redovima. Transkripcija je u `podaci/interim/fiskalne_projekcije_transkripcija.txt`.

## Provjere
Sve u `pipeline/check.py`. Brojka ulazi u `podaci/final/` tek kad prođe zbir sa nadređenim nivoom ili sa drugim mjestom u dokumentu gdje se ista brojka pojavljuje.

## Pojmovi koji se lako miješaju
- Ukupan budžet 5.031,8 mil EUR uključuje otplatu duga (1.204,0 mil). Izdaci u smislu deficita su 3.811,7 mil.
- Centralni nivo (5,4% BDP-a) i opšti nivo države sa opštinama (5,9%). Fiskalno pravilo od 3% odnosi se na opšti nivo.
- Gotovinski deficit (539,4 mil) i primarni deficit (310,7 mil, bez kamata).
- Nedostajuća sredstva: 1.759,5 mil u tabeli projekcija, 1.800,0 mil u članu 12. Član 12 je zaokruženo ovlašćenje.
- Ovlašćenje za zaduživanje (do 4,23 mlrd za projekte) nije trošak u 2027: kapitalni budžet 2027. ima 304,4 mil EUR.
- Kapitalni izdaci po ekonomskoj klasifikaciji (365,8 mil, šifra 44) i kapitalni budžet po programima (304,4 mil, potprogrami sa oznakom K) su različite mjere.

## Ograničenja
- 7 stavki u izvoru nema šifru funkcionalne klasifikacije (str. 248, 345, 350, 351, 370; ukupno 464.436,20 EUR).
- 1.724 stavke imaju iznos 1-2 EUR: tehnički otvorene pozicije.
- Dokument zaokružuje međuzbirove: razlike do nekoliko centi po jedinici, 0,20 EUR ukupno.
- Projekcije za 2026 su rebalans, za 2028-2029 su projekcije Ministarstva finansija iz istog dokumenta, ne nezavisne procjene.
