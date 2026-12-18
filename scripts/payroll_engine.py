#!/usr/bin/env python3
"""Vietnam 2026 BHXH, BHYT, BHTN, KPCD & 5-Bracket PIT Payroll Engine.

Zero external dependencies (Python 3.12+ standard library only).
"""

from __future__ import annotations

import argparse
import csv
import html
import json
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path
from typing import Any

DEFAULT_REF_SALARY = 2_340_000
PERSONAL_DEDUCTION = 15_500_000
DEPENDENT_DEDUCTION = 6_200_000

REGIONAL_MIN_WAGES: dict[str, int] = {
    "I": 4_960_000,
    "II": 4_410_000,
    "III": 3_860_000,
    "IV": 3_450_000,
}

PIT_BRACKETS_2026: list[tuple[int | None, float, int]] = [
    (10_000_000, 0.05, 0),
    (30_000_000, 0.10, 500_000),
    (60_000_000, 0.20, 3_500_000),
    (100_000_000, 0.30, 9_500_000),
    (None, 0.35, 14_500_000),
]


@dataclass
class PitBracketDetail:
    bracket: int
    rate: float
    taxable_portion: int
    tax_amount: int


@dataclass
class PayrollResult:
    employee_id: str
    full_name: str
    department: str
    region: str
    gross_salary: int
    insurance_base: int
    non_taxable_allowance: int
    dependents: int
    other_deductions: int
    bhxh_bhyt_cap: int
    bhtn_cap: int
    bhxh_bhyt_base: int
    bhtn_base: int
    emp_bhxh: int
    emp_bhyt: int
    emp_bhtn: int
    emp_total_insurance: int
    er_bhxh: int
    er_bhyt: int
    er_bhtn: int
    er_kpcd: int
    er_total_contributions: int
    personal_deduction: int
    dependent_deduction: int
    total_family_deduction: int
    taxable_income: int
    pit: int
    pit_breakdown: list[PitBracketDetail]
    net_salary: int
    employer_total_cost: int


def compute_pit_2026(taxable_income: int) -> tuple[int, list[PitBracketDetail]]:
    """Compute 2026 5-bracket progressive PIT and per-bracket breakdown."""
    if taxable_income <= 0:
        return 0, []

    details: list[PitBracketDetail] = []
    prev_limit = 0
    total_tax = 0

    for idx, (upper, rate, _quick) in enumerate(PIT_BRACKETS_2026, start=1):
        if taxable_income <= prev_limit:
            break
        if upper is None:
            portion = taxable_income - prev_limit
        else:
            portion = min(taxable_income, upper) - prev_limit
        if portion > 0:
            tax_part = round(portion * rate)
            total_tax += tax_part
            details.append(
                PitBracketDetail(
                    bracket=idx,
                    rate=rate,
                    taxable_portion=portion,
                    tax_amount=tax_part,
                )
            )
        if upper is None:
            break
        prev_limit = upper

    return total_tax, details


