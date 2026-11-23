@echo off
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul
cd /d "%~dp0"
cl /nologo /O2 /DNDEBUG /std:c++latest /EHsc dedup_bench.cpp /Fe:dedup_bench.exe
