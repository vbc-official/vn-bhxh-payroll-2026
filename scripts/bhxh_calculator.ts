#!/usr/bin/env node
/**
 * Vietnam 2026 BHXH, BHYT, BHTN, KPCD & 5-Bracket PIT Calculator (Node 26 ESM TypeScript).
 * Compatible with Node.js v26 native type-stripping (no enum, no namespace, no __dirname).
 */

import fs from "node:fs";
import path from "node:path";

type RegionCode = "I" | "II" | "III" | "IV";

interface PitBracketDetail {
  bracket: number;
  rate: number;
  taxablePortion: number;
  taxAmount: number;
}

interface PayrollCalculation {
  employeeId: string;
  fullName: string;
  region: RegionCode;
  grossSalary: number;
  insuranceBase: number;
  nonTaxableAllowance: number;
  dependents: number;
  otherDeductions: number;
  bhxhBhytCap: number;
  bhtnCap: number;
  bhxhBhytBase: number;
  bhtnBase: number;
  empBhxh: number;
  empBhyt: number;
  empBhtn: number;
  empTotalInsurance: number;
  erBhxh: number;
  erBhyt: number;
  erBhtn: number;
  erKpcd: number;
  erTotalContributions: number;
  personalDeduction: number;
  dependentDeduction: number;
  totalFamilyDeduction: number;
  taxableIncome: number;
  pit: number;
  pitBreakdown: PitBracketDetail[];
  netSalary: number;
  employerTotalCost: number;
}

const DEFAULT_REF_SALARY = 2_340_000;
const PERSONAL_DEDUCTION = 15_500_000;
const DEPENDENT_DEDUCTION = 6_200_000;

const REGIONAL_MIN_WAGES: Record<RegionCode, number> = {
  I: 4_960_000,
  II: 4_410_000,
  III: 3_860_000,
  IV: 3_450_000,
};

const PIT_BRACKETS: Array<{ upper: number | null; rate: number }> = [
  { upper: 10_000_000, rate: 0.05 },
  { upper: 30_000_000, rate: 0.10 },
  { upper: 60_000_000, rate: 0.20 },
  { upper: 100_000_000, rate: 0.30 },
  { upper: null, rate: 0.35 },
];

function computePit2026(taxableIncome: number): { pit: number; breakdown: PitBracketDetail[] } {
  if (taxableIncome <= 0) {
    return { pit: 0, breakdown: [] };
  }

  let prevLimit = 0;
  let totalTax = 0;
  const breakdown: PitBracketDetail[] = [];

  for (let i = 0; i < PIT_BRACKETS.length; i += 1) {
    const bracket = PIT_BRACKETS[i];
    if (taxableIncome <= prevLimit) break;

    const portion =
      bracket.upper === null
        ? taxableIncome - prevLimit
        : Math.min(taxableIncome, bracket.upper) - prevLimit;

    if (portion > 0) {
      const taxAmount = Math.round(portion * bracket.rate);
      totalTax += taxAmount;
      breakdown.push({
        bracket: i + 1,
        rate: bracket.rate,
        taxablePortion: portion,
        taxAmount,
      });
    }

    if (bracket.upper === null) break;
    prevLimit = bracket.upper;
  }

  return { pit: totalTax, breakdown };
}

function calculatePayroll(params: {
  employeeId?: string;
  fullName?: string;
  region: RegionCode;
  grossSalary: number;
  insuranceBase?: number;
  nonTaxableAllowance?: number;
  dependents?: number;
  otherDeductions?: number;
  refSalary?: number;
}): PayrollCalculation {
  const refSalary = params.refSalary ?? DEFAULT_REF_SALARY;
  const insBase = params.insuranceBase ?? params.grossSalary;
  const nonTaxable = params.nonTaxableAllowance ?? 0;
  const dependents = Math.max(0, params.dependents ?? 0);
  const otherDeductions = params.otherDeductions ?? 0;

  const bhxhBhytCap = 20 * refSalary;
  const bhtnCap = 20 * REGIONAL_MIN_WAGES[params.region];

  const bhxhBhytBase = Math.min(insBase, bhxhBhytCap);
  const bhtnBase = Math.min(insBase, bhtnCap);

  const empBhxh = Math.round(bhxhBhytBase * 0.08);
  const empBhyt = Math.round(bhxhBhytBase * 0.015);
  const empBhtn = Math.round(bhtnBase * 0.01);
  const empTotalInsurance = empBhxh + empBhyt + empBhtn;

  const erBhxh = Math.round(bhxhBhytBase * 0.175);
  const erBhyt = Math.round(bhxhBhytBase * 0.03);
  const erBhtn = Math.round(bhtnBase * 0.01);
  const erKpcd = Math.round(bhxhBhytBase * 0.02);
  const erTotalContributions = erBhxh + erBhyt + erBhtn + erKpcd;

  const dependentDeduction = dependents * DEPENDENT_DEDUCTION;
  const totalFamilyDeduction = PERSONAL_DEDUCTION + dependentDeduction;

  const grossTaxable = Math.max(0, params.grossSalary - nonTaxable);
  const taxableIncome = Math.max(0, grossTaxable - empTotalInsurance - totalFamilyDeduction);
  const { pit, breakdown } = computePit2026(taxableIncome);

  const netSalary = params.grossSalary - empTotalInsurance - pit - otherDeductions;
  const employerTotalCost = params.grossSalary + erTotalContributions;

  return {
    employeeId: params.employeeId ?? "SINGLE",
    fullName: params.fullName ?? "Single Verification",
    region: params.region,
    grossSalary: params.grossSalary,
    insuranceBase: insBase,
    nonTaxableAllowance: nonTaxable,
    dependents,
    otherDeductions,
    bhxhBhytCap,
    bhtnCap,
    bhxhBhytBase,
    bhtnBase,
    empBhxh,
    empBhyt,
    empBhtn,
    empTotalInsurance,
    erBhxh,
    erBhyt,
    erBhtn,
    erKpcd,
    erTotalContributions,
    personalDeduction: PERSONAL_DEDUCTION,
    dependentDeduction,
    totalFamilyDeduction,
    taxableIncome,
    pit,
    pitBreakdown: breakdown,
    netSalary,
    employerTotalCost,
  };
}

