<#
.SYNOPSIS
    Validates a Vietnam 2026 payroll CSV and runs the BHXH/PIT payroll engine.
.DESCRIPTION
    Orchestrates Node.js schema/minimum-wage validation and Python 3.12 batch payroll
    calculation to produce JSON, CSV, and ND 30/2020 HTML summary reports.
.PARAMETER InputCsv
    Path to the input payroll CSV file. Defaults to templates\sample_payroll.csv.
.PARAMETER OutDir
    Output directory for generated reports. Defaults to output.
.PARAMETER RefSalary
    Reference salary (muc tham chieu) in VND. Defaults to 2340000.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $false)]
    [string]$InputCsv,

    [Parameter(Mandatory = $false)]
    [string]$OutDir,

    [Parameter(Mandatory = $false)]
    [int]$RefSalary = 2340000
)

$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = Split-Path -Parent $ScriptDir

if (-not $InputCsv) {
    $InputCsv = Join-Path $RepoRoot "templates\sample_payroll.csv"
}
if (-not $OutDir) {
    $OutDir = Join-Path $RepoRoot "output"
}

Write-Host "[1/2] Validating payroll CSV: $InputCsv"
& node (Join-Path $ScriptDir "payroll_validator.js") $InputCsv
if ($LASTEXITCODE -ne 0) {
    throw "Payroll CSV validation failed with exit code $LASTEXITCODE."
}

$PythonCmd = Get-Command python -ErrorAction SilentlyContinue
if (-not $PythonCmd) {
    throw "Python 3.12+ executable ('python') not found in PATH."
}

Write-Host "[2/2] Running 2026 BHXH & 5-Bracket PIT payroll engine -> $OutDir"
& $PythonCmd.Source (Join-Path $ScriptDir "payroll_engine.py") `
    --input $InputCsv `
    --out-dir $OutDir `
    --ref-salary $RefSalary

if ($LASTEXITCODE -ne 0) {
    throw "Payroll engine failed with exit code $LASTEXITCODE."
}
