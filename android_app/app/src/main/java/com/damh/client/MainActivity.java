package com.damh.client;

import android.Manifest;
import android.content.pm.PackageManager;
import android.location.Location;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.view.View;
import android.widget.Button;
import android.widget.TextView;
import android.widget.Toast;

import androidx.appcompat.app.AlertDialog;
import androidx.appcompat.app.AppCompatActivity;
import androidx.core.app.ActivityCompat;
import androidx.core.content.ContextCompat;

import org.json.JSONObject;

import java.util.UUID;

/**
 * Main Activity - Device Monitoring Client cho Android
 * Lấy IP và vị trí thực từ Android emulator/device
 */
public class MainActivity extends AppCompatActivity {
    
    private static final int PERMISSION_REQUEST_CODE = 100;
    private static final String SERVER_URL = "http://10.0.2.2:5000/api"; // Android emulator -> host
    private static final String USERNAME = "admin";
    private static final String PASSWORD = "admin123";
    
    private TextView statusText;
    private TextView deviceIdText;
    private TextView locationText;
    private TextView ipText;
    private Button startButton;
    private Button stopButton;
    
    private String deviceId;
    private NetworkService networkService;
    private LocationService locationService;
    private ConsentManager consentManager;
    private Handler handler;
    private Runnable pollingRunnable;
    private boolean isRunning = false;
    
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);
        
        // Khởi tạo
        deviceId = generateDeviceId();
        networkService = new NetworkService(SERVER_URL);
        locationService = new LocationService(this);
        consentManager = new ConsentManager(this);
        handler = new Handler(Looper.getMainLooper());
        
        // UI
        statusText = findViewById(R.id.statusText);
        deviceIdText = findViewById(R.id.deviceIdText);
        locationText = findViewById(R.id.locationText);
        ipText = findViewById(R.id.ipText);
        startButton = findViewById(R.id.startButton);
        stopButton = findViewById(R.id.stopButton);
        
        deviceIdText.setText("Device ID: " + deviceId);
        
        // Kiểm tra permissions
        checkPermissions();
        
        // Kiểm tra consent
        checkConsent();
        
        // Buttons
        startButton.setOnClickListener(v -> startMonitoring());
        stopButton.setOnClickListener(v -> stopMonitoring());
        
        // Lấy IP từ Android
        updateIpAddress();
        
        // Tự động kiểm tra và bật giám sát nếu Python client đã bật
        autoStartMonitoringIfNeeded();
    }
    
    /**
     * Tự động bật giám sát nếu Python client đã bật giám sát
     * Kiểm tra trạng thái từ server và tự động bật nếu cần
     */
    private void autoStartMonitoringIfNeeded() {
        if (!consentManager.hasConsent(deviceId)) {
            return; // Chưa có consent, không làm gì
        }
        
        // Đăng nhập trước để có token
        new Thread(() -> {
            boolean loginSuccess = networkService.login(deviceId, USERNAME, PASSWORD, 
                consentManager.hasConsent(deviceId), 
                consentManager.getConsentTimestamp(deviceId));
            
            if (loginSuccess) {
                // Kiểm tra trạng thái giám sát từ server
                networkService.getMonitoringStatus(deviceId, isMonitoring -> {
                    if (isMonitoring) {
                        // Python client đã bật giám sát, tự động bật trong Android app
                        runOnUiThread(() -> {
                            statusText.setText("Status: Đã kết nối với server");
                            isRunning = true;
                            startButton.setEnabled(false);
                            stopButton.setEnabled(true);
                            
                            // Bắt đầu polling
                            startPolling();
                            
                            Toast.makeText(this, "Tự động bật giám sát (Python client đã bật)", 
                                Toast.LENGTH_SHORT).show();
                        });
                    }
                });
            }
        }).start();
    }
    
    private String generateDeviceId() {
        // Tạo device ID từ ANDROID_ID của thiết bị
        // Mỗi thiết bị sẽ có device ID duy nhất
        String androidId = android.provider.Settings.Secure.getString(
            getContentResolver(), 
            android.provider.Settings.Secure.ANDROID_ID
        );
        return "ANDROID_" + androidId.substring(0, Math.min(8, androidId.length())).toUpperCase();
    }
    
    private void checkPermissions() {
        String[] permissions = {
            Manifest.permission.INTERNET,
            Manifest.permission.ACCESS_FINE_LOCATION,
            Manifest.permission.ACCESS_COARSE_LOCATION,
            Manifest.permission.CAMERA
        };
        
        boolean allGranted = true;
        for (String permission : permissions) {
            if (ContextCompat.checkSelfPermission(this, permission) 
                    != PackageManager.PERMISSION_GRANTED) {
                allGranted = false;
                break;
            }
        }
        
        if (!allGranted) {
            ActivityCompat.requestPermissions(this, permissions, PERMISSION_REQUEST_CODE);
        }
    }
    
    private void checkConsent() {
        if (!consentManager.hasConsent(deviceId)) {
            showConsentDialog();
        }
    }
    
    private void showConsentDialog() {
        new AlertDialog.Builder(this)
            .setTitle("🔒 Yêu Cầu Đồng Ý - Privacy Consent")
            .setMessage("Ứng dụng giám sát thiết bị cần sự đồng ý của bạn để hoạt động.\n\n" +
                    "📋 DỮ LIỆU SẼ ĐƯỢC THU THẬP:\n" +
                    "• Trạng thái kết nối Internet\n" +
                    "• Ảnh chụp màn hình\n" +
                    "• Ảnh từ camera\n" +
                    "• Vị trí địa lý (GPS)\n\n" +
                    "🎯 MỤC ĐÍCH: Giám sát an toàn thông tin\n\n" +
                    "⚠️ LƯU Ý: Dữ liệu được mã hóa AES-256 trước khi gửi")
            .setPositiveButton("Đồng Ý", (dialog, which) -> {
                consentManager.saveConsent(deviceId, true);
                Toast.makeText(this, "Đã đồng ý. Ứng dụng sẽ hoạt động.", Toast.LENGTH_SHORT).show();
                // Sau khi đồng ý, tự động kiểm tra và bật giám sát nếu Python client đã bật
                autoStartMonitoringIfNeeded();
            })
            .setNegativeButton("Từ Chối", (dialog, which) -> {
                consentManager.saveConsent(deviceId, false);
                Toast.makeText(this, "Đã từ chối. Ứng dụng sẽ thoát.", Toast.LENGTH_SHORT).show();
                finish();
            })
            .setCancelable(false)
            .show();
    }
    
    private void updateIpAddress() {
        new Thread(() -> {
            try {
                // Lấy IP từ Android
                java.net.NetworkInterface networkInterface = 
                    java.net.NetworkInterface.getNetworkInterfaces().nextElement();
                java.util.Enumeration<java.net.InetAddress> addresses = 
                    networkInterface.getInetAddresses();
                
                String ip = "Unknown";
                while (addresses.hasMoreElements()) {
                    java.net.InetAddress address = addresses.nextElement();
                    if (!address.isLoopbackAddress() && 
                        address instanceof java.net.Inet4Address) {
                        ip = address.getHostAddress();
                        break;
                    }
                }
                
                final String finalIp = ip;
                runOnUiThread(() -> ipText.setText("IP Address: " + finalIp));
            } catch (Exception e) {
                runOnUiThread(() -> ipText.setText("IP Address: Error"));
            }
        }).start();
    }
    
    private void startMonitoring() {
        if (!consentManager.hasConsent(deviceId)) {
            Toast.makeText(this, "Cần có consent trước khi bắt đầu", Toast.LENGTH_SHORT).show();
            checkConsent();
            return;
        }
        
        isRunning = true;
        startButton.setEnabled(false);
        stopButton.setEnabled(true);
        statusText.setText("Status: Đang chạy...");
        
        // Đăng nhập
        new Thread(() -> {
            boolean loginSuccess = networkService.login(deviceId, USERNAME, PASSWORD, 
                consentManager.hasConsent(deviceId), 
                consentManager.getConsentTimestamp(deviceId));
            
            runOnUiThread(() -> {
                if (loginSuccess) {
                    statusText.setText("Status: Đã kết nối với server");
                    Toast.makeText(this, "Đăng nhập thành công!", Toast.LENGTH_SHORT).show();
                    
                    // Báo server: bắt đầu giám sát
                    networkService.updateMonitoringStatus(deviceId, true);
                    
                    // Bắt đầu polling
                    startPolling();
                } else {
                    statusText.setText("Status: Lỗi đăng nhập");
                    Toast.makeText(this, "Đăng nhập thất bại!", Toast.LENGTH_SHORT).show();
                    isRunning = false;
                    startButton.setEnabled(true);
                    stopButton.setEnabled(false);
                }
            });
        }).start();
    }
    
    private void stopMonitoring() {
        isRunning = false;
        startButton.setEnabled(true);
        stopButton.setEnabled(false);
        statusText.setText("Status: Đã dừng");
        
        // Báo server: dừng giám sát
        networkService.updateMonitoringStatus(deviceId, false);
        
        if (pollingRunnable != null) {
            handler.removeCallbacks(pollingRunnable);
        }
    }
    
    private void startPolling() {
        pollingRunnable = new Runnable() {
            @Override
            public void run() {
                if (!isRunning) return;
                
                // Lấy lệnh từ server
                new Thread(() -> {
                    // Poll commands
                    networkService.getCommands(deviceId, commands -> {
                        // Xử lý commands
                        for (String command : commands) {
                            executeCommand(command);
                        }
                    });
                    
                    // Cập nhật location
                    updateLocation();
                    
                    // Kiểm tra geofence
                    checkGeofence();
                }).start();
                
                // Lặp lại sau 5 giây
                handler.postDelayed(this, 5000);
            }
        };
        
        handler.post(pollingRunnable);
    }
    
    private void updateLocation() {
        locationService.getCurrentLocation(location -> {
            if (location != null) {
                double lat = location.getLatitude();
                double lon = location.getLongitude();
                
                runOnUiThread(() -> {
                    locationText.setText(String.format("Location: %.6f, %.6f", lat, lon));
                });
                
                // Gửi location về server (nếu có lệnh)
                // networkService.sendLocation(deviceId, lat, lon);
            }
        });
    }
    
    private void executeCommand(String command) {
        runOnUiThread(() -> {
            Toast.makeText(this, "Nhận lệnh: " + command, Toast.LENGTH_SHORT).show();
        });
        
        new Thread(() -> {
            switch (command) {
                case "check_internet":
                    networkService.checkInternet(deviceId, result -> {
                        // Xử lý kết quả
                    });
                    break;
                    
                case "location":
                    updateLocation();
                    Location loc = locationService.getLastKnownLocation();
                    if (loc != null) {
                        networkService.sendLocation(deviceId, 
                            loc.getLatitude(), loc.getLongitude());
                    }
                    break;
                    
                case "screenshot":
                    // Chụp screenshot (cần root hoặc accessibility service)
                    Toast.makeText(this, "Screenshot không hỗ trợ trên Android thường", 
                        Toast.LENGTH_SHORT).show();
                    break;
                    
                case "camera":
                    // Mở camera để chụp ảnh
                    Toast.makeText(this, "Camera: Cần implement camera activity", 
                        Toast.LENGTH_SHORT).show();
                    break;
            }
        }).start();
    }
    
    private void checkGeofence() {
        // Kiểm tra geofence (cần implement)
        // Tải geofences từ server và kiểm tra vị trí hiện tại
    }
    
    @Override
    protected void onDestroy() {
        super.onDestroy();
        stopMonitoring();
        locationService.stop();
    }
}
