"""Član 11 i 12 (PDF str. 11-16): ovlašćenja za zaduživanje i garancije."""
import re, csv, sys, subprocess
pdf,out=sys.argv[1],sys.argv[2]
pages={}
for pg in range(11,17):
    pages[pg]=subprocess.run(['pdftotext','-f',str(pg),'-l',str(pg),pdf,'-'],capture_output=True,text=True).stdout
txt=''; idx=[]
for pg,t in pages.items():
    idx.append((len(txt),pg)); txt+=t.replace('\f','')+'\n'
def page_of(pos): return [p for s,p in idx if s<=pos][-1]
flat=re.sub(r'\s+',' ',txt)
# mapiraj pozicije u flat tekstu na stranice
pos_map=[];k=0
for pg,t in pages.items():
    k+=len(re.sub(r'\s+',' ',t.replace('\f',''))+' ')
    pos_map.append((k,pg))
def pg_flat(p):
    for k,pg in pos_map:
        if p<k: return pg
    return pos_map[-1][1]
PN={pg:re.sub(r'\s+',' ',t.replace('\f','')) for pg,t in pages.items()}
def pg_txt(snippet,fallback):
    sn=re.sub(r'\s+',' ',snippet)[:45]
    for pg,t in PN.items():
        if sn in t: return pg
    return fallback
rows=[]
gar_start=flat.find('izdati garancije')
cl12=flat.find('Član 12')
for m in re.finditer(r'(?<![\d\.])(\d{1,2})\.\s+(.*?)u iznosu do\s+([\d\.]+,\d{2})\s*eura',flat):
    start=m.start()
    if start>cl12: break
    vrsta='garancija' if start>gar_start else 'projektni kredit'
    opis=m.group(2).strip().rstrip(',')
    kreditor=''
    mk=re.match(r'^Sa (.+?), za',opis)
    if mk: kreditor=mk.group(1)
    elif 'kreditor utvrditi' in opis or 'kreditora koji će' in opis: kreditor='utvrdiće se tokom godine'
    if vrsta=='garancija':
        mk=re.search(r'između (.+?) i (.+?), za',opis)
        if mk: kreditor=mk.group(2)
    rows.append(dict(vrsta=vrsta,rb=int(m.group(1)),opis=opis,kreditor=kreditor,
        iznos_do_eur=float(m.group(3).replace('.','').replace(',','.')),clan='11',pdf_stranica=pg_txt(m.group(1)+'. '+opis,pg_flat(start))))
for lab,pat,cl in [('EU Instrument za reformu i rast (top-up)',r'Evropska komisija, u iznosu do ([\d\.]+,\d{2})','11'),
                  ('nedostajuća sredstva (ukupno)',r'Nedostajuća sredstva za finansiranje budžeta, u 2027\. godini, iznose ([\d\.]+,\d{2})','12'),
                  ('zaduženje za nedostajuća sredstva',r'zadužiti u iznosu do ([\d\.]+,\d{2}) eura za potrebe obezbjeđenja','12'),
                  ('refinansiranje i fiskalna rezerva 2028-2029',r'zadužiti u iznosu do ([\d\.]+,\d{2}) eura za potrebe refinansiranja','12'),
                  ('ukupni limit projektnih kredita (član 11 st. 3)',r'u iznosu do ([\d\.]+,\d{2}) eura, i to','11'),
                  ('ukupni limit garancija',r'garancije u ukupnom iznosu do ([\d\.]+,\d{2})','11')]:
    m=re.search(pat,flat)
    if m: rows.append(dict(vrsta='ovlašćenje',rb='',opis=lab,kreditor='',iznos_do_eur=float(m.group(1).replace('.','').replace(',','.')),clan=cl,pdf_stranica=pg_flat(m.start())))
    else: print('NIJE NAĐENO',lab)
with open(out,'w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
pk=sum(r['iznos_do_eur'] for r in rows if r['vrsta']=='projektni kredit'); g=sum(r['iznos_do_eur'] for r in rows if r['vrsta']=='garancija')
print(sum(1 for r in rows if r['vrsta']=='projektni kredit'),'kredita, zbir',pk,'|',sum(1 for r in rows if r['vrsta']=='garancija'),'garancija, zbir',g)
for r in rows:
    if r['vrsta']=='ovlašćenje': print(r)
