#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
依赖检查脚本
检查所有必需的 Python 包是否已安装
"""

import sys
import io

# 设置输出编码为UTF-8（Windows兼容）
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def check_dependency(module_name, package_name=None):
    """检查单个依赖是否已安装"""
    if package_name is None:
        package_name = module_name
    
    try:
        __import__(module_name)
        print(f"✓ {package_name} - 已安装")
        return True
    except ImportError:
        print(f"✗ {package_name} - 未安装")
        return False

def main():
    """主函数"""
    print("=" * 50)
    print("检查项目依赖...")
    print("=" * 50)
    print()
    
    dependencies = [
        ("flask", "Flask"),
        ("flask_cors", "flask-cors"),
        ("docx", "python-docx"),
        ("PyPDF2", "PyPDF2"),
        ("pdfplumber", "pdfplumber"),
        ("openpyxl", "openpyxl"),
        ("dateutil", "python-dateutil"),
        ("werkzeug", "werkzeug"),
        ("jinja2", "Jinja2"),
        ("openai", "openai"),
        ("dotenv", "python-dotenv"),
    ]
    
    results = []
    for module, package in dependencies:
        results.append(check_dependency(module, package))
    
    print()
    print("=" * 50)
    
    if all(results):
        print("✓ 所有依赖已正确安装！")
        print("=" * 50)
        return 0
    else:
        print("✗ 部分依赖未安装")
        print()
        print("请运行以下命令安装缺失的依赖：")
        print("  pip install -r requirements.txt")
        print("=" * 50)
        return 1

if __name__ == "__main__":
    sys.exit(main())
