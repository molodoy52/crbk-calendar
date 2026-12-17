import json, sys, os
# usage: build_event.py sections.json S.json out.html "Title"
secs=json.load(open(sys.argv[1])); order=[s[0] for s in json.load(open(sys.argv[2]))]
out=sys.argv[3]; title=sys.argv[4]
pages=[]; body=[]
for sid in order:
    y0,y1,css,parts=secs[sid]
    pages.append(f'@page p-{sid} {{ size: 1920px {y1-y0}px; margin: 0; }} .s#{sid} {{ page: p-{sid}; }}')
    mc=' mc' if '--mcol' in css else ''
    mobf=os.path.join(os.environ.get('MOB',''),sid+'.html')
    if os.environ.get('MOB') and os.path.exists(mobf):
        mc+=' hand'; parts=parts+[open(mobf).read()]
    body.append(f'<section class="s{mc}" id="{sid}" style="{css}">\n'+'\n'.join(parts)+'\n</section>')
extra=''.join(f'\n<link rel="stylesheet" href="{c}">' for c in os.environ.get('EXTRA_CSS','').split(',') if c)
html=f'''<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} — Календарь ЦРБК</title>
<link rel="stylesheet" href="assets/css/fonts.css">
<link rel="stylesheet" href="assets/css/base.css">
<link rel="stylesheet" href="assets/css/hub.css">{extra}
<style>
@media print {{
{chr(10).join(pages)}
  .s {{ break-after: page; }}
}}
</style>
</head>
<body class="hub">
<!-- Сгенерировано из макета Figma. Правки вносятся через генератор, см. README. -->
<div class="toolbar"><a href="index.html">← Календарь ЦРБК</a><button type="button" onclick="window.print()">Скачать PDF</button></div>
{chr(10).join(body)}
<script src="assets/js/fit.js"></script>
</body>
</html>
'''
open(out,'w').write(html); print(out,len(html))
