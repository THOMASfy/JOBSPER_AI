Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  AI Resume Optimizer - Server Starting" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Get local IP address
$ipAddresses = Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.IPAddress -notlike "127.*" -and $_.IPAddress -notlike "169.254.*" } | Select-Object -ExpandProperty IPAddress

if ($ipAddresses) {
    $mainIP = $ipAddresses[0]
} else {
    $mainIP = "localhost"
}

Write-Host "Starting server..." -ForegroundColor Yellow
Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  Access URLs:" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "  Local: " -NoNewline
Write-Host "http://localhost:5000" -ForegroundColor Cyan
Write-Host "  Network: " -NoNewline
Write-Host "http://$mainIP:5000" -ForegroundColor Cyan
Write-Host ""
Write-Host "  For PPT use: " -ForegroundColor Yellow
Write-Host "  " -NoNewline
Write-Host "http://$mainIP:5000" -ForegroundColor Green -BackgroundColor Black
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Press Ctrl+C to stop" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

python app.py

