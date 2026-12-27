"""Fallback independente. Não substitui o contrato GEP original quando disponível."""
# Janela do Windows • infraestrutura Codex, 27/12/2026
"""Moldura Windows para a janela principal. Mantém cliente, eventos e menu do sistema."""
def janela_desktop(app):
    import sys
    if sys.platform != "win32":
        return app
    if hasattr(app, "winfo_id"):
        def attach():
            import ctypes as c
            root = c.windll.user32.GetAncestor(app.winfo_id(), 2)
            if root:
                _moldura_windows(root, app)
        app.bind("<Map>", lambda e: attach() if e.widget is app else None, add="+")
        app.after(60, attach)
    elif hasattr(app.events, "before_show"):
        def attach():
            if hasattr(app.native, "Handle"):
                _moldura_windows(int(app.native.Handle.ToInt64()), app)
        app.events.before_show += attach
    return app


def _moldura_windows(hwnd, owner):
    import ctypes as c
    from ctypes import wintypes as w
    import logging
    if getattr(owner, "_desktop_frame_hwnd", None) == hwnd:
        return
    u, g, cc = (c.WinDLL(x) for x in ("user32", "gdi32", "comctl32"))
    ptr, num, uint, rect = c.c_void_p, c.c_ssize_t, c.c_size_t, w.RECT
    callback = c.WINFUNCTYPE(num, ptr, w.UINT, uint, num, uint, uint)
    def api(lib, name, out, *types):
        fn = getattr(lib, name)
        fn.restype, fn.argtypes = out, types
        return fn
    forward = api(cc, "DefSubclassProc", num, ptr, w.UINT, uint, num)
    install = api(cc, "SetWindowSubclass", w.BOOL, ptr, callback, uint, uint)
    remove = api(cc, "RemoveWindowSubclass", w.BOOL, ptr, callback, uint)
    region = api(u, "SetWindowRgn", c.c_int, ptr, ptr, w.BOOL)
    rounded = api(g, "CreateRoundRectRgn", ptr, *([c.c_int] * 6))
    box = api(g, "CreateRectRgn", ptr, *([c.c_int] * 4))
    union = api(g, "CombineRgn", c.c_int, ptr, ptr, ptr, c.c_int)
    delete = api(g, "DeleteObject", w.BOOL, ptr)
    zoom = api(u, "IsZoomed", w.BOOL, ptr)
    iconic = api(u, "IsIconic", w.BOOL, ptr)
    bounds = api(u, "GetWindowRect", w.BOOL, ptr, c.POINTER(rect))
    dc_for = api(u, "GetWindowDC", ptr, ptr)
    release = api(u, "ReleaseDC", c.c_int, ptr, ptr)
    paint = api(u, "FillRect", c.c_int, ptr, c.POINTER(rect), ptr)
    brush = api(g, "CreateSolidBrush", ptr, w.DWORD)
    font = api(g, "GetStockObject", ptr, c.c_int)
    select = api(g, "SelectObject", ptr, ptr, ptr)
    text = api(u, "DrawTextW", c.c_int, ptr, w.LPCWSTR, c.c_int, c.POINTER(rect), w.UINT)
    color = api(g, "SetTextColor", w.DWORD, ptr, w.DWORD)
    mode = api(g, "SetBkMode", c.c_int, ptr, c.c_int)
    title = api(u, "GetWindowTextW", c.c_int, ptr, w.LPWSTR, c.c_int)
    post = api(u, "PostMessageW", w.BOOL, ptr, w.UINT, uint, num)
    style = api(u, "GetWindowLongW", w.LONG, ptr, c.c_int)
    position = api(u, "SetWindowPos", w.BOOL, ptr, ptr, *([c.c_int] * 5))
    dpi = api(u, "GetDpiForWindow", w.UINT, ptr) if hasattr(u, "GetDpiForWindow") else lambda h: 96
    adjust = api(u, "AdjustWindowRectExForDpi", w.BOOL, c.POINTER(rect), w.DWORD, w.BOOL, w.DWORD, w.UINT) if hasattr(u, "AdjustWindowRectExForDpi") else None
    classic = api(u, "AdjustWindowRectEx", w.BOOL, c.POINTER(rect), w.DWORD, w.BOOL, w.DWORD)
    last = None

    def frame(h, msg, wp, lp, ident, data):
        nonlocal last
        try:
            if msg == 0x82:  # WM_NCDESTROY
                remove(h, proc, ident)
            elif msg in (0x83, 5, 0x85, 0x86, 0x84, 0xa1, 0xae, 0xaf):
                flags = style(h, -16)
                if flags & 0xc00000 != 0xc00000 or iconic(h) or u.GetMenu(w.HWND(h)):
                    return forward(h, msg, wp, lp)
                scale = (dpi(h) or 96) / 96
                full = bool(zoom(h))
                edge = round((8 if full else 3) * scale)
                bar, button, radius = round(27*scale), round(42*scale), round(14*scale)
                # Preserve native client margins. WinForms uses these to recover RestoreBounds.
                if not full:
                    margins = rect()
                    args = (c.byref(margins), flags, False, style(h, -20))
                    valid = adjust(*args, dpi(h) or 96) if adjust else classic(*args)
                    if valid and margins.right > 0 and -margins.top > margins.right:
                        edge = margins.right
                        bar = -margins.top - edge
                if msg == 0x83 and lp:  # WM_NCCALCSIZE
                    r = c.cast(lp, c.POINTER(rect)).contents
                    r.left += edge
                    r.right -= edge
                    r.top += edge + bar
                    r.bottom -= edge
                    return 0
                r = rect()
                bounds(h, c.byref(r))
                width, height = r.right-r.left, r.bottom-r.top
                if msg == 5 and width > 60 and height > 60:
                    key = (width, height, full, radius)
                    if last != key:
                        last = key
                        if full:
                            region(h, None, True)
                        else:
                            top = rounded(0, 0, width+1, height+1, radius*2, radius*2)
                            bottom = box(0, radius, width, height)
                            if top and bottom and union(top, top, bottom, 2) and region(h, top, True):
                                top = None  # Windows owns the region after success.
                            if top:
                                delete(top)
                            if bottom:
                                delete(bottom)
                elif msg in (0x85, 0x86, 0xae, 0xaf):
                    dc = dc_for(h)
                    if dc:
                        bg = brush(0x261a10)
                        old = select(dc, font(17))
                        try:
                            for band in ((0,0,width,edge+bar),(0,edge+bar,edge,height),
                                         (width-edge,edge+bar,width,height),(edge,height-edge,width-edge,height)):
                                paint(dc, c.byref(rect(*band)), bg)
                            mode(dc, 1)
                            color(dc, 0xefe5da)
                            caption = c.create_unicode_buffer(300)
                            title(h, caption, len(caption))
                            right = width-edge
                            text(dc, caption.value, -1, c.byref(rect(radius,edge,right-3*button,edge+bar)), 0x8824)
                            for i, label in enumerate(("×", "❐" if full else "□", "–")):
                                x = right-(i+1)*button
                                text(dc, label, -1, c.byref(rect(x,edge,x+button,edge+bar)), 0x25)
                        finally:
                            select(dc, old)
                            delete(bg)
                            release(h, dc)
                    return 1 if msg == 0x86 else 0
                elif msg == 0x84:  # WM_NCHITTEST
                    x, y = c.c_short(lp).value-r.left, c.c_short(lp >> 16).value-r.top
                    if not full and flags & 0x40000:
                        side = -1 if x < edge else 1 if x >= width-edge else 0
                        if y < edge:
                            return 13 if side < 0 else 14 if side > 0 else 12
                        if y >= height-edge:
                            return 16 if side < 0 else 17 if side > 0 else 15
                        if side:
                            return 10 if side < 0 else 11
                    if y < edge + bar:
                        slot = (width-edge-1-x) // button
                        if slot == 0:
                            return 20
                        if slot == 1 and flags & 0x10000:
                            return 9
                        if slot == 2 and flags & 0x20000:
                            return 8
                        return 2
                    return 1
                elif msg == 0xa1 and wp in (8,9,20):
                    post(h, 0x112, {8:0xf020, 9:0xf120 if full else 0xf030, 20:0xf060}[wp], 0)
                    return 0
        except Exception:
            logging.exception("Falha na moldura da janela")
        return forward(h, msg, wp, lp)

    proc = callback(frame)
    if install(hwnd, proc, 311, 0):
        owner._desktop_frame_ref = proc
        owner._desktop_frame_hwnd = hwnd
        position(hwnd, None, 0, 0, 0, 0, 0x37)



