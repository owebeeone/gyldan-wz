@echo off
rem usage: build.bat ov_base|ov_patch   (objects and exe stay in this scratch folder)
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul 2>nul
cd /d "%~dp0"
set W=E:\projects\limbo\gyldan-wz
set INC=/I %~dp0%1 /I %~dp0common
for %%d in (base bigint bplus-tree catalog core engine files generations grow-list journal key-encoding log mapped memory object-table query radix-map shared store testing validator) do call set INC=%%INC%% /I %W%\gyldan-%%d\include
set INC=%INC% /I %W%\gyldan-base\platforms\x86_64-msvc
set INC=%INC% /I %W%\gyldan-core\include\gyldan\core\generated /I %W%\gyldan-core\include\gyldan\core\generated\cpp
if not exist obj_%1 mkdir obj_%1
cl /nologo /std:c++latest /EHsc /O2 /DNDEBUG /DGYLDAN_VALIDATOR_STATIC /MD /bigobj /permissive- /Zc:__cplusplus %INC% bench.cpp %W%\gyldan-core\include\gyldan\core\generated\cpp\foundation.cpp /Fe:bench_%1.exe /Fo:obj_%1\ /link %W%\gyldan-engine\build\round6-engine-msvc\d\gyldan-validator\Release\gyldan_validator.lib > build_%1.log 2>&1
echo exit %errorlevel% >> build_%1.log
