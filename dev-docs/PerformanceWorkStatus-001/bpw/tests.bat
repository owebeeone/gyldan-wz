@echo off
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul
set T=E:\projects\limbo\gyldan-wz\gyldan-bplus-tree\build\bpw
if not exist %T%\CMakeCache.txt (
cmake -S E:\projects\limbo\gyldan-wz\gyldan-bplus-tree -B %T% -G "Visual Studio 17 2022" -A x64 -DGYLDAN_DEPENDENCY_ROOT=E:/projects/limbo/gyldan-wz -DFETCHCONTENT_SOURCE_DIR_GOOGLETEST=E:/projects/limbo/gyldan-wz/gyldan-base/build/release-Windows/_deps/googletest-src -DFETCHCONTENT_FULLY_DISCONNECTED=ON || exit /b 1
)
cmake --build %T% --config Debug --target bplus_tests --parallel || exit /b 2
%T%\Debug\bplus_tests.exe --gtest_brief=1 || exit /b 3
cmake --build %T% --config Release --target bplus_tests --parallel || exit /b 4
%T%\Release\bplus_tests.exe --gtest_brief=1 || exit /b 5
echo TESTS_OK
