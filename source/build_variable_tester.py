from pathlib import Path
import base64,re,html
from fontTools.ttLib import TTFont
root=Path(__file__).resolve().parents[1]
actual=TTFont(root/'dist'/'FainiOrbit-VF.ttf'); n_chars=len(actual.getBestCmap());n_glyphs=len(actual.getGlyphOrder())
# Reuse the privately built v0.2 layout as a template; eliminate all old font payloads.
template=(root/'source'/'tester-template.html').read_text()
faces="@font-face{font-family:Riven;font-style:normal;src:url(data:font/woff2;base64,"+base64.b64encode((root/'dist'/'FainiOrbit-VF.woff2').read_bytes()).decode()+") format('woff2');font-weight:300 700;font-stretch:85% 115%;font-display:swap}"
faces+="@font-face{font-family:Riven;font-style:italic;src:url(data:font/woff2;base64,"+base64.b64encode((root/'dist'/'FainiOrbit-Italic-VF.woff2').read_bytes()).decode()+") format('woff2');font-weight:300 700;font-stretch:85% 115%;font-display:swap}body{font-synthesis:none}"
template=re.sub(r'@font-face\{font-family:Riven;src:url\(data:font/woff2;base64,[^}]+\}', '',template)
template=template.replace('<style>','<style>'+faces,1)
template=template.replace('PRIVATE PREVIEW 0.2','VARIABLE FAMILY 1.0').replace('Five weights, multilingual letters','Two continuous axes, multilingual letters').replace('01 / five static weights','01 / weight axis (300–700)')
template=template.replace('<title>Riven / type lab</title>','<title>Faini Orbit / variable type lab</title>')
template=template.replace('<h1>Riven<br>Display</h1>','<h1>Faini<br>Orbit</h1>').replace('A chamfered display family born inside','A variable display family born inside')

