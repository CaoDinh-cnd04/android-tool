# Script de build va chay Android app tu terminal
# Su dung Gradle va ADB

param(
    [string]$DeviceId = ""
)

$ErrorActionPreference = "Stop"

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "BUILD VA CHAY ANDROID APP" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""

# Kiem tra Gradle
Write-Host "[1/4] Kiem tra Gradle..." -ForegroundColor Yellow
$gradleCommand = $null

# Thu tim Gradle wrapper truoc (khuyen nghi)
if (Test-Path "gradlew.bat") {
    Write-Host "[OK] Tim thay Gradle wrapper" -ForegroundColor Green
    $gradleCommand = ".\gradlew.bat"
} else {
    # Thu tim Gradle trong PATH
    try {
        $null = & gradle --version 2>&1
        if ($LASTEXITCODE -eq 0) {
            Write-Host "[OK] Gradle da cai dat (trong PATH)" -ForegroundColor Green
            $gradleCommand = "gradle"
        }
    } catch {
        # Khong co trong PATH, tim trong Android Studio
        $gradlePaths = @(
            "$env:LOCALAPPDATA\Android\Sdk\cmdline-tools\latest\bin\gradle.bat",
            "$env:USERPROFILE\.gradle\wrapper\dists\*",
            "C:\Program Files\Android\Android Studio\gradle\gradle-*\bin\gradle.bat"
        )
        
        # Tim Gradle trong Android Studio
        $androidStudioGradle = Get-ChildItem -Path "$env:LOCALAPPDATA\Android\Sdk" -Filter "gradle*" -Recurse -ErrorAction SilentlyContinue | Where-Object { $_.Name -eq "gradle.bat" -or $_.Name -eq "gradle.exe" } | Select-Object -First 1
        
        if ($androidStudioGradle) {
            $gradleCommand = $androidStudioGradle.FullName
            Write-Host "[OK] Tim thay Gradle trong Android Studio: $gradleCommand" -ForegroundColor Green
        }
    }
}

if (-not $gradleCommand) {
    Write-Host "[X] Gradle chua duoc cai dat hoac khong tim thay!" -ForegroundColor Red
    Write-Host "    Vui long:" -ForegroundColor Yellow
    Write-Host "    1. Cai dat Android Studio (co kem Gradle)" -ForegroundColor White
    Write-Host "    2. Hoac cai dat Gradle: https://gradle.org/install/" -ForegroundColor White
    Write-Host "    3. Hoac su dung Android Studio de build app" -ForegroundColor White
    Write-Host "" -ForegroundColor White
    Write-Host "    KHUYEN NGHI: Su dung Android Studio de mo project va build" -ForegroundColor Yellow
    exit 1
}

# Kiem tra ADB
Write-Host "[2/4] Kiem tra ADB..." -ForegroundColor Yellow
$adbPath = $null

# Tim ADB trong cac vi tri thuong gap
$possiblePaths = @(
    "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe",
    "$env:USERPROFILE\AppData\Local\Android\Sdk\platform-tools\adb.exe",
    "C:\Android\Sdk\platform-tools\adb.exe",
    "$env:ANDROID_HOME\platform-tools\adb.exe"
)

# Thu tim ADB trong PATH truoc
try {
    $null = & adb version 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "[OK] ADB da cai dat (trong PATH)" -ForegroundColor Green
        $adbPath = "adb"
    }
} catch {
    # Khong co trong PATH, tim trong cac vi tri thuong gap
    foreach ($path in $possiblePaths) {
        if (Test-Path $path) {
            $adbPath = $path
            Write-Host "[OK] Tim thay ADB: $path" -ForegroundColor Green
            # Them vao PATH tam thoi cho session nay
            $adbDir = Split-Path $path -Parent
            $env:Path += ";$adbDir"
            break
        }
    }
}

if (-not $adbPath) {
    Write-Host "[X] ADB chua duoc cai dat hoac khong tim thay!" -ForegroundColor Red
    Write-Host "    Vui long:" -ForegroundColor Yellow
    Write-Host "    1. Cai dat Android Studio" -ForegroundColor White
    Write-Host "    2. Hoac cai dat Android SDK Platform Tools" -ForegroundColor White
    Write-Host "    3. Them vao PATH: Android SDK\platform-tools" -ForegroundColor White
    Write-Host "" -ForegroundColor White
    Write-Host "    Hoac chay: .\install_adb.ps1 de kiem tra" -ForegroundColor Yellow
    exit 1
}

# Kiem tra device/emulator
Write-Host "[3/4] Kiem tra Android device/emulator..." -ForegroundColor Yellow
if ($adbPath -and $adbPath -ne "adb") {
    $adbCommand = $adbPath
} else {
    $adbCommand = "adb"
}
$devices = & $adbCommand devices 2>&1 | Select-String -Pattern "device$"
if ($devices) {
    $deviceCount = ($devices | Measure-Object).Count
    Write-Host "[OK] Tim thay $deviceCount device(s)" -ForegroundColor Green
    foreach ($device in $devices) {
        $deviceId = ($device -split "\s+")[0]
        Write-Host "    - $deviceId" -ForegroundColor Gray
    }
} else {
    Write-Host "[X] Khong tim thay Android device hoac emulator!" -ForegroundColor Red
    Write-Host "    Vui long:" -ForegroundColor Yellow
    Write-Host "    1. Khoi dong Android emulator" -ForegroundColor White
    Write-Host "    2. Hoac ket noi Android device qua USB" -ForegroundColor White
    Write-Host "    3. Kiem tra: adb devices" -ForegroundColor White
    exit 1
}

# Build APK
Write-Host "[4/4] Dang build APK..." -ForegroundColor Yellow
cd $PSScriptRoot

Write-Host "    Su dung: $gradleCommand" -ForegroundColor Gray
& $gradleCommand assembleDebug

if ($LASTEXITCODE -ne 0) {
    Write-Host "[X] Build that bai!" -ForegroundColor Red
    exit 1
}

Write-Host "[OK] Build thanh cong!" -ForegroundColor Green

# Tim APK
$apkPath = Get-ChildItem -Path "app\build\outputs\apk\debug" -Filter "*.apk" -Recurse | Select-Object -First 1

if (-not $apkPath) {
    Write-Host "[X] Khong tim thay APK!" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "APK: $($apkPath.FullName)" -ForegroundColor Cyan

# Cai dat va chay
Write-Host ""
Write-Host "Dang cai dat APK..." -ForegroundColor Yellow
& $adbCommand install -r $apkPath.FullName

if ($LASTEXITCODE -ne 0) {
    Write-Host "[X] Cai dat that bai!" -ForegroundColor Red
    exit 1
}

Write-Host "[OK] Cai dat thanh cong!" -ForegroundColor Green

# Chay app
Write-Host ""
Write-Host "Dang khoi dong app..." -ForegroundColor Yellow
& $adbCommand shell am start -n com.damh.client/.MainActivity

if ($LASTEXITCODE -eq 0) {
    Write-Host "[OK] App da duoc khoi dong!" -ForegroundColor Green
} else {
    Write-Host "[!] Co the app da duoc khoi dong hoac co loi" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "HOAN TAT!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Luu y:" -ForegroundColor Yellow
Write-Host "- Dam bao SERVER dang chay tren localhost:5000" -ForegroundColor White
Write-Host "- App se ket noi qua: http://10.0.2.2:5000/api" -ForegroundColor White
Write-Host ""
