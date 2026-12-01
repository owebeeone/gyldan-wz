# Fixed-view typed read probe

The sources and outputs here are copied from the local Windows scratch run. Both timing arms used the same instrumented x64 Release native extension. Only the candidate arm installed the process-local Python hooks and invoked the added native operation. The native build did not use the experimental little-endian layout. The test database was created afresh in each of 12 workers, and each worker used one fixed handle with warmed typed wrappers and scalar readings. It ran nine passes per arm per operation, alternating arm order. Each candidate pass included view admission and teardown. The experiment compared both field values and row order after each pass.

The earliest successful build and package are available locally at `C:/Users/gianni/scratch/fixed-view-probe-0a76b7bc`. The archived build script uses the standard-endian snapshot of the pinned member sources at `C:/Users/gianni/scratch/read-paths-b76cb70e/src`, Visual Studio Build Tools and the existing local CMake dependency sources. The linked binary is identified by SHA-256 in the raw results and summary. Build artifacts stay in scratch.

Run in PowerShell with the matching pinned Python packages on the import path:

```powershell
$probe = 'C:/Users/gianni/scratch/fixed-view-probe-0a76b7bc'
$memberSources = 'C:/Users/gianni/scratch/read-paths-b76cb70e/src'
$python = 'C:/Users/gianni/scratch/schema-reuse-9c85365d/env/Scripts/python.exe'
$env:PYTHONPATH = "$probe/package;$memberSources/gyldan-python/src;$memberSources/gyldan-core-py/src"
$env:ASTICHI_LOWER_ENGINE = 'python'
& $python -B "$probe/qualify.py" semantics
& $python -B "$probe/reference_laziness.py"
& $python -B "$probe/summarize.py"
& $python -B "$probe/lifecycle_admission.py"
```

To rerun timings, invoke `qualify.py` with each worker number from 0 to 11 and write each JSON result in order to a fresh `timings.jsonl`. Timing and semantics are separate runs. `regressions.log` is from eight existing tests against the scratch extension via their normal public entry points. The instrumented comparisons in `qualify.py semantics` and `reference_laziness.py` verify the specific fast path and its fallbacks.

## Remediation evidence

The remediation added three files and preserved the ten scratch sources and outputs listed in the [remediation plan](../FixedViewReadReuse-RemPlan.md). `admission.py` is the corrected scope entry. An expected lifecycle rejection now declines the optimization rather than raising at entry. It reuses the read hooks in `fixed_probe.py`. `lifecycle_admission.py` compares failing reads in three arms: ordinary, the original `fixed_probe.batch` scope and the corrected scope. It covers four reads: unknown attribute, known field, point get and typed scan. Each read ran after a close before entry, after a close inside the scope and with a simulated inherited session. A simulated close after the session guard checks entry alone. Windows has no fork. Changing the session's recorded process ID simulates inheritance. Replacing the session guard for one entry simulates a close that completes after it. The script then reruns `qualify.py semantics`, external publication and `reference_laziness.py` with the corrected scope. It asserts that the results equal `semantic-results.json` and `reference-results.json`. Its output, `lifecycle-results.json`, was produced with the same extension as the timings. The extension hash is recorded in that file.

The timings, their summary and the code that produced them are byte-identical to the reviewed revision `6083601`. All timed candidate passes were admitted, so none reached the corrected branch.
