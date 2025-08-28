#!/bin/bash

# SIBR Gaussian Viewer 启动脚本
# 用法: ./view.sh MODEL_NAME
# 例如: ./view.sh Room4_many_pics2

# 检查是否提供了模型名称参数
if [ $# -eq 0 ]; then
    echo "错误：请提供模型名称"
    echo "用法: $0 MODEL_NAME"
    echo "例如: $0 Room4_many_pics2"
    exit 1
fi

# 设置模型名称
MODEL_NAME="$1"

# 设置基础路径
BASE_DIR="/home/nebula/lcl/code/gaussian-splatting"
VIEWER_PATH="$BASE_DIR/SIBR_viewers/install/bin/SIBR_remoteGaussian_app"
MODEL_PATH="$BASE_DIR/output/$MODEL_NAME"

# 检查viewer是否存在
if [ ! -f "$VIEWER_PATH" ]; then
    echo "错误：SIBR Viewer 不存在于 $VIEWER_PATH"
    exit 1
fi

# 检查模型目录是否存在
if [ ! -d "$MODEL_PATH" ]; then
    echo "错误：模型目录不存在 $MODEL_PATH"
    echo "可用的模型:"
    ls -1 "$BASE_DIR/output/" 2>/dev/null || echo "output目录为空"
    exit 1
fi

echo "启动SIBR Gaussian Viewer..."
echo "模型路径: $MODEL_PATH"
echo "========================================"

# 启动viewer
"$VIEWER_PATH" -s "$MODEL_PATH"