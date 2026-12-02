"""Send ordinary mouse messages only to the SDL window of the launched test PID."""
import ctypes as ct
from ctypes import wintypes as wt
from pathlib import Path
import sys,time
pid=int(sys.argv[1])
req=Path(sys.argv[2])/'pointer-request.txt'
user=ct.windll.user32
def window():
    found=[]
    @ct.WINFUNCTYPE(wt.BOOL,wt.HWND,wt.LPARAM)
    def visit(hwnd,_):
        proc=wt.DWORD()
        user.GetWindowThreadProcessId(hwnd,ct.byref(proc))
        if proc.value==pid:
            buf=ct.create_unicode_buffer(256)
            user.GetClassNameW(hwnd,buf,256)
            area=wt.RECT()
            user.GetClientRect(hwnd,ct.byref(area))
            if 'SDL' in buf.value and area.right>=640 and area.bottom>=360:found.append(hwnd)
        return True
    user.EnumWindows(visit,0)
    return found[0] if found else None
# SDL polls physical pointer coordinates. Deliver each click only while our
# test window owns the foreground and the cursor is over that window.
user.SetProcessDPIAware()
user.WindowFromPoint.argtypes=[wt.POINT]
user.WindowFromPoint.restype=wt.HWND
user.GetAncestor.argtypes=[wt.HWND,wt.UINT]
user.GetAncestor.restype=wt.HWND
previous=user.GetForegroundWindow()
origin=wt.POINT()
user.GetCursorPos(ct.byref(origin))
last=0
tried=False
physical=False
end=time.monotonic()+125
while time.monotonic()<end and last<3:
    time.sleep(.03)
    if req.with_name('result.log').exists():break
    if not req.is_file():continue
    try: step,x,y=map(int,req.read_text(encoding='utf-8-sig').split(','))
    except (ValueError,OSError):continue
    if step==last:continue
    hwnd=window()
    if not hwnd:continue
    if not user.IsWindowVisible(hwnd):
        user.ShowWindowAsync(hwnd,5)
        user.SetWindowPos(hwnd,0,0,0,0,0,0x43)
        time.sleep(.16)
    if user.GetForegroundWindow()!=hwnd:
        if physical:raise SystemExit("focus changed; stopped without clicking")
        if not tried:
            print("Dora HWND",hwnd,"previous foreground",previous,flush=True)
            tried=True
        caller=ct.windll.kernel32.GetCurrentThreadId()
        front=user.GetWindowThreadProcessId(user.GetForegroundWindow(),None)
        attached=front and front!=caller and user.AttachThreadInput(caller,front,True)
        try:
            user.ShowWindow(hwnd,5)
            user.BringWindowToTop(hwnd)
            user.SetForegroundWindow(hwnd)
        finally:
            if attached:user.AttachThreadInput(caller,front,False)
        time.sleep(.15)
    if user.GetForegroundWindow()!=hwnd:
        # SDL receives ordinary client-coordinate pointer messages even on a non-interactive host.
        point=x | (y << 16)
        user.PostMessageW(hwnd,0x200,0,point);time.sleep(.12)
        user.PostMessageW(hwnd,0x201,1,point);time.sleep(.10);user.PostMessageW(hwnd,0x202,0,point)
        time.sleep(.12);user.PostMessageW(hwnd,0x200,0,320|(260<<16))
        last=step;print(step,x,y,"SDL client messages; OS foreground unavailable",flush=True)
        continue
    pos=wt.POINT(x,y)
    user.ClientToScreen(hwnd,ct.byref(pos))
    user.SetCursorPos(pos.x,pos.y)
    time.sleep(.15)
    under=user.WindowFromPoint(pos)
    if not user.IsWindowVisible(hwnd):continue
    if user.GetAncestor(under,2)!=hwnd or user.GetForegroundWindow()!=hwnd:
        observed=wt.POINT()
        user.GetCursorPos(ct.byref(observed))
        print("requested screen",pos.x,pos.y,"actual",observed.x,observed.y,"target",hwnd,"under",under,"root",user.GetAncestor(under,2),"fg",user.GetForegroundWindow(),flush=True)
        raise SystemExit("cursor target outside owned client")
    physical=True
    user.mouse_event(2,0,0,0,0)
    time.sleep(.09)
    user.mouse_event(4,0,0,0,0)
    # Leave the cursor on neutral world pixels so subsequent keyboard camera tests own focus.
    if user.GetForegroundWindow()==hwnd:
        area=wt.RECT();user.GetClientRect(hwnd,ct.byref(area))
        park=wt.POINT(area.right//2,area.bottom//2)
        user.ClientToScreen(hwnd,ct.byref(park));user.SetCursorPos(park.x,park.y)
    last=step
    print(step,x,y,"foreground click",flush=True)
if last==3:
    # Keep focus through the SDL frame that consumes the final mouse-up.
    deadline=time.monotonic()+15
    while time.monotonic()<deadline and not req.with_name('result.log').exists():
        time.sleep(.04)
if last and user.GetForegroundWindow()==window():
    user.SetCursorPos(origin.x,origin.y)
    if previous and user.IsWindow(previous):user.SetForegroundWindow(previous)
