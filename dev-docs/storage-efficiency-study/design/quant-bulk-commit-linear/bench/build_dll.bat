@echo off
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul 2>nul
cd /d %~dp0
cl /nologo /O2 /std:c++latest /EHsc /MD /LD oplog_dll.cpp /Fe:oplog_dll.dll >build_dll.log 2>&1
type build_dll.log
