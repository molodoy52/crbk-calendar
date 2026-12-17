# Делает кнопку-стрелку в углу страницы (она нарисована в фоне) ссылкой на главную.
# usage: add_home_link.py page.html X Y W H   (координаты кнопки в макете 1920, от верха первой секции)
import re, sys
p, x, y, w, h = sys.argv[1], *sys.argv[2:6]
s = open(p, encoding='utf-8').read()
s = re.sub(r'<a class="t home"[^>]*></a>\n?', '', s)
a = f'<a class="t home" href="index.html" aria-label="На главную" style="--x:{x};--y:{y};--w:{w};--h:{h};--fs:0"></a>\n'
s = re.sub(r'(<section [^>]*>\n?)', lambda m: m.group(1) + a, s, count=1)
open(p, 'w', encoding='utf-8').write(s)
