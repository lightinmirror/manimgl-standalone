@echo off
setlocal
cd /d "%~dp0"
if not defined VCToolsInstallDir call "%ProgramFiles(x86)%\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" || exit /b 1
cl /nologo /O2 /MT /W3 /D_CRT_SECURE_NO_WARNINGS host.c lab\python\libs\python312.lib /Folab\host.obj /Feruntime\manimgl.exe
exit /b %errorlevel%
