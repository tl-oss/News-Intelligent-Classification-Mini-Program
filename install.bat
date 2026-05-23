@echo off
chcp 65001 >nul
echo ========================================
echo   新闻智能分类系统 - 安装依赖
echo ========================================
echo.

echo [1/3] 正在进入后端目录...
cd backend

echo.
echo [2/3] 正在创建Python虚拟环境...
python -m venv venv

echo.
echo [3/3] 正在激活虚拟环境并安装依赖...
call venv\Scripts\activate
pip install -r requirements.txt

echo.
echo ========================================
echo   依赖安装完成！
echo ========================================
echo.
echo 请按任意键退出...
pause >nul
