# Report Tab Troubleshooting Guide

## 🚨 ISSUE: Camera and Location Stuck on "Loading..."

### What's Happening
The Report Issue tab shows:
- "Initializing camera..." (never completes)
- "Detecting your location..." (never completes)

### Most Common Cause
**You haven't granted browser permissions yet!**

The browser is waiting for you to click "Allow" but you may have missed the prompt.

---

## ✅ SOLUTION - Follow These Steps

### Step 1: Use the Diagnostic Tool

1. **Open this URL in your browser:**
   ```
   http://127.0.0.1:5000/test-camera-location
   ```

2. **Click "Test Camera Access"**
   - A browser prompt will appear asking for camera permission
   - Click **"Allow"**
   - You should see your camera video feed

3. **Click "Test Location Access"**
   - A browser prompt will appear asking for location permission
   - Click **"Allow"**
   - You should see your coordinates

4. **If both tests pass**, go back to the citizen dashboard and try again

---

### Step 2: Check Browser Address Bar

**Look at the left side of the address bar (where the URL is):**

You might see icons like these:
- 🎥 Camera icon (may have a red X or slash)
- 📍 Location icon (may have a red X or slash)
- 🔒 Lock icon

**Click on the lock/camera/location icon** and you'll see permission settings.

**Make sure both are set to "Allow":**
- Camera: Allow
- Location: Allow

Then **refresh the page** (Ctrl+R or Cmd+R).

---

### Step 3: Reset Permissions (If Needed)

If you accidentally clicked "Block" or "Deny":

**Chrome/Edge:**
1. Click the lock icon in address bar
2. Click "Site settings"
3. Find "Camera" and set to "Allow"
4. Find "Location" and set to "Allow"
5. Close settings and refresh the page

**Firefox:**
1. Click the lock icon in address bar
2. Click "Clear cookies and site data"
3. Refresh the page
4. Grant permissions when prompted

---

### Step 4: Check Console for Errors

1. Press **F12** to open Developer Tools
2. Click the **Console** tab
3. Look for messages starting with:
   - 🚀 [Report]
   - 📷 [Report Camera]
   - 📍 [Report Location]

**What you should see if it's working:**
```
🚀 [Report] Initializing Report tab...
📷 [Report Camera] Starting initialization...
📷 [Report Camera] Requesting camera access...
✅ [Report Camera] Access granted
✅ [Report Camera] Video playing
📍 [Report Location] Starting detection...
✅ [Report Location] Position obtained
```

**If you see errors:**
- Copy the error messages
- Check the "Common Errors" section below

---

## 🔍 Common Errors & Solutions

### Error: "NotAllowedError" or "Permission denied"
**Cause:** You clicked "Block" or "Deny" when browser asked for permission

**Solution:**
1. Click camera/location icon in address bar
2. Change to "Allow"
3. Refresh page

---

### Error: "NotFoundError" or "No camera found"
**Cause:** Your device doesn't have a camera

**Solution:**
- Connect a USB webcam
- Use a laptop/phone with built-in camera
- For testing, you can skip camera (but you won't be able to submit complaints)

---

### Error: "NotReadableError" or "Camera already in use"
**Cause:** Another app is using your camera

**Solution:**
1. Close Zoom, Teams, Skype, Discord, or any video call apps
2. Close other browser tabs that might be using camera
3. Refresh the page

---

### Error: "POSITION_UNAVAILABLE" or "Location unavailable"
**Cause:** Your device can't determine location

**Solution:**
- Enable WiFi (even if not connected, it helps with location)
- Enable GPS/Location Services in your OS settings
- Try a different browser
- Make sure you're not using a VPN

---

### Error: "TIMEOUT" or "Location request timed out"
**Cause:** Location detection took too long

**Solution:**
- The system will automatically retry
- Make sure WiFi is enabled
- Try moving near a window (for better GPS signal)

---

## 🌐 Browser Compatibility

### ✅ Supported Browsers:
- Google Chrome (version 80+)
- Microsoft Edge (version 80+)
- Firefox (version 75+)
- Safari (version 13+)

### ❌ NOT Supported:
- Internet Explorer (any version)
- Very old browser versions

**To check your browser version:**
- Chrome: Type `chrome://version` in address bar
- Edge: Type `edge://version` in address bar
- Firefox: Type `about:support` in address bar

---

## 🔐 Security Requirements

Camera and Location APIs only work on:
- ✅ `http://localhost:5000`
- ✅ `http://127.0.0.1:5000`
- ✅ `https://` websites (secure)

They do NOT work on:
- ❌ `http://192.168.x.x:5000` (local network IP)
- ❌ `http://your-computer-name:5000`
- ❌ Non-secure `http://` websites (except localhost)

**Make sure you're accessing the site via `http://127.0.0.1:5000`**

---

## 🆘 Still Not Working?

If you've tried everything above and it's still not working:

1. **Run the diagnostic tool** at `http://127.0.0.1:5000/test-camera-location`

2. **Copy the console output** (everything in the black box)

3. **Take a screenshot** of:
   - The Report Issue tab
   - The browser console (F12)
   - The address bar showing the URL and any permission icons

4. **Provide this information:**
   - Browser name and version
   - Operating System (Windows/Mac/Linux)
   - What you see in the diagnostic tool
   - Any error messages from console

---

## 📝 Technical Details (For Developers)

### Code Changes Made:
1. Added permission request message in camera loading indicator
2. Added permission request message in location status
3. Fixed variable redeclaration issue
4. Added comprehensive error logging
5. Created diagnostic test page

### Files Modified:
- `citizen_dashboard.html` - Updated camera/location initialization
- `app.py` - Added `/test-camera-location` route
- `test_camera_location.html` - New diagnostic page

### Next Steps if Issue Persists:
1. Check if Flask server is running
2. Check if MongoDB is running
3. Verify `/verify-location` API endpoint is working
4. Check browser console for JavaScript errors
5. Test with different browser

