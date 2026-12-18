# Vietnam 2026 5-Bracket Personal Income Tax (Thue TNCN 5 Bac)

## 1. Family Circumstance Deductions (2026)

Under the 2026 revised PIT schedule:
- **Personal Deduction (`Giam tru ban than`)**: `15,500,000` VND/month (`186,000,000` VND/year)
- **Dependent Deduction (`Giam tru nguoi phu thuoc`)**: `6,200,000` VND/month per registered dependent

## 2. Taxable Income Formula

```text
Taxable Income (Thu nhap tinh thue) =
  max(0, Gross_Taxable_Income - Employee_Insurance - Personal_Deduction - (Dependents * Dependent_Deduction))
```

Where:
- `Gross_Taxable_Income = Gross_Salary - Non_Taxable_Allowances` (e.g., statutory lunch/phone/uniform allowances within exempt thresholds).
- `Employee_Insurance = Employee_BHXH + Employee_BHYT + Employee_BHTN` (10.5% of capped bases).

## 3. 5-Bracket Progressive Tax Table (Monthly)

| Bracket | Monthly Taxable Income (VND) | Tax Rate | Quick Deduction (VND) |
| :--- | :--- | ---: | ---: |
| 1 | Up to 10,000,000 | 5% | 0 |
| 2 | Over 10,000,000 to 30,000,000 | 10% | 500,000 |
| 3 | Over 30,000,000 to 60,000,000 | 20% | 3,500,000 |
| 4 | Over 60,000,000 to 100,000,000 | 30% | 9,500,000 |
| 5 | Over 100,000,000 | 35% | 14,500,000 |

### Quick Formula Verification

- Bracket 1 (`T <= 10,000,000`): `PIT = T * 0.05`
- Bracket 2 (`10,000,000 < T <= 30,000,000`): `PIT = T * 0.10 - 500,000`
- Bracket 3 (`30,000,000 < T <= 60,000,000`): `PIT = T * 0.20 - 3,500,000`
- Bracket 4 (`60,000,000 < T <= 100,000,000`): `PIT = T * 0.30 - 9,500,000`
- Bracket 5 (`T > 100,000,000`): `PIT = T * 0.35 - 14,500,000`

## 4. Net Salary & Employer Total Cost

```text
Net_Salary = Gross_Salary - Employee_Insurance - PIT - Other_Deductions
Employer_Total_Cost = Gross_Salary + Employer_BHXH + Employer_BHYT + Employer_BHTN + Employer_KPCD
```
