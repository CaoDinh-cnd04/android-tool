# Script khởi động client - Tự động phát hiện device ID từ consent
# Tự động kiểm tra và chạy server nếu chưa chạy

param(
    [string]$DeviceID = "",
    [string]$Username = "admin",
    [string]$Password = "admin123",
    [string]$Server = "http://localhost:5000"
)

cd D:\DAMH
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "KHOI DONG CLIENT AGENT" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green

# Kiểm tra server có đang chạy không
Write-Host "[*] Dang kiem tra server..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "$Server/api/health" -TimeoutSec 3 -UseBasicParsing -ErrorAction Stop
    Write-Host "[OK] Server dang chay!" -ForegroundColor Green
} catch {
    Write-Host "[!] Server chua chay hoac khong ket noi duoc!" -ForegroundColor Red
    Write-Host "[*] Dang khoi dong server..." -ForegroundColor Yellow
    
    # Chạy server trong cửa sổ PowerShell mới
    Start-Process powershell -ArgumentList @(
        "-NoExit",
        "-Command",
        "cd D:\DAMH; `$env:Path = [System.Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [System.Environment]::GetEnvironmentVariable('Path','User'); python server/run.py"
    )
    
    # Đợi server khởi động (tối đa 10 giây)
    Write-Host "[*] Cho server khoi dong (toi da 10 giay)..." -ForegroundColor Yellow
    $maxWait = 10
    $waited = 0
    $serverReady = $false
    
    while ($waited -lt $maxWait) {
        Start-Sleep -Seconds 1
        $waited++
        try {
            $response = Invoke-WebRequest -Uri "$Server/api/health" -TimeoutSec 2 -UseBasicParsing -ErrorAction Stop
            $serverReady = $true
            Write-Host "[OK] Server da san sang!" -ForegroundColor Green
            break
        } catch {
            Write-Host "." -NoNewline -ForegroundColor Gray
        }
    }
    
    if (-not $serverReady) {
        Write-Host ""
        Write-Host "[!] Server chua san sang sau $maxWait giay" -ForegroundColor Yellow
        Write-Host "[!] Co the server dang khoi dong, thu chay lai script sau vai giay" -ForegroundColor Yellow
        Write-Host ""
    }
}

# Nếu không có DeviceID, thử đọc từ consent.json
if ([string]::IsNullOrEmpty($DeviceID)) {
    $consentFile = "client\consent.json"
    if (Test-Path $consentFile) {
        try {
            $consentData = Get-Content $consentFile -Raw | ConvertFrom-Json
            $DeviceID = $consentData.device_id
            Write-Host "[OK] Tim thay device ID tu consent.json: $DeviceID" -ForegroundColor Green
        } catch {
            Write-Host "[!] Khong the doc device ID tu consent.json" -ForegroundColor Yellow
        }
    }
}

# Nếu vẫn không có DeviceID, hỏi người dùng
if ([string]::IsNullOrEmpty($DeviceID)) {
    Write-Host ""
    Write-Host "Khong tim thay device ID!" -ForegroundColor Yellow
    Write-Host "Vui long nhap device ID" -ForegroundColor White
    $DeviceID = Read-Host "Device ID"
    
    if ([string]::IsNullOrEmpty($DeviceID)) {
        Write-Host "[X] Device ID khong duoc de trong!" -ForegroundColor Red
        exit 1
    }
}

Write-Host ""
Write-Host "Device ID: $DeviceID" -ForegroundColor Yellow
Write-Host "Username: $Username" -ForegroundColor Yellow
Write-Host "Server: $Server" -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "LUU Y:" -ForegroundColor Cyan
Write-Host "  - Python client se cho Android app bat giam sat" -ForegroundColor White
Write-Host "  - Neu Android app chua bat, client se cho toi da 5 phut" -ForegroundColor White
Write-Host "  - Khi Android app bat giam sat, client se tu dong ket noi" -ForegroundColor White
Write-Host "  - Neu Android app dung giam sat, client se tam dung polling" -ForegroundColor White
Write-Host ""
Write-Host "Dang khoi dong client..." -ForegroundColor Yellow
Write-Host ""

python client/agent.py --device-id $DeviceID --username $Username --password $Password --poll --server $Server
