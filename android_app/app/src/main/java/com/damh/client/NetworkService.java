package com.damh.client;

import android.util.Log;

import org.json.JSONObject;

import java.io.IOException;
import java.util.ArrayList;
import java.util.List;

import okhttp3.Call;
import okhttp3.Callback;
import okhttp3.MediaType;
import okhttp3.OkHttpClient;
import okhttp3.Request;
import okhttp3.RequestBody;
import okhttp3.Response;

/**
 * Network Service - Xử lý giao tiếp với server
 */
public class NetworkService {
    private static final String TAG = "NetworkService";
    private static final MediaType JSON = MediaType.get("application/json; charset=utf-8");
    
    private String serverUrl;
    private String token;
    private OkHttpClient client;
    
    public NetworkService(String serverUrl) {
        this.serverUrl = serverUrl;
        this.client = new OkHttpClient();
    }
    
    public boolean login(String deviceId, String username, String password, 
                        boolean hasConsent, String consentTimestamp) {
        try {
            JSONObject json = new JSONObject();
            json.put("username", username);
            json.put("password", password);
            json.put("device_id", deviceId);
            json.put("has_consent", hasConsent);
            if (consentTimestamp != null) {
                json.put("consent_timestamp", consentTimestamp);
            }
            
            RequestBody body = RequestBody.create(json.toString(), JSON);
            Request request = new Request.Builder()
                .url(serverUrl + "/auth/login")
                .post(body)
                .build();
            
            try (Response response = client.newCall(request).execute()) {
                if (response.isSuccessful()) {
                    String responseBody = response.body().string();
                    JSONObject responseJson = new JSONObject(responseBody);
                    token = responseJson.optString("token");
                    Log.d(TAG, "Login successful, token: " + (token != null ? "received" : "null"));
                    return token != null;
                } else {
                    Log.e(TAG, "Login failed: " + response.code());
                    return false;
                }
            }
        } catch (Exception e) {
            Log.e(TAG, "Login error", e);
            return false;
        }
    }
    
    public void getCommands(String deviceId, CommandsCallback callback) {
        if (token == null) {
            callback.onCommands(new ArrayList<>());
            return;
        }
        
        Request request = new Request.Builder()
            .url(serverUrl + "/client/commands?device_id=" + deviceId)
            .addHeader("Authorization", "Bearer " + token)
            .get()
            .build();
        
        client.newCall(request).enqueue(new Callback() {
            @Override
            public void onFailure(Call call, IOException e) {
                Log.e(TAG, "Get commands error", e);
                callback.onCommands(new ArrayList<>());
            }
            
            @Override
            public void onResponse(Call call, Response response) throws IOException {
                if (response.isSuccessful()) {
                    try {
                        String responseBody = response.body().string();
                        JSONObject json = new JSONObject(responseBody);
                        // Parse commands
                        List<String> commands = new ArrayList<>();
                        // TODO: Parse commands from JSON
                        callback.onCommands(commands);
                    } catch (Exception e) {
                        Log.e(TAG, "Parse commands error", e);
                        callback.onCommands(new ArrayList<>());
                    }
                } else {
                    callback.onCommands(new ArrayList<>());
                }
            }
        });
    }
    
    public void sendLocation(String deviceId, double latitude, double longitude) {
        // TODO: Implement send location với encryption
        Log.d(TAG, "Send location: " + latitude + ", " + longitude);
    }
    
    public void checkInternet(String deviceId, InternetCallback callback) {
        // TODO: Implement check internet
        callback.onResult(true);
    }
    
    /**
     * Lấy trạng thái giám sát từ server
     * @param deviceId Device ID
     * @param callback Callback để nhận kết quả
     */
    public void getMonitoringStatus(String deviceId, MonitoringStatusCallback callback) {
        if (token == null) {
            callback.onStatus(false);
            return;
        }
        
        Request request = new Request.Builder()
            .url(serverUrl + "/client/monitoring-status?device_id=" + deviceId)
            .addHeader("Authorization", "Bearer " + token)
            .get()
            .build();
        
        client.newCall(request).enqueue(new Callback() {
            @Override
            public void onFailure(Call call, IOException e) {
                Log.e(TAG, "Get monitoring status error", e);
                callback.onStatus(false);
            }
            
            @Override
            public void onResponse(Call call, Response response) throws IOException {
                if (response.isSuccessful()) {
                    try {
                        String responseBody = response.body().string();
                        JSONObject json = new JSONObject(responseBody);
                        boolean isMonitoring = json.optBoolean("is_monitoring", false);
                        callback.onStatus(isMonitoring);
                    } catch (Exception e) {
                        Log.e(TAG, "Parse monitoring status error", e);
                        callback.onStatus(false);
                    }
                } else {
                    callback.onStatus(false);
                }
            }
        });
    }
    
    /**
     * Cập nhật trạng thái giám sát lên server
     * @param deviceId Device ID
     * @param isMonitoring true = bắt đầu giám sát, false = dừng giám sát
     */
    public void updateMonitoringStatus(String deviceId, boolean isMonitoring) {
        if (token == null) {
            Log.w(TAG, "Cannot update monitoring status: not logged in");
            return;
        }
        
        try {
            JSONObject json = new JSONObject();
            json.put("device_id", deviceId);
            json.put("is_monitoring", isMonitoring);
            
            RequestBody body = RequestBody.create(json.toString(), JSON);
            Request request = new Request.Builder()
                .url(serverUrl + "/client/monitoring-status")
                .addHeader("Authorization", "Bearer " + token)
                .post(body)
                .build();
            
            client.newCall(request).enqueue(new Callback() {
                @Override
                public void onFailure(Call call, IOException e) {
                    Log.e(TAG, "Update monitoring status error", e);
                }
                
                @Override
                public void onResponse(Call call, Response response) throws IOException {
                    if (response.isSuccessful()) {
                        Log.d(TAG, "Monitoring status updated: " + (isMonitoring ? "started" : "stopped"));
                    } else {
                        Log.e(TAG, "Update monitoring status failed: " + response.code());
                    }
                }
            });
        } catch (Exception e) {
            Log.e(TAG, "Update monitoring status error", e);
        }
    }
    
    public interface CommandsCallback {
        void onCommands(List<String> commands);
    }
    
    public interface InternetCallback {
        void onResult(boolean connected);
    }
    
    public interface MonitoringStatusCallback {
        void onStatus(boolean isMonitoring);
    }
}
