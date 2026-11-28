@echo off
rem Release build of bench.exe against the working-tree headers.
rem The validator is the only prebuilt input (it needs re2 and utf8proc).
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul 2>nul
cd /d "%~dp0"
set W=E:\projects\limbo\gyldan-wz
set VALIDATOR=%W%\gyldan-shared\build\release-Windows\d\gyldan-validator\Release\gyldan_validator.lib
set INC=
for %%d in (shared engine core base bigint query key-encoding object-table store radix-map generations bplus-tree grow-list json validator files log catalog journal mapped) do call set INC=%%INC%% /I %W%\gyldan-%%d\include
set INC=%INC% /I %W%\gyldan-base\platforms\x86_64-msvc
set INC=%INC% /external:I %W%\gyldan-core\include\gyldan\core\generated /external:I %W%\gyldan-core\include\gyldan\core\generated\cpp /external:W0
if not exist obj mkdir obj
cl /nologo /std:c++latest /EHsc /O2 /Ob2 /DNDEBUG /DWIN32 /D_WINDOWS /DGYLDAN_VALIDATOR_STATIC /DNOMINMAX /DWIN32_LEAN_AND_MEAN /D_WIN32_WINNT=0x0A00 /MD /bigobj /permissive- /Zc:__cplusplus /Zc:preprocessor %INC% bench.cpp %W%\gyldan-core\include\gyldan\core\generated\cpp\foundation.cpp %W%\gyldan-files\platform\windows\native_operations.cpp /Fe:bench.exe /Fo:obj\ /link /machine:x64 %VALIDATOR% bcrypt.lib onecore.lib > build.log 2>&1
echo exit %errorlevel% >> build.log
