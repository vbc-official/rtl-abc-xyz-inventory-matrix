#!/usr/bin/env python3
"""Python runner and input validator for rtl-abc-xyz-inventory-matrix."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "203",
  "slug": "rtl-abc-xyz-inventory-matrix",
  "title": "Phân loại hàng tồn kho theo ma trận ABC-XYZ tối ưu vốn lưu động",
  "description": "Kết hợp phân tích giá trị đóng góp (ABC theo doanh thu/lợi nhuận gộp) và độ biến động nhu cầu (XYZ theo hệ số biến thiên CV) để xây dựng chiến lược tồn kho, mua hàng và thanh lý riêng cho 9 phân khúc.",
  "category": "Bán lẻ, POS, Kho vận & Chuỗi cung ứng",
  "language": "vi",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Dữ liệu bán hàng theo SKU",
      "detail": "Doanh số bán, số lượng xuất bán và giá vốn hàng bán (COGS) theo từng tháng trong 6-12 tháng."
    },
    {
      "field": "Số liệu tồn kho hiện tại",
      "detail": "Số lượng tồn kho cuối kỳ và giá trị tồn kho tính theo giá vốn bình quân gia quyền hoặc FIFO."
    },
    {
      "field": "Biên lợi nhuận gộp",
      "detail": "Lợi nhuận gộp từng SKU (để cân nhắc phân loại ABC theo Lợi nhuận gộp thay vì chỉ Doanh thu)."
    },
    {
      "field": "Vòng đời sản phẩm",
      "detail": "Phân biệt hàng mới ra mắt (chưa đủ lịch sử 6 tháng) và hàng sắp ngừng kinh doanh."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Chuẩn bị dữ liệu và loại trừ nhiễu",
      "actions": [
        "Tổng hợp doanh thu/lợi nhuận gộp và sản lượng bán theo từng tháng cho các SKU đã kinh doanh tối thiểu 3-6 tháng.",
        "Tách riêng nhóm hàng mới ra mắt (New Launch) để theo dõi riêng, tránh xếp nhầm vào nhóm C/Z."
      ]
    },
    {
      "stepTitle": "Thực hiện phân loại ABC theo giá trị đóng góp",
      "actions": [
        "Sắp xếp SKU theo thứ tự giảm dần của Doanh thu (hoặc Lợi nhuận gộp) và tính tỷ trọng % tích lũy.",
        "Gán nhãn Nhóm A (tích lũy 0-80% giá trị), Nhóm B (80-95% giá trị) và Nhóm C (95-100% giá trị)."
      ]
    },
    {
      "stepTitle": "Thực hiện phân loại XYZ theo độ ổn định nhu cầu",
      "actions": [
        "Tính trung bình bán tháng (Mean) và độ lệch chuẩn (Standard Deviation) của sản lượng bán cho từng SKU.",
        "Tính Hệ số biến thiên CV = Độ lệch chuẩn / Trung bình và gán nhãn: X (CV <= 0.5: ổn định), Y (0.5 < CV <= 1.0: biến động vừa), Z (CV > 1.0: thất thường)."
      ]
    },
    {
      "stepTitle": "Lập ma trận 9 ô ABC-XYZ và đối chiếu tồn kho hiện tại",
      "actions": [
        "Ghép cặp 2 chiều tạo 9 phân khúc (AX, AY, AZ, BX, BY, BZ, CX, CY, CZ) và tính tổng giá trị tồn kho đang nằm ở mỗi ô.",
        "Phát hiện các bất hợp lý như nhóm CZ/CY chiếm tỷ trọng vốn tồn kho quá cao hoặc nhóm AX có số ngày tồn kho (DOH) quá thấp."
      ]
    },
    {
      "stepTitle": "Ban hành chính sách hành động cho từng phân khúc",
      "actions": [
        "Nhóm AX/BX: Đặt hàng tự động, dự trữ Safety Stock vừa đủ, kiểm kê luân phiên tần suất cao (hàng tuần/tháng), giữ tỷ lệ có hàng >= 98%.",
        "Nhóm AZ/BZ: Đặt hàng theo đơn/dự án hoặc tăng Safety Stock có kiểm soát; nhóm CZ: Cắt giảm tồn kho, áp dụng Dropship hoặc khuyến mãi xả hàng thu hồi vốn."
      ]
    }
  ],
  "rules": [
    "Phân loại ABC: Tỷ trọng tích lũy = Tổng giá trị từ SKU đầu bảng đến SKU thứ i / Tổng giá trị toàn bộ danh mục. Ngưỡng chuẩn: A (<= 80%), B (> 80% đến 95%), C (> 95% đến 100%).",
    "Hệ số biến thiên (Coefficient of Variation): CV = STDEV.S(sản lượng các tháng) / AVERAGE(sản lượng các tháng). Ngưỡng chuẩn: X (<= 0.5), Y (> 0.5 đến 1.0), Z (> 1.0).",
    "Số ngày tồn kho (DOH) theo từng ô = (Giá trị tồn kho hiện tại của ô / Giá vốn hàng bán trung bình ngày của ô)."
  ],
  "pitfalls": [
    "Chỉ phân loại ABC theo Doanh thu mà bỏ qua Lợi nhuận gộp dẫn đến ưu tiên vốn cho những mặt hàng bán nhiều nhưng biên lãi cực mỏng hoặc lỗ.",
    "Đánh giá sai hàng mùa vụ (chỉ bán mạnh 2 tháng Tết) vào nhóm Z và cắt bỏ nguồn cung khiến mất cơ hội doanh thu mùa vụ.",
    "Phân loại xong nhưng không gắn với hành động cụ thể (ngân sách OTB, lịch kiểm kê, chính sách xả hàng) nên ma trận chỉ mang tính tham khảo."
  ],
  "checklist": [
    "Bảng tính ma trận 9 ô ABC-XYZ kèm số lượng SKU, % Doanh thu, % Lợi nhuận và % Giá trị tồn kho của từng ô.",
    "Danh sách Top SKU nhóm AX cần bảo vệ tồn kho tuyệt đối và danh sách SKU nhóm CZ cần lập kế hoạch xả kho.",
    "Bảng quy định chính sách mua hàng, mức Service Level và tần suất Cycle Count cho 9 phân khúc.",
    "Báo cáo đề xuất giải phóng vốn lưu động từ nhóm hàng chậm luân chuyển."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
