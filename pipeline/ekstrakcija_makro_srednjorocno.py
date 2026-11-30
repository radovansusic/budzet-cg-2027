"""PDF str. 659: makroekonomske projekcije 2026-2029.
PDF str. 666-680: sumarni pregled svih PJ - ekonomska i funkcionalna klasifikacija, N, N+1, N+2."""
import re, csv, subprocess, sys
pdf=sys.argv[1]
def txt(a,b): return subprocess.run(['pdftotext','-f',str(a),'-l',str(b),'-layout',pdf,'-'],capture_output=True,text=True).stdout
# makro
rows=[]; sekcija='nivo'
for l in txt(659,659).splitlines():
    s=l.strip()
    if s.startswith('(u % BDP-a)'): sekcija='% BDP'; continue
    if s.startswith('(realne stope'): sekcija='realni rast %'; continue
    if s.startswith('(učešće u realnom'): sekcija='doprinos rastu, p.p.'; continue
    if s.startswith('rast u procentima'): sekcija='%'; continue
    m=re.match(r'^(.+?)\s+(-?\d+,\d)\s+(-?\d+,\d)\s+(-?\d+,\d)\s+(-?\d+,\d)$',s)
    if m:
        for k,y in enumerate([2026,2027,2028,2029]):
            rows.append(dict(sekcija=sekcija,indikator=m.group(1).strip(),godina=y,vrijednost=float(m.group(2+k).replace(',','.')),pdf_stranica=659))
csv.DictWriter(open('podaci/final/makro_projekcije_2026_2029.csv','w',newline='',encoding='utf-8'),fieldnames=list(rows[0])).writeheader() if False else None
with open('podaci/final/makro_projekcije_2026_2029.csv','w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print('makro redova',len(rows))
# srednjoročno: ekonomska i funkcionalna, sumarno
NUM=r'(-?\d{1,3}(?:\.\d{3})*,\d{2})'
def n(x): return float(x.replace('.','').replace(',','.'))
out=[]; klas=None
pages=txt(666,680).split('\f')
for pi,p in enumerate(pages):
    pg=666+pi
    if 'POTROŠAČKA JEDINICA' in p and 'Sve potrošačke jedinice' not in p and pi>0: break
    for l in p.splitlines():
        s=l.strip()
        if s.startswith('Po ekonomskoj'): klas='ekonomska'; continue
        if s.startswith('Po funkcionalnoj'): klas='funkcionalna'; continue
        if s.startswith('Po programskoj'): klas='programska'; continue
        m=re.match(r'^(\S+)?\s*(.*?)\s+'+NUM+r'\s+'+NUM+r'\s+'+NUM+'$',s)
        if m and klas in ('ekonomska','funkcionalna'):
            kod=m.group(1) if m.group(1) and re.match(r'^\d+$',m.group(1)) else ''
            naz=(m.group(2) if kod else (m.group(1) or '')+' '+m.group(2)).strip()
            out.append(dict(klasifikacija=klas,kod=kod,naziv=naz,n_2027=n(m.group(3)),n1_2028=n(m.group(4)),n2_2029=n(m.group(5)),pdf_stranica=pg))
with open('podaci/final/srednjorocni_okvir_2027_2029.csv','w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
print('srednjoročno redova',len(out), {k:sum(1 for o in out if o['klasifikacija']==k) for k in ('ekonomska','funkcionalna')})
