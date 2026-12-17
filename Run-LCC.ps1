#requires -Version 5.1
[CmdletBinding()]
param([switch]$Test,[switch]$NoBrowser)
$ErrorActionPreference='Stop'
Push-Location -LiteralPath $PSScriptRoot
try {
    $exe=$null
    foreach ($name in 'py','python3','python') {
        $cmd=Get-Command $name -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
        if (!$cmd) {continue}
        $options=@()
        if ($name -eq 'py') {$options=@('-3')}
        & $cmd.Source @options -c 'import sys;sys.exit(0 if sys.version_info >= (3,10) else 1)' 2>$null
        if ($LASTEXITCODE -eq 0) {$exe=$cmd.Source;break}
    }
    if (!$exe) {throw 'Install Python 3.10 or later from python.org and reopen PowerShell.'}
    if ($Test) {
        & $exe @options -m unittest discover -s tests -v
        if ($LASTEXITCODE -ne 0) {throw 'Tests failed'}
    } else {
        $result=@(& $exe @options etl.py)
        if ($LASTEXITCODE -ne 0) {throw 'ETL failed. Check the error above.'}
        $result
        if (!$NoBrowser) {Invoke-Item -LiteralPath $result[-1]}
    }
} finally {Pop-Location}
