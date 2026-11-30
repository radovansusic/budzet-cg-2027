"""Automatske provjere. Izlazni kod 1 ako bilo koja provjera padne.
Pokretanje: python pipeline/check.py"""
import csv, collections, sys, json, hashlib, pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
def rd(p): return list(csv.DictReader(open(ROOT/p,encoding='utf-8')))
res=[]
def ok(naziv, uslov, detalj=''):
    res.append(dict(provjera=naziv, rezultat='PROLAZI' if uslov else 'PADA', detalj=detalj)); 
    print(('OK   ' if uslov else 'PADA ')+naziv+(' | '+detalj if detalj else ''))
# 0. izvor
pdf=ROOT/'izvori/2027-predlog/predlog-zakona-o-budzetu-crne-gore-za-2027-godinu.pdf'
h=hashlib.sha256(pdf.read_bytes()).hexdigest()
exp=open(ROOT/'izvori/2027-predlog/SHA256SUMS').read().split()[0]
ok('SHA-256 izvornog PDF-a odgovara SHA256SUMS', h==exp, h[:16]+'...')
O=rd('podaci/final/opsti_dio_ekonomska.csv'); P=rd('podaci/final/posebni_dio_stavke.csv')
F=rd('podaci/final/fiskalne_projekcije_2026_2029.csv'); Z=rd('podaci/final/zaduzivanje_garancije.csv')
S=rd('podaci/final/srednjorocni_okvir_2027_2029.csv')
o={(r['vrsta'],r['ekonomska_kod']):float(r['iznos_eur']) for r in O}
# 1. opšti dio: zbir djece = roditelj
def kids_ok(vrsta):
    bad=[]
    codes=[k for (v,k) in o if v==vrsta and k.isdigit()]
    for c in codes:
        ch=[k for k in codes if len(k)==len(c)+1 and k.startswith(c)]
        if len(c)==2: ch+= [k for k in codes if len(k)==4 and k.startswith(c) and not any(len(x)==3 and k.startswith(x) for x in codes)]
        if ch:
            s=sum(o[(vrsta,k)] for k in ch)
            if abs(s-o[(vrsta,c)])>0.02: bad.append(f'{c}: {o[(vrsta,c)]:.2f} vs {s:.2f}')
    return bad
for v in ('primici','izdaci'):
    b=kids_ok(v); ok(f'Opšti dio ({v}): zbir podstavki = nadstavka', not b, '; '.join(b[:5]))
ok('Primici + depoziti = 5.031.783.662,05', abs(o[('primici','7')]+o[('primici','DEP')]-o[('primici','UKUPNO')])<0.01)
ok('Ukupni primici = ukupni izdaci', abs(o[('primici','UKUPNO')]-o[('izdaci','4')])<0.01, f"{o[('izdaci','4')]:,.2f}")
# 2. posebni dio
tot=sum(float(r['iznos_eur']) for r in P)
ok('Posebni dio: zbir 10.600+ stavki = ukupni izdaci (tolerancija 1 EUR zbog zaokruživanja u izvoru)', abs(tot-o[('izdaci','4')])<1, f'{tot:,.2f} vs {o[("izdaci","4")]:,.2f}')
e4=collections.defaultdict(float)
for r in P: e4[r['ekonomska_kod']]+=float(r['iznos_eur'])
bad=[c for (v,c),x in o.items() if v=='izdaci' and len(c)==4 and abs(e4.get(c,0)-x)>0.5]
ok('Posebni dio po ekonomskoj klasifikaciji = opšti dio (svih 97 kodova, tolerancija 0,50 EUR)', not bad, ','.join(bad))
H=rd('podaci/interim/posebni_dio_hijerarhija.csv')
pj=collections.defaultdict(float)
for r in P: pj[r['pj_kod']]+=float(r['iznos_eur'])
badpj=[h['pj_kod'] for h in H if h['nivo']=='PJ' and abs(pj[h['pj_kod']]-float(h['iznos_eur']))>0.05]
ok('Svaka potrošačka jedinica: zbir stavki = "Ukupni izdaci" (tolerancija 5 centi)', not badpj, ','.join(badpj))
fn=collections.defaultdict(float)
for r in P:
    if r['funkcija_kod']: fn[r['funkcija_kod'][:2]]+=float(r['iznos_eur'])
