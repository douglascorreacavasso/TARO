"""Layout em Chromium, com API real em memória/arquivos temporários e transporte emulado.
O PIN HTTP real é verificado separadamente em teste_mesa_pulso_mobile.py."""
import os,sys,tempfile,mimetypes
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
with tempfile.TemporaryDirectory() as t:
 os.environ['TARO_HOME']=t
 import main
 prog=main.ProgramaTaro('tarot','Tarô',str(ROOT),0)
 with sync_playwright() as w:
  b=w.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
  for name,ww,hh,mobile in [('desktop',1440,900,False),('retrato',390,844,True),('paisagem',844,390,True)]:
   def route(r):
    from urllib.parse import urlsplit,unquote
    path=unquote(urlsplit(r.request.url).path)
    if r.request.method=='POST':
     try:r.fulfill(status=200,json=prog.api(path,r.request.post_data_json))
     except Exception as e:r.fulfill(status=400,json={'erro':str(e)})
    else:
     f=(ROOT/'web'/path.lstrip('/')).resolve() if path!='/' else ROOT/'web/index.html'
     if f.is_relative_to(ROOT/'web') and f.is_file():
      data=f.read_bytes()
      if mobile and f.name=='index.html':data=data.replace(b'<body>',b'<body class="celular-vinculado">',1)
      r.fulfill(status=200,body=data,content_type=mimetypes.guess_type(f)[0] or 'application/octet-stream')
     else:r.fulfill(status=404,body='not found')
   ctx=b.new_context(viewport={'width':ww,'height':hh},has_touch=mobile,is_mobile=mobile,user_agent='Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 Chrome/131.0.0.0 Mobile Safari/537.36' if mobile else 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36')
   ctx.route('https://taro.test/**',route);page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   page.goto('https://taro.test/');page.wait_for_selector('#abertura.pergunta',timeout=15000);page.click('#abPula');page.wait_for_selector('#abertura',state='detached');page.wait_for_selector('#bolinhas')
   h=page.locator('.fita').bounding_box()['height'];page.locator('[data-bol="_mais"]').click();page.wait_for_selector('#bolinhasExtras');assert abs(page.locator('.fita').bounding_box()['height']-h)<2
   assert page.locator('#abas').evaluate("e=>getComputedStyle(e).display")=='none';assert page.locator('#bolinhasExtras .bolinha').count()==11
   page.locator('[data-bol="_mais"]').click();page.locator('[data-bol="mesa"]').click();page.wait_for_selector('#feltro');
   if page.locator('#mAssumir').count():page.locator('#mAssumir').click();page.wait_for_selector('#mAssumir',state='detached')
   if not page.locator('.cm').count():page.locator('#mDig').fill('10');page.locator('#mDig').press('Enter');page.wait_for_selector('.cm')
   page.locator('.cm').first.click();page.locator('#mFicha [data-p="escuro"]').click();page.locator('#mTag').fill('teste livre');page.locator('#mTagAdd').click();page.locator('#mNota').fill('descrição teste');page.locator('#mNotaSalvar').click();page.locator('#mSentido').fill('interpretação particular');page.locator('#mSentidoSalvar').click();page.locator('#mProcessar').click();page.wait_for_selector('#mLeitura .resp.nao');
   assert page.locator('#mLeitura .resp.nao').is_visible();assert not errors,errors
   assert page.evaluate('document.documentElement.scrollHeight')>=hh
   print('PASS interface emulada',name,'cabeçalho',h,'mesa, pulso, etiqueta, descrição, resposta NÃO',flush=True)
   ctx.close()
  b.close()
