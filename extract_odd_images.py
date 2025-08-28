#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
从指定目录中提取奇数序号的图片文件
"""

import os
import re
import shutil
from pathlib import Path
import argparse

def extract_number_from_filename(filename):
    """
    从文件名中提取数字序号
    """
    basename = os.path.splitext(filename)[0]
    numbers = re.findall(r'\d+', basename)
    if numbers:
        # 如果有多个数字，连接它们
        concatenated_numbers = ''.join(numbers)
        return int(concatenated_numbers)
    return 0

def is_image_file(filename):
    """
    判断文件是否为图片文件
    """
    image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif', '.gif', '.webp'}
    return Path(filename).suffix.lower() in image_extensions

def extract_odd_images(source_dir, output_dir=None, copy_files=True):
    """
    从源目录中提取奇数序号的图片
    
    Args:
        source_dir: 源图片目录
        output_dir: 输出目录，如果为None则在源目录下创建odd_images文件夹
        copy_files: True表示复制文件，False表示只列出文件名
    """
    source_path = Path(source_dir)
    
    if not source_path.exists():
        print(f"错误：源目录 {source_dir} 不存在")
        return []
    
    # 获取所有图片文件
    image_files = [f for f in os.listdir(source_path) 
                   if os.path.isfile(source_path / f) and is_image_file(f)]
    
    if not image_files:
        print(f"在目录 {source_dir} 中没有找到图片文件")
        return []
    
    # 按文件名中的数字排序
    image_files.sort(key=extract_number_from_filename)
    
    # 分离奇数和偶数序号的图片
    odd_images = []
    even_images = []
    for i, filename in enumerate(image_files):
        file_number = extract_number_from_filename(filename)
        # 检查序号是否为奇数
        if file_number % 2 == 1:
            odd_images.append(filename)
        else:
            even_images.append(filename)
    
    print(f"找到 {len(odd_images)} 个奇数序号的图片文件：")
    for img in odd_images:
        number = extract_number_from_filename(img)
        print(f"  {img} (序号: {number})")
    
    print(f"找到 {len(even_images)} 个偶数序号的图片文件：")
    for img in even_images:
        number = extract_number_from_filename(img)
        print(f"  {img} (序号: {number})")
    
    if copy_files and (odd_images or even_images):
        # 检查是否为同目录处理（源目录和输出目录相同）
        if output_dir and Path(output_dir).resolve() == source_path.resolve():
            # 同目录处理：保留奇数图片，将偶数图片移动到save目录
            save_path = source_path / "save"
            save_path.mkdir(parents=True, exist_ok=True)
            
            print(f"\n正在将偶数图片移动到 {save_path}...")
            for filename in even_images:
                src_file = source_path / filename
                dst_file = save_path / filename
                shutil.move(str(src_file), str(dst_file))
                print(f"  已移动: {filename}")
            
            print(f"\n完成！保留了 {len(odd_images)} 个奇数图片，移动了 {len(even_images)} 个偶数图片到save目录")
        else:
            # 不同目录处理：复制奇数图片到输出目录
            if output_dir is None:
                output_path = source_path / "odd_images"
            else:
                output_path = Path(output_dir)
            
            # 创建输出目录
            output_path.mkdir(parents=True, exist_ok=True)
            
            # 复制文件
            print(f"\n正在复制奇数图片到 {output_path}...")
            for filename in odd_images:
                src_file = source_path / filename
                dst_file = output_path / filename
                shutil.copy2(src_file, dst_file)
                print(f"  已复制: {filename}")
            
            print(f"\n完成！共复制了 {len(odd_images)} 个奇数图片到 {output_path}")
    
    return odd_images

def main():
    parser = argparse.ArgumentParser(description='从指定目录中提取奇数序号的图片文件')
    parser.add_argument('source_dir', help='源图片目录路径')
    parser.add_argument('-o', '--output', help='输出目录路径（可选）')
    parser.add_argument('--list-only', action='store_true', help='只列出文件名，不复制文件')
    
    args = parser.parse_args()
    
    extract_odd_images(
        source_dir=args.source_dir,
        output_dir=args.output,
        copy_files=not args.list_only
    )

if __name__ == "__main__":
    # 如果直接运行脚本，使用默认路径
    if len(os.sys.argv) == 1:
        # 默认处理 data/3_mine 目录
        default_source = "data/3_mine"
        print(f"使用默认路径: {default_source}")
        extract_odd_images(default_source)
    else:
        main()