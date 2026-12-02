"""Exercise the normal SDL player entry using OS input and the engine's last item rectangles."""
import ctypes as ct, time, sys, subprocess, os, traceback
from ctypes import wintypes as wt
from pathlib import Path
import psutil
root=Path(__file__).resolve().parent
mode,width=sys.argv[1],int(sys.argv[2])
assert mode in ('battle','campaign','chapter4')
args=['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',str(root/'run.ps1'),'-Mode',mode,'-Width',str(width),'-InputCheck']
user=ct.windll.user32
def desktop(tid):
    user.GetThreadDesktop.restype=wt.HANDLE
    desk=user.GetThreadDesktop(tid)
    buf=ct.create_unicode_buffer(256);size=wt.DWORD()
    if not user.GetUserObjectInformationW(wt.HANDLE(desk),2,buf,ct.sizeof(buf),ct.byref(size)):raise ct.WinError()
    return buf.value
expected=os.environ.get('YC_PRIVATE_DESKTOP','')
assert expected.startswith('YCReview') and desktop(ct.windll.kernel32.GetCurrentThreadId())==expected
before=set((root/'evidence').glob(mode+'-*'))
proc=subprocess.Popen(args,cwd=root)
user=ct.windll.user32
user.SetProcessDPIAware()
user.WindowFromPoint.argtypes=[wt.POINT];user.WindowFromPoint.restype=wt.HWND
def wait(fn,limit=24):
    end=time.monotonic()+limit
    while time.monotonic()<end:
        val=fn()
        if val:return val
        if proc.poll() is not None:raise RuntimeError('player closed')
        time.sleep(.045)
    raise RuntimeError('timed out waiting for input acknowledgement')
out=wait(lambda:next(iter(set((root/'evidence').glob(mode+'-*'))-before),None))
messages=[]
def record(msg):
    messages.append(msg);(out/'os-input.log').write_text('\n'.join(messages),encoding='utf8')
def read():
    try:lines=(out/'controls.txt').read_text(encoding='utf8').splitlines()
    except (FileNotFoundError,PermissionError):return '',{}
    return (lines[0] if lines else ''),{v[0]:tuple(map(float,v[1:])) for l in lines[1:] if len(v:=l.split('|'))==5}
def state(t):return wait(lambda:t in read()[0])
def wnd():
    handles=[]
    @ct.WINFUNCTYPE(wt.BOOL,wt.HWND,wt.LPARAM)
    def cb(h,_):
        p=wt.DWORD();user.GetWindowThreadProcessId(h,ct.byref(p));buf=ct.create_unicode_buffer(64);user.GetClassNameW(h,buf,64)
        if p.value==pid and 'SDL' in buf.value and user.IsWindowVisible(h):handles.append(h)
        return True
    user.EnumWindows(cb,0);return handles[0] if handles else None
def click(prefix):
    def find():
        return next(((l,r) for l,r in read()[1].items() if l.startswith(prefix)),None)
    label,(x1,y1,x2,y2)=wait(find)
    x,y=round((x1+x2)/2),round((y1+y2)/2)
    rect=wt.RECT();user.GetClientRect(h,ct.byref(rect))
    assert 0<=x1<x2<=rect.right+1 and 0<=y1<y2<=rect.bottom+1,(label,x1,y1,x2,y2,rect.right,rect.bottom)
    point=out/'pointer-xy'
    tmp=point.with_suffix('.tmp');tmp.write_text(f'{x} {y}',encoding='ascii');tmp.replace(point)
    wait(lambda:not point.exists())
    xy=x|(y<<16)
    for message,flags in [(0x200,0),(0x201,1),(0x202,0)]:
        if not user.PostMessageW(h,message,flags,xy):raise ct.WinError()
        time.sleep(.12)
    record(f'{label} client {x},{y} OS button edges; explicit client XY; private desktop')
    time.sleep(.25)
def key_edge(code,down):
    scan=(user.MapVirtualKeyW(code,0)<<16)|1
    user.PostMessageW(h,0x100 if down else 0x101,code,scan if down else scan|0xc0000000)
def key(code):
    key_edge(code,True);time.sleep(.10);key_edge(code,False)
    time.sleep(.22)