template=re.sub(r'<div class="options" id="weights">.*?</div>','<input id="weightRange" aria-label="Font weight" type="range" min="300" max="700" value="400" step="1"><div class="control-label"><label for="widthRange">Width</label><span id="widthLabel">100%</span></div><input id="widthRange" type="range" min="85" max="115" value="100" step=".1"><button id="animate" type="button" aria-pressed="false">Play axis motion</button>',template,flags=re.S)
template=template.replace('id="weightLabel">400 / Regular','id="weightLabel">400')
template=template.replace('713 encoded characters · 1014 glyphs per style · TTF / OTF / WOFF2.',f'{n_chars} encoded characters · {n_glyphs} glyphs · two continuous variable axes · TTF / WOFF2.')
template=template.replace('466 encoded characters · 666 glyphs per style · TTF / OTF / WOFF2.', f'{n_chars} encoded characters · {n_glyphs} glyphs · two continuous variable axes · TTF / WOFF2.')
template=template.replace('This is a local, unreleased font preview; no public license has been selected.','Licensed under SIL Open Font License 1.1. Copyright 2026 Kamil Kerimov (FAINI Tech).')
template=template.replace('</main>','<section class="section"><details><summary>Font license (OFL 1.1)</summary><pre style="white-space:pre-wrap">'+html.escape((root/'OFL.txt').read_text())+'</pre></details></section></main>')
# The static weight rows now use the real variable font via CSS weight.
grid='''<section class="section"><div class="meta">02 / width axis (85–115%)</div><div class="weightRow"><span>85% / Condensed</span><b style="font-stretch:85%;font-weight:500">Orbital descent 03</b></div><div class="weightRow"><span>100% / Normal</span><b style="font-stretch:100%;font-weight:500">Orbital descent 03</b></div><div class="weightRow"><span>115% / Expanded</span><b style="font-stretch:115%;font-weight:500">Orbital descent 03</b></div></section>'''
template=template.replace('<section class="section"><div class="meta">02 / character repertoire',grid+'<section class="section"><div class="meta">03 / character repertoire')
old=re.search(r"for\(const btn of document.querySelectorAll\('\[data-weight\]'\)\).*?\);\n",template)
assert old
js="""const wr=document.querySelector('#weightRange'),wd=document.querySelector('#widthRange'),animate=document.querySelector('#animate');
let raf=0,started=0;
function axes(){editor.style.fontWeight=wr.value;editor.style.fontStretch=wd.value+'%';editor.style.fontVariationSettings='"wght" '+wr.value+', "wdth" '+wd.value;document.querySelector('#weightLabel').textContent=wr.value;document.querySelector('#widthLabel').textContent=Number(wd.value).toFixed(1)+'%'}
function stopMotion(){if(raf)cancelAnimationFrame(raf);raf=0;animate.textContent='Play axis motion';animate.setAttribute('aria-pressed','false')}
wr.addEventListener('input',()=>{stopMotion();axes()});wd.addEventListener('input',()=>{stopMotion();axes()});
animate.addEventListener('click',()=>{if(raf){stopMotion();return}animate.textContent='Pause axis motion';animate.setAttribute('aria-pressed','true');started=performance.now();const draw=t=>{const a=(t-started)/2600;wr.value=Math.round(500+200*Math.sin(a));wd.value=(100+15*Math.sin(a+Math.PI/2)).toFixed(1);axes();raf=requestAnimationFrame(draw)};raf=requestAnimationFrame(draw)});
document.addEventListener('visibilitychange',()=>{if(document.hidden)stopMotion()});
axes();
"""
template=template[:old.start()]+js+template[old.end():]
template=template.replace('<option value="ru">Русский</option>','<option value="ru">Русский</option><option value="ka">ქართული</option><option value="vi">Tiếng Việt</option><option value="sr-Cyrl">Српски</option><option value="kk">Қазақша</option>')
template=template.replace("const samples={en:", r"const samples={vi:'Tiếng Việt ở Hà Nội\nNguyễn · Trường · Phở\n125.000 ₫',kk:'Қазақ тілі · Қазақстан\nӘ Ғ Қ Ң Ө Ұ Ү Һ І','sr-Cyrl':'Љиљана пише: бгдпт\nЂорђе · Његош\nЂ Љ Њ Ћ Џ',ka:'ქართული ანბანი\nსაქართველო · თბილისი\nგამარჯობა! ₾ 12.50',en:")
template=template.replace('<div class="gridGlyphs">0123456789','<div class="gridGlyphs" lang="ka">ა ბ გ დ ე ვ ზ თ ი კ ლ მ ნ ო პ ჟ რ ს ტ უ ფ ქ ღ ყ შ ჩ ც ძ წ ჭ ხ ჯ ჰ<br>Ა Ბ Გ Დ Ე Ვ Ზ Თ Ი Კ Ლ Მ Ნ Ო Პ Ჟ Რ Ს Ტ Უ Ფ Ქ Ღ Ყ Შ Ჩ Ც Ძ Წ Ჭ Ხ Ჯ Ჰ</div><div class="gridGlyphs">₾ 0123456789')
template=template.replace('<div class="gridGlyphs" lang="ka">','<div class="gridGlyphs" lang="sr-Cyrl">Ђ Љ Њ Ћ Џ Ғ Ҕ Җ Ҙ Қ Ҝ Ҡ Ң Ҥ Ҫ Ү Ұ Ҳ Ҷ Ҹ Һ Ӏ Ӂ Ӑ Ӓ Ӕ Ӗ Ӛ Ӝ Ӟ Ӣ Ӥ Ӧ Ө Ӫ Ӭ Ӯ Ӱ Ӳ Ӵ Ӹ</div><div class="gridGlyphs" lang="vi">Ă Ắ Ằ Ẳ Ẵ Ặ Â Ấ Ầ Ẩ Ẫ Ậ Ê Ế Ề Ể Ễ Ệ Ô Ố Ồ Ổ Ỗ Ộ Ơ Ớ Ờ Ở Ỡ Ợ Ư Ứ Ừ Ử Ữ Ự Đ ₫</div><div class="gridGlyphs" lang="ka">')

