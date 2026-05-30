#!/bin/bash
cd "$(dirname "$0")"

# 检查是否已在运行
if lsof -ti:5000 >/dev/null 2>&1; then
    echo "========================================="
    echo "  📖 读书笔记助手已经在运行了"
    echo "  🌐 浏览器打开: http://localhost:5000"
    echo "========================================="
    read -p "按回车键打开浏览器..." _
    xdg-open http://localhost:5000 2>/dev/null
    exit 0
fi

echo "========================================="
echo "  📖 正在启动读书笔记助手..."
echo "========================================="

python3 web.py &
WEB_PID=$!

sleep 2

if kill -0 $WEB_PID 2>/dev/null; then
    echo ""
    echo "  ✅ 启动成功！"
    echo ""
    echo "  🌐 浏览器打开: http://localhost:5000"
    echo ""
    echo "  📌 关闭方法: 关掉这个窗口，或按 Ctrl+C"
    echo "========================================="
    xdg-open http://localhost:5000 2>/dev/null
else
    echo ""
    echo "  ❌ 启动失败，请检查是否安装了 Flask："
    echo "     pip install flask"
    echo "========================================="
    exit 1
fi

# 等待子进程结束（用户按 Ctrl+C 时退出）
wait $WEB_PID
