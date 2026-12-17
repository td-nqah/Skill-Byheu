# Quota Guard - Scan Bloat Script
# Quét nhanh các thư mục/tệp tin dung lượng lớn có nguy cơ làm phình Context trong Workspace

param(
    [string]$Path = ".",
    [int]$Top = 10
)

Write-Host "=== QUOTA GUARD: BÁO CÁO TỆP TIN & THƯ MỤC NẶNG ===" -ForegroundColor Cyan

# 1. Kiểm tra các thư mục rác phổ biến chưa được ignore
$suspiciousDirs = @("node_modules", ".git", "dist", "build", "target", "vendor", ".venv", "env", "bin", "obj")
$foundSuspicious = @()

foreach ($dir in $suspiciousDirs) {
    if (Test-Path (Join-Path $Path $dir)) {
        $foundSuspicious += $dir
    }
}

if ($foundSuspicious.Count -gt 0) {
    Write-Host "[CẢNH BÁO] Phát hiện các thư mục rác lớn: $($foundSuspicious -join ', ')" -ForegroundColor Yellow
    Write-Host "-> Tuyệt đối không quét hoặc đọc file đệ quy vào các thư mục này!" -ForegroundColor DarkYellow
}

# 2. Tìm top file dung lượng lớn (> 500KB)
Write-Host "`nTop $Top tệp tin có dung lượng lớn nhất (Nguy cơ đốt token cao nếu đọc toàn bộ):" -ForegroundColor White
Get-ChildItem -Path $Path -File -Recurse -ErrorAction SilentlyContinue |
    Where-Object { 
        $_.FullName -notmatch '\\(\.git|node_modules|dist|build|\.venv|vendor)\\' 
    } |
    Sort-Object Length -Descending |
    Select-Object -First $Top |
    ForEach-Object {
        $sizeMB = [math]::Round($_.Length / 1MB, 2)
        $sizeKB = [math]::Round($_.Length / 1KB, 1)
        if ($sizeMB -ge 1) {
            Write-Host " - [$($sizeMB) MB] $($_.FullName.Replace((Get-Location).Path, ''))" -ForegroundColor Red
        } else {
            Write-Host " - [$($sizeKB) KB] $($_.FullName.Replace((Get-Location).Path, ''))" -ForegroundColor Gray
        }
    }

Write-Host "`n=== KẾT THÚC BÁO CÁO ===" -ForegroundColor Cyan
