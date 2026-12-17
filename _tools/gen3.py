# Генератор страниц мероприятий из выгрузки текстов Figma (export_texts.js → texts_raw.json).
# Заменяет связку extract.py + code.tsx: тексты, координаты и стили берутся прямо из Plugin API.
# usage: TEXTS=… PLATE=… SECTIONS=… [COLS=…] IMG=<папка> OUTJSON=… python3 gen3.py
import json, re, html as H, sys, os
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
OUT=os.environ.get('OUT','/mnt/user-data/outputs/site/')
IMG=os.environ.get('IMG','event')
SLACK=float(os.environ.get('SLACK','1.03'))  # запас ширины блока (когда шрифт чуть шире, чем в Фигме)
FONTS={  # семейство в макете → CSS-переменная (см. hub.css)
 'Roboto Flex':'var(--f-roboto)','Halvar Breitschrift':'var(--f-halvar)','Loos Wide':'var(--f-loosw)','Loos Normal':'var(--f-loos)',
 'CoFo Sans':'var(--f-cofo)','CoFo Peshka':'var(--f-peshka)','Inter':'var(--f-inter)','Geologica':'var(--f-geo)',
 'Neue Machina':'var(--f-machina)','PP Neue Machina':'var(--f-machina)','Nominee':'var(--f-nominee)','Nominee-':'var(--f-nominee2)','Onest':'var(--f-onest)','Suisse Intl':'var(--f-suisse)','Stem':'var(--f-stem)','Montserrat':'var(--f-mont)',
 'Unbounded':'var(--f-unb)','Loos Extended':'var(--f-loosx)','Pragmatica':'var(--f-inter)','SF Pro Display':'var(--f-sf)','Golos Text':'var(--f-cofo)'}
def weight(style):
    s=style.lower().replace(' ','')
    for k,v in (('black',900),('heavy',900),('extrabold',800),('ultrabold',800),('semibold',600),('demibold',600),('bold',700),('medium',500),('book',400),('regular',400),('extralight',200),('ultralight',200),('thin',100),('hairline',100),('light',300)):
        if k in s: return v
    return 400
WEIGHT_FIX={'Roboto Flex':{'Bold':600,'SemiBold':500},'Suisse Intl':{'Book':350},'Stem-Medium':{'☞':500},'Stem-Bold':{'☞':700},'Stem-Regular':{'☞':400},'Stem-Light':{'☞':300}}  # Фигма рисует «Bold» Roboto Flex как 600
def font_css(f):
    fam,_,st=f.partition(':')
    if fam in WEIGHT_FIX and st in WEIGHT_FIX[fam]:
        key=max((k for k in FONTS if fam.startswith(k)),key=len,default=None); return FONTS[key], WEIGHT_FIX[fam][st]
    key=max((k for k in FONTS if fam.startswith(k)),key=len,default=None)
    if not key: print('!! нет шрифта в FONTS:',fam,file=sys.stderr)
    return (FONTS[key] if key else 'var(--f-cofo)'), weight(st)
def seg_style(s,base,fam,ff,wt,size,col):
    st=[]
    if s['f']!=fam:
        f2,w2=font_css(s['f'])
        if f2!=ff: st.append('font-family:'+f2)
        if w2!=wt: st.append(f'font-weight:{w2}')
    if abs(s['z']-size)>0.5: st.append(f"font-size:{s['z']/size:.3f}em")
    if isinstance(s['col'],str) and s['col']!=col: st.append('color:'+s['col'])
    if s['tc']!=base['tc']: st.append('text-transform:'+{'UPPER':'uppercase','LOWER':'lowercase','TITLE':'capitalize'}.get(s['tc'],'none'))
    if s['td']=='UNDERLINE' and base['td']!='UNDERLINE': st.append('text-decoration:underline')
    return ';'.join(st)
