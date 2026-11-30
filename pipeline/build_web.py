"""Pravi web/data.json (agregati) i web/stavke.json (svih ~10.600 stavki) iz podaci/final."""
import csv, json, collections, pathlib, re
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
use=[['Penzije',e('423'),5],['Otplata duga',e('46'),6],['Zarade u državnom sektoru',e('411')+e('412'),4],['Transferi institucijama',e('43'),5],
 ['Socijalna prava',e('421')+e('422')+e('424')+e('425'),5],['Kapitalni izdaci',e('44'),6],['Kamate',e('416'),4],
 ['Robe i usluge',e('413')+e('414')+e('415')+e('417')+e('419'),4],['Subvencije',e('418'),4],['Rezerve i pozajmice',e('47')+e('45'),6]]
use.sort(key=lambda x:-x[1])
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
 kapitalni=dict(iznos=round(sum(float(r['iznos_eur']) for r in kap)/1e6,2),aktivnosti=len({r['aktivnost_kod'] for r in kap}),saobracaj=round(sum(float(r['iznos_eur']) for r in kap if r['pj_kod']=='42703')/1e6,2),saobracaj_str=min(int(r['pdf_stranica']) for r in kap if r['pj_kod']=='42703')),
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

# ---- Koristi za građane: činjenice iz obrazloženja, sa stranicom i tekstom koji provjera traži u PDF-u
CINJENICE=[
 dict(id='min_osn',naslov='Osnovno obrazovanje',prije=600,poslije=1000,rast='+66,7%',str=525,dokaz='1.000 eura'),
 dict(id='min_sred',naslov='Srednje obrazovanje',prije=600,poslije=1250,rast='+108,3%',str=545,dokaz='108.3% sa srednjom'),
 dict(id='min_vis',naslov='Visoko obrazovanje',prije=800,poslije=1400,rast='+75%',str=545,dokaz='75% sa visokom'),
 dict(id='prosj',naslov='Prosječna neto zarada',prije=1040,poslije=1400,rast='+35%',str=529,dokaz='1,400 eura, sa sadašnjih 1040'),
]
TEKST=[
 dict(id='obuhvat',tekst='više od 280.000 zaposlenih obuhvaćeno Euro modelom',str=526,dokaz='280.000 zaposlenih'),
 dict(id='pio0',tekst='doprinos za penzijsko osiguranje na teret zaposlenog: 0%',str=544,dokaz='na 0% za obavezno penzijsko'),
 dict(id='porez9',tekst='porez na dohodak 9% do 4.200 EUR, 15% iznad',str=526,dokaz='stope od 9%'),
 dict(id='klin',tekst='poresko opterećenje prosječne zarade oko 5,6%',str=526,dokaz='5.6% na prosječnu zaradu'),
 dict(id='penz4',tekst='penzije se usklađuju četiri puta godišnje',str=545,dokaz='četiri puta godišnje'),
 dict(id='penz600',tekst='prosječna penzija iznad 600 EUR od aprila 2027.',str=545,dokaz='premašiti 600 eura'),
 dict(id='kap',tekst='kapitalni budžet 2027: 304.413.830 EUR',str=635,dokaz='304.413.830'),
 dict(id='dug',tekst='bruto javni dug: 64,2% BDP-a krajem 2026, 62,5% krajem 2029.',str=541,dokaz='62,5% BDP-a'),
 dict(id='komp',tekst='kompenzatorne mjere na prihodnoj strani u srednjem roku: 1.057,0 mil EUR',str=548,dokaz='1.057,0 miliona eura'),
]
dug=[['2026',64.2,56.1],['2027',63.2,57.7],['2028',62.7,58.7],['2029',62.5,59.6]]
soc=[[k,next(x['naziv'] for x in O if x['ekonomska_kod']==k),round(e(k),2),op[('izdaci',k)]] for k in ['4215','4211','4214','4224','4218','4217','4213','4212','4216']]
# vodopad izvornih prihoda 2026 -> 2027 (centralni nivo)
def d(k): a=fk[('centralni',k)]; return round(a[2027][0]-a[2026][0],1)
vod=[['PDV',d('7114')],['Porez na dohodak',d('7111')],['Akcize',d('7115')],['Porez na dobit',d('7112')],['Ostali porezi',round(d('7116')+d('7118'),1)],
     ['Takse, naknade, ostalo',round(d('713')+d('714')+d('715'),1)],['Donacije',d('74')],['Doprinosi (Euro model)',d('712')]]
