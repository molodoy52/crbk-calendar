import json, re, html as H, sys
sys.path.insert(0,'.')
exec(open('extract.py').read().split('def text_of')[0])   # absb, idx, code, elem_at
from conv import jsx_to_html, font_css
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
OUT='/mnt/user-data/outputs/site/'
parent={}
for p in r.iter():
    for c in p: parent[c.attrib.get('id')]=p.attrib.get('id')

def outer_cls(nid):
    fr=elem_at(nid); m=re.match(r'<\w+[^>]*?className="([^"]*)"',fr,re.S); return (m.group(1) if m else ''), fr
def inherited(nid, rx, default=None):
    # look in own class, then ancestors' classes
    cur=nid
    for _ in range(8):
        fr=elem_at(cur)
        if fr:
            c=re.match(r'<\w+[^>]*?className="([^"]*)"',fr,re.S)
            c=c.group(1) if c else ''
            m=re.search(rx,c)
            if m: return m
        cur=parent.get(cur)
        if not cur: break
    return default

EXCLUDE={'4824:15144','4824:15145','4824:15146','4824:15147','11251:13655','11251:13656','11251:13657','11251:13658','9700:4683','9700:4705','9700:4727','9700:4682','9700:4704','9700:4726','9849:5026','11251:13515','11251:13736','11251:13817','1866:916','1866:914','1866:915'}
texts=[]
seen=set()
for nid,(x,y,w,h) in absb.items():
    if idx[nid].tag!='text' or nid in EXCLUDE or x>=1900: continue
    oc,fr=outer_cls(nid) if elem_at(nid) else ('',None)
    if not fr: continue
    m=inherited(nid,r'text-\[(\d+(?:\.\d+)?)px\]')
    size=float(m.group(1)) if m else None
    if size is None:
        sizes=[float(v) for v in re.findall(r'text-\[(\d+(?:\.\d+)?)px\]',fr)]
        size=max(sizes) if sizes else 20
    if not size:
        sz=[float(v) for v in re.findall(r'text-\[(\d+(?:\.\d+)?)px\]',fr) if float(v)>0]
        size=max(sz) if sz else 20
    fm=inherited(nid,r"font-\['([^']+)'\]")
    if not fm:
        ff=re.findall(r"font-\['([^']+)'\]",fr); fam=ff[-1] if ff else 'CoFo_Sans:Regular'
    else: fam=fm.group(1)
    cm=inherited(nid,r'text-(?:\[(#[0-9a-fA-F]{3,8})\]|(white|black))(?=\s|$)')
    col=(cm.group(1) or {'white':'#fff','black':'#000'}[cm.group(2)]) if cm else '#000'
    lm=re.findall(r'leading-\[([^\]]+)\]|leading-(none)',fr)
    leads=[(a or b) for a,b in lm if (a or b)!='0']
    lead=leads[0] if leads else '1.15'
    if lead=='none': lh=1.0
    elif lead.endswith('px'): lh=max(0.8,float(lead[:-2])/size)
    else: lh=float(lead)
    tr=re.search(r'tracking-\[([-\d.]+)px\]',fr)
    al='c' if re.search(r'(^|\s)text-center(\s|$)',oc) else ('r' if re.search(r'(^|\s)text-right(\s|$)',oc) else 'l')
    _up=inherited(nid,r'(^|\s)(uppercase|lowercase|normal-case)(\s|$)')
    up={'uppercase':'U','lowercase':'L'}.get(_up.group(2),'') if _up else ''
    nowrap='whitespace-nowrap' in oc or 'whitespace-pre"' in oc or 'whitespace-pre ' in oc
    _op=inherited(nid,r'(^|\s)opacity-(\d+)(\s|$)')
    op=int(_op.group(2))/100 if _op else 1
    href=re.match(r'<a[^>]*?href="([^"]+)"',fr)
    MIXED={'9700:4747','9700:4748','9700:4749'}
    if nid in MIXED:
        _sz=[float(v) for v in re.findall(r'text-\[(\d+(?:\.\d+)?)px\]',fr) if float(v)>0]
        size=min(_sz); lh=1.15
    body=jsx_to_html(fr,size)
    if 'list-decimal' in fr: body=body.replace('<ul>','<ol>').replace('</ul>','</ol>')
    _tag=re.match(r'<(\w+)',fr).group(1)
    if _tag in ('ul','ol') and not body.lstrip().startswith('<'+_tag):
        body=f'<{_tag}>'+body+f'</{_tag}>'
    # пустые строки-отбивки: не давать им высоту основного кегля
    body=re.sub(r'<span style="font-size:([\d.]+)em"></span><br class="p">', r'<span class="gap" style="font-size:\1em"></span>', body)
    # строки «Название ....... 40%» → строка с выравниванием процента вправо
    def _pct(m):
        return f'<span class="row"><span>{m.group(1)}</span><span>{m.group(2)}</span></span>'
    body=re.sub(r'<span>([^<]*?\S)\s{4,}(\S+%)</span>(?:<br class="p">)?', _pct, body)
    if nid=='1866:1094': oc=oc.replace('uppercase','')
    key=(re.sub('<[^>]+>','',body),round(x),round(y))
    if key in seen: continue
    seen.add(key)
    texts.append(dict(id=nid,x=x,y=y,w=w,h=h,size=size,fam=fam,col=col,lh=lh,al=al,up=up,nowrap=nowrap,
        ul='underline' in oc, href=href.group(1) if href else '', ls=float(tr.group(1)) if tr else 0, body=body, op=op))
