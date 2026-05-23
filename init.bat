@echo off
chcp 65001 >nul
echo ========================================
echo   新闻智能分类系统 - 初始化数据库
echo ========================================
echo.

cd backend

if not exist venv (
    echo 错误：未找到虚拟环境，请先运行 install.bat
    pause
    exit /b 1
)

call venv\Scripts\activate

echo.
echo [1/2] 正在初始化数据库并导入示例数据...
python -m database.init_db

echo.
echo [2/2] 正在训练新闻分类模型...
python -m model.train

echo.
echo ========================================
echo   初始化完成！
echo ========================================
echo.
echo 请按任意键退出...
pause >nul
