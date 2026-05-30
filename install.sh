#!/bin/bash
echo "========================================="
echo "  📖 读书笔记助手 - 安装向导"
echo "========================================="
echo ""

# 获取脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

# 检查 Python
echo "  [1/3] 检查 Python..."
if command -v python3 &>/dev/null; then
    PY_VER=$(python3 --version)
    echo "        ✅ 已安装: $PY_VER"
else
    echo "        ❌ 未找到 Python3"
    echo ""
    echo "        请先安装 Python3："
    echo "        - Ubuntu/Debian: sudo apt install python3 python3-pip"
    echo "        - Mac: brew install python3"
    echo "        - Windows: 去 python.org 下载安装"
    echo ""
    read -p "        安装好后按回车继续..."
fi

# 安装 Flask
echo ""
echo "  [2/3] 安装依赖包 (flask)..."
if python3 -c "import flask" 2>/dev/null; then
    echo "        ✅ flask 已安装"
else
    echo "        正在安装 flask..."
    pip3 install flask 2>/dev/null || pip install flask 2>/dev/null || {
        echo "        ❌ 安装失败，请手动运行: pip3 install flask"
        read -p "        按回车退出..."
        exit 1
    }
    echo "        ✅ flask 安装完成"
fi

# 创建数据目录
echo ""
echo "  [3/3] 初始化数据目录..."
mkdir -p "$SCRIPT_DIR/data"
echo "        ✅ 数据目录已创建"

# 创建桌面快捷方式（仅 Linux）
if [[ -d "$HOME/Desktop" ]] && command -v xdg-open &>/dev/null; then
    echo ""
    read -p "  是否创建桌面快捷方式？(y/n, 默认y): " CREATE_SHORTCUT
    CREATE_SHORTCUT=${CREATE_SHORTCUT:-y}
    if [[ "$CREATE_SHORTCUT" == "y" || "$CREATE_SHORTCUT" == "Y" ]]; then
        cat > "$HOME/Desktop/读书笔记助手.desktop" << EOF
[Desktop Entry]
Name=读书笔记助手
Comment=启动读书笔记助手
Exec=bash -c 'cd "$SCRIPT_DIR" && bash start.sh; read -p "按回车关闭..."'
Icon=$SCRIPT_DIR/icon.svg
Terminal=true
Type=Application
Categories=Utility;
EOF
        chmod +x "$HOME/Desktop/读书笔记助手.desktop"
        echo "        ✅ 桌面快捷方式已创建"
    fi
fi

echo ""
echo "========================================="
echo "  ✅ 安装完成！"
echo ""
echo "  启动方法（任选一种）："
echo "    1. 双击桌面的「读书笔记助手」图标"
echo "    2. 双击 start.sh 文件"
echo "    3. 终端运行: python3 web.py"
echo ""
echo "  启动后浏览器打开: http://localhost:5000"
echo "========================================="
read -p "  按回车退出安装向导..."
