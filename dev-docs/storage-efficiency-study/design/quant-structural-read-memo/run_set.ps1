param([int]$rows = 7000, [int]$reps = 2, [string]$variants = "before,ovl0,L,LN,LNR,LNRW,beforeU,LNRWU,ABC,ABCLNRW", [int]$small = 200, [int]$reads = 20000, [string]$tag = "")
# Runs bench variants interleaved (other agents share the CPU); output to results\timing_<rows><tag>.txt
$d = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $d
$out = "$d\results\timing_$rows$tag.txt"
foreach ($rep in 1..$reps) {
    foreach ($v in $variants.Split(",")) {
        "===== $v rep$rep" | Out-File -Append -Encoding utf8 $out
        & ".\bench_$v.exe" $rows 500 $reads $small "$d\dbs" 5 2>&1 | Out-File -Append -Encoding utf8 $out
        "exit=$LASTEXITCODE" | Out-File -Append -Encoding utf8 $out
    }
}
"DONE" | Out-File -Append -Encoding utf8 $out
