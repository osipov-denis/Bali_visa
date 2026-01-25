# Bali Visa Bot - Startup Script
# Run this in Cursor terminal to start the bot

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  BALI VISA TELEGRAM BOT" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Stop any existing python processes
$existing = Get-Process python -ErrorAction SilentlyContinue
if ($existing) {
    Write-Host "[CLEANUP] Stopping existing Python processes..." -ForegroundColor Yellow
    Stop-Process -Name python -Force -ErrorAction SilentlyContinue
    Start-Sleep -Seconds 2
}

# Change to bot directory
Set-Location "C:\Users\soul\.cursor\ai-first\Bali_visa\telegram_bot"

Write-Host "[STATUS] STARTING..." -ForegroundColor Yellow
Write-Host "[PATH] $(Get-Location)" -ForegroundColor Gray
Write-Host ""

# Start the bot
try {
    python bot.py
    Write-Host ""
    Write-Host "[STATUS] CLOSED" -ForegroundColor Red
}
catch {
    Write-Host ""
    Write-Host "[STATUS] ERROR: $_" -ForegroundColor Red
}
