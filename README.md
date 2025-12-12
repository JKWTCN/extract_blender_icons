# Blender图标提取工具 / Blender Icon Extractor

[![Python Version](https://img.shields.io/badge/python-3.6%2B-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

一个用于提取和转换Blender几何图标(.dat格式)为PNG或SVG格式的Python工具。

A Python tool for extracting and converting Blender geometric icons (.dat format) to PNG or SVG formats.

## 功能特点 / Features

- 支持解析Blender的.dat格式几何图标文件
- 支持转换为PNG和SVG两种输出格式
- 支持单文件处理和批量处理
- 支持通配符模式匹配文件
- 支持指定输入目录处理所有.dat文件
- 支持图标缩放
- 提供详细的命令行界面

- Supports parsing Blender's .dat format geometric icon files
- Supports conversion to PNG and SVG output formats
- Supports single file and batch processing
- Supports wildcard pattern matching for files
- Supports processing all .dat files in a specified input directory
- Supports icon scaling
- Provides detailed command-line interface

## 安装要求 / Installation Requirements

### Python版本 / Python Version
- Python 3.6 或更高 / Python 3.6 or higher

### 依赖库 / Dependencies
```bash
pip install Pillow
```

注意：PNG格式转换需要Pillow库，SVG格式转换不需要额外依赖。

Note: PNG format conversion requires the Pillow library, SVG format conversion requires no additional dependencies.

## 使用方法 / Usage

### 基本用法 / Basic Usage

#### 转换单个文件为PNG / Convert single file to PNG
```bash
python extract_blender_icons.py icon.dat --output icon.png --format png
```

#### 转换单个文件为SVG / Convert single file to SVG
```bash
python extract_blender_icons.py icon.dat --output icon.svg --format svg
```

#### 转换并放大图标 / Convert and scale up icon
```bash
python extract_blender_icons.py icon.dat --output icon.png --format png --scale 2
```

### 批量处理 / Batch Processing

#### 批量转换所有.dat文件为PNG / Batch convert all .dat files to PNG
```bash
python extract_blender_icons.py *.dat --output-dir ./icons --format png
```

#### 批量转换并显示详细信息 / Batch convert with verbose output
```bash
python extract_blender_icons.py *.dat --output-dir ./icons --format svg --verbose
```

#### 处理指定目录中的所有.dat文件 / Process all .dat files in a specified directory
```bash
python extract_blender_icons.py --input-dir ./data --output-dir ./icons --format png
```

#### 处理指定目录中的所有.dat文件并放大3倍 / Process all .dat files in a specified directory and scale up 3x
```bash
python extract_blender_icons.py --input-dir ./data --output-dir ./icons --format svg --scale 3
```

### 命令行参数 / Command Line Arguments

| 参数 / Parameter | 简写 / Short | 描述 / Description | 默认值 / Default |
|------------------|--------------|-------------------|------------------|
| `input_files` | - | 输入的.dat文件路径 / Input .dat file paths | 可选 / Optional |
| `--input-dir` | `-i` | 输入目录路径（将处理目录中的所有.dat文件）/ Input directory path (will process all .dat files in directory) | 无 / None |
| `--output` | `-o` | 输出文件路径（单文件模式）/ Output file path (single file mode) | 自动生成 / Auto-generated |
| `--output-dir` | `-d` | 输出目录路径（批量模式）/ Output directory path (batch mode) | 无 / None |
| `--format` | `-f` | 输出格式 (png/svg) / Output format (png/svg) | png |
| `--scale` | `-s` | 缩放因子 / Scale factor | 1 |
| `--verbose` | `-v` | 显示详细信息 / Show verbose output | False |

## 项目结构 / Project Structure

```
extract_blender_icons/
├── extract_blender_icons.py  # 主程序文件 / Main script file
└── README.md                 # 项目说明文档 / Project documentation
```

## 核心类 / Core Classes

### BlenderIconParser
解析.dat格式的Blender几何图标文件，提取三角形坐标和颜色数据。

Parses Blender's .dat format geometric icon files, extracting triangle coordinates and color data.

### PNGConverter
将解析后的图标数据转换为PNG格式的图像文件。

Converts parsed icon data to PNG format image files.

### SVGConverter
将解析后的图标数据转换为SVG格式的矢量图形文件。

Converts parsed icon data to SVG format vector graphics files.

### BlenderIconExtractor
协调整个提取和转换过程的主类。

Main class that coordinates the entire extraction and conversion process.

## 文件格式 / File Format

### .dat文件结构 / .dat File Structure

#### 头部信息 / Header Information (8 bytes)
- 0..2: "VCO" 标识符 / "VCO" identifier
- 3: 版本号 / Version number
- 4: 图标宽度 / Icon width
- 5: 图标高度 / Icon height
- 6: 起始X坐标 / Start X coordinate
- 7: 起始Y坐标 / Start Y coordinate

#### 三角形数据 / Triangle Data
每个三角形包含18字节：
- 6字节坐标数据 (3个顶点，每个顶点2字节XY坐标)
- 12字节颜色数据 (3个顶点，每个顶点4字节RGBA颜色)

Each triangle contains 18 bytes:
- 6 bytes coordinate data (3 vertices, 2 bytes XY coordinates per vertex)
- 12 bytes color data (3 vertices, 4 bytes RGBA color per vertex)

## 示例 / Examples

### Python API使用 / Python API Usage

```python
from extract_blender_icons import BlenderIconExtractor
import glob
import os

# 创建提取器实例 / Create extractor instance
extractor = BlenderIconExtractor()

# 提取单个图标 / Extract single icon
extractor.extract_icon(
    input_path="icon.dat",
    output_path="icon.png",
    output_format="png",
    scale=2,
    verbose=True
)

# 批量提取图标 / Batch extract icons
extractor.extract_icons_batch(
    input_files=["icon1.dat", "icon2.dat"],
    output_dir="./icons",
    output_format="svg",
    scale=1,
    verbose=True
)

# 使用通配符批量处理 / Batch process with wildcards
dat_files = glob.glob("*.dat")
extractor.extract_icons_batch(
    input_files=dat_files,
    output_dir="./icons",
    output_format="png",
    scale=1,
    verbose=True
)

# 处理指定目录中的所有.dat文件 / Process all .dat files in a specified directory
input_dir = "./data"
dat_files = [os.path.join(input_dir, f) for f in os.listdir(input_dir) if f.endswith('.dat')]
extractor.extract_icons_batch(
    input_files=dat_files,
    output_dir="./icons",
    output_format="svg",
    scale=2,
    verbose=True
)
```

## 贡献 / Contributing

欢迎提交问题报告和功能请求！如果您想贡献代码，请：

Welcome to submit issue reports and feature requests! If you want to contribute code, please:

1. Fork 本仓库 / Fork this repository
2. 创建您的功能分支 / Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. 提交您的更改 / Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 / Push to the branch (`git push origin feature/AmazingFeature`)
5. 打开一个Pull Request / Open a Pull Request

## 许可证 / License

本项目采用MIT许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 致谢 / Acknowledgments

- Blender项目提供了优秀的开源3D创作工具
- PIL/Pillow项目提供了强大的图像处理功能

- The Blender project for providing excellent open-source 3D creation tools
- The PIL/Pillow project for providing powerful image processing capabilities