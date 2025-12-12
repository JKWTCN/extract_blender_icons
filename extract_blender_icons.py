#!/usr/bin/env python3
"""
Blender几何图标提取和转换工具

这个脚本用于提取和转换Blender的几何图标(.dat格式)为PNG或SVG格式。
支持单个文件处理和批量处理。

使用示例:
    python extract_blender_icons.py input.dat --output output.png --format png
    python extract_blender_icons.py input.dat --output output.svg --format svg
    python extract_blender_icons.py *.dat --output-dir ./icons --format png
    python extract_blender_icons.py --input-dir ./data --output-dir ./icons --format png
"""

import argparse
import os
import sys
from typing import List, Tuple, Optional
import struct
from pathlib import Path
import glob


class BlenderIconParser:
    """
    Blender几何图标解析器

    解析.dat格式的Blender几何图标文件，提取三角形坐标和颜色数据。
    """

    # 文件格式常量
    HEADER_SIZE = 8
    MAGIC_BYTES = b'VCO'
    CURRENT_VERSION = 0

    def __init__(self, file_path: str):
        """
        初始化解析器

        Args:
            file_path: .dat文件路径
        """
        self.file_path = file_path
        self.header = {}
        self.triangles = []

    def parse(self) -> dict:
        """
        解析.dat文件

        Returns:
            包含解析结果的字典，包括头部信息和三角形数据
        """
        with open(self.file_path, 'rb') as f:
            # 读取头部信息
            self._parse_header(f)

            # 读取三角形数据
            self._parse_triangles(f)

        return {
            'header': self.header,
            'triangles': self.triangles
        }

    def _parse_header(self, file):
        """
        解析文件头部

        头部格式:
        - 0..3: "VCO" 标识符
        - 4: 版本号
        - 5: 图标宽度
        - 6: 图标高度
        - 7: 起始X坐标
        - 8: 起始Y坐标
        """
        header_data = file.read(self.HEADER_SIZE)

        if len(header_data) != self.HEADER_SIZE:
            raise ValueError(f"文件头部不完整，期望{self.HEADER_SIZE}字节，实际{len(header_data)}字节")

        # 检查
        if header_data[:3] != self.MAGIC_BYTES:
            raise ValueError(f"无效的文件格式，期望{self.MAGIC_BYTES}，实际{header_data[:3]}")

        # 解析头部信息
        self.header = {
            'magic': header_data[:3].decode('ascii'),
            'version': header_data[3],
            'width': header_data[4],
            'height': header_data[5],
            'start_x': header_data[6],
            'start_y': header_data[7]
        }

    def _parse_triangles(self, file):
        """
        解析三角形数据

        数据格式:
        - 每个三角形6字节坐标数据 (3个顶点，每个顶点2字节XY坐标)
        - 每个三角形12字节颜色数据 (3个顶点，每个顶点4字节RGBA颜色)
        """
        # 计算剩余数据长度
        remaining_data = file.read()
        data_length = len(remaining_data)

        # 每个三角形需要18字节 (6字节坐标 + 12字节颜色)
        if data_length % 18 != 0:
            raise ValueError(f"数据长度不正确，{data_length}字节不能被18整除")

        triangle_count = data_length // 18

        # 分离坐标和颜色数据
        coords_data = remaining_data[:triangle_count * 6]
        colors_data = remaining_data[triangle_count * 6:]

        # 解析每个三角形
        for i in range(triangle_count):
            # 解析坐标 (6字节)
            coords_offset = i * 6
            x1, y1, x2, y2, x3, y3 = struct.unpack('BBBBBB', coords_data[coords_offset:coords_offset + 6])

            # 解析颜色 (12字节)
            colors_offset = i * 12
            r1, g1, b1, a1, r2, g2, b2, a2, r3, g3, b3, a3 = struct.unpack(
                'BBBBBBBBBBBB', colors_data[colors_offset:colors_offset + 12]
            )

            # 存储三角形数据
            self.triangles.append({
                'vertices': [
                    {'x': x1, 'y': y1, 'color': {'r': r1, 'g': g1, 'b': b1, 'a': a1}},
                    {'x': x2, 'y': y2, 'color': {'r': r2, 'g': g2, 'b': b2, 'a': a2}},
                    {'x': x3, 'y': y3, 'color': {'r': r3, 'g': g3, 'b': b3, 'a': a3}}
                ]
            })


