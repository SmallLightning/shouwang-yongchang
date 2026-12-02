@echo off
setlocal
cd /d "%~dp0"
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvars64.bat" >nul
if errorlevel 1 exit /b 1
cl /nologo /EHsc /O2 /std:c++17 ProcessAudio.cpp /link mmdevapi.lib ole32.lib runtimeobject.lib