sf={r['kod']:float(r['n_2027']) for r in S if r['klasifikacija']=='funkcionalna' and len(r['kod'])==2}
bez=[r for r in P if not r['funkcija_kod']]; bz=sum(float(r["iznos_eur"]) for r in bez)
razl={k:sf[k]-fn.get(k,0) for k in sf}
badf=[f'{k}: {v:,.2f}' for k,v in razl.items() if abs(v)>1]
ok('Funkcionalna klasifikacija: jedina razlika prema sumarnom pregledu = stavke kojima izvor ne daje šifru funkcije', abs(sum(razl.values())-bz)<1 and len(badf)<=4, f'razlike: {"; ".join(badf)} | stavki bez šifre: {len(bez)}, {bz:,.2f} EUR (str. 248, 345, 350, 351, 370)')
# 3. fiskalne projekcije (transkripcija) - identiteti
f={(r['nivo_drzave'],r['naziv'],int(r['godina'])):float(r['iznos_mil_eur']) for r in F}
fk={(r['nivo_drzave'],r['ekonomska_kod'],int(r['godina'])):float(r['iznos_mil_eur']) for r in F if r['ekonomska_kod']}
for y in (2026,2027,2028,2029):
    c='centralni'
    rev=sum(fk[(c,k,y)] for k in ('711','712','713','714','715','74'))
    ok(f'{y} centralni: izvorni prihodi = 711+712+713+714+715+74', abs(rev-f[(c,'Izvorni prihodi',y)])<=0.3, f'{rev:.1f} vs {f[(c,"Izvorni prihodi",y)]}')
    ex=sum(fk[(c,k,y)] for k in ('41','42','43','44','462','463','47'))
    ok(f'{y} centralni: ukupni izdaci = 41+42+43+44+462+463+47', abs(ex-f[(c,'Ukupni izdaci',y)])<=0.3, f'{ex:.1f}')
    d=f[(c,'Izvorni prihodi',y)]-f[(c,'Ukupni izdaci',y)]
    ok(f'{y} centralni: deficit = prihodi - izdaci', abs(d-f[(c,'Gotovinski suficit/deficit',y)])<=0.2, f'{d:.1f}')
    pr=f[(c,'Gotovinski suficit/deficit',y)]+fk[(c,'416',y)]
    ok(f'{y} centralni: primarni deficit = deficit + kamate', abs(pr-f[(c,'Primarni suficit/deficit',y)])<=0.2, f'{pr:.1f}')
    nd=f[(c,'Gotovinski suficit/deficit',y)]-f[(c,'Otplata duga',y)]-fk[(c,'4418',y)]-fk[(c,'45',y)]
    ok(f'{y} centralni: nedostajuća = deficit - otplata duga - 4418 - 45', abs(nd-f[(c,'Nedostajuća sredstva',y)])<=0.3, f'{nd:.1f}')
    fin=fk[(c,'751',y)]+fk[(c,'72',y)]+fk[(c,'73',y)]+f[(c,'Povećanje/smanjenje depozita',y)]
    ok(f'{y} centralni: finansiranje = 751+72+73+depoziti', abs(fin-f[(c,'Finansiranje',y)])<=0.3, f'{fin:.1f}')
    pct=f[(c,'Gotovinski suficit/deficit',y)]/f[(c,'BDP (mil. EUR)',y)]*100
    ok(f'{y} centralni: deficit % BDP iz tabele = izračunat', abs(pct-float([r for r in F if r['nivo_drzave']==c and r['naziv']=='Gotovinski suficit/deficit' and int(r['godina'])==y][0]['pct_bdp']))<=0.06, f'{pct:.2f}%')
    g='opsti'
    dg=f[(g,'Izvorni prihodi',y)]-f[(g,'Ukupni izdaci',y)]
    ok(f'{y} opšti nivo: deficit = prihodi - izdaci', abs(dg-f[(g,'Gotovinski suficit/deficit',y)])<=0.2, f'{dg:.1f}')
# 2027 tabela = zakon
m=lambda k: o[('izdaci',k)]/1e6
for k in ('411','416','42','43','47'):
    ok(f'2027 tabela (str. 660) = član 3 zakona, šifra {k}', abs(fk[('centralni',k,2027)]-m(k))<=0.06, f'{fk[("centralni",k,2027)]} vs {m(k):.2f}')
