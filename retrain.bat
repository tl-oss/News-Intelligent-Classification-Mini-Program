@echo off
chcp 65001 >nul
echo ========================================
echo   新闻智能分类系统 - 重新训练模型
echo ========================================
echo.

cd backend

if not exist venv (
    echo 错误：未找到虚拟环境，请先运行 install.bat
    pause
    exit /b 1
)

call venv\Scripts\activate

echo 正在重新训练分类模型...
echo.
python -m model.train

echo.
echo ========================================
echo   模型训练完成！
echo ========================================
echo.
echo 请按任意键退出...
pause >nul
