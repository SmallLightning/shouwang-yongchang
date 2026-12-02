"""Short guarded Windows input rehearsal. Input is sent only to the isolated game's foreground HWND."""
import csv,ctypes,ctypes.wintypes as wt,subprocess,time
from pathlib import Path
r=Path(__file__).resolve().parent
u=ctypes.windll.user32;k=ctypes.windll.kernel32
k.OpenProcess.restype=wt.HANDLE
k.QueryFullProcessImageNameW.argtypes=[wt.HANDLE,wt.DWORD,wt.LPWSTR,ctypes.POINTER(wt.DWORD)]
k.CloseHandle.argtypes=[wt.HANDLE]
start=time.time();cmd=['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',str(r/'run.ps1'),'inputLive']
proc=subprocess.Popen(cmd)
def own():
 h=u.GetForegroundWindow();pid=wt.DWORD();u.GetWindowThreadProcessId(h,ctypes.byref(pid))
 ph=k.OpenProcess(0x1000,False,pid.value)
 if not ph:return False
 try:
  buf=ctypes.create_unicode_buffer(2048);size=wt.DWORD(len(buf))
  return bool(k.QueryFullProcessImageNameW(ph,0,buf,ctypes.byref(size))) and Path(buf.value).resolve()==(r/'_runtime/inputLive/Dora.exe').resolve()
 finally:k.CloseHandle(ph)
def ensure():
 if not own():raise RuntimeError('The foreground is owned by another window. No further input sent.')
def move(dx,dy):
 ensure();u.mouse_event(1,dx,dy,0,0)
def key(v,down):
 ensure();u.keybd_event(0x10 if v==0xA0 else v,0x2A if v==0xA0 else u.MapVirtualKeyW(v,0),0 if down else 2,0)
def mouse(code,data=0):
 ensure();u.mouse_event(code,0,0,data,0)
def main():
 end=time.monotonic()+14;activated=False
 while time.monotonic()<end:
  f=next((p for p in (r/'evidence').glob('inputLive-*/ready.txt') if p.stat().st_mtime>=start-.2),None)
  if f and not own() and not activated:
   activated=True
   # Request focus for this specific user-authorized preview. Respect a Windows denial.
   command="$p=Get-Process Dora -ea SilentlyContinue|Where-Object {$_.Path -eq '"+str(r/'_runtime/inputLive/Dora.exe').replace("'","''")+"'}|select -First 1;if($p){(New-Object -ComObject WScript.Shell).AppActivate($p.Id)|Out-Null}"
   subprocess.run(['powershell.exe','-NoProfile','-Command',command],check=False)
  if f and own():break
  time.sleep(.15)
 else:raise RuntimeError('No matching foreground window')
 pt=wt.POINT();u.GetCursorPos(ctypes.byref(pt));h=u.GetForegroundWindow();rect=wt.RECT();u.GetWindowRect(h,ctypes.byref(rect))
 try:
  ensure();u.SetCursorPos((rect.left+rect.right)//2,(rect.top+rect.bottom)//2)
  time.sleep(.4)
  mouse(8)
  for _ in range(8):move(10,-2);time.sleep(.055)
  mouse(16);mouse(0x800,120);time.sleep(.28)
  key(0x57,True);time.sleep(.65);key(0x57,False);key(0xA0,True);time.sleep(.10);key(0x57,True);time.sleep(1.7);key(0x57,False);key(0xA0,False)
  time.sleep(.6)
 finally:
  if own():
   mouse(16);key(0xA0,False);key(0x57,False);u.SetCursorPos(pt.x,pt.y)
 proc.wait(timeout=35)
 data=list(csv.DictReader((f.parent/'input.csv').open()))
 def span(k):return max(float(x[k]) for x in data)-min(float(x[k]) for x in data)
 assert any(x['running']=='true' and x['clip']=='Run' for x in data)
 assert span('yaw')>.15 and span('pitch')>.005 and span('distance')>.12 and span('foot_z')+.0+span('foot_x')>1
 (f.parent/'foreground.txt').write_text('Foreground PID matched the isolated executable before input. Windows synthesized right drag, wheel, W, left shift. Native Dora yaw/pitch/distance/feet/Run changed. This is an automated operator trace.',encoding='utf-8')
 print(f.parent.name,'native Windows input verified')
if __name__=='__main__':main()
