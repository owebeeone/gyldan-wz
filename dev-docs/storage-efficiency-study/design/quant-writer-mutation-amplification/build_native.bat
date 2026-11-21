@echo off
rem usage: build_native.bat ov_base|ov_patch   (production mapped/shared assembly; scratch output only)
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul 2>nul
cd /d "%~dp0"
set W=E:\projects\limbo\gyldan-wz
set INC=/I %~dp0%1 /I %~dp0common
for %%d in (base bigint bplus-tree catalog core engine files generations grow-list journal key-encoding log mapped memory object-table query radix-map shared store testing validator) do call set INC=%%INC%% /I %W%\gyldan-%%d\include
set INC=%INC% /I %W%\gyldan-base\platforms\x86_64-msvc
set INC=%INC% /I %W%\gyldan-core\include\gyldan\core\generated /I %W%\gyldan-core\include\gyldan\core\generated\cpp
if not exist objn_%1 mkdir objn_%1
cl /nologo /std:c++latest /EHsc /O2 /DNDEBUG /DGYLDAN_VALIDATOR_STATIC /DQWM_NATIVE /DNOMINMAX /DWIN32_LEAN_AND_MEAN /D_WIN32_WINNT=0x0A00 /DQWM_VARIANT=\"%1\" /MD /bigobj /permissive- /Zc:__cplusplus /Zc:preprocessor %INC% bench.cpp %W%\gyldan-core\include\gyldan\core\generated\cpp\foundation.cpp %W%\gyldan-files\platform\windows\native_operations.cpp /Fe:benchn_%1.exe /Fo:objn_%1\ /link %W%\gyldan-engine\build\round6-engine-msvc\d\gyldan-validator\Release\gyldan_validator.lib onecore.lib bcrypt.lib > buildn_%1.log 2>&1
echo exit %errorlevel% >> buildn_%1.log
