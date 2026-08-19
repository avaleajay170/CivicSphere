# Debug Guide: Report Tab Camera & Location Issues

## Quick Diagnostic Steps

### 1. Open Browser Console
1. Go to `http://127.0.0.1:5000/citizen-dashboard`
2. Press **F12** to open Developer Tools
3. Click on the **Console** tab
4. Keep it open while testing

### 2. Click "Report Issue" Tab
When you click the "Report Issue" navigation link, you should see these console logs:

```
🚀 [Report] Initializing Report tab...
📷 [Report Camera] Starting initialization...
📷 [Report Camera] Requesting camera access...
📍 [Report Location] Starting detection...
```

### 3. Expected Success Logs

**Camera Success:**
```
✅ [Report Camera] Access granted
✅ [Report Camera] Video playing
```

**Location Success:**
```
✅ [Report Location] Position obtained: {...}
✅ [Report Location] Coordinates: {latitude: ..., longitude: ..., accuracy: ...}
📡 [Report Location] Verifying if inside Pune...
📥 [Report Location] Verify response status: 200
✅ [Report Location] Inside Pune - constituencies enabled
```

### 4. Common Error Messages & Solutions

#### Camera Errors

**Error: "NotAllowedError"**
- **Cause:** Camera permission denied
- **Solution:**
  1. Click the camera icon in the address bar (left of URL)
  2. Set Camera to "Allow"
  3. Reload the page
  4. Click "Report Issue" tab again

**Error: "NotFoundError"**
- **Cause:** No camera detected
- **Solution:** Connect a webcam or use a device with a built-in camera

**Error: "NotReadableError"**
- **Cause:** Camera is being used by another application
- **Solution:** Close other apps using the camera (Zoom, Teams, Skype, etc.)

**Error: "Video element not found"**
- **Cause:** Tab not fully loaded
- **Solution:** Refresh the page and try again

#### Location Errors

**Error: "PERMISSION_DENIED"**
- **Cause:** Location permission denied
- **Solution:**
  1. Click the location icon in the address bar
  2. Set Location to "Allow"
  3. Reload the page
  4. Click "Report Issue" tab again

**Error: "POSITION_UNAVAILABLE"**
- **Cause:** GPS/WiFi location services disabled
- **Solution:**
  - Enable location services in your OS settings
  - Connect to WiFi for better accuracy
  - Try using a different browser

**Error: "TIMEOUT"**
- **Cause:** Location detection took too long
- **Solution:** The system will automatically retry after 2 seconds

**Error: "Outside Pune city limits"**
- **Cause:** Your location is not within Pune boundaries
- **Solution:** You must be physically located in Pune to submit complaints

### 5. Manual Testing Checklist

- [ ] Flask server is running (`python app.py`)
- [ ] Opened `http://127.0.0.1:5000/citizen-dashboard`
- [ ] Logged in as a citizen user
- [ ] Clicked "Report Issue" in sidebar
- [ ] Browser console is open (F12)
- [ ] Camera permission granted
- [ ] Location permission granted
- [ ] Video feed is visible (black box with camera view)
- [ ] Location status shows green checkmark
- [ ] Constituency dropdown is enabled
- [ ] Can select a category
- [ ] Can type description
- [ ] Can click "Capture Photo" button
- [ ] Photo preview appears after capture
- [ ] Can select constituency
- [ ] Can click "Submit Report to PMC"

### 6. Browser Compatibility

**Recommended Browsers:**
- ✅ Google Chrome (latest)
- ✅ Microsoft Edge (latest)
- ✅ Firefox (latest)

**Not Supported:**
- ❌ Internet Explorer
- ❌ Very old browser versions

### 7. Network Issues

If you see "Location verification failed" or "Failed to load constituencies":
1. Check if Flask server is running
2. Check if MongoDB is running
3. Check browser Network tab (F12 → Network)
4. Look for failed requests to `/verify-location` or `/api/constituencies`

### 8. Still Not Working?

Copy the following information and share it:

1. **Browser name and version:** (e.g., Chrome 120.0.6099.109)
2. **Operating System:** (e.g., Windows 11, macOS 14, Ubuntu 22.04)
3. **Console errors:** (Copy all red error messages from console)
4. **Network errors:** (F12 → Network tab → any failed requests in red)
5. **What you see:** (Describe what happens when you click "Report Issue")

## Code Changes Made

### 1. Added Initialization Guard
- Prevents multiple camera/location initializations
- Uses `reportTabInitialized` flag

### 2. Added Element Existence Checks
- Verifies `report-video` element exists before accessing
- Verifies `report-locationStatus` element exists before accessing

### 3. Added Stream Cleanup
- Stops existing camera stream before starting new one
- Prevents "camera already in use" errors

### 4. Added Delay for Tab Visibility
- 100ms delay ensures tab is visible before initializing
- Fixes race condition with DOM rendering

