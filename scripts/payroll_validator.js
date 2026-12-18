#!/usr/bin/env node
/**
 * Vietnam 2026 Payroll CSV Schema & Regional Minimum Wage Validator.
 * Zero external dependencies (Node.js ESM).
 */

import fs from "node:fs";
import path from "node:path";

const REQUIRED_COLUMNS = ["employee_id", "full_name", "region", "gross_salary"];
const OPTIONAL_NUMERIC_COLUMNS = [
  "insurance_base",
  "non_taxable_allowance",
  "dependents",
  "other_deductions",
];

const REGIONAL_MIN_WAGES = {
  I: 4_960_000,
  II: 4_410_000,
  III: 3_860_000,
  IV: 3_450_000,
};

function parseCsvLine(line) {
  const result = [];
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

function validateCsv(filePath) {
  const absPath = path.resolve(filePath);
  if (!fs.existsSync(absPath)) {
    return { valid: false, errors: [`File not found: ${absPath}`], warnings: [], rowCount: 0 };
  }

  const raw = fs.readFileSync(absPath, "utf8").replace(/^\uFEFF/, "");
  const lines = raw.split(/\r?\n/).filter((line) => line.trim().length > 0);
  if (lines.length < 2) {
    return {
      valid: false,
      errors: ["CSV must contain a header row and at least one data row."],
      warnings: [],
      rowCount: 0,
    };
  }

  const headers = parseCsvLine(lines[0]);
  const errors = [];
  const warnings = [];

  for (const col of REQUIRED_COLUMNS) {
    if (!headers.includes(col)) {
      errors.push(`Missing required column: ${col}`);
    }
  }

  if (errors.length > 0) {
    return { valid: false, errors, warnings, rowCount: 0 };
  }

  const seenIds = new Set();
  let rowCount = 0;

  for (let i = 1; i < lines.length; i += 1) {
    const rowNum = i + 1;
    const cols = parseCsvLine(lines[i]);
    if (cols.length !== headers.length) {
      errors.push(`Row ${rowNum}: expected ${headers.length} columns, got ${cols.length}`);
      continue;
    }

    const row = {};
    headers.forEach((h, idx) => {
      row[h] = cols[idx];
    });
    rowCount += 1;

    if (!row.employee_id) {
      errors.push(`Row ${rowNum}: employee_id is empty`);
    } else if (seenIds.has(row.employee_id)) {
      errors.push(`Row ${rowNum}: duplicate employee_id '${row.employee_id}'`);
    } else {
      seenIds.add(row.employee_id);
    }

    if (!row.full_name) {
      errors.push(`Row ${rowNum}: full_name is empty`);
    }

    const region = (row.region || "").toUpperCase();
    if (!(region in REGIONAL_MIN_WAGES)) {
      errors.push(`Row ${rowNum} (${row.employee_id}): invalid region '${row.region}' (expected I, II, III, IV)`);
      continue;
    }

    const minWage = REGIONAL_MIN_WAGES[region];
    const gross = Number(row.gross_salary);
    if (!Number.isFinite(gross) || gross < 0) {
      errors.push(`Row ${rowNum} (${row.employee_id}): invalid gross_salary '${row.gross_salary}'`);
    } else if (gross < minWage) {
      errors.push(
        `Row ${rowNum} (${row.employee_id}): gross_salary ${gross} VND is below Region ${region} minimum wage (${minWage} VND)`
      );
    }

    for (const optCol of OPTIONAL_NUMERIC_COLUMNS) {
      if (row[optCol] !== undefined && row[optCol] !== "") {
        const val = Number(row[optCol]);
        if (!Number.isFinite(val) || val < 0) {
          errors.push(`Row ${rowNum} (${row.employee_id}): invalid ${optCol} '${row[optCol]}'`);
        }
      }
    }

    if (row.insurance_base !== undefined && row.insurance_base !== "") {
      const insBase = Number(row.insurance_base);
      if (Number.isFinite(insBase) && insBase < minWage) {
        errors.push(
          `Row ${rowNum} (${row.employee_id}): insurance_base ${insBase} VND is below Region ${region} minimum wage (${minWage} VND)`
        );
      }
      if (Number.isFinite(gross) && Number.isFinite(insBase) && insBase > gross) {
        warnings.push(
          `Row ${rowNum} (${row.employee_id}): insurance_base (${insBase}) exceeds gross_salary (${gross})`
        );
      }
    }
  }

  return {
    valid: errors.length === 0,
    rowCount,
    errors,
    warnings,
  };
}

function main() {
  const target = process.argv[2];
  if (!target) {
    console.error("Usage: node scripts/payroll_validator.js <path-to-payroll.csv>");
    process.exit(1);
  }

  const report = validateCsv(target);
  console.log(JSON.stringify(report, null, 2));
  process.exit(report.valid ? 0 : 1);
}

main();
