# Phân loại hàng tồn kho theo ma trận ABC-XYZ tối ưu vốn lưu động

> **Nhóm chuyên môn:** Bán lẻ, POS, Kho vận & Chuỗi cung ứng | **Kho độc lập:** `vbc-official/rtl-abc-xyz-inventory-matrix` | **Giấy phép:** MIT

Kết hợp phân tích giá trị đóng góp (ABC theo doanh thu/lợi nhuận gộp) và độ biến động nhu cầu (XYZ theo hệ số biến thiên CV) để xây dựng chiến lược tồn kho, mua hàng và thanh lý riêng cho 9 phân khúc.

---

## 1. Chức năng cốt lõi của Skill

Skill này giúp AI Agent và người dùng thực hiện trọn vẹn nghiệp vụ **Phân loại hàng tồn kho theo ma trận ABC-XYZ tối ưu vốn lưu động** theo quy trình chuẩn hóa:
1. **Kiểm tra & thu thập đủ đầu vào bắt buộc:** Tự động rà soát 4 trường dữ liệu đầu vào trước khi xử lý.
2. **Thực thi theo quy trình 5 bước chuẩn:** Dẫn dắt từng bước từ phân tích điều kiện, áp dụng căn cứ pháp lý đến hoàn thiện hồ sơ/kết quả đầu ra.
3. **Kiểm soát rủi ro & nghiệm thu:** Áp dụng các quy tắc kiểm soát bắt buộc, cảnh báo lỗi thường gặp và xuất checklist nghiệm thu 4 điểm.

## 2. Khi nào kích hoạt & Câu lệnh gọi mẫu

- Vốn lưu động bị chôn chặt trong kho nhưng doanh số không tăng, cần nhận diện rõ nhóm hàng nuôi sống doanh nghiệp và nhóm hàng chết (Dead Stock).
- Cần phân bổ ngân sách mua hàng (Open-to-Buy) hợp lý thay vì chia đều cho tất cả ngành hàng.
- Cần thiết lập chính sách kiểm kê, mức tồn kho an toàn và trưng bày khác nhau cho từng nhóm sản phẩm.

**Ví dụ câu lệnh gọi AI Agent (Prompt mẫu):**
- *"Áp dụng skill `rtl-abc-xyz-inventory-matrix` để thực hiện: Phân loại hàng tồn kho theo ma trận ABC-XYZ tối ưu vốn lưu động."*
- *"Kiểm tra dữ liệu đầu vào và lập checklist nghiệm thu cho nghiệp vụ Phân loại hàng tồn kho theo ma trận ABC-XYZ tối ưu vốn lưu động."*
- *"Hướng dẫn chi tiết từng bước và cảnh báo lỗi thường gặp khi làm Phân loại hàng tồn kho theo ma trận ABC-XYZ tối ưu vốn lưu động."*

## 3. Căn cứ pháp lý & Chuẩn nghiệp vụ

- Nguyên lý Pareto (quy tắc 80/20) trong quản trị chuỗi cung ứng và tối ưu hóa vốn lưu động (Working Capital Optimization).
- Chuẩn mực kế toán VAS 02 về đánh giá giá trị thuần có thể thực hiện được và trích lập dự phòng giảm giá hàng tồn kho đối với nhóm chậm luân chuyển.
- Phương pháp thống kê đo lường độ phân tán bằng Hệ số biến thiên (Coefficient of Variation - CV) trong hoạch định tồn kho.

## 4. Dữ liệu đầu vào cần chuẩn bị

| Trường dữ liệu | Mô tả & Yêu cầu cụ thể |
| :--- | :--- |
| **Dữ liệu bán hàng theo SKU** | Doanh số bán, số lượng xuất bán và giá vốn hàng bán (COGS) theo từng tháng trong 6-12 tháng. |
| **Số liệu tồn kho hiện tại** | Số lượng tồn kho cuối kỳ và giá trị tồn kho tính theo giá vốn bình quân gia quyền hoặc FIFO. |
| **Biên lợi nhuận gộp** | Lợi nhuận gộp từng SKU (để cân nhắc phân loại ABC theo Lợi nhuận gộp thay vì chỉ Doanh thu). |
| **Vòng đời sản phẩm** | Phân biệt hàng mới ra mắt (chưa đủ lịch sử 6 tháng) và hàng sắp ngừng kinh doanh. |

**Mẫu JSON đầu vào (`input.json`):**
```json
{
  "Dữ liệu bán hàng theo SKU": "<Doanh số bán, số lượng xuất bán và giá vốn hàng >",
  "Số liệu tồn kho hiện tại": "<Số lượng tồn kho cuối kỳ và giá trị tồn kho tính>",
  "Biên lợi nhuận gộp": "<Lợi nhuận gộp từng SKU (để cân nhắc phân loại AB>",
  "Vòng đời sản phẩm": "<Phân biệt hàng mới ra mắt (chưa đủ lịch sử 6 thá>"
}
```

## 5. Quy trình thực hiện chi tiết từng bước

### Bước 1: Chuẩn bị dữ liệu và loại trừ nhiễu
  - Tổng hợp doanh thu/lợi nhuận gộp và sản lượng bán theo từng tháng cho các SKU đã kinh doanh tối thiểu 3-6 tháng.
  - Tách riêng nhóm hàng mới ra mắt (New Launch) để theo dõi riêng, tránh xếp nhầm vào nhóm C/Z.

