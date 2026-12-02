"""Serve the existing UI read-only; publish camera actions to the independent Dora preview."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
import json, re, threading, time
ROOT=Path(__file__).resolve().parent
UI=Path.home()/'.gemini/antigravity/scratch/yc-ui-research'
LOCK=threading.Lock()
def publish(tmp, destination):
    for attempt in range(12):
        try:
            tmp.replace(destination)
            return
        except PermissionError:
            if attempt==11: raise
            time.sleep(.012)
ACTIONS={'page','settings','choice','observe','leaveObserver','skip','reset','movie','guide','save','load','title'}
def read_battle_snapshot(path):
    for attempt in range(3):
        try:
            data=path.read_bytes()
            json.loads(data)
            return data
        except FileNotFoundError:
            return b'{}'
        except (PermissionError,ValueError):
            time.sleep(.008)
    return None

PAGES={'hud','map','inventory','codex','pause','settings','dialogue','other'}
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kw): super().__init__(*args,directory=str(UI),**kw)
    def do_GET(self):
        path=urlsplit(self.path).path
        if path=='/battle-state':
            marker=ROOT/'battle-link.touch'
            now=int(time.time())
            with LOCK:
                if now>=getattr(self.server,'next_heartbeat',0):
                    try: marker.write_text(str(now),encoding='ascii')
                    except PermissionError: pass
                    else: self.server.next_heartbeat=now+2
            with LOCK:
                current=read_battle_snapshot(ROOT/'battle-state.json')
                if current is not None: self.server.battle_snapshot=current
                data=getattr(self.server,'battle_snapshot',b'{}')
            return self.send_bytes(data,'application/json')
        if path=='/battle-adapter.js':
            return self.send_bytes((ROOT.parent/'battle-adapter.js').read_bytes(),'text/javascript; charset=utf-8')
        if path=='/chapter-state':
            return self.send_bytes(read_battle_snapshot(ROOT/'chapter-state.json') or b'{}','application/json')
        if path=='/camera-state':
            f=ROOT/'camera-state.json'
            return self.send_bytes(f.read_bytes() if f.exists() else b'{}','application/json')
        if path=='/cam-adapter.js':
            return self.send_bytes((ROOT.parent/'cam-adapter.js').read_bytes(),'text/javascript; charset=utf-8')
        if path in ('/','/index.html'):
            b=(UI/'index.html').read_bytes().replace(b'</body>',b'<script src="/cam-adapter.js"></script><script src="/battle-adapter.js"></script></body>')
            return self.send_bytes(b,'text/html; charset=utf-8')
        src=Path(self.translate_path(path)).resolve()
        if not src.is_file() or not src.is_relative_to(UI.resolve()): return self.send_error(404)
        return super().do_GET()
    def send_bytes(self,data,mime):
        self.send_response(200);self.send_header('Content-Type',mime);self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
    def do_POST(self):
        if self.headers.get('Origin')!=f'http://127.0.0.1:{self.server.server_port}':
            return self.send_error(403)
        if self.path=='/battle-command': return self.battle_command()
        if self.path!='/camera-events': return self.send_error(404)
        try:
            size=int(self.headers['Content-Length'])
            if not 0<size<1024: raise ValueError()
            msg=json.loads(self.rfile.read(size)); action,page=msg['action'],msg['page']
            if action not in ACTIONS or page not in PAGES: raise ValueError()
            v=[max(0,min(100,int(msg.get(k,d)))) for k,d in [('sens',55),('mouse',50),('zoom',60),('invert',0),('auto',1)]]
        except (TypeError,KeyError,ValueError): return self.send_error(400)
        with LOCK:
            f=ROOT/'ui-events.txt'; lines=f.read_text().splitlines()[-31:] if f.exists() else []
            seq=max(time.time_ns()//1000000,int(lines[-1].split()[0])+1 if lines else 0)
            lines.append(' '.join(map(str,[seq,action,page,*v])))
            tmp=f.with_suffix('.tmp');tmp.write_text('\n'.join(lines)+'\n',encoding='ascii');publish(tmp,f)
        self.send_bytes(b'{}','application/json')
    def battle_command(self):
        try:
            size=int(self.headers.get('Content-Length',0))
            if not 0<size<512: raise ValueError()
            m=json.loads(self.rfile.read(size))
            token,phase,wave,action,arg=m['token'],m['phase'],int(m['wave']),m['action'],int(m.get('arg',0))
            if not re.fullmatch(r'[0-9-]{3,60}',token) or phase not in {'deploy','combat','dispatch','settle'}: raise ValueError()
            if action not in {'squad','zone','move','start','aid','exit'} or not 1<=wave<=3 or not 0<=arg<=4: raise ValueError()
        except (ValueError,KeyError,TypeError): return self.send_error(400)
        with LOCK:
            path=ROOT/'battle-orders.txt'
            lines=path.read_text().splitlines()[-31:] if path.exists() else []
            seq=max(time.time_ns()//1000000,int(lines[-1].split()[0])+1 if lines else 0)
            lines.append(f'{seq} {token} {phase} {wave} {action} {arg}')
            tmp=path.with_suffix('.tmp')
            tmp.write_text(chr(10).join(lines)+chr(10),encoding='ascii')
            publish(tmp,path)
        self.send_bytes(b'{}','application/json')
if __name__=='__main__':
    assert (UI/'index.html').exists()
    ThreadingHTTPServer(('127.0.0.1',18743),Handler).serve_forever()
