param([Parameter(ValueFromRemainingArguments = $true)][string[]]$DjangoArgs)
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
if (Test-Path '.env') {
    Get-Content -LiteralPath '.env' | ForEach-Object {
        if ($_ -match '^([A-Z_]+)=(.*)$') {
            [Environment]::SetEnvironmentVariable($matches[1], $matches[2], 'Process')
        }
    }
}
if (-not $DjangoArgs) { $DjangoArgs = @('runserver', '127.0.0.1:8000') }
& '.\.venv\Scripts\python.exe' manage.py @DjangoArgs
exit $LASTEXITCODE