def calculate_employee_payroll(
    *,
    employee_id: str,
    full_name: str,
    department: str,
    region: str,
    gross_salary: int,
    insurance_base: int | None = None,
    non_taxable_allowance: int = 0,
    dependents: int = 0,
    other_deductions: int = 0,
    ref_salary: int = DEFAULT_REF_SALARY,
    er_bhxh_rate: float = 0.175,
) -> PayrollResult:
    """Calculate statutory 2026 BHXH/BHYT/BHTN/KPCD and 5-bracket PIT for one employee."""
    reg = region.strip().upper()
    if reg not in REGIONAL_MIN_WAGES:
        raise ValueError(f"Unsupported region '{region}'. Must be one of I, II, III, IV.")

    ins_base = gross_salary if insurance_base is None else insurance_base
    bhxh_bhyt_cap = 20 * ref_salary
    bhtn_cap = 20 * REGIONAL_MIN_WAGES[reg]

    bhxh_bhyt_base = min(ins_base, bhxh_bhyt_cap)
    bhtn_base = min(ins_base, bhtn_cap)

    emp_bhxh = round(bhxh_bhyt_base * 0.08)
    emp_bhyt = round(bhxh_bhyt_base * 0.015)
    emp_bhtn = round(bhtn_base * 0.01)
    emp_total_insurance = emp_bhxh + emp_bhyt + emp_bhtn

    er_bhxh = round(bhxh_bhyt_base * er_bhxh_rate)
    er_bhyt = round(bhxh_bhyt_base * 0.03)
    er_bhtn = round(bhtn_base * 0.01)
    er_kpcd = round(bhxh_bhyt_base * 0.02)
    er_total_contributions = er_bhxh + er_bhyt + er_bhtn + er_kpcd

    personal_ded = PERSONAL_DEDUCTION
    dependent_ded = max(0, dependents) * DEPENDENT_DEDUCTION
    total_family_ded = personal_ded + dependent_ded

    gross_taxable = max(0, gross_salary - non_taxable_allowance)
    taxable_income = max(0, gross_taxable - emp_total_insurance - total_family_ded)

    pit, pit_breakdown = compute_pit_2026(taxable_income)
    net_salary = gross_salary - emp_total_insurance - pit - other_deductions
    employer_total_cost = gross_salary + er_total_contributions

    return PayrollResult(
        employee_id=employee_id,
        full_name=full_name,
        department=department,
        region=reg,
        gross_salary=gross_salary,
        insurance_base=ins_base,
        non_taxable_allowance=non_taxable_allowance,
        dependents=dependents,
        other_deductions=other_deductions,
        bhxh_bhyt_cap=bhxh_bhyt_cap,
        bhtn_cap=bhtn_cap,
        bhxh_bhyt_base=bhxh_bhyt_base,
        bhtn_base=bhtn_base,
        emp_bhxh=emp_bhxh,
        emp_bhyt=emp_bhyt,
        emp_bhtn=emp_bhtn,
        emp_total_insurance=emp_total_insurance,
        er_bhxh=er_bhxh,
        er_bhyt=er_bhyt,
        er_bhtn=er_bhtn,
        er_kpcd=er_kpcd,
        er_total_contributions=er_total_contributions,
        personal_deduction=personal_ded,
        dependent_deduction=dependent_ded,
        total_family_deduction=total_family_ded,
        taxable_income=taxable_income,
        pit=pit,
        pit_breakdown=pit_breakdown,
        net_salary=net_salary,
        employer_total_cost=employer_total_cost,
    )


def format_vnd(amount: int) -> str:
    return f"{amount:,}"


