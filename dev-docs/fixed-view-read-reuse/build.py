from pathlib import Path
import shutil
import subprocess
import sys

root = Path(__file__).resolve().parent
src = Path("C:/Users/gianni/scratch/read-paths-b76cb70e/src")
overlay = root / "src"
if not overlay.exists():
    shutil.copytree(src / "gyldan-shared-py", overlay)
header = overlay / "native/core_provider.h"
original = (src / "gyldan-shared-py/native/core_provider.h").read_text(encoding="utf-8")
needle = '        if (op == "read_committed_page") {'
assert original.count(needle) == 1
operation = r'''
        if (op == "scratch_fixed_read_token") {
            c::require_outside_migration_callback();
            const auto view = [&] {
                ReleasedGil released;
                const CommittedReadLease lease(*owner, *bound);
                core_require_callback_free(lease.snapshot());
                return lease.snapshot().view_identity();
            }();
            return core_token(view, CoreReadingMode::transient);
        }
'''
header.write_text(original.replace(needle, operation + needle), encoding="utf-8")
cm = Path("C:/Users/gianni/.gci/venv/Lib/site-packages/cmake/data/bin/cmake.exe")
deps = Path("C:/Users/gianni/scratch/checked-context-20261119/owner/build/_deps")
build = root / "b"
subprocess.run([cm, "-S", overlay, "-B", build, "-G", "Visual Studio 17 2022", "-A", "x64",
                "-DGYLDAN_DEPENDENCY_ROOT=" + str(src), "-DPython3_EXECUTABLE=" + sys.executable,
                *["-DFETCHCONTENT_SOURCE_DIR_"+name.upper()+"="+str(deps/(name+"-src"))
                  for name in ("nlohmann_json","utf8proc","re2")]], check=True)
subprocess.run([cm, "--build", build, "--config", "Release", "--parallel", "8", "--target", "_native"], check=True)
stage = root / "package/gyldan_shared"
shutil.copytree(overlay / "src/gyldan_shared", stage, dirs_exist_ok=True)
shutil.copy2(build / "Release/_native.pyd", stage / "_native.pyd")