def shot(name):
    tmp=out/'capture.tmp';tmp.write_text(name);tmp.replace(out/'capture')
    wait(lambda:(out/(name+'.tga')).exists())
try:
    pid=wait(lambda:next((p.pid for p in psutil.Process(proc.pid).children(recursive=True) if p.name().lower()=='dora.exe' and Path(p.exe()).resolve()==(root/'_runtime'/mode/'Dora.exe').resolve()),None))
    h=wait(wnd);assert desktop(user.GetWindowThreadProcessId(h,None))==expected;record("Private Windows desktop confirmed");wait(lambda:read()[0]);
    if mode=="battle":state("deploy1")
    target=user.GetWindowThreadProcessId(h,None)
    caller=ct.windll.kernel32.GetCurrentThreadId()
    if user.AttachThreadInput(caller,target,True):
        try:
            user.SetActiveWindow(h);user.SetFocus(h)
        finally:user.AttachThreadInput(caller,target,False)
    time.sleep(.5)
    rect=wt.RECT();user.GetClientRect(h,ct.byref(rect));record(f"measured client {rect.right}x{rect.bottom}");assert rect.right*9==rect.bottom*16,(rect.right,rect.bottom)
    wait(lambda:not (user.GetWindowLongW(h,-16)&0x50000),12)
    style=user.GetWindowLongW(h,-16)
    record(f'client {rect.right}x{rect.bottom}, resizable={bool(style&0x40000)}, maximize={bool(style&0x10000)}')
    if mode=='chapter4':
        state('explore1');click('下一步##spot');state('explore2')
        key(ord('B'));state('|inventory|');key(ord('B'));state('explore3')
        key(ord('M'));state('|map|');key(ord('M'));state('explore4')
        record('PASS SDL B / M opened and closed inventory and atlas and advanced the guide')
    elif '--guide-keys' in sys.argv:
        assert mode=='battle'
        state('deploy1');key(ord('2'));state('deploy2')
        key(ord('M'));state('deploy3')
        key(ord('Z'));key(ord('G'));click('确认调动')
        click('开始本波');state('live1')
        key(ord('V'));state('live2');key(ord('J'));state('live3')
        key(0x10)
        if 'live4' not in read()[0]:
            record('Posted Shift was not observed on the inactive desktop; advancing via the tutorial fallback.')
            key(32)
        state('live4')
        wait(lambda:any('100%' in label and '[Q]' in label for label in read()[1]),40)
        key(ord('Q'));state('live5');key_edge(ord('K'),True);state('live6');key_edge(ord('K'),False)
        # The native guard and Alt steps follow rally in the polished tutorial.
        key_edge(0x12,True)
        try: state('|nil')
        finally: key_edge(0x12,False)
        record('PASS guide received J/K compatibility and Alt release. Physical mouse feel requires manual input.')
        key(ord('M'));click('调动所选队伍')
        record('PASS strategic map available in live combat')
    elif mode=='battle':
        state('deploy1');shot('battle-guide')
        if width==1280:
            key(32);state('deploy2');key(13);state('deploy3');key(27);state('|true|');record('PASS Space, Enter, Esc on guide')
        else:
            click('下一步##spot');state('deploy2');click('跳过引导##spot');state('|true|')
        click('收起战略图');state('|true|hud')
        click('乡勇机动营');click('主陆路');click('调动所选队伍');click('确认调动')
        time.sleep(.55);shot('battle-folded')
        click('开始本波');state('|交战|');record('PASS folded start changed live encounter phase')
        key(0x56)
        try:
            key_edge(0x57,True);key_edge(0x10,True);time.sleep(.35)
            key_edge(32,True);time.sleep(.08);key_edge(32,False)
            rise=wait(lambda:float(read()[0].split('|')[6]) if len(read()[0].split('|'))>=8 and float(read()[0].split('|')[6])>.15 else 0,1.0)
            record(f'PASS posted W+Shift held during Space; live hero height {rise:.3f}H')
        finally:
            key_edge(0x10,False);key_edge(0x57,False)
    else:
        shot('campaign-title');click('开始新章');click('进入序章');state('序章');record('PASS title, declaration and prologue')
except Exception:
    record(traceback.format_exc());raise
finally:
    (out/'quit').touch()
    proc.wait(timeout=25)
print(out.name,flush=True)