def list_body(segs,r,base,fam,ff,wt,size,col):
    """Текст со списками (Фигма: listSpacing): по абзацам. Пункт — span.li, пустой абзац — пустая строка, обычный — span.pb."""
    paras=[[None,[]]]
    for s in segs:
        st=seg_style(s,base,fam,ff,wt,size,col)
        for k,piece in enumerate(s['c'].replace('\r','').replace('\ue000','').split('\n')):
            if k: paras.append([None,[]])
            p=paras[-1]
            if p[0] is None and piece.strip(): p[0]=s.get('li','NONE')
            if piece:
                t=H.escape(piece.replace('\xa0',' '))
                t=re.sub(r' *\u2028 *$','<br class="v"><br class="v">',t)   # разрыв в конце абзаца = пустая строка
                t=re.sub(r' *\u2028 *',' <br class="v">',t)
                if s['hl'] and s['hl']!=base['hl']: t=f'<a href="{H.escape(s["hl"])}" target="_blank" rel="noopener" style="text-decoration:none">{t}</a>'
                p[1].append(f'<span style="{st}">{t}</span>' if st else t)
    lsp=r.get('lsp',0)/size; lh=lh_of(base['lh'],size); out=[]
    for i,(li,runs) in enumerate(paras):
        html=''.join(runs)
        if li is None:
            if i<len(paras)-1: out.append(f'<span class="gap" style="height:{lh:.3f}em"></span>')
        elif li in ('UNORDERED','ORDERED'):
            nxt=paras[i+1][0] if i+1<len(paras) else None
            sp=f' style="margin-bottom:{lsp:.3f}em"' if nxt in ('UNORDERED','ORDERED') and lsp else ''
            out.append(f'<span class="li"{sp}>{html}</span>')
        else: out.append(f'<span class="pb">{html}</span>')
    return ''.join(out)
def lh_of(lh,size):
    if lh=='A': return 1.2
    if lh.endswith('px'): return max(0.8,float(lh[:-2])/size)
    v=float(lh[:-1])/100
    return round(v*size)/size if os.environ.get('LH_ROUND') else v   # LH_ROUND=1: межстрочный в целых px (так считает Фигма на длинных текстах)
