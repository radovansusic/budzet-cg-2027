PDF=izvori/2027-predlog/predlog-zakona-o-budzetu-crne-gore-za-2027-godinu.pdf
.PHONY: sve provjera web
sve:
	python pipeline/izvuci_tekst.py $(PDF) 18 473 podaci/interim/posebni_dio_pdfplumber.txt
	python pipeline/ekstrakcija_posebni_dio.py podaci/interim/posebni_dio_pdfplumber.txt podaci/final/posebni_dio_stavke.csv podaci/interim/posebni_dio_hijerarhija.csv
	python pipeline/ekstrakcija_opsti_dio.py $(PDF) podaci/final/opsti_dio_ekonomska.csv
	python pipeline/ekstrakcija_zaduzivanje.py $(PDF) podaci/final/zaduzivanje_garancije.csv
	python pipeline/ekstrakcija_makro_srednjorocno.py $(PDF)
	python pipeline/transkripcija_u_csv.py
	$(MAKE) provjera web
provjera:
	python pipeline/check.py
web:
	python pipeline/build_web.py
