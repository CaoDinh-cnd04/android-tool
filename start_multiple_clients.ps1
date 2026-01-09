# Script để chạy nhiều client trên nhiều thiết bị cùng lúc
# Mỗi client sẽ chạy trong một cửa sổ PowerShell riêng

param(
    [string]$Server = "http://localhost:5000",
    [string]$Username = "admin",
    [string]$Password = "admin123"
)

cd D:\DAMH

# Danh sách các device_id muốn chạy
$DeviceIDs = @(
    "ANDROID_EMU_001",
    "ANDROID_EMU_002",
    "ANDROID_EMU_003",
    "IPHONE_001",
    "SAMSUNG_001"
)

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "KHOI DONG NHIEU CLIENT AGENTS" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host "So luong devices: $($DeviceIDs.Count)" -ForegroundColor Yellow
Write-Host "Server: $Server" -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Green
Write-Host ""

foreach ($DeviceID in $DeviceIDs) {
    Write-Host "Dang khoi dong client cho device: $DeviceID" -ForegroundColor Cyan
    
    # Chạy mỗi client trong một cửa sổ PowerShell mới
    Start-Process powershell -ArgumentList @(
        "-NoExit",
        "-Command",
        "cd D:\DAMH; `$env:Path = [System.Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [System.Environment]::GetEnvironmentVariable('Path','User'); python client/agent.py --device-id $DeviceID --username $Username --password $Password --poll --server $Server"
    )
    
    # Đợi một chút giữa các lần khởi động
    Start-Sleep -Seconds 2
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "DA KHOI DONG $($DeviceIDs.Count) CLIENTS!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Moi client se chay trong mot cua so PowerShell riêng." -ForegroundColor Yellow
Write-Host "De dong tat ca, dong cac cua so PowerShell do." -ForegroundColor Yellow
Write-Host ""
