param([int]$rows = 7000, [int]$reps = 4, [string]$variants = "before,A,AB,ABC,beforeU,AU", [int]$commits = 150)
# Interleaved writer-context runs; each run works on a fresh copy of the pristine database.
$d = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $d
$out = "$d\results\writes_$rows.txt"
$tmp = "$d\dbs\w_tmp"
foreach ($rep in 1..$reps) {
    foreach ($v in $variants.Split(",")) {
        if (Test-Path $tmp) { cmd /c "rd /s /q `"$tmp`"" }
        Copy-Item "$d\dbs\db_$rows" $tmp -Recurse
        $line = & ".\bench2_$v.exe" write $tmp $rows $commits 2>&1
        "$v rep$rep :: $($line -join ' | ')" | Out-File -Append -Encoding utf8 $out
    }
}
if (Test-Path $tmp) { cmd /c "rd /s /q `"$tmp`"" }
"DONE" | Out-File -Append -Encoding utf8 $out
