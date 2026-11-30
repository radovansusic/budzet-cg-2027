"""Opšti dio (član 3, PDF str. 3-6): primici i izdaci po ekonomskoj klasifikaciji.
Metod A: pdftotext -layout. Brojevi u formatu 1,234.56 (engleski zarez)."""
import re, csv, sys, subprocess
pdf, out = sys.argv[1], sys.argv[2]
rows=[]
for pg in range(3,7):
    t=subprocess.run(['pdftotext','-f',str(pg),'-l',str(pg),'-layout',pdf,'-'],capture_output=True,text=True).stdout
    vrsta='primici' if pg==3 else 'izdaci'
    lines=t.splitlines(); carry=''
    for i,l in enumerate(lines):
        s=l.strip()
        if s.startswith('Član 4'): break
        m=re.match(r'^(\d{1,4})?\s*(.*?)\s+(\d{1,3}(?:,\d{3})*\.\d{2})$',s)
        if not m:
            if s and not re.match(r'^(Ekonomska|klasifikacija|O P I S|\d+$|Član|Primici po|Izdaci po)',s): carry=s
            continue
        kod,naz,iz=m.group(1) or '',m.group(2).strip(),float(m.group(3).replace(',',''))
        if not naz and carry: naz=carry
        elif carry and kod and not naz: naz=carry
        carry=''
        if not kod:
            kod={'PRIMICI I DEPOZITI DRŽAVE':'UKUPNO','DEPOZITI DRŽAVE':'DEP'}.get(naz,kod)
        rows.append(dict(vrsta=vrsta,ekonomska_kod=kod,naziv=naz,nivo=len(kod) if kod.isdigit() else 0,iznos_eur=iz,pdf_stranica=pg,dokument='Predlog zakona o budžetu CG za 2027, član 3'))
PUNI={'73':'Primici od otplate kredita i sredstva prenesena iz prethodne godine','4195':'Kontribucije za članstvo u domaćim i međunarodnim organizacijama',
 '4242':'Liječenje van sistema javnih zdravstvenih ustanova u Crnoj Gori','43':'Transferi institucijama, pojedincima, nevladinom i javnom sektoru',
 '431':'Transferi institucijama, pojedincima, nevladinom i javnom sektoru','4514':'Pozajmice i krediti vanbudžetskim fondovima i opštinama'}
for r in rows:
    if r['ekonomska_kod'] in PUNI: r['naziv']=PUNI[r['ekonomska_kod']]
with open(out,'w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
for r in rows: print(r['vrsta'],r['ekonomska_kod'],r['naziv'][:55],r['iznos_eur'],r['pdf_stranica'])

# Član 1 (PDF str. 2): bilans budžeta - prihodi, izdaci, deficit, finansiranje
t=subprocess.run(['pdftotext','-f','2','-l','2','-layout',pdf,'-'],capture_output=True,text=True).stdout
b=[]
for l in t.splitlines():
    m=re.match(r'^\s*([A-ZČĆŠŽĐa-zčćšžđ][^\d\-]+?)\s+(-?\d{1,3}(?:,\d{3})*\.\d{2})$',l)
    if m: b.append(dict(stavka=m.group(1).strip(),iznos_eur=float(m.group(2).replace(',','')),pdf_stranica=2,dokument='Predlog zakona o budžetu CG za 2027, član 1'))
with open(out.replace('opsti_dio_ekonomska','clan1_bilans'),'w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=list(b[0].keys())); w.writeheader(); w.writerows(b)
print('član 1:',len(b),'redova')