class PNGConverter:
    """
    PNG格式转换器

    将解析后的图标数据转换为PNG格式的图像文件。
    """

    def __init__(self, icon_data: dict, scale: int = 1):
        """
        初始化PNG转换器

        Args:
            icon_data: 解析后的图标数据
            scale: 缩放因子，默认为1
        """
        self.icon_data = icon_data
        self.scale = scale

    def convert(self, output_path: str):
        """
        转换为PNG格式

        Args:
            output_path: 输出文件路径
        """
        try:
            from PIL import Image, ImageDraw
        except ImportError:
            raise ImportError("需要安装Pillow库: pip install Pillow")

        header = self.icon_data['header']
        triangles = self.icon_data['triangles']

        # 计算图像尺寸
        width = header['width'] * self.scale
        height = header['height'] * self.scale

        # 创建图像
        image = Image.new('RGBA', (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)

        # 绘制每个三角形
        for triangle in triangles:
            vertices = triangle['vertices']

            # 提取顶点坐标和颜色
            points = []
            colors = []

            for vertex in vertices:
                # 缩放坐标并垂直翻转
                x = vertex['x'] * self.scale
                y = (header['height'] - vertex['y']) * self.scale
                points.append((x, y))

                # 提取颜色
                color = vertex['color']
                colors.append((color['r'], color['g'], color['b'], color['a']))

            # 使用第一个顶点的颜色作为填充色
            fill_color = colors[0]

            # 绘制三角形
            draw.polygon(points, fill=fill_color)

        # 保存图像
        image.save(output_path, 'PNG')


class SVGConverter:
    """
    SVG格式转换器

    将解析后的图标数据转换为SVG格式的矢量图形文件。
    """

    def __init__(self, icon_data: dict, scale: float = 1.0):
        """
        初始化SVG转换器

        Args:
            icon_data: 解析后的图标数据
            scale: 缩放因子，默认为1.0
        """
        self.icon_data = icon_data
        self.scale = scale

    def convert(self, output_path: str):
        """
        转换为SVG格式

        Args:
            output_path: 输出文件路径
        """
        header = self.icon_data['header']
        triangles = self.icon_data['triangles']

        # 计算SVG画布尺寸
        width = header['width'] * self.scale
        height = header['height'] * self.scale

        # 创建SVG内容
        svg_content = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg width="{width}" height="{height}" viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg">
'''

        # 添加每个三角形
        for triangle in triangles:
            vertices = triangle['vertices']

            # 提取顶点坐标和颜色
            points = []
            colors = []

            for vertex in vertices:
                # 缩放坐标并垂直翻转
                x = vertex['x'] * self.scale
                y = (header['height'] - vertex['y']) * self.scale
                points.append(f"{x},{y}")

                # 提取颜色
                color = vertex['color']
                colors.append(color)

            # 使用第一个顶点的颜色作为填充色
            fill_color = colors[0]
            fill_hex = f"#{fill_color['r']:02x}{fill_color['g']:02x}{fill_color['b']:02x}"
            opacity = fill_color['a'] / 255.0

            # 创建多边形元素
            points_str = " ".join(points)
            svg_content += f'  <polygon points="{points_str}" fill="{fill_hex}" fill-opacity="{opacity}"/>\n'

        svg_content += '</svg>'

        # 保存SVG文件
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(svg_content)


class BlenderIconExtractor:
    """
    Blender图标提取器主类

    协调整个提取和转换过程。
    """

    def __init__(self):
        self.supported_formats = ['png', 'svg']

    def extract_icon(self, input_path: str, output_path: str, output_format: str,
                    scale: int = 1, verbose: bool = False):
        """
        提取单个图标文件

        Args:
            input_path: 输入.dat文件路径
            output_path: 输出文件路径
            output_format: 输出格式 ('png' 或 'svg')
            scale: 缩放因子
            verbose: 是否显示详细信息
        """
        if output_format.lower() not in self.supported_formats:
            raise ValueError(f"不支持的输出格式: {output_format}，支持的格式: {self.supported_formats}")

        if verbose:
            print(f"正在解析文件: {input_path}")

        # 解析图标文件
        parser = BlenderIconParser(input_path)
        icon_data = parser.parse()

        if verbose:
            header = icon_data['header']
            print(f"图标信息: {header['width']}x{header['height']}, {len(icon_data['triangles'])}个三角形")

        # 转换为指定格式
        if output_format.lower() == 'png':
            converter = PNGConverter(icon_data, scale)
        elif output_format.lower() == 'svg':
            converter = SVGConverter(icon_data, scale)

        if verbose:
            print(f"正在转换为{output_format.upper()}格式: {output_path}")

        converter.convert(output_path)

        if verbose:
            print(f"转换完成: {output_path}")

    def extract_icons_batch(self, input_files: List[str], output_dir: str,
                          output_format: str, scale: int = 1, verbose: bool = False):
        """
        批量提取图标文件

        Args:
            input_files: 输入文件列表
            output_dir: 输出目录
            output_format: 输出格式
            scale: 缩放因子
            verbose: 是否显示详细信息
        """
        # 确保输出目录存在
        os.makedirs(output_dir, exist_ok=True)

        if verbose:
            print(f"开始批量处理，共{len(input_files)}个文件")

        for i, input_file in enumerate(input_files, 1):
            try:
                # 生成输出文件名
                input_path = Path(input_file)
                output_filename = input_path.stem + f'.{output_format.lower()}'
                output_path = os.path.join(output_dir, output_filename)

                if verbose:
                    print(f"[{i}/{len(input_files)}] 处理: {input_file}")

                # 提取图标
                self.extract_icon(input_file, output_path, output_format, scale, verbose)

            except Exception as e:
                print(f"处理文件 {input_file} 时出错: {e}")
                continue

        if verbose:
            print(f"批量处理完成，输出目录: {output_dir}")


def create_argument_parser():
    """
    创建命令行参数解析器
    """
    parser = argparse.ArgumentParser(
        description='提取和转换Blender几何图标(.dat格式)',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  # 转换单个文件为PNG
  python extract_blender_icons.py icon.dat --output icon.png --format png

  # 转换单个文件为SVG，并放大2倍
  python extract_blender_icons.py icon.dat --output icon.svg --format svg --scale 2

  # 批量转换所有.dat文件为PNG
  python extract_blender_icons.py *.dat --output-dir ./icons --format png

  # 批量转换并显示详细信息
  python extract_blender_icons.py *.dat --output-dir ./icons --format svg --verbose

  # 处理指定目录中的所有.dat文件
  python extract_blender_icons.py --input-dir ./data --output-dir ./icons --format png

  # 处理指定目录中的所有.dat文件并放大3倍
  python extract_blender_icons.py --input-dir ./data --output-dir ./icons --format svg --scale 3
        """
    )

    parser.add_argument('input_files', nargs='*', help='输入的.dat文件路径')
    parser.add_argument('--input-dir', '-i', help='输入目录路径（将处理目录中的所有.dat文件）')
    parser.add_argument('--output', '-o', help='输出文件路径（单文件模式）')
    parser.add_argument('--output-dir', '-d', help='输出目录路径（批量模式）')
    parser.add_argument('--format', '-f', choices=['png', 'svg'], default='png',
                       help='输出格式 (默认: png)')
    parser.add_argument('--scale', '-s', type=int, default=1,
                       help='缩放因子 (默认: 1)')
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='显示详细信息')

    return parser


def main():
    """
    主函数
    """
    parser = create_argument_parser()
    args = parser.parse_args()

    # 检查参数
    if not args.input_files and not args.input_dir:
        print("错误: 必须指定输入文件或输入目录")
        parser.print_help()
        sys.exit(1)

    # 收集所有输入文件
    expanded_files = []
    
    # 处理输入目录
    if args.input_dir:
        if not os.path.isdir(args.input_dir):
            print(f"错误: 输入目录不存在: {args.input_dir}")
            sys.exit(1)
        
        # 查找目录中的所有.dat文件
        dir_pattern = os.path.join(args.input_dir, '*.dat')
        dir_files = glob.glob(dir_pattern)
        if dir_files:
            expanded_files.extend(dir_files)
            if args.verbose:
                print(f"从目录 {args.input_dir} 找到 {len(dir_files)} 个.dat文件")
        else:
            print(f"警告: 在目录 {args.input_dir} 中没有找到.dat文件")
    
    # 处理指定的文件或通配符
    for pattern in args.input_files:
        if '*' in pattern or '?' in pattern:
            # 使用glob展开通配符
            matched_files = glob.glob(pattern)
            if matched_files:
                expanded_files.extend(matched_files)
            else:
                print(f"警告: 没有找到匹配 '{pattern}' 的文件")
        else:
            # 直接添加文件路径
            if os.path.isfile(pattern):
                expanded_files.append(pattern)
            else:
                print(f"警告: 文件不存在: {pattern}")
    
    # 去重
    expanded_files = list(set(expanded_files))
    
    if not expanded_files:
        print("错误: 没有找到可处理的文件")
        sys.exit(1)
    
    # 更新args.input_files为展开后的文件列表
    args.input_files = expanded_files

    # 创建提取器
    extractor = BlenderIconExtractor()

    # 检查参数
    if len(args.input_files) == 1:
        # 单文件模式
        if not args.output:
            # 自动生成输出文件名
            input_path = Path(args.input_files[0])
            args.output = str(input_path.with_suffix(f'.{args.format}'))

        try:
            extractor.extract_icon(
                args.input_files[0],
                args.output,
                args.format,
                args.scale,
                args.verbose
            )
            print(f"转换完成: {args.output}")
        except Exception as e:
            print(f"错误: {e}")
            sys.exit(1)
    else:
        # 批量模式
        if not args.output_dir:
            print("批量模式需要指定 --output-dir 参数")
            sys.exit(1)

        extractor.extract_icons_batch(
            args.input_files,
            args.output_dir,
            args.format,
            args.scale,
            args.verbose
        )


if __name__ == "__main__":
    main()
