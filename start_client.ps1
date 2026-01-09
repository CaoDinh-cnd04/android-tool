# Script khởi động client đơn giản
# Có thể chạy với device_id khác nhau

param(
    [string]$DeviceID = "ANDROID_EMU_001",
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
Write-Host "Device ID: $DeviceID" -ForegroundColor Yellow
Write-Host "Username: $Username" -ForegroundColor Yellow
Write-Host "Server: $Server" -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Green
Write-Host ""

python client/agent.py --device-id $DeviceID --username $Username --password $Password --poll --server $Server
