import json
S=json.load(open('sections.json'))
order=['cover','toc','structure','producer','calendar','pricing','akar','akar-tables','adpass','adpass-what','adpass-audience','adpass-commercial','junior','chtoto','uchastie','special','team411','ac','research','partners']
MCOL={'structure','producer'}
HAND={'calendar':'<div class="mob"><h2>Календарь проектов</h2><div id="cal-m"></div></div>',
      'pricing':'<div class="mob"><h2>Ценообразование</h2><div id="pricing-m"></div></div>',
      'akar-tables':'<div class="mob"><div id="akar-m"></div></div>'}
import re as _re, html as _H
T=json.load(open('texts_final.json'))
CARDS=[(0,3828,481,412),(481,3828,480,412),(961,3828,474,412),(1435,3828,485,412),(0,4240,476,412),(476,4240,480,412),(956,4240,479,412),(1435,4240,485,412)]
LINKS=[('nrf.html','https://advertisingforum.ru/'),('adcr.html','https://awards.artdirectorsclub.ru/'),('https://mixxrussia.ru/','https://mixxrussia.ru/'),('https://grandawards.ru/','https://grandawards.ru/'),
       ('https://festival.ru/','https://festival.ru/'),('https://advertisingforum.ru/','https://advertisingforum.ru/'),('https://perspectum.ru/','https://perspectum.ru/'),('https://1festival.ru/','https://1festival.ru/')]
def _txt(t): return _re.sub(r'\s+',' ',_re.sub('<[^>]+>',' ',t['body']).replace('&nbsp;',' ')).strip()
y0p=3555; H0p=4752-3555; pc=[]
for (rx,ry,rw,rh),(proj,site) in zip(CARDS,LINKS):
    ins=[t for t in T if rx<=t['x']<rx+rw and ry<=t['y']<ry+rh and not t.get('ghost')]
    title=next((_txt(t) for t in ins if t['size']>30),'')
    tags=[_txt(t) for t in sorted(ins,key=lambda t:t['x']) if t['size']<15]
    seen=[]; [seen.append(x) for x in tags if x not in seen]
    ch=255
    bgx=rx/(1920-rw)*100; bgy=(ry-y0p)/(H0p-ch)*100
    tgt='' if proj.endswith('.html') else ' target="_blank" rel="noopener"'
    pc.append(f'<article class="pcard"><div class="pc-img" style="--rw:{rw};--rh:{ch};--bgx:{bgx:.3f}%;--bgy:{bgy:.3f}%"><h3>{_H.escape(title)}</h3></div>'
              f'<div class="pc-body"><div class="pc-tags">'+''.join(f'<span>{_H.escape(x)}</span>' for x in seen)+'</div>'
              f'<div class="pc-foot"><a class="pc-btn" href="{proj}"{tgt}>К проекту</a><a class="pc-site" href="{site}" target="_blank" rel="noopener" aria-label="Сайт проекта"><img src="assets/img/ui/ic-arrow.svg" alt=""></a></div></div></article>')
HAND['producer']='<div class="mob"><h2 style="color:#fff">Продюсерский центр</h2>'+''.join(pc)+'<p class="note" style="color:#b1ada1;opacity:1">Создаем события, охватывающие весь спектр рекламных и маркетинговых коммуникаций</p></div>'
pages=[]; body=[]
for sid in order:
    y0,y1,css,parts=S[sid]
    h=y1-y0
    pages.append(f'@page p-{sid} {{ size: 1920px {h}px; margin: 0; }} .s#{sid} {{ page: p-{sid}; }}')
    cls='s'+(' mc' if sid in MCOL else '')+(' hand' if sid in HAND else '')
    body.append(f'<section class="{cls}" id="{sid}" style="{css}">\n'+'\n'.join(parts)+('\n'+HAND[sid] if sid in HAND else '')+'\n</section>')
html=f'''<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ЦРБК — центр развития бизнес-коммуникаций</title>
<link rel="stylesheet" href="assets/css/fonts.css">
<link rel="stylesheet" href="assets/css/base.css">
<link rel="stylesheet" href="assets/css/hub.css">
<style>
@media print {{
{chr(10).join(pages)}
  .s {{ break-after: page; }}
}}
</style>
</head>
<body class="hub">
<!-- Сгенерировано из макета Figma (фрейм CRBK). Правки вносятся через генератор, см. README. -->
<div class="toolbar"><button type="button" onclick="window.print()">Скачать PDF</button></div>
{chr(10).join(body)}
<script src="assets/js/projects.js"></script>
<script src="assets/js/tables.js"></script>
<script src="assets/js/calendar.js"></script>
<script src="assets/js/fit.js"></script>
</body>
</html>
'''
open('/mnt/user-data/outputs/site/index.html','w').write(html)
print(len(html))
