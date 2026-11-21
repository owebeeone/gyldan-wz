@echo off
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul
cd /d "%~dp0"
cl /nologo /O2 /DNDEBUG /std:c++latest /EHsc /I E:\projects\limbo\gyldan-wz\gyldan-base\include crc_bench.cpp /Fe:crc_bench.exe
