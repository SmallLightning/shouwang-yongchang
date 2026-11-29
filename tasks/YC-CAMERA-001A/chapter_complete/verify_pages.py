"""Use real Antigravity DOM events against an isolated chapter process."""
from pathlib import Path
from http.server import ThreadingHTTPServer
import json,subprocess,threading,time
from playwright.sync_api import sync_playwright
from ui_link import Handler
ROOT=Path(__file__).resolve().parent
class Quiet(Handler):
    def log_message(self,*args): pass
def main():
    server=ThreadingHTTPServer(('127.0.0.1',0),Quiet)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    old=set((ROOT/'evidence').glob('chapterUITest-*'))
    proc=subprocess.Popen(['powershell.exe','-NoProfile','-ExecutionPolicy','RemoteSigned','-File',str(ROOT/'run.ps1'),'chapterUITest'])
    start=time.time(); checks=[]
    def expect(label,filename,test):
        end=time.monotonic()+15
        while time.monotonic()<end:
            try:
                p=ROOT/filename;s=json.loads(p.read_bytes())
                if p.stat().st_mtime>=start and test(s):checks.append([label,s]);return
            except (OSError,ValueError,KeyError): pass
            time.sleep(.1)
        raise RuntimeError(label)
    try:
        with sync_playwright() as pw:
            b=pw.chromium.launch(channel='msedge',headless=True);page=b.new_page()
            url='http://127.0.0.1:'+str(server.server_port)+'/?page='
            page.goto(url+'hud');expect('named chapter','chapter-state.json',lambda s:s['name']=='联调' and s['step']==1)
            for key in ['inventory','map','pause','settings']:
                page.goto(url+key);expect('focus '+key,'camera-state.json',lambda s:s['page']==key)
            page.goto(url+'inventory')
            page.wait_for_function("document.querySelector('[data-id=grain_bag] .qty')?.textContent==='0' && !!document.querySelector('[data-id=held_grain]')")
            checks.append(['visible real grain and carrying slots',0])
            page.goto(url+'codex');page.locator('[data-cm=quests]').click()
            page.wait_for_function("document.querySelector('.ext-codex-view h2')?.textContent==='问老船家'")
            checks.append(['visible current story objective','问老船家'])
            page.goto(url+'settings')
            slider=page.locator('input[data-k="camSens"]');slider.fill('70');page.locator('#setApply').click()
            expect('actual sensitivity','camera-state.json',lambda s:s['gain']>1.25)
            page.goto(url+'pause');page.locator('.ext-pause-item[data-i="1"]').click()
            page.locator('.ext-pause-item[data-i="2"]').click();page.locator('#pmOk').click()
            expect('load through confirmation','camera-state.json',lambda s:s['page']=='hud')
            expect('checkpoint after load','chapter-state.json',lambda s:s['ap']==3 and s['step']==1 and s['name']=='联调')
            page.goto(url+'pause');page.locator('.ext-pause-item[data-i="5"]').click();page.locator('#pmOk').click()
            expect('return to title','chapter-state.json',lambda s:s['page']=='声明')
            b.close()
    finally:
        d=next((p for p in (ROOT/'evidence').glob('chapterUITest-*') if p not in old),None)
        if d:
            (d/'ui-checks.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf-8')
            (d/'complete.txt').write_text('done')
        proc.wait(timeout=150);server.shutdown();server.server_close()
    assert proc.returncode==0
    print(d.name,len(checks),'checks')
if __name__=='__main__':main()