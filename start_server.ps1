# Script khởi động server đơn giản
cd D:\DAMH
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")
python server/run.py