# Dedicated numeric controls and a sample showing real OpenType fractions.
template=template.replace('<option value="ru">Русский</option>', '<option value="ru">Русский</option><option value="en-x-numerics">Numbers &amp; currencies</option>')
template=template.replace("const samples={", r"const samples={'en-x-numerics':'12/345 · 123/456\nH₂O · x² + y³\n₼100 · ₺250 · ₽500 · ₸2000\n∑ ∏ ∫ √ ∂ ∇ ≈ ≡ ∈ ⊕',")
template=template.replace('UI ligatures (→ ≠)</label></div>', 'UI ligatures (→ ≠)</label><label><input type="checkbox" id="frac"> Contextual fractions</label><label><input type="checkbox" id="sups"> Superscript numerals</label><label><input type="checkbox" id="subs"> Subscript numerals</label></div>')
template=template.replace("'dlig','altA']", "'dlig','altA','frac','sups','subs']")
template=template.replace("+Number(states.altA)}", "+Number(states.altA)+', \"frac\" '+Number(states.frac)+', \"sups\" '+Number(states.sups)+', \"subs\" '+Number(states.subs)}")
template=template.replace("if(i.id==='scaps'&&i.checked)document.querySelector('#caps').checked=false;apply()", "if(i.id==='scaps'&&i.checked)document.querySelector('#caps').checked=false;if(['frac','sups','subs'].includes(i.id)&&i.checked)for(const id of ['frac','sups','subs'])if(id!==i.id)document.querySelector('#'+id).checked=false;apply()")
template=template.replace('<div class="gridGlyphs" lang="ka">','<div class="gridGlyphs">$ € £ ¥ ₼ ₾ ₺ ₽ ₴ ₸ ₹ ₩ ₪ ₫ ₿ ֏ ฿ ⃀ ⃁ ⃂ ⃃ ⃄</div><div class="gridGlyphs">⁰ ¹ ² ³ ⁴ ⁵ ⁶ ⁷ ⁸ ⁹ · ₀ ₁ ₂ ₃ ₄ ₅ ₆ ₇ ₈ ₉ · ¼ ½ ¾ ⅓ ⅔ ⅝</div><div class="gridGlyphs">∑ ∏ ∫ √ ∂ ∇ ≈ ≡ ∧ ∨ ∀ ∃ ∈ ∉ ∅ ⊂ ⊃ ⊕ ⊗ ↗ ↘ ⇔ □ ■ ○ ● △ ▲ ◇ ◆</div><div class="gridGlyphs" lang="ka">')

# Independent italic and optional readability set controls.
template=template.replace('<option value="en-x-numerics">Numbers &amp; currencies</option>', '<option value="en-x-numerics">Numbers &amp; currencies</option><option value="en-x-ui">Small text / identifiers</option>')
template=template.replace("const samples={", r"const samples={'en-x-ui':'I l 1 0 O · alao\nFaini Orbit · île · galactic\nао · І1l · Не гаси свет.\nİşıq sönməsin · Fikir və fərq · 12,50 ₼',")
template=template.replace('UI ligatures (→ ≠)</label>', 'UI ligatures (→ ≠)</label><label><input type="checkbox" id="italicFace"> Designed italic</label><label><input type="checkbox" id="readable"> Readable identifiers (ss04)</label>')
template=template.replace("'dlig','altA','frac','sups','subs']", "'dlig','altA','frac','sups','subs','italicFace','readable']")
template=template.replace("+Number(states.subs)}", "+Number(states.subs)+', \"ss04\" '+Number(states.readable);editor.style.fontStyle=states.italicFace?'italic':'normal'}")
(root/'preview'/'Faini Orbit - Variable Lab 1.0.html').write_text(template)
