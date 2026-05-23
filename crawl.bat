@echo off
chcp 65001 >nul
echo ========================================
echo   新闻智能分类系统 - 爬虫工具
echo ========================================
echo.

cd backend

if not exist venv (
    echo 错误：未找到虚拟环境，请先运行 install.bat
    pause
    exit /b 1
)

call venv\Scripts\activate

echo 正在启动爬虫...
echo.
python -m crawler.chinanews_crawler

echo.
echo ========================================
echo   爬虫完成！
echo ========================================
echo.
echo 请按任意键退出...
pause >nul
