@echo off
rem Builds bench variants. Workspace headers are only read; outputs stay here.
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul
cd /d "%~dp0"
set W=E:\projects\limbo\gyldan-wz
set INC=/I qsrinc
for %%r in (base bigint store generations files catalog log mapped radix-map object-table bplus-tree grow-list key-encoding validator query core engine) do call set INC=%%INC%% /I %W%\gyldan-%%r\include
set INC=%INC% /I %W%\gyldan-base\platforms\x86_64-msvc
set FLAGS=/nologo /O2 /Ob2 /DNDEBUG /std:c++latest /EHsc /bigobj /permissive- /Zc:__cplusplus /Zc:preprocessor /MD /DNOMINMAX /DWIN32_LEAN_AND_MEAN /D_WIN32_WINNT=0x0A00
if not exist native_operations.obj (
  cl %FLAGS% %INC% /c %W%\gyldan-files\platform\windows\native_operations.cpp /Fo:native_operations.obj || exit /b 1
)
set V=%1
set EXTRA=%2 %3 %4 %5 %6 %7 %8
if "%V%"=="" set V=before
if /I "%V:~0,6%"=="before" (
  cl %FLAGS% %EXTRA% %INC% bench2.cpp native_operations.obj /Fe:bench2_%V%.exe /Fo:bench2_%V%.obj bcrypt.lib onecore.lib || exit /b 1
) else (
  cl %FLAGS% %EXTRA% /I overlay %INC% bench2.cpp native_operations.obj /Fe:bench2_%V%.exe /Fo:bench2_%V%.obj bcrypt.lib onecore.lib || exit /b 1
)
