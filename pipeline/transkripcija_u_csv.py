"""Tabele-slike sa str. 659-662 -> podaci/final/fiskalne_projekcije_2026_2029.csv.
Ulaz je ručna transkripcija u podaci/interim/fiskalne_projekcije_transkripcija.txt."""
import csv, pathlib
R=pathlib.Path(__file__).resolve().parents[1]
rows=[]
for l in open(R/'podaci/interim/fiskalne_projekcije_transkripcija.txt',encoding='utf-8'):
    if l.startswith('#') or not l.strip(): continue
    p=l.strip().split('|')
    for k,y in enumerate([2026,2027,2028,2029]):
        v=p[3+2*k]; b=p[4+2*k]
        rows.append(dict(nivo_drzave=p[0],ekonomska_kod=p[1],naziv=p[2],godina=y,faza='rebalans 2026' if y==2026 else ('predlog' if y==2027 else 'projekcija'),
            iznos_mil_eur=float(v),pct_bdp=float(b) if b else '',pdf_stranica=int(p[11]),metod='transkripcija slike + provjera identiteta'))
with open(R/'podaci/final/fiskalne_projekcije_2026_2029.csv','w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print(len(rows),'redova')