import os, sys, json, secrets, threading, time, pathlib, hmac, io, hashlib, base64
from urllib.parse import urlsplit, unquote
from http.cookies import SimpleCookie
from collections import defaultdict
import mimetypes
class FioGEP:
    ok=False
    erro='GEP comum não instalado; dados locais preservados.'
    def __init__(self,*a): pass
    def start(self): pass
    def pedir(self,pedido): return None

def preparar_saida_sem_console(*a):
    if sys.stdout is None or sys.stderr is None:
        pasta=pathlib.Path(os.environ.get('TARO_HOME',str(pathlib.Path.home()/'.tarot')))
        pasta.mkdir(parents=True,exist_ok=True)
        log=open(pasta/'desktop.log','a',encoding='utf-8',buffering=1)
        sys.stdout=sys.stderr=log

def ja_aberto(porta,*a):
    from urllib.request import urlopen, build_opener, ProxyHandler
    try:
        with build_opener(ProxyHandler({})).open(f'http://127.0.0.1:{porta}/__taro_health',timeout=.5) as res:
            return json.load(res).get('programa')=='tarot'
    except Exception: return False


def identidade_windows(titulo='TARÔ', appid='TARO.Douglas.Cavasso', icone=None):
    if sys.platform != 'win32':
        return
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(str(appid))
        ctypes.windll.kernel32.SetConsoleTitleW(str(titulo))
    except Exception:
        pass

