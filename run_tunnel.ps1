# PowerShell Launcher cho TARViLeg AI + Cloudflare Tunnel
Set-Location -Path $PSScriptRoot
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

Write-Host "Khởi chạy TARViLeg AI với Cloudflare Tunnel..." -ForegroundColor Cyan
& ".\.venv\Scripts\python.exe" server.py
