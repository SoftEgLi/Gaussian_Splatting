#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
全景图转透视图像工具
将等距柱状投影的全景图转换为多个透视图像，用于COLMAP重建
"""

import cv2
import numpy as np
import os
import argparse
from math import pi, sin, cos, tan, atan2, asin, sqrt

class PanoramaToPersp:
    def __init__(self):
        pass
    
    def equirect2persp(self, img, fov_h, fov_v, theta, phi, height, width):
        """
        将等距柱状投影转换为透视投影
        
        参数:
        img: 输入的全景图像
        fov_h: 水平视场角（度）
        fov_v: 垂直视场角（度） 
        theta: 水平角度（度，0为正前方）
        phi: 垂直角度（度，0为水平，正值向上）
        height: 输出图像高度
        width: 输出图像宽度
        
        返回:
        透视投影图像
        """
        
        # 转换为弧度
        fov_h_rad = np.deg2rad(fov_h)
        fov_v_rad = np.deg2rad(fov_v)
        theta_rad = np.deg2rad(theta)
        phi_rad = np.deg2rad(phi)
        
        # 输入图像尺寸
        equ_h, equ_w = img.shape[:2]
        
        # 创建输出图像的坐标网格
        x, y = np.meshgrid(np.arange(width), np.arange(height))
        
        # 将像素坐标转换为归一化坐标 [-1, 1]
        x_norm = (x - width / 2.0) / (width / 2.0)
        y_norm = -(y - height / 2.0) / (height / 2.0)  # 翻转Y轴
        
        # 计算透视投影的3D方向向量
        # 焦距
        f_x = width / (2 * np.tan(fov_h_rad / 2))
        f_y = height / (2 * np.tan(fov_v_rad / 2))
        
        # 3D方向向量（相机坐标系）
        x_3d = x_norm * width / 2.0 / f_x
        y_3d = y_norm * height / 2.0 / f_y
        z_3d = np.ones_like(x_3d)
        
        # 归一化
        norm = np.sqrt(x_3d**2 + y_3d**2 + z_3d**2)
        x_3d /= norm
        y_3d /= norm
        z_3d /= norm
        
        # 应用旋转（先绕Y轴旋转theta，再绕X轴旋转phi）
        # 绕Y轴旋转theta
        x_rot = x_3d * np.cos(theta_rad) + z_3d * np.sin(theta_rad)
        y_rot = y_3d
        z_rot = -x_3d * np.sin(theta_rad) + z_3d * np.cos(theta_rad)
        
        # 绕X轴旋转phi
        x_final = x_rot
        y_final = y_rot * np.cos(phi_rad) - z_rot * np.sin(phi_rad)
        z_final = y_rot * np.sin(phi_rad) + z_rot * np.cos(phi_rad)
        
        # 转换为球坐标
        longitude = np.arctan2(x_final, z_final)
        latitude = np.arcsin(np.clip(y_final, -1, 1))
        
        # 转换为等距柱状投影坐标
        u = (longitude + np.pi) / (2 * np.pi) * equ_w
        v = (np.pi/2 - latitude) / np.pi * equ_h
        
        # 确保坐标在有效范围内
        u = np.clip(u, 0, equ_w - 1)
        v = np.clip(v, 0, equ_h - 1)
        
        # 双线性插值
        persp_img = cv2.remap(img, u.astype(np.float32), v.astype(np.float32), 
                             cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        
        return persp_img
    
    def generate_multiple_views(self, input_path, output_dir, img_size=(1024, 1024), fov=90):
        """
        从全景图生成多个透视视图
        
        参数:
        input_path: 输入全景图路径
        output_dir: 输出目录
        img_size: 输出图像尺寸 (width, height)
        fov: 视场角（度）
        """
        
        # 读取全景图
        img = cv2.imread(input_path)
        if img is None:
            raise ValueError(f"无法读取图像: {input_path}")
        
        print(f"处理图像: {os.path.basename(input_path)}，尺寸: {img.shape}")
        
        # 创建输出目录
        os.makedirs(output_dir, exist_ok=True)
        
        width, height = img_size
        
        # 定义视角参数 - 生成108张图片
        # 水平方向：每10度一个视角，共36个
        horizontal_angles = list(range(0, 360, 10))
        # 垂直方向：-30度、-15度、0度（水平）
        vertical_angles = [-30, -15, 0]
        
        view_count = 0
        
        for phi in vertical_angles:
            for theta in horizontal_angles:
                # 生成透视图像
                persp_img = self.equirect2persp(
                    img, fov, fov, theta, phi, height, width
                )
                
                # 保存图像，按顺序命名为0, 1, 2...
                output_filename = f"{view_count}.jpg"
                output_path = os.path.join(output_dir, output_filename)
                
                cv2.imwrite(output_path, persp_img)
                view_count += 1
        
        print(f"  生成了 {view_count} 个透视图像")
        
        return view_count
    
    def generate_multiple_views_with_counter(self, input_path, output_dir, img_size=(1024, 1024), fov=90, start_counter=0):
        """
        从全景图生成多个透视图像，使用指定的起始计数器
        
        参数:
        input_path: 输入全景图路径
        output_dir: 输出目录
        img_size: 输出图像尺寸 (width, height)
        fov: 视场角（度）
        start_counter: 起始计数器值
        
        返回:
        生成的图像数量
        """
        
        # 创建输出目录
        os.makedirs(output_dir, exist_ok=True)
        
        # 读取全景图像
        img = cv2.imread(input_path)
        if img is None:
            raise ValueError(f"无法读取图像: {input_path}")
        
        print(f"处理图像: {os.path.basename(input_path)}")
        
        width, height = img_size
        
        # 生成多个视角的透视图像 - 生成108张图片
        # 水平方向：每10度一个视角，共36个
        horizontal_angles = list(range(0, 360, 15))
        # 垂直方向：-30度、-15度、0度（水平）
        vertical_angles = [-60, -30, 0, 30, 60]
        
        view_count = 0
        current_counter = start_counter
        
        for phi in vertical_angles:
            for theta in horizontal_angles:
                # 生成透视图像
                persp_img = self.equirect2persp(
                    img, fov, fov, theta, phi, height, width
                )
                
                # 保存图像，按全局计数器命名
                output_filename = f"{current_counter}.jpg"
                output_path = os.path.join(output_dir, output_filename)
                
                cv2.imwrite(output_path, persp_img)
                view_count += 1
                current_counter += 1
        
        print(f"  生成了 {view_count} 个透视图像 (编号 {start_counter} 到 {current_counter-1})")
        
        return view_count
    
    def process_folder(self, input_folder, output_dir, img_size=(1024, 1024), fov=90):
        """
        批量处理文件夹中的所有全景图像
        
        参数:
        input_folder: 输入文件夹路径
        output_dir: 输出目录
        img_size: 输出图像尺寸 (width, height)
        fov: 视场角（度）
        """
        
        # 支持的图像格式
        supported_formats = ('.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif')
        
        # 获取所有图像文件
        image_files = []
        for file in os.listdir(input_folder):
            if file.lower().endswith(supported_formats):
                image_files.append(os.path.join(input_folder, file))
        
        if not image_files:
            print(f"在文件夹 {input_folder} 中未找到支持的图像文件")
            return 0
        
        image_files.sort()  # 按文件名排序
        
        print(f"找到 {len(image_files)} 个图像文件")
        print(f"输出目录: {output_dir}")
        print("开始批量处理...\n")
        
        total_views = 0
        global_counter = 0  # 全局计数器，确保连续编号
        
        for i, image_path in enumerate(image_files, 1):
            print(f"[{i}/{len(image_files)}] ", end="")
            try:
                views = self.generate_multiple_views_with_counter(
                    image_path, output_dir, img_size, fov, global_counter
                )
                total_views += views
                global_counter += views  # 更新全局计数器
            except Exception as e:
                print(f"处理失败: {e}")
                continue
        
        print(f"\n批量处理完成！")
        print(f"总共处理了 {len(image_files)} 个全景图像")
        print(f"生成了 {total_views} 个透视图像 (编号 0 到 {total_views-1})")
        print(f"输出目录: {output_dir}")
        
        return total_views

def main():
    parser = argparse.ArgumentParser(description='将全景图转换为透视图像')
    parser.add_argument('input', help='输入全景图路径或文件夹路径')
    parser.add_argument('-o', '--output', default='perspective_views', 
                       help='输出目录（默认: perspective_views）')
    parser.add_argument('-s', '--size', type=int, nargs=2, default=[1024, 1024],
                       metavar=('WIDTH', 'HEIGHT'), help='输出图像尺寸（默认: 1024 1024）')
    parser.add_argument('-f', '--fov', type=int, default=90,
                       help='视场角（度，默认: 90）')
    parser.add_argument('--folder', action='store_true',
                       help='批量处理文件夹中的所有图像')
    
    args = parser.parse_args()
    
    # 检查输入路径
    if not os.path.exists(args.input):
        print(f"错误: 输入路径不存在: {args.input}")
        return
    
    # 创建转换器
    converter = PanoramaToPersp()
    
    try:
        if args.folder or os.path.isdir(args.input):
            # 批量处理文件夹
            if not os.path.isdir(args.input):
                print(f"错误: {args.input} 不是一个文件夹")
                return
            
            view_count = converter.process_folder(
                args.input, 
                args.output, 
                tuple(args.size), 
                args.fov
            )
            
            if view_count > 0:
                print(f"\n批量转换完成！")
            else:
                print(f"\n没有处理任何图像")
        else:
            # 处理单个文件
            if not os.path.isfile(args.input):
                print(f"错误: {args.input} 不是一个文件")
                return
            
            view_count = converter.generate_multiple_views(
                args.input, 
                args.output, 
                tuple(args.size), 
                args.fov
            )
            
            print(f"\n转换完成！生成了 {view_count} 个透视图像")
        
        if view_count > 0:
            print(f"\n使用方法:")
            print(f"1. 将生成的图像复制到COLMAP项目的images文件夹")
            print(f"2. 运行COLMAP进行特征提取和匹配")
            print(f"3. 执行Structure-from-Motion重建")
        
    except Exception as e:
        print(f"处理失败: {e}")

if __name__ == '__main__':
    main()