### Bước 2: Thực hiện phân loại ABC theo giá trị đóng góp
  - Sắp xếp SKU theo thứ tự giảm dần của Doanh thu (hoặc Lợi nhuận gộp) và tính tỷ trọng % tích lũy.
  - Gán nhãn Nhóm A (tích lũy 0-80% giá trị), Nhóm B (80-95% giá trị) và Nhóm C (95-100% giá trị).

### Bước 3: Thực hiện phân loại XYZ theo độ ổn định nhu cầu
  - Tính trung bình bán tháng (Mean) và độ lệch chuẩn (Standard Deviation) của sản lượng bán cho từng SKU.
  - Tính Hệ số biến thiên CV = Độ lệch chuẩn / Trung bình và gán nhãn: X (CV <= 0.5: ổn định), Y (0.5 < CV <= 1.0: biến động vừa), Z (CV > 1.0: thất thường).

### Bước 4: Lập ma trận 9 ô ABC-XYZ và đối chiếu tồn kho hiện tại
  - Ghép cặp 2 chiều tạo 9 phân khúc (AX, AY, AZ, BX, BY, BZ, CX, CY, CZ) và tính tổng giá trị tồn kho đang nằm ở mỗi ô.
  - Phát hiện các bất hợp lý như nhóm CZ/CY chiếm tỷ trọng vốn tồn kho quá cao hoặc nhóm AX có số ngày tồn kho (DOH) quá thấp.

### Bước 5: Ban hành chính sách hành động cho từng phân khúc
  - Nhóm AX/BX: Đặt hàng tự động, dự trữ Safety Stock vừa đủ, kiểm kê luân phiên tần suất cao (hàng tuần/tháng), giữ tỷ lệ có hàng >= 98%.
  - Nhóm AZ/BZ: Đặt hàng theo đơn/dự án hoặc tăng Safety Stock có kiểm soát; nhóm CZ: Cắt giảm tồn kho, áp dụng Dropship hoặc khuyến mãi xả hàng thu hồi vốn.

## 6. Công thức, Định mức & Quy tắc kiểm soát

- Phân loại ABC: Tỷ trọng tích lũy = Tổng giá trị từ SKU đầu bảng đến SKU thứ i / Tổng giá trị toàn bộ danh mục. Ngưỡng chuẩn: A (<= 80%), B (> 80% đến 95%), C (> 95% đến 100%).
- Hệ số biến thiên (Coefficient of Variation): CV = STDEV.S(sản lượng các tháng) / AVERAGE(sản lượng các tháng). Ngưỡng chuẩn: X (<= 0.5), Y (> 0.5 đến 1.0), Z (> 1.0).
- Số ngày tồn kho (DOH) theo từng ô = (Giá trị tồn kho hiện tại của ô / Giá vốn hàng bán trung bình ngày của ô).

## 7. Lỗi thường gặp & Checklist nghiệm thu

### Lỗi thực tế cần tránh
- [!] Chỉ phân loại ABC theo Doanh thu mà bỏ qua Lợi nhuận gộp dẫn đến ưu tiên vốn cho những mặt hàng bán nhiều nhưng biên lãi cực mỏng hoặc lỗ.
- [!] Đánh giá sai hàng mùa vụ (chỉ bán mạnh 2 tháng Tết) vào nhóm Z và cắt bỏ nguồn cung khiến mất cơ hội doanh thu mùa vụ.
- [!] Phân loại xong nhưng không gắn với hành động cụ thể (ngân sách OTB, lịch kiểm kê, chính sách xả hàng) nên ma trận chỉ mang tính tham khảo.

### Checklist đầu ra bắt buộc
- [ ] Bảng tính ma trận 9 ô ABC-XYZ kèm số lượng SKU, % Doanh thu, % Lợi nhuận và % Giá trị tồn kho của từng ô.
- [ ] Danh sách Top SKU nhóm AX cần bảo vệ tồn kho tuyệt đối và danh sách SKU nhóm CZ cần lập kế hoạch xả kho.
- [ ] Bảng quy định chính sách mua hàng, mức Service Level và tần suất Cycle Count cho 9 phân khúc.
- [ ] Báo cáo đề xuất giải phóng vốn lưu động từ nhóm hàng chậm luân chuyển.

## 8. Hướng dẫn Cài đặt & Cấu trúc Kho

### Cài đặt trực tiếp vào dự án / công cụ AI
```bash
git clone https://github.com/vbc-official/rtl-abc-xyz-inventory-matrix.git
```

- **Antigravity Plugin:** chép thư mục này vào `%USERPROFILE%\.gemini\config\plugins\rtl-abc-xyz-inventory-matrix` (Windows) hoặc `~/.gemini/config/plugins/rtl-abc-xyz-inventory-matrix` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** chép `skills/rtl-abc-xyz-inventory-matrix/` vào `.agents/skills/rtl-abc-xyz-inventory-matrix` hoặc `.claude/skills/rtl-abc-xyz-inventory-matrix`.

### Cấu trúc tệp trong Repository
```text
rtl-abc-xyz-inventory-matrix/
├── SKILL.md                              # Hướng dẫn chuẩn cho AI Agent (YAML + 6 mục)
├── skills/rtl-abc-xyz-inventory-matrix/SKILL.md         # Bản tương thích Plugin/Agents
├── plugin.json                           # Metadata Antigravity Plugin
├── README.md                             # Tài liệu hướng dẫn đầy đủ
└── assets/icon.svg
```

## Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
