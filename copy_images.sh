#!/bin/bash

# 设置基础路径
BASE_DIR="/home/nebula/lcl/code/gaussian-splatting"
DATA_DIR="$BASE_DIR/data"

# 解析命令行参数
ROOM_NAME=""
while [[ $# -gt 0 ]]; do
    case $1 in
        --room|-r)
            ROOM_NAME="$2"
            shift 2
            ;;
        *)
            echo "未知参数: $1"
            echo "用法: $0 [--room|-r ROOM_NAME]"
            exit 1
            ;;
    esac
done

# 检查是否提供了房间名
if [ -z "$ROOM_NAME" ]; then
    echo "错误：请提供房间名"
    echo "用法: $0 --room ROOM_NAME"
    exit 1
fi

# 检查data目录是否存在
if [ ! -d "$DATA_DIR" ]; then
    echo "错误：数据目录 $DATA_DIR 不存在"
    exit 1
fi

# 设置源目录和目标目录
SOURCE_DIR="$DATA_DIR/$ROOM_NAME/input"
TARGET_DIR="$DATA_DIR/$ROOM_NAME/images"

echo "开始处理房间：$ROOM_NAME"
echo "源目录：$SOURCE_DIR"
echo "目标目录：$TARGET_DIR"
echo "=========================================="

# 检查源目录是否存在
if [ ! -d "$SOURCE_DIR" ]; then
    echo "错误：源目录 $SOURCE_DIR 不存在"
    exit 1
fi

# 创建目标目录（如果不存在）
if [ ! -d "$TARGET_DIR" ]; then
    echo "创建目标目录：$TARGET_DIR"
    mkdir -p "$TARGET_DIR"
fi

# 计数器
copied_count=0
skipped_count=0

# 遍历源目录中的所有图片文件
for file in "$SOURCE_DIR"/*; do
    # 检查是否为文件
    if [ -f "$file" ]; then
        # 获取文件名（不含路径）
        filename=$(basename "$file")
        
        # 获取文件名（不含扩展名）
        name_without_ext="${filename%.*}"
        
        # 检查是否为图片文件（支持常见的图片格式）
        case "${filename,,}" in
            *.jpg|*.jpeg|*.png|*.bmp|*.tiff|*.tif|*.gif)
                # 设置目标文件名（改为.png扩展名）
                target_file="$TARGET_DIR/${name_without_ext}.png"
                
                # 检查目标文件是否已存在
                if [ ! -f "$target_file" ]; then
                    # 如果源文件已经是PNG格式，直接拷贝
                    if [[ "${filename,,}" == *.png ]]; then
                        cp "$file" "$target_file"
                        echo "✓ 拷贝: $filename -> ${name_without_ext}.png"
                    else
                        # 如果不是PNG格式，需要转换（这里使用ImageMagick的convert命令）
                        if command -v convert &> /dev/null; then
                            convert "$file" "$target_file"
                            echo "✓ 转换: $filename -> ${name_without_ext}.png"
                        else
                            # 如果没有ImageMagick，直接拷贝并重命名
                            cp "$file" "$target_file"
                            echo "✓ 拷贝: $filename -> ${name_without_ext}.png (注意：未进行格式转换)"
                        fi
                    fi
                    ((copied_count++))
                else
                    echo "- 跳过: $filename (目标文件已存在)"
                    ((skipped_count++))
                fi
                ;;
            *)
                echo "- 跳过: $filename (非图片文件)"
                ((skipped_count++))
                ;;
        esac
    fi
done

echo "=========================================="
echo "处理完成！"
echo "已拷贝文件数: $copied_count"
echo "跳过文件数: $skipped_count"
echo "目标目录: $TARGET_DIR"

# 显示目标目录中的文件列表
if [ $copied_count -gt 0 ]; then
    echo ""
    echo "目标目录中的文件:"
    ls -la "$TARGET_DIR"
fi