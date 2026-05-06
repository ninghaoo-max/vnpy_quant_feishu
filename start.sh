#!/bin/bash
# VN.PY + Feishu 量化交易策略系统 - 启动脚本

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONFIG_FILE="${SCRIPT_DIR}/config.json"
LOG_DIR="${SCRIPT_DIR}/logs"
LOG_FILE="${LOG_DIR}/main.log"

# 确保日志目录存在
mkdir -p ${LOG_DIR}

# 加载配置
if [ ! -f "${CONFIG_FILE}" ]; then
    echo "❌ 错误：配置文件不存在 (${CONFIG_FILE})"
    echo "请先运行：python3 main.py --init-config"
    exit 1
fi

echo "============================================================"
echo "🚀 VN.PY + Feishu 量化交易策略系统 - 启动中..."
echo "============================================================"
echo ""

# 显示配置信息
echo "📋 系统配置:"
python3 -c "import json; config=open('${CONFIG_FILE}').read(); print(json.dumps(json.loads(config), indent=2))"
echo ""

# 检查 VN.PY 依赖
echo "🔍 检查依赖..."
pip show vnpy > /dev/null 2>&1 || {
    echo "❌ VN.PY 未安装，正在安装..."
    pip install vnpy
}

echo "✅ 依赖检查完成"
echo ""
echo "🎯 系统启动..."

# 启动主程序
cd "${SCRIPT_DIR}"
python3 main.py
