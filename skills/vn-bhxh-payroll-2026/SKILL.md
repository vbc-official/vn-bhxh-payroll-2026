---
name: vn-bhxh-payroll-2026
description: >
  Use when calculating Vietnam 2026 payroll, BHXH, BHYT, BHTN, Trade Union (KPCD),
  or 5-bracket Personal Income Tax (Thue TNCN 5 bac), validating payroll CSVs against
  regional minimum wages, or generating gross-to-net payslips and ND 30/2020 HTML
  summary reports with zero external dependencies.
---

# Vietnam BHXH & 5-Bracket PIT Payroll Engine (2026)

Calculates statutory social insurance (BHXH, BHYT, BHTN), Trade Union fee (KPCD), and 2026 5-bracket Personal Income Tax (PIT / Thue TNCN) for single employees or batch CSV payrolls, with regional minimum wage compliance checks and ND 30/2020 HTML summary reports.

## When to Use

- Computing gross-to-net salary, employer total cost, BHXH/BHYT/BHTN/KPCD splits, and 2026 5-bracket PIT in Vietnam.
- Processing batch payroll CSV files into JSON, CSV, and ND 30/2020 formatted HTML summary reports.
- Validating payroll CSV schemas and checking salary compliance against Vietnam regional minimum wages (Regions I, II, III, IV).
- Verifying statutory caps: 20x reference salary (`muc tham chieu` / `luong co so`, default `2,340,000` VND -> `46,800,000` VND) for BHXH/BHYT and 20x regional minimum wage for BHTN.

## Statutory Rules (2026 Baseline)

1. **Insurance & Trade Union Rates**:
   - **BHXH**: Employer `17.5%`, Employee `8.0%` (capped at 20x reference salary).
   - **BHYT**: Employer `3.0%`, Employee `1.5%` (capped at 20x reference salary).
   - **BHTN**: Employer `1.0%`, Employee `1.0%` (capped at 20x regional minimum wage).
   - **KPCD (Trade Union)**: Employer `2.0%`, Employee `0.0%` (on BHXH-eligible salary base).
   - **Totals**: Employer `23.5%` (`21.5%` insurance + `2.0%` KPCD), Employee `10.5%`.
2. **2026 5-Bracket PIT (`Thue TNCN 5 bac`)**:
   - **Personal deduction**: `15,500,000` VND/month.
   - **Dependent deduction**: `6,200,000` VND/month per registered dependent.
   - **Progressive brackets on monthly taxable income**:
     - `0` to `10,000,000` VND: `5%`
     - `> 10,000,000` to `30,000,000` VND: `10%` (quick deduction `500,000` VND)
     - `> 30,000,000` to `60,000,000` VND: `20%` (quick deduction `3,500,000` VND)
     - `> 60,000,000` to `100,000,000` VND: `30%` (quick deduction `9,500,000` VND)
     - `> 100,000,000` VND: `35%` (quick deduction `14,500,000` VND)

See [references/bhxh-rates-2026.md](references/bhxh-rates-2026.md) and [references/pit-5-brackets-2026.md](references/pit-5-brackets-2026.md) for full statutory tables, formulas, and configurable overrides.

## Workflow

1. **Validate input CSV**:
   Run `node scripts/payroll_validator.js templates/sample_payroll.csv` to verify required columns, numeric ranges, region codes (`I`, `II`, `III`, `IV`), and regional minimum wage compliance.
2. **Compute batch payroll & reports**:
   Run `python scripts/payroll_engine.py --input templates/sample_payroll.csv --out-dir output/` to generate `payroll_results.json`, `payroll_results.csv`, and `payroll_summary_nd30.html`.
3. **Verify single-employee calculations**:
   Run `node scripts/bhxh_calculator.ts --gross 35000000 --dependents 1 --region I` (Node 26 native TypeScript) or `python scripts/payroll_engine.py --gross 35000000 --dependents 1 --region I`.
4. **Cross-platform automation**:
   Use `scripts/run_payroll.sh` on POSIX systems or `scripts/Invoke-Payroll2026.ps1` on Windows PowerShell.