def process_csv(
    input_csv: Path,
    ref_salary: int,
    er_bhxh_rate: float,
) -> list[PayrollResult]:
    results: list[PayrollResult] = []
    with input_csv.open("r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            emp_id = (row.get("employee_id") or "").strip()
            if not emp_id:
                continue
            gross = int(round(float(row["gross_salary"])))
            ins_raw = (row.get("insurance_base") or "").strip()
            ins_base = int(round(float(ins_raw))) if ins_raw else gross
            non_tax_raw = (row.get("non_taxable_allowance") or "").strip()
            non_tax = int(round(float(non_tax_raw))) if non_tax_raw else 0
            dep_raw = (row.get("dependents") or "").strip()
            dependents = int(dep_raw) if dep_raw else 0
            other_raw = (row.get("other_deductions") or "").strip()
            other_ded = int(round(float(other_raw))) if other_raw else 0

            results.append(
                calculate_employee_payroll(
                    employee_id=emp_id,
                    full_name=(row.get("full_name") or "").strip(),
                    department=(row.get("department") or "General").strip(),
                    region=(row.get("region") or "I").strip(),
                    gross_salary=gross,
                    insurance_base=ins_base,
                    non_taxable_allowance=non_tax,
                    dependents=dependents,
                    other_deductions=other_ded,
                    ref_salary=ref_salary,
                    er_bhxh_rate=er_bhxh_rate,
                )
            )
    return results


def summarize_results(results: list[PayrollResult]) -> dict[str, int]:
    return {
        "employee_count": len(results),
        "total_gross_salary": sum(r.gross_salary for r in results),
        "total_emp_bhxh": sum(r.emp_bhxh for r in results),
        "total_emp_bhyt": sum(r.emp_bhyt for r in results),
        "total_emp_bhtn": sum(r.emp_bhtn for r in results),
        "total_emp_insurance": sum(r.emp_total_insurance for r in results),
        "total_er_bhxh": sum(r.er_bhxh for r in results),
        "total_er_bhyt": sum(r.er_bhyt for r in results),
        "total_er_bhtn": sum(r.er_bhtn for r in results),
        "total_er_kpcd": sum(r.er_kpcd for r in results),
        "total_er_contributions": sum(r.er_total_contributions for r in results),
        "total_pit": sum(r.pit for r in results),
        "total_net_salary": sum(r.net_salary for r in results),
        "total_employer_cost": sum(r.employer_total_cost for r in results),
    }


def write_outputs(
    *,
    results: list[PayrollResult],
    summary: dict[str, int],
    out_dir: Path,
    template_path: Path,
    company_name: str,
    company_tax_id: str,
    payroll_period: str,
    ref_salary: int,
) -> dict[str, str]:
    out_dir.mkdir(parents=True, exist_ok=True)

    json_path = out_dir / "payroll_results.json"
    payload: dict[str, Any] = {
        "metadata": {
            "company_name": company_name,
            "company_tax_id": company_tax_id,
            "payroll_period": payroll_period,
            "reference_salary": ref_salary,
            "bhxh_bhyt_cap": 20 * ref_salary,
            "personal_deduction": PERSONAL_DEDUCTION,
            "dependent_deduction": DEPENDENT_DEDUCTION,
        },
        "summary": summary,
        "employees": [asdict(r) for r in results],
    }
    json_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    csv_path = out_dir / "payroll_results.csv"
    fieldnames = [
        "employee_id",
        "full_name",
        "department",
        "region",
        "gross_salary",
        "insurance_base",
        "non_taxable_allowance",
        "dependents",
        "emp_bhxh",
        "emp_bhyt",
        "emp_bhtn",
        "emp_total_insurance",
        "total_family_deduction",
        "taxable_income",
        "pit",
        "other_deductions",
        "net_salary",
        "er_bhxh",
        "er_bhyt",
        "er_bhtn",
        "er_kpcd",
        "er_total_contributions",
        "employer_total_cost",
    ]
    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for r in results:
            row_dict = asdict(r)
            writer.writerow({k: row_dict[k] for k in fieldnames})

    html_path = out_dir / "payroll_summary_nd30.html"
    template = template_path.read_text(encoding="utf-8")
    rows_html: list[str] = []
    for idx, r in enumerate(results, start=1):
        rows_html.append(
            "<tr>"
            f"<td class='center'>{idx}</td>"
            f"<td class='center'>{html.escape(r.employee_id)}</td>"
            f"<td>{html.escape(r.full_name)}</td>"
            f"<td>{html.escape(r.department)}</td>"
            f"<td class='center'>{html.escape(r.region)}</td>"
            f"<td class='num'>{format_vnd(r.gross_salary)}</td>"
            f"<td class='num'>{format_vnd(r.emp_total_insurance)}</td>"
            f"<td class='num'>{format_vnd(r.total_family_deduction)}</td>"
            f"<td class='num'>{format_vnd(r.taxable_income)}</td>"
            f"<td class='num'>{format_vnd(r.pit)}</td>"
            f"<td class='num'>{format_vnd(r.net_salary)}</td>"
            f"<td class='num'>{format_vnd(r.er_total_contributions)}</td>"
            f"<td class='num'>{format_vnd(r.employer_total_cost)}</td>"
            "</tr>"
        )

    rows_html.append(
        "<tr class='total-row'>"
        "<td colspan='5' class='center'>TONG CONG</td>"
        f"<td class='num'>{format_vnd(summary['total_gross_salary'])}</td>"
        f"<td class='num'>{format_vnd(summary['total_emp_insurance'])}</td>"
        "<td class='num'>-</td>"
        "<td class='num'>-</td>"
        f"<td class='num'>{format_vnd(summary['total_pit'])}</td>"
        f"<td class='num'>{format_vnd(summary['total_net_salary'])}</td>"
        f"<td class='num'>{format_vnd(summary['total_er_contributions'])}</td>"
        f"<td class='num'>{format_vnd(summary['total_employer_cost'])}</td>"
        "</tr>"
    )

    today_str = date.today().strftime("%d/%m/%Y")
    rendered = (
        template.replace("{{TITLE}}", f"Bang Luong 2026 - {html.escape(payroll_period)}")
        .replace("{{COMPANY_NAME}}", html.escape(company_name))
        .replace("{{COMPANY_TAX_ID}}", html.escape(company_tax_id))
        .replace("{{DOC_NUMBER}}", f"BL-{html.escape(payroll_period)}")
        .replace("{{REPORT_DATE}}", today_str)
        .replace("{{PAYROLL_PERIOD}}", html.escape(payroll_period))
        .replace("{{REF_SALARY}}", format_vnd(ref_salary))
        .replace("{{BHXH_CAP}}", format_vnd(20 * ref_salary))
        .replace("{{EMPLOYEE_COUNT}}", str(summary["employee_count"]))
        .replace("{{TABLE_ROWS}}", "\n      ".join(rows_html))
    )
    html_path.write_text(rendered, encoding="utf-8")

    return {
        "json": str(json_path),
        "csv": str(csv_path),
        "html": str(html_path),
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Vietnam 2026 BHXH/BHYT/BHTN/KPCD & 5-Bracket PIT Payroll Engine"
    )
    parser.add_argument("--input", type=Path, help="Path to input payroll CSV file")
    parser.add_argument("--out-dir", type=Path, default=Path("output"), help="Output directory")
    parser.add_argument("--gross", type=int, help="Single-employee gross salary (VND)")
    parser.add_argument("--insurance-base", type=int, help="Single-employee insurance base (VND)")
    parser.add_argument("--non-taxable", type=int, default=0, help="Non-taxable allowance (VND)")
    parser.add_argument("--dependents", type=int, default=0, help="Number of dependents")
    parser.add_argument("--other-deductions", type=int, default=0, help="Other deductions (VND)")
    parser.add_argument("--region", default="I", choices=["I", "II", "III", "IV"], help="Wage region")
    parser.add_argument("--ref-salary", type=int, default=DEFAULT_REF_SALARY, help="Reference salary (VND)")
    parser.add_argument("--er-bhxh-rate", type=float, default=0.175, help="Employer BHXH rate (default 0.175)")
    parser.add_argument("--company-name", default="Cong ty TNHH Mau VBC", help="Company name for ND 30 report")
    parser.add_argument("--company-tax-id", default="0100000000", help="Synthetic MST for ND 30 report")
    parser.add_argument("--period", default="2026-01", help="Payroll period label")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    repo_root = Path(__file__).resolve().parent.parent
    template_path = repo_root / "templates" / "payroll-summary-nd30.html"

    if args.gross is not None:
        res = calculate_employee_payroll(
            employee_id="SINGLE",
            full_name="Single Calculation",
            department="General",
            region=args.region,
            gross_salary=args.gross,
            insurance_base=args.insurance_base,
            non_taxable_allowance=args.non_taxable,
            dependents=args.dependents,
            other_deductions=args.other_deductions,
            ref_salary=args.ref_salary,
            er_bhxh_rate=args.er_bhxh_rate,
        )
        print(json.dumps(asdict(res), indent=2, ensure_ascii=False))
        return 0

    if args.input is None:
        raise SystemExit("Provide either --input <csv> or --gross <amount>.")

    results = process_csv(args.input, args.ref_salary, args.er_bhxh_rate)
    summary = summarize_results(results)
    outputs = write_outputs(
        results=results,
        summary=summary,
        out_dir=args.out_dir,
        template_path=template_path,
        company_name=args.company_name,
        company_tax_id=args.company_tax_id,
        payroll_period=args.period,
        ref_salary=args.ref_salary,
    )
    print(json.dumps({"summary": summary, "outputs": outputs}, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
