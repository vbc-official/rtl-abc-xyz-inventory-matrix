<#
.SYNOPSIS
PowerShell runner for standalone skill repository rtl-abc-xyz-inventory-matrix.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/rtl-abc-xyz-inventory-matrix'
)

$ErrorActionPreference = 'Stop'
$SkillId = '203'
$SkillSlug = 'rtl-abc-xyz-inventory-matrix'
$RepoUrl = 'https://github.com/vbc-official/rtl-abc-xyz-inventory-matrix.git'

$RequiredInputs = @(
    @{ Field = 'Dữ liệu bán hàng theo SKU'; Detail = 'Doanh số bán, số lượng xuất bán và giá vốn hàng bán (COGS) theo từng tháng trong 6-12 tháng.' },
    @{ Field = 'Số liệu tồn kho hiện tại'; Detail = 'Số lượng tồn kho cuối kỳ và giá trị tồn kho tính theo giá vốn bình quân gia quyền hoặc FIFO.' },
    @{ Field = 'Biên lợi nhuận gộp'; Detail = 'Lợi nhuận gộp từng SKU (để cân nhắc phân loại ABC theo Lợi nhuận gộp thay vì chỉ Doanh thu).' },
    @{ Field = 'Vòng đời sản phẩm'; Detail = 'Phân biệt hàng mới ra mắt (chưa đủ lịch sử 6 tháng) và hàng sắp ngừng kinh doanh.' }
)
$Checklist = @(
    'Bảng tính ma trận 9 ô ABC-XYZ kèm số lượng SKU, % Doanh thu, % Lợi nhuận và % Giá trị tồn kho của từng ô.',
    'Danh sách Top SKU nhóm AX cần bảo vệ tồn kho tuyệt đối và danh sách SKU nhóm CZ cần lập kế hoạch xả kho.',
    'Bảng quy định chính sách mua hàng, mức Service Level và tần suất Cycle Count cho 9 phân khúc.',
    'Báo cáo đề xuất giải phóng vốn lưu động từ nhóm hàng chậm luân chuyển.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Phân loại hàng tồn kho theo ma trận ABC-XYZ tối ưu vốn lưu động'
            Category = 'Bán lẻ, POS, Kho vận & Chuỗi cung ứng'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
