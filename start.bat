@echo off
chcp 65001 >nul
title 新闻智能分类系统 - 后端API服务
echo ========================================
echo   新闻智能分类系统 - 启动后端服务
echo ========================================
echo.

cd backend

if not exist venv (
    echo 错误：未找到虚拟环境，请先运行 install.bat
    pause
    exit /b 1
)

call venv\Scripts\activate

echo 正在启动Flask服务...
echo 服务地址: http://localhost:5000
echo 按 Ctrl+C 停止服务
echo.

python app.py