# kapitalni projekti
ka=collections.defaultdict(float); kn={}; kpg={}
for r in kap:
    k=(r['pj_kod'],r['aktivnost_kod']); ka[k]+=float(r['iznos_eur']); kn[k]=re.sub(r'^\(SAP \w+\)\s*','',re.sub(r'\)(?=\S)',') ',r['aktivnost'])).replace('˝','"'); kpg.setdefault(k,int(r['pdf_stranica']))
kp=[[kn[k],pjn[k[0]],round(v/1e6,2),kpg[k]] for k,v in sorted(ka.items(),key=lambda x:-x[1])[:10]]
# portfelj kredita po sektoru
def sektor(t):
    t=t.lower()
    for s,ks in [('Saobraćaj',['put','autoput','dionic','pruge','željezn','saobraćajn','lučk','transport','obilaznic']),('Zdravstvo',['klinič','zdravst','bolnic']),
                 ('Bezbjednost i odbrana',['odbran','vojsk','helikopter','vojn','unutrašnjih','sprovođenje zakona','skener','krivičn','letjelic']),
                 ('Obrazovanje i djeca',['obrazov','predškol']),('Stanovanje i kultura',['stamben','muzej']),('Voda i komunalno',['vod','otpad','deponij','komunaln']),('Digitalno',['data centr','internet','tax','nekretnin','mapiranj'])]:
        if any(k in t for k in ks): return s
    return 'Ostalo'
sek=collections.defaultdict(lambda:[0,0.0])
for l in loans: s=sektor(l[1]); sek[s][0]+=1; sek[s][1]+=l[3]
D2=json.load(open(R/'web/data.json',encoding='utf-8'))
B1={r['stavka']:float(r['iznos_eur']) for r in rd('podaci/final/clan1_bilans.csv')}
D2.update(clan1=B1,cinjenice=CINJENICE,tekst=TEKST,dug=dug,dug_str=541,soc=soc,vod=vod,vod_od=fk[('centralni','Izvorni prihodi')][2026][0],vod_do=fk[('centralni','Izvorni prihodi')][2027][0],
          kp=kp,sektori=sorted([[k,v[0],round(v[1],2)] for k,v in sek.items()],key=lambda x:-x[2]),
          makro2=dict(nezap={k:v for k,v in mk[('%','Stopa nezaposlenosti')].items()},sdi={k:v for k,v in mk[('%','Neto SDI % BDP')].items()}))
for l in D2['loans']: l.append(sektor(l[1]))
json.dump(D2,open(R/'web/data.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print('koristi ok', D2['sektori'], sum(x[1] for x in vod), D2['vod_od'], D2['vod_do'])

# ---- Namjena (COFOG) bez otplate glavnice: stablo oblast -> grupa
S2=rd('podaci/final/srednjorocni_okvir_2027_2029.csv')
fnaz={r['kod']:r['naziv'] for r in S2 if r['klasifikacija']=='funkcionalna' and r['kod']}
# nazivi koji se u izvoru prelamaju u dva reda (COFOG, sumarni pregled str. 666-667)
fnaz.update({'011':'Izvršni i zakonodavni organi, finansijski i fiskalni poslovi, spoljni poslovi','066':'Poslovi stanovanja i zajednice neklasifikovani na drugom mjestu','107':'Socijalno ugrožena lica - neklasifikovano na drugom mjestu'})
G=collections.defaultdict(lambda: collections.defaultdict(float))
for r in P:
    if r['ekonomska_kod'].startswith('46') or not r['funkcija_kod']: continue
    G[r['funkcija_kod'][:2]][r['funkcija_kod'][:3]]+=float(r['iznos_eur'])
def cap(t): t=t.strip(); return t[:1].upper()+t[1:].lower() if t.isupper() else t
fun=[[k,cap(fnaz.get(k,k)),round(sum(v.values())/1e6,2),[[g,cap(fnaz.get(g,fnaz.get(g+'0',g))),round(x/1e6,2)] for g,x in sorted(v.items(),key=lambda y:-y[1])]] for k,v in sorted(G.items(),key=lambda y:-sum(y[1].values()))]
D3=json.load(open(R/'web/data.json',encoding='utf-8')); D3['fun']=fun; D3['fun_ukupno']=round(sum(f[2] for f in fun),2)
json.dump(D3,open(R/'web/data.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print('fun',D3['fun_ukupno'],[(f[1],f[2]) for f in fun])
