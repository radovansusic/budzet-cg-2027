"""Pravi web/data.json (agregati) i web/stavke.json (svih ~10.600 stavki) iz podaci/final."""
import csv, json, collections, pathlib
R=pathlib.Path(__file__).resolve().parents[1]
rd=lambda p: list(csv.DictReader(open(R/p,encoding='utf-8')))
O=rd('podaci/final/opsti_dio_ekonomska.csv'); P=rd('podaci/final/posebni_dio_stavke.csv')
F=rd('podaci/final/fiskalne_projekcije_2026_2029.csv'); Z=rd('podaci/final/zaduzivanje_garancije.csv')
M=rd('podaci/final/makro_projekcije_2026_2029.csv'); C=json.load(open(R/'docs/check_izvjestaj.json',encoding='utf-8'))
o={(r['vrsta'],r['ekonomska_kod']):float(r['iznos_eur'])/1e6 for r in O}
op={(r['vrsta'],r['ekonomska_kod']):int(r['pdf_stranica']) for r in O}
fk=collections.defaultdict(dict); fp={}
for r in F:
    key=(r['nivo_drzave'],r['ekonomska_kod'] or r['naziv'])
    fk[key][int(r['godina'])]=[float(r['iznos_mil_eur']), float(r['pct_bdp']) if r['pct_bdp'] else None]
    fp[key]=int(r['pdf_stranica'])
def ser(n,k): return {str(y):v for y,v in fk[(n,k)].items()}
izvori=[('PDV','primici','7114'),('Akcize','primici','7115'),('Porez na dobit','primici','7112'),('Porez na dohodak','primici','7111'),
 ('Ostali porezi','primici',None),('Doprinosi','primici','712'),('Takse, naknade, ostalo','primici',None),('Donacije','primici','74'),
 ('Prodaja imovine, otplate kredita','primici',None),('Novi krediti','primici','75'),('Depoziti države','primici','DEP')]
def g(k): return o[('primici',k)]
src=[['PDV',g('7114'),3],['Akcize',g('7115'),3],['Porez na dobit',g('7112'),3],['Porez na dohodak',g('7111'),3],
 ['Ostali porezi',g('7116')+g('7118'),3],['Doprinosi',g('712'),3],['Takse, naknade, ostalo',g('713')+g('714')+g('715'),3],
 ['Donacije',g('74'),3],['Imovina i povrat kredita',g('72')+g('73'),3],['Novi krediti',g('75'),3],['Depoziti države',g('DEP'),3]]
e=lambda k: o[('izdaci',k)]
use=[['Penzije',e('423'),5],['Otplata duga',e('46'),6],['Plate u državnom sektoru',e('411')+e('412'),3],['Transferi institucijama',e('43'),5],
 ['Socijalna prava',e('421')+e('422')+e('424')+e('425'),5],['Kapitalni izdaci',e('44'),6],['Kamate',e('416'),3],
 ['Robe i usluge',e('413')+e('414')+e('415')+e('417')+e('419'),3],['Subvencije',e('418'),4],['Rezerve i pozajmice',e('47')+e('45'),6]]
assert abs(sum(x[1] for x in src)-o[('primici','UKUPNO')])<0.01 and abs(sum(x[1] for x in use)-e('4'))<0.01
# promjene 2026->2027 centralni (3-cifreni + 74, 44)
chg=[]
names={r['ekonomska_kod']:r['naziv'] for r in F if r['nivo_drzave']=='centralni'}
for k in ['7114','7115','7111','7112','712','74','411','423','416','418','43','44','421','414','415','47']:
    a=fk[('centralni',k)]; chg.append([names[k],round(a[2027][0]-a[2026][0],1),a[2026][0],a[2027][0]])
# PJ
pj=collections.defaultdict(float); pjn={}; prog=collections.defaultdict(float); pgn={}; pjpage={}
for r in P:
    v=float(r['iznos_eur']); pj[r['pj_kod']]+=v; pjn[r['pj_kod']]=r['potrosacka_jedinica']; pjpage.setdefault(r['pj_kod'],int(r['pdf_stranica']))
    prog[(r['pj_kod'],r['program_kod'])]+=v; pgn[(r['pj_kod'],r['program_kod'])]=r['program']
pjl=[]
for k,v in sorted(pj.items(),key=lambda x:-x[1]):
    pr=[[c,pgn[(k,c)],round(x/1e6,3)] for (kk,c),x in sorted(prog.items(),key=lambda y:-y[1]) if kk==k][:6]
    pjl.append([k,pjn[k],round(v/1e6,3),pjpage[k],pr])
def top(code,n=5):
    s=collections.defaultdict(float)
    for r in P:
        if r['ekonomska_kod']==code: s[pjn[r['pj_kod']]]+=float(r['iznos_eur'])
    return [[k,round(v/1e6,2)] for k,v in sorted(s.items(),key=lambda x:-x[1])[:n]]