# Mantém os HICON vivos enquanto a janela existir. WM_SETICON define os ícones
# pequenos e grandes da janela Win32; AppUserModelID sozinho não altera o desenho.
_icones_windows = []
def aplicar_icone_janela_windows(titulo, caminho):
    if sys.platform != 'win32': return False
    import ctypes as ct
    from ctypes import wintypes as wt
    u=ct.WinDLL('user32',use_last_error=True)
    callback=ct.WINFUNCTYPE(wt.BOOL,wt.HWND,wt.LPARAM)
    u.EnumWindows.argtypes=[callback,wt.LPARAM];u.EnumWindows.restype=wt.BOOL
    u.GetWindowThreadProcessId.argtypes=[wt.HWND,ct.POINTER(wt.DWORD)]
    u.GetWindowTextW.argtypes=[wt.HWND,wt.LPWSTR,ct.c_int]
    u.IsWindowVisible.argtypes=[wt.HWND];u.IsWindowVisible.restype=wt.BOOL
    u.LoadImageW.argtypes=[wt.HINSTANCE,wt.LPCWSTR,wt.UINT,ct.c_int,ct.c_int,wt.UINT];u.LoadImageW.restype=wt.HANDLE
    u.SendMessageTimeoutW.argtypes=[wt.HWND,wt.UINT,wt.WPARAM,wt.LPARAM,wt.UINT,wt.UINT,ct.POINTER(ct.c_size_t)];u.SendMessageTimeoutW.restype=wt.LPARAM
    alvos=[]
    @callback
    def procurar(hwnd,_):
        pid=wt.DWORD();u.GetWindowThreadProcessId(hwnd,ct.byref(pid));buf=ct.create_unicode_buffer(512);u.GetWindowTextW(hwnd,buf,len(buf))
        if pid.value==os.getpid() and buf.value==titulo and u.IsWindowVisible(hwnd):alvos.append(hwnd)
        return True
    u.EnumWindows(procurar,0)
    if not alvos:return False
    ok=True
    for tipo,metrica in ((0,49),(1,11)):
        size=u.GetSystemMetrics(metrica) or (16 if tipo==0 else 32)
        icon=u.LoadImageW(None,str(caminho),1,size,size,0x10)
        if not icon:ok=False;continue
        _icones_windows.append(icon)
        for hwnd in alvos:
            retorno=ct.c_size_t()
            if not u.SendMessageTimeoutW(hwnd,0x0080,tipo,icon,2,1500,ct.byref(retorno)):ok=False
    return ok

def erro_desktop(msg):
    print(msg,flush=True)
    if sys.platform=='win32':
        import ctypes
        ctypes.windll.user32.MessageBoxW(None,str(msg),'TARÔ',0x10)

