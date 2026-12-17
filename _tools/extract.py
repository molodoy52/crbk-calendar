import re, json, html
import xml.etree.ElementTree as ET
t=open('/home/claude/meta2.xml').read()
r=ET.fromstring(t[t.index('<'):])
idx={c.attrib.get('id'):c for c in r.iter()}
crbk=idx['1866:908']
code=open('crbk_code.tsx').read()
groupids=set()
for m in re.finditer(r'className="([^"]*)"[^>]*?data-node-id="([^"]+)"',code):
    if re.search(r'(^|\s)contents(\s|$)',m.group(1)): groupids.add(m.group(2))
absb={}
def walk(n, origin):
    ox,oy=origin
    for c in n:
        a=c.attrib
        cx,cy,cw,ch=[float(a.get(k,0)) for k in ('x','y','width','height')]
        ab=(ox+cx,oy+cy,cw,ch)
        absb[a['id']]=ab
        if c.tag=='text': continue
        isgroup = a['id'] in groupids or c.tag in ('group',)
        walk(c, origin if isgroup else (ab[0],ab[1]))
walk(crbk,(0,0))

_masked=re.sub(r'\{`[^`]*`\}', lambda m: '{`'+'x'*(len(m.group(0))-4)+'`}', code)
def elem_at(nid):
    i=code.find(f'data-node-id="{nid}"')
    if i<0: return None
    s=code.rfind('<',0,i)
    tag=re.match(r'<(\w+)',code[s:]).group(1)
    # find matching close by depth
    j=s; depth=0
    pat=re.compile(r'<(/?)(\w+)[^>]*?(/?)>',re.S)
    for m in pat.finditer(_masked,s):
        if m.group(1)=='' and m.group(3)=='': depth+=1
        elif m.group(1)=='/': depth-=1
        if depth==0: return code[s:m.end()]
    return None

def text_of(fr):
    x=re.sub(r'<br[^>]*/>','\n',fr)
    x=re.sub(r'</p>','\n',x)
    x=re.sub(r'</li>','\n',x)
    x=re.sub(r'\{`([^`]*)`\}',lambda m:m.group(1),x)
    x=re.sub(r'<[^>]+>','',x)
    x=x.replace('​','')
    lines=[re.sub(r'[ \t]+',' ',l).strip() for l in x.split('\n')]
    out=[];
    for l in lines:
        out.append(l)
    s='\n'.join(out)
    s=re.sub(r'\n{3,}','\n\n',s).strip('\n')
    return html.unescape(s)

def cls(fr):
    m=re.match(r'<\w+[^>]*?className="([^"]*)"',fr,re.S); return m.group(1) if m else ''
def first(rx,s,default=None):
    m=re.search(rx,s); return m.group(1) if m else default
rows=[]
for nid,(x,y,w,h) in absb.items():
    node=idx[nid]
    if node.tag!='text': continue
    fr=elem_at(nid)
    if not fr: continue
    c=cls(fr)
    allc=' '.join(re.findall(r'className="([^"]*)"',fr))
    fam=first(r"font-\['([^']+)'\]",allc,'')
    size=first(r'text-\[(\d+(?:\.\d+)?)px\]',c) or first(r'text-\[(\d+(?:\.\d+)?)px\]',allc)
    sizes=[float(v) for v in re.findall(r'text-\[(\d+(?:\.\d+)?)px\]',allc)]
    col=first(r'text-(?:\[(#[0-9a-fA-F]{3,8})\]|(white|black))',c)
    m=re.search(r'text-(?:\[(#[0-9a-fA-F]{3,8})\]|(white|black))',allc)
    col=(m.group(1) or {'white':'#fff','black':'#000'}[m.group(2)]) if m else ''
    lead=[v for v in re.findall(r'leading-\[([^\]]+)\]|leading-(none)',allc)]
    leads=[a or b for a,b in lead if (a or b) not in ('0',)]
    href=first(r'href="([^"]+)"',fr,'')
    rows.append(dict(id=nid,x=round(x),y=round(y),w=round(w),h=round(h),fam=fam,
        size=max(sizes) if sizes else None, sizes=sorted(set(sizes)), col=col, lead=leads[0] if leads else '',
        up='uppercase' in allc, low=' lowercase' in allc, center='text-center' in c, right='text-right' in c,
        ul='underline' in allc, href=href, list=('list-disc' in fr) or ('list-decimal' in fr), dec='list-decimal' in fr,
        text=text_of(fr)))
# dedupe
seen=set(); out=[]
for r_ in sorted(rows,key=lambda r:(r['y'],r['x'])):
    k=(r_['text'],r_['x'],r_['y'])
    if k in seen: continue
    seen.add(k); out.append(r_)
json.dump(out,open('texts.json','w'),ensure_ascii=False,indent=0)
print(len(out))
chk={'9700:4664':(69,11202,814,397),'1866:1313':(70,5078,188,29),'1866:9960':(99,7768,653,30),'1866:1957':(82,19126,1059,566),'1866:9973':(121,20283,1899,321),'1866:1637':(222,26575,681,56)}
for r_ in out:
    if r_['id'] in chk: print(r_['id'],(r_['x'],r_['y'],r_['w'],r_['h']),'exp',chk[r_['id']],r_['fam'],r_['size'],r_['col'])
