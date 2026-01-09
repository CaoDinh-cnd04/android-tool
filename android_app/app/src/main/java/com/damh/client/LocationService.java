package com.damh.client;

import android.Manifest;
import android.content.Context;
import android.content.pm.PackageManager;
import android.location.Location;
import android.location.LocationListener;
import android.location.LocationManager;

import androidx.core.app.ActivityCompat;

/**
 * Location Service - Lấy vị trí GPS từ Android
 */
public class LocationService {
    private LocationManager locationManager;
    private LocationListener locationListener;
    private Location lastKnownLocation;
    private Context context;
    
    public LocationService(Context context) {
        this.context = context;
        this.locationManager = (LocationManager) context.getSystemService(Context.LOCATION_SERVICE);
    }
    
    public void getCurrentLocation(LocationCallback callback) {
        if (ActivityCompat.checkSelfPermission(context, Manifest.permission.ACCESS_FINE_LOCATION) 
                != PackageManager.PERMISSION_GRANTED &&
            ActivityCompat.checkSelfPermission(context, Manifest.permission.ACCESS_COARSE_LOCATION) 
                != PackageManager.PERMISSION_GRANTED) {
            callback.onLocation(null);
            return;
        }
        
        // Lấy vị trí cuối cùng đã biết
        Location location = locationManager.getLastKnownLocation(LocationManager.GPS_PROVIDER);
        if (location == null) {
            location = locationManager.getLastKnownLocation(LocationManager.NETWORK_PROVIDER);
        }
        
        if (location != null) {
            lastKnownLocation = location;
            callback.onLocation(location);
        } else {
            // Yêu cầu cập nhật vị trí
            locationListener = new LocationListener() {
                @Override
                public void onLocationChanged(Location location) {
                    lastKnownLocation = location;
                    callback.onLocation(location);
                    locationManager.removeUpdates(this);
                }
                
                @Override
                public void onStatusChanged(String provider, int status, android.os.Bundle extras) {}
                
                @Override
                public void onProviderEnabled(String provider) {}
                
                @Override
                public void onProviderDisabled(String provider) {}
            };
            
            locationManager.requestLocationUpdates(
                LocationManager.GPS_PROVIDER, 
                0, 
                0, 
                locationListener
            );
        }
    }
    
    public Location getLastKnownLocation() {
        return lastKnownLocation;
    }
    
    public void stop() {
        if (locationListener != null) {
            locationManager.removeUpdates(locationListener);
        }
    }
    
    public interface LocationCallback {
        void onLocation(Location location);
    }
}
