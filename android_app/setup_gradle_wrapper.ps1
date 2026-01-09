# Script de tai va cai dat Gradle wrapper jar

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "CAI DAT GRADLE WRAPPER" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""

$wrapperDir = "gradle\wrapper"
$jarPath = "$wrapperDir\gradle-wrapper.jar"

# Kiem tra xem da co chua
if (Test-Path $jarPath) {
    Write-Host "[OK] gradle-wrapper.jar da co san!" -ForegroundColor Green
    exit 0
}

# Tao thu muc neu chua co
if (-not (Test-Path $wrapperDir)) {
    New-Item -ItemType Directory -Path $wrapperDir -Force | Out-Null
    Write-Host "[OK] Da tao thu muc: $wrapperDir" -ForegroundColor Green
}

Write-Host "Dang tai gradle-wrapper.jar..." -ForegroundColor Yellow

# Doc gradle version tu properties
$propertiesPath = "$wrapperDir\gradle-wrapper.properties"
if (Test-Path $propertiesPath) {
    $props = Get-Content $propertiesPath
    $gradleVersion = ($props | Select-String "gradle-(\d+\.\d+)" | ForEach-Object { $_.Matches[0].Groups[1].Value })
    if ($gradleVersion) {
        Write-Host "Gradle version: $gradleVersion" -ForegroundColor Gray
    }
}

# URL de tai gradle-wrapper.jar
$wrapperUrl = "https://raw.githubusercontent.com/gradle/gradle/v8.2.0/gradle/wrapper/gradle-wrapper.jar"

try {
    Write-Host "Dang tai tu: $wrapperUrl" -ForegroundColor Gray
    Invoke-WebRequest -Uri $wrapperUrl -OutFile $jarPath -UseBasicParsing
    Write-Host "[OK] Da tai thanh cong gradle-wrapper.jar!" -ForegroundColor Green
    Write-Host "    File: $jarPath" -ForegroundColor Gray
} catch {
    Write-Host "[X] Khong the tai gradle-wrapper.jar tu internet!" -ForegroundColor Red
    Write-Host "    Loi: $($_.Exception.Message)" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "CAC CACH KHAC:" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Cach 1: Tai thu cong" -ForegroundColor Cyan
    Write-Host "  1. Tai: https://github.com/gradle/gradle/raw/v8.2.0/gradle/wrapper/gradle-wrapper.jar" -ForegroundColor White
    Write-Host "  2. Luu vao: $jarPath" -ForegroundColor White
    Write-Host ""
    Write-Host "Cach 2: Su dung Gradle de tao wrapper" -ForegroundColor Cyan
    Write-Host "  gradle wrapper" -ForegroundColor White
    Write-Host ""
    Write-Host "Cach 3: Su dung Android Studio" -ForegroundColor Cyan
    Write-Host "  - Mo project trong Android Studio" -ForegroundColor White
    Write-Host "  - Android Studio se tu dong tai Gradle wrapper" -ForegroundColor White
    Write-Host ""
    exit 1
}

Write-Host ""
Write-Host "[OK] Gradle wrapper da san sang!" -ForegroundColor Green
Write-Host "    Ban co the chay: .\build_and_run.ps1" -ForegroundColor Cyan
Write-Host ""
