#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="203"
SKILL_SLUG="rtl-abc-xyz-inventory-matrix"
REPO_URL="https://github.com/vbc-official/rtl-abc-xyz-inventory-matrix.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Dữ liệu bán hàng theo SKU" "Doanh số bán, số lượng xuất bán và giá vốn hàng bán (COGS) theo từng tháng trong 6-12 tháng."
  printf '  - %s: %s\n' "Số liệu tồn kho hiện tại" "Số lượng tồn kho cuối kỳ và giá trị tồn kho tính theo giá vốn bình quân gia quyền hoặc FIFO."
  printf '  - %s: %s\n' "Biên lợi nhuận gộp" "Lợi nhuận gộp từng SKU (để cân nhắc phân loại ABC theo Lợi nhuận gộp thay vì chỉ Doanh thu)."
  printf '  - %s: %s\n' "Vòng đời sản phẩm" "Phân biệt hàng mới ra mắt (chưa đủ lịch sử 6 tháng) và hàng sắp ngừng kinh doanh."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Bảng tính ma trận 9 ô ABC-XYZ kèm số lượng SKU, % Doanh thu, % Lợi nhuận và % Giá trị tồn kho của từng ô."
  printf '%s\n' "2. [ ] Danh sách Top SKU nhóm AX cần bảo vệ tồn kho tuyệt đối và danh sách SKU nhóm CZ cần lập kế hoạch xả kho."
  printf '%s\n' "3. [ ] Bảng quy định chính sách mua hàng, mức Service Level và tần suất Cycle Count cho 9 phân khúc."
  printf '%s\n' "4. [ ] Báo cáo đề xuất giải phóng vốn lưu động từ nhóm hàng chậm luân chuyển."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
