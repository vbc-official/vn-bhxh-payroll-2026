---
name: vn-bhxh-payroll-2026
description: >
  Sử dụng khi tính lương Việt Nam 2026, BHXH (17,5%/8%), BHYT (3%/1,5%), BHTN (1%/1%),
  Kinh phí công đoàn (KPCĐ 2%), hoặc Thuế TNCN 5 bậc 2026 (giảm trừ 15,5 triệu / 6,2 triệu),
  kiểm tra file CSV bảng lương theo lương tối thiểu vùng, hoặc xuất báo cáo tổng hợp HTML
  chuẩn Nghị định 30/2020 không cần thư viện ngoài.
---

# Hệ thống Tính lương, BHXH và Thuế TNCN 5 bậc Việt Nam (2026)

Tính toán bảo hiểm bắt buộc (BHXH, BHYT, BHTN), Kinh phí công đoàn (KPCĐ) và Thuế thu nhập cá nhân 5 bậc năm 2026 (Thuế TNCN) cho từng nhân sự hoặc bảng lương CSV hàng loạt, kèm kiểm tra tuân thủ lương tối thiểu vùng và xuất báo cáo HTML chuẩn Nghị định 30/2020.

## Khi nào sử dụng

- Tính lương Gross-to-Net, tổng chi phí người sử dụng lao động, chi tiết BHXH/BHYT/BHTN/KPCĐ và Thuế TNCN 5 bậc 2026 tại Việt Nam.
- Xử lý bảng lương CSV hàng loạt thành kết quả JSON, CSV và báo cáo tổng hợp HTML theo thể thức Nghị định 30/2020.
- Kiểm tra tính hợp lệ của file CSV bảng lương và đối chiếu mức lương tối thiểu vùng (Vùng I, II, III, IV).
- Kiểm tra các mức trần luật định: 20 lần mức tham chiếu (`2.340.000` VND, trần `46.800.000` VND) cho BHXH/BHYT và 20 lần lương tối thiểu vùng cho BHTN.

## Quy định áp dụng (Chuẩn 2026)

1. **Tỷ lệ Bảo hiểm và Kinh phí công đoàn**:
   - **BHXH**: Doanh nghiệp `17,5%`, Người lao động `8,0%` (trần 20 lần mức tham chiếu).
   - **BHYT**: Doanh nghiệp `3,0%`, Người lao động `1,5%` (trần 20 lần mức tham chiếu).
   - **BHTN**: Doanh nghiệp `1,0%`, Người lao động `1,0%` (trần 20 lần lương tối thiểu vùng).
   - **KPCĐ (Kinh phí công đoàn)**: Doanh nghiệp `2,0%`, Người lao động `0,0%` (trên quỹ lương đóng BHXH).
   - **Tổng cộng**: Doanh nghiệp `23,5%` (`21,5%` bảo hiểm + `2,0%` KPCĐ), Người lao động `10,5%`.
2. **Thuế TNCN 5 bậc năm 2026**:
   - **Giảm trừ gia cảnh bản thân**: `15.500.000` VND/tháng.
   - **Giảm trừ người phụ thuộc**: `6.200.000` VND/tháng cho mỗi người phụ thuộc đã đăng ký.
   - **Biểu thuế lũy tiến từng phần trên thu nhập tính thuế tháng**:
     - `0` đến `10.000.000` VND: `5%`
     - Trên `10.000.000` đến `30.000.000` VND: `10%` (trừ nhanh `500.000` VND)
     - Trên `30.000.000` đến `60.000.000` VND: `20%` (trừ nhanh `3.500.000` VND)
     - Trên `60.000.000` đến `100.000.000` VND: `30%` (trừ nhanh `9.500.000` VND)
     - Trên `100.000.000` VND: `35%` (trừ nhanh `14.500.000` VND)

Xem [references/bhxh-rates-2026.md](references/bhxh-rates-2026.md) và [references/pit-5-brackets-2026.md](references/pit-5-brackets-2026.md) để tra cứu đầy đủ bảng mức trần, công thức và tham số tùy chỉnh.

## Quy trình thực hiện

1. **Kiểm tra file CSV đầu vào**:
   Chạy `node scripts/payroll_validator.js templates/sample_payroll.csv` để kiểm tra các cột bắt buộc, giá trị số, mã vùng (`I`, `II`, `III`, `IV`) và tuân thủ lương tối thiểu vùng.
2. **Tính bảng lương hàng loạt và xuất báo cáo**:
   Chạy `python scripts/payroll_engine.py --input templates/sample_payroll.csv --out-dir output/` để tạo `payroll_results.json`, `payroll_results.csv` và `payroll_summary_nd30.html`.
3. **Kiểm tra tính toán cho một nhân sự**:
   Chạy `node scripts/bhxh_calculator.ts --gross 35000000 --dependents 1 --region I` (Node 26 native TypeScript) hoặc `python scripts/payroll_engine.py --gross 35000000 --dependents 1 --region I`.
4. **Tự động hóa đa nền tảng**:
   Dùng `scripts/run_payroll.sh` trên hệ thống POSIX hoặc `scripts/Invoke-Payroll2026.ps1` trên Windows PowerShell.
