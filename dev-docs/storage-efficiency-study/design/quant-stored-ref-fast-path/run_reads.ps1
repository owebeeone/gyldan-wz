param([int]$rows = 7000, [int]$reps = 5, [string]$variants = "before,A,AB,ABC,beforeU,AU", [int]$reads = 20000, [int]$rounds = 5)
# Interleaved reader-context runs of every variant against one pristine database.
$d = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $d
$out = "$d\results\reads_$rows.txt"
foreach ($rep in 1..$reps) {
    foreach ($v in $variants.Split(",")) {
        $line = & ".\bench2_$v.exe" read "$d\dbs\db_$rows" $rows $reads $rounds 2>&1
        "$v rep$rep :: $($line -join ' | ')" | Out-File -Append -Encoding utf8 $out
    }
}
"DONE" | Out-File -Append -Encoding utf8 $out