print('texts',len(texts))

# ---------- manual texts (тексты внутри компонентов) ----------
def M(x,y,w,h,txt,size=32,fam='CoFo_Sans:Regular',col='#242424',href='',al='l',lh=1.36,nowrap=True,mid=None):
    return dict(ghost=1,id=mid or f'm{x}_{y}',x=x,y=y,w=w,h=h,size=size,fam=fam,col=col,lh=lh,al=al,up='',nowrap=nowrap,ul=False,href=href,ls=0,body=H.escape(txt).replace('\n',' <br class="v">'))
toc_l=[('Структура Центра развития бизнес-коммуникаций',1,'#structure'),('Продюсерский центр: направленность проектов',1,'#producer'),('Календарь проектов 2026',1,'#calendar'),
 ('Национальный рекламный форум (НРФ)',0,'nrf.html'),('НРФ Регионы',0,''),('Московский международный фестиваль рекламы Red Apple',0,''),('НПБК. Эффективность',0,''),('ADCR Awards',0,'adcr.html')]
toc_r=[('МИКС Россия',0,''),('Фестиваль Перспектум',0,''),('Первый независимый региональный фестиваль рекламы',0,''),('Аналитический центр',1,'#ac'),('ADPASS',1,'#adpass'),('Спецпроекты',0,'#special'),('Production-студия',1,'#team411')]
ly=[1268,1358,1448,1536,1629,1723,1807,1894]; ry=[1266,1358,1447,1537,1628,1716,1805]
for (t,b,hr),yy in zip(toc_l,ly): texts.append(M(58,yy,880,44,t,32,'CoFo_Sans:Medium' if b else 'CoFo_Sans:Regular',href=hr,mid='toc'))
for (t,b,hr),yy in zip(toc_r,ry): texts.append(M(1061,yy,860,44,t,32,'CoFo_Sans:Medium' if b else 'CoFo_Sans:Regular',href=hr,mid='toc'))
for x,y,t,c in [(60,3040,'Продюсерский центр','#fff'),(659,3040,'Экспертный центр','#fff'),(1357,3040,'Production-studio','#fff'),(60,3319,'Медиацентр','#242424'),(1108,3324,'ADPASS','#242424')]:
    texts.append(M(x,y,400,30,t,27,'CoFo_Sans:Medium',c,lh=1.1))
texts.append(M(1590,2118,260,50,'TG-канал альянса\nассоциаций',21,'CoFo_Sans:Regular','#242424','https://t.me/rusadmarketchannel',lh=1.05))
cards=[('НРФ','nrf.html','https://advertisingforum.ru/',58,4149,401,4148),('ADCR','adcr.html','https://awards.artdirectorsclub.ru/',521,4149,879,4148),
 ('МИКС','https://mixxrussia.ru/','https://mixxrussia.ru/',1001,4149,1357,4148),('НПБК','https://grandawards.ru/','https://grandawards.ru/',1484,4149,1816,4148),
 ('Red Apple','https://festival.ru/','https://festival.ru/',60,4560,401,4572),('НРФ Регионы','https://advertisingforum.ru/','https://advertisingforum.ru/',521,4556,881,4567),
 ('Перспектум','https://perspectum.ru/','https://perspectum.ru/',998,4557,1357,4568),('1Й','https://1festival.ru/','https://1festival.ru/',1484,4557,1816,4568)]
for n,proj,site,bx,by,ix,iy in cards:
    t=M(bx,by,135,54,'К проекту',18,'CoFo_Sans:Medium','#000',proj,'c',lh=3.0); t['btn']=1; texts.append(t)
    t=M(ix,iy,44,44,'',1,href=site); t['body']=''; t['hot']=1; t['label']='Сайт '+n; texts.append(t)

