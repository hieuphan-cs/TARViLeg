@echo off
cd /d "%~dp0"
chcp 65001 > nul
title TARViLeg AI + Cloudflare Tunnel
echo Khởi chạy TARViLeg AI với Cloudflare Tunnel...
echo.
.\.venv\Scripts\python.exe server.py
if errorlevel 1 (
    echo.
    echo [Thông báo] Có lỗi phát sinh khi khởi chạy. Vui lòng kiểm tra thông báo bên trên.
    pause
)
