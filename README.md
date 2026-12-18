# vn-bhxh-payroll-2026

Hệ thống tính lương Việt Nam 2026 không phụ thuộc thư viện ngoài, hỗ trợ Bảo hiểm xã hội (BHXH, BHYT, BHTN), Kinh phí công đoàn (KPCĐ) và Thuế thu nhập cá nhân 5 bậc (Thuế TNCN 5 bậc).

## Tính năng chính

- **Tỷ lệ đóng Bảo hiểm và Kinh phí công đoàn năm 2026**:
  - BHXH: Người sử dụng lao động `17,5%`, Người lao động `8,0%` (trần 20 lần mức tham chiếu, mặc định `2.340.000` VND, tương đương mức trần `46.800.000` VND).
  - BHYT: Người sử dụng lao động `3,0%`, Người lao động `1,5%` (trần 20 lần mức tham chiếu).
  - BHTN: Người sử dụng lao động `1,0%`, Người lao động `1,0%` (trần 20 lần mức lương tối thiểu vùng theo Vùng I, II, III, IV).
  - KPCĐ (Kinh phí công đoàn): Người sử dụng lao động `2,0%` trên quỹ tiền lương làm căn cứ đóng BHXH.
- **Thuế TNCN 5 bậc năm 2026 (`Thuế TNCN 5 bậc`)**:
  - Giảm trừ bản thân: `15.500.000` VND/tháng.
  - Giảm trừ người phụ thuộc: `6.200.000` VND/tháng cho mỗi người phụ thuộc.
  - Biểu thuế lũy tiến 5 bậc: `5%`, `10%`, `20%`, `30%`, `35%`.
- **Xử lý CSV hàng loạt và Xuất báo cáo chuẩn Nghị định 30/2020**:
  - Kiểm tra cấu trúc bảng lương CSV và đối chiếu mức lương tối thiểu vùng.
  - Xuất kết quả dạng JSON, CSV và báo cáo tổng hợp HTML theo thể thức Nghị định 30/2020/NĐ-CP.
- **Không phụ thuộc thư viện ngoài**:
  - Chạy thuần bằng Python 3.12 stdlib, Node.js v26 (ESM và TypeScript gốc), POSIX Bash và Windows PowerShell.

## Cấu trúc thư mục

- `scripts/payroll_engine.py`: Bộ tính lương Gross-to-Net hàng loạt từ CSV hoặc từng cá nhân, xuất báo cáo JSON, CSV và HTML chuẩn Nghị định 30/2020.
- `scripts/bhxh_calculator.ts`: Công cụ CLI Node 26 TypeScript kiểm tra BHXH/TNCN cho từng cá nhân và theo lô.
- `scripts/payroll_validator.js`: Công cụ CLI Node.js kiểm tra schema file CSV bảng lương và mức lương tối thiểu vùng.
- `scripts/run_payroll.sh`: Script Bash chạy quy trình kiểm tra và xuất bảng lương trên Linux/macOS/Git Bash.
- `scripts/Invoke-Payroll2026.ps1`: Script PowerShell chạy quy trình kiểm tra và xuất bảng lương trên Windows.
- `templates/sample_payroll.csv`: Dữ liệu bảng lương mẫu để kiểm thử.
- `templates/payroll-summary-nd30.html`: Mẫu báo cáo HTML hành chính chuẩn Nghị định 30/2020.
- `references/bhxh-rates-2026.md`: Tài liệu quy định tỷ lệ bảo hiểm và mức trần đóng BHXH/BHYT/BHTN.
- `references/pit-5-brackets-2026.md`: Biểu thuế TNCN 5 bậc năm 2026 và công thức tính nhanh.

## Hướng dẫn nhanh

### 1. Kiểm tra file CSV bảng lương

```bash
node scripts/payroll_validator.js templates/sample_payroll.csv
```

### 2. Chạy tính lương hàng loạt từ CSV

```bash
python scripts/payroll_engine.py --input templates/sample_payroll.csv --out-dir output
```

### 3. Kiểm tra nhanh cho một nhân sự (TypeScript / Node 26)

```bash
node scripts/bhxh_calculator.ts --gross 35000000 --dependents 1 --region I
```

### 4. Chạy trọn gói theo hệ điều hành

Trên POSIX (Linux/macOS/Git Bash):

```bash
bash scripts/run_payroll.sh templates/sample_payroll.csv output
```

Trên Windows PowerShell:

```powershell
.\scripts\Invoke-Payroll2026.ps1 -InputCsv .\templates\sample_payroll.csv -OutDir .\output
```

## Giấy phép

Giấy phép MIT. Bản quyền (c) 2026 Cộng đồng Doanh nghiệp Việt Nam (VBC).

## Hệ sinh thái AI Skill VBC
- Khám phá và cài đặt nhanh toàn bộ **1.166+ AI Skill** của VBC tại: [vbc-skill-cli](https://github.com/vbc-official/vbc-skill-cli)