# ---------- sections ----------
# id, y0, y1, mobile bg, mobile text color override(None), rects [(x,y,w,h,opts)]
S=[
 ('cover',0,1052,'#eeece0',None,[(0,0,965,1052,'art half')]),
 ('toc',1052,2035,'#ffffff',None,[]),
 ('structure',2035,3555,'#242424','#ffffff',[(0,2410,488,320,'half'),(488,2410,528,320,'half'),(1016,2410,529,320,'half'),(1545,2410,375,320,'half')]),
 ('producer',3555,4752,'#242424','#ffffff',[(0,3828,481,412,''),(481,3828,480,412,''),(961,3828,474,412,''),(1435,3828,485,412,''),
     (0,4240,476,412,''),(476,4240,480,412,''),(956,4240,479,412,''),(1435,4240,485,412,'')]),
 ('calendar',4752,5968,'#ffffff',None,'HAND'),
 ('pricing',5968,6812,'#eeece0',None,'HAND'),
 ('akar',6812,7892,'#012475',None,[(900,6812,1020,1080,'art')]),
 ('akar-tables',7892,9599,'#ffffff',None,'HAND'),
 ('adpass',9599,10542,'#0057ff',None,[(400,9720,1120,720,'')]),
 ('adpass-what',10542,11666,'#ffffff',None,[(1046,10586,874,512,'k=11650'),(1046,11098,874,568,'k=11651')]),
 ('adpass-audience',11666,12800,'#0057ff',None,[(60,11960,590,465,''),(662,11960,590,465,''),(1270,11960,590,465,''),(60,12442,590,312,''),(662,12442,590,312,''),(1270,12442,590,312,'')]),
 ('adpass-commercial',12800,13400,'#0057ff',None,[(60,12900,370,370,'art half')]),
 ('junior',13400,15850,'#f97755',None,[(1000,13400,920,1100,'art'),(0,14300,780,1550,'art')]),
 ('chtoto',15850,16700,'#b6ff56',None,[(1000,15850,920,850,'art')]),
 ('uchastie',16700,17470,'#0057ff',None,[(560,17140,800,240,'')]),
 ('special',17470,19959,'#00214e',None,[(0,17470,1920,560,''),(100,18740,405,240,'half'),(540,18740,440,240,'half'),(1015,18740,405,240,'half'),(1458,18740,405,240,'half'),(100,19700,880,60,''),(1150,18990,770,620,'art')]),
 ('team411',19959,25000,'#000000',None,[(1060,19959,860,560,'art'),(0,21350,1920,1050,'art'),(0,22700,1920,1050,'art'),(0,24020,1920,960,'art')]),
 ('ac',25000,27060,'#14105a',None,[(0,25000,1920,1460,'art')]),
 ('research',27060,28805,'#2e22de',None,'BANDS'),
 ('partners',28805,31346,'#eeece0',None,[(100,29130,1720,1700,'art')]),
]
plate=Image.open('/home/claude/hub/plate.png').convert('RGB')
import os; os.makedirs(OUT+'assets/img/hub',exist_ok=True)
for sid,y0,y1,*_ in S:
    plate.crop((0,y0,1920,y1)).save(OUT+f'assets/img/hub/{sid}.webp',quality=86,method=4)

ROT={'1866:1599','1866:1600','1866:1601','1866:1602','1866:1614'}
def esc(s): return H.escape(s,quote=True)
def text_el(t, ox, oy, rect=None):
    ff,wt=font_css(t['fam'])
    lx,ly=t['x']-ox, t['y']-oy
    if t['id'] in ROT: lx+=t['w']*0.15; ly+=t['h']*0.35
    w=t['w']*(1.0 if t['nowrap'] else 1.03)
    st=[f"--x:{lx:.1f}",f"--y:{ly:.1f}",f"--w:{w:.1f}",f"--h:{t['h']:.1f}",f"--fs:{t['size']:.2f}",
        f"font-family:{ff}",f"font-weight:{wt}",f"color:{t['col']}",f"line-height:{t['lh']:.3f}"]
    if t['ls']: st.append(f"letter-spacing:{t['ls']/t['size']:.3f}em")
    if t.get('op',1)<1: st.append(f"opacity:{t['op']}")
    cl=['t']
    if t['al']=='c': cl.append('ac')
    if t['al']=='r': cl.append('ar')
    if t['up']=='U' and t['id'] not in ('1866:1094','9700:4739'): cl.append('up')
    if t['up']=='L': cl.append('lo')
    if t['nowrap']: cl.append('nw')
    if t['ul']: cl.append('ul')
    if t.get('btn'): cl.append('btn')
    if t.get('hot'): cl.append('hot')
    if t['id'] in ('1866:4885','1866:4871'): cl.append('ticker')
    if t['id']=='toc': cl.append('tocitem')
    if t.get('ghost') or t['id'] in ('1866:4845','1866:4840','1866:4836'): cl.append('ghost')
    if t['fam'].startswith('CoFo_Peshka'):
        cl.append('pk')
        if 'nw' not in cl: cl.append('nw')
    if t['id'] in ROT: cl.append('rot')
    if t['id'] in ('2970:1360',) or (27100<=t['y']<=27125 and t['size']<20): cl.append('deskonly')
    if t['id'] in ('1866:1637','1866:1624','1866:1638'): cl.append('ul')
    body=t['body']
    if 'ticker' in cl:
        txt=re.sub('<[^>]+>','',body).replace('&nbsp;',' ').strip()
        grp=f'<span>{txt} • {txt} • </span>'
        body=f'<span class="tk"><span class="tk-track">{grp}{grp}</span></span>'
    if t['href'] and '<a ' not in body:
        tgt='' if (t['href'].startswith('#') or t['href'].endswith('.html')) else ' target="_blank" rel="noopener"'
        lab=f' aria-label="{esc(t["label"])}"' if t.get('label') else ''
        return f'<a class="{" ".join(cl)}" href="{esc(t["href"])}"{tgt}{lab} style="{";".join(st)}">{body}</a>'
    return f'<div class="{" ".join(cl)}" style="{";".join(st)}">{body}</div>'

