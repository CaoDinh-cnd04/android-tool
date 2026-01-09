# Script de tao launcher icons cho Android app
# Su dung ImageMagick hoac tao file XML don gian

$resDir = "app\src\main\res"

# Tao thu muc neu chua co
$mipmapDirs = @("mipmap-mdpi", "mipmap-hdpi", "mipmap-xhdpi", "mipmap-xxhdpi", "mipmap-xxxhdpi", "mipmap-anydpi-v26")
foreach ($dir in $mipmapDirs) {
    $fullPath = Join-Path $resDir $dir
    if (-not (Test-Path $fullPath)) {
        New-Item -ItemType Directory -Path $fullPath -Force | Out-Null
    }
}

Write-Host "Dang tao launcher icons..." -ForegroundColor Yellow

# Tao adaptive icon XML (Android 8.0+)
$adaptiveIconXml = @"
<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@color/ic_launcher_background"/>
    <foreground android:drawable="@mipmap/ic_launcher_foreground"/>
</adaptive-icon>
"@

$adaptiveIconPath = Join-Path $resDir "mipmap-anydpi-v26\ic_launcher.xml"
$adaptiveIconPathRound = Join-Path $resDir "mipmap-anydpi-v26\ic_launcher_round.xml"
$adaptiveIconXml | Out-File -FilePath $adaptiveIconPath -Encoding UTF8
$adaptiveIconXml | Out-File -FilePath $adaptiveIconPathRound -Encoding UTF8

# Tao color resource
$colorDir = Join-Path $resDir "values"
if (-not (Test-Path $colorDir)) {
    New-Item -ItemType Directory -Path $colorDir -Force | Out-Null
}

$colorsXml = @"
<?xml version="1.0" encoding="utf-8"?>
<resources>
    <color name="ic_launcher_background">#3DDC84</color>
</resources>
"@

$colorsPath = Join-Path $colorDir "colors.xml"
$colorsXml | Out-File -FilePath $colorsPath -Encoding UTF8

# Tao foreground drawable don gian
$drawableDir = Join-Path $resDir "mipmap-mdpi"
$foregroundXml = @"
<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
    <group
        android:scaleX="0.5"
        android:scaleY="0.5"
        android:translateX="27"
        android:translateY="27">
        <path
            android:fillColor="#FFFFFF"
            android:pathData="M54,27C40.2,27 29,38.2 29,52C29,65.8 40.2,77 54,77C67.8,77 79,65.8 79,52C79,38.2 67.8,27 54,27ZM54,70C44.1,70 36,61.9 36,52C36,42.1 44.1,34 54,34C63.9,34 72,42.1 72,52C72,61.9 63.9,70 54,70Z"/>
    </group>
</vector>
"@

$foregroundPath = Join-Path $resDir "mipmap-mdpi\ic_launcher_foreground.xml"
$foregroundXml | Out-File -FilePath $foregroundPath -Encoding UTF8

# Copy foreground to other densities
$foregroundXml | Out-File -FilePath (Join-Path $resDir "mipmap-hdpi\ic_launcher_foreground.xml") -Encoding UTF8
$foregroundXml | Out-File -FilePath (Join-Path $resDir "mipmap-xhdpi\ic_launcher_foreground.xml") -Encoding UTF8
$foregroundXml | Out-File -FilePath (Join-Path $resDir "mipmap-xxhdpi\ic_launcher_foreground.xml") -Encoding UTF8
$foregroundXml | Out-File -FilePath (Join-Path $resDir "mipmap-xxxhdpi\ic_launcher_foreground.xml") -Encoding UTF8

# Tao legacy icon (don gian hon - chi la XML vector)
$legacyIconXml = @"
<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="48dp"
    android:height="48dp"
    android:viewportWidth="48"
    android:viewportHeight="48">
    <path
        android:fillColor="#3DDC84"
        android:pathData="M24,4C13.5,4 5,12.5 5,23C5,33.5 13.5,42 24,42C34.5,42 43,33.5 43,23C43,12.5 34.5,4 24,4ZM24,38C16.3,38 10,31.7 10,24C10,16.3 16.3,10 24,10C31.7,10 38,16.3 38,24C38,31.7 31.7,38 24,38Z"/>
</vector>
"@

# Copy legacy icon to all densities
foreach ($dir in @("mipmap-mdpi", "mipmap-hdpi", "mipmap-xhdpi", "mipmap-xxhdpi", "mipmap-xxxhdpi")) {
    $legacyIconPath = Join-Path $resDir "$dir\ic_launcher.xml"
    $legacyIconPathRound = Join-Path $resDir "$dir\ic_launcher_round.xml"
    $legacyIconXml | Out-File -FilePath $legacyIconPath -Encoding UTF8
    $legacyIconXml | Out-File -FilePath $legacyIconPathRound -Encoding UTF8
}

Write-Host "[OK] Da tao launcher icons!" -ForegroundColor Green
Write-Host "    - Adaptive icons (Android 8.0+)" -ForegroundColor Gray
Write-Host "    - Legacy icons (Android < 8.0)" -ForegroundColor Gray
Write-Host "    - Foreground drawable" -ForegroundColor Gray
Write-Host "    - Background color" -ForegroundColor Gray
Write-Host ""
Write-Host "Ban co the build lai app!" -ForegroundColor Cyan
