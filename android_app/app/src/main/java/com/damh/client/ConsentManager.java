package com.damh.client;

import android.content.Context;
import android.content.SharedPreferences;

/**
 * Consent Manager - Quản lý consent như Python client
 */
public class ConsentManager {
    private static final String PREFS_NAME = "consent_prefs";
    private SharedPreferences prefs;
    
    public ConsentManager(Context context) {
        this.prefs = context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE);
    }
    
    public boolean hasConsent(String deviceId) {
        return prefs.getBoolean(deviceId + "_consent", false);
    }
    
    public void saveConsent(String deviceId, boolean consent) {
        prefs.edit()
            .putBoolean(deviceId + "_consent", consent)
            .putLong(deviceId + "_timestamp", System.currentTimeMillis())
            .apply();
    }
    
    public String getConsentTimestamp(String deviceId) {
        long timestamp = prefs.getLong(deviceId + "_timestamp", 0);
        if (timestamp > 0) {
            return java.time.Instant.ofEpochMilli(timestamp).toString();
        }
        return null;
    }
}
