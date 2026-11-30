# Opis podataka

Svi fajlovi su CSV, UTF-8, zarez kao separator, decimalna tačka.

## posebni_dio_stavke.csv
| kolona | opis |
|---|---|
| godina, faza | 2027, predlog |
| pj_kod, potrosacka_jedinica | šifra i naziv potrošačke jedinice (5 cifara) |
| glavni_program_kod/_, program_kod/_, potprogram_kod/_, aktivnost_kod/_ | programska klasifikacija; oznaka K u potprogramu = kapitalni budžet |
| kapitalni | da/ne |
| ekonomska_kod, ekonomska | 4-cifrena ekonomska klasifikacija |
| funkcija_kod | funkcionalna klasifikacija (COFOG, 4 cifre); prazno kad je nema u izvoru |
| iznos_eur | iznos u EUR |
| pdf_stranica | stranica PDF-a |
| metod | način ekstrakcije |

## opsti_dio_ekonomska.csv
vrsta (primici/izdaci), ekonomska_kod (UKUPNO, DEP za depozite), naziv, nivo (broj cifara), iznos_eur, pdf_stranica, dokument.

## fiskalne_projekcije_2026_2029.csv
nivo_drzave (centralni/lokalni/opsti), ekonomska_kod, naziv, godina, faza, iznos_mil_eur, pct_bdp, pdf_stranica, metod.

## zaduzivanje_garancije.csv
vrsta (projektni kredit/garancija/ovlašćenje), rb, opis, kreditor, iznos_do_eur (gornja granica), clan, pdf_stranica.

## makro_projekcije_2026_2029.csv
sekcija, indikator, godina, vrijednost, pdf_stranica.

## srednjorocni_okvir_2027_2029.csv
klasifikacija (ekonomska/funkcionalna), kod, naziv, n_2027, n1_2028, n2_2029 (EUR), pdf_stranica.