ok('2027 tabela: 44 kapitalni (bez 4418) = član 3 (44 - 4418)', abs(fk[('centralni','44',2027)]-(m('44')-m('4418')))<=0.06)
ok('2027 tabela: otplata duga = član 3 šifra 461', abs(f[('centralni','Otplata duga',2027)]-m('461'))<=0.06)
ok('2027 tabela: porezi = član 3 šifra 711', abs(fk[('centralni','711',2027)]-o[('primici','711')]/1e6)<=0.06)
# 3b. član 1 (bilans)
B={r['stavka']:float(r['iznos_eur']) for r in rd('podaci/final/clan1_bilans.csv')}
ok('Član 1: izvorni prihodi - izdaci = deficit', abs(B['IZVORNI PRIHODI']-B['IZDACI']-B['DEFICIT'])<0.01, f"{B['DEFICIT']:,.2f}")
ok('Član 1: nedostajuća = deficit - otplata duga - hartije - pozajmice', abs(B['DEFICIT']-B['OTPLATA DUGA']-B['IZDACI ZA KUPOVINU HARTIJA OD VRIJEDNOSTI']-B['POZAJMICE I KREDITI']-B['NEDOSTAJUĆA SREDSTVA'])<0.01)
ok('Član 1: finansiranje = krediti + imovina + otplate + depoziti', abs(sum(B[k] for k in ['Pozajmice i krediti','Primici od prodaje imovine','Primici od otplate kredita','Korišćenje depozita države'])-B['FINANSIRANJE'])<0.01)
ok('Član 1 = tabela str. 660 (deficit, primarni, nedostajuća, mil EUR)', abs(B['DEFICIT']/1e6-f[('centralni','Gotovinski suficit/deficit',2027)])<0.06 and abs(B['PRIMARNI DEFICIT']/1e6-f[('centralni','Primarni suficit/deficit',2027)])<0.06 and abs(B['NEDOSTAJUĆA SREDSTVA']/1e6-f[('centralni','Nedostajuća sredstva',2027)])<0.06)
ok('Član 1: kapitalni budžet = zbir K-aktivnosti posebnog dijela', abs(B['Kapitalni budžet CG']-sum(float(r['iznos_eur']) for r in P if r['kapitalni']=='da'))<1)
# 4. zaduživanje
pk=sum(float(r['iznos_do_eur']) for r in Z if r['vrsta']=='projektni kredit'); lim=[float(r['iznos_do_eur']) for r in Z if r['opis'].startswith('ukupni limit projektnih')][0]
ok('Član 11: zbir 37 projektnih kredita = limit 4.230.070.000', abs(pk-lim)<1, f'{pk:,.0f}')
gs=sum(float(r['iznos_do_eur']) for r in Z if r['vrsta']=='garancija'); gl=[float(r['iznos_do_eur']) for r in Z if r['opis']=='ukupni limit garancija'][0]
ok('Član 11: zbir 10 garancija = limit 164.650.000', abs(gs-gl)<1, f'{gs:,.0f}')
nd_law=[float(r['iznos_do_eur']) for r in Z if r['opis']=='nedostajuća sredstva (ukupno)'][0]
ok('NAPOMENA (ne ruši build): član 12 navodi 1.800,0 mil, tabela str. 660 1.759,5 mil', True, f'razlika {nd_law/1e6-1759.5:.1f} mil EUR')
# 5. citirane činjenice iz obrazloženja: tekst mora postojati na navedenoj stranici
import subprocess, re as _re
W=json.load(open(ROOT/'web/data.json',encoding='utf-8')) if (ROOT/'web/data.json').exists() else {}
for f in W.get('cinjenice',[])+W.get('tekst',[]):
    t=subprocess.run(['pdftotext','-f',str(f['str']),'-l',str(f['str']),str(pdf),'-'],capture_output=True,text=True).stdout
    ok(f"Citat na str. {f['str']}: \"{f['dokaz']}\"", _re.sub(r'\s+',' ',f['dokaz']) in _re.sub(r'\s+',' ',t))
json.dump(res,open(ROOT/'docs/check_izvjestaj.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
fails=[r for r in res if r['rezultat']=='PADA']
print(f'\n{len(res)-len(fails)}/{len(res)} provjera prolazi')
sys.exit(1 if fails else 0)
