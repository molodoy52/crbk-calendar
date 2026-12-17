# Расшифровать SVG с данными (выгрузка figma_export.js) → texts_raw.json
import re, base64, json, sys
s=open(sys.argv[1]).read(); b=''.join(re.findall(r'<tspan[^>]*>([^<]*)</tspan>',s))
d=json.loads(base64.b64decode(b).decode()); json.dump(d,open(sys.argv[2],'w'),ensure_ascii=False); print(len(d),'texts')
