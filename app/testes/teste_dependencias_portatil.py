import os,sys,tempfile,base64,io,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]));import main
from PIL import Image, ImageDraw, ImageFont
with tempfile.TemporaryDirectory() as tmp:
 os.environ['TARO_HOME']=tmp;os.environ['TARO_DADOS']=str(Path(tmp)/'dados');p=main.ProgramaTaro('tarot','T',str(Path(main.__file__).parent),0)
 assert Path(p.dados,'.ultimo_pin_hash').is_file()
 def api(ac,**kw):return p.api('/api/taro',dict(acao=ac,perfil='doug',**kw))
 obj=api('oficina_salvar',tipo='baralho',objeto={'nome':'Autoral','cartas':[{'id':str(i),'nome':str(i),'significado':'Reflexão'} for i in range(20)]})
 a=api('oficina_sortear',id=obj['id'],n=5,semente='42');b=api('oficina_sortear',id=obj['id'],n=5,semente='42');assert a==b and len({c['id'] for c in a['cartas']})==5
 t=api('oficina_salvar',tipo='tema',objeto={'nome':'Escuro','fundo':'#123456','vento':0});assert t['dados']['vento']==0
 im=Image.new('RGB',(1000,400),'white');dr=ImageDraw.Draw(im)
 try:f=ImageFont.truetype('DejaVuSans.ttf',60)
 except OSError:f=ImageFont.load_default()
 dr.text((30,40),'A LUA',fill='black',font=f);dr.text((30,150),'Estudo e reflexao',fill='black',font=f);data=io.BytesIO();im.save(data,'PNG')
 img=api('bib_importar',baralho='TesteOCR',arquivo='manual.png',base64=base64.b64encode(data.getvalue()).decode());assert img['ok']
 from taro.biblioteca import TESSERACT
 if TESSERACT and Path(TESSERACT).is_file():
  langs=subprocess.run([TESSERACT,'--list-langs'],capture_output=True,text=True,check=True).stdout.splitlines()
  if all(x in langs for x in ('por','eng')):
   r=api('bib_ocr',baralho='TesteOCR',arquivo=img['arquivo']);assert 'LUA' in r['texto'].upper(),r['texto'];print('PASS OCR real PT+EN em imagem sintetica')
  else:print('BLOQUEADO OCR: idiomas por+eng ausentes')
 else:print('BLOQUEADO OCR: Tesseract ausente')
 print('PASS caminhos isolados, tema, sorteio autoral deterministico')
