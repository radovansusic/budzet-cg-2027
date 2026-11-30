"""Posebni dio Predloga (PDF str. 18-473) -> jedan red po listu ekonomske klasifikacije.
Ulaz: tekst metoda B (pdfplumber) sa markerima <<<PAGE n>>>.
Izlaz: podaci/final/posebni_dio_stavke.csv + podaci/interim/posebni_dio_hijerarhija.csv
Svaki red nosi broj stranice PDF-a."""
import re, csv, sys
src, out_rows, out_h = sys.argv[1], sys.argv[2], sys.argv[3]
NUM = r'(-?\d{1,3}(?:\.\d{3})*,\d{2})'
def n(s): return round(float(s.replace('.','').replace(',','.')),2)
L=[]; pg=0
for raw in open(src,encoding='utf-8'):
    s=raw.strip()
    m=re.match(r'^<<<PAGE (\d+)>>>$',s)
    if m: pg=int(m.group(1)); continue
    if not s or s.startswith('Posebni dio budžeta') or s.startswith('OPIS FUNK') or re.match(r'^\d+ / \d+$',s): continue
    L.append((pg,s))
KW={'GLAVNI PROGRAM':('gp',r'\d{2}'),'PROGRAM':('p',r'\d{2} \d{3}'),'POTPROGRAM':('pp',r'\d{2} \d{3} [K\d]\d{2}'),'AKTIVNOST':('a',r'\d{2} \d{3} [K\d]\d{2} \d{3}')}
def kw(s):
    for k in ['GLAVNI PROGRAM','POTPROGRAM','PROGRAM','AKTIVNOST']:
        if s.startswith(k): return k
LEAF=re.compile(r'^(\d{4})\s+(.+?)(?:\s+([01]\d{3}))?\s+'+NUM+'$')
AGG=re.compile(r'^(\d{2,3})\s+(.+?)\s+'+NUM+'$')
st=dict(pj_kod='',pj='',gp_kod='',gp='',p_kod='',p='',pp_kod='',pp='',a_kod='',a='')
rows=[]; H=[]; agg=[]; unk=[]
i=0
while i<len(L):
    pg,s=L[i]; i+=1
    if s=='POTROŠAČKA JEDINICA':
        p2,t=L[i]; i+=1
        m=re.match(r'^(\d{5})\s+(.+)$',t)
        name=m.group(2)
        while i<len(L) and not re.match(r'^(Ukupni izdaci|GLAVNI|PROGRAM|POTPROGRAM|AKTIVNOST|\d{2,5}\s)',L[i][1]):
            name+=' '+L[i][1]; i+=1
        if m.group(1)!=st['pj_kod']:
            st.update(pj_kod=m.group(1),pj=name.strip(),gp_kod='',gp='',p_kod='',p='',pp_kod='',pp='',a_kod='',a='')
        continue
    m=re.match(r'^Ukupni izdaci\s+'+NUM+'$',s)
    if m: H.append(dict(nivo='PJ',pj_kod=st['pj_kod'],kod=st['pj_kod'],naziv=st['pj'],iznos_eur=n(m.group(1)),pdf_stranica=pg)); continue
    k=kw(s)
    if k:
        lvl,cre=KW[k]; rest=s[len(k):].strip()
        code=None; amt=None
        mc=re.match(r'^('+cre+r')\b\s*(.*)$',rest)
        if mc: code,rest=mc.group(1),mc.group(2)
        ma=re.search(r'\s*'+NUM+'$',rest)
        if ma and re.match(r'^'+NUM+'$',ma.group(0).strip()): amt=n(ma.group(1)); rest=rest[:ma.start()]
        name=rest.strip()
        while i<len(L):
            t=L[i][1]
            if amt is None and re.match(r'^'+NUM+'$',t): amt=n(t); i+=1; continue
            if code is None and re.match(r'^'+cre+'$',t): code=t; i+=1; continue
            if kw(t) or LEAF.match(t) or AGG.match(t) or t=='POTROŠAČKA JEDINICA' or t.startswith('Ukupni izdaci') or re.match(r'^\d{2,4}\s',t): break
            name+=' '+t; i+=1
        name=re.sub(r'\s+',' ',name).strip()
        if lvl=='gp': st.update(gp_kod=code,gp=name,p_kod='',p='',pp_kod='',pp='',a_kod='',a='')
        if lvl=='p': st.update(p_kod=code,p=name,pp_kod='',pp='',a_kod='',a='')
        if lvl=='pp': st.update(pp_kod=code,pp=name,a_kod='',a='')
        if lvl=='a': st.update(a_kod=code,a=name)
        H.append(dict(nivo=lvl.upper(),pj_kod=st['pj_kod'],kod=code,naziv=name,iznos_eur=amt,pdf_stranica=pg)); continue
    m=LEAF.match(s)
    if m:
        rows.append(dict(godina=2027,faza='predlog',pj_kod=st['pj_kod'],potrosacka_jedinica=st['pj'],
          glavni_program_kod=st['gp_kod'],glavni_program=st['gp'],program_kod=st['p_kod'],program=st['p'],
          potprogram_kod=st['pp_kod'],potprogram=st['pp'],aktivnost_kod=st['a_kod'],aktivnost=st['a'],
          kapitalni='da' if 'K' in (st['pp_kod'] or '') else 'ne',
          ekonomska_kod=m.group(1),ekonomska=m.group(2).strip(),funkcija_kod=m.group(3) or '',
          iznos_eur=n(m.group(4)),pdf_stranica=pg,metod='pdfplumber+pdftotext')); continue
    m=AGG.match(s)
    if m: agg.append((st['pj_kod'],st['a_kod'],m.group(1),n(m.group(3)),pg)); continue
    unk.append((pg,s))
with open(out_rows,'w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
with open(out_h,'w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=list(H[0].keys())); w.writeheader(); w.writerows(H)
with open(out_h.replace('hijerarhija','neprepoznato').replace('.csv','.txt'),'w',encoding='utf-8') as f:
    for u in unk: f.write(f'{u[0]}\t{u[1]}\n')
pj=[h for h in H if h['nivo']=='PJ']
print(len(rows),'listova |',len(pj),'zapisa PJ |',len({h["pj_kod"] for h in pj}),'jedinstvenih PJ | neprepoznato',len(unk))
print('zbir listova',round(sum(r['iznos_eur'] for r in rows),2))
print('zbir PJ (jedinstveno)',round(sum({h['pj_kod']:h['iznos_eur'] for h in pj}.values()),2))
print('bez funkcije',sum(1 for r in rows if not r['funkcija_kod']))
