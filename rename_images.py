import os
import glob
import re
from datetime import datetime

def extract_number_from_filename(filename):
    """从文件名中提取数字部分用于排序，特殊处理末尾的括号数字"""
    basename = os.path.basename(filename)
    
    # 检查文件名末尾是否有 (数字) 或 （数字） 格式
    # 匹配中文括号和英文括号
    bracket_match = re.search(r'[（(](\d+)[）)](?=\.[^.]*$)', basename)
    
    if bracket_match:
        # 如果有括号数字，提取括号内的数字
        bracket_number = int(bracket_match.group(1))
        # 提取括号前的基础文件名中的数字
        base_part = basename[:bracket_match.start()]
        base_numbers = re.findall(r'\d+', base_part)
        
        if base_numbers:
            # 基础数字部分
            base_number = int(''.join(base_numbers))
            # 括号数字越大，时间越早，所以用负数排序
            # 返回 (基础数字, -括号数字) 的元组进行排序
            return (base_number, -bracket_number)
        else:
            # 只有括号数字，没有基础数字
            return (0, -bracket_number)
    else:
        # 没有括号数字，按原逻辑处理
        numbers = re.findall(r'\d+', basename)
        if numbers:
            concatenated_numbers = ''.join(numbers)
            return (int(concatenated_numbers), 0)
        else:
            # 如果没有数字，返回一个很大的数，让它排在最后
            return (float('inf'), 0)

def rename_images(input_dir):
    # 获取所有图片文件
    image_files = glob.glob(os.path.join(input_dir, '*.jpg')) + \
                  glob.glob(os.path.join(input_dir, '*.png')) + \
                  glob.glob(os.path.join(input_dir, '*.jpeg'))
    
    # 按文件名中的数字部分排序，数字小的排在前面
    image_files.sort(key=extract_number_from_filename)
    
    # 重命名文件
    for i, file_path in enumerate(image_files, start=1):
        file_ext = os.path.splitext(file_path)[1]
        new_name = f"{i:04d}{file_ext}"
        new_path = os.path.join(input_dir, new_name)
        os.rename(file_path, new_path)

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python rename_images.py <input_directory>")
        sys.exit(1)
    input_dir = sys.argv[1]
    rename_images(input_dir)