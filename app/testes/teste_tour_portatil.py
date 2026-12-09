from pathlib import Path
import re,sys
root=Path(__file__).resolve().parents[1];web=root/'web'
s=(web/'tour_taro.js').read_text();alljs='\n'.join(p.read_text(encoding='utf8') for p in web.glob('*.js'));html=(web/'index.html').read_text();manual=(web/'manual.html').read_text()
passos=re.findall(r"\{ alvo: '([^']+)', titulo: '([^']+)', texto: '((?:[^'\\]|\\.)*)'",s)
assert len(passos)>=23
for a,t,x in passos:
 assert len(t)>=8 and len(x)>=40,(a,t,x)
 for id in re.findall(r'#([A-Za-z][A-Za-z0-9_-]*)',a):assert id in html+alljs,id
assert 'acervo-separado' in manual and 'Manual em texto' in manual and 'Aprendiz' in manual
assert html.index('tour.js')<html.index('tour_taro.js')
print('PASS',len(passos),'passos, alvos presentes no código, manual HTML e ordem de carregamento; não é teste visual')
