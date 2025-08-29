#!/bin/bash

# 检查是否提供了足够的参数
if [ -z "$1" ]; then
    echo "请指定ROOM_NAME参数，格式：$0 RoomName"
    echo "示例：$0 Room1"
    exit 1
fi

# 定义变量（从命令行参数获取）
ROOM_NAME="$1"
VIDEO_DIR="/home/nebula/lcl/code/gaussian-splatting/data"  # 需要修改为Linux路径

# 显示当前配置
echo "=============================================="
echo "开始处理视频..."
echo "ROOM_NAME: $ROOM_NAME"
echo "视频目录: $VIDEO_DIR"
echo "输出图片路径: $VIDEO_DIR/$ROOM_NAME"
echo "=============================================="

# 创建input目录
if [ ! -d "$VIDEO_DIR/$ROOM_NAME/input" ]; then
    mkdir -p "$VIDEO_DIR/$ROOM_NAME/input"
fi

# 检查并转换HEIC格式图片为JPG
echo "检查HEIC格式图片..."
heic_count=$(find "$VIDEO_DIR/$ROOM_NAME/" -maxdepth 1 -name "*.heic" -o -name "*.HEIC" | wc -l)
if [ $heic_count -gt 0 ]; then
    echo "发现 $heic_count 个HEIC格式图片，正在转换为JPG..."
    
    # 检查是否安装了ImageMagick
    if ! command -v magick &> /dev/null && ! command -v convert &> /dev/null; then
        echo "错误：未找到ImageMagick工具，请先安装：sudo apt install imagemagick"
        exit 1
    fi
    
    # 转换HEIC文件为JPG
    for heic_file in "$VIDEO_DIR/$ROOM_NAME/"*.heic "$VIDEO_DIR/$ROOM_NAME/"*.HEIC; do
        if [ -f "$heic_file" ]; then
            # 获取文件名（不含扩展名）
            filename=$(basename "$heic_file")
            name_without_ext="${filename%.*}"
            jpg_file="$VIDEO_DIR/$ROOM_NAME/${name_without_ext}.jpg"
            
            echo "转换: $heic_file -> $jpg_file"
            
            # 使用ImageMagick转换
            if command -v magick &> /dev/null; then
                magick "$heic_file" "$jpg_file"
            else
                convert "$heic_file" "$jpg_file"
            fi
            
            # 检查转换是否成功
            if [ $? -eq 0 ] && [ -f "$jpg_file" ]; then
                echo "转换成功: $jpg_file"
                # 删除原始HEIC文件
                rm "$heic_file"
                echo "已删除原始文件: $heic_file"
            else
                echo "转换失败: $heic_file"
            fi
        fi
    done
    echo "HEIC转换完成！"
else
    echo "未发现HEIC格式图片"
fi

# 移动生成的图片文件到input目录
mv "$VIDEO_DIR/$ROOM_NAME/"*.jpg "$VIDEO_DIR/$ROOM_NAME/input/" 2>/dev/null
mv "$VIDEO_DIR/$ROOM_NAME/"*.png "$VIDEO_DIR/$ROOM_NAME/input/" 2>/dev/null
mv "$VIDEO_DIR/$ROOM_NAME/"*.jpeg "$VIDEO_DIR/$ROOM_NAME/input/" 2>/dev/null

echo "图片文件已移动到 $VIDEO_DIR/$ROOM_NAME/input"

# 重命名图片文件
python rename_images.py "$VIDEO_DIR/$ROOM_NAME/input"

# 检查图片数量，如果超过200张则提取奇数图片
image_count=$(find "$VIDEO_DIR/$ROOM_NAME/input" -name "*.jpg" -o -name "*.png" -o -name "*.jpeg" | wc -l)
echo "当前图片数量: $image_count"

if [ $image_count -gt 200 ]; then
    echo "图片数量超过200张，正在提取奇数图片..."
    python extract_odd_images.py "$VIDEO_DIR/$ROOM_NAME/input" -o "$VIDEO_DIR/$ROOM_NAME/save"
    
    # 重新统计图片数量
    new_image_count=$(find "$VIDEO_DIR/$ROOM_NAME/input" -name "*.jpg" -o -name "*.png" -o -name "*.jpeg" | wc -l)
    echo "提取奇数图片后的数量: $new_image_count"
else
    echo "图片数量未超过200张，无需过滤"
fi

# 清理目录：删除除input和save目录外的其他目录和文件
echo "正在清理$ROOM_NAME目录..."
if [ -d "$VIDEO_DIR/$ROOM_NAME" ]; then
    cd "$VIDEO_DIR/$ROOM_NAME"
    
    # 遍历当前目录下的所有文件和目录
    for item in *; do
        if [ -e "$item" ]; then
            # 保留input和save目录，删除其他所有内容
            if [ "$item" != "input" ] && [ "$item" != "save" ]; then
                echo "删除: $item"
                rm -rf "$item"
            else
                echo "保留: $item"
            fi
        fi
    done
    
    echo "目录清理完成！"
else
    echo "警告：目录 $VIDEO_DIR/$ROOM_NAME 不存在"
fi

# 执行Python脚本
echo "正在执行Python转换脚本..."
cd "$VIDEO_DIR"
python ../convert.py -s "$ROOM_NAME"

# 检查Python脚本是否执行成功
if [ $? -eq 0 ]; then
    echo "所有操作完成！"
else
    echo "Python脚本执行失败！"
    exit 1
fi

