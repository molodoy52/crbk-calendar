// Выгрузка страницы мероприятия из Фигмы (запускается через use_figma, подставить FRAME_ID и PAGE_ID).
// 1) собирает все видимые тексты фрейма (координаты, шрифты, цвета, ссылки) → base64 в текстовый слой
//    на временной странице «__tmp_export_claude» (экспорт SVG без обводки текста — так данные скачиваются файлом);
// 2) кладёт туда же копию фрейма со скрытыми текстами (экспорт PNG = фон без текста).
// После скачивания временную страницу удалить.
const FRAME_ID='FRAME_ID', PAGE_ID='170:363';
await figma.setCurrentPageAsync(await figma.getNodeByIdAsync(PAGE_ID));
const F = await figma.getNodeByIdAsync(FRAME_ID);
const fx = F.absoluteTransform[0][2], fy = F.absoluteTransform[1][2];
function vis(n){ for(let p=n;p&&p!==F;p=p.parent){ if(p.visible===false) return false; if('opacity' in p && p.opacity===0) return false;} return true; }
function op(n){ let o=1; for(let p=n;p&&p!==F;p=p.parent){ if('opacity' in p) o*=p.opacity;} return Math.round(o*100)/100; }
function col(f){ if(!f||f===figma.mixed||!f.length) return null; const s=f.find(x=>x.visible!==false); if(!s) return null; if(s.type!=='SOLID') return {g:s.type}; const c=s.color; const h=v=>Math.round(v*255).toString(16).padStart(2,'0'); return '#'+h(c.r)+h(c.g)+h(c.b)+(s.opacity!=null&&s.opacity<1?h(s.opacity):''); }
const out=[];
for (const t of F.findAllWithCriteria({types:['TEXT']})) {
  if(!vis(t)) continue;
  const bb=t.absoluteBoundingBox;
  const segs=t.getStyledTextSegments(['fontName','fontSize','fills','textCase','textDecoration','lineHeight','letterSpacing','hyperlink','listOptions','paragraphSpacing']);
  out.push({id:t.id, x:+(bb.x-fx).toFixed(1), y:+(bb.y-fy).toFixed(1), w:+bb.width.toFixed(1), h:+bb.height.toFixed(1), rot:Math.round(t.rotation||0), al:t.textAlignHorizontal, av:t.textAlignVertical, ar:t.textAutoResize, op:op(t), lsp:t.listSpacing||0,
    s:segs.map(s=>({c:s.characters, f:s.fontName.family+':'+s.fontName.style, z:s.fontSize, col:col(s.fills), tc:s.textCase, td:s.textDecoration, lh:s.lineHeight.unit==='AUTO'?'A':(s.lineHeight.unit==='PIXELS'?s.lineHeight.value+'px':s.lineHeight.value+'%'), ls:s.letterSpacing.unit==='PIXELS'?s.letterSpacing.value:s.letterSpacing.value*s.fontSize/100, hl:s.hyperlink&&s.hyperlink.type==='URL'?s.hyperlink.value:null, li:s.listOptions.type, ps:s.paragraphSpacing||0}))});
}
const json = JSON.stringify(out);
const b64 = figma.base64Encode(new Uint8Array(Array.from(unescape(encodeURIComponent(json))).map(c=>c.charCodeAt(0))));
await figma.loadFontAsync({family:'Inter', style:'Regular'});
const tmp = figma.createPage(); tmp.name = '__tmp_export_claude';
await figma.setCurrentPageAsync(tmp);
const t = figma.createText(); t.fontName={family:'Inter',style:'Regular'}; t.fontSize=4; t.characters=b64; t.textAutoResize='WIDTH_AND_HEIGHT';
t.exportSettings=[{format:'SVG', svgOutlineText:false, svgIdAttribute:false, svgSimplifyStroke:true}];
const c = F.clone(); tmp.appendChild(c); c.x = 0; c.y = 200;
for (const x of c.findAllWithCriteria({types:['TEXT']})) x.visible=false;
c.exportSettings=[{format:'PNG', constraint:{type:'SCALE', value:1}}];
return {page: tmp.id, dataNode: t.id, plateNode: c.id, texts: out.length, fonts:[...new Set(out.flatMap(o=>o.s.map(s=>s.f)))]};
