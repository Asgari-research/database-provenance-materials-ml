param(
  [Parameter(Mandatory=$true)][string]$DataRoot,
  [string]$OutputRoot = ".\runs\publication_recompute",
  [int]$Workers = 1
)
$ErrorActionPreference = "Stop"
$repo = Split-Path -Parent $PSScriptRoot
& python (Join-Path $repo "database_imprint_pipeline.py") --data-root $DataRoot --output-root $OutputRoot --save-mode thorough --ram-mode light --comprehensive-level publication --random-seed 42 --n-jobs $Workers --export-pdf
if ($LASTEXITCODE -ne 0) { throw "Scientific pipeline failed (exit $LASTEXITCODE). Check the latest log in the output directory." }