lupa=[[c,next(x['naziv'] for x in O if x['ekonomska_kod']==c),round(e(c),2),op[('izdaci',c)],top(c)] for c in ['4193','4144','4147','4315','4141','4142']]
mali=sum(1 for r in P if float(r['iznos_eur'])<=2)
import re
def kratko(t):
    m=re.search(r'[„“"]([^“”"]+)[“”"]',t)
    if m: x=m.group(1)
    else:
        x=re.sub(r'^(Sa .+?, )?(za potrebe |Za potrebe )?(dodatnog )?(finansiranja |Za finansiranje |za finansiranje )','',t)
        x=re.split(r',? za koj[aei] će se kreditor',x)[0]
    x=re.sub(r'^Sa .+?, za potrebe ','',x)
    x=x.strip(' ,.'); return (x[0].upper()+x[1:]) if x else t
def kred(k):
    if 'utvrdi' in k: return 'kreditor će se utvrditi tokom godine'
    ab=re.findall(r'\(([A-Z]{2,6})(?: Fond)?\)',k)
    if 'Svjetsk' in k: ab=['Svjetska banka']+[a for a in ab]
    if 'OPEC' in k: ab=[a for a in ab if a!='OPEC']+['OPEC Fond']
    return ' + '.join(dict.fromkeys(ab)) or k
loans=[[int(r['rb']),kratko(r['opis']),kred(r['kreditor']),float(r['iznos_do_eur'])/1e6,int(r['pdf_stranica'])] for r in Z if r['vrsta']=='projektni kredit']
gar=[[int(r['rb']),r['opis'],r['kreditor'],float(r['iznos_do_eur'])/1e6,int(r['pdf_stranica'])] for r in Z if r['vrsta']=='garancija']
ovl={r['opis']:[float(r['iznos_do_eur'])/1e6,int(r['pdf_stranica'])] for r in Z if r['vrsta']=='ovlašćenje'}
mk=collections.defaultdict(dict)
for r in M: mk[(r['sekcija'],r['indikator'])][r['godina']]=float(r['vrijednost'])
macro={k[1]:v for k,v in mk.items() if k in [('nivo','Nominalni BDP u mil.€'),('nivo','Realni rast'),('nivo','Inflacija (prosjek)'),('%','Rast zarada (bruto)'),('%','Stopa nezaposlenosti'),('%','Rast zaposlenosti')]}
kap=[r for r in P if r['kapitalni']=='da']
D=dict(
 izvor=dict(url='https://zakoni.skupstina.me/download/364aeb45-f6c1-4586-a399-9a8e244baba8',naziv='Predlog zakona o budžetu Crne Gore za 2027. godinu',stranica=1805,
   sha256=open(R/'izvori/2027-predlog/SHA256SUMS').read().split()[0],preuzeto='30.11.2026.'),
 ukupno=o[('izdaci','4')], src=src, use=use, chg=chg,
 fisk={k:dict(c=ser('centralni',k),g=ser('opsti',k) if ('opsti',k) in fk else None,p=fp[('centralni',k)]) for k in ['Gotovinski suficit/deficit','Primarni suficit/deficit','Otplata duga','Nedostajuća sredstva','Gotovinski suficit/deficit tekuće potrošnje','416','BDP (mil. EUR)']},
 pj=pjl, lupa=lupa, mali=mali, n_stavki=len(P), loans=loans, gar=gar, ovl=ovl, macro=macro,
 kapitalni=dict(iznos=round(sum(float(r['iznos_eur']) for r in kap)/1e6,2),aktivnosti=len({(r['pj_kod'],r['aktivnost_kod']) for r in kap})),
 provjere=C)
json.dump(D,open(R/'web/data.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
# stavke kompaktno
pjs=sorted(pjn); pji={k:i for i,k in enumerate(pjs)}
pr=sorted({(r['program_kod'],r['program']) for r in P}); pri={k:i for i,k in enumerate(pr)}
for r in P: r['aktivnost']=re.sub(r'\)(?=\S)',') ',r['aktivnost'])
ak=sorted({(r['aktivnost_kod'],r['aktivnost']) for r in P}); aki={k:i for i,k in enumerate(ak)}
ek=sorted({(r['ekonomska_kod'],r['ekonomska']) for r in P}); eki={k:i for i,k in enumerate(ek)}
rows=[[pji[r['pj_kod']],pri[(r['program_kod'],r['program'])],aki[(r['aktivnost_kod'],r['aktivnost'])],eki[(r['ekonomska_kod'],r['ekonomska'])],r['funkcija_kod'],round(float(r['iznos_eur']),2),int(r['pdf_stranica'])] for r in P]
json.dump(dict(pj=[[k,pjn[k]] for k in pjs],pr=[list(x) for x in pr],ak=[list(x) for x in ak],ek=[list(x) for x in ek],r=rows),open(R/'web/stavke.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print('ok')