def bands(items):
    # items: list of (y0,y1,x,html)
    items=sorted(items,key=lambda a:a[0]); out=[]; cur=[]; cy1=-1
    for it in items:
        if cur and it[0] < cy1-4: cur.append(it); cy1=max(cy1,it[1])
        else:
            if cur: out.append(cur)
            cur=[it]; cy1=it[1]
    if cur: out.append(cur)
    return out

sections_html={}
for sid,y0,y1,mbg,mcol,rects in S:
    H_=y1-y0
    inside=[t for t in texts if y0<=t['y']<y1]
    css=f'--h0:{H_};--plate:url(../img/hub/{sid}.webp);--mbg:{mbg};'+(f'--mcol:{mcol};' if mcol else '')
    parts=[]
    used=set(); flow=[]
    rl=rects if isinstance(rects,list) else []
    hand = rects=='HAND'
    for i,(rx,ry,rw,rh,opt) in enumerate(rl):
        art='art' in opt
        kids=[]
        if not art:
            for t in inside:
                cx=t['x']+min(t['w'],40)/2; cy=t['y']+min(t['h'],30)/2
                if rx<=t['x']+2 and t['x']<rx+rw and ry<=t['y']+2 and t['y']<ry+rh and id(t) not in used:
                    used.add(id(t)); kids.append(text_el(t,rx,ry))
        bgx=(rx/(1920-rw)*100) if rw<1920 else 0
        bgy=((ry-y0)/(H_-rh)*100) if rh<H_ else 0
        rcss=f"--rx:{rx};--ry:{ry-y0};--rw:{rw};--rh:{rh};--bgx:{bgx:.3f}%;--bgy:{bgy:.3f}%"
        cls='rect'+(' art' if art else '')+(' half' if 'half' in opt else '')
        km=re.search(r'k=(\d+)',opt); key=int(km.group(1)) if km else ry
        flow.append((key, ry+rh, rx, f'<div class="{cls}" style="{rcss}">{"".join(kids)}</div>'))
    for t in inside:
        if id(t) in used: continue
        flow.append((t['y'], t['y']+t['h'], t['x'], text_el(t,0,y0)))
    if rects=='BANDS':
        bl=bands(flow); htmls=[]
        for b in bl:
            b=sorted(b,key=lambda a:a[2])
            htmls.append('<div class="band">'+''.join(h for *_,h in b)+'</div>' if len(b)>1 else b[0][3])
        parts=htmls
    else:
        if sid=='structure':
            def _k(a):
                y,x=a[0],a[2]
                if 3000<=y<3260: return (3000, 0 if x<600 else 1 if x<1300 else 2, y)
                if 3280<=y<3500: return (3300, 0 if x<1000 else 1, y)
                return (y,0,x)
            parts=[h for *_,h in sorted(flow,key=_k)]
        elif sid=='toc': parts=[h for *_,h in sorted(flow,key=lambda a:(a[2]>1000,a[0],a[2]))]
        else: parts=[h for *_,h in sorted(flow,key=lambda a:(a[0],a[2]))]
    sections_html[sid]=(y0,y1,css,parts,inside)
json.dump({k:[v[0],v[1],v[2],v[3]] for k,v in sections_html.items()},open('sections.json','w'),ensure_ascii=False)
json.dump([{k:v for k,v in t.items()} for t in texts],open('texts_final.json','w'),ensure_ascii=False)
print({k:len(v[3]) for k,v in sections_html.items()})
