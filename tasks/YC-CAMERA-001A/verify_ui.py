"""Real prototype DOM clicks -> loopback adapter -> isolated native Dora state."""
import json, subprocess, sys, threading, time
from pathlib import Path
from http.server import ThreadingHTTPServer
from playwright.sync_api import sync_playwright
from ui_link import Handler, ROOT
def wait(fn, timeout=12):
    start=time.monotonic()
    while time.monotonic()-start<timeout:
        try:
            value=fn()
            if value: return value
        except (OSError,ValueError): pass
        time.sleep(.08)
    raise RuntimeError("condition timed out")
def run():
    server=ThreadingHTTPServer(('127.0.0.1',18741),Handler)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    old=set((ROOT/'evidence').glob('bridge-*'))
    proc=subprocess.Popen(['pwsh','-NoProfile','-File',str(ROOT/'run.ps1'),'bridge'],cwd=ROOT)
    directory=None
    try:
        directory=wait(lambda:next((p for p in (ROOT/'evidence').glob('bridge-*') if p not in old and (p/'ready.txt').exists()),None))
        report=[]
        def state(label,fn):
            def read():
                s=json.loads((ROOT/'camera-state.json').read_text())
                return s if fn(s) else False
            report.append([label,wait(read)])
        with sync_playwright() as pw:
            browser=pw.chromium.launch(channel='msedge',headless=True)
            page=browser.new_page(viewport={'width':1280,'height':800})
            url='http://127.0.0.1:18741/'
            page.goto(url+'?page=hud')
            state('HUD',lambda s:s['page']=='hud')
            page.locator('.hud-menu .mi').first.click()
            state('actual HUD map icon',lambda s:s['page']=='map')
            page.locator('#mReset').click()
            state('map reset keeps world orbit',lambda s:s['page']=='map' and abs(s['distance']-4.3)<.001)
            page.goto(url+'?page=settings&stab=video')
            state('settings page',lambda s:s['page']=='settings')
            slider=page.locator('input[data-k="camSens"]')
            slider.fill('77');page.locator('#setApply').click()
            state('applied actual sensitivity',lambda s:abs(s['gain']-1.4)<.001)
            slider.fill('33');page.locator('#setCancel').click()
            state('cancel retained applied gain',lambda s:s['page']!='settings' and abs(s['gain']-1.4)<.001)
            page.goto(url+'?page=battle')
            state('observer entry',lambda s:s['mode']=='observer')
            page.locator('#btlExit').click()
            state('observer exit',lambda s:s['mode']=='explore' and s['page']=='hud')
            browser.close()
        (directory/'ui-clicks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    finally:
        if directory: (directory/'complete.txt').write_text('done')
        proc.wait(timeout=55);server.shutdown();server.server_close()
    assert proc.returncode==0
if __name__=='__main__': run()
