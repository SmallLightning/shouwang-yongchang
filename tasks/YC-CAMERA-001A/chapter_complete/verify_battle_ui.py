"""Click the existing visual prototype; wait for changes reported by the native game."""
import json
from pathlib import Path
import subprocess
import sys
import time
import threading
from http.server import ThreadingHTTPServer
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from ui_link import Handler
class QuietHandler(Handler):
    def log_message(self,*args): pass

def run(mode):
    server=ThreadingHTTPServer(('127.0.0.1',0),QuietHandler)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    start=time.time()
    previous=set((ROOT/'evidence').glob(mode+'-*'))
    proc=subprocess.Popen(['powershell.exe','-NoProfile','-ExecutionPolicy','RemoteSigned','-File',str(ROOT/'run.ps1'),mode],cwd=ROOT)
    checks=[]
    directory=None
    pictures=[]
    def capture():
        if mode!='battleFilm' or directory is None:return
        now=time.time()
        if pictures and now-pictures[-1][0]<.24:return
        name=f'edge{len(pictures)+1:04}.jpg'
        page.screenshot(path=str(directory/name),type='jpeg',quality=70,timeout=4000)
        pictures.append([now,name])
    def expect(label,pred,timeout=26):
        until=time.monotonic()+timeout
        while time.monotonic()<until:
            capture()
            try:
                f=ROOT/'battle-state.json'
                s=json.loads(f.read_bytes())
                if f.stat().st_mtime>=start and pred(s):
                    checks.append([label,s]);return s
            except (OSError, ValueError, KeyError): pass
            if proc.poll() is not None: raise RuntimeError('Dora closed')
            time.sleep(.12)
        raise RuntimeError(label)
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(channel='msedge',headless=True)
            page=browser.new_page(viewport={'width':1440,'height':900})
            page.goto(f'http://127.0.0.1:{server.server_port}/?page=battle&liveBattle=1')
            s=expect('native deployment',lambda s:s.get('active') and s['phase']=='deploy')
            directory=next(p for p in (ROOT/'evidence').glob(mode+'-*') if p not in previous)
            def click(sel):
                try: page.locator(sel).click(timeout=12000)
                except Exception:
                    (directory/'failed-dom.txt').write_text(page.locator('body').inner_text()+'\n'+page.locator('#btlExit').count().__str__(),encoding='utf8')
                    page.screenshot(path=str(directory/'failed-page.png'));raise
                page.wait_for_timeout(180)
                capture()
                page.wait_for_timeout(200)
            for i,k in enumerate(['sq_spear','sq_shield','sq_archer','sq_reserve']):
                click('[data-sq="'+k+'"]');expect(k,lambda s:s['selected']==[2,3,1,4][i])
            click('[data-z="z_dock"]');expect('waterfront selected',lambda s:s['zone']==3)
            click('#bAssign');expect('reserve ordered',lambda s:s['orders']==1 and s['units'][3]['eta']>0)
            page.screenshot(path=str(directory/'web-deploy.png'))
            for wave in (1,2,3):
                click('#bStart');expect('start '+str(wave),lambda s:s['phase']=='combat' and s['wave']==wave)
                if wave==1:
                    click('#bAssign');expect('native aid',lambda s:s['aid']==1)
                    page.screenshot(path=str(directory/'web-combat.png'))
                phase='settle' if wave==3 else 'dispatch'
                expect(phase,lambda s:s['phase']==phase,40)
            page.wait_for_timeout(500)
            page.screenshot(path=str(directory/'web-settle.png'))
            click('#btlExit');expect('native report closed',lambda s:s.get('active') is False)
            browser.close()
    finally:
        if directory is None: directory=next((p for p in (ROOT/'evidence').glob(mode+'-*') if p not in previous),None)
        if directory:
            (directory/'web-checks.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf-8')
            (directory/'edge-wall.json').write_text(json.dumps(pictures))
            (directory/'complete.txt').write_text('done')
        proc.wait(timeout=155);server.shutdown();server.server_close()
    assert proc.returncode==0
    print(directory.name, len(checks),'live checks')
if __name__=='__main__':run('battleFilm' if '--film' in sys.argv else 'battleBrowserTest')