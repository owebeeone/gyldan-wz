@echo off
rem usage: build_tests.bat mapped|generations 0|1
rem Compiles the workspace's own test suites into scratch against the overlay (QAI_RESUME=0/1).
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul
cd /d "%~dp0"
if not exist tests mkdir tests
set W=E:\projects\limbo\gyldan-wz
set GT=%W%\gyldan-base\build\release-Windows\_deps\googletest-src\googletest
set INC=/I %~dp0ov /I %~dp0common /I %W%\gyldan-testing\include /I %GT%\include
for %%r in (base bigint store generations files catalog log mapped radix-map object-table bplus-tree grow-list key-encoding validator query core engine) do call set INC=%%INC%% /I %W%\gyldan-%%r\include
set INC=%INC% /I %W%\gyldan-base\platforms\x86_64-msvc
set FLAGS=/nologo /O2 /DNDEBUG /std:c++latest /EHsc /bigobj /permissive- /Zc:__cplusplus /Zc:preprocessor /MD /DNOMINMAX /DWIN32_LEAN_AND_MEAN /D_WIN32_WINNT=0x0A00
if not exist tests\gtest_all.obj (
  cl %FLAGS% /I %GT% /I %GT%\include /c %GT%\src\gtest-all.cc /Fo:tests\gtest_all.obj || exit /b 1
  cl %FLAGS% /I %GT% /I %GT%\include /c %GT%\src\gtest_main.cc /Fo:tests\gtest_main.obj || exit /b 1
)
if not exist native_operations.obj (
  cl %FLAGS% %INC% /c %W%\gyldan-files\platform\windows\native_operations.cpp /Fo:native_operations.obj || exit /b 1
)
set SUITE=%1
set V=%2
if /I "%SUITE%"=="mapped" (
  set SRC=%W%\gyldan-mapped\tests\mapped_test.cpp %W%\gyldan-mapped\tests\failure_test.cpp %W%\gyldan-mapped\tests\allocation_probe.cpp %W%\gyldan-mapped\tests\checkpoint_certificate_test.cpp %W%\gyldan-mapped\tests\frozen_replay_test.cpp %W%\gyldan-mapped\tests\physical_recovery_test.cpp
  set TINC=/I %W%\gyldan-mapped\tests
)
if /I "%SUITE%"=="generations" (
  set SRC=%W%\gyldan-generations\tests\generation_test.cpp %W%\gyldan-generations\tests\checkpoint_test.cpp %W%\gyldan-generations\tests\allocation_probe.cpp %W%\gyldan-generations\tests\radix_binding.cpp
  set TINC=/I %W%\gyldan-generations\tests
)
if not exist tests\%SUITE%_%V% mkdir tests\%SUITE%_%V%
cl %FLAGS% /DQAI_RESUME=%V% %TINC% %INC% /MP8 %SRC% native_operations.obj tests\gtest_all.obj tests\gtest_main.obj /Fo:tests\%SUITE%_%V%\ /Fe:tests\%SUITE%_%V%.exe bcrypt.lib onecore.lib > tests\build_%SUITE%_%V%.log 2>&1
echo exit %errorlevel% >> tests\build_%SUITE%_%V%.log
