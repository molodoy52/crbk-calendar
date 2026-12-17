# JSX fragment -> HTML with minimal inline styles
import re, html as H
FONTMAP = {
 'CoFo_Sans':('var(--f-cofo)',None),'CoFo_Peshka':('var(--f-peshka)',None),'Inter':('var(--f-inter)',None),
 'SF_Pro_Display':('var(--f-sf)',None),'Basis_Grotesque_Pro':('var(--f-basis)',None),'Aeroport':('var(--f-aero)',None),
 'Point':('var(--f-aero)',None),'Montserrat':('var(--f-cofo)',None),'Formular':('var(--f-cofo)',None),
 'PF_DinDisplay_Pro':('var(--f-inter)',None),'Nominee-Light':('var(--f-cofo)',None)}
def weight(style):
    s=style.lower()
    if 'black' in s or 'heavy' in s: return 900
    if 'semi' in s: return 600
    if 'bold' in s: return 700
    if 'medium' in s: return 500
    if 'light' in s: return 300
    return 400
def font_css(f):
    # f like "CoFo_Sans_Trial:Regular"
    fam,_,st=f.partition(':')
    key=next((k for k in FONTMAP if fam.startswith(k)),None)
    ff=FONTMAP[key][0] if key else 'var(--f-cofo)'
    return ff, weight(st)
def cls_style(c, base_size=None):
    st=[]
    m=re.search(r"font-\['([^']+)'\]",c)
    if m:
        ff,w=font_css(m.group(1)); st.append(f'font-family:{ff};font-weight:{w}')
    m=re.search(r'text-\[(\d+(?:\.\d+)?)px\]',c)
    if m and base_size and abs(float(m.group(1))-base_size)>0.5:
        st.append(f'font-size:{float(m.group(1))/base_size:.3f}em')
    m=re.search(r'text-\[(#[0-9a-fA-F]{3,8})\]',c)
    if m: st.append('color:'+m.group(1))
    if re.search(r'(^|\s)uppercase(\s|$)',c): st.append('text-transform:uppercase')
    if re.search(r'(^|\s)lowercase(\s|$)',c): st.append('text-transform:lowercase')
    if re.search(r'(^|\s)normal-case(\s|$)',c): st.append('text-transform:none')
    if re.search(r'(^|\s)underline(\s|$)',c): st.append('text-decoration:underline')
    return ';'.join(st)
TOK=re.compile(r'<(/?)(\w+)((?:[^>"]|"[^"]*")*?)(/?)>|\{`((?:[^`])*)`\}|([^<{]+)|(\{)',re.S)
def jsx_to_html(fr, base_size):
    out=[]; stack=[]
    first=True
    for m in TOK.finditer(fr):
        close,tag,attrs,selfc,tl,txt,brace=m.groups()
        if tag:
            if first: first=False; stack.append(None); continue  # skip outer element itself
            if close:
                if stack: t=stack.pop()
                else: t=None
                if t: out.append(f'</{t}>')
                if tag=='p': out.append('<br class="p">')
                continue
            c=re.search(r'className="([^"]*)"',attrs); c=c.group(1) if c else ''
            if tag=='br': out.append(' <br class="v">'); continue
            if tag=='img' or tag=='div' and selfc: continue
            st=cls_style(c,base_size)
            href=re.search(r'href="([^"]*)"',attrs)
            if tag=='a' and href:
                t='a'; out.append(f'<a href="{H.escape(href.group(1))}" target="_blank" rel="noopener"'+(f' style="{st}"' if st else '')+'>')
            elif tag in ('ul','ol'):
                t=tag; out.append(f'<{tag}>')
            elif tag=='li':
                t='li'; out.append('<li>')
            else:
                t='span'; out.append('<span'+(f' style="{st}"' if st else '')+'>')
            if selfc: out.append(f'</{t}>')
            else: stack.append(t)
        elif tl is not None:
            out.append(H.escape(tl))
        elif txt is not None:
            lines=[l.strip() for l in txt.split('\n')]
            lines=[l for l in lines if l]
            if not lines: continue
            out.append(H.escape(' '.join(lines)))
    s=''.join(out).replace('​','')
    s=re.sub(r'(<br class="p">)+$','',s)
    s=re.sub(r'^(\s*<br class="p">)+','',s)
    s=s.replace('<br class="p"></li>','</li>').replace('<br class="p"></ul>','</ul>')
    return s
