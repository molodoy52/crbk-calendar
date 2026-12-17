import json, re, html as H, sys, os
sys.path.insert(0,'.')
exec(open('extract.py').read().split('def text_of')[0])   # absb, idx, code, elem_at
from conv import jsx_to_html, font_css
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
OUT='/mnt/user-data/outputs/site/'
IMG=os.environ.get('IMG','hub')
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

EXCL_GROUPS=set(os.environ.get('EXCL_GROUPS','').split(','))
EXCLUDE=set(os.environ.get('EXCL_IDS','').split(','))|{'4824:15144','4824:15145','4824:15146','4824:15147','11251:13655','11251:13656','11251:13657','11251:13658','9700:4683','9700:4705','9700:4727','9700:4682','9700:4704','9700:4726','9849:5026','11251:13515','11251:13736','11251:13817','1866:916','1866:914','1866:915'}
texts=[]
seen=set()
for nid,(x,y,w,h) in absb.items():
    if idx[nid].tag!='text' or nid in EXCLUDE or x>=1900: continue
    _p=nid; _skip=False
    while _p:
        if _p in EXCL_GROUPS: _skip=True; break
        _p=parent.get(_p)
    if _skip: continue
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
    if os.environ.get('SINGLE_LINE_HEADS') and size>=40 and h <= size*1.6: nowrap=True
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

# ---------- sections ----------
# id, y0, y1, mobile bg, mobile text color override(None), rects [(x,y,w,h,opts)]
S=json.load(open(os.environ['SECTIONS']))
COLS=json.load(open(os.environ['COLS'])) if os.environ.get('COLS') else {}
plate=Image.open(os.environ['PLATE']).convert('RGB')
import os; os.makedirs(OUT+'assets/img/'+IMG,exist_ok=True)
for sid,y0,y1,*_ in S:
    plate.crop((0,y0,1920,y1)).save(OUT+f'assets/img/{IMG}/{sid}.webp',quality=86,method=4)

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
        tgt='' if t['href'].startswith(('#','adcr')) else ' target="_blank" rel="noopener"'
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
    css=f'--h0:{H_};--plate:url(../img/{IMG}/{sid}.webp);--mbg:{mbg};'+(f'--mcol:{mcol};' if mcol else '')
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
        if sid in COLS:
            spec=COLS[sid]
            def _k(a):
                y,x=a[0],a[2]
                for bi,(by0,by1,xs) in enumerate(spec):
                    if by0<=y<by1:
                        ci=sum(1 for v in xs if x>=v)
                        return (by0, ci, y, x)
                return (y,0,0,x)
            parts=[h for *_,h in sorted(flow,key=_k)]
        elif sid=='structure':
            def _k(a):
                y,x=a[0],a[2]
                if 3000<=y<3260: return (3000, 0 if x<600 else 1 if x<1300 else 2, y)
                if 3280<=y<3500: return (3300, 0 if x<1000 else 1, y)
                return (y,0,x)
            parts=[h for *_,h in sorted(flow,key=_k)]
        elif sid=='toc': parts=[h for *_,h in sorted(flow,key=lambda a:(a[2]>1000,a[0],a[2]))]
        else: parts=[h for *_,h in sorted(flow,key=lambda a:(a[0],a[2]))]
    sections_html[sid]=(y0,y1,css,parts,inside)
json.dump({k:[v[0],v[1],v[2],v[3]] for k,v in sections_html.items()},open(os.environ.get('OUTJSON','sections.json'),'w'),ensure_ascii=False)
json.dump([{k:v for k,v in t.items()} for t in texts],open(os.environ.get('OUTTEXTS','texts_final.json'),'w'),ensure_ascii=False)
print({k:len(v[3]) for k,v in sections_html.items()})
