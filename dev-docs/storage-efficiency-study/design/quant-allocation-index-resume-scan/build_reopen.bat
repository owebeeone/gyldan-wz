@echo off
rem usage: build.bat 0|1   (QAI_RESUME; production mapped/shared assembly; scratch output only)
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul 2>nul
cd /d "%~dp0"
set W=E:\projects\limbo\gyldan-wz
set INC=/I %~dp0ov /I %~dp0common
for %%d in (base bigint bplus-tree catalog core engine files generations grow-list journal key-encoding log mapped memory object-table query radix-map shared store testing validator) do call set INC=%%INC%% /I %W%\gyldan-%%d\include
set INC=%INC% /I %W%\gyldan-base\platforms\x86_64-msvc
set INC=%INC% /I %W%\gyldan-core\include\gyldan\core\generated /I %W%\gyldan-core\include\gyldan\core\generated\cpp
if not exist objr%1 mkdir objr%1
cl /nologo /std:c++latest /EHsc /O2 /DNDEBUG /DGYLDAN_VALIDATOR_STATIC /DQAI_RESUME=%1 /DNOMINMAX /DWIN32_LEAN_AND_MEAN /D_WIN32_WINNT=0x0A00 /MD /bigobj /permissive- /Zc:__cplusplus /Zc:preprocessor %INC% reopen.cpp %W%\gyldan-core\include\gyldan\core\generated\cpp\foundation.cpp %W%\gyldan-files\platform\windows\native_operations.cpp /Fe:reopen%1.exe /Fo:objr%1\ /link %W%\gyldan-engine\build\round6-engine-msvc\d\gyldan-validator\Release\gyldan_validator.lib onecore.lib bcrypt.lib > buildr%1.log 2>&1
echo exit %errorlevel% >> buildr%1.log
