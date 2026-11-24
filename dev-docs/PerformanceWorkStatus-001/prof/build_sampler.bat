@echo off
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul
cd /d "%~dp0"
cl /nologo /O2 /EHsc /std:c++20 /W4 sampler.cpp /Fe:sampler.exe || exit /b 1
echo SAMPLER_OK
