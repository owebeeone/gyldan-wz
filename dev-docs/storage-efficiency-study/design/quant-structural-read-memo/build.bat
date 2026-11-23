@echo off
rem Builds one bench variant. Workspace headers are only read; outputs stay here.
rem usage: build.bat NAME OVERLAY(0/1) [extra cl flags...]
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul
cd /d "%~dp0"
set W=E:\projects\limbo\gyldan-wz
set QSR=E:\projects\limbo\gyldan-wz\dev-docs\storage-efficiency-study\design\quant-stored-ref-fast-path
set INC=/I inc /I %QSR%\qsrinc
for %%r in (base bigint store generations files catalog log mapped radix-map object-table bplus-tree grow-list key-encoding validator query core engine) do call set INC=%%INC%% /I %W%\gyldan-%%r\include
set INC=%INC% /I %W%\gyldan-base\platforms\x86_64-msvc
set FLAGS=/nologo /O2 /Ob2 /DNDEBUG /std:c++latest /EHsc /bigobj /permissive- /Zc:__cplusplus /Zc:preprocessor /MD /DNOMINMAX /DWIN32_LEAN_AND_MEAN /D_WIN32_WINNT=0x0A00
if not exist native_operations.obj (
  cl %FLAGS% %INC% /c %W%\gyldan-files\platform\windows\native_operations.cpp /Fo:native_operations.obj || exit /b 1
)
set V=%1
set OVL=%2
set EXTRA=%3 %4 %5 %6 %7 %8 %9
set PRE=
if "%OVL%"=="1" set PRE=/I overlay
if "%OVL%"=="2" set PRE=/I overlay /I %QSR%\overlay
if "%OVL%"=="3" set PRE=/I %QSR%\overlay
cl %FLAGS% %EXTRA% %PRE% %INC% bench.cpp native_operations.obj /Fe:bench_%V%.exe /Fo:bench_%V%.obj bcrypt.lib onecore.lib || exit /b 1
del bench_%V%.obj
