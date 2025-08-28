#!/bin/bash

# 设置基础路径
BASE_DIR="/home/nebula/lcl/code/gaussian-splatting"
DATA_DIR="$BASE_DIR/data"
OUTPUT_DIR="$BASE_DIR/output"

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

# conda activate gaussian_splatting

# 检查data目录是否存在
if [ ! -d "$DATA_DIR" ]; then
    echo "错误：数据目录 $DATA_DIR 不存在"
    exit 1
fi

# 创建output目录（如果不存在）
if [ ! -d "$OUTPUT_DIR" ]; then
    echo "创建输出目录：$OUTPUT_DIR"
    mkdir -p "$OUTPUT_DIR"
fi

# 切换到gaussian-splatting目录
cd "$BASE_DIR"

if [ -n "$ROOM_NAME" ]; then
    echo "开始训练指定房间：$ROOM_NAME"
    echo "数据目录：$DATA_DIR"
    echo "输出目录：$OUTPUT_DIR"
    echo "=========================================="
    
    # 处理指定的房间
    folder="$DATA_DIR/$ROOM_NAME"
    if [ ! -d "$folder" ]; then
        echo "错误：指定的房间目录 $folder 不存在"
        exit 1
    fi
    
    folder_name="$ROOM_NAME"
else
    echo "开始批量训练Gaussian Splatting模型..."
    echo "数据目录：$DATA_DIR"
    echo "输出目录：$OUTPUT_DIR"
    echo "=========================================="
fi

# 如果指定了房间名，只处理该房间；否则遍历所有文件夹
if [ -n "$ROOM_NAME" ]; then
    # 处理指定房间的逻辑
    folder="$DATA_DIR/$ROOM_NAME"
    folder_name="$ROOM_NAME"
    # 检查output目录下是否已存在同名文件夹
    if [ ! -d "$OUTPUT_DIR/$folder_name" ]; then
        echo "处理数据集：$folder_name"
        echo "源路径：$DATA_DIR/$folder_name"
        echo "输出路径：$OUTPUT_DIR/$folder_name"
        
        # 创建输出目录
        mkdir -p "$OUTPUT_DIR/$folder_name"
        
        # 运行训练命令
        echo "开始训练..."
        python train.py -s "$DATA_DIR/$folder_name" -m "$OUTPUT_DIR/$folder_name" --antialiasing > "$OUTPUT_DIR/${folder_name}.txt"
        
        # 检查训练是否成功
        if [ $? -eq 0 ]; then
            echo "✓ $folder_name 训练完成"
        else
            echo "✗ $folder_name 训练失败"
        fi
        
        echo "------------------------------------------"
    else
        echo "跳过 $folder_name（输出目录已存在）"
    fi
else
    # 原来的批量处理逻辑
    for folder in "$DATA_DIR"/*/; do
        # 检查是否为目录
        if [ -d "$folder" ]; then
            # 获取文件夹名称（去掉路径）
            folder_name=$(basename "$folder")
            
            # 检查output目录下是否已存在同名文件夹
            if [ ! -d "$OUTPUT_DIR/$folder_name" ]; then
                echo "处理数据集：$folder_name"
                echo "源路径：$DATA_DIR/$folder_name"
                echo "输出路径：$OUTPUT_DIR/$folder_name"
                
                # 创建输出目录
                mkdir -p "$OUTPUT_DIR/$folder_name"
                
                # 运行训练命令
                echo "开始训练..."
                python train.py -s "$DATA_DIR/$folder_name" -m "$OUTPUT_DIR/$folder_name" --antialiasing > "$OUTPUT_DIR/${folder_name}.txt"
                
                # 检查训练是否成功
                if [ $? -eq 0 ]; then
                    echo "✓ $folder_name 训练完成"
                else
                    echo "✗ $folder_name 训练失败"
                fi
                
                echo "------------------------------------------"
            else
                echo "跳过 $folder_name（输出目录已存在）"
            fi
        fi
    done
fi

echo "批量训练完成！"