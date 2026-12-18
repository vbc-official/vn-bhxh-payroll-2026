# Vietnam Social Insurance (BHXH, BHYT, BHTN) & Trade Union (KPCD) Rates (2026)

## 1. Statutory Contribution Rates

| Component | Employer Rate | Employee Rate | Total Rate | Cap Basis |
| :--- | ---: | ---: | ---: | :--- |
| BHXH (Social Insurance) | 17.5% | 8.0% | 25.5% | 20x Reference Salary |
| BHYT (Health Insurance) | 3.0% | 1.5% | 4.5% | 20x Reference Salary |
| BHTN (Unemployment Insurance) | 1.0% | 1.0% | 2.0% | 20x Regional Minimum Wage |
| KPCD (Trade Union Fee) | 2.0% | 0.0% | 2.0% | BHXH-eligible salary base |
| **Total Statutory** | **23.5%** | **10.5%** | **34.0%** | - |

### BHXH Employer Breakdown (17.5%)
- Retirement & Survivorship Fund (`Quy huu tri va tu tuat`): `14.0%`
- Sickness & Maternity Fund (`Quy om dau va thai san`): `3.0%`
- Occupational Accident & Disease Fund (`Quy TNLĐ-BNN`): `0.5%` (configurable if enterprise qualifies for `0.3%` reduced rate)

## 2. Salary Caps & Reference Values

- **Reference Salary (`Luong co so` / `Muc tham chieu`)**: Default `2,340,000` VND/month (configurable via CLI `--ref-salary`).
  - **BHXH & BHYT Cap**: `20 x 2,340,000 = 46,800,000` VND/month.
- **Regional Minimum Wage (`Luong toi thieu vung`)** & **BHTN Cap (20x)**:
  - **Region I (`I`)**: `4,960,000` VND/month -> BHTN cap `99,200,000` VND/month
  - **Region II (`II`)**: `4,410,000` VND/month -> BHTN cap `88,200,000` VND/month
  - **Region III (`III`)**: `3,860,000` VND/month -> BHTN cap `77,200,000` VND/month
  - **Region IV (`IV`)**: `3,450,000` VND/month -> BHTN cap `69,000,000` VND/month

## 3. Calculation Notes

1. `insurance_base`: The contractual salary + statutory allowances subject to BHXH/BHYT/BHTN (if omitted in CSV, defaults to `gross_salary`).
2. `bhxh_bhyt_base = min(insurance_base, 20 * ref_salary)`
3. `bhtn_base = min(insurance_base, 20 * regional_min_wage)`
4. `kpcd_base = bhxh_bhyt_base` (Trade Union 2% applies to the BHXH-contributing salary base).
5. All VND amounts are rounded to the nearest integer VND (`round()`).
