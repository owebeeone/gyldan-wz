@echo off
rem Compiles one gyldan-shared standalone test (production NativeUnitStorage composition)
rem into scratch against original headers (before) or the overlay. Workspace untouched.
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul
cd /d "%~dp0"
if not exist tests mkdir tests
set W=E:\projects\limbo\gyldan-wz
set INC=/I qsrinc /I %W%\gyldan-shared\tests /I %W%\gyldan-core\include\gyldan\core\generated /I %W%\gyldan-core\include\gyldan\core\generated\cpp
for %%r in (base bigint store generations files catalog log mapped radix-map object-table bplus-tree grow-list key-encoding validator query core engine journal memory shared) do call set INC=%%INC%% /I %W%\gyldan-%%r\include
set INC=%INC% /I %W%\gyldan-base\platforms\x86_64-msvc
set FLAGS=/nologo /O2 /DNDEBUG /std:c++latest /EHsc /bigobj /permissive- /Zc:__cplusplus /Zc:preprocessor /MD /DNOMINMAX /DWIN32_LEAN_AND_MEAN /D_WIN32_WINNT=0x0A00 /D_CRT_SECURE_NO_WARNINGS
set T=%1
set V=%2
set EXTRA=%3 %4 %5 %6
set PRE=
if /I not "%V%"=="before" set PRE=/I overlay
if not exist tests\shared_%V% mkdir tests\shared_%V%
if not exist tests\core_foundation.obj (
  cl %FLAGS% %INC% /c %W%\gyldan-core\include\gyldan\core\generated\cpp\foundation.cpp /Fo:tests\core_foundation.obj || exit /b 1
)
cl %FLAGS% %EXTRA% %PRE% %INC% %W%\gyldan-shared\tests\%T%_test.cpp native_operations.obj tests\core_foundation.obj /Fo:tests\shared_%V%\%T%.obj /Fe:tests\shared_%V%\%T%.exe bcrypt.lib onecore.lib || exit /b 1