function parseCsvLine(line: string): string[] {
  const result: string[] = [];
  let current = "";
  let inQuotes = false;

  for (let i = 0; i < line.length; i += 1) {
    const ch = line[i];
    if (ch === '"') {
      if (inQuotes && line[i + 1] === '"') {
        current += '"';
        i += 1;
      } else {
        inQuotes = !inQuotes;
      }
    } else if (ch === "," && !inQuotes) {
      result.push(current.trim());
      current = "";
    } else {
      current += ch;
    }
  }
  result.push(current.trim());
  return result;
}

function parseCliArgs(argv: string[]): Record<string, string> {
  const args: Record<string, string> = {};
  for (let i = 0; i < argv.length; i += 1) {
    const token = argv[i];
    if (token.startsWith("--")) {
      const key = token.slice(2);
      const next = argv[i + 1];
      if (next && !next.startsWith("--")) {
        args[key] = next;
        i += 1;
      } else {
        args[key] = "true";
      }
    }
  }
  return args;
}

function main(): void {
  const args = parseCliArgs(process.argv.slice(2));
  const refSalary = args["ref-salary"] ? Number(args["ref-salary"]) : DEFAULT_REF_SALARY;

  if (args.input) {
    const absPath = path.resolve(args.input);
    const raw = fs.readFileSync(absPath, "utf8").replace(/^\uFEFF/, "");
    const lines = raw.split(/\r?\n/).filter((l) => l.trim().length > 0);
    if (lines.length < 2) {
      console.error("CSV file has no data rows.");
      process.exit(1);
    }
    const headers = parseCsvLine(lines[0]);
    const rows = lines.slice(1).map((line) => {
      const cols = parseCsvLine(line);
      const rec: Record<string, string> = {};
      headers.forEach((h, idx) => {
        rec[h] = cols[idx] ?? "";
      });
      const region = (rec.region || "I").toUpperCase() as RegionCode;
      const gross = Math.round(Number(rec.gross_salary));
      const insBase = rec.insurance_base ? Math.round(Number(rec.insurance_base)) : gross;
      return calculatePayroll({
        employeeId: rec.employee_id,
        fullName: rec.full_name,
        region,
        grossSalary: gross,
        insuranceBase: insBase,
        nonTaxableAllowance: rec.non_taxable_allowance ? Math.round(Number(rec.non_taxable_allowance)) : 0,
        dependents: rec.dependents ? Number(rec.dependents) : 0,
        otherDeductions: rec.other_deductions ? Math.round(Number(rec.other_deductions)) : 0,
        refSalary,
      });
    });
    console.log(JSON.stringify({ count: rows.length, employees: rows }, null, 2));
    return;
  }

  if (!args.gross) {
    console.error("Usage: node scripts/bhxh_calculator.ts --gross <VND> [--region I|II|III|IV] [--dependents N] | --input <csv>");
    process.exit(1);
  }

  const region = ((args.region || "I").toUpperCase()) as RegionCode;
  if (!(region in REGIONAL_MIN_WAGES)) {
    console.error(`Invalid region: ${region}`);
    process.exit(1);
  }

  const result = calculatePayroll({
    region,
    grossSalary: Math.round(Number(args.gross)),
    insuranceBase: args["insurance-base"] ? Math.round(Number(args["insurance-base"])) : undefined,
    nonTaxableAllowance: args["non-taxable"] ? Math.round(Number(args["non-taxable"])) : 0,
    dependents: args.dependents ? Number(args.dependents) : 0,
    otherDeductions: args["other-deductions"] ? Math.round(Number(args["other-deductions"])) : 0,
    refSalary,
  });

  console.log(JSON.stringify(result, null, 2));
}

main();
