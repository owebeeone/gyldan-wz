@echo off
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul
set D=E:/projects/limbo/gyldan-wz/gyldan-shared-py/build/native/_deps
set B=E:\projects\limbo\gyldan-wz\gyldan-shared-py\build\bpw-prof
if not exist %B%\CMakeCache.txt (
cmake -S E:\projects\limbo\gyldan-wz\gyldan-shared-py -B %B% -G "Visual Studio 17 2022" -A x64 -DPython3_EXECUTABLE=C:/Users/gianni/AppData/Local/Programs/Python/Python313/python.exe -DGYLDAN_DEPENDENCY_ROOT=E:/projects/limbo/gyldan-wz -DFETCHCONTENT_SOURCE_DIR_NLOHMANN_JSON=%D%/nlohmann_json-src -DFETCHCONTENT_SOURCE_DIR_RE2=%D%/re2-src -DFETCHCONTENT_SOURCE_DIR_UTF8PROC=%D%/utf8proc-src -DFETCHCONTENT_FULLY_DISCONNECTED=ON "-DCMAKE_CXX_FLAGS_RELEASE=/O2 /Ob2 /DNDEBUG /Zi" "-DCMAKE_C_FLAGS_RELEASE=/O2 /Ob2 /DNDEBUG /Zi" "-DCMAKE_SHARED_LINKER_FLAGS_RELEASE=/DEBUG /OPT:REF /OPT:ICF" "-DCMAKE_MODULE_LINKER_FLAGS_RELEASE=/DEBUG /OPT:REF /OPT:ICF" || exit /b 1
)
cmake --build %B% --config Release --target _native --parallel || exit /b 2
echo BUILD_OK
