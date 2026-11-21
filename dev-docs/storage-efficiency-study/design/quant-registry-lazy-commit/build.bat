@echo off
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul
cd /d E:\projects\limbo\gyldan-wz\dev-docs\storage-efficiency-study\design\quant-registry-lazy-commit
cl /nologo /O2 /std:c++20 /EHsc /MD bench.cpp /Fe:bench.exe