raw=json.load(open(os.environ['TEXTS']))
EXCLUDE=set(os.environ.get('EXCL_IDS','').split(','))
texts=[]
for r in raw:
    if r['id'] in EXCLUDE or r['x']>=1900 or r['x']+r['w']<=0 or r['y']<-50: continue
    segs=[s for s in r['s']]
    # убрать хвостовые пустые строки/пробелы
    while segs and not segs[-1]['c'].strip(): segs.pop()
    if not segs: continue
    segs[-1]=dict(segs[-1],c=segs[-1]['c'].rstrip())
    base=max(segs,key=lambda s:len(s['c'].strip()))
    size=base['z']; fam=base['f']; col=base['col'] if isinstance(base['col'],str) else '#000'
    ghost = base['col'] is None
    ff,wt=font_css(fam)
    parts=[]; prev='\n'
    for s in segs:   # маркированный список: метка \ue000 в начале каждого пункта
        c=s['c']
        if s.get('li') in ('UNORDERED','ORDERED'):
            c=('\ue000' if prev=='\n' else '')+re.sub(r'\n(?=.)','\n\ue000',c)
        if s['c']: prev=s['c'][-1]
        s['c']=c
    PS=max((x.get('ps',0) for x in segs),default=0); LI=any(x.get('li') in ('UNORDERED','ORDERED') for x in segs)
    for s in segs:
        st=[]
        if s['f']!=fam:
            f2,w2=font_css(s['f']); 
            if f2!=ff: st.append('font-family:'+f2)
            if w2!=wt: st.append(f'font-weight:{w2}')
        if abs(s['z']-size)>0.5: st.append(f"font-size:{s['z']/size:.3f}em")
        if s['lh']!=base['lh'] and abs(lh_of(s['lh'],s['z'])*s['z']-lh_of(base['lh'],size)*size)>1: st.append(f"line-height:{lh_of(s['lh'],s['z']):.3f}")
        if isinstance(s['col'],str) and s['col']!=col: st.append('color:'+s['col'])
        if s['tc']!=base['tc']:
            st.append('text-transform:'+{'UPPER':'uppercase','LOWER':'lowercase','TITLE':'capitalize'}.get(s['tc'],'none'))
        if s['td']=='UNDERLINE' and base['td']!='UNDERLINE': st.append('text-decoration:underline')
        txt=H.escape(s['c'].replace('\r','').replace('\xa0',' '))
        txt=re.sub(r'(^|\n|\u2028)( {2,})',lambda m:m.group(1)+'<span class="ind">'+'&nbsp;'*len(m.group(2))+'</span>',txt)  # отступ в начале строки
        txt=re.sub(r' *\u2028 *',' <br class="v">',txt)   # разрыв строки (Shift+Enter) — только для компьютера
        # перенос перед строчной буквой — ручной перенос строки (на телефоне убирается), иначе абзац
        txt=re.sub(r' *\n(?=[a-zа-яё«(])',' <br class="v">',txt)
        txt=re.sub(r' *\n','<br class="p">',txt)
        if PS>0 and not LI:   # отступ между абзацами (paragraphSpacing в Фигме), в em своего сегмента
            blk=f'<span class="ps" style="height:{PS/s["z"]:.3f}em"></span>'
            lead=txt.startswith('<br class="p">') and not parts
            txt=re.sub(r'(?:<br class="p">){2,}',lambda m: blk+'<span class="gap"></span>'*(m.group(0).count('<br')-1),txt)
            txt=txt.replace('<br class="p">',blk)
            if lead: txt=f'<span class="gap" style="height:{lh_of(s["lh"],s["z"]):.3f}em"></span>'+txt   # пустая первая строка
        if s['hl'] and s['hl']!=base['hl']:
            nd='' if s['td']=='UNDERLINE' else ' style="text-decoration:none"'   # подчёркиваем только если подчёркнуто в макете
            txt=f'<a href="{H.escape(s["hl"])}" target="_blank" rel="noopener"{nd}>{txt}</a>'
        parts.append(f'<span style="{";".join(st)}">{txt}</span>' if st else txt)
    body=''.join(parts)
    body=re.sub(r'(<br class="p">)+$','',body)
    if '\ue000' in body:
        pcs=body.split('<br class="p">'); out=''
        for i,pc in enumerate(pcs):
            if '\ue000' in pc: out+='<span class="li">'+pc.replace('\ue000','')+'</span>'
            else: out+=pc+('<br class="p">' if i+1<len(pcs) and '\ue000' not in pcs[i+1] else '')
        body=out
    if PS>0 and LI:   # со списком — отступ между абзацами по старой схеме
        blk=f'<span class="ps" style="height:{PS/size:.3f}em"></span>'
        body=re.sub(r'(?:<br class="p">){2,}',lambda m: blk+'<span class="gap"></span>'*(m.group(0).count('<br')-1),body)
        body=body.replace('<br class="p">',blk)
    if LI and 'lsp' in r: body=list_body(segs,r,base,fam,ff,wt,size,col)   # новая выгрузка: списки по абзацам
    # «21%   Креативное» — колонка процентов
    body=re.sub(r'(\d+%)(?:\s|&nbsp;){2,}',r'<span class="pc">\1</span>',body)
    body=re.sub(r'(?<=\S)  +',' ',body)
    nowrap = r['ar']=='WIDTH_AND_HEIGHT'
    up={'UPPER':'U','LOWER':'L'}.get(base['tc'],'')
    texts.append(dict(id=r['id'],rot=r.get('rot',0),fixed=r['ar']=='NONE',av=r.get('av','TOP'),x=r['x'],y=r['y'],w=r['w'],h=r['h'],size=size,fam=fam,col=col,lh=lh_of(base['lh'],size),
        al={'CENTER':'c','RIGHT':'r'}.get(r['al'],'l'),up=up,nowrap=nowrap,ul=base['td']=='UNDERLINE',href=base['hl'] or '',
        ls=base['ls'],body=body,op=r.get('op',1),ghost=ghost,hot=ghost and bool(base['hl']),nl=1+sum(x['c'].count('\n')+x['c'].count('\u2028') for x in r['s'][:-1])+r['s'][-1]['c'].rstrip().count('\n')+r['s'][-1]['c'].rstrip().count('\u2028')))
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
    w=t['w']*(1.0 if t['nowrap'] else SLACK); h=t['h']; tr=''
    if t.get('rot') and abs(t['rot'])!=180 and t['id'] not in ROT:  # повёрнутый текст: из габаритов восстанавливаем исходный блок, поворачиваем вокруг центра
        import math; a=math.radians(abs(t['rot'])); c,s_=math.cos(a),math.sin(a); d=c*c-s_*s_
        W=(t['w']*c-t['h']*s_)/d; Hh=(t['h']*c-t['w']*s_)/d; cx,cy=lx+t['w']/2,ly+t['h']/2
        lx,ly,h=cx-W/2,cy-Hh/2,Hh; w=W*(1.0 if t['nowrap'] else SLACK); tr=f"rotate:{-t['rot']}deg"
    st=[f"--x:{lx:.1f}",f"--y:{ly:.1f}",f"--w:{w:.1f}",f"--h:{h:.1f}",f"--fs:{t['size']:.2f}",
        f"font-family:{ff}",f"font-weight:{wt}",f"color:{t['col']}",f"line-height:{t['lh']:.3f}"]
    if t.get('fixed') and t.get('av','TOP')=='TOP' and ff=='var(--f-nominee)':  # Nominee в Фигме: если текст выше фиксированного блока, излишек делится поровну вверх/вниз
        ov=t['nl']*t['lh']*t['size']-t['h']
        if ov>1 and t['nl']>1: st.append(f"--mt:{-ov/2/t['size']:.3f}")
    if t['ls']: st.append(f"letter-spacing:{t['ls']/t['size']:.3f}em")
    if t.get('op',1)<1: st.append(f"opacity:{t['op']}")
    if tr: st.append(tr)
    cl=['t']
    if t['al']=='c': cl.append('ac')
    if t['al']=='r': cl.append('ar')
    if t['up']=='U' and t['id'] not in ('1866:1094','9700:4739'): cl.append('up')
    if t['up']=='L': cl.append('lo')
    if t['nowrap']: cl.append('nw')
    if t.get('fixed') and t.get('av') in ('CENTER','BOTTOM'): cl.append('vc' if t['av']=='CENTER' else 'vb')  # вертикальное выравнивание в блоке
    if t.get('fixed'): cl.append('nofit')  # в Фигме блок фиксированной высоты: текст может выходить за него, не ужимаем
    if t['ul']: cl.append('ul')
    if t.get('btn'): cl.append('btn')
    if t.get('hot'): cl.append('hot')
    if t['id'] in ('1866:4885','1866:4871'): cl.append('ticker')
    if t.get('ghost') or t['id'] in ('1866:4845','1866:4840','1866:4836'): cl.append('ghost')
    if t['fam'].startswith('CoFo Peshka'):
        cl.append('pk')
        if 'nw' not in cl: cl.append('nw')
    if t['id'] in ROT: cl.append('rot')
    if t['id'] in ('2970:1360',) or (27100<=t['y']<=27125 and t['size']<20): cl.append('deskonly')
    if t['id'] in ('1866:1637','1866:1624','1866:1638'): cl.append('ul')
    body=t['body']
    if 'vc' in cl or 'vb' in cl: body=f'<span class="vi">{body}</span>'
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
                for bi,(by0,by1,xs,*mode) in enumerate(spec):
                    if by0<=y<by1:
                        ci=sum(1 for v in xs if x>=v)
                        return (by0, ci, int(x//40), y) if mode==['x'] else (by0, ci, y, x)   # 'x' — внутри колонки слева направо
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
