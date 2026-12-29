@echo off
setlocal
cd /d "%~dp0"
if not defined VCToolsInstallDir call "%ProgramFiles(x86)%\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" || exit /b 1
rc /nologo /fo lab\core.res lab\core.rc || exit /b 1
cl /nologo /O2 /MT /W3 /EHsc /c mf.cpp /Folab\mf.obj || exit /b 1
cl /nologo /O2 /MT /W3 onefile.c lab\mf.obj lab\core.res /Folab\onefile.obj /Felab\stub.exe /link mfplat.lib mfreadwrite.lib mfuuid.lib ole32.lib delayimp.lib /delayload:mfplat.dll /delayload:mfreadwrite.dll
exit /b %errorlevel%
