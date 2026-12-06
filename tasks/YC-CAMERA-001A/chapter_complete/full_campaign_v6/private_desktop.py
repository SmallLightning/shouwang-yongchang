"""Run the input exercise on a separate non-interactive Windows desktop. Never switches desktops."""
import ctypes as ct
from ctypes import wintypes as wt
import os, subprocess, sys, uuid
from pathlib import Path
u,k=ct.windll.user32,ct.windll.kernel32
name='YCReview'+uuid.uuid4().hex
u.CreateDesktopW.argtypes=[wt.LPCWSTR,wt.LPCWSTR,ct.c_void_p,wt.DWORD,wt.DWORD,ct.c_void_p]
u.CreateDesktopW.restype=wt.HANDLE
desk=u.CreateDesktopW(name,None,None,0,0x01ff,None)
if not desk:raise ct.WinError()
class SI(ct.Structure):
    _fields_=[('cb',wt.DWORD),('reserved',wt.LPWSTR),('desktop',wt.LPWSTR),('title',wt.LPWSTR)]+[(f,wt.DWORD) for f in ('x','y','w','h','charsx','charsy','fill','flags')]+[('show',wt.WORD),('reserved2',wt.WORD),('extra',ct.c_void_p),('input',wt.HANDLE),('output',wt.HANDLE),('error',wt.HANDLE)]
class PI(ct.Structure):
    _fields_=[('process',wt.HANDLE),('thread',wt.HANDLE),('pid',wt.DWORD),('tid',wt.DWORD)]
start=SI();start.cb=ct.sizeof(start);start.desktop=name
p=PI()
args=[sys.executable,'-B',str(Path(__file__).with_name('window_playtest.py')),*sys.argv[1:]]
if sys.argv[1]=='--run':
    args=['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',str(Path(__file__).with_name('run.ps1')),'-Mode',sys.argv[2],*sys.argv[3:]]
elif sys.argv[1]=='--script':
    args=['pwsh.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',str(Path(sys.argv[2]).resolve(strict=True)),*sys.argv[3:]]
cmd=ct.create_unicode_buffer(subprocess.list2cmdline(args))
os.environ['YC_PRIVATE_DESKTOP']=name
k.CreateProcessW.argtypes=[wt.LPCWSTR,wt.LPWSTR,ct.c_void_p,ct.c_void_p,wt.BOOL,wt.DWORD,ct.c_void_p,wt.LPCWSTR,ct.POINTER(SI),ct.POINTER(PI)]
if not k.CreateProcessW(None,cmd,None,None,False,0x08000000,None,str(Path(__file__).resolve().parent),ct.byref(start),ct.byref(p)):raise ct.WinError()
k.WaitForSingleObject.argtypes=[wt.HANDLE,wt.DWORD];k.WaitForSingleObject(p.process,0xffffffff)
code=wt.DWORD();k.GetExitCodeProcess.argtypes=[wt.HANDLE,ct.POINTER(wt.DWORD)];k.GetExitCodeProcess(p.process,ct.byref(code))
k.CloseHandle.argtypes=[wt.HANDLE];k.CloseHandle(p.thread);k.CloseHandle(p.process);u.CloseDesktop.argtypes=[wt.HANDLE];u.CloseDesktop(desk)
print('Private desktop input driver exit',code.value);sys.exit(code.value)
