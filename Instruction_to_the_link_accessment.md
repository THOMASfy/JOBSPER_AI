# Using Project Links in PowerPoint

## Method 1: Local Network Access (Recommended)

### Steps:

1. **Start the server**
   - Double-click `start_server.bat` (Windows)
   - Or run `start_server.ps1` (PowerShell)

2. **Get the access URL**
   - The script will show your IP and access URL
   - Example: `http://192.168.1.100:5000`

3. **Add link in PowerPoint**
   - Select text or object in PowerPoint
   - Right-click → Hyperlink
   - Or: Insert → Link → Hyperlink
   - Enter URL: `http://YOUR_IP:5000`
   - Example: `http://192.168.1.100:5000`

4. **Usage**
   - Make sure your computer and presentation device are on the same network
   - Keep the server running during presentation
   - Open the link in a browser

### Notes:
- ⚠️ Firewall may block access - allow port 5000 inbound
- ⚠️ Update the link in PowerPoint if IP changes

---

## Method 2: Public Access (ngrok, for remote demos)

### Steps:

1. **Install ngrok**
   - Visit https://ngrok.com/download
   - Download and extract ngrok
   - Place ngrok.exe in project folder or add to PATH

2. **Start server**
   - Double-click `start_with_ngrok.bat`
   - Script starts Flask server and ngrok tunnel

3. **Get public URL**
   - ngrok displays a public URL
   - Example: `https://abc123.ngrok.io`
   - Accessible from anywhere with internet

4. **Add link in PowerPoint**
   - Select text or object in PowerPoint
   - Insert hyperlink with ngrok URL
   - Example: `https://abc123.ngrok.io`

### Notes:
- ⚠️ Free ngrok URLs change on each restart
- ⚠️ Requires ngrok account (free)
- ⚠️ Free tier has connection limits

---

## Method 3: Localhost Only

For single-machine use:

1. Start server: run `python app.py`
2. Add link in PowerPoint: `http://localhost:5000`
3. Note: Only accessible on the machine running the server

---

## Firewall Setup (Windows)

If local network access fails, configure firewall:

1. Open "Windows Defender Firewall"
2. Click "Advanced settings"
3. Select "Inbound Rules" → "New Rule"
4. Select "Port" → Next
5. Select "TCP", specific local port: `5000`
6. Allow connection → Next
7. Check all (Domain, Private, Public) → Next
8. Name: `Flask App Port 5000`
9. Finish

---

## Quick Test

After starting the server, open the displayed URL in a browser. If you see the "AI Resume Optimizer" page, it's working.

---

## FAQ

**Q: Link won't open?**
- Check if server is running
- Check firewall settings
- Verify IP address

**Q: How to check current IP?**
- Windows: Open command prompt, type `ipconfig`, look for "IPv4 Address"
- Or check the startup script output

**Q: Link stops working during demo?**
- Keep the server running
- If using ngrok, URL may have expired - restart

**Q: Can I access from phone?**
- Yes! If phone and computer are on same WiFi, use the local network IP
- Or use ngrok public URL for access from any network
