#!/bin/bash

# 检查是否提供了ROOM_NAME参数
if [ $# -eq 0 ]; then
    echo "用法: $0 <ROOM_NAME>"
    echo "示例: $0 4_quanjing"
    exit 1
fi

# 获取ROOM_NAME参数
ROOM_NAME=$1

# 检查输入目录是否存在
if [ ! -d "data/$ROOM_NAME" ]; then
    echo "错误: 目录 data/$ROOM_NAME 不存在"
    exit 1
fi

# 创建输出目录（如果不存在）
mkdir -p "data/$ROOM_NAME/input"

# 执行Python脚本
echo "正在处理房间: $ROOM_NAME"
echo "输入目录: data/$ROOM_NAME"
echo "输出目录: data/$ROOM_NAME/input"

python panorama_to_perspective.py "data/$ROOM_NAME" --folder -o "data/$ROOM_NAME/input"

# 处理完成后，创建save目录并移动原始全景图像
echo "正在移动原始全景图像到save文件夹..."
mkdir -p "data/$ROOM_NAME/save"
mv "data/$ROOM_NAME"/*.{jpg,jpeg,png,JPG,JPEG,PNG} "data/$ROOM_NAME/save/" 2>/dev/null || echo "注意: 未找到图像文件或移动失败"
echo "原始图像已移动到: data/$ROOM_NAME/save"

# 检查执行结果
if [ $? -eq 0 ]; then
    echo "转换完成！"
else
    echo "转换失败！"
    exit 1
fi