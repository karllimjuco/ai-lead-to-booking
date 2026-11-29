<#
.SYNOPSIS
  Starts a Cloudflare Quick Tunnel to localhost:5678 and prints
  the values you need to update for n8n, Tally, and Telegram.

.NOTES
  Requires: cloudflared  (winget install Cloudflare.cloudflared)
  Run from the project root:  .\scripts\start-tunnel.ps1
#>

Write-Host "`nStarting Cloudflare Quick Tunnel -> http://localhost:5678 ...`n" -ForegroundColor Cyan

$logFile = Join-Path $PSScriptRoot "tunnel.log"
if (Test-Path $logFile) { Remove-Item $logFile -Force }

$proc = Start-Process -FilePath "cloudflared" `
    -ArgumentList "tunnel","--url","http://localhost:5678" `
    -NoNewWindow -PassThru `
    -RedirectStandardError $logFile

$url = $null
for ($i = 0; $i -lt 30; $i++) {
    Start-Sleep -Seconds 1
    if (Test-Path $logFile) {
        $content = Get-Content $logFile -Raw -ErrorAction SilentlyContinue
        if ($content -match '(https://[a-z0-9-]+\.trycloudflare\.com)') {
            $url = $Matches[1]
            break
        }
    }
}

if (-not $url) {
    Write-Host "ERROR: Tunnel URL not found after 30 s. Check $logFile" -ForegroundColor Red
    exit 1
}

Write-Host "================================================" -ForegroundColor Green
Write-Host "  TUNNEL ACTIVE" -ForegroundColor Green
Write-Host "================================================`n" -ForegroundColor Green

Write-Host "Tunnel URL:  $url`n" -ForegroundColor Yellow

Write-Host "--- 1. Update .env ---" -ForegroundColor Cyan
Write-Host "WEBHOOK_URL=$url"
Write-Host "Then run:  docker compose restart`n"

Write-Host "--- 2. Tally webhook endpoint ---" -ForegroundColor Cyan
Write-Host "$url/webhook/tally-intake`n" -ForegroundColor Yellow

Write-Host "--- 3. Telegram (usually automatic when you toggle the workflow) ---" -ForegroundColor Cyan
Write-Host "Manual override / verify:" -ForegroundColor Gray
Write-Host "  curl -s `"https://api.telegram.org/bot<BOT_TOKEN>/getWebhookInfo`""
Write-Host "  curl -X POST `"https://api.telegram.org/bot<BOT_TOKEN>/setWebhook`" ``"
Write-Host "    -H `"Content-Type: application/json`" ``"
Write-Host "    -d '{`"url`":`"$url/webhook-waiting/<SEE_N8N_TRIGGER_NODE>`"}'`n"

Write-Host "================================================" -ForegroundColor Green
Write-Host "  Tunnel running.  Press Ctrl+C to stop." -ForegroundColor Gray
Write-Host "================================================`n" -ForegroundColor Green

try { Wait-Process -Id $proc.Id }
finally { if (!$proc.HasExited) { Stop-Process -Id $proc.Id -Force } }
