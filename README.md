# vn-bhxh-payroll-2026

Zero-dependency Vietnam 2026 Payroll, Social Insurance (BHXH, BHYT, BHTN), Trade Union (KPCD), and 5-Bracket Personal Income Tax (Thue TNCN 5 bac) engine.

## Features

- **Statutory 2026 Insurance & Trade Union Rates**:
  - BHXH: Employer `17.5%`, Employee `8.0%` (capped at 20x reference salary, default `2,340,000` VND -> `46,800,000` VND cap).
  - BHYT: Employer `3.0%`, Employee `1.5%` (capped at 20x reference salary).
  - BHTN: Employer `1.0%`, Employee `1.0%` (capped at 20x regional minimum wage for Regions I, II, III, IV).
  - KPCD (Trade Union): Employer `2.0%` on BHXH-contributing salary base.
- **2026 5-Bracket PIT (`Thue TNCN 5 bac`)**:
  - Personal deduction: `15,500,000` VND/month.
  - Dependent deduction: `6,200,000` VND/month per dependent.
  - Progressive brackets: `5%`, `10%`, `20%`, `30%`, `35%`.
- **Batch CSV Processing & ND 30/2020 Reporting**:
  - Validates payroll CSV schema and regional minimum wage compliance.
  - Outputs JSON, CSV, and ND 30/2020 formatted HTML summary reports.
- **Zero External Dependencies**:
  - Pure Python 3.12 stdlib, Node.js v26 (ESM + native TypeScript), POSIX Bash, and Windows PowerShell.

## Repository Structure

- `scripts/payroll_engine.py`: Batch CSV and single-employee gross-to-net calculator with JSON, CSV, and ND 30/2020 HTML report generation.
- `scripts/bhxh_calculator.ts`: Node 26 native TypeScript CLI for single-employee and batch BHXH/PIT verification.
- `scripts/payroll_validator.js`: Node.js CLI validating payroll CSV schema and regional minimum wage compliance.
- `scripts/run_payroll.sh`: POSIX Bash runner orchestrating validation and payroll generation.
- `scripts/Invoke-Payroll2026.ps1`: Windows PowerShell runner orchestrating validation and payroll generation.
- `templates/sample_payroll.csv`: Synthetic sample payroll dataset.
- `templates/payroll-summary-nd30.html`: ND 30/2020 administrative HTML report template.
- `references/bhxh-rates-2026.md`: Statutory insurance rates and salary cap specifications.
- `references/pit-5-brackets-2026.md`: 2026 5-bracket PIT schedule and formulas.

## Quick Start

### 1. Validate Payroll CSV

```bash
node scripts/payroll_validator.js templates/sample_payroll.csv
```

### 2. Run Batch Payroll Engine

```bash
python scripts/payroll_engine.py --input templates/sample_payroll.csv --out-dir output
```

### 3. Single-Employee Verification (TypeScript / Node 26)

```bash
node scripts/bhxh_calculator.ts --gross 35000000 --dependents 1 --region I
```

### 4. End-to-End Runners

On POSIX (Linux/macOS/Git Bash):

```bash
bash scripts/run_payroll.sh templates/sample_payroll.csv output
```

On Windows PowerShell:

```powershell
.\scripts\Invoke-Payroll2026.ps1 -InputCsv .\templates\sample_payroll.csv -OutDir .\output
```

## License

MIT License. Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
