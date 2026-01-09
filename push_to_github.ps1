# Script để đẩy code lên GitHub
# Sử dụng: .\push_to_github.ps1 -Username YOUR_USERNAME

param(
    [Parameter(Mandatory=$true)]
    [string]$Username
)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Đẩy Code Lên GitHub" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Kiểm tra git đã được cài chưa
try {
    $gitVersion = git --version
    Write-Host "[OK] Git đã được cài đặt: $gitVersion" -ForegroundColor Green
} catch {
    Write-Host "[X] Git chưa được cài đặt!" -ForegroundColor Red
    Write-Host "Vui lòng cài Git từ: https://git-scm.com/downloads" -ForegroundColor Yellow
    exit 1
}

# Kiểm tra đã có remote chưa
$remoteExists = git remote -v | Select-String "origin"
if ($remoteExists) {
    Write-Host "[!] Remote 'origin' đã tồn tại" -ForegroundColor Yellow
    $overwrite = Read-Host "Bạn có muốn ghi đè? (y/n)"
    if ($overwrite -ne "y") {
        Write-Host "[*] Hủy bỏ" -ForegroundColor Yellow
        exit 0
    }
    git remote remove origin
}

# Thêm remote
$repoUrl = "https://github.com/$Username/android-tool.git"
Write-Host "[*] Đang thêm remote repository..." -ForegroundColor Yellow
Write-Host "    URL: $repoUrl" -ForegroundColor Gray

git remote add origin $repoUrl

if ($LASTEXITCODE -ne 0) {
    Write-Host "[X] Lỗi khi thêm remote!" -ForegroundColor Red
    exit 1
}

Write-Host "[OK] Đã thêm remote" -ForegroundColor Green
Write-Host ""

# Đổi tên branch thành main
Write-Host "[*] Đang đổi tên branch thành 'main'..." -ForegroundColor Yellow
git branch -M main

Write-Host "[OK] Đã đổi tên branch" -ForegroundColor Green
Write-Host ""

# Kiểm tra có thay đổi chưa commit không
$status = git status --porcelain
if ($status) {
    Write-Host "[!] Có thay đổi chưa commit:" -ForegroundColor Yellow
    Write-Host $status -ForegroundColor Gray
    $commit = Read-Host "Bạn có muốn commit trước khi push? (y/n)"
    if ($commit -eq "y") {
        $message = Read-Host "Nhập message cho commit"
        if (-not $message) {
            $message = "Update: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
        }
        git add .
        git commit -m $message
        Write-Host "[OK] Đã commit" -ForegroundColor Green
    }
}

# Push lên GitHub
Write-Host ""
Write-Host "[*] Đang đẩy code lên GitHub..." -ForegroundColor Yellow
Write-Host "    Repository: $repoUrl" -ForegroundColor Gray
Write-Host ""

git push -u origin main

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host "[OK] Đã đẩy code lên GitHub thành công!" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Repository URL:" -ForegroundColor Yellow
    Write-Host "https://github.com/$Username/android-tool" -ForegroundColor Cyan
    Write-Host ""
} else {
    Write-Host ""
    Write-Host "[X] Lỗi khi push!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Có thể do:" -ForegroundColor Yellow
    Write-Host "1. Repository chưa được tạo trên GitHub" -ForegroundColor White
    Write-Host "2. Chưa xác thực (cần Personal Access Token)" -ForegroundColor White
    Write-Host "3. Repository không tồn tại hoặc không có quyền truy cập" -ForegroundColor White
    Write-Host ""
    Write-Host "Xem hướng dẫn trong: GIT_SETUP.md" -ForegroundColor Yellow
}
