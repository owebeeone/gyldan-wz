@echo off
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul
set W=E:\projects\limbo\gyldan-wz
for %%C in (release debug) do (
  for %%R in (gyldan-engine gyldan-shared gyldan-memory) do (
    cmake --build %W%\%%R\build\%%C-Windows --config %%C --parallel > %~dp0suite-%%R-%%C-build.log 2>&1
    if errorlevel 1 (echo %%R %%C BUILD_FAILED) else (
      ctest --test-dir %W%\%%R\build\%%C-Windows -C %%C --output-on-failure > %~dp0suite-%%R-%%C-test.log 2>&1
      if errorlevel 1 (echo %%R %%C TESTS_FAILED) else (echo %%R %%C ok)
    )
  )
)
echo SUITES_DONE