def janela_edge(url,*a):
    import os, shutil, subprocess, webbrowser
    # Abre em janela de aplicativo (sem barra normal do navegador) quando possível.
    # No Windows, tenta Edge/Chrome em modo --app; se não achar, cai para o navegador padrão.
    candidatos = []
    if sys.platform == 'win32':
        envs = [
            os.path.join(os.environ.get('ProgramFiles(x86)',''), 'Microsoft', 'Edge', 'Application', 'msedge.exe'),
            os.path.join(os.environ.get('ProgramFiles',''), 'Microsoft', 'Edge', 'Application', 'msedge.exe'),
            os.path.join(os.environ.get('LocalAppData',''), 'Microsoft', 'Edge', 'Application', 'msedge.exe'),
            os.path.join(os.environ.get('ProgramFiles',''), 'Google', 'Chrome', 'Application', 'chrome.exe'),
            os.path.join(os.environ.get('ProgramFiles(x86)',''), 'Google', 'Chrome', 'Application', 'chrome.exe'),
            os.path.join(os.environ.get('LocalAppData',''), 'Google', 'Chrome', 'Application', 'chrome.exe'),
        ]
        candidatos = [c for c in envs if c and os.path.isfile(c)]
        if not candidatos:
            for nome in ('msedge', 'chrome', 'chromium'):
                achou = shutil.which(nome)
                if achou:
                    candidatos.append(achou)
        for exe in candidatos:
            try:
                flags = ['--app=' + url, '--new-window', '--window-size=1460,940', '--disable-features=msHubApps']
                subprocess.Popen([exe, *flags], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return
            except Exception:
                pass
    elif sys.platform == 'darwin':
        for nome in ('/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'):
            if os.path.isfile(nome):
                try:
                    subprocess.Popen([nome, '--app=' + url, '--new-window'])
                    return
                except Exception:
                    pass
    else:
        for nome in ('microsoft-edge', 'google-chrome', 'chromium', 'chromium-browser'):
            achou = shutil.which(nome)
            if achou:
                try:
                    subprocess.Popen([achou, '--app=' + url, '--new-window'])
                    return
                except Exception:
                    pass
    webbrowser.open(url)
class Programa:
    def __init__(self,nome,titulo,aqui,porta,versao='1'):
        self.nome,self.titulo,self.aqui,self.porta=nome,titulo,aqui,porta
        base=pathlib.Path(os.environ.get('TARO_HOME',str(pathlib.Path(aqui) if (pathlib.Path(aqui)/'DADOS').is_dir() else pathlib.Path.home()/'.tarot')))
        self.dados=os.environ.get('TARO_DADOS',str(base/'DADOS'));self.saida=os.environ.get('TARO_SAIDA',str(base/'SAIDA'))
        for p in (self.dados,self.saida):os.makedirs(p,exist_ok=True)
        self.gep=FioGEP();self._remoto=threading.local();self._api_lock=threading.RLock()
        self.rede=sys.platform!='emscripten' and '--sem-rede' not in sys.argv and ('--celular' in sys.argv or os.environ.get('PROGRAMA_CELULAR')=='1' or getattr(sys,'frozen',False))
        self.vpn_ip=''
        if self.rede:
            import ipaddress
            try:
                v=ipaddress.ip_address(os.environ.get('TARO_ENDERECO_VPN',''))
                if v.version==4 and not (v.is_loopback or v.is_multicast or v.is_unspecified) and (v.is_private or v in ipaddress.ip_network('100.64.0.0/10')):self.vpn_ip=str(v)
            except ValueError:pass
        self.pin=f'{secrets.randbelow(1000000):06d}'
        if sys.platform != 'emscripten':
            anterior=pathlib.Path(self.dados)/'.ultimo_pin_hash'
            try: ultimo=anterior.read_text()
            except OSError: ultimo=''
            while hashlib.sha256(self.pin.encode()).hexdigest()==ultimo:self.pin=f'{secrets.randbelow(1000000):06d}'
            anterior.write_text(hashlib.sha256(self.pin.encode()).hexdigest())
        self.tokens={};self.tentativas=defaultdict(list);self._auth_lock=threading.Lock()
    def api(self,rota,d):
        if rota=='/api/salvar':
            raiz=pathlib.Path(self.saida).resolve();p=(raiz/str(d.get('caminho',''))).resolve()
            if not p.is_relative_to(raiz) or p.suffix.lower()!='.png' or not p.parent.is_dir():raise ValueError('Caminho inválido')
            raw=base64.b64decode(str(d.get('base64','')).split(',',1)[-1],validate=True)
            if not raw.startswith(b'\x89PNG\r\n\x1a\n'):raise ValueError('PNG inválido')
            p.write_bytes(raw);return {'ok':True,'arquivo':str(p)}
        if rota=='/api/abrir_pasta':
            if getattr(self._remoto,'fora',False):raise PermissionError('A pasta fica no PC.')
            if sys.platform=='emscripten':return {'ok':True,'pasta':self.saida}
            import subprocess
            if sys.platform=='win32':os.startfile(self.saida)
            else:subprocess.Popen(['open' if sys.platform=='darwin' else 'xdg-open',self.saida])
            return {'ok':True}
        raise ValueError('Rota indisponível')
    def _celular_info_portatil(self):
        import socket
        end=[]
        if self.rede:
            try:
                with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as s:
                    s.connect(('192.0.2.1',9)); ip=s.getsockname()[0]
                end=[f'http://{ip}:{self.porta}/']
            except OSError: pass
            if self.vpn_ip:
                vpn=f'http://{self.vpn_ip}:{self.porta}/'
                end=[vpn]+[u for u in end if u!=vpn]
        qr=''
        if end:
            try:
                import qrcode, qrcode.image.svg
                b=io.BytesIO();qrcode.make(end[0],image_factory=qrcode.image.svg.SvgPathImage).save(b);qr=b.getvalue().decode()
            except ImportError: pass
        return {'ligado':self.rede,'pin':self.pin if self.rede else None,'enderecos':end,'qr_svg':qr,'como_ligar':'Reabra com --celular.','avisos':['Rede local confiável ou VPN privada; HTTP não cifra os dados por si só. Não exponha a porta na internet. Para acessar de longe, conecte os dois dispositivos à mesma VPN privada.']}
    def criar_servidor(self):
        from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
        prog=self
        class Handler(BaseHTTPRequestHandler):
            def _responder(self,status,data,tipo='application/json'):
                if not isinstance(data,bytes):data=json.dumps(data,ensure_ascii=False).encode()
                self.send_response(status);self.send_header('Content-Type',tipo);self.send_header('Content-Length',str(len(data)));self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.end_headers();self.wfile.write(data)
            def _local(self):return self.client_address[0] in ('127.0.0.1','::1')
            def _autorizado(self):
                if self._local():return True
                try:
                    c=SimpleCookie(self.headers.get('Cookie',''));token=c['taro_remoto'].value
                    with prog._auth_lock:
                        exp=prog.tokens.get(token,0)
                        if exp<time.monotonic():prog.tokens.pop(token,None);return False
                        prog.tokens[token]=time.monotonic()+12*3600
                        return True
                except (KeyError,ValueError):return False
            def _origem(self):
                host=self.headers.get('Host',''); origem=self.headers.get('Origin');
                try: h=urlsplit('//'+host).hostname
                except ValueError:return False
                # Impede DNS rebinding e POST de páginas externas.
                if h not in ('localhost','127.0.0.1','::1'):
                    import ipaddress
                    try:
                        if not ipaddress.ip_address(h).is_private and h!=prog.vpn_ip:return False
                    except ValueError:return False
                return not origem or origem==('http://'+host)
            def do_GET(self):
                if not self._origem():return self._responder(403,{'erro':'Origem inválida'})
                if not self._autorizado():
                    html=b'<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1"><title>TARO PIN</title><style>body{background:#171223;color:#eee;font:18px sans-serif;padding:2rem}input,button{font:inherit;padding:1rem}</style><h1>TAR\xc3\x94 particular</h1><form method="post" action="/entrar"><label>PIN do computador <input name="pin" inputmode="numeric" maxlength="6" required></label><button>Conectar</button></form>'
                    return self._responder(401,html,'text/html; charset=utf-8')
                p=unquote(urlsplit(self.path).path)
                if p=='/__taro_health' and self._local():return self._responder(200,{'programa':'tarot'})
                root=pathlib.Path(prog.aqui)/'web'
                if p.startswith('/saida/'):root=pathlib.Path(prog.saida);p=p[7:]
                root=root.resolve()
                f=(root/(p.lstrip('/') if p!='/' else 'index.html')).resolve()
                if not f.is_relative_to(root) or not f.is_file():return self._responder(404,{'erro':'Não encontrado'})
                conteudo=f.read_bytes()
                if f.name=='index.html' and not self._local():
                    conteudo=conteudo.replace(b'<body>',b'<body class="celular-vinculado">',1)
                return self._responder(200,conteudo,mimetypes.guess_type(str(f))[0] or 'application/octet-stream')
            def do_POST(self):
                if not self._origem():return self._responder(403,{'erro':'Origem inválida'})
                try:n=int(self.headers.get('Content-Length','0'))
                except ValueError:return self._responder(400,{'erro':'Tamanho inválido'})
                if not 0<n<=32*1024*1024:return self._responder(413,{'erro':'Tamanho inválido'})
                raw=self.rfile.read(n)
                if self.path=='/entrar' and prog.rede:
                    from urllib.parse import parse_qs
                    pin=parse_qs(raw.decode(errors='replace')).get('pin',[''])[0]
                    with prog._auth_lock:
                        now=time.monotonic(); k=self.client_address[0];a=prog.tentativas[k]=[t for t in prog.tentativas[k] if now-t<300]
                        if len(a)>=5:return self._responder(429,{'erro':'Muitas tentativas; aguarde 5 minutos.'})
                        a.append(now)
                        if not hmac.compare_digest(pin,prog.pin):return self._responder(403,{'erro':'PIN inválido. Volte e tente novamente.'})
                        token=secrets.token_urlsafe(32);prog.tokens[token]=now+12*3600
                    self.send_response(303);self.send_header('Location','/?modo=celular');self.send_header('Set-Cookie',f'taro_remoto={token}; HttpOnly; SameSite=Strict; Path=/');self.end_headers();return
                if not self._autorizado():return self._responder(403,{'erro':'Sessão inválida; conecte novamente.'})
                try:
                    d=json.loads(raw);prog._remoto.fora=not self._local()
                    if not self._local():
                        token=SimpleCookie(self.headers.get('Cookie',''))['taro_remoto'].value
                        d['sessao']=hashlib.sha256((token+'|'+str(d.get('sessao',''))).encode()).hexdigest()[:40]
                    with prog._api_lock:r=prog.api(urlsplit(self.path).path,d)
                    self._responder(200,r)
                except PermissionError as e:self._responder(403,{'erro':str(e)})
                except Exception as e:self._responder(400,{'erro':str(e)})
        return ThreadingHTTPServer(('0.0.0.0' if self.rede else '127.0.0.1',self.porta),Handler)
    def rodar(self,sem_janela=False):
        srv=self.criar_servidor(); print(f'TARÔ http://127.0.0.1:{self.porta}/',flush=True)
        if not sem_janela and sys.platform=='win32':
            worker=threading.Thread(target=srv.serve_forever,daemon=True);worker.start()
            try:
                import webview
                icone = str(pathlib.Path(self.aqui)/'web'/'icone.ico')
                identidade_windows('TARÔ · Treino de Leitura', 'TARO.Douglas.Cavasso', icone)
                janela=janela_desktop(webview.create_window('TARÔ · Treino de Leitura',f'http://127.0.0.1:{self.porta}/',width=1440,height=900,min_size=(760,440)))
                def icone_visivel():
                    try:
                        if not aplicar_icone_janela_windows('TARÔ · Treino de Leitura',icone):print('Aviso: ícone Win32 não aplicado.',flush=True)
                    except Exception as e:print('Aviso: ícone Win32:',e,flush=True)
                janela.events.shown += icone_visivel
                import inspect
                kw=dict(gui='edgechromium',private_mode=False,storage_path=str(pathlib.Path(self.dados).parent/'webview'))
                if 'icon' in inspect.signature(webview.start).parameters:kw['icon']=icone
                webview.start(**kw)
            except Exception as e:
                erro_desktop('Não foi possível abrir a janela do TARÔ. Verifique o WebView2 Runtime e a instalação. '+str(e))
                raise
            finally:
                srv.shutdown();srv.server_close();worker.join(timeout=5)
            return
        if not sem_janela:janela_edge(f'http://127.0.0.1:{self.porta}/')
        try:srv.serve_forever()
        finally:srv.server_close()
