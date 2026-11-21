param([int]$rows = 70000, [int]$reps = 1, [string]$variants = "before,A,AB,ABC,beforeU,AU,cnt0,cntABC", [int]$small = 200, [int]$reads = 20000)
# Runs bench variants interleaved; output to results\timing_<rows>.txt
$d = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $d
$out = "$d\results\timing_$rows.txt"
foreach ($rep in 1..$reps) {
    foreach ($v in $variants.Split(",")) {
        "===== $v rep$rep" | Out-File -Append -Encoding utf8 $out
        & ".\bench_$v.exe" $rows 500 $reads $small "$d\dbs" 5 2>&1 | Out-File -Append -Encoding utf8 $out
        "exit=$LASTEXITCODE" | Out-File -Append -Encoding utf8 $out
    }
}
"DONE" | Out-File -Append -Encoding utf8 $out
