"""Teste de interface em Chromium por interceptação HTTP. Não equivale a testar Pyodide ou celular físico."""
import os,sys,tempfile,json,mimetypes
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));import main
with tempfile.TemporaryDirectory() as t:
 os.environ['TARO_HOME']=t;p=main.ProgramaTaro('tarot','Tarô',str(ROOT),0)
 with sync_playwright() as w:
  browser=w.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
  def route(r):
   from urllib.parse import urlsplit,unquote
   path=unquote(urlsplit(r.request.url).path)
   if r.request.method=='POST':
    try:res=p.api(path,r.request.post_data_json);r.fulfill(status=200,json=res)
    except Exception as e:r.fulfill(status=400,json={'erro':str(e)})
   else:
    f=(ROOT/'web'/path.lstrip('/')).resolve() if path!='/' else ROOT/'web/index.html'
    if f.is_relative_to(ROOT/'web') and f.is_file():r.fulfill(status=200,body=f.read_bytes(),content_type=mimetypes.guess_type(f)[0] or 'application/octet-stream')
    else:r.fulfill(status=404,body='not found')
  for mobile in [False,True]:
   ctx=browser.new_context(viewport={'width':390 if mobile else 1366,'height':844 if mobile else 768},has_touch=mobile,is_mobile=mobile,user_agent='Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 Chrome/131.0.0.0 Mobile Safari/537.36' if mobile else 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36')
   ctx.route('https://taro.test/**',route);page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   page.goto('https://taro.test/');
   if mobile:
    page.wait_for_selector('#girarTaro',timeout=10000);assert not page.locator('#abertura').count();page.set_viewport_size({'width':844,'height':390})
   page.wait_for_selector('#abertura',timeout=15000);assert not page.locator('#girarTaro').count();page.wait_for_selector('#abertura.pergunta',timeout=10000);page.click('#abPula');page.wait_for_selector('#abertura',state='detached')
   page.locator('[data-bol="tiragens"]').click();page.wait_for_selector('#tirCatalogo .tiragem-modelo');assert page.locator('#sub-catalogo').is_visible() and not page.locator('#sub-tirar').is_visible();assert page.locator('#tirCatalogo [data-layout]').count()==78
   page.locator('#tirCatalogo [data-layout="cruz_celta"]').click();page.wait_for_selector('#tirAuto');assert page.locator('#tirMesa').is_visible();page.click('#tirMesa');page.wait_for_selector('#feltro');page.wait_for_function("document.querySelectorAll('.mesa-slot').length===10");assert page.locator('.cm2').count()==0
   page.locator('[data-bol="tiragens"]').click();page.wait_for_selector('#tirCatalogo');page.locator('#tirCatalogo [data-layout="tres"]').click();page.click('#tirAuto');assert page.locator('#sub-tirar').is_visible();page.click('#bTirar');page.wait_for_selector('#resultado .lugar');assert page.locator('#resultado .lugar').count()==3
   assert not errors,errors
   print('PASS fluxo galeria → mesa / sorteio', 'celular paisagem' if mobile else 'desktop',flush=True);ctx.close()
  browser.close()
