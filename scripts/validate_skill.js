#!/usr/bin/env node
"use strict";

const fs = require("fs");
const path = require("path");

const SKILL_SPEC = {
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
};

function buildTemplate() {
  const tpl = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    tpl[item.field] = "";
  }
  return tpl;
}

function validateInput(payload) {
  const present = [];
  const missing = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const val = payload[item.field];
    if (val === undefined || val === null || String(val).trim() === "") missing.push(item.field);
    else present.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const score = total > 0 ? Math.round((present.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missing.length === 0, readinessPercent: score, presentFields: present, missingFields: missing };
}

function renderFullPlaybook(payload) {
  const val = validateInput(payload || {});
  const out = [
    `# Playbook: [${SKILL_SPEC.id}] ${SKILL_SPEC.title}`,
    `Ready: ${val.ready} (${val.readinessPercent}%)`,
    "",
    "## Steps",
  ];
  SKILL_SPEC.workflowSteps.forEach((s, i) => {
    out.push(`${i + 1}. ${s.stepTitle}`);
    s.actions.forEach((a) => out.push(`   - ${a}`));
  });
  out.push("", "## Rules");
  SKILL_SPEC.rules.forEach((r) => out.push(`- ${r}`));
  return out.join("\n");
}

function main() {
  const args = process.argv.slice(2);
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const target = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(target, JSON.stringify(buildTemplate(), null, 2) + "\n", "utf8");
    console.log("Created template:", target);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const result = validateInput(JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")));
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  if (args.includes("--checklist")) {
    SKILL_SPEC.checklist.forEach((item, i) => console.log(`${i + 1}. [ ] ${item}`));
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    requiredFields: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (require.main === module) {
  main();
}

module.exports = { SKILL_SPEC, buildTemplate, validateInput };
