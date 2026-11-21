@echo off
rem Compiles the workspace's own generations + mapped test suites into scratch,
rem against original headers (before) or the overlay (after). Workspace untouched.
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul
cd /d "%~dp0"
if not exist tests mkdir tests
set W=E:\projects\limbo\gyldan-wz
set GT=%W%\gyldan-base\build\release-Windows\_deps\googletest-src\googletest
set INC=/I qsrinc /I %W%\gyldan-testing\include /I %GT%\include
for %%r in (base bigint store generations files catalog log mapped radix-map object-table bplus-tree grow-list key-encoding validator query core engine) do call set INC=%%INC%% /I %W%\gyldan-%%r\include
set INC=%INC% /I %W%\gyldan-base\platforms\x86_64-msvc
set FLAGS=/nologo /O2 /DNDEBUG /std:c++latest /EHsc /bigobj /permissive- /Zc:__cplusplus /Zc:preprocessor /MD /DNOMINMAX /DWIN32_LEAN_AND_MEAN /D_WIN32_WINNT=0x0A00
if not exist tests\gtest_all.obj (
  cl %FLAGS% /I %GT% /I %GT%\include /c %GT%\src\gtest-all.cc /Fo:tests\gtest_all.obj || exit /b 1
  cl %FLAGS% /I %GT% /I %GT%\include /c %GT%\src\gtest_main.cc /Fo:tests\gtest_main.obj || exit /b 1
)
set SUITE=%1
set V=%2
set EXTRA=%3 %4 %5 %6
set PRE=
if /I not "%V%"=="before" set PRE=/I overlay
if /I "%SUITE%"=="mapped" (
  set SRC=%W%\gyldan-mapped\tests\mapped_test.cpp %W%\gyldan-mapped\tests\failure_test.cpp %W%\gyldan-mapped\tests\allocation_probe.cpp %W%\gyldan-mapped\tests\checkpoint_certificate_test.cpp %W%\gyldan-mapped\tests\frozen_replay_test.cpp %W%\gyldan-mapped\tests\physical_recovery_test.cpp
  set TINC=/I %W%\gyldan-mapped\tests
)
if /I "%SUITE%"=="generations" (
  set SRC=%W%\gyldan-generations\tests\generation_test.cpp %W%\gyldan-generations\tests\checkpoint_test.cpp %W%\gyldan-generations\tests\allocation_probe.cpp %W%\gyldan-generations\tests\radix_binding.cpp
  set TINC=/I %W%\gyldan-generations\tests
)
if not exist tests\%SUITE%_%V% mkdir tests\%SUITE%_%V%
cl %FLAGS% %EXTRA% %PRE% %TINC% %INC% /MP8 %SRC% native_operations.obj tests\gtest_all.obj tests\gtest_main.obj /Fo:tests\%SUITE%_%V%\ /Fe:tests\%SUITE%_%V%.exe bcrypt.lib onecore.lib || exit /b 1
