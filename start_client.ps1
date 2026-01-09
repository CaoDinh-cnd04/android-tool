# Script khởi động client đơn giản
cd D:\DAMH
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")
python client/agent.py --device-id ANDROID_EMU_001 --username admin --password admin123 --poll --server http://localhost:5